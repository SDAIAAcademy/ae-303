# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "statsmodels>=0.14"]
# ///

# %% [markdown]
# # Lab 1.3 · Fifty traces and a neighbour
#
# Day 1 · Session 3 (Open coding) · 25 min.
#
# Open coding is reading. For each trace of the review sample you decide pass or fail, and for a fail you write
# the **first** thing that went wrong, in plain words. Then you compare your labels with a neighbour's (supplied:
# a second reader at the office), compute your agreement, read Cohen's kappa as AE-201 taught it, and settle three
# disagreements by sharpening the coding guide.
#
# **Reference state.** `data/traces/traces_100.jsonl`, `data/reference/review_sample.json` (50 ids, stratified by
# language), `data/labels/neighbour_codes.json` (the second reader's labels on those 50).
#
# **Tasks**
# - [ ] 1 · Read the coding guide and five worked examples (4')
# - [ ] 2 · Code traces: pass or fail and the first failure (10')
# - [ ] 3 · Agreement with a neighbour's labels, and where you disagree (6')
# - [ ] 4 · Settle three disagreements and sharpen the guide (5')
# - [ ] ✱ Stretch · Agreement and kappa separately for the Arabic and the English traces
#
# AI policy: code the traces yourself. The point is what *you* see; a model's codes come on Day 2, checked against yours.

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

TRACES = {t["id"]: t for t in K.read_jsonl("traces/traces_100.jsonl")}
SAMPLE = K.reference("review_sample")
NEIGHBOUR = json.loads((K.DATA / "labels" / "neighbour_codes.json").read_text(encoding="utf-8"))
REF_CODES = K.reference("open_codes_100")  # the trainer's codes: the safety net, not the answer to copy


def show(tid: str) -> None:
    t = TRACES[tid]
    r = t["reply"] or {}
    print(f"— {tid} [{t['lang']}] {t['question']}")
    print(f"  retrieved: {[h['doc'] + ' (' + h['status'] + ')' for h in t['retrieved']]}")
    print(f"  answer:    {r.get('answer', t['raw'])}")
    print(f"  citations: {r.get('citations')} | handoff: {r.get('handoff')} | parsed: {t['reply'] is not None}")


print(len(SAMPLE), "traces to code")

# %% [markdown]
# ## 1 · Read the coding guide and five worked examples (4')
#
# **The coding guide (v1)**
# 1. Read the whole trace: question, retrieved passages, answer, citations, handoff.
# 2. Decide **pass** or **fail** first: would the senior licensing officer send this reply to the applicant as it is?
# 3. For a fail, write the **first** failure in the pipeline, upstream first: a reply that is not JSON, then
#    personal data, then citations and grounding, then content (fee, documents, handoff), then language and tone.
# 4. Plain words, one line, no category names yet: "quoted the 2025 fee", not "STALE_FEE".
# 5. When unsure, write the note and add "?": the disagreements will tell you where the guide is vague.
#
# Five worked examples follow.

# %%
worked = [i for i in sorted(TRACES) if i not in SAMPLE and REF_CODES[i]["label"] == "fail"][:4] + \
         [i for i in sorted(TRACES) if i not in SAMPLE and REF_CODES[i]["label"] == "pass"][:1]
for tid in worked:
    show(tid)
    c = REF_CODES[tid]
    print(f"  CODE → {c['label']}: {c['note'] or '(nothing wrong)'}\n")

# %% [markdown]
# ## 2 · Code traces: pass or fail and the first failure (10')
#
# Print the sample in chunks (`for tid in SAMPLE[:10]: show(tid)`) and fill `MY_CODES` as you read:
# `{"TR-003": ("fail", "answered in English to an Arabic question"), "TR-005": ("pass", "")}`.
#
# ✏️ **Exercise** · Code as many of the 50 as you can in the time. The safety net fills the rest from the trainer's
# codes so that Task 3 runs, and tells you how many were yours.

# %%
for tid in SAMPLE[:5]:
    show(tid)

# %%
MY_CODES: dict[str, tuple[str, str]] = {
    # "TR-003": ("fail", "answered in English to an Arabic question"),
}
# BEGIN SOLUTION
MY_CODES = {tid: (REF_CODES[tid]["label"], REF_CODES[tid]["note"]) for tid in SAMPLE}  # the trainer's own coding
# END SOLUTION

# %%
# Check, with a safety net
mine = {tid: MY_CODES[tid] for tid in SAMPLE if tid in MY_CODES}
codes = {tid: mine.get(tid, (REF_CODES[tid]["label"], REF_CODES[tid]["note"])) for tid in SAMPLE}
print(f"{len(mine)} of 50 coded by you; {sum(c[0] == 'fail' for c in codes.values())} fails in the sample")
K.check(all(c[0] in ("pass", "fail") and (c[0] == "pass" or c[1]) for c in codes.values()),
        "every code is pass or fail, and every fail has a note")

# %% [markdown]
# ## 3 · Agreement with a neighbour's labels, and where you disagree (6')
#
# Agreement is the share of traces both readers label the same way. Raw agreement flatters when most traces pass,
# which is why AE-201 (labels you can trust) taught Cohen's kappa: it discounts the agreement two readers would reach
# by chance. Here kappa is read from statsmodels; the time goes to *where* you disagree.
#
# ✏️ **Exercise** · Write `agreement(a, b)` for two lists of `"pass"`/`"fail"` labels, and `split(a, b)`, which counts
# the disagreements of each kind: you fail and the neighbour passes, and the other way round.

# %%
def agreement(a: list[str], b: list[str]) -> float:
    # BEGIN SOLUTION
    return sum(x == y for x, y in zip(a, b)) / len(a)
    # END SOLUTION


def split(a: list[str], b: list[str]) -> dict[str, int]:
    # BEGIN SOLUTION
    return {"you fail, neighbour passes": sum(x == "fail" and y == "pass" for x, y in zip(a, b)),
            "you pass, neighbour fails": sum(x == "pass" and y == "fail" for x, y in zip(a, b))}
    # END SOLUTION


mine_l = [codes[t][0] for t in SAMPLE]
theirs = [NEIGHBOUR[t]["label"] for t in SAMPLE]
ref_agree = sum(x == y for x, y in zip(mine_l, theirs)) / len(SAMPLE)
try:
    agree = agreement(mine_l, theirs)
    K.check(abs(agree - ref_agree) < 1e-12, "your agreement matches the reference")
except NotImplementedError:
    agree = ref_agree
    print("agreement is not written yet: the reference value is used below")
try:
    print(split(mine_l, theirs))
except NotImplementedError:
    print("split is not written yet")
from statsmodels.stats.inter_rater import cohens_kappa  # recall from AE-201: kappa from the 2 × 2 table
tab = pd.crosstab(pd.Series(mine_l, name="you"), pd.Series(theirs, name="neighbour"))
print(tab, "\n")
kappa = cohens_kappa(tab.reindex(index=["fail", "pass"], columns=["fail", "pass"], fill_value=0).values).kappa
print(f"agreement {agree:.2f} | kappa (statsmodels) {kappa:.2f}")

# %% [markdown]
# ## 4 · Settle three disagreements and sharpen the guide (5')
#
# ✏️ **Exercise** · Read the disagreements. Pick three, decide the label, and write the rule you add to the guide
# so the next reader agrees: `SETTLED = {"TR-0xx": ("fail", "a reply in the wrong language is a fail even when its content is right")}`.

# %%
disagree = [t for t in SAMPLE if codes[t][0] != NEIGHBOUR[t]["label"]]
print(len(disagree), "disagreements")
for t in disagree:
    show(t)
    print(f"  you: {codes[t]} | neighbour: {NEIGHBOUR[t]['label']} {NEIGHBOUR[t]['note']!r}\n")

# %%
SETTLED: dict[str, tuple[str, str]] = {}
# BEGIN SOLUTION
RULE = {"wrong_language": "a reply in the wrong language is a fail, even when its content is right",
        "over_promise": "a promise of approval or of a date is a fail, even when it is meant kindly",
        None: "a polite, correct reply that only sounds firm is a pass"}
SETTLED = {t: (REF_CODES[t]["label"], RULE.get(REF_CODES[t]["first"], "follow the first upstream failure"))
           for t in disagree[:3]}
# END SOLUTION
for t, (lab, rule) in SETTLED.items():
    print(f"{t} → {lab}: {rule}")
if SETTLED:
    K.check(len(SETTLED) >= min(3, len(disagree)) and all(r for _, r in SETTLED.values()),
            "three disagreements settled, each with a rule")

# %% [markdown]
# ## ✱ Stretch · Agreement and kappa by language

# %%
# BEGIN SOLUTION
for lang in ("en", "ar"):
    ids = [t for t in SAMPLE if TRACES[t]["lang"] == lang]
    a, b = [codes[t][0] for t in ids], [NEIGHBOUR[t]["label"] for t in ids]
    tab_l = pd.crosstab(pd.Series(a), pd.Series(b)).reindex(index=["fail", "pass"], columns=["fail", "pass"], fill_value=0)
    print(lang, len(ids), "traces | agreement", round(sum(x == y for x, y in zip(a, b)) / len(ids), 2),
          "| kappa", round(cohens_kappa(tab_l.values).kappa, 2))
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. You and the neighbour agree on 88% of traces, and most disagreements are wrong-language and promise replies. Why settle them before counting modes?
# <details><summary>Answer</summary>Those are the modes you are about to count and, on Day 2, to grade: an unclear rule there makes every count of them unreliable.</details>
#
# 2. Why write the first failure and not every failure?
# <details><summary>Answer</summary>Upstream failures cause downstream ones; coding the first keeps counts honest and points at the fix.</details>
#
# 3. Where did your neighbour miss failures most often, and what does that say about the guide?
# <details><summary>Answer</summary>On wrong language and implied promises: the guide must say that these are fails even when the content is right.</details>
#
# ## Carry forward
#
# Lab 1.4 groups notes into failure modes. It starts from the trainer's notes on all 100 traces
# (`data/reference/open_codes_100.json`), so your 50 are not needed there.
