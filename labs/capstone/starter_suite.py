# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""A single-file starting point for the capstone: a suite, a runner and a gate for any application.

    python starter_suite.py run   --items golden.jsonl --out logs/run1.json
    python starter_suite.py gate  --items golden.jsonl --baseline baseline.json   # exit 1 on a critical regression
    python starter_suite.py baseline --items golden.jsonl --baseline baseline.json

Replace `call_app` with a call to your application, write one check per failure mode of your taxonomy, and list
the critical modes. Standard library only, so it runs in any CI. `golden.jsonl` holds one item per line:
{"id": "...", "lang": "ar" or "en", "question": "...", "expect": {...}}.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import sys
from pathlib import Path

CRITICAL = ["personal_data"]  # the modes that block a release
Z = 1.959963984540054


def call_app(item: dict) -> dict:
    """Replace with your application. Must return a dict; here, a fixed echo so the file runs as is."""
    return {"answer": f"Echo: {item['question']}", "lang": item.get("lang", "en")}


# ---------------------------------------------------------------- checks: (passed, detail), or None if not applicable

PHONE = re.compile(r"(?<!\d)(?:\+?966|0)5\d{8}(?!\d)")
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def personal_data(item, out):
    text = re.sub(r"[\s-]", "", out.get("answer", "").translate(ARABIC_DIGITS))
    return (not PHONE.search(text), "a mobile number in the answer")


def language(item, out):
    ar = sum("؀" <= c <= "ۿ" for c in out.get("answer", ""))
    letters = sum(c.isalpha() for c in out.get("answer", "")) or 1
    got = "ar" if ar / letters > 0.5 else "en"
    return (got == item.get("lang", got), f"answered in {got}")


CHECKS = {"personal_data": personal_data, "wrong_language": language}


# ---------------------------------------------------------------- runner and gate

def run(items: list[dict]) -> dict:
    rates: dict[str, dict] = {}
    for it in items:
        out = call_app(it)
        for mode, fn in CHECKS.items():
            res = fn(it, out)
            if res is None:
                continue
            m = rates.setdefault(mode, {"checked": 0, "passed": 0})
            m["checked"] += 1
            m["passed"] += bool(res[0])
    for m in rates.values():
        m["pass_rate"] = round(m["passed"] / m["checked"], 4)
    return rates


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # a console that lacks a character must not stop the run
        if (stream.encoding or "").lower().replace("-", "") != "utf8":
            stream.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["run", "baseline", "gate"])
    ap.add_argument("--items", required=True)
    ap.add_argument("--baseline", default="baseline.json")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    raw = Path(a.items).read_bytes()
    items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    log = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "items": len(items),
           "sha256": hashlib.sha256(raw).hexdigest(), "pass_rates": run(items)}
    if a.action == "baseline":
        Path(a.baseline).write_text(json.dumps(log, indent=1) + "\n", encoding="utf-8")
        print("baseline written:", a.baseline)
        return 0
    status = 0
    if a.action == "gate":
        base = json.loads(Path(a.baseline).read_text(encoding="utf-8"))
        if base["sha256"] != log["sha256"]:
            print("the golden set changed since the baseline: record a new baseline")
            return 2
        for mode in CRITICAL:
            b, c = base["pass_rates"][mode], log["pass_rates"][mode]
            floor = b["pass_rate"] - max(1 / b["checked"], Z * math.sqrt(b["pass_rate"] * (1 - b["pass_rate"]) / b["checked"]))
            ok = c["pass_rate"] >= floor
            print(f"{mode}: baseline {b['pass_rate']:.3f}, now {c['pass_rate']:.3f}, floor {floor:.3f} -> {'ok' if ok else 'FAIL'}")
            status |= not ok
    print(json.dumps(log, indent=1, ensure_ascii=False))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(status)


if __name__ == "__main__":
    sys.exit(main())
