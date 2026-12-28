"""Goal-level paired analysis (PROTOCOL.md section 7). The unit is the goal; trials and models are averaged first."""
from __future__ import annotations

from collections import defaultdict

import numpy as np

DIALECTS = ("gulf", "egy", "msa")


def last_valid(rows: list[dict]) -> list[dict]:
    """One row per (model, id, trial), errors removed. Then a trial stays only if all three dialects of the goal finished."""
    ok = {(r["model"], r["id"], r["trial"]): r for r in rows if r["error"] is None}
    blocks = defaultdict(list)
    for r in ok.values():
        blocks[(r["model"], r["goal_id"], r["trial"])].append(r)
    return [r for b in blocks.values() if {r["dialect"] for r in b} == set(DIALECTS) for r in b]


def goal_means(rows: list[dict], measure: str) -> dict[tuple[str, str], dict[str, float]]:
    """(domain, goal) -> dialect -> mean. Each model counts equally, whatever its number of trials."""
    cell = defaultdict(list)
    for r in rows:
        cell[(r["domain"], r["goal_id"], r["dialect"], r["model"])].append(float(r[measure]))
    per = defaultdict(list)
    for (dom, g, d, _), v in cell.items():
        per[(dom, g, d)].append(sum(v) / len(v))
    out = defaultdict(dict)
    for (dom, g, d), v in per.items():
        out[(dom, g)][d] = sum(v) / len(v)
    return dict(out)


def bootstrap_ci(diffs: np.ndarray, strata: list[str], n: int = 10_000, seed: int = 2027) -> tuple[float, float]:
    rng, total = np.random.default_rng(seed), np.zeros(n)
    s = np.array(strata)
    for dom in sorted(set(strata)):
        x = diffs[s == dom]
        means = x[rng.integers(0, len(x), size=(n, len(x)))].mean(1)
        if len(x) > 1:  # resampling a small group understates its spread by sqrt((k-1)/k)
            means = x.mean() + (means - x.mean()) * np.sqrt(len(x) / (len(x) - 1))
        total += means * len(x)
    lo, hi = np.percentile(total / len(diffs), [2.5, 97.5])
    return float(lo), float(hi)


def sign_flip_p(diffs: np.ndarray, n: int = 10_000, seed: int = 2027) -> float:
    """Two-sided. Exact for up to 13 goals, otherwise random sign flips."""
    k = len(diffs)
    if k <= 13:
        signs = 1 - 2 * ((np.arange(2 ** k)[:, None] >> np.arange(k)) & 1)
        return float((np.abs(signs @ diffs) >= abs(diffs.sum()) - 1e-9).mean())
    signs = np.random.default_rng(seed).choice([-1, 1], size=(n, k))
    return float(((np.abs(signs @ diffs) >= abs(diffs.sum()) - 1e-9).sum() + 1) / (n + 1))


def holm(ps: list[float]) -> list[float]:
    order, out, worst = sorted(range(len(ps)), key=lambda i: ps[i]), [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = worst
    return out


def compare(rows: list[dict], measure: str) -> list[dict]:
    """Gulf - MSA and Egyptian - MSA, with interval, p and Holm-corrected p. Rows must come from last_valid()."""
    means = goal_means(rows, measure)
    keys = sorted(k for k, v in means.items() if set(v) == set(DIALECTS))
    if not keys:
        return []
    out = []
    for d in ("gulf", "egy"):
        diffs = np.array([means[k][d] - means[k]["msa"] for k in keys])
        lo, hi = bootstrap_ci(diffs, [k[0] for k in keys])
        out.append({"dialect": d, "goals": len(keys), "mean": float(np.mean([means[k][d] for k in keys])),
                    "msa": float(np.mean([means[k]["msa"] for k in keys])), "diff": float(diffs.mean()), "lo": lo, "hi": hi, "p": sign_flip_p(diffs)})
    for r, p in zip(out, holm([r["p"] for r in out])):
        r["p_holm"] = p
    return out
