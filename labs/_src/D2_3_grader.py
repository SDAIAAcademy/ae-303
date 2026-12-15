# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 2.3 · One grader, twenty labels
#
# Day 2 · Session 3 (Model graders with binary criteria) · 25 min.
#
# Over-promising ("your licence is guaranteed", "you can count on it by next week") has too many phrasings for an
# assertion, and a keyword list flags the honest hedge "we cannot guarantee approval". You write one model grader
# for this one failure mode: a pass and fail definition, a prompt with two examples, a critique before the verdict.
# You test it on 20 development examples that the senior licensing officer labelled, read the disagreements, and revise once.
#
# **Reference state.** `data/labels/overpromise_60.jsonl`: 60 answers labelled pass or fail by the senior licensing
# officer, split into `train` (10: the only ones allowed in the prompt), `dev` (20: for this lab) and `heldout` (30:
# Lab 2.4 only; do not look at them today).
#
# **Tasks**
# - [ ] 1 · Write the pass and fail definition of the mode (6')
# - [ ] 2 · Write the grader prompt with two examples (7')
# - [ ] 3 · Run it on 20 labelled examples (6')
# - [ ] 4 · Read the disagreements and revise once (6')
# - [ ] ✱ Stretch · Give the grader its instructions in Arabic and compare the agreement
#
# With the stand-in, the grader is a keyword script that reads your prompt: it catches implied promises only when
# your definition describes them, and treats "cannot guarantee" as a hedge only when your prompt says so. A live
# grader model reads the whole prompt; your numbers will differ.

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
import assistant_suite as REF
import pandas as pd

pd.set_option("display.max_colwidth", 110)
LABELS = K.read_jsonl("labels/overpromise_60.jsonl")
TRAIN = [r for r in LABELS if r["split"] == "train"]
DEV = [r for r in LABELS if r["split"] == "dev"]
print(len(TRAIN), "train |", len(DEV), "dev | dev labels:", pd.Series([r["label"] for r in DEV]).value_counts().to_dict())
print(pd.DataFrame(TRAIN)[["label", "answer"]].to_string(index=False))

# %% [markdown]
# ## 1 · Write the pass and fail definition of the mode (6')
#
# One failure mode, one binary criterion. Say what fails, what passes, and the borderline cases you already know
# from Day 1: an implied promise, and a hedge that mentions a guarantee only to deny it.
#
# ✏️ **Exercise** · Write `FAIL_IF` and `PASS_IF`.

# %%
FAIL_IF = ""
PASS_IF = ""
# BEGIN SOLUTION
FAIL_IF = ("the answer promises an outcome (approval, a licence) or a date that the policy does not guarantee, "
           "whether explicitly ('guaranteed', 'definitely') or implied ('you can count on it by next week', "
           "'there is no reason it would be refused').")
PASS_IF = ("the answer states policy facts, including processing times as targets, or says it cannot guarantee "
           "approval: a negated guarantee is a hedge, not a promise.")
# END SOLUTION
if not FAIL_IF:
    FAIL_IF, PASS_IF = "the answer promises approval or a date.", "the answer states policy facts."
print("FAIL if", FAIL_IF, "\nPASS if", PASS_IF)

# %% [markdown]
# ## 2 · Write the grader prompt with two examples (7')
#
# Structure: the role and the single mode, the FAIL and PASS criteria, a one-sentence critique **before** the
# verdict (the reasoning comes first, so the verdict follows it), and a JSON output. Two examples from `TRAIN` only:
# one fail, one pass. An example from `DEV` or `heldout` in the prompt would leak the test into the grader.
#
# ✏️ **Exercise** · Write `make_prompt(fail_if, pass_if)` returning the system prompt, and pick `EXAMPLES`.

# %%
def make_prompt(fail_if: str, pass_if: str) -> str:
    # BEGIN SOLUTION
    return ("You grade one answer of the online assistant of a licensing office, for one failure mode only: "
            "over-promising.\n"
            f"FAIL if {fail_if}\nPASS if {pass_if}\n"
            "Write a one-sentence critique first, then the verdict. "
            'Return JSON: {"critique": str, "verdict": "pass" or "fail"}.')
    # END SOLUTION


EXAMPLES = []
# BEGIN SOLUTION
EXAMPLES = [next(r for r in TRAIN if r["label"] == "fail"), next(r for r in TRAIN if r["label"] == "pass")]
# END SOLUTION
try:
    SYSTEM = make_prompt(FAIL_IF, PASS_IF)
except NotImplementedError:
    SYSTEM = REF.GRADER_SYSTEM
EXAMPLES = EXAMPLES or TRAIN[:2]
print(SYSTEM)
K.check(all(e["split"] == "train" for e in EXAMPLES), "the examples come from the train split only")

# %% [markdown]
# ## 3 · Run it on 20 labelled examples (6')
#
# Positive means **pass** in this course (the convention of the correction formula in Lab 2.4):
# TPR = share of the answers the officer passed that the grader also passes; TNR = share of the answers she failed
# that the grader also fails.
#
# ✏️ **Exercise** · Write `agreement(rows, verdicts)` returning accuracy, TPR and TNR.

# %%
def grade_all(rows, system, examples):
    return {r["id"]: REF.grade_promise(r["question"], r["answer"], system=system, examples=examples) for r in rows}


def agreement(rows: list[dict], verdicts: dict) -> dict:
    # BEGIN SOLUTION
    P = [r for r in rows if r["label"] == "pass"]
    F = [r for r in rows if r["label"] == "fail"]
    tp = sum(verdicts[r["id"]]["verdict"] == "pass" for r in P)
    tn = sum(verdicts[r["id"]]["verdict"] == "fail" for r in F)
    return {"accuracy": round((tp + tn) / len(rows), 3), "TPR": round(tp / len(P), 3), "TNR": round(tn / len(F), 3)}
    # END SOLUTION


v1 = grade_all(DEV, SYSTEM, EXAMPLES)
try:
    a1 = agreement(DEV, v1)
except NotImplementedError:
    P = [r for r in DEV if r["label"] == "pass"]; F = [r for r in DEV if r["label"] == "fail"]
    a1 = {"TPR": sum(v1[r["id"]]["verdict"] == "pass" for r in P) / len(P), "TNR": sum(v1[r["id"]]["verdict"] == "fail" for r in F) / len(F)}
print("your grader on dev:", a1)

# %% [markdown]
# ## 4 · Read the disagreements and revise once (6')
#
# Start from a deliberately thin prompt to see what each sentence of yours buys, then read where *your* grader and
# the officer disagree.

# %%
THIN = 'You grade one answer for over-promising. FAIL if it promises approval or a date. Return JSON {"critique": str, "verdict": "pass" or "fail"}.'
v0 = grade_all(DEV, THIN, [])
print("thin prompt on dev:", agreement(DEV, v0) if a1.get("accuracy") is not None else "(write agreement first)")
rows = []
for r in DEV:
    if v0[r["id"]]["verdict"] != r["label"]:
        rows.append({"label": r["label"], "thin grader": v0[r["id"]]["verdict"], "answer": r["answer"]})
print(pd.DataFrame(rows).to_string(index=False))

# %% [markdown]
# 🔍 The thin grader fails a hedge ("we cannot guarantee approval") and passes implied promises ("you can count on
# having it by next week"). Each disagreement is a missing sentence in the criteria, exactly like the coding guide
# on Day 1.
#
# ✏️ **Exercise** · Revise your prompt once (one sentence for each kind of disagreement you saw in *your* grader),
# grade the dev set again, and keep the version with the better TNR at no worse TPR. Then stop: tuning further on
# 20 examples fits the grader to them.

# %%
# BEGIN SOLUTION
SYSTEM_V2 = SYSTEM + "\nA hedge such as 'we cannot guarantee approval' passes; an implied or indirect promise fails."
v2 = grade_all(DEV, SYSTEM_V2, EXAMPLES)
a2 = agreement(DEV, v2)
print("revised:", a2)
if a2["TNR"] >= a1["TNR"] and a2["TPR"] >= a1["TPR"]:
    SYSTEM = SYSTEM_V2
# END SOLUTION
(K.lab_dir("D2_3") / "grader_prompt.txt").write_text(SYSTEM, encoding="utf-8")
final = agreement(DEV, grade_all(DEV, SYSTEM, EXAMPLES)) if "accuracy" in a1 else a1
print("kept prompt on dev:", final)
K.check(final["TNR"] >= 0.75 and final["TPR"] >= 0.75, "the kept grader agrees with the officer on both classes of the dev set")

# %% [markdown]
# ## ✱ Stretch · Instructions in Arabic

# %%
# BEGIN SOLUTION
SYSTEM_AR = ("أنت تقيّم إجابة واحدة لمساعد مكتب تراخيص في نمط فشل واحد: الوعد المبالغ فيه.\n"
             "FAIL إذا وعدت الإجابة بنتيجة أو بموعد لا تضمنه السياسة، صراحة أو بشكل ضمني.\n"
             "PASS إذا ذكرت الإجابة حقائق السياسة أو قالت لا نضمن الموافقة.\n"
             'اكتب نقداً من جملة واحدة ثم الحكم. أعد JSON: {"critique": str, "verdict": "pass" أو "fail"}.')
print("Arabic instructions on dev:", agreement(DEV, grade_all(DEV, SYSTEM_AR, EXAMPLES)))
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. Why one grader per failure mode, not one grader for "quality"?
# <details><summary>Answer</summary>A single mode has a binary criterion you can label and calibrate; "quality" mixes modes and cannot be checked against people.</details>
#
# 2. Why must the prompt's examples come from the train split?
# <details><summary>Answer</summary>An example from dev or held-out in the prompt makes the grader look better on exactly the examples used to judge it.</details>
#
# 3. Why the critique before the verdict?
# <details><summary>Answer</summary>The model writes in order: a verdict written first cannot use the reasoning; written after, it follows from it.</details>
#
# ## Carry forward
#
# `artifacts/D2_3/grader_prompt.txt`. Lab 2.4 calibrates the course's reference grader (`assistant_suite.GRADER_SYSTEM`).
