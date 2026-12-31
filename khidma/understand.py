"""Understanding test: one message in, structured request out, no tools (experiment A in PROTOCOL.md).

python -m khidma.understand --model openai/gpt-oss-20b
Writes eval/study/understanding/<model>.jsonl. Rerun the same command to resume.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import Counter

from khidma.jsonout import first_json
from khidma.llm import DailyQuota, LLMError, chat
from khidma.normalize import normalize
from khidma.run import ROOT, file_name, finished, git_commit, load_tasks, schedule, separate_cache

PROMPT = """Read one message from a customer of {context}. Say what the customer asks for. Do not answer the customer.

## Operations
{operations}

## Slot values
{slots}

## Constraints
{constraints}

## Output
JSON only:
{{"requests": [{{"operation": "...", "slots": {{"slot": "value"}}}}], "constraints": [], "missing_info": []}}

- One entry in "requests" for each thing asked for. Use only the operations above.
- In "slots", put only slots of that operation, and only what the message says. Never guess.
- In "constraints", list only those the message clearly states.
- In "missing_info", list required slots of the chosen operations that the message does not give. Ignore the customer's own phone, ID and line number."""


def schema(domain: str) -> dict:
    return json.loads((ROOT / "khidma" / "domains" / domain / "understanding.json").read_text(encoding="utf-8"))


def _values(v) -> str:
    if isinstance(v, dict):
        return "one of " + ", ".join(f"{k} ({name})" for k, name in v.items())
    return "one of " + ", ".join(v) if isinstance(v, list) else v


def prompt(domain: str) -> str:
    s = schema(domain)
    ops = [f"- {name}: {desc}. Required slots: {', '.join(req) or 'none'}." + (f" Optional: {', '.join(opt)}." if opt else "")
           for name, (desc, req, opt) in s["operations"].items()]
    return PROMPT.format(context=s["context"], operations="\n".join(ops),
                         slots="\n".join(f"- {k}: {_values(v)}" for k, v in s["slots"].items()),
                         constraints="\n".join(f"- {k}: {v}" for k, v in s["constraints"].items()))


def _slot(name: str, value) -> str:
    v = normalize(value).replace("#", "")
    if name == "district" and v.startswith("حي "):
        v = v[3:]
    if name in ("building_no", "min_data_gb", "bill_amount"):  # "450 ريال" and "450" are the same answer
        v = "".join(re.findall(r"\d+", v)[:1]) or v
    if name in ("time", "new_time"):
        v = v.replace(" ", ":")  # normalize() drops the colon
        v = v.zfill(5) if ":" in v else v
    return v


def _requests(reqs) -> Counter:
    out = Counter()
    for r in reqs if isinstance(reqs, list) else []:
        if isinstance(r, dict):
            slots = r.get("slots") if isinstance(r.get("slots"), dict) else {}
            out[(str(r.get("operation")), frozenset((k, _slot(k, v)) for k, v in slots.items() if v not in (None, "", [])))] += 1
    return out


def _strings(x) -> set[str]:
    return {str(i) for i in x} if isinstance(x, list) else set()


def score(answer: dict | None, gold: dict) -> dict:
    """Exact match on closed fields. An unreadable answer scores 0 everywhere."""
    if answer is None:
        return {"valid": False, "operation": False, "slots": False, "constraints": False, "missing_info": False, "full": False, "slot_f1": 0.0}
    a, g = _requests(answer.get("requests")), _requests(gold["requests"])
    ops = lambda c: Counter(op for (op, _), n in c.items() for _ in range(n))  # noqa: E731
    pairs = lambda c: Counter((op, s) for (op, slots), n in c.items() for s in slots for _ in range(n))  # noqa: E731
    pa, pg = pairs(a), pairs(g)
    hit, total = sum((pa & pg).values()), sum(pa.values()) + sum(pg.values())
    res = {"valid": True, "operation": ops(a) == ops(g), "slots": a == g,
           "constraints": _strings(answer.get("constraints")) == set(gold["constraints"]),
           "missing_info": _strings(answer.get("missing_info")) == set(gold["missing_info"])}
    res["full"] = res["slots"] and res["constraints"] and res["missing_info"]  # equal requests imply equal operations
    res["slot_f1"] = 1.0 if total == 0 else 2 * hit / total
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--ids", default="", help="development only: writes to .cache, not to the study")
    a = ap.parse_args(argv)
    separate_cache("dev" if a.ids else "understanding")
    tasks, commit = load_tasks(), git_commit()
    if a.ids:
        tasks = [t for t in tasks if t["id"] in a.ids.split(",")]
    elif commit.endswith("-dirty") or any(t["review"]["verdict"] != "pass" for t in tasks):
        ap.error("commit khidma/ and tasks/, and finish the review, before a study run")
    out = (ROOT / ".cache" / "dev_understanding" if a.ids else ROOT / "eval" / "study" / "understanding") / f"{file_name(a.model)}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done, streak = finished(out), 0
    for t, trial in schedule(tasks, 1):
        if (t["id"], trial) in done:
            continue
        raw, error, tokens = "", None, 0
        try:
            r = chat(a.model, [{"role": "system", "content": prompt(t["domain"])}, {"role": "user", "content": t["opening"]}],
                     temperature=0.0, seed_tag=f"understand:{t['id']}")
            raw, tokens = r["content"], r["usage"].get("total_tokens", 0)
        except DailyQuota as e:
            print(e, flush=True)
            return 0
        except LLMError as e:
            error = str(e)
        s = score(first_json(raw), t["understanding_gold"])
        row = {"id": t["id"], "domain": t["domain"], "dialect": t["dialect"], "goal_id": t["goal_id"], "task_type": t["task_type"],
               "task_version": t["version"], "commit": commit, "date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "model": a.model, "runtime": os.getenv("RUNTIME", ""), "trial": trial, "temperature": 0.0, **s, "tokens": tokens, "error": error, "raw": raw}
        with out.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"{t['id']:<9} {'ERR' if error else 'full' if s['full'] else 'miss'} {[k for k in ('operation', 'slots', 'constraints', 'missing_info') if not s[k]]}", flush=True)
        streak = streak + 1 if error else 0
        if streak >= 3:
            print(f"stopping after 3 consecutive errors: {error[:200]}", flush=True)
            return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
