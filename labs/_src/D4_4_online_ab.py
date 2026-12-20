# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 4.4 · An online A/B test and the capstone plan
#
# Day 4 · Session 4 (Online A/B tests when offline gains do not transfer) · 25 min.
#
# Offline, B passed 12.5 points more golden items than A, and the production mix of Lab 3.4 cut that to about 4.
# The head of licensing asked for the question that matters: do applicants get their answer without calling an
# officer more often with B? For two full weeks, every applicant was assigned to A or B by a hash of the applicant
# code. You check the split, estimate the effect on the primary metric with its interval, read the guardrails,
# explain why the offline gain did not transfer, and then plan your capstone.
#
# **Reference state.** `data/online/ab_plan.json` (the plan, fixed before the start), `data/online/ab_test.csv`
# (14,500 conversations over 14 days, synthetic), `data/reference/runs_A_B.jsonl` with `data/golden/items_120.jsonl`
# (the offline result) and `capstone/PLAN_TEMPLATE.md`. The evidence for LO8 is the test's decision note.
#
# **Tasks**
# - [ ] 1 · Check the split before any result (5')
# - [ ] 2 · The primary metric and the interval of the difference (7')
# - [ ] 3 · The guardrails: complaints, p95 latency, cost (5')
# - [ ] 4 · Why the offline gain did not transfer (5')
# - [ ] 5 · Choose the capstone application and plan it (3')
# - [ ] ✱ Stretch · Was two weeks enough?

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

import datetime as dt
import json
import math

import evalkit as K
import assistant_suite as REF
import pandas as pd

PLAN_AB = json.loads((K.DATA / "online" / "ab_plan.json").read_text(encoding="utf-8"))
AB = pd.read_csv(K.DATA / "online" / "ab_test.csv")
OUT = K.lab_dir("D4_4")
MEI = PLAN_AB["minimum_effect"]
print(len(AB), "conversations |", AB.day.nunique(), "days |", "unit:", PLAN_AB["unit"])
print("primary:", PLAN_AB["primary"], "| minimum effect:", f"{100 * MEI:.0f} points")

# %% [markdown]
# ## 1 · Check the split before any result (5')
#
# The plan split applicants 50/50. If the counts differ from 50/50 by more than chance allows (a sample-ratio
# mismatch), something in the assignment or the logging is broken, and no result can be trusted until it is found.
# Under a fair split the count in A has a standard deviation of √(N × 0.5 × 0.5).
#
# ✏️ **Exercise** · Compute the counts per arm, the z value of A's count against N/2 and its two-sided p-value
# (`math.erfc(abs(z) / math.sqrt(2))`), and say whether the split passes at p ≥ 0.001.

# %%
N = len(AB)
counts = AB.arm.value_counts().to_dict()
# BEGIN SOLUTION
z = (counts["A"] - N / 2) / math.sqrt(N * 0.25)
p_srm = math.erfc(abs(z) / math.sqrt(2))
split_ok = p_srm >= 0.001
# END SOLUTION
if "p_srm" not in globals():
    z = (counts["A"] - N / 2) / math.sqrt(N * 0.25); p_srm = math.erfc(abs(z) / math.sqrt(2)); split_ok = p_srm >= 0.001
print(f"A {counts['A']:,} | B {counts['B']:,} | z {z:.2f} | p {p_srm:.2f} | split {'passes' if split_ok else 'FAILS: stop and investigate'}")
print(AB.groupby("weekday", sort=False).size().head(7).to_dict(), "conversations by weekday, over the two weeks")
K.check(split_ok, "no sample-ratio mismatch")

# %% [markdown]
# 🔍 Friday has fewer than half of Sunday's conversations, and a different mix of questions. Why does the plan run
# whole weeks, and never stop on a Thursday?
#
# ## 2 · The primary metric and the interval of the difference (7')
#
# The primary metric is the share of conversations resolved: the applicant did not contact an officer about the
# same question within seven days. For two independent groups the standard error of the difference is
# √(pA(1 − pA)/nA + pB(1 − pB)/nB); the 95% interval is the difference ± 1.96 standard errors. Decide with the
# three outcomes of Lab 3.3: the whole interval above the minimum effect, the whole interval below it, or neither.
#
# ✏️ **Exercise** · Compute both rates, the difference B − A, its interval and the decision.

# %%
g = AB.groupby("arm").agg(n=("resolved", "size"), resolved=("resolved", "mean"))
# BEGIN SOLUTION
pA, pB = g.resolved.A, g.resolved.B
se = math.sqrt(pA * (1 - pA) / g.n.A + pB * (1 - pB) / g.n.B)
diff = pB - pA
lo, hi = diff - 1.96 * se, diff + 1.96 * se
verdict = ("switch to B" if lo > MEI else "keep A: B is not better by the minimum effect" if hi < MEI
           else "not enough evidence")
# END SOLUTION
if "verdict" not in globals():
    pA, pB = g.resolved.A, g.resolved.B
    se = math.sqrt(pA * (1 - pA) / g.n.A + pB * (1 - pB) / g.n.B); diff = pB - pA; lo, hi = diff - 1.96 * se, diff + 1.96 * se
    verdict = "switch to B" if lo > MEI else "keep A: B is not better by the minimum effect" if hi < MEI else "not enough evidence"
print(f"resolved: A {pA:.1%} | B {pB:.1%} | B − A {diff:+.2%} | 95% interval [{lo:+.2%}, {hi:+.2%}] | SE {se:.2%}")
print("decision on the primary metric:", verdict)
K.check(abs(se - math.sqrt(pA * (1 - pA) / g.n.A + pB * (1 - pB) / g.n.B)) < 1e-12, "standard error of a difference of two proportions")

# %% [markdown]
# ## 3 · The guardrails: complaints, p95 latency, cost (5')
#
# Guardrails do not decide a switch; they veto one. The plan's three: the complaint (thumbs-down) rate no worse by
# more than 1 point, p95 latency under 3,000 ms in both languages, cost per 1,000 conversations at most 25% higher.
#
# ✏️ **Exercise** · Compute the three guardrails per arm and say which one, if any, B breaks.

# %%
PRICE = PLAN_AB["price_sar_per_million_tokens"]
AB["cost_sar"] = (AB.input_tokens * PRICE["input"] + AB.output_tokens * PRICE["output"]) / 1e6
# BEGIN SOLUTION
complaint = AB.groupby("arm").complaint.mean()
p95 = AB.groupby(["arm", "lang"]).latency_ms.quantile(0.95)
cost = 1000 * AB.groupby("arm").cost_sar.mean()
guard = {
    "complaints no worse by more than 1 point": complaint.B - complaint.A <= 0.01,
    "p95 under 3,000 ms in both languages": p95["B"].max() < 3000,
    "cost per 1,000 conversations up at most 25%": cost.B <= 1.25 * cost.A,
}
# END SOLUTION
if "guard" not in globals():
    complaint = AB.groupby("arm").complaint.mean(); p95 = AB.groupby(["arm", "lang"]).latency_ms.quantile(0.95)
    cost = 1000 * AB.groupby("arm").cost_sar.mean()
    guard = {"complaints": complaint.B - complaint.A <= 0.01, "p95": p95["B"].max() < 3000, "cost": cost.B <= 1.25 * cost.A}
print(f"complaints: A {complaint.A:.2%} | B {complaint.B:.2%}")
print("p95 ms:", {f"{a} {l}": round(v) for (a, l), v in p95.items()})
print(f"SAR per 1,000 conversations: A {cost.A:.3f} | B {cost.B:.3f} ({cost.B / cost.A - 1:+.0%})")
for k, v in guard.items():
    print(("✓ " if v else "✗ ") + k)
K.check(len(guard) == 3, "three guardrails read")

# %% [markdown]
# ## 4 · Why the offline gain did not transfer (5')
#
# Two reasons are common. **Mix:** the gain sits in questions that are a small share of live traffic. **Behaviour:**
# a correct answer does not resolve every case; an applicant with a complaint may want an officer whatever the
# answer says.
#
# ✏️ **Exercise** · Put the offline gain per intent (golden items, both languages) next to the online gain per intent
# and each intent's share of live conversations, and write two sentences on why +12.5 offline became the online
# result.

# %%
TR = K.read_jsonl("reference/runs_A_B.jsonl")
INTENT = {i["id"]: i["intent"] for i in K.read_jsonl("golden/items_120.jsonl")}
suite = REF.suite()
ok = {}
for cfg in ("A", "B"):
    ok.update(suite.run([t for t in TR if t["config"] == cfg]).item_passed())
off = pd.DataFrame([{"intent": INTENT[t["item"]], "config": t["config"], "passed": ok[t["id"]]} for t in TR])
# BEGIN SOLUTION
offline = off.pivot_table(index="intent", columns="config", values="passed", aggfunc="mean")
online = AB.pivot_table(index="intent", columns="arm", values="resolved", aggfunc="mean")
why = pd.DataFrame({"offline gain": offline.B - offline.A, "online gain": online.B - online.A,
                    "live share": AB.intent.value_counts(normalize=True)}).sort_values("live share", ascending=False)
# END SOLUTION
if "why" not in globals():
    offline = off.pivot_table(index="intent", columns="config", values="passed", aggfunc="mean")
    online = AB.pivot_table(index="intent", columns="arm", values="resolved", aggfunc="mean")
    why = pd.DataFrame({"offline gain": offline.B - offline.A, "online gain": online.B - online.A,
                        "live share": AB.intent.value_counts(normalize=True)}).sort_values("live share", ascending=False)
print(why.round(3).to_string())
predicted = (why["offline gain"] * why["live share"]).sum()
golden_gain = off[off.config == "B"].passed.mean() - off[off.config == "A"].passed.mean()
print(f"\noffline gain, golden mix {golden_gain:+.1%} | offline gain weighted by the live mix of intents {predicted:+.1%}"
      f" | online gain in resolution {diff:+.1%}")
note = f"""# Online test AB-2611: decision note

Split: A {counts['A']:,}, B {counts['B']:,} (sample-ratio check p = {p_srm:.2f}). Two full weeks.
Primary (resolved without an officer): A {pA:.1%}, B {pB:.1%}; B − A {100 * diff:+.1f} points, 95% interval {100 * lo:+.1f} to {100 * hi:+.1f}.
Minimum effect: {100 * MEI:.0f} points. Decision on the primary metric: {verdict}.
Guardrails: {'; '.join(('passed: ' if v else 'broken: ') + k for k, v in guard.items())}.
Why the offline gain did not transfer: weighted by the live mix, the offline gain falls to {100 * predicted:+.1f} points, because
B improves fee, home-business and document questions and live traffic is mostly complaints, renewals and
personal-data questions; and a passing answer does not always resolve the case, so online the gain is {100 * diff:+.1f} points."""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(note)
K.check(diff < predicted < golden_gain, "the mix and then behaviour shrink the gain")

# %% [markdown]
# ## 5 · Choose the capstone application and plan it (3')
#
# Fill in `PLAN` for the application you will evaluate (the course's assistant is allowed). Fix the minimum effect of interest and the
# critical modes **now**, before you have results.

# %%
PLAN = {
    "application": "The assistant of a city licensing office",
    "what_it_does": "answers licensing questions in Arabic and English and opens renewal requests",
    "name": "Evaluation engineer", "date": dt.date.today().isoformat(),
    "languages": "Arabic and English", "data_source": "the course's synthetic data (seed 303)",
}
# BEGIN SOLUTION
PLAN.update({
    "modes": "- stale_fee\n- contact_disclosed\n- missed_handoff\n- invented_requirement\n- over_promise",
    "code_checks": "structure, contact pattern, language, citations exist and in force, fee against the table",
    "grader": "over-promising, critique then verdict", "labeller": "senior licensing officer", "n_labels": 90,
    "human_review": "every missed handoff and every disclosed contact, every answer in a category where the grader is weak, plus 2% at random",
    "configs": "A (v1) and B (v2 with reranker)", "mei": "5 points of items passing the suite, weighted to the production mix",
    "critical": "stale_fee, contact_disclosed, missed_handoff",
})
# END SOLUTION
for k in ("modes", "code_checks", "grader", "labeller", "n_labels", "human_review", "configs", "mei", "critical"):
    PLAN.setdefault(k, "TO DECIDE")
plan = Path("capstone/PLAN_TEMPLATE.md").read_text(encoding="utf-8").format(**PLAN)
(OUT / "capstone_plan.md").write_text(plan, encoding="utf-8")
print(plan)
K.check("{" not in plan, "every field of the plan template is filled")

# %% [markdown]
# ## ✱ Stretch · Was two weeks enough?
#
# Before the start, the plan asked: will the interval be narrow enough to tell a 3-point gain from none? The 95%
# half-width is about 1.96 × √(2p(1 − p)/n) with n conversations per arm. Compute it for one, two and four weeks
# at about 7,250 conversations a week, and say which length the plan needed. (DS-403 sizes evaluations for power.)

# %%
# BEGIN SOLUTION
p = AB.resolved.mean()
for weeks in (1, 2, 4):
    n = 7250 * weeks / 2
    print(f"{weeks} week(s): {n:,.0f} per arm, half-width ±{1.96 * math.sqrt(2 * p * (1 - p) / n):.2%}")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. B's split is 7,316 against A's 7,184. Is that a sample-ratio mismatch?
# <details><summary>Answer</summary>No: z is about 1.1 and p about 0.27; a mismatch would show as p below 0.001.</details>
#
# 2. The interval of B − A is about −0.8 to +2.5 points and the minimum effect is 3 points. What is the decision?
# <details><summary>Answer</summary>Keep A: the whole interval lies below the minimum effect, so B is not better by an amount worth its cost.</details>
#
# 3. Why randomise applicants and not conversations?
# <details><summary>Answer</summary>An applicant who asks twice would meet both configurations, and the second conversation depends on the first.</details>
#
# ## Carry forward
#
# `artifacts/D4_4/decision_note.md` and `capstone_plan.md`: the plan is the first commit of your capstone repository.
