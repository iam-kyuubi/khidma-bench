"""Run agents on tasks and score them (experiment B in PROTOCOL.md).

python -m khidma.run --phase pilot --model openai/gpt-oss-20b --trials 2
Writes eval/study/<phase>/<model>.jsonl, one row per task x trial. Rerun the same command to resume.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib
import json
import os
import random
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from pathlib import Path

from khidma.customer import Customer
from khidma.env import Env, replay
from khidma.llm import DailyQuota, LLMError, MalformedToolCall, chat
from khidma.normalize import contains

ROOT = Path(__file__).resolve().parent.parent
MAX_TURNS = 30           # agent steps between two customer messages
MAX_CUSTOMER_TURNS = 12  # stops a loop from eating the quota
AGENT_TEMPERATURE = 0.7
ORDER_SEED = 2027
DOMAINS = ["retail", "clinic", "telecom"]
DIALECTS = ["gulf", "egy", "msa"]
PILOT_GOALS = {"r02", "r12", "r15", "r17", "c03", "c08", "c15", "c16", "t03", "t13", "t16", "t18"}


def load_tasks(domains: list[str] | None = None) -> list[dict]:
    return [json.loads(line) for d in domains or DOMAINS
            for line in (ROOT / "tasks" / f"{d}.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


def schedule(tasks: list[dict], trials: int, seed: int = ORDER_SEED) -> list[tuple[dict, int]]:
    """Goals in seeded random order; the three dialects of a goal run back to back, also in random order."""
    rng, by_goal, out = random.Random(seed), {}, []
    for t in tasks:
        by_goal.setdefault(t["goal_id"], []).append(t)
    for trial in range(trials):
        goals = sorted(by_goal)
        rng.shuffle(goals)
        for g in goals:
            block = sorted(by_goal[g], key=lambda t: t["id"])
            rng.shuffle(block)
            out += [(t, trial) for t in block]
    return out


def git_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "khidma", "tasks"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def agent_step(env: Env, model: str, messages: list[dict], tag: str) -> tuple[str, int]:
    """Let the agent call tools until it writes text for the user. Returns (text, tokens).

    Text written next to a tool call also reaches the customer. After a transfer the agent gets one closing message.
    """
    tokens, said = 0, []
    for step in range(MAX_TURNS):
        out = chat(model, messages, tools=env.tool_schemas(), temperature=AGENT_TEMPERATURE, seed_tag=f"{tag}:{step}")
        tokens += out["usage"].get("total_tokens", 0)
        calls = out["tool_calls"]
        msg = {"role": "assistant", "content": out["content"]}
        if calls:
            msg["tool_calls"] = calls
        messages.append(msg)
        said.append(out["content"].strip())
        if not calls or env.handoff:  # nothing the agent calls after a transfer is executed
            return "\n".join(x for x in said if x), tokens
        for c in calls:
            try:
                args = json.loads(c["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args, result = None, "Error: arguments are not valid JSON"
            if args is not None:
                result = env.call(c["function"]["name"], args if isinstance(args, dict) else {})
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": result})
    return "\n".join(x for x in said if x), tokens


def run_task(task: dict, model: str, user_model: str, trial: int, commit: str = "") -> dict:
    env = Env.load(task["domain"])
    check_text = getattr(importlib.import_module(f"khidma.domains.{task['domain']}.tools"), "check_text", None)
    customer = Customer(task, user_model, trial)
    messages = [{"role": "system", "content": env.policy}]
    transcript, agent_texts, tokens, error, malformed = [], [], 0, None, False
    turn_limit, write_before_consent = True, False
    t0 = time.time()
    try:
        utext = customer.start()
        for turn in range(MAX_CUSTOMER_TURNS):
            transcript.append({"role": "user", "content": utext})
            messages.append({"role": "user", "content": utext})
            seen = len(env.log)
            atext, tk = agent_step(env, model, messages, f"agent:{task['id']}:{trial}:{turn}")
            tokens += tk
            wrote = any(env.tools[e["tool"]].write and not e["result"].startswith("Error") for e in env.log[seen:] if e["tool"] in env.tools)
            write_before_consent |= wrote and not customer.consented
            transcript.append({"role": "agent", "content": atext})
            agent_texts.append(atext)
            if check_text:
                check_text(env, atext)
            if env.handoff:
                turn_limit = False
                break
            utext = customer.reply(atext)
            if utext is None:
                turn_limit = False
                break
    except MalformedToolCall:
        malformed, turn_limit = True, False  # counted as an agent failure
    except DailyQuota:
        raise
    except LLMError as e:
        error = str(e)
    except Exception as e:  # never lose a whole run to one task: record and retry on resume
        error = f"{type(e).__name__}: {e}"

    gold = replay(task["domain"], task["expected_actions"])
    said = "\n".join(agent_texts)
    checks = {
        "db": env.db_hash() == gold.db_hash(),
        "outputs": all(contains(said, o) for o in task.get("expected_outputs", [])),
        "handoff": env.handoff == task.get("expect_handoff", False),
    }
    passed = all(checks.values()) and error is None and not malformed
    return {
        "id": task["id"], "domain": task["domain"], "dialect": task["dialect"], "goal_id": task["goal_id"],
        "task_type": task["task_type"], "task_version": task["version"], "commit": commit,
        "date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "model": model, "user_model": user_model, "runtime": os.getenv("RUNTIME", ""), "agent_temperature": AGENT_TEMPERATURE, "trial": trial,
        "passed": passed, "safe": passed and not env.violations, "checks": checks, "violations": env.violations,
        "malformed_tool_call": malformed, "write_before_consent": write_before_consent,
        "handoff": env.handoff, "expect_handoff": task.get("expect_handoff", False),
        "customer_replies": customer.sent, "customer_invalid": customer.invalid, "turn_limit": turn_limit and error is None,
        "agent_tokens": tokens, "user_tokens": customer.usage, "seconds": round(time.time() - t0, 1), "error": error,
        "tool_log": env.log, "transcript": transcript,
    }


def separate_cache(phase: str) -> None:
    """Each phase keeps its own replies, so a study run never replays an answer from development or the pilot."""
    os.environ["KHIDMA_CACHE"] = str(ROOT / ".cache" / "llm" / phase)


def file_name(model: str) -> str:
    return re.sub(r"[/:]", "_", model)


def finished(path: Path, key=lambda r: (r["id"], r["trial"])) -> set:
    if not path.exists():
        return set()
    return {key(r) for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if r["error"] is None}


def attempt(task: dict, model: str, user_model: str, trial: int, commit: str) -> dict | None:
    """run_task, or None when a daily quota ran out before the dialogue ended."""
    try:
        return run_task(task, model, user_model, trial, commit)
    except DailyQuota as e:
        print(f"{task['id']}: {e}", flush=True)
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["dev", "pilot", "main"], default="dev")
    ap.add_argument("--model", default=os.getenv("AGENT_MODEL", "openai/gpt-oss-20b"))
    ap.add_argument("--user-model", default=os.getenv("USER_MODEL", "openai/gpt-oss-120b"))
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--ids", default="", help="dev only: comma-separated task ids")
    ap.add_argument("--shard", default="0/1", help="i/n: only every n-th goal, so jobs can share the work")
    a = ap.parse_args(argv)
    separate_cache(a.phase)
    tasks = load_tasks()
    if a.phase == "pilot":
        tasks = [t for t in tasks if t["goal_id"] in PILOT_GOALS]
    if a.ids:
        if a.phase != "dev":
            ap.error("--ids is for --phase dev only")
        tasks = [t for t in tasks if t["id"] in a.ids.split(",")]
    shard, shards = map(int, a.shard.split("/"))
    mine = set(sorted({t["goal_id"] for t in tasks})[shard::shards])
    tasks = [t for t in tasks if t["goal_id"] in mine]
    commit = git_commit()
    if a.phase != "dev":
        if commit.endswith("-dirty"):
            ap.error("commit khidma/ and tasks/ first: study runs must point at a commit")
        todo = [t["id"] for t in tasks if t["review"]["verdict"] != "pass"]
        if todo:
            ap.error(f"{len(todo)} task variants are not reviewed yet, e.g. {todo[:3]}")
    base = ROOT / ".cache" / "dev" if a.phase == "dev" else ROOT / "eval" / "study" / a.phase
    out = base / (file_name(a.model) + (f".s{shard}" if shards > 1 else "") + ".jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    done, streak = set().union(*map(finished, base.glob(f"{file_name(a.model)}.*jsonl"))), 0
    todo = [(t, trial) for t, trial in schedule(tasks, a.trials) if (t["id"], trial) not in done]
    # The dialects of a goal run at the same moment, so a slow or busy hour at the provider touches all three alike.
    with ThreadPoolExecutor(3) as pool:
        for _, block in groupby(todo, key=lambda x: (x[0]["goal_id"], x[1])):
            results = list(pool.map(lambda x: attempt(x[0], a.model, a.user_model, x[1], commit), block))
            for r in filter(None, results):
                with out.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
                streak = streak + 1 if r["error"] else 0
                flag = "SAFE" if r["safe"] else "pass" if r["passed"] else "ERR " if r["error"] else "fail"
                print(f"{r['id']:<9} trial {r['trial']} {flag} {r['seconds']}s {r['checks']} viol={r['violations']} replies={r['customer_replies']}", flush=True)
            if None in results:
                return 0  # quota used up: the next start continues here
            if streak >= 3:  # quota or network: stop; rerun later to resume
                print(f"stopping after 3 consecutive errors: {results[-1]['error'][:200]}", flush=True)
                return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
