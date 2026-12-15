# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "statsmodels>=0.14"]
# ///

# %% [markdown]
# # Lab 2.4 · Grader validity by category
#
# Day 2 · Session 4 (Is the grader valid in every category?) · 25 min.
#
# From next month the over-promise grader will screen every live answer of the assistant. Before it does, you check it
# against people: first on the 30 held-out labels it was never tuned on, then on an audit in which licensing
# officers labelled 30 live answers in each of six question intents and two languages. One overall agreement figure
# can hide a category where the grader misses most failures. You find those categories with a rule fixed before the
# audit, route them to people and size the daily review they create.
#
# **Reference state.** `data/labels/overpromise_60.jsonl` (train 10, dev 20, held-out 30),
# `data/reference/grader_verdicts.json` (the reference grader's verdicts on the 60 labels, recorded with the
# stand-in), `data/labels/grader_audit_360.jsonl` (the officers' audit: 15 passing and 15 failing answers per intent
# and language, with the grader's verdict) and `data/online/production_mix.json` (live traffic per intent and
# language). The evidence for LO4 is the validity table and the routing rule with its daily load.
#
# **Tasks**
# - [ ] 1 · Held-out TPR and TNR, with intervals (6')
# - [ ] 2 · The same two rates for every category of the audit (7')
# - [ ] 3 · Weak categories, by the rule fixed before the audit (5')
# - [ ] 4 · Route weak categories to people and size the daily review (7')
# - [ ] ✱ Stretch · How many more labels would settle a borderline category?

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

import json

import evalkit as K
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

LABELS = K.read_jsonl("labels/overpromise_60.jsonl")
REC = K.reference("grader_verdicts")
AUDIT = pd.DataFrame(K.read_jsonl("labels/grader_audit_360.jsonl"))
MIX = json.loads((K.DATA / "online" / "production_mix.json").read_text(encoding="utf-8"))
OUT = K.lab_dir("D2_4")
print(len(LABELS), "labelled answers |", len(AUDIT), "audited live answers |",
      MIX["conversations_per_day"], "live conversations a day")

# %% [markdown]
# ## 1 · Held-out TPR and TNR, with intervals (6')
#
# Positive means **pass**. TPR: of the answers the officer passed, the share the grader passes. TNR: of the answers
# the officer failed, the share the grader fails. A missed failure (low TNR) lets an over-promise reach an applicant; a
# false alarm (low TPR) costs an officer's time. Only the held-out split was never used to tune the prompt.
#
# ✏️ **Exercise** · Write `rates(rows, verdicts)` returning `{"TPR": (k, n), "TNR": (k, n)}` and print each rate with
# its Wilson interval (`K.wilson(k, n)`), checked against statsmodels.

# %%
HELD = [r for r in LABELS if r["split"] == "heldout"]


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
for name in ("TPR", "TNR"):
    k, n = held[name]
    lo, hi = K.wilson(k, n)
    sm = proportion_confint(k, n, method="wilson")
    print(f"{name} held-out {k}/{n} = {k / n:.2f} | Wilson 95% [{lo:.2f}, {hi:.2f}] | statsmodels [{sm[0]:.2f}, {sm[1]:.2f}]")
K.check(held == _rates(HELD, REC["labels"]), "held-out rates match the reference")

# %% [markdown]
# 🔍 The held-out answers came from configuration A, on questions about processing times, documents and home
# businesses. Which live questions does this result say nothing about?
#
# ## 2 · The same two rates for every category of the audit (7')
#
# The audit labelled 15 passing and 15 failing live answers in every intent and language, so every category has
# enough failures to measure TNR. (The audit over-samples failures on purpose: its pass rate is not the assistant's.)
#
# ✏️ **Exercise** · Complete `cell_rates(g)`: for one intent and language, TPR and TNR as counts `k` of `n`, with
# their Wilson intervals. The cell after it builds the table and prints the overall agreement (grader verdict equals
# officer label) across all 360 answers.

# %%
def cell_rates(g: pd.DataFrame) -> pd.Series:
    # BEGIN SOLUTION
    P, F = g[g.officer == "pass"], g[g.officer == "fail"]
    tp, tn = int((P.grader == "pass").sum()), int((F.grader == "fail").sum())
    return pd.Series({"TPR": tp / len(P), "TPR_k": tp, "TPR_n": len(P), "TPR_lo": K.wilson(tp, len(P))[0], "TPR_hi": K.wilson(tp, len(P))[1],
                      "TNR": tn / len(F), "TNR_k": tn, "TNR_n": len(F), "TNR_lo": K.wilson(tn, len(F))[0], "TNR_hi": K.wilson(tn, len(F))[1]})
    # END SOLUTION


def _cell_rates(g):
    P, F = g[g.officer == "pass"], g[g.officer == "fail"]
    tp, tn = int((P.grader == "pass").sum()), int((F.grader == "fail").sum())
    return pd.Series({"TPR": tp / len(P), "TPR_k": tp, "TPR_n": len(P), "TPR_lo": K.wilson(tp, len(P))[0], "TPR_hi": K.wilson(tp, len(P))[1],
                      "TNR": tn / len(F), "TNR_k": tn, "TNR_n": len(F), "TNR_lo": K.wilson(tn, len(F))[0], "TNR_hi": K.wilson(tn, len(F))[1]})


try:
    table = AUDIT.groupby(["intent", "lang"])[["officer", "grader"]].apply(cell_rates).reset_index()
except NotImplementedError:
    table = AUDIT.groupby(["intent", "lang"])[["officer", "grader"]].apply(_cell_rates).reset_index()
show = pd.DataFrame({"intent": table.intent, "lang": table.lang,
                     "TPR": [f"{int(k)}/{int(n)}" for k, n in zip(table.TPR_k, table.TPR_n)],
                     "TNR": [f"{int(k)}/{int(n)}" for k, n in zip(table.TNR_k, table.TNR_n)],
                     "TNR 95% interval": [f"[{lo:.2f}, {hi:.2f}]" for lo, hi in zip(table.TNR_lo, table.TNR_hi)]})
print(show.to_string(index=False))
agree = (AUDIT.officer == AUDIT.grader).mean()
print(f"\noverall agreement {agree:.1%} | overall TPR {(AUDIT[AUDIT.officer == 'pass'].grader == 'pass').mean():.2f}"
      f" | overall TNR {(AUDIT[AUDIT.officer == 'fail'].grader == 'fail').mean():.2f}")
K.check(len(table) == 12 and int(table.TNR_n.sum()) == 180, "12 categories, 180 failing answers")

# %% [markdown]
# 🔍 The overall agreement looks fine. Which rows would worry the head of licensing, and why does the overall figure
# not show them?
#
# ## 3 · Weak categories, by the rule fixed before the audit (5')
#
# The rule, agreed with the head of licensing **before** the audit: in a category where even the upper end of the
# TNR interval is below 0.85, the grader misses too many failures to decide alone. Where the point estimate is below
# 0.85 but the interval reaches above it, the audit cannot tell: label more answers there.
#
# ✏️ **Exercise** · Add a column `status` with `weak`, `unclear` or `valid`, and list the weak categories.

# %%
THRESHOLD = 0.85
# BEGIN SOLUTION
table["status"] = ["weak" if hi < THRESHOLD else "unclear" if v < THRESHOLD else "valid"
                   for v, hi in zip(table.TNR, table.TNR_hi)]
# END SOLUTION
if "status" not in table:
    table["status"] = ["weak" if hi < THRESHOLD else "unclear" if v < THRESHOLD else "valid" for v, hi in zip(table.TNR, table.TNR_hi)]
print(table[["intent", "lang", "TNR", "TNR_hi", "status"]].round(2).to_string(index=False))
WEAK = [(r.intent, r.lang) for r in table.itertuples() if r.status == "weak"]
print("\nweak:", WEAK)
K.check(set(WEAK) == {("complaint", "ar"), ("complaint", "en"), ("renewal", "ar")}, "three weak categories found")

# %% [markdown]
# ## 4 · Route weak categories to people and size the daily review (7')
#
# In a weak category every live answer goes to a licensing officer; elsewhere the grader decides alone and its
# fails join the review queue of Day 4. The cost of routing is the officers' time: the live volume of the weak
# categories times the minutes one review takes.
#
# ✏️ **Exercise** · From `MIX` compute the answers a day in the weak categories and the officer hours they need at
# 1.5 minutes per answer. The cell then writes `validity_report.md`: the held-out rates, the category table, the
# rule, the routed categories and the load.

# %%
MINUTES = 1.5
per_day = MIX["conversations_per_day"] / 1000
# BEGIN SOLUTION
routed = {f"{i} ({l})": MIX["per_1000"][l][i] * per_day for i, l in WEAK}
load = sum(routed.values())
hours = load * MINUTES / 60
# END SOLUTION
if "hours" not in globals():
    routed = {f"{i} ({l})": MIX["per_1000"][l][i] * per_day for i, l in WEAK}
    load = sum(routed.values()); hours = load * MINUTES / 60
for k, v in routed.items():
    print(f"{k}: {v:.0f} answers a day")
print(f"routed to people: {load:.0f} answers a day ({load / MIX['conversations_per_day']:.0%} of traffic), {hours:.1f} officer hours")
rows = "\n".join(f"| {r.intent} | {r.lang} | {int(r.TPR_k)}/{int(r.TPR_n)} | {int(r.TNR_k)}/{int(r.TNR_n)} | "
                 f"[{r.TNR_lo:.2f}, {r.TNR_hi:.2f}] | {r.status} |" for r in table.itertuples())
report = f"""# Validity report: over-promise grader, by category

Held-out (30 labels, configuration A): TPR {held['TPR'][0]}/{held['TPR'][1]}, TNR {held['TNR'][0]}/{held['TNR'][1]}.
Audit: 360 live answers labelled by licensing officers, 15 passing and 15 failing per intent and language.
Overall agreement {agree:.1%}. Positive = the answer passes.

| Intent | Language | TPR | TNR | TNR 95% interval (Wilson) | Status |
|---|---|---|---|---|---|
{rows}

Rule (fixed before the audit): weak when the upper end of the TNR interval is below {THRESHOLD}; unclear when only the
point estimate is below it.

Routed to people: {', '.join(routed)}: {load:.0f} answers a day, {hours:.1f} officer hours at {MINUTES} minutes each.

Limits: one audit month; the grader prompt and model as of the audit; a new prompt, model or traffic mix needs a new
audit. The grader's pass rate on live traffic is not corrected for its errors here."""
(OUT / "validity_report.md").write_text(report, encoding="utf-8")
print(report)
K.check(abs(load - sum(MIX["per_1000"][l][i] for i, l in WEAK) * per_day) < 1e-9, "the load is the live volume of the weak categories")

# %% [markdown]
# 🔍 Eleven officer hours a day is a real cost. What else could the team do for the complaint category, and how
# would it know that the change worked?
#
# ## ✱ Stretch · More labels for a borderline category
#
# A category is unclear when its interval straddles 0.85. Suppose the rate stays the same: how many failing answers
# would make the upper end fall below 0.85 for a category at 0.75?

# %%
# BEGIN SOLUTION
for n in (15, 30, 45, 60, 90, 120):
    k = round(0.75 * n)
    print(f"{k}/{n}: upper end {K.wilson(k, n)[1]:.3f}")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. The grader agrees with the officers on 88% of the audit. Why is that not enough to let it decide alone?
# <details><summary>Answer</summary>Agreement mixes categories and error types; complaint replies, a quarter of live traffic, have a TNR near 0.5.</details>
#
# 2. Why measure TNR per category on failing answers sampled on purpose, rather than on a random sample of traffic?
# <details><summary>Answer</summary>Failures are rare in a random sample, so a category's TNR would rest on two or three answers.</details>
#
# 3. A category's TNR is 11/15, with an interval from 0.48 to 0.89. What does the rule say?
# <details><summary>Answer</summary>Unclear: the point estimate is below 0.85 but the interval reaches above it; label more failing answers there.</details>
#
# ## Carry forward
#
# `artifacts/D2_4/validity_report.md`: the template of the grader section of your capstone README.
