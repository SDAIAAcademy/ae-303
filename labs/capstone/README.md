# Capstone: an evaluation suite and its release gate

You build, for one application of your choice, what the course built for the office's assistant: an error analysis, a suite of
checks, a calibrated model grader, a statistical comparison, and a gate in continuous integration. You may use the course's
assistant itself, or an application you work on (with synthetic or permitted data only).

## What you submit

A link to a public GitHub repository whose README reports results from **at least two measured runs**, and which
holds:

| Folder or file | What it holds |
|---|---|
| `README.md` | Start from [`README_TEMPLATE.md`](README_TEMPLATE.md): the application, the failure taxonomy, the results per failure mode with intervals (sliced by language where the application has more than one), the calibration, the gate, the limits, and one re-run command |
| `taxonomy.json` | At least five failure modes, each with a definition (in and out), three example ids and a count |
| `suite/` | The checks: code-based where a program can decide, one model grader with binary criteria where it cannot |
| `calibration.md` | The grader's TPR and TNR on held-out labels and per category, with intervals, and the categories routed to people |
| `ci/` | The gate script, its baseline, and the workflow file in `.github/workflows/` |
| `logs/` | Run logs with timestamps: at least two measured runs, one passing and one failing gate run |

[`starter_suite.py`](starter_suite.py) is a single-file starting point: a suite, a runner and a gate for any
application you can call from Python. Copy it, replace `call_app`, and grow it.

## How it is scored

| Criterion | Weight | What earns the marks |
|---|---|---|
| Working suite | 25 | Checks run unattended, return per-mode pass rates, and exit non-zero on failure |
| Error analysis | 25 | A taxonomy built from read traces, with definitions a second reader can apply and counts |
| Calibration and statistics | 20 | Grader TPR and TNR on held-out labels and per category with intervals; comparisons with paired intervals and a stated minimum effect |
| Release gate | 20 | Per-critical-mode thresholds with a noise margin; one passing and one failing run in the logs |
| Reproducibility | 10 | One command reproduces the README's numbers; golden set versioned with a hash |

## The defence

Eight minutes, then four of questions. You re-run one evaluator live, and you explain a failure the assessor picks
from your logs: what it is, which check caught it, and what you would change.

## Plan it in Lab 4.4

Lab 4.4 writes your plan from [`PLAN_TEMPLATE.md`](PLAN_TEMPLATE.md): the application, the failure modes you expect,
where the traces and labels come from, the grader, the minimum effect of interest and the critical modes of the gate.
