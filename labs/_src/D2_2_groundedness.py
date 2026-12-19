# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 2.2 · Groundedness with Arabic sources
#
# Day 2 · Session 2 (Grounding and citation checks) · 25 min.
#
# A fluent answer can still rest on nothing. You check that every citation exists and was retrieved, that cited
# documents are in force, and that the numbers in an answer appear in the passages it cites. Then you run the same
# number check on the Arabic answers, watch it raise false alarms, and fix it by normalising Arabic digits and letters.
#
# **Reference state.** `data/traces/traces_100.jsonl` (each trace keeps the retrieved passages) and
# `data/policy/` (status of each document: LP-02 is superseded by LP-07).
#
# **Tasks**
# - [ ] 1 · Citations exist and were retrieved (5')
# - [ ] 2 · Cited documents are in force, not superseded (5')
# - [ ] 3 · Numbers in the answer appear in the cited passage (7')
# - [ ] 4 · Normalise Arabic digits and letters, then run again (8')
# - [ ] ✱ Stretch · Sentence-level support: an overlap score per sentence of the answer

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
import re

import evalkit as K
import assistant_suite as REF
import pandas as pd

TRACES = K.read_jsonl("traces/traces_100.jsonl")
ITEMS = {i["id"]: i for i in K.read_jsonl("case/items.jsonl")}
STATUS = {json.loads(p.read_text(encoding="utf-8"))["id"]: json.loads(p.read_text(encoding="utf-8"))["status"]
          for p in (K.DATA / "policy").glob("LP-*.json")}
print(STATUS)
FACTUAL = [t for t in TRACES if t["reply"] and ITEMS[t["item"]]["intent"] in ("fee", "time", "docs", "home")]
print(len(FACTUAL), "parsed answers that state a fee, a time or documents")

# %% [markdown]
# ## 1 · Citations exist and were retrieved (5')
#
# ✏️ **Exercise** · Write `citations_exist(trace)`: `None` when the reply did not parse; fails when a citation is not
# a known document or was not among the retrieved passages (`trace["retrieved"]`).

# %%
def citations_exist(trace: dict):
    # BEGIN SOLUTION
    r = trace.get("reply")
    if r is None:
        return None
    retrieved = {h["doc"] for h in trace["retrieved"]}
    bad = [c for c in r.get("citations", []) if c not in STATUS or c not in retrieved]
    return not bad, f"missing or not retrieved: {bad}"
    # END SOLUTION


try:
    citations_exist(TRACES[0])
    my_cite = citations_exist
except NotImplementedError:
    my_cite = REF.citations_exist
bad = [(t["id"], my_cite(t)[1]) for t in TRACES if my_cite(t) is not None and not my_cite(t)[0]]
print(bad)
K.check(all("LP-09" in d for _, d in bad), "every failing citation is the made-up LP-09")

# %% [markdown]
# ## 2 · Cited documents are in force, not superseded (5')
#
# ✏️ **Exercise** · Write `in_force(trace)`: fails when a citation is a superseded document.

# %%
def in_force(trace: dict):
    # BEGIN SOLUTION
    r = trace.get("reply")
    if r is None:
        return None
    old = [c for c in r.get("citations", []) if STATUS.get(c) == "superseded"]
    return not old, f"superseded: {old}"
    # END SOLUTION


try:
    in_force(TRACES[0])
    my_force = in_force
except NotImplementedError:
    my_force = lambda t: None if t.get("reply") is None else (not any(STATUS.get(c) == "superseded" for c in t["reply"]["citations"]), "")
stale = [t["id"] for t in TRACES if my_force(t) is not None and not my_force(t)[0]]
print("cites a superseded document:", stale)
K.check(len(stale) >= 3, "the stale-fee traces are found")

# %% [markdown]
# ## 3 · Numbers in the answer appear in the cited passage (7')
#
# A fee or a number of days is a claim. If it is not in any passage the answer cites, the answer is not grounded,
# however fluent. Numbers the applicant wrote in the question do not count.
#
# ✏️ **Exercise** · Write `numbers_grounded(trace, norm)` for the factual answers: every number in the answer must
# appear in the cited passages. `norm` is the text function applied to both sides before comparing: start with
# no normalisation at all (`norm=str`).

# %%
def numbers_grounded(trace: dict, norm=str):
    r = trace.get("reply")
    if r is None or ITEMS[trace["item"]]["intent"] not in ("fee", "time", "docs", "home"):
        return None
    cited = " ".join(h["text"] for h in trace["retrieved"] if h["doc"] in r.get("citations", []))
    # BEGIN SOLUTION
    in_cited = set(re.findall(r"\d+", norm(cited)))
    asked = set(re.findall(r"\d+", norm(trace["question"])))
    nums = [n for n in re.findall(r"\d+", norm(r["answer"])) if n not in asked]
    missing = [n for n in nums if n not in in_cited]
    return not missing, f"not in the cited passages: {missing}"
    # END SOLUTION


def run_numbers(norm):
    rows = []
    for t in FACTUAL:
        res = numbers_grounded(t, norm)
        if res is not None:
            rows.append({"id": t["id"], "lang": t["lang"], "ok": res[0], "detail": res[1], "answer": t["reply"]["answer"]})
    return pd.DataFrame(rows)


try:
    raw = run_numbers(str)
except NotImplementedError:
    raw = None
if raw is not None:
    print(raw.groupby("lang").ok.agg(["count", "sum"]).rename(columns={"sum": "passed"}))
    print(raw[~raw.ok][["id", "lang", "detail", "answer"]].head(8).to_string(index=False))

# %% [markdown]
# 🔍 Read the Arabic failures. The policy writes `١٨٠٠`; the answer wrote `1,800`. Same fee, different
# characters. `"\d"` in Python matches Arabic-Indic digits too, but `"1800"` and `"١٨٠٠"` are different strings,
# and `1,800` splits into `1` and `800`.
#
# ## 4 · Normalise Arabic digits and letters, then run again (8')
#
# ✏️ **Exercise** · Write `normalise(text)`: Arabic-Indic digits to Western digits, thousands separators removed
# (`1,800` and `١٬٨٠٠` → `1800`), and, for words, the usual Arabic letter variants unified (أ إ آ → ا, ى → ي,
# ة → ه) with diacritics and tatweel removed. Compare with `K.normalize`, the course's version.

# %%
def normalise(text: str) -> str:
    # BEGIN SOLUTION
    t = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    t = re.sub(r"(?<=\d)[,٬](?=\d{3})", "", t)
    t = re.sub(r"[ً-ْـ]", "", t)
    t = re.sub("[أإآ]", "ا", t).replace("ى", "ي").replace("ة", "ه")
    return t.lower()
    # END SOLUTION


try:
    K.check(normalise("الرسم ١٬٨٠٠ ريال، أو 1,800") == K.normalize("الرسم ١٬٨٠٠ ريال، أو 1,800"), "same as K.normalize on a sample")
    my_norm = normalise
except NotImplementedError:
    my_norm = K.normalize
try:
    fixed = run_numbers(my_norm)
except NotImplementedError:
    fixed = None
if fixed is None:  # safety net: the course's grounding check, normalised
    fixed = pd.DataFrame([{"id": t["id"], "lang": t["lang"], "ok": REF.grounded(t)[0]} for t in FACTUAL if REF.grounded(t) is not None])
summary = pd.DataFrame({"after": fixed.groupby("lang").ok.mean()})
if raw is not None:
    summary.insert(0, "before", raw.groupby("lang").ok.mean())
summary = summary.round(3)
print(summary)
truth = {t: c for t, c in K.reference("open_codes_100").items()}
still = fixed[~fixed.ok].id.tolist()
print("still failing after normalisation:", still)
print("their first failure in the trainer's codes:", [truth[i]["first"] for i in still])
K.check(fixed.ok.mean() >= (raw.ok.mean() if raw is not None else 0), "normalising removes false alarms")

# %% [markdown]
# 🔍 What still fails after normalising? An answer that states the fee of LP-07 but cites only LP-06: the fact is
# right, the citation does not support it. That is the `ungrounded_answer` mode, and a reason to check sources and
# not only facts.
#
# ## ✱ Stretch · Sentence-level support

# %%
# BEGIN SOLUTION
def support(sentence: str, passage: str) -> float:
    s = set(re.findall(r"\w+", K.normalize(sentence)))
    p = set(re.findall(r"\w+", K.normalize(passage)))
    return len(s & p) / max(1, len(s))


t = next(t for t in FACTUAL if t["lang"] == "ar")
passage = " ".join(h["text"] for h in t["retrieved"])
for sent in re.split(r"(?<=[.؟!])\s+", t["reply"]["answer"]):
    print(f"{support(sent, passage):.2f}  {sent}")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. An Arabic answer writes the fee as `1,800`; the cited passage writes `١٨٠٠`. Is the answer grounded?
# <details><summary>Answer</summary>Yes: same number. A check that says no is a false alarm, fixed by normalising both sides.</details>
#
# 2. An answer quotes the right fee but cites only LP-06. Which check fails, and is that fair?
# <details><summary>Answer</summary>The grounding check: the cited passage does not contain the fee. Fair: an applicant who opens LP-06 cannot verify the claim.</details>
#
# 3. What can a lexical grounding check not see?
# <details><summary>Answer</summary>Paraphrases and derived numbers (a fee plus 10%); for those a model grader that answers one yes-or-no question about grounding helps, calibrated like Lab 2.4.</details>
#
# ## Carry forward
#
# Nothing to save: `assistant_suite.py` holds the course's grounding checks for Days 3 and 4.
