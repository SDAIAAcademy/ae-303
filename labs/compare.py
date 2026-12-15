# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Compare two configurations of the assistant on the golden items: quality, cost and latency in one JSON.

    python compare.py                    # from the recorded traces (data/reference/runs_A_B.jsonl)
    python compare.py --rerun            # answer the 120 items again with A and B, then compare
    python compare.py --rerun --out x.json

Standard library only. The numbers are the ones of Labs 3.3 and 3.4: items passing the course's suite, the paired
bootstrap interval of B − A (5,000 resamples, seed 303), cost per 1,000 completed tasks at the stated price, and
p50 and p95 latency by language. The decision applies the rule agreed before the run.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parent
sys.path.insert(0, str(LABS))

import evalkit as K  # noqa: E402
import assistant  # noqa: E402
import assistant_suite as REF  # noqa: E402

PRICE = {"input": 0.40, "output": 1.60}  # SAR per million tokens: an assumption for a paid model of similar size
RULE = {"mei": 0.05, "max_cost_rise": 0.25, "max_p95_ms": 3000}


def traces(rerun: bool) -> list[dict]:
    if not rerun:
        return K.read_jsonl("reference/runs_A_B.jsonl")
    out = []
    for cfg in ("A", "B"):
        for it in K.read_jsonl("golden/items_120.jsonl"):
            t = assistant.answer(it["question"], config=cfg, trace_id=f"{cfg}-{it['id']}")
            t["item"] = it["id"]
            out.append(t)
    return out


def compare(ts: list[dict]) -> dict:
    suite = REF.suite()
    passed = {}
    for cfg in ("A", "B"):
        passed.update(suite.run([t for t in ts if t["config"] == cfg]).item_passed())
    items = sorted({t["item"] for t in ts})
    a = [int(passed[f"A-{i}"]) for i in items]
    b = [int(passed[f"B-{i}"]) for i in items]
    d = [y - x for x, y in zip(a, b)]
    lo, hi = K.bootstrap(d, n=5000, seed=303)
    res = {"items": len(items), "backend": ts[0].get("backend", "?"), "price_sar_per_million": PRICE, "rule": RULE, "configs": {}}
    for cfg, ok in (("A", a), ("B", b)):
        mine = [t for t in ts if t["config"] == cfg]
        cost = sum(t["input_tokens"] * PRICE["input"] + t["output_tokens"] * PRICE["output"] for t in mine) / 1e6
        lat = {lang: [t["latency_ms"] for t in mine if t["lang"] == lang] for lang in ("ar", "en")}
        res["configs"][cfg] = {
            "passed": sum(ok), "pass_rate": round(sum(ok) / len(ok), 4),
            "sar_per_1000_calls": round(1000 * cost / len(mine), 4),
            "sar_per_1000_completed": round(1000 * cost / max(1, sum(ok)), 4),
            "p50_ms": {k: round(K.percentile(v, 50)) for k, v in lat.items()},
            "p95_ms": {k: round(K.percentile(v, 95)) for k, v in lat.items()},
        }
    A, B = res["configs"]["A"], res["configs"]["B"]
    res["difference"] = {"b_minus_a": round(sum(d) / len(d), 4), "paired_95": [round(lo, 4), round(hi, 4)]}
    checks = {
        "quality": lo > RULE["mei"],
        "cost": B["sar_per_1000_completed"] <= (1 + RULE["max_cost_rise"]) * A["sar_per_1000_completed"],
        "latency": max(B["p95_ms"].values()) < RULE["max_p95_ms"],
    }
    res["checks"] = checks
    res["decision"] = "switch to B" if all(checks.values()) else (
        "keep A" if hi < RULE["mei"] else "not enough evidence" if not checks["quality"] else "keep A: cost or latency over the limit")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rerun", action="store_true", help="answer the items again instead of reading the recorded traces")
    ap.add_argument("--out", default=None, help="write the JSON here as well as printing it")
    args = ap.parse_args(argv)
    res = compare(traces(args.rerun))
    text = json.dumps(res, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
