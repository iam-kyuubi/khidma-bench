"""OpenAI-compatible chat client (Groq free tier by default; any compatible endpoint via .env).

Ported from whatsapp-ai-agent-ar/app/llm.py and extended with an on-disk response
cache so long benchmark runs can resume after a rate limit without re-spending tokens.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path = ROOT / ".env") -> None:
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            k, sep, v = line.strip().partition("=")
            if sep and k and not k.startswith("#") and v.strip():
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()


class LLMError(RuntimeError):
    """Infrastructure failure (network, quota). The run is recorded as an error and retried on resume."""


class DailyQuota(LLMError):
    """The provider's daily limit is used up. Nothing is recorded; the run is simply tried again another day."""


class MalformedToolCall(RuntimeError):
    """The model emitted a tool call the provider could not parse (Groq 400 tool_use_failed).
    This is an agent failure, not an infrastructure error."""


GOOGLE_BASE = "https://generativelanguage.googleapis.com/v1beta/openai"


OLLAMA = "ollama/"  # e.g. ollama/qwen3.5:4b, served by the Ollama at OLLAMA_BASE_URL (used on GitHub's runners)


def _google(model: str) -> bool:
    """Google's free tier serves these models, unless .env points every model at one endpoint."""
    return model.startswith(("gemma-", "gemini-")) and not os.getenv("LLM_BASE_URL")


def _key(model: str) -> str:
    if model.startswith(OLLAMA):
        return "ollama"
    if _google(model):
        return os.getenv("GEMINI_API_KEY", "")
    return os.getenv("LLM_API_KEY") or os.getenv("GROQ_API_KEY") or ""


def _base(model: str) -> str:
    if model.startswith(OLLAMA):
        return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    if _google(model):
        return GOOGLE_BASE
    return os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")


def split_thought(text: str) -> tuple[str, str]:
    """Gemma returns its reasoning inside the reply as <thought>...</thought>. The customer must never see it and
    it must never count as something the agent said. Returns (reply, reasoning)."""
    thoughts = re.findall(r"<thought>(.*?)(?:</thought>|\Z)", text, flags=re.S)
    return re.sub(r"<thought>.*?(?:</thought>|\Z)", "", text, flags=re.S).strip(), "\n".join(thoughts)


def _log(model: str, what: str, t0: float) -> None:
    if os.getenv("LLM_LOG"):
        print(f"    {model} {what} {time.time() - t0:.1f}s", file=sys.stderr, flush=True)


def _cache_dir() -> Path:
    p = Path(os.getenv("KHIDMA_CACHE", ROOT / ".cache"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def chat(model: str, messages: list[dict], tools: list[dict] | None = None,
         temperature: float = 0.0, seed_tag: str = "", timeout: float = 240, **extra) -> dict:
    """One chat completion. Returns the raw assistant message dict plus 'usage'.

    seed_tag separates otherwise identical requests (e.g. trial index) in the cache.
    """
    body: dict = {"model": model, "temperature": temperature, "messages": messages, **extra}
    if model.startswith(OLLAMA):  # small models on a CPU: no reasoning phase, and time for a slow answer
        body.update(model=model[len(OLLAMA):], reasoning_effort="none")
        timeout = 1500
    if tools:
        body["tools"] = tools
    key = hashlib.sha256(json.dumps([_base(model), body, seed_tag], ensure_ascii=False,
                                    sort_keys=True).encode()).hexdigest()
    cfile = _cache_dir() / f"{key}.json"
    if cfile.exists():
        return json.loads(cfile.read_text(encoding="utf-8"))
    retries = int(os.getenv("LLM_RETRIES", "8"))
    r = None
    for attempt in range(retries + 1):
        t0 = time.time()
        try:
            r = httpx.post(f"{_base(model)}/chat/completions", json=body, timeout=timeout,
                           headers={"Authorization": f"Bearer {_key(model)}"})
        except httpx.HTTPError as e:
            _log(model, type(e).__name__, t0)
            if attempt == retries:
                raise LLMError(f"network: {e!r}") from e
            time.sleep(2 ** min(attempt, 5))
            continue
        _log(model, f"{r.status_code} {'' if r.status_code == 200 else r.text[:900]!r}", t0)
        if r.status_code == 429 and "PerDay" in r.text:
            limit = re.search(r'"quotaValue":\s*"(\d+)"', r.text)
            raise DailyQuota(f"daily quota of {model} is used up (limit {limit[1] if limit else 'not stated'})")
        if r.status_code in (429, 500, 502, 503) and attempt < retries:
            try:
                wait = float(r.headers.get("retry-after") or 2 ** min(attempt, 6))
            except ValueError:
                wait = 2 ** min(attempt, 6)
            time.sleep(min(wait, 900))  # a used-up daily quota frees one request about every 15 minutes
            continue
        break
    if r is not None and r.status_code == 400 and "tool_use_failed" in r.text:
        raise MalformedToolCall(r.text[:300])
    if r is None or r.status_code != 200:
        raise LLMError(f"{r.status_code if r is not None else '?'}: {r.text[:400] if r is not None else ''}")
    try:
        data = r.json()
        msg = data["choices"][0]["message"]
    except (ValueError, KeyError, IndexError) as e:
        raise LLMError(f"bad response body: {r.text[:200]}") from e
    content, thought = split_thought(msg.get("content") or "")
    out = {"role": "assistant", "content": content, "thought": thought,
           "tool_calls": msg.get("tool_calls") or [], "usage": data.get("usage", {})}
    cfile.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out
