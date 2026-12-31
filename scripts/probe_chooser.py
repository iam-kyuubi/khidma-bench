"""Development probe: why some turns never get a reply from the chooser. Prints time and length for the stuck turns and a few normal ones."""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from khidma import customer as C  # noqa: E402
from khidma.run import load_tasks  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
TASKS = {t["id"]: t for t in load_tasks()}
URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"


def body(row):
    """The request for the turn after the recorded replies (the one that got stuck in an error row)."""
    got = {}
    C.chat = lambda model, messages, **k: got.setdefault("m", messages) and {"content": '{"replies": ["end"]}', "usage": {}}
    c, agent = C.Customer(TASKS[row["id"]], "m", 0), [m["content"] for m in row["transcript"] if m["role"] == "agent"]
    n = len(row["customer_replies"]) if row["error"] else len(agent) - 2
    c.turns.append(("customer", "opening message: states the request"))
    for i in range(n + 1):
        c.turns.append(("agent", agent[i]))
        if i < n:
            c.used.update(row["customer_replies"][i])
            c.turns.append(("customer", ", ".join(row["customer_replies"][i])))
    c._choose(c._cards())
    return got["m"]


def call(x):
    name, messages, extra = x
    t0 = time.time()
    for _ in range(4):
        try:
            r = httpx.post(URL, json={"model": "gemma-4-26b-a4b-it", "messages": messages, **extra}, timeout=230,
                           headers={"Authorization": f"Bearer {os.environ['GEMINI_API_KEY']}"})
        except httpx.HTTPError as e:
            return f"{name} {extra} {type(e).__name__} {time.time() - t0:.0f}s"
        if r.status_code not in (429, 500, 503):
            break
        time.sleep(15)
        t0 = time.time()
    if r.status_code != 200:
        return f"{name} {extra} HTTP {r.status_code} {r.text[:200]!r}"
    d = r.json()
    ch = d["choices"][0]
    return f"{name} {extra} {time.time() - t0:.0f}s {ch['finish_reason']} {d.get('usage')} tail={(ch['message'].get('content') or '')[-160:]!r}"


rows = [json.loads(x) for f in sorted((ROOT / "eval" / "study" / "pilot").glob("*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines()]
stuck = [r for r in rows if r["error"] and "ReadTimeout" in r["error"]]
normal = [r for r in rows if not r["error"] and len(r["customer_replies"]) > 3][::18]
todo = [(f"STUCK {r['id']} {len(r['customer_replies'])}", body(r), e) for r in stuck
        for e in ({"temperature": 0, "max_tokens": 4096}, {"temperature": 0.7, "max_tokens": 4096}, {"temperature": 0, "max_tokens": 4096, "reasoning_effort": "minimal"})]
todo += [(f"normal {r['id']}", body(r), {"temperature": 0, "max_tokens": 4096}) for r in normal]
with ThreadPoolExecutor(6) as pool:
    for line in pool.map(call, todo):
        print("PROBE", line, flush=True)
