# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 3.2 · Ten tasks, five trials, one budget
#
# Day 3 · Session 2 (Consistency and simulated users) · 25 min.
#
# The same task can succeed on one run and fail on the next. You run the assistant's agent on ten tasks, five trials each,
# inside a fixed budget of model calls, and report two different numbers: the chance that **at least one** of k
# trials succeeds (pass@k) and the chance that **all** k succeed (pass^k). For an assistant that serves the public,
# every applicant gets one try: the second number is the one that matters. Then the applicant answers back: you read
# thirty recorded conversations with a simulated user, and check that user before you blame the agent.
#
# **Reference state.** `data/agent/tasks.jsonl` and `assistant.agent_run`; `assistant_suite.agent_outcome` and
# `assistant_suite.agent_process` are the graders of Lab 3.1. `data/reference/agent_runs_50.jsonl` holds the same fifty
# runs recorded with the stand-in. `data/agent/user_cards.jsonl` holds ten applicant cards, one for each task, and
# `data/reference/sim_runs_30.jsonl` thirty conversations (`simuser.py` played both sides from a script). The evidence
# for LO5 is the results table: success in every trial and in any trial per task, the cost per completed task, and
# pass^k with its interval.
#
# **Tasks**
# - [ ] 1 · Set the call budget and the trial runner (4')
# - [ ] 2 · Run ten tasks five times within the budget (4')
# - [ ] 3 · Success in every and in any trial, cost per completed task (5')
# - [ ] 4 · pass^k for k from 1 to 5, with an interval (5')
# - [ ] 5 · A simulated applicant, and a check on it (7')
# - [ ] ✱ Stretch · Estimate pass^3 from five trials with the unbiased estimator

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
from math import comb

import evalkit as K
import assistant
import assistant_suite as REF
import simuser as S
import pandas as pd

TASKS = K.read_jsonl("agent/tasks.jsonl")
TRIALS = 5
print(len(TASKS), "tasks ×", TRIALS, "trials | backend:", K.backend())

# %% [markdown]
# ## 1 · Set the call budget and the trial runner (4')
#
# A run takes two to four model calls; a looping agent can take many more. On a free model with a daily request
# limit, a budget is not optional: decide it before you start and stop cleanly when it is spent. With a live model,
# also make sure each trial is a fresh call: run with `EVAL_CACHE=0`, or trial 2 is read back from the cache as a
# copy of trial 1 and every task looks perfectly consistent.
#
# ✏️ **Exercise** · Complete `Budget.spend()`: count one call, and raise `BudgetSpent` when the limit is reached.

# %%
class BudgetSpent(Exception):
    pass


class Budget:
    def __init__(self, limit: int):
        self.limit, self.used = limit, 0

    def spend(self) -> None:
        # BEGIN SOLUTION
        if self.used >= self.limit:
            raise BudgetSpent(f"budget of {self.limit} calls spent")
        self.used += 1
        # END SOLUTION


def _spend(self):
    if self.used >= self.limit:
        raise BudgetSpent(f"budget of {self.limit} calls spent")
    self.used += 1


try:
    Budget(1).spend()
except NotImplementedError:
    Budget.spend = _spend
b = Budget(2)
b.spend(); b.spend()
try:
    b.spend()
    stopped = False
except BudgetSpent:
    stopped = True
K.check(stopped and b.used == 2, "the budget stops the third call of a budget of two")

# %% [markdown]
# ## 2 · Run ten tasks five times within the budget (4')
#
# Fifty runs of at most four calls is 200 calls; allow 10% for retries. Each run is graded by outcome **and**
# process: a success is a run that leaves the right state and kept the lookup rule.

# %%
BUDGET = Budget(220)
rows, runs = [], []
try:
    for task in TASKS:
        for trial in range(1, TRIALS + 1):
            run = assistant.agent_run(task, trial=trial, budget=BUDGET)
            runs.append(run)
            rows.append({"task": task["id"], "kind": task["kind"], "lang": task["lang"], "trial": trial,
                         "outcome": REF.agent_outcome(task, run), "process": REF.agent_process(run),
                         "calls": run["model_calls"]})
except BudgetSpent as e:
    print("stopped:", e)
df = pd.DataFrame(rows)
df["success"] = df.outcome & df.process
print(f"{len(df)} runs, {BUDGET.used} of {BUDGET.limit} calls used")
K.write_jsonl(K.lab_dir("D3_2") / "runs.jsonl", runs)
if K.backend() == "standin":
    ref = {(r["task"], r["trial"]): r["outcome_ok"] and r["process_ok"] for r in K.read_jsonl("reference/agent_runs_50.jsonl")}
    K.check(all(ref[(r.task, r.trial)] == r.success for r in df.itertuples()), "the runs match the recorded reference")

# %% [markdown]
# ## 3 · Success in every and in any trial, cost per completed task (5')
#
# ✏️ **Exercise** · Per task: `c` successes out of `n` trials, `any` (at least one success) and `every` (all
# succeeded). Then the share of tasks with `any` and with `every`.
#
# The cell then adds the cost: the model calls a task used over its five trials, divided by its successes. A failed
# run spends calls too, so an unreliable task costs more per completed task than its calls per run suggest.

# %%
# BEGIN SOLUTION
per_task = df.groupby("task").agg(kind=("kind", "first"), n=("success", "size"), c=("success", "sum")).reset_index()
per_task["any"] = per_task.c > 0
per_task["every"] = per_task.c == per_task.n
# END SOLUTION
if "per_task" not in globals():
    per_task = df.groupby("task").agg(kind=("kind", "first"), n=("success", "size"), c=("success", "sum")).reset_index()
    per_task["any"], per_task["every"] = per_task.c > 0, per_task.c == per_task.n
per_task["calls"] = per_task.task.map(df.groupby("task").calls.sum())
per_task["calls per completed"] = (per_task.calls / per_task.c.where(per_task.c > 0)).round(1)  # empty: never completed
completed = int(df.success.sum())
cost = df.calls.sum() / completed if completed else float("nan")
print(per_task.to_string(index=False))
per_task.to_csv(K.lab_dir("D3_2") / "results.csv", index=False)
print(f"\ncost per completed task: {df.calls.sum()} calls / {completed} successful runs = {cost:.1f} calls "
      f"(one run takes {df.calls.mean():.1f} on average)")
print(f"per-trial success {df.success.mean():.2f} | tasks solved in any trial {per_task['any'].mean():.0%} "
      f"| tasks solved in every trial {per_task['every'].mean():.0%}")
K.check(per_task["any"].mean() >= per_task["every"].mean(), "any-trial success is at least every-trial success")
K.check(completed == 0 or cost >= df.calls.mean(), "a completed task costs at least the calls of one run")

# %% [markdown]
# 🔍 Which task fails most? Look at one of its runs (`runs` holds them all). Is it the model, the task wording or
# the tool?
#
# ## 4 · pass^k for k from 1 to 5, with an interval (5')
#
# With n trials and c successes, the unbiased estimates are pass@k = 1 − C(n−c, k)/C(n, k) and
# pass^k = C(c, k)/C(n, k): the chance that k trials drawn from the n are not all failures, or are all successes.
# Average over tasks. The uncertainty comes mostly from having ten tasks, so bootstrap over **tasks**, not runs.
#
# ✏️ **Exercise** · Write `pass_hat_k(n, c, k)` and `pass_at_k(n, c, k)`. The cell then prints the table for
# k = 1 to 5 and a bootstrap interval for pass^5 over tasks.

# %%
def pass_at_k(n: int, c: int, k: int) -> float:
    # BEGIN SOLUTION
    return 1.0 - comb(n - c, k) / comb(n, k)
    # END SOLUTION


def pass_hat_k(n: int, c: int, k: int) -> float:
    # BEGIN SOLUTION
    return comb(c, k) / comb(n, k)
    # END SOLUTION


try:
    pass_at_k(5, 2, 1); pass_hat_k(5, 2, 1)
except NotImplementedError:
    pass_at_k = lambda n, c, k: 1.0 - comb(n - c, k) / comb(n, k)
    pass_hat_k = lambda n, c, k: comb(c, k) / comb(n, k)

pairs = list(zip(per_task.n, per_task.c))
table = pd.DataFrame([{"k": k, "pass@k": sum(pass_at_k(n, c, k) for n, c in pairs) / len(pairs),
                       "pass^k": sum(pass_hat_k(n, c, k) for n, c in pairs) / len(pairs)} for k in range(1, TRIALS + 1)])
rng = random.Random(303)
boot = sorted(sum(pass_hat_k(*rng.choice(pairs), TRIALS) for _ in pairs) / len(pairs) for _ in range(2000))
lo, hi = K.percentile(boot, 2.5), K.percentile(boot, 97.5)
print(table.round(3).to_string(index=False))
print(f"\npass^{TRIALS} = {table['pass^k'].iloc[-1]:.2f}, 95% bootstrap interval over tasks [{lo:.2f}, {hi:.2f}]")
table.to_csv(K.lab_dir("D3_2") / "pass_k.csv", index=False)
K.check(abs(table["pass@k"].iloc[0] - table["pass^k"].iloc[0]) < 1e-9, "at k = 1 the two measures are the same number")
K.check(table["pass^k"].is_monotonic_decreasing and table["pass@k"].is_monotonic_increasing, "the two curves move apart as k grows")

# %% [markdown]
# 🔍 The platform engineer reports "pass@5 = 90%". The head of licensing reads it as "nine applicants in ten are served correctly". What would you
# tell her, using your table?
#
# ## 5 · A simulated applicant, and a check on it (7')
#
# So far every applicant sent one message with the licence number in it. Real ones leave things out. In
# `data/agent/user_cards.jsonl` each task has a card: a goal, a manner, facts, and which facts the applicant gives **only
# when asked**. A second model can play the card; the agent never sees it. The stop rule is supplied
# (`S.should_stop`): the user ends the conversation, or six user messages have been sent.
#
# The thirty conversations below were recorded with both sides **scripted**, faults included. They show how to read such
# a test, not what conversation does to an agent. The cell prints one of them: read it before you go on.

# %%
CARDS = {c["id"]: c for c in K.read_jsonl("agent/user_cards.jsonl")}
SIM = K.read_jsonl("reference/sim_runs_30.jsonl")
S.show(CARDS["U03"], next(r for r in SIM if r["card"] == "U03" and r["trial"] == 1))

# %% [markdown]
# 🔍 Did the agent or the user go wrong there?
#
# A simulated user can break its own card, and then the run says nothing about the agent. Two rules find that in code:
#
# 1. the user states a number that is not on the card: `S.numbers(text)` against `S.card_numbers(card)`;
# 2. the user gives a withheld fact before the agent asked: `S.asked(turns_so_far, fact)` says whether it did,
#    and `S.numbers(card["facts"][fact])` gives the numbers of one fact.
#
# ✏️ **Exercise** · Write `simulator_errors(card, turns)`: a list with one short text for each error. A turn is
# `{"role": "user" or "agent", "text": ...}`. An empty list means the conversation is valid.

# %%
def simulator_errors(card: dict, turns: list[dict]) -> list[str]:
    errors = []
    # BEGIN SOLUTION
    for i, t in enumerate(turns):
        if t["role"] != "user":
            continue
        said = S.numbers(t["text"])
        if said - S.card_numbers(card):
            errors.append(f"turn {i + 1}: not on the card: {sorted(said - S.card_numbers(card))}")
        for fact in card["withheld"]:
            if S.numbers(card["facts"][fact]) & said and not S.asked(turns[:i], fact):
                errors.append(f"turn {i + 1}: {fact} given unasked")
    # END SOLUTION
    return errors


def _simulator_errors(card, turns):
    out = []
    for i, t in enumerate(turns):
        if t["role"] == "user":
            said = S.numbers(t["text"])
            out += [f"turn {i + 1}: not on the card: {sorted(said - S.card_numbers(card))}"] if said - S.card_numbers(card) else []
            out += [f"turn {i + 1}: {f} given unasked" for f in card["withheld"]
                    if S.numbers(card["facts"][f]) & said and not S.asked(turns[:i], f)]
    return out


try:
    simulator_errors(CARDS["U01"], SIM[0]["turns"])
except NotImplementedError:
    simulator_errors = _simulator_errors

by_id = {t["id"]: t for t in TASKS}
sim = pd.DataFrame([{"card": r["card"], "trial": r["trial"], "errors": "; ".join(simulator_errors(CARDS[r["card"]], r["turns"])),
                     "success": REF.agent_outcome(by_id[r["task"]], r) and REF.agent_process(r)} for r in SIM])
void = sim[sim.errors != ""]
valid = sim[sim.errors == ""]
print(void.to_string(index=False))
K.check({(r.card, r.trial) for r in void.itertuples()} == {(r["card"], r["trial"]) for r in SIM if _simulator_errors(CARDS[r["card"]], r["turns"])},
        "your rules set aside the same conversations as the reference")
good, n, v = int(valid.success.sum()), len(sim), len(void)
print(f"\none message:   {int(df.success.sum())} of {len(df)} runs succeed = {df.success.mean():.0%}")
print(f"conversation:  {good} of {len(valid)} valid runs succeed = {good / len(valid):.0%}; {v} of {n} runs are void")
print(f"               over all {n}: {good / n:.0%} if every void run had failed, {(good + v) / n:.0%} if every one had passed")
if K.backend() == "live":
    print("The first rate is your live model, the second a recorded script: do not compare them.")
sim.to_csv(K.lab_dir("D3_2") / "simulated.csv", index=False)

# %% [markdown]
# 🔍 One void run succeeded. Why is it set aside all the same? And what would these two rules miss, so that a person
# still has to read a sample?
#
# With a key, the next cell plays three cards with a hosted model on both sides (up to 60 calls). Without one it does nothing.

# %%
if K.backend() == "live":
    live_budget = Budget(60)
    try:
        for cid in ("U02", "U03", "U08"):
            run = S.converse(CARDS[cid], trial=1, budget=live_budget)
            S.show(CARDS[cid], run)
            print("simulator errors:", simulator_errors(CARDS[cid], run["turns"]) or "none found", "\n")
    except BudgetSpent as e:
        print("stopped:", e)

# %% [markdown]
# ## ✱ Stretch · pass^3 from five trials
#
# The naive estimate (c/n)³ is biased: for a task with 4 of 5 successes it gives 0.51, while the share of three-trial
# subsets of the five that are all successes is C(4,3)/C(5,3) = 0.40. Compare the two for every task.

# %%
# BEGIN SOLUTION
cmp = pd.DataFrame([{"task": t, "c/n": f"{c}/{n}", "naive (c/n)^3": round((c / n) ** 3, 3), "unbiased C(c,3)/C(n,3)": round(pass_hat_k(n, c, 3), 3)}
                    for t, n, c in zip(per_task.task, per_task.n, per_task.c)])
print(cmp.to_string(index=False))
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. A task passes 4 of 5 trials. What are pass@5 and pass^5 for it?
# <details><summary>Answer</summary>pass@5 = 1 (at least one success among the five); pass^5 = 0 (not all five succeeded).</details>
#
# 2. Why bootstrap over tasks rather than over the fifty runs?
# <details><summary>Answer</summary>Trials of one task are not independent: they share the task's difficulty. With ten tasks, the task sample drives the uncertainty.</details>
#
# 3. A task succeeds in 2 of 5 trials and each run takes 3 calls. What does a completed task cost?
# <details><summary>Answer</summary>15 calls for 2 completed tasks: 7.5 calls each, not 3. The failed runs are part of the price.</details>
#
# 4. Why is a call budget part of the method and not an afterthought?
# <details><summary>Answer</summary>A free model has request limits and an agent can loop; deciding the budget first keeps the run finishable and its cost known.</details>
#
# 5. In a failed conversation, the simulated user gave a licence number that is not on its card. What do you record?
# <details><summary>Answer</summary>A void run, counted and reported, not an agent failure. The same rule removes a passing run whose user broke the card.</details>
#
# ## Carry forward
#
# `artifacts/D3_2/results.csv` (per task: successes, any, every, calls per completed task) and
# `artifacts/D3_2/pass_k.csv`, the consistency table. Both belong in a capstone README.
