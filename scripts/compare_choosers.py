"""Give another model the exact turns of finished pilot dialogues and compare its reply choices with the recorded ones.

python scripts/compare_choosers.py --model gemma-4-31b-it --every 4     prints counts and every disagreement
No dialect is compared with another here.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from khidma.customer import Customer  # noqa: E402
from khidma.run import load_tasks  # noqa: E402

TASKS = {t["id"]: t for t in load_tasks()}


def turns(row: dict, model: str) -> list[dict]:
    """One entry per customer turn, each asked with the recorded history, so one early difference does not spread."""
    out, agent = [], [m["content"] for m in row["transcript"] if m["role"] == "agent"]
    history, used = [("customer", "opening message: states the request")], set()
    for text, keys in zip(agent, row["customer_replies"]):
        c = Customer(TASKS[row["id"]], model, row["trial"])
        history.append(("agent", text))
        c.turns, c.used = list(history), set(used)
        out.append({"id": row["id"], "agent": text, "old": keys, "customer": c})
        used.update(keys)
        history.append(("customer", ", ".join(keys)))
    return out


def ask(t: dict) -> dict:
    t0, c = time.time(), t.pop("customer")
    try:
        t["new"] = c._choose(c._cards())
    except Exception as e:  # noqa: BLE001
        t["error"] = str(e)[:200]
    return {**t, "invalid": c.invalid, "seconds": round(time.time() - t0, 1)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--every", type=int, default=4)
    a = ap.parse_args()
    rows = [json.loads(x) for f in sorted((ROOT / "eval" / "study" / "pilot").glob("*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines()]
    todo = [t for r in rows[::a.every] if not r["error"] for t in turns(r, a.model)]
    with ThreadPoolExecutor(6) as pool:
        res = list(pool.map(ask, todo))
    ok = [r for r in res if "new" in r]
    same = [r for r in ok if set(r["new"]) == set(r["old"])]
    secs = sorted(r["seconds"] for r in ok) or [0]
    print(f"RESULT {a.model}: {len(res)} turns, {len(res) - len(ok)} errors, {len(same)} same choice, {sum(r['invalid'] for r in ok)} unreadable, median {secs[len(secs) // 2]} s, slowest {secs[-1]} s")
    for r in res:
        if r not in same:
            print("DIFF " + json.dumps({**r, "agent": r["agent"][-350:]}, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
