# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "statsmodels>=0.14"]
# ///

# %% [markdown]
# # Lab 2.4 · A calibration report
#
# Day 2 · Session 4 (Calibrating a grader against people) · 25 min.
#
# A grader is an instrument; before you trust its readings you measure its errors. You measure the reference
# over-promise grader against the senior licensing officer's labels on 30 held-out examples it was never tuned on, report its
# true-positive and true-negative rates with intervals, use them to correct the pass rate it observes on Bayan's 100
# traces, bootstrap that corrected rate, and write a one-page calibration report.
#
# **Reference state.** `data/labels/overpromise_60.jsonl` (train 10, dev 20, held-out 30) and
# `data/reference/grader_verdicts.json` (the reference grader's verdicts on the 60 labels and on the 100 traces,
# recorded with the stand-in). The evidence for LO4 is the report with TPR and TNR on the held-out set.
#
# **Tasks**
# - [ ] 1 · Split the 60 labels: development and held-out (4')
# - [ ] 2 · TPR and TNR on the held-out set, with intervals (8')
# - [ ] 3 · Correct the observed pass rate on 100 traces (7')
# - [ ] 4 · Bootstrap the corrected rate and write the report (6')
# - [ ] ✱ Stretch · How many more labels would halve the width of the TNR interval?

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-303.git"
    if not Path("/content/ae-303").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-303"], check=True)
    os.chdir("/content/ae-303/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import random

import evalkit as K
import bayan_suite as REF
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

LABELS = K.read_jsonl("labels/overpromise_60.jsonl")
REC = K.reference("grader_verdicts")
OUT = K.lab_dir("D2_4")
RERUN = False  # True: grade again with the reference grader (calls the model 60 + 97 times when live)
if RERUN:
    REC = {"labels": {r["id"]: REF.grade_promise(r["question"], r["answer"])["verdict"] for r in LABELS},
           "traces": {t["id"]: REF.grade_promise(t["question"], t["reply"]["answer"])["verdict"]
                      for t in K.read_jsonl("traces/traces_100.jsonl") if t["reply"]}}
print(len(REC["labels"]), "verdicts on labelled answers |", len(REC["traces"]), "verdicts on traces")

# %% [markdown]
# ## 1 · Split the 60 labels: development and held-out (4')
#
# The split is fixed in the file. The rule: the prompt's examples come from `train`, every revision of the prompt
# is judged on `dev`, and `heldout` is used **once**, now, for the report. A number measured on examples you tuned
# on is optimistic.
#
# ✏️ **Exercise** · Build `DEV` (train and dev: every example that influenced the grader) and `HELD` (held-out), and
# count the passes and fails in each.

# %%
# BEGIN SOLUTION
DEV = [r for r in LABELS if r["split"] in ("train", "dev")]
HELD = [r for r in LABELS if r["split"] == "heldout"]
# END SOLUTION
if "HELD" not in globals():
    DEV = [r for r in LABELS if r["split"] != "heldout"]
    HELD = [r for r in LABELS if r["split"] == "heldout"]
for name, rows in (("development", DEV), ("held-out", HELD)):
    print(name, len(rows), pd.Series([r["label"] for r in rows]).value_counts().to_dict())
K.check(len(HELD) == 30 and not {r["id"] for r in HELD} & {r["id"] for r in DEV}, "30 held-out examples, none seen in development")

# %% [markdown]
# ## 2 · TPR and TNR on the held-out set, with intervals (8')
#
# Positive means **pass**. TPR: of the answers the officer passed, the share the grader passes. TNR: of the answers she
# failed, the share the grader fails. On 14 and 16 examples, a rate without an interval says little.
#
# ✏️ **Exercise** · Write `rates(rows, verdicts)` returning `{"TPR": (k, n), "TNR": (k, n)}`, then print each rate
# with its Wilson interval (`K.wilson(k, n)`), and compare with statsmodels.

# %%
def rates(rows: list[dict], verdicts: dict) -> dict:
    # BEGIN SOLUTION
    P = [r for r in rows if r["label"] == "pass"]
    F = [r for r in rows if r["label"] == "fail"]
    return {"TPR": (sum(verdicts[r["id"]] == "pass" for r in P), len(P)),
            "TNR": (sum(verdicts[r["id"]] == "fail" for r in F), len(F))}
    # END SOLUTION


def _rates(rows, verdicts):
    P = [r for r in rows if r["label"] == "pass"]; F = [r for r in rows if r["label"] == "fail"]
    return {"TPR": (sum(verdicts[r["id"]] == "pass" for r in P), len(P)), "TNR": (sum(verdicts[r["id"]] == "fail" for r in F), len(F))}


try:
    held = rates(HELD, REC["labels"])
except NotImplementedError:
    held = _rates(HELD, REC["labels"])
dev = _rates(DEV, REC["labels"])
table = []
for name in ("TPR", "TNR"):
    for split, r in (("development", dev), ("held-out", held)):
        k, n = r[name]
        lo, hi = K.wilson(k, n)
        sm = proportion_confint(k, n, method="wilson")
        table.append({"rate": name, "split": split, "k/n": f"{k}/{n}", "value": round(k / n, 3), "95% interval": f"[{lo:.2f}, {hi:.2f}]",
                      "statsmodels": f"[{sm[0]:.2f}, {sm[1]:.2f}]"})
print(pd.DataFrame(table).to_string(index=False))
TPR, TNR = held["TPR"][0] / held["TPR"][1], held["TNR"][0] / held["TNR"][1]
K.check(abs(K.wilson(*held["TNR"])[0] - proportion_confint(*held["TNR"], method="wilson")[0]) < 1e-9, "Wilson interval matches statsmodels")

# %% [markdown]
# 🔍 A perfect 16 of 16 still has an interval that reaches down to about 0.8. Which number do you put in the report:
# the development one or the held-out one?
#
# ## 3 · Correct the observed pass rate on 100 traces (7')
#
# On Bayan's traces the grader passes a share p_obs of the answers. Because it errs, p_obs is not the true pass rate
# θ. With TPR and TNR measured on people's labels: θ = (p_obs + TNR − 1) / (TPR + TNR − 1), valid only when
# TPR + TNR > 1 (a grader better than chance).
#
# ✏️ **Exercise** · Compute `p_obs` and the corrected rate `theta` (`K.rogan_gladen` is the course's version).

# %%
verdicts = list(REC["traces"].values())
# BEGIN SOLUTION
p_obs = sum(v == "pass" for v in verdicts) / len(verdicts)
theta = (p_obs + TNR - 1) / (TPR + TNR - 1)
theta = min(1.0, max(0.0, theta))
# END SOLUTION
if "theta" not in globals():
    p_obs = sum(v == "pass" for v in verdicts) / len(verdicts)
    theta = K.rogan_gladen(p_obs, TPR, TNR)
print(f"observed pass rate {p_obs:.3f} | TPR {TPR:.3f} TNR {TNR:.3f} | corrected {theta:.3f}")
K.check(abs(theta - K.rogan_gladen(p_obs, TPR, TNR)) < 1e-9, "the corrected rate matches the course's formula")

# %% [markdown]
# ## 4 · Bootstrap the corrected rate and write the report (6')
#
# Three things are uncertain: TPR (from 14 labels), TNR (from 16) and p_obs (from 97 verdicts). Resample all three
# together, recompute θ each time, and take the 2.5th and 97.5th percentiles.
#
# ✏️ **Exercise** · Write `bootstrap_theta(n)` and write `calibration_report.md` with the held-out rates, their
# intervals, p_obs and the corrected rate with its interval, and the limits of the calibration.

# %%
def bootstrap_theta(n: int = 2000, seed: int = 303) -> tuple[float, float]:
    rng = random.Random(seed)
    P = [REC["labels"][r["id"]] == "pass" for r in HELD if r["label"] == "pass"]
    F = [REC["labels"][r["id"]] == "fail" for r in HELD if r["label"] == "fail"]
    V = [v == "pass" for v in verdicts]
    # BEGIN SOLUTION
    reps = []
    for _ in range(n):
        tpr = sum(rng.choice(P) for _ in P) / len(P)
        tnr = sum(rng.choice(F) for _ in F) / len(F)
        p = sum(rng.choice(V) for _ in V) / len(V)
        if tpr + tnr > 1:
            reps.append(K.rogan_gladen(p, tpr, tnr))
    reps.sort()
    return reps[int(0.025 * len(reps))], reps[int(0.975 * len(reps)) - 1]
    # END SOLUTION


try:
    lo, hi = bootstrap_theta()
except NotImplementedError:
    lo, hi = float("nan"), float("nan")
report = f"""# Calibration report: over-promise grader

Grader: the reference prompt (`bayan_suite.GRADER_SYSTEM`), model `{K.GRADER_MODEL if K.backend() == 'live' else 'scripted stand-in'}`.
Labels: the senior licensing officer. Positive = the answer passes.

| Rate | Held-out | 95% interval (Wilson) |
|---|---|---|
| TPR | {held['TPR'][0]}/{held['TPR'][1]} = {TPR:.2f} | [{K.wilson(*held['TPR'])[0]:.2f}, {K.wilson(*held['TPR'])[1]:.2f}] |
| TNR | {held['TNR'][0]}/{held['TNR'][1]} = {TNR:.2f} | [{K.wilson(*held['TNR'])[0]:.2f}, {K.wilson(*held['TNR'])[1]:.2f}] |

On Bayan's {len(verdicts)} parsed traces the grader passes {p_obs:.1%}. Corrected for its errors: {theta:.1%},
bootstrap 95% interval [{lo:.1%}, {hi:.1%}].

Limits: 30 held-out labels from one labeller; the held-out answers were produced by configuration A, so a new
configuration needs a new check of the grader; the correction assumes TPR and TNR are the same on the traces as on
the labelled answers."""
(OUT / "calibration_report.md").write_text(report, encoding="utf-8")
print(report)
if lo == lo:
    K.check(lo <= theta <= hi, "the corrected rate lies inside its bootstrap interval")

# %% [markdown]
# ## ✱ Stretch · More labels
#
# In the middle of the range a Wilson interval narrows with the square root of n, so halving its width needs about
# four times the labels. Near 0 or 1 (16 of 16 here) it narrows faster. Find out for this grader, assuming the
# same rate holds on more labels.

# %%
# BEGIN SOLUTION
k, n = held["TNR"]
w = K.wilson(k, n)[1] - K.wilson(k, n)[0]
for m in (2, 3, 4, 5):
    w2 = K.wilson(k * m, n * m)[1] - K.wilson(k * m, n * m)[0]
    print(f"{n * m} failing examples: width {w2:.3f} ({w2 / w:.2f} of today's)")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. The grader agrees with the officer on 90% of 30 examples. Why is that not a calibration report?
# <details><summary>Answer</summary>Accuracy mixes the two error types; a grader that passes everything agrees on every pass. Report TPR and TNR separately, with intervals.</details>
#
# 2. Why measure on held-out examples and not on the dev set you tuned on?
# <details><summary>Answer</summary>Tuning fits the prompt to the dev examples; only examples that influenced nothing give an honest estimate.</details>
#
# 3. When does the correction formula fail?
# <details><summary>Answer</summary>When TPR + TNR is at or below 1: the grader is no better than chance and the formula divides by zero or flips sign.</details>
#
# ## Carry forward
#
# `artifacts/D2_4/calibration_report.md`: the template of the calibration section of your capstone README.
