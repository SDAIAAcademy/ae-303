# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "scipy>=1.13", "statsmodels>=0.14"]
# ///

# %% [markdown]
# # Lab 3.3 · A paired bootstrap
#
# Day 3 · Session 3 (Is B better than A) · 25 min.
#
# The platform engineer proposes configuration B: prompt v2, four passages instead of three, and a reranker that drops superseded
# documents. The head of licensing will switch only if B is better by at least **5 points** of items passing the suite: that is the
# minimum effect of interest, stated before anyone looks at results. You run A and B on the same 120 golden items,
# pair the results, and decide with an interval.
#
# **Reference state.** `data/golden/items_120.jsonl`, `bayan.answer(question, config)`, the course's suite
# (`bayan_suite.suite()`), and `data/reference/runs_A_B.jsonl` (the 240 traces recorded with the stand-in). The
# evidence for LO6 is the interval and the decision.
#
# **Tasks**
# - [ ] 1 · Run A and B on the same 120 items (6')
# - [ ] 2 · Paired differences and the bootstrap interval (8')
# - [ ] 3 · The unpaired interval, for comparison (5')
# - [ ] 4 · Compare with the minimum effect and decide (6')
# - [ ] ✱ Stretch · McNemar's test on the same pairs with statsmodels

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
import bayan
import bayan_suite as REF
import pandas as pd
from scipy import stats

ITEMS = K.read_jsonl("golden/items_120.jsonl")
MEI = 0.05  # the minimum effect of interest, fixed before the run
print(len(ITEMS), "golden items | minimum effect of interest:", f"{MEI:.0%}", "| backend:", K.backend())

# %% [markdown]
# ## 1 · Run A and B on the same 120 items (6')
#
# Same items, same order, same suite: only the configuration changes. With the stand-in this is free; with a live
# model it is 240 calls, so the notebook reads the recorded traces unless you set `RERUN = True`.
#
# ✏️ **Exercise** · Grade both runs with the suite and build one row per item with `A` and `B` (1 if the item
# passes every applicable check, else 0).

# %%
RERUN = K.backend() == "standin"  # free with the stand-in; set True with a live key to measure your own model
if RERUN:
    traces = []
    for cfg in ("A", "B"):
        for it in ITEMS:
            t = bayan.answer(it["question"], config=cfg, trace_id=f"{cfg}-{it['id']}")
            t["item"] = it["id"]
            traces.append(t)
else:
    traces = K.read_jsonl("reference/runs_A_B.jsonl")
suite = REF.suite()
# BEGIN SOLUTION
passed = {cfg: suite.run([t for t in traces if t["config"] == cfg]).item_passed() for cfg in ("A", "B")}
pairs = pd.DataFrame([{"item": it["id"], "lang": it["lang"], "intent": it["intent"],
                       "A": int(passed["A"][f"A-{it['id']}"]), "B": int(passed["B"][f"B-{it['id']}"])} for it in ITEMS])
# END SOLUTION
if "pairs" not in globals():
    passed = {cfg: suite.run([t for t in traces if t["config"] == cfg]).item_passed() for cfg in ("A", "B")}
    pairs = pd.DataFrame([{"item": it["id"], "lang": it["lang"], "intent": it["intent"],
                           "A": int(passed["A"][f"A-{it['id']}"]), "B": int(passed["B"][f"B-{it['id']}"])} for it in ITEMS])
print(f"A passes {pairs.A.sum()} of {len(pairs)} ({pairs.A.mean():.1%}) | B passes {pairs.B.sum()} ({pairs.B.mean():.1%})")
print(pd.crosstab(pairs.A, pairs.B, rownames=["A"], colnames=["B"]))
K.check(len(pairs) == 120, "120 paired items")

# %% [markdown]
# 🔍 Most items agree: both pass or both fail. Only the discordant items (one passes, the other fails) carry
# information about the difference. How many are there?
#
# ## 2 · Paired differences and the bootstrap interval (8')
#
# Pairing removes the variation between items (some questions are hard for any configuration). Resample **items**
# with replacement, keep each item's A and B together, and recompute the mean difference B − A.
#
# ✏️ **Exercise** · Write `paired_bootstrap(a, b, n, seed)` returning the 95% percentile interval of mean(b − a).

# %%
def paired_bootstrap(a: list[int], b: list[int], n: int = 5000, seed: int = 303) -> tuple[float, float]:
    rng = random.Random(seed)
    d = [y - x for x, y in zip(a, b)]
    # BEGIN SOLUTION
    reps = sorted(sum(d[rng.randrange(len(d))] for _ in d) / len(d) for _ in range(n))
    return K.percentile(reps, 2.5), K.percentile(reps, 97.5)
    # END SOLUTION


try:
    paired = paired_bootstrap(list(pairs.A), list(pairs.B))
except NotImplementedError:
    d = list(pairs.B - pairs.A)
    paired = K.bootstrap(d, n=5000)
diff = (pairs.B - pairs.A).mean()
print(f"B − A = {diff:+.3f}, paired 95% interval [{paired[0]:+.3f}, {paired[1]:+.3f}]")
sp = stats.bootstrap(((pairs.B - pairs.A).to_numpy(),), lambda x, axis: x.mean(axis=axis), n_resamples=5000,
                     method="percentile", random_state=303).confidence_interval
print(f"SciPy, same method:          [{sp.low:+.3f}, {sp.high:+.3f}]")
K.check(abs(sp.low - paired[0]) < 0.02 and abs(sp.high - paired[1]) < 0.02, "the interval agrees with SciPy within resampling noise")

# %% [markdown]
# ## 3 · The unpaired interval, for comparison (5')
#
# Treat A and B as two separate samples: resample A's 120 results and B's 120 results independently. The point
# estimate does not change; the width does.
#
# ✏️ **Exercise** · Compute the unpaired interval and compare its width with the paired one.

# %%
rng = random.Random(303)
a, b = list(pairs.A), list(pairs.B)
# BEGIN SOLUTION
reps = sorted(sum(rng.choice(b) for _ in b) / len(b) - sum(rng.choice(a) for _ in a) / len(a) for _ in range(5000))
unpaired = (K.percentile(reps, 2.5), K.percentile(reps, 97.5))
# END SOLUTION
if "unpaired" not in globals():
    reps = sorted(sum(rng.choice(b) for _ in b) / len(b) - sum(rng.choice(a) for _ in a) / len(a) for _ in range(5000))
    unpaired = (K.percentile(reps, 2.5), K.percentile(reps, 97.5))
w_p, w_u = paired[1] - paired[0], unpaired[1] - unpaired[0]
print(f"paired   [{paired[0]:+.3f}, {paired[1]:+.3f}]  width {w_p:.3f}")
print(f"unpaired [{unpaired[0]:+.3f}, {unpaired[1]:+.3f}]  width {w_u:.3f}  ({w_u / w_p:.2f} times wider)")
K.check(w_p < w_u, "pairing narrows the interval")

# %% [markdown]
# ## 4 · Compare with the minimum effect and decide (6')
#
# The rule, written before the run: switch to B if the whole interval lies above +5 points; keep A if the whole
# interval lies below +5 points; otherwise the evidence is not enough, and you say what more data would settle it.
#
# ✏️ **Exercise** · Write `decide(lo, hi, mei)` and apply it; then split the difference by language.

# %%
def decide(lo: float, hi: float, mei: float = MEI) -> str:
    # BEGIN SOLUTION
    if lo > mei:
        return "switch to B: the whole interval is above the minimum effect"
    if hi < mei:
        return "keep A: B is not better by the minimum effect"
    return "not enough evidence: the interval contains the minimum effect"
    # END SOLUTION


try:
    verdict = decide(*paired)
except NotImplementedError:
    verdict = ("switch to B" if paired[0] > MEI else "keep A" if paired[1] < MEI else "not enough evidence")
print("decision:", verdict)
by_lang = []
for lang, g in pairs.groupby("lang"):
    try:
        lo, hi = paired_bootstrap(list(g.A), list(g.B))
    except NotImplementedError:
        lo, hi = K.bootstrap(list(g.B - g.A), n=5000)
    by_lang.append({"lang": lang, "items": len(g), "A": round(g.A.mean(), 3), "B": round(g.B.mean(), 3),
                    "B − A": round((g.B - g.A).mean(), 3), "95% interval": f"[{lo:+.3f}, {hi:+.3f}]"})
print(pd.DataFrame(by_lang).to_string(index=False))
result = {"items": len(pairs), "A": int(pairs.A.sum()), "B": int(pairs.B.sum()), "diff": round(diff, 4),
          "paired": [round(x, 4) for x in paired], "unpaired": [round(x, 4) for x in unpaired], "mei": MEI, "decision": verdict}
import json
(K.lab_dir("D3_3") / "comparison.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
K.check(verdict.startswith(("switch", "keep", "not enough")), "a decision against the minimum effect")

# %% [markdown]
# 🔍 The language slices have wider intervals than the total. Would you decide per language on 120 items? What
# sample size would you need?
#
# ## ✱ Stretch · McNemar's test
#
# McNemar's exact test uses only the discordant pairs: is "B passes, A fails" more common than the reverse? It
# answers "is there any difference", not "is the difference at least 5 points"; compare what it tells the head of licensing with
# what the interval tells her.

# %%
# BEGIN SOLUTION
from statsmodels.stats.contingency_tables import mcnemar

t = pd.crosstab(pairs.A, pairs.B).reindex(index=[0, 1], columns=[0, 1], fill_value=0).to_numpy()
res = mcnemar(t, exact=True)
print(f"discordant: A only {t[1][0]}, B only {t[0][1]} | exact McNemar p = {res.pvalue:.4f}")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. B beats A by 3 points and the 95% interval is [−1, +7]. What do you report?
# <details><summary>Answer</summary>Not enough evidence: the interval contains zero and the minimum effect. Report the interval and the sample size that would settle it.</details>
#
# 2. Why is the paired interval narrower than the unpaired one?
# <details><summary>Answer</summary>Each item is its own control: the difficulty of an item affects A and B alike and cancels in the difference.</details>
#
# 3. Why fix the minimum effect before the run?
# <details><summary>Answer</summary>Chosen after seeing results, any threshold can be made to fit the result you wanted.</details>
#
# ## Carry forward
#
# `artifacts/D3_3/comparison.json`: the quality half of the comparison table in Lab 3.4 and the memo of Lab 4.4.
