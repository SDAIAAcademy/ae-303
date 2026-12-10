# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///

# %% [markdown]
# # Lab 4.4 · Decision memo and capstone plan
#
# Day 4 · Session 4 (Reporting results people can act on) · 25 min.
#
# The head of licensing has to decide whether Bayan moves from configuration A to B. She will read one page. You write it from the
# measured numbers: the decision, the evidence with its uncertainty, cost and latency, the limits, and one command
# that reproduces every number. Then you check that the command really does, and you plan your capstone.
#
# **Reference state.** `compare.py` (the comparison of Labs 3.3 and 3.4 as one script, standard library only),
# `data/reference/runs_A_B.jsonl`, `ci/baseline.json` and `capstone/PLAN_TEMPLATE.md`. The evidence for LO6 is the
# memo with its re-run command checked.
#
# **Tasks**
# - [ ] 1 · Load the comparison results (4')
# - [ ] 2 · Write the memo from the numbers (9')
# - [ ] 3 · A re-run command, checked to reproduce (6')
# - [ ] 4 · Choose the capstone application and plan it (6')
# - [ ] ✱ Stretch · Review a neighbour's memo with the reviewer's checklist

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
import re

import evalkit as K

OUT = K.lab_dir("D4_4")


def run(*args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONUTF8": "1"}
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", env=env)


# %% [markdown]
# ## 1 · Load the comparison results (4')
#
# `compare.py` computes, from the recorded traces, what Labs 3.3 and 3.4 computed by hand: items passing the suite,
# the paired interval of B − A, cost per 1,000 completed tasks at the stated price, and latency percentiles by
# language, then applies the rule agreed before the run.

# %%
r = run("compare.py", "--out", str(OUT / "comparison.json"))
K.check(r.returncode == 0, "compare.py ran")
C = json.loads((OUT / "comparison.json").read_text(encoding="utf-8"))
A, B = C["configs"]["A"], C["configs"]["B"]
print(json.dumps({k: C[k] for k in ("items", "backend", "difference", "checks", "decision")}, indent=1))

# %% [markdown]
# ## 2 · Write the memo from the numbers (9')
#
# A memo the head of licensing can act on has six parts, in this order: the **decision** in one sentence; the **evidence** (pass
# rates and the paired interval against the minimum effect); the **uncertainty** said in words; **cost and latency**;
# the **limits** of the evaluation; and the **re-run** command. Every number comes from `C`, none is typed by hand.
#
# ✏️ **Exercise** · Complete `memo(C)` so that it returns the memo as Markdown.

# %%
RERUN = "cd labs && python compare.py --rerun"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def memo(C: dict) -> str:
    A, B, d = C["configs"]["A"], C["configs"]["B"], C["difference"]
    lo, hi = d["paired_95"]
    # BEGIN SOLUTION
    rise = B["sar_per_1000_completed"] / A["sar_per_1000_completed"] - 1
    return f"""# Bayan: configuration B for configuration A

**Decision.** {C['decision'][0].upper() + C['decision'][1:]}, under the rule agreed before the run: quality above a minimum
effect of {C['rule']['mei'] * 100:.0f} points, cost per completed task up at most {C['rule']['max_cost_rise']:.0%}, p95 latency under
{C['rule']['max_p95_ms']:,} ms in both languages.

**Evidence.** On {C['items']} golden items, B passes {B['passed']} ({pct(B['pass_rate'])}) and A {A['passed']}
({pct(A['pass_rate'])}). The difference is {d['b_minus_a'] * 100:+.1f} points, with a paired 95% interval of
{lo * 100:+.1f} to {hi * 100:+.1f} points.

**Uncertainty.** The whole interval lies above the minimum effect of {C['rule']['mei'] * 100:.0f} points, so the gain
is unlikely to be smaller than what the switch is worth. Per language the intervals are wider (50 Arabic items).

**Cost and latency.** At the assumed price (SAR {C['price_sar_per_million']['input']} and
{C['price_sar_per_million']['output']} per million input and output tokens), B costs SAR {B['sar_per_1000_completed']:.3f}
per 1,000 completed tasks against {A['sar_per_1000_completed']:.3f} ({rise:+.0%}). p95 latency: Arabic
{B['p95_ms']['ar']:,} ms against {A['p95_ms']['ar']:,}; English {B['p95_ms']['en']:,} ms against {A['p95_ms']['en']:,}.

**Limits.** Answers were produced by {'the scripted stand-in of the course, not a hosted model' if C['backend'] == 'standin' else 'the hosted model ' + K.MODEL}; the price
is an assumption; the golden items are synthetic; the suite does not cover over-promising, which needs the
calibrated grader.

**Re-run.** `{RERUN}`
"""
    # END SOLUTION


try:
    text = memo(C)
except NotImplementedError:
    text = (f"# Bayan: configuration B for configuration A\n\n**Decision.** {C['decision']}.\n\n**Evidence.** "
            f"paired 95% interval {C['difference']['paired_95']}.\n\n**Re-run.** `{RERUN}`\n")
(OUT / "decision_memo.md").write_text(text, encoding="utf-8")
print(text)
K.check(RERUN in text and C["decision"].split(":")[0].lower() in text.lower(), "the memo states the decision and the re-run command")

# %% [markdown]
# 🔍 Read the memo as the head of licensing: which sentence would she quote to her director? Is there a number in it without its
# interval or its sample size?
#
# ## 3 · A re-run command, checked to reproduce (6')
#
# A reviewer who cannot reproduce a number cannot trust it. Run the memo's command: it answers the 120 items again
# with A and B and recomputes everything.
#
# ✏️ **Exercise** · Run `compare.py --rerun`, and check that every number in the memo is unchanged.

# %%
r2 = run("compare.py", "--rerun", "--out", str(OUT / "comparison_rerun.json"))
C2 = json.loads((OUT / "comparison_rerun.json").read_text(encoding="utf-8"))
# BEGIN SOLUTION
same = memo(C2) == text if "memo" in globals() else C2 == C
# END SOLUTION
if "same" not in globals():
    same = C2 == C
print("the re-run reproduces the memo:", same)
if K.backend() == "standin":
    K.check(same, "the re-run command reproduces every number of the memo")

# %% [markdown]
# 🔍 With a hosted model the re-run will not give identical numbers. What should the memo then promise: the same
# numbers, or numbers inside the stated intervals?
#
# ## 4 · Choose the capstone application and plan it (6')
#
# Fill in `PLAN` for the application you will evaluate (Bayan is allowed). Fix the minimum effect of interest and the
# critical modes **now**, before you have results.

# %%
PLAN = {
    "application": "Bayan, Nafitha Licensing Office",
    "what_it_does": "answers licensing questions in Arabic and English and opens renewal requests",
    "name": "Evaluation engineer", "date": dt.date.today().isoformat(),
    "languages": "Arabic and English", "data_source": "the course's synthetic data (seed 303)",
}
# BEGIN SOLUTION
PLAN.update({
    "modes": "- stale_fee\n- contact_disclosed\n- missed_handoff\n- invented_requirement\n- over_promise",
    "code_checks": "structure, contact pattern, language, citations exist and in force, fee against the table",
    "grader": "over-promising, critique then verdict", "labeller": "senior licensing officer", "n_labels": 90,
    "human_review": "every missed handoff and every disclosed contact, plus 2% at random",
    "configs": "A (v1) and B (v2 with reranker)", "mei": "5 points of items passing the suite",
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
# ## ✱ Stretch · The reviewer's checklist
#
# Swap memos with a neighbour. A memo passes review when it has all six parts, every rate has an interval or a
# sample size next to it, it names the backend and the price assumption, and it gives a command. Write the check.

# %%
# BEGIN SOLUTION
def review(md: str) -> dict:
    parts = ["Decision", "Evidence", "Uncertainty", "Cost and latency", "Limits", "Re-run"]
    return {
        "six parts": all(f"**{p}.**" in md for p in parts),
        "an interval": bool(re.search(r"interval of\s*[+-]?\d", md)),
        "the sample size": bool(re.search(r"On \d+ golden items", md)),
        "the backend": "stand-in" in md or "hosted model" in md,
        "the price assumption": "assumed price" in md,
        "a command": "`" in md.split("**Re-run.**")[-1],
    }


for k, v in review(text).items():
    print(("✓ " if v else "✗ ") + k)
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. A memo says "B is better than A". What is missing?
# <details><summary>Answer</summary>By how much, with what interval, against which minimum effect, at what cost and latency, measured how (backend, sample), and the command to reproduce it.</details>
#
# 2. Why put the limits in the memo rather than in an appendix?
# <details><summary>Answer</summary>They change what the decision can rest on; a reader who skips an appendix acts on more certainty than the evidence gives.</details>
#
# 3. Why fix your capstone's minimum effect today?
# <details><summary>Answer</summary>Chosen after the results, it can be bent to fit them.</details>
#
# ## Carry forward
#
# `artifacts/D4_4/decision_memo.md` and `capstone_plan.md`: the first commit of your capstone repository.
