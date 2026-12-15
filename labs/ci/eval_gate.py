# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""The release gate for the assistant: run the suite on golden v1 and fail when a critical failure mode gets worse.

    python ci/eval_gate.py --config A --write-baseline     # record the baseline (once, on the released version)
    python ci/eval_gate.py --config v3                     # gate a change: exit 1 if a critical mode regressed

Standard library only, so a CI runner needs nothing but Python. Without a model key (or with EVAL_STANDIN=1) the
answers come from the course's scripted stand-in; with a key, from the hosted model named in EVAL_MODEL.

A critical mode fails the gate when its pass rate drops below the baseline by more than the noise margin:
max(one item, 1.96 standard errors of the baseline rate). Other modes are reported, never blocking.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LABS))

import evalkit as K  # noqa: E402
import assistant  # noqa: E402
import assistant_suite as REF  # noqa: E402

Z = 1.959963984540054


def margin(p: float, n: int) -> float:
    """The noise margin for a pass rate p measured on n items, in rate units."""
    return max(1 / n, Z * math.sqrt(p * (1 - p) / n))


def verify_golden(path: Path, manifest: Path) -> dict:
    m = json.loads(manifest.read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != m["sha256"]:
        raise SystemExit(f"GATE ERROR: {path.name} does not match its manifest (sha256 {digest[:12]} != {m['sha256'][:12]}); "
                         "results on a changed golden set cannot be compared with the baseline")
    return m


def measure(config: str, golden: list[dict]) -> dict:
    traces = []
    for it in golden:
        t = assistant.answer(it["question"], config=config, trace_id=it["id"])
        t["item"] = it["id"]
        traces.append(t)
    return REF.suite().run(traces).by_mode()


def gate(current: dict, baseline: dict, critical: list[str]) -> list[dict]:
    rows = []
    for mode in sorted(set(baseline) | set(current)):
        b, c = baseline.get(mode), current.get(mode)
        if not b or not c:
            continue
        p0, n = b["pass_rate"], b["checked"]
        tol = margin(p0, n)
        floor = p0 - tol
        crit = mode in critical
        status = "ok" if c["pass_rate"] >= floor else ("FAIL" if crit else "warn")
        rows.append({"mode": mode, "critical": crit, "baseline": p0, "current": c["pass_rate"], "checked": c["checked"],
                     "margin": round(tol, 3), "floor": round(floor, 3), "status": status})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="A", help="the configuration under test: A, B or v3")
    ap.add_argument("--golden", default=str(LABS / "data" / "golden" / "golden_v1.jsonl"))
    ap.add_argument("--baseline", default=str(LABS / "ci" / "baseline.json"))
    ap.add_argument("--write-baseline", action="store_true", help="record this run as the baseline and exit 0")
    ap.add_argument("--log", default=None, help="where to write the run log (JSON); default ci/logs/<time>-<config>.json")
    a = ap.parse_args(argv)

    golden_path = Path(a.golden)
    manifest = verify_golden(golden_path, golden_path.with_name(golden_path.stem + ".manifest.json"))
    golden = K.read_jsonl(golden_path)
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    current = measure(a.config, golden)
    log = {"started": started, "config": a.config, "backend": K.backend(), "model": K.MODEL if K.backend() == "live" else "scripted stand-in",
           "golden": {"version": manifest["version"], "sha256": manifest["sha256"], "items": len(golden)}, "pass_rates": current}

    if a.write_baseline:
        Path(a.baseline).write_text(json.dumps({"config": a.config, "golden": log["golden"], "recorded": started,
                                                "backend": log["backend"], "pass_rates": current}, indent=1) + "\n",
                                    encoding="utf-8", newline="\n")
        print(f"baseline written: {a.baseline} ({a.config}, golden v{manifest['version']}, {len(golden)} items)")
        return 0

    base = json.loads(Path(a.baseline).read_text(encoding="utf-8"))
    if base["golden"]["sha256"] != manifest["sha256"]:
        print("GATE ERROR: the baseline was measured on another golden version; record a new baseline first")
        return 2
    rows = gate(current, base["pass_rates"], REF.CRITICAL)
    log["baseline"] = {"config": base["config"], "recorded": base["recorded"]}
    log["checks"] = rows
    failed = [r["mode"] for r in rows if r["status"] == "FAIL"]
    log["result"] = "fail" if failed else "pass"

    print(f"eval gate · config {a.config} against baseline {base['config']} · golden v{manifest['version']} "
          f"({len(golden)} items) · {log['backend']} · {started}")
    print(f"{'mode':<22}{'crit':>5}{'base':>8}{'now':>8}{'floor':>8}  status")
    for r in rows:
        print(f"{r['mode']:<22}{'yes' if r['critical'] else '':>5}{r['baseline']:>8.3f}{r['current']:>8.3f}{r['floor']:>8.3f}  {r['status']}")
    log_path = Path(a.log) if a.log else LABS / "ci" / "logs" / f"{started.replace(':', '')}-{a.config}.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"log: {log_path.relative_to(LABS) if log_path.is_relative_to(LABS) else log_path}")
    if failed:
        print("GATE FAILED: critical modes below their floor:", ", ".join(failed))
        return 1
    print("GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
