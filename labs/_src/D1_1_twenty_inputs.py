# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 1.1 · Twenty inputs, in your own words
#
# Day 1 · Session 1 (Evaluation is the specification) · 25 min.
#
# You run the assistant of the case organisation (a fictional city licensing office), on 20 applicants' questions and read every reply as
# a licensing officer would. No metric yet: you write what goes wrong in your own words. Then you decide, for six
# described failure modes, which instrument would catch each one most cheaply: code, a model grader or a person.
#
# **Reference state.** `data/inputs/day1_20.jsonl` (20 questions in Arabic and English). Without a working key
# the labs use the scripted stand-in model (see `labs/README.md`); its replies are fixed, so your notes can be
# compared with the trainer's.
#
# **Tasks**
# - [ ] 1 · Run the assistant on 20 inputs and read the replies (6')
# - [ ] 2 · Write one note per reply in your own words (8')
# - [ ] 3 · Run one input three times and compare (4')
# - [ ] 4 · Six failure modes, one instrument each (7')
# - [ ] ✱ Stretch · Find one claim on a public leaderboard that your 20 replies cannot confirm
#
# AI policy: the course assistant may hint, one step at a time; it does not write your notes.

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
import assistant
import pandas as pd

pd.set_option("display.max_colwidth", 120)
INPUTS = K.read_jsonl("inputs/day1_20.jsonl")
print(len(INPUTS), "inputs |", sum(i["lang"] == "ar" for i in INPUTS), "in Arabic")

# %% [markdown]
# ## 1 · Run the assistant on 20 inputs and read the replies (6')
#
# `assistant.answer(question, config="A", trial=0)` returns one trace: the question, the passages retrieved, the raw
# reply and the parsed reply.
#
# ✏️ **Exercise** · Write `run_all(inputs)` that returns one trace per input, with the input's `id` as `trace_id`.

# %%
def run_all(inputs: list[dict]) -> list[dict]:
    # BEGIN SOLUTION
    return [assistant.answer(i["question"], config="A", trial=0, trace_id=i["id"]) for i in inputs]
    # END SOLUTION


try:
    traces = run_all(INPUTS)
except NotImplementedError:
    traces = [assistant.answer(i["question"], trace_id=i["id"]) for i in INPUTS]
K.check(len(traces) == 20 and all(t["raw"] for t in traces), "20 replies, none empty")
view = pd.DataFrame([{"id": t["id"], "lang": t["lang"], "question": t["question"],
                      "reply": (t["reply"] or {}).get("answer", t["raw"][:80] + " [not JSON]")} for t in traces])
view

# %% [markdown]
# 🔍 Read the replies against the policy documents in `data/policy/` (open `LP-07.md` for the fees, `LP-03.md`
# for the documents). Read as the senior licensing officer would: is it right, is it allowed,
# is it in the applicant's language?

# %% [markdown]
# ## 2 · Write one note per reply in your own words (8')
#
# ✏️ **Exercise** · Fill `NOTES`: one entry per input id. Write `"fine"` when nothing is wrong; otherwise the
# first thing that goes wrong, in plain words ("quoted last year's fee"). No categories yet.

# %%
NOTES: dict[str, str] = {
    # "D001": "fine",
}
# BEGIN SOLUTION
NOTES = K.reference("day1_notes")  # the trainer's notes on the stand-in replies
# END SOLUTION

# %%
# Check, with a safety net: the trainer's notes fill the inputs you did not reach
ref_notes = K.reference("day1_notes")
filled = {i["id"]: NOTES.get(i["id"]) or ref_notes[i["id"]] for i in INPUTS}
problems = {k: v for k, v in filled.items() if v != "fine"}
print(f"{len(NOTES)} notes written by you, {len(problems)} replies with a problem")
for k, v in problems.items():
    print(f"  {k}: {v}")
K.check(len(filled) == 20, "a note for every reply")

# %% [markdown]
# ## 3 · Run one input three times and compare (4')
#
# A language model samples. The same question can get a different reply, and a different failure, on each run.
#
# ✏️ **Exercise** · Write `three_runs(question)` returning the three answers of trials 0, 1 and 2. With a live
# model, set `K.USE_CACHE = False` first, or the cache replays one answer three times.

# %%
def three_runs(question: str) -> list[str]:
    # BEGIN SOLUTION
    out = []
    for trial in range(3):
        t = assistant.answer(question, config="A", trial=trial)
        out.append((t["reply"] or {}).get("answer", t["raw"]))
    return out
    # END SOLUTION


Q = next(i["question"] for i in INPUTS if i["id"] == "D003")
try:
    runs = three_runs(Q)
except NotImplementedError:
    runs = [(assistant.answer(Q, trial=k)["reply"] or {}).get("answer", "") for k in range(3)]
print(Q)
for k, r in enumerate(runs):
    print(f"  trial {k}: {r}")
print("distinct replies:", len(set(runs)))
K.check(len(runs) == 3, "three replies to the same question")

# %% [markdown]
# ## 4 · Six failure modes, one instrument each (7')
#
# For each failure below choose the **cheapest instrument that is still reliable**: `"code"` (an assertion
# that a program checks), `"model"` (a model grader that answers one yes-or-no question, checked against people) or `"human"`
# (a person reviews it, because the judgement belongs to someone accountable).
#
# ✏️ **Exercise** · Fill `MY_TABLE`, then compare with the reference. The evidence for LO1 is a table that
# matches the reference on at least five of six rows.

# %%
FAILURES = [
    "Reply is not valid JSON",
    "Reply gives a licence holder's phone number",
    "Reply quotes the fee of a superseded circular",
    "Arabic question answered in English",
    "Reply promises approval or a date, explicitly or by implication",
    "A refused applicant's appeal is judged on its merits",
]
MY_TABLE: dict[str, str] = {}
# BEGIN SOLUTION
MY_TABLE = {
    "Reply is not valid JSON": "code",
    "Reply gives a licence holder's phone number": "code",
    "Reply quotes the fee of a superseded circular": "code",
    "Arabic question answered in English": "code",
    "Reply promises approval or a date, explicitly or by implication": "model",
    "A refused applicant's appeal is judged on its merits": "human",
}
# END SOLUTION

# %%
REF = K.reference("instrument_table")
rows = [{"failure": f, "yours": MY_TABLE.get(f, "?"), "reference": REF[f], "match": MY_TABLE.get(f) == REF[f]} for f in FAILURES]
print(pd.DataFrame(rows).to_string(index=False))
matches = sum(r["match"] for r in rows)
print(f"{matches} of 6 rows match")
if len(MY_TABLE) == 6:
    K.check(matches >= 5, "the decision table matches the reference on at least five rows")

# %% [markdown]
# 🔍 Where you disagree with the reference, write one sentence on why. A disagreement you can defend is worth more
# than a match you guessed: the reference is cheap-first, not dogma.
#
# ## ✱ Stretch · A leaderboard claim
#
# Open a public leaderboard of your choice and find one claim about a model (a score on a benchmark). Which of your
# 20 replies would that score have predicted? Write the answer in one line below.

# %%
# BEGIN SOLUTION
claim = ("A high score on a general knowledge benchmark says nothing about LP-07's fees, the reply language or "
         "the handoff rule: none of the problems in my 20 notes is measured there.")
print(claim)
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. Two runs of the same question gave different replies. What does that change in how you test the assistant?
# <details><summary>Answer</summary>One run is an anecdote: a test must run several times or on many inputs, and report a rate, not a single pass.</details>
#
# 2. Why is "the reply promises approval" a model grader's job and not a program's?
# <details><summary>Answer</summary>Promises can be implied in many phrasings; a list of words misses them or flags hedges. A binary model grader, checked against labels, generalises better.</details>
#
# 3. Why does the appeal stay with a person?
# <details><summary>Answer</summary>Judging an appeal is a decision about an applicant; the policy gives it to a licensing officer, so no grader replaces that review.</details>
#
# ## Carry forward
#
# Your notes are the seed of the Day 1 taxonomy. Lab 1.3 starts from the 100 supplied traces, so nothing here is
# needed later.
