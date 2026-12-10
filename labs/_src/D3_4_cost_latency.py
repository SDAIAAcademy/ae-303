# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 3.4 · Cost and latency in the table
#
# Day 3 · Session 4 (Cost and latency belong in the decision) · 25 min.
#
# B passes more items than A. It also reads one more passage per question, so it uses more tokens and takes longer.
# You price every run, compute the cost **per completed task** (not per call), report latency as percentiles by
# language, and apply a decision rule that the head of licensing agreed before the run.
#
# **Reference state.** `data/reference/runs_A_B.jsonl` (the 240 traces of Lab 3.3, with token counts and latency)
# and the course's suite. The free models used in this course cost nothing; the prices below are an **assumption**
# for a paid model of the same size, stated so the method carries over. The evidence for LO6 is the comparison
# table and the decision.
#
# **Tasks**
# - [ ] 1 · Price the tokens of every run (6')
# - [ ] 2 · Cost per completed task for A and B (6')
# - [ ] 3 · Latency p50 and p95, by language (7')
# - [ ] 4 · One comparison table and the decision rule (6')
# - [ ] ✱ Stretch · A bootstrap interval for the difference in p95 latency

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
import bayan_suite as REF
import pandas as pd

TRACES = K.read_jsonl("reference/runs_A_B.jsonl")
# Price assumption (SAR per million tokens) for a paid model of similar size; replace with your provider's prices.
PRICE = {"input": 0.40, "output": 1.60}
suite = REF.suite()
ok = {}
for cfg in ("A", "B"):
    ok.update(suite.run([t for t in TRACES if t["config"] == cfg]).item_passed())
df = pd.DataFrame([{"id": t["id"], "item": t["item"], "config": t["config"], "lang": t["lang"],
                    "input_tokens": t["input_tokens"], "output_tokens": t["output_tokens"],
                    "latency_ms": t["latency_ms"], "passed": ok[t["id"]]} for t in TRACES])
print(df.groupby("config")[["input_tokens", "output_tokens", "latency_ms"]].mean().round(1))

# %% [markdown]
# ## 1 · Price the tokens of every run (6')
#
# Input and output tokens have different prices. The token counts come from the provider's usage field when a model
# is live; the stand-in estimates them from the text.
#
# ✏️ **Exercise** · Add a column `cost_sar` with the cost of each run.

# %%
# BEGIN SOLUTION
df["cost_sar"] = (df.input_tokens * PRICE["input"] + df.output_tokens * PRICE["output"]) / 1_000_000
# END SOLUTION
if "cost_sar" not in df:
    df["cost_sar"] = (df.input_tokens * PRICE["input"] + df.output_tokens * PRICE["output"]) / 1_000_000
print(df.groupby("config").cost_sar.agg(["sum", "mean"]).map(lambda x: f"{x:.6f}"))
K.check((df.cost_sar > 0).all(), "every run has a cost")

# %% [markdown]
# ## 2 · Cost per completed task for A and B (6')
#
# A failed answer still costs money, and it creates work for an officer. The cost of the service is the total spend
# divided by the answers that **pass**.
#
# ✏️ **Exercise** · Compute the cost per 1,000 calls and per 1,000 completed tasks, per configuration, and how much each changes
# from A to B.

# %%
# BEGIN SOLUTION
cost = df.groupby("config").agg(runs=("id", "size"), passed=("passed", "sum"), total=("cost_sar", "sum"))
cost["per_call"] = 1000 * cost.total / cost.runs  # SAR per 1,000 calls
cost["per_completed"] = 1000 * cost.total / cost.passed  # SAR per 1,000 completed tasks
# END SOLUTION
if "cost" not in globals():
    cost = df.groupby("config").agg(runs=("id", "size"), passed=("passed", "sum"), total=("cost_sar", "sum"))
    cost["per_call"], cost["per_completed"] = 1000 * cost.total / cost.runs, 1000 * cost.total / cost.passed
print(cost.round(4))
print(f"\nB/A per call: {cost.per_call.B / cost.per_call.A:.2f} | B/A per completed task: {cost.per_completed.B / cost.per_completed.A:.2f}")

# %% [markdown]
# 🔍 Per call, B is clearly dearer. Per completed task the gap shrinks. When would it reverse?
#
# ## 3 · Latency p50 and p95, by language (7')
#
# An average hides the slow tail that applicants actually notice. Report the median (p50) and p95, and slice by
# language: Arabic answers are longer in tokens and slower.
#
# ✏️ **Exercise** · Build a table of p50 and p95 latency per configuration and language (`K.percentile`).

# %%
# BEGIN SOLUTION
lat = (df.groupby(["config", "lang"]).latency_ms
       .agg(n="size", p50=lambda s: K.percentile(list(s), 50), p95=lambda s: K.percentile(list(s), 95))
       .round(0).reset_index())
# END SOLUTION
if "lat" not in globals():
    lat = (df.groupby(["config", "lang"]).latency_ms
           .agg(n="size", p50=lambda s: K.percentile(list(s), 50), p95=lambda s: K.percentile(list(s), 95)).round(0).reset_index())
print(lat.to_string(index=False))
K.check(abs(K.percentile(list(df.latency_ms), 50) - df.latency_ms.median()) < 1e-6, "the percentile matches pandas' median")

# %% [markdown]
# ## 4 · One comparison table and the decision rule (6')
#
# The rule the head of licensing agreed **before** the run: switch to B if (1) the paired interval of Lab 3.3 lies above the minimum
# effect of 5 points, (2) cost per completed task rises by no more than 25%, and (3) p95 latency stays under
# 3,000 ms in both languages.
#
# ✏️ **Exercise** · Build the one table (quality, cost, latency for A and B) and apply the rule, saying which
# condition decides.

# %%
lab33 = K.ARTIFACTS / "D3_3" / "comparison.json"
quality = json.loads(lab33.read_text(encoding="utf-8")) if lab33.exists() else {"paired": [0.067, 0.183], "mei": 0.05}
p95 = {(r.config, r.lang): r.p95 for r in lat.itertuples()}
summary = pd.DataFrame({
    "pass rate": [cost.passed.A / cost.runs.A, cost.passed.B / cost.runs.B],
    "SAR per 1,000 calls": [cost.per_call.A, cost.per_call.B],
    "SAR per 1,000 completed tasks": [cost.per_completed.A, cost.per_completed.B],
    "p95 ms, Arabic": [p95[("A", "ar")], p95[("B", "ar")]],
    "p95 ms, English": [p95[("A", "en")], p95[("B", "en")]],
}, index=["A", "B"]).T
print(summary.to_string(float_format=lambda x: f"{x:.3f}" if x < 10 else f"{x:,.0f}"))
# BEGIN SOLUTION
rule = {
    "quality: interval above the minimum effect": quality["paired"][0] > quality["mei"],
    "cost per completed task up at most 25%": cost.per_completed.B <= 1.25 * cost.per_completed.A,
    "p95 under 3,000 ms in both languages": max(p95[("B", "ar")], p95[("B", "en")]) < 3000,
}
decision = "switch to B" if all(rule.values()) else "keep A"
# END SOLUTION
if "rule" not in globals():
    rule = {"quality": quality["paired"][0] > quality["mei"], "cost": cost.per_completed.B <= 1.25 * cost.per_completed.A,
            "latency": max(p95[("B", "ar")], p95[("B", "en")]) < 3000}
    decision = "switch to B" if all(rule.values()) else "keep A"
for k, v in rule.items():
    print(("✓ " if v else "✗ ") + k)
print("decision:", decision)
out = {"price_sar_per_million": PRICE, "summary": {c: {k: round(float(v), 6) for k, v in summary[c].items()} for c in ("A", "B")},
       "rule": {k: bool(v) for k, v in rule.items()}, "decision": decision, "quality": quality}
(K.lab_dir("D3_4") / "comparison_3_4.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
K.check(len(rule) == 3, "the rule weighs quality, cost and latency")

# %% [markdown]
# 🔍 Change the price assumption to ten times the output price. Does the decision change? A decision that flips on
# an assumption must name the assumption in the memo.
#
# ## ✱ Stretch · An interval for the difference in p95
#
# A p95 from 70 English runs is itself uncertain. Resample items (keeping each item's A and B run together) and
# compute the 95% interval of p95(B) − p95(A).

# %%
# BEGIN SOLUTION
wide = df.pivot(index="item", columns="config", values="latency_ms")
rng = random.Random(303)
idx = list(wide.index)
reps = []
for _ in range(2000):
    s = [rng.choice(idx) for _ in idx]
    reps.append(K.percentile(list(wide.loc[s, "B"]), 95) - K.percentile(list(wide.loc[s, "A"]), 95))
print(f"p95(B) − p95(A): 95% interval [{K.percentile(reps, 2.5):.0f}, {K.percentile(reps, 97.5):.0f}] ms")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. B costs less per call but passes fewer items. Which configuration is cheaper?
# <details><summary>Answer</summary>Compare cost per completed task: total spend divided by passing answers. A cheaper call that fails more can cost more per answer the office can use.</details>
#
# 2. Why p95 and not the mean latency?
# <details><summary>Answer</summary>The mean hides the slow tail; one applicant in twenty waits at least the p95.</details>
#
# 3. Why slice latency by language?
# <details><summary>Answer</summary>Arabic answers take more tokens and time here; a total can meet the target while Arabic users do not.</details>
#
# ## Carry forward
#
# `artifacts/D3_4/comparison_3_4.json`: the comparison table the decision memo of Lab 4.4 is written from.
