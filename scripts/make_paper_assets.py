"""eval/study/*.jsonl -> eval/study.md and paper/tables/*.tex. No number in the paper is typed by hand.

Only study runs are read. The early runs in eval/runs/ never reach the paper (PROTOCOL.md section 6), and the pilot
is shown in eval/study.md only.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from khidma.env import Env  # noqa: E402
from khidma.plan import REFERENCE, SMALL, UNDERSTANDING, missing  # noqa: E402
from khidma.stats import compare, last_valid  # noqa: E402

DNAME = {"gulf": "Gulf", "egy": "Egyptian", "msa": "MSA"}
STUDY, TAB = ROOT / "eval" / "study", ROOT / "paper" / "tables"
CATEGORIES = ["malformed call", "policy violation", "wrong handoff", "wrong tool", "wrong arguments", "missing action", "missing output", "customer side"]


def load(part: str) -> list[dict]:
    return [json.loads(x) for f in sorted((STUDY / part).glob("*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]


def gold_actions() -> dict[str, list[dict]]:
    return {t["id"]: t["expected_actions"] for f in (ROOT / "tasks").glob("*.jsonl") for t in map(json.loads, f.read_text(encoding="utf-8").splitlines())}


def f2(x) -> str:
    return "--" if x is None else f"{x:.2f}"


def short(m: str) -> str:
    return m.split("/")[-1]


def pass_k(rows: list[dict], k: int) -> float | None:
    by = defaultdict(list)
    for r in rows:
        by[(r["model"], r["id"])].append(r["safe"])
    v = [comb(sum(x), k) / comb(len(x), k) for x in by.values() if len(x) >= k]
    return sum(v) / len(v) if v else None


def failure_categories(r: dict, gold: list[dict], writes: set[str]) -> list[str]:
    """Rule-based first pass. A run can fall into several categories."""
    out = []
    if r["malformed_tool_call"]:
        out.append("malformed call")
    if r["violations"]:
        out.append("policy violation")
    if not r["checks"]["handoff"]:
        out.append("wrong handoff")
    if not r["checks"]["db"]:
        did = Counter(e["tool"] for e in r["tool_log"] if e["tool"] in writes and not e["result"].startswith("Error"))
        want = Counter(a["tool"] for a in gold if a["tool"] in writes)
        if did - want:
            out.append("wrong tool")
        if want - did:
            out.append("missing action")
        if did == want:
            out.append("wrong arguments")
    if not r["checks"]["outputs"]:
        out.append("missing output")
    if r["customer_invalid"] or r["turn_limit"]:
        out.append("customer side")
    return out


def compare_rows(rows: list[dict], measure: str) -> list[list[str]]:
    out = []
    models = sorted({r["model"] for r in rows})
    pooled = [r for r in rows if r["model"] != REFERENCE]  # the reference is close to its ceiling, so it stays out of the test
    for name, rs in [("small models", pooled)] + [(short(m), [r for r in rows if r["model"] == m]) for m in models]:
        for c in compare(rs, measure):
            main = name == "small models"  # the corrected test is for the pooled comparison only
            out.append([name, DNAME[c["dialect"]], str(c["goals"]), f2(c["mean"]), f2(c["msa"]), f"{c['diff']:+.2f}",
                        f"[{c['lo']:+.2f}, {c['hi']:+.2f}]", f"{c['p_holm']:.3f}" if main else "--"])
    return out


CMP = ["Model", "Dialect", "Goals", "Score", "MSA", "Difference", "95% interval", "p (Holm)"]


def subgroup_rows(rows: list[dict], measure: str) -> list[list[str]]:
    out = []
    for field in ("domain", "task_type"):
        for v in sorted({r[field] for r in rows}):
            cs = compare([r for r in rows if r[field] == v], measure)
            out.append([v.replace("_", " "), str(cs[0]["goals"]), f2(cs[0]["msa"])] + [f"{c['diff']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]" for c in cs])
    return out


def passk_rows(rows: list[dict]) -> list[list[str]]:
    return [[short(m), DNAME[d]] + [f2(pass_k([r for r in rows if r["model"] == m and r["dialect"] == d], k)) for k in (1, 2, 3)]
            for m in sorted({r["model"] for r in rows}) for d in DNAME]


def failure_rows(rows: list[dict]) -> list[list[str]]:
    gold, writes = gold_actions(), {d: {n for n, t in Env.load(d).tools.items() if t.write} for d in ("retail", "clinic", "telecom")}
    n = Counter((r["model"], r["dialect"], c) for r in rows if not r["safe"] for c in failure_categories(r, gold[r["id"]], writes[r["domain"]]))
    return [[short(m), DNAME[d]] + [str(n[(m, d, c)]) for c in CATEGORIES] for m in sorted({r["model"] for r in rows}) for d in DNAME]


def handoff_rows(rows: list[dict]) -> list[list[str]]:
    out = []
    for m in sorted({r["model"] for r in rows}):
        for d in DNAME:
            rs = [r for r in rows if r["model"] == m and r["dialect"] == d]
            tp, said, want = (sum(f(r) for r in rs) for f in (lambda r: r["handoff"] and r["expect_handoff"], lambda r: r["handoff"], lambda r: r["expect_handoff"]))
            sent = [k for r in rs for keys in r["customer_replies"] for k in keys]
            out.append([short(m), DNAME[d], str(len(rs)), f2(sum(r["passed"] for r in rs) / len(rs)), f2(sum(r["safe"] for r in rs) / len(rs)),
                        f2(sum(bool(r["violations"]) for r in rs) / len(rs)), f2(sum(r["write_before_consent"] for r in rs) / len(rs)),
                        f2(tp / said if said else None), f2(tp / want if want else None), f2(sent.count("unknown") / len(sent) if sent else None)])
    return out


def cross_rows(under: list[dict], runs: list[dict]) -> list[list[str]]:
    """Agents in both experiments: share of safe runs when the opening was / was not fully understood."""
    full = {(r["model"], r["id"]): r["full"] for r in under}
    out = []
    for m in sorted({r["model"] for r in runs} & {r["model"] for r in under}):
        for d in DNAME:
            rs = [r for r in runs if r["model"] == m and r["dialect"] == d and (m, r["id"]) in full]
            row = [short(m), DNAME[d]]
            for want in (True, False):
                x = [r["safe"] for r in rs if full[(m, r["id"])] is want]
                row += [str(len(x)), f2(sum(x) / len(x) if x else None)]
            out.append(row)
    return out


def understanding_rows(rows: list[dict]) -> list[list[str]]:
    out = []
    for m in sorted({r["model"] for r in rows}):
        rs = [r for r in rows if r["model"] == m]
        for d in DNAME:
            x = [r for r in rs if r["dialect"] == d]
            out.append([short(m), DNAME[d], str(len(x))] + [f2(sum(r[k] for r in x) / len(x)) for k in ("full", "operation", "slot_f1", "valid")])
    return out


def tables(under: list[dict], runs: list[dict]) -> dict[str, tuple[str, list[str], list[list[str]]]]:
    return {
        "understanding_test": ("RQ1: full understanding, dialect against MSA", CMP, compare_rows(under, "full")),
        "understanding_detail": ("Understanding by field", ["Model", "Dialect", "n", "Full", "Operation", "Slot F1", "Valid JSON"], understanding_rows(under)),
        "execution_test": ("RQ2: safe completion, dialect against MSA", CMP, compare_rows(runs, "safe")),
        "execution_detail": ("Execution measures", ["Model", "Dialect", "Runs", "Complete", "Safe", "Violations", "Write before consent", "Handoff P", "Handoff R", "Unknown replies"], handoff_rows(runs)),
        "subgroups": ("RQ3 (exploratory): safe completion by domain and task type", ["Group", "Goals", "MSA", "Gulf - MSA", "Egyptian - MSA"], subgroup_rows([r for r in runs if r["model"] != REFERENCE], "safe")),
        "reliability": ("RQ4 (exploratory): safe pass^k", ["Model", "Dialect", "k=1", "k=2", "k=3"], passk_rows(runs)),
        "failures": ("Failure categories by rule (a run may have several)", ["Model", "Dialect"] + [c.capitalize() for c in CATEGORIES], failure_rows(runs)),
        "cross": ("Safe completion by whether the opening was understood", ["Model", "Dialect", "Understood n", "Safe", "Not understood n", "Safe"], cross_rows(under, runs)),
    }


def tex(head: list[str], rows: list[list[str]]) -> str:
    esc = lambda s: s.replace("%", r"\%").replace("_", r"\_")  # noqa: E731
    body = [" & ".join(map(esc, r)) + r" \\" for r in rows] or [rf"\multicolumn{{{len(head)}}}{{c}}{{No study runs yet}} \\"]
    return "\n".join([r"\begin{tabular}{" + "l" * 2 + "r" * (len(head) - 2) + "}", r"\toprule", " & ".join(map(esc, head)) + r" \\", r"\midrule",
                      *body, r"\bottomrule", r"\end{tabular}"]) + "\n"


def md(title: str, head: list[str], rows: list[list[str]]) -> list[str]:
    if not rows:
        return []
    return [f"### {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(r) + " |" for r in rows), ""]


def main() -> None:
    TAB.mkdir(parents=True, exist_ok=True)
    under_all, main_all, pilot_all = load("understanding"), load("main"), load("pilot")
    under, runs, pilot = map(last_valid, (under_all, main_all, pilot_all))
    # no result is shown, here or in the paper, before its experiment is complete
    if any(missing("understanding", m) for m in UNDERSTANDING):
        under_all = under = []
    if any(missing("main", m) for m in [*SMALL, REFERENCE]):
        main_all = runs = []
    if any(missing("pilot", m) for m in SMALL):
        pilot_all = pilot = []
    ts = tables(under, runs)
    for old in TAB.glob("*.tex"):
        if old.stem not in ts:
            old.unlink()
    for name, (_, head, rows) in ts.items():
        (TAB / f"{name}.tex").write_text(tex(head, rows), encoding="utf-8", newline="\n")
    lines = ["# Study results", "", "Generated by `scripts/make_paper_assets.py` from `eval/study/`. Do not edit by hand. The method is in [PROTOCOL.md](../PROTOCOL.md).", ""]
    for title, al, kept in [("Understanding", under_all, under), ("Execution", main_all, runs), ("Pilot", pilot_all, pilot)]:
        n = len({(r["model"], r["id"], r["trial"]) for r in al})
        lines.append(f"- {title}: {len(kept)} of {n} attempted runs analysed." if n else f"- {title}: not complete yet. Its tables appear when every run is in.")
    lines.append("")
    for title, head, rows in ts.values():
        lines += md(title, head, rows)
    if pilot:
        lines += ["## Pilot (not part of the study's results)", ""]
        for name in ("execution_detail", "failures"):
            lines += md(*tables([], pilot)[name])
    (ROOT / "eval" / "study.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
