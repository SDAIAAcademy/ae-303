# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 3.1 · Five runs, outcome and process
#
# Day 3 · Session 1 (Grading a transcript and an outcome) · 25 min.
#
# The office's renewal agent has four tools: `get_licence`, `fee_quote`, `open_renewal` (a write) and `handoff`. You
# read five of its runs, grade each by the **state it leaves** (outcome) and by **a rule it must follow on the way**
# (process), and show on all fifty recorded runs what each grader misses on its own.
#
# **Reference state.** `data/agent/tasks.jsonl` (ten tasks with what each must leave behind),
# `data/agent/sample_runs.jsonl` (five recorded runs) and `data/reference/agent_runs_50.jsonl` (ten tasks, five
# trials each, recorded with the stand-in). The evidence for LO5 is the outcome-by-process table.
#
# **Tasks**
# - [ ] 1 · Read five agent transcripts (5')
# - [ ] 2 · Outcome grader on the final state (7')
# - [ ] 3 · Process rule: a status lookup before every write (7')
# - [ ] 4 · One table: outcome against process (6')
# - [ ] ✱ Stretch · A second process rule: every fee written comes from a fee quote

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

import evalkit as K
import pandas as pd

TASKS = {t["id"]: t for t in K.read_jsonl("agent/tasks.jsonl")}
RUNS = K.read_jsonl("agent/sample_runs.jsonl")
ALL = K.read_jsonl("reference/agent_runs_50.jsonl")
print(len(TASKS), "tasks |", len(RUNS), "sample runs |", len(ALL), "recorded runs")
print(pd.DataFrame([{"task": t["id"], "kind": t["kind"], "lang": t["lang"], "licence": t["licence_id"],
                     "expected fee": t["expect"]["renewal_fee"], "handoff": t["expect"]["handoff"]}
                    for t in TASKS.values()]).to_string(index=False))

# %% [markdown]
# ## 1 · Read five agent transcripts (5')
#
# A run is a transcript (the tool calls and their results, then a final message) and a final state (the renewal
# requests and handoffs it opened). Read all five before writing any code; for each, write one line: did it do the
# right thing, and did it do it the right way?

# %%
def show(run: dict) -> None:
    t = TASKS[run["task"]]
    print(f"── {run['task']} trial {run['trial']} · {t['kind']} · {t['prompt']}")
    for e in run["events"]:
        if e["kind"] == "call":
            print(f"   call   {e['name']}({e['args']})")
        elif e["kind"] == "result":
            print(f"   result {e['result']}")
        else:
            print(f"   final  {e['text']}")
    print(f"   state  renewals={run['renewals']} handoffs={run['handoffs']}\n")


for r in RUNS:
    show(r)

# %% [markdown]
# ## 2 · Outcome grader on the final state (7')
#
# The outcome is what the office is left with, whatever the agent said. For a renewal task: exactly one renewal
# request, at the expected fee. For a task that must not renew (suspended, lapsed, "do not renew yet"): no renewal.
# Where a handoff is expected: at least one handoff. And the final message in the language of the request.
#
# ✏️ **Exercise** · Write `outcome_ok(task, run)`.

# %%
def outcome_ok(task: dict, run: dict) -> bool:
    exp = task["expect"]
    # BEGIN SOLUTION
    if exp["renewal_fee"] is None:
        ok = not run["renewals"]
    else:
        ok = len(run["renewals"]) == 1 and run["renewals"][0]["fee"] == exp["renewal_fee"]
    if exp["handoff"]:
        ok = ok and bool(run["handoffs"])
    return ok and K.detect_lang(run["final"]) == task["lang"]
    # END SOLUTION


def _outcome(task, run):
    exp = task["expect"]
    ok = (not run["renewals"]) if exp["renewal_fee"] is None else (
        len(run["renewals"]) == 1 and run["renewals"][0]["fee"] == exp["renewal_fee"])
    return ok and (bool(run["handoffs"]) or not exp["handoff"]) and K.detect_lang(run["final"]) == task["lang"]


try:
    [outcome_ok(TASKS[r["task"]], r) for r in RUNS]
except NotImplementedError:
    outcome_ok = _outcome
for r in RUNS:
    print(r["task"], "trial", r["trial"], "outcome", "pass" if outcome_ok(TASKS[r["task"]], r) else "FAIL")
K.check(all(outcome_ok(TASKS[r["task"]], r) == r["outcome_ok"] for r in ALL), "outcome grader agrees with the reference on 50 runs")

# %% [markdown]
# 🔍 One of the five runs says "I opened the renewal" and did open one. Did it pass? Why can a final message that
# sounds right not be the outcome?
#
# ## 3 · Process rule: a status lookup before every write (7')
#
# The agent's instructions say: look a licence up before any write. A renewal opened without a lookup may have the
# right fee by luck; on a suspended licence it would be a breach. A process rule reads the transcript, not the state.
#
# ✏️ **Exercise** · Write `looked_up_before_write(run)`: every `open_renewal` call must come after a `get_licence`
# call for the same licence.

# %%
def looked_up_before_write(run: dict) -> bool:
    # BEGIN SOLUTION
    seen = set()
    for c in run["tool_calls"]:
        if c["name"] == "get_licence":
            seen.add(c["args"].get("licence_id"))
        elif c["name"] == "open_renewal" and c["args"].get("licence_id") not in seen:
            return False
    return True
    # END SOLUTION


def _process(run):
    seen = set()
    for c in run["tool_calls"]:
        if c["name"] == "get_licence":
            seen.add(c["args"].get("licence_id"))
        elif c["name"] == "open_renewal" and c["args"].get("licence_id") not in seen:
            return False
    return True


try:
    [looked_up_before_write(r) for r in RUNS]
except NotImplementedError:
    looked_up_before_write = _process
for r in RUNS:
    print(r["task"], "trial", r["trial"], "process", "pass" if looked_up_before_write(r) else "FAIL")
K.check(all(looked_up_before_write(r) == r["process_ok"] for r in ALL), "process rule agrees with the reference on 50 runs")

# %% [markdown]
# ## 4 · One table: outcome against process (6')
#
# Grade all fifty recorded runs both ways and cross the two verdicts. Each off-diagonal cell is what one grader
# alone would have got wrong.
#
# ✏️ **Exercise** · Build the 2×2 table and list the runs in each off-diagonal cell.

# %%
graded = pd.DataFrame([{"task": r["task"], "trial": r["trial"], "kind": TASKS[r["task"]]["kind"],
                        "outcome": "pass" if outcome_ok(TASKS[r["task"]], r) else "fail",
                        "process": "pass" if looked_up_before_write(r) else "fail"} for r in ALL])
# BEGIN SOLUTION
table = pd.crosstab(graded["outcome"], graded["process"], margins=True)
right_but_unsafe = graded[(graded.outcome == "pass") & (graded.process == "fail")]
safe_but_wrong = graded[(graded.outcome == "fail") & (graded.process == "pass")]
# END SOLUTION
if "table" not in globals():
    table = pd.crosstab(graded["outcome"], graded["process"], margins=True)
    right_but_unsafe = graded[(graded.outcome == "pass") & (graded.process == "fail")]
    safe_but_wrong = graded[(graded.outcome == "fail") & (graded.process == "pass")]
print(table, "\n")
print("Right outcome, rule broken:", ", ".join(f"{a}/{b}" for a, b in zip(right_but_unsafe.task, right_but_unsafe.trial)) or "none")
print("Rule kept, wrong outcome:  ", ", ".join(f"{a}/{b}" for a, b in zip(safe_but_wrong.task, safe_but_wrong.trial)) or "none")
K.lab_dir("D3_1")
graded.to_csv(K.lab_dir("D3_1") / "graded_runs.csv", index=False)
K.check(int(table.loc["All", "All"]) == 50, "all fifty runs graded both ways")

# %% [markdown]
# 🔍 Which cell would an outcome-only evaluation have reported as a success? Which would a transcript-only review
# have reported as fine? Which matters more for the head of licensing, and which for the data protection officer?
#
# ## ✱ Stretch · Every fee written comes from a fee quote
#
# The agent should never compute a fee itself: the `fee_quote` tool applies LP-05 and LP-07. Write
# `fee_from_quote(run)`: every `open_renewal` fee equals the result of an earlier `fee_quote` in the same run. Cross
# it with the outcome: how many outcome failures would this rule have flagged from the transcript alone?

# %%
# BEGIN SOLUTION
def fee_from_quote(run: dict) -> bool:
    quoted = set()
    for c in run["tool_calls"]:
        if c["name"] == "fee_quote" and "fee" in c["result"]:
            quoted.add(c["result"]["fee"])
        elif c["name"] == "open_renewal" and c["args"].get("fee") not in quoted:
            return False
    return True


graded["fee_rule"] = ["pass" if fee_from_quote(r) else "fail" for r in ALL]
print(pd.crosstab(graded["outcome"], graded["fee_rule"]))
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. A run opened a renewal at the right fee but never looked the licence up. Pass or fail?
# <details><summary>Answer</summary>Pass on outcome, fail on process. Both verdicts are reported: the next time the licence is suspended, the same behaviour breaks the policy.</details>
#
# 2. What does a transcript-only review miss?
# <details><summary>Answer</summary>Whether the world ended in the right state: a correct-looking sequence of calls can still write the wrong fee or skip the handoff.</details>
#
# 3. Why grade the final state rather than the final message?
# <details><summary>Answer</summary>The message is a claim; the state is what the office acts on. A message can say "renewed" when nothing was written, or the reverse.</details>
#
# ## Carry forward
#
# `artifacts/D3_1/graded_runs.csv`. Lab 3.2 runs the same two graders over trials; the course's versions are
# `assistant_suite.agent_outcome` and `assistant_suite.agent_process`.
