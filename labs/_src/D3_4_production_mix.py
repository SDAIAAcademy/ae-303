# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 3.4 · Weighted to the traffic applicants send
#
# Day 3 · Session 4 (Slices and the production mix) · 25 min.
#
# On the 120 golden items B passes 12.5 points more than A. But the golden set was written to cover every intent,
# not to match live traffic: it is 42% Arabic, while 68% of live conversations are in Arabic, and complaints and
# renewals fill half of the live day. You compute pass rates per language and intent, weight them by the
# production mix, and apply the decision rule the head of licensing agreed before the run, with cost and latency
# as columns of the same table.
#
# **Reference state.** `data/reference/runs_A_B.jsonl` (the 240 traces of Lab 3.3, with token counts and latency),
# `data/golden/items_120.jsonl`, `data/online/production_mix.json` and the course's suite. The free models used in
# this course cost nothing; the price below is an **assumption** for a paid model of the same size. The evidence for
# LO6 is the decision table on both mixes.
#
# **Tasks**
# - [ ] 1 · Pass rate per slice for A and B (6')
# - [ ] 2 · Golden mix against production mix (4')
# - [ ] 3 · Reweight both configurations to the production mix (7')
# - [ ] 4 · One decision table and the rule (8')
# - [ ] ✱ Stretch · An interval for the reweighted gain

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
import random

import evalkit as K
import assistant_suite as REF
import pandas as pd

TRACES = K.read_jsonl("reference/runs_A_B.jsonl")
INTENT = {i["id"]: i["intent"] for i in K.read_jsonl("golden/items_120.jsonl")}
MIX = json.loads((K.DATA / "online" / "production_mix.json").read_text(encoding="utf-8"))
PRICE = {"input": 0.40, "output": 1.60}  # SAR per million tokens: an assumption; replace with your provider's prices
MEI = 0.05  # the minimum effect of interest, fixed before the run
suite = REF.suite()
ok = {}
for cfg in ("A", "B"):
    ok.update(suite.run([t for t in TRACES if t["config"] == cfg]).item_passed())
df = pd.DataFrame([{"item": t["item"], "config": t["config"], "lang": t["lang"], "intent": INTENT[t["item"]],
                    "passed": ok[t["id"]], "latency_ms": t["latency_ms"],
                    "cost_sar": (t["input_tokens"] * PRICE["input"] + t["output_tokens"] * PRICE["output"]) / 1e6}
                   for t in TRACES])
print(df.groupby("config").passed.mean().round(3).to_dict(), "| items per config:", len(df) // 2)

# %% [markdown]
# ## 1 · Pass rate per slice for A and B (6')
#
# A slice is one language and one intent. Pairing still holds inside a slice: the same items answered by A and B.
#
# ✏️ **Exercise** · Build `slices`: one row per language and intent with the number of items, A's and B's pass
# rates and the gain B − A.

# %%
# BEGIN SOLUTION
slices = (df.pivot_table(index=["lang", "intent"], columns="config", values="passed", aggfunc="mean")
          .join(df[df.config == "A"].groupby(["lang", "intent"]).size().rename("items")))
slices["gain"] = slices.B - slices.A
# END SOLUTION
if "slices" not in globals():
    slices = (df.pivot_table(index=["lang", "intent"], columns="config", values="passed", aggfunc="mean")
              .join(df[df.config == "A"].groupby(["lang", "intent"]).size().rename("items")))
    slices["gain"] = slices.B - slices.A
print(slices.round(3).to_string())
K.check(int(slices["items"].sum()) == 120, "16 slices cover the 120 golden items")

# %% [markdown]
# 🔍 Where does B's gain come from? In which slices does B change nothing?
#
# ## 2 · Golden mix against production mix (4')
#
# The golden mix is each slice's share of the 120 items. The production mix is each slice's share of live
# conversations over the last four weeks (`MIX["per_1000"]`, per 1,000 conversations).
#
# ✏️ **Exercise** · Add the columns `golden_share` and `live_share` to `slices`, and print the Arabic share of each.

# %%
# BEGIN SOLUTION
slices["golden_share"] = slices["items"] / slices["items"].sum()
slices["live_share"] = [MIX["per_1000"][lang][intent] / 1000 for lang, intent in slices.index]
# END SOLUTION
if "live_share" not in slices:
    slices["golden_share"] = slices["items"] / slices["items"].sum()
    slices["live_share"] = [MIX["per_1000"][lang][intent] / 1000 for lang, intent in slices.index]
print(slices[["items", "golden_share", "live_share"]].round(3).to_string())
print("Arabic share: golden", round(slices.loc["ar", "golden_share"].sum(), 2), "| live", round(slices.loc["ar", "live_share"].sum(), 2))
K.check(abs(slices.live_share.sum() - 1) < 1e-9, "the live shares add up to 1")

# %% [markdown]
# ## 3 · Reweight both configurations to the production mix (7')
#
# The pass rate on live traffic is a weighted average of the slice rates, with each slice weighted by its share of
# live conversations: rate = Σ live_share × slice rate. The same formula with the golden shares gives back the plain
# golden rate.
#
# ✏️ **Exercise** · Compute A's and B's pass rates and the gain on both mixes.

# %%
# BEGIN SOLUTION
mixes = {}
for mix in ("golden_share", "live_share"):
    a, b = (slices[mix] * slices.A).sum(), (slices[mix] * slices.B).sum()
    mixes[mix] = {"A": a, "B": b, "gain": b - a}
# END SOLUTION
if "mixes" not in globals():
    mixes = {m: {"A": (slices[m] * slices.A).sum(), "B": (slices[m] * slices.B).sum()} for m in ("golden_share", "live_share")}
    for m in mixes.values():
        m["gain"] = m["B"] - m["A"]
for m, v in mixes.items():
    print(f"{m:13s} A {v['A']:.3f} | B {v['B']:.3f} | gain {v['gain']:+.3f}")
K.check(abs(mixes["golden_share"]["gain"] - (df[df.config == "B"].passed.mean() - df[df.config == "A"].passed.mean())) < 1e-9,
        "the golden weights give back the plain golden rates")

# %% [markdown]
# 🔍 Arabic renewals have 2 golden items and 17% of live traffic. What does that weight do to the reweighted number,
# and what should the team add to the golden set?
#
# ## 4 · One decision table and the rule (8')
#
# The rule the head of licensing agreed **before** the run: switch to B if (1) the paired interval of Lab 3.3 lies
# above the minimum effect of 5 points, (2) the gain on the production mix is at least 5 points, (3) cost per
# completed task rises by at most 25%, and (4) p95 latency (the time within which 95% of answers arrive) stays under
# 3,000 ms in both languages.
#
# ✏️ **Exercise** · Build the one table (quality on both mixes, cost per 1,000 completed tasks, p95 by language) and
# apply the rule, saying which condition decides.

# %%
lab33 = K.ARTIFACTS / "D3_3" / "comparison.json"
quality = json.loads(lab33.read_text(encoding="utf-8")) if lab33.exists() else {"paired": [0.067, 0.183], "mei": MEI}
cost = df.groupby("config").agg(total=("cost_sar", "sum"), passed=("passed", "sum"))
per_completed = 1000 * cost.total / cost.passed
p95 = {(c, l): K.percentile(list(g.latency_ms), 95) for (c, l), g in df.groupby(["config", "lang"])}
summary = pd.DataFrame({
    "pass rate, golden mix": [mixes["golden_share"]["A"], mixes["golden_share"]["B"]],
    "pass rate, production mix": [mixes["live_share"]["A"], mixes["live_share"]["B"]],
    "SAR per 1,000 completed tasks": [per_completed.A, per_completed.B],
    "p95 ms, Arabic": [p95[("A", "ar")], p95[("B", "ar")]],
    "p95 ms, English": [p95[("A", "en")], p95[("B", "en")]],
}, index=["A", "B"]).T
print(summary.to_string(float_format=lambda x: f"{x:.3f}" if x < 10 else f"{x:,.0f}"))
# BEGIN SOLUTION
rule = {
    "golden: paired interval above the minimum effect": quality["paired"][0] > MEI,
    "production mix: gain at least the minimum effect": mixes["live_share"]["gain"] >= MEI,
    "cost per completed task up at most 25%": per_completed.B <= 1.25 * per_completed.A,
    "p95 under 3,000 ms in both languages": max(p95[("B", "ar")], p95[("B", "en")]) < 3000,
}
decision = "switch to B" if all(rule.values()) else "keep A"
# END SOLUTION
if "rule" not in globals():
    rule = {"golden": quality["paired"][0] > MEI, "production": mixes["live_share"]["gain"] >= MEI,
            "cost": per_completed.B <= 1.25 * per_completed.A, "latency": max(p95[("B", "ar")], p95[("B", "en")]) < 3000}
    decision = "switch to B" if all(rule.values()) else "keep A"
for k, v in rule.items():
    print(("✓ " if v else "✗ ") + k)
print("decision:", decision)
out = {"price_sar_per_million": PRICE, "mixes": {m: {k: round(float(x), 4) for k, x in v.items()} for m, v in mixes.items()},
       "summary": {c: {k: round(float(v), 6) for k, v in summary[c].items()} for c in ("A", "B")},
       "rule": {k: bool(v) for k, v in rule.items()}, "decision": decision}
(K.lab_dir("D3_4") / "comparison_3_4.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
K.check(len(rule) == 4, "the rule weighs quality on both mixes, cost and latency")

# %% [markdown]
# 🔍 The golden set says "switch"; the traffic applicants send says the gain is below what the head of licensing
# asked for. Which result should the decision follow, and what would you add to the golden set before the next run?
#
# ## ✱ Stretch · An interval for the reweighted gain
#
# Resample items **within** each slice (keeping each item's A and B together), recompute the reweighted gain, and
# take the 2.5th and 97.5th percentiles. Small slices with large live shares make the interval wide.

# %%
# BEGIN SOLUTION
wide = df.pivot_table(index=["lang", "intent", "item"], columns="config", values="passed", aggfunc="first")
wide["d"] = wide.B.astype(float) - wide.A.astype(float)
groups = {k: list(g.d) for k, g in wide.groupby(level=["lang", "intent"])}
rng = random.Random(303)
reps = []
for _ in range(K.pick(2000, 300)):
    reps.append(sum(slices.live_share[k] * sum(rng.choice(v) for _ in v) / len(v) for k, v in groups.items()))
print(f"reweighted gain {mixes['live_share']['gain']:+.3f}, 95% interval [{K.percentile(reps, 2.5):+.3f}, {K.percentile(reps, 97.5):+.3f}]")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. B gains 12.5 points on the golden set and about 4 points on the production mix. Which slices explain the gap?
# <details><summary>Answer</summary>B's gain sits in fee, home-business and document questions; complaints, renewals and personal-data questions, about two thirds of live traffic, gain nothing.</details>
#
# 2. Why not simply rebuild the golden set with the live mix?
# <details><summary>Answer</summary>Small but important slices would then get very few items; keep coverage in the golden set and weight the results by the live mix.</details>
#
# 3. Why keep cost per completed task and p95 in the same table?
# <details><summary>Answer</summary>A quality gain that costs too much or arrives too late is not a better service; the rule weighs all three.</details>
#
# ## Carry forward
#
# `artifacts/D3_4/comparison_3_4.json`: the decision table, which the online test of Lab 4.4 puts to the test.
