"""Goals (scripts/goals_<domain>.py) + fixed customer texts (scripts/customer_texts.py) -> tasks/<domain>.jsonl.

Each goal is emitted once per dialect. Goal, facts, DB, policy and expected result are shared; only the wording changes.
Reviews are read from tasks/reviews.json: {"<task id>": {"reviewer", "date", "verdict", "text_sha"}}.
A review counts only for the exact text it was given for.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from customer_texts import COMMON, DIALECTS, INFO, TEXTS  # noqa: E402

DOMAINS = ["retail", "clinic", "telecom"]
VERSION = "0.4"
REVIEWS = ROOT / "tasks" / "reviews.json"


def replies_for(goal: dict, i: int) -> dict:
    """All replies the customer can send in dialect i. `meaning` is the MSA text, shown to the chooser for every dialect."""
    out = {}
    for key, r in {**COMMON, **TEXTS[goal["goal_id"]]["replies"]}.items():
        out[key] = {"when": r["when"], "meaning": r["text"][2], "text": r["text"][i], "consent": r["consent"], "once": r["once"]}
    for label, value in goal["known_info"].items():
        if label in INFO:
            key, tpl = INFO[label]
            out[key] = {"when": f"the agent asks for the {key.replace('_', ' ')}", "meaning": tpl[2].format(v=value),
                        "text": tpl[i].format(v=value), "consent": False, "once": False}
    name = goal["persona"].split("،")[0]
    out["name"] = {"when": "the agent asks for the customer's name", "meaning": name, "text": name, "consent": False, "once": False}
    return out


def gold(goal: dict, domain: str) -> dict:
    """Understanding gold. missing_info follows from the schema: required slots the opening does not give."""
    ops = json.loads((ROOT / "khidma" / "domains" / domain / "understanding.json").read_text(encoding="utf-8"))["operations"]
    requests, constraints = TEXTS[goal["goal_id"]]["understanding"]
    missing = sorted({s for r in requests for s in ops[r["operation"]][1] if s not in r["slots"]})
    return {"requests": requests, "constraints": sorted(constraints), "missing_info": missing}


def text_sha(opening: str, replies: dict) -> str:
    return hashlib.sha256(json.dumps([opening, {k: v["text"] for k, v in sorted(replies.items())}], ensure_ascii=False).encode()).hexdigest()[:12]


def build(domain: str, reviews: dict) -> list[dict]:
    rows = []
    for g in importlib.import_module(f"goals_{domain}").GOALS:
        t = TEXTS[g["goal_id"]]
        for i, d in enumerate(DIALECTS):
            tid, replies = f"{g['goal_id']}-{d}", replies_for(g, i)
            sha = text_sha(t["opening"][i], replies)
            rv = reviews.get(tid, {})
            review = rv if rv.get("text_sha") == sha else {"reviewer": None, "date": None, "verdict": "pending", "text_sha": sha}
            rows.append({"id": tid, "domain": domain, "dialect": d, "task_type": t["task_type"], **g, "opening": t["opening"][i],
                         "replies": replies, "understanding_gold": gold(g, domain), "review": review, "version": VERSION})
    return rows


def main() -> None:
    reviews = json.loads(REVIEWS.read_text(encoding="utf-8")) if REVIEWS.exists() else {}
    for dom in DOMAINS:
        rows = build(dom, reviews)
        (ROOT / "tasks" / f"{dom}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
        print(f"{dom}: {len(rows)} tasks, {sum(r['review']['verdict'] == 'pass' for r in rows)} reviewed")


if __name__ == "__main__":
    main()
