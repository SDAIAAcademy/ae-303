# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 4.1 · Freeze golden v1
#
# Day 4 · Session 1 (Golden sets, leakage and generated cases) · 25 min.
#
# The 120 golden items of Day 3 decide releases from now on, so they must not change silently and must not overlap
# with anything the assistant was tuned on. You version the set with a content hash and a manifest, look for items that
# repeat the six examples in the assistant's prompt (exactly, and after normalising case, punctuation, Arabic diacritics and
# tatweel), remove them, and freeze version 1. Then you prepare the next version: thirty generated questions for its
# thinnest slice, Arabic renewals, cleaned and judged before any of them may count.
#
# **Reference state.** `data/golden/items_120.jsonl` (questions with their expected answers) and
# `data/prompt_examples.jsonl` (the six examples in the assistant's prompt). `data/golden/golden_v1.jsonl` and its manifest
# are the course's frozen result. `data/golden/candidates_30.jsonl` holds the generated questions and `data/golden/seeds_3.jsonl`
# the three an officer wrote for them; a script wrote the thirty in a model's place, faults included. The evidence for LO7 is the manifest with its hash and the list of removed items.
#
# **Tasks**
# - [ ] 1 · Version the labelled items with a content hash and a manifest (6')
# - [ ] 2 · Exact and near-duplicate overlap with prompt examples (6')
# - [ ] 3 · Remove the leaks, freeze again, record the change (4')
# - [ ] 4 · Clean thirty generated candidates: duplicates, then leaks (5')
# - [ ] 5 · Judge eight of them as the officer (4')
# - [ ] ✱ Stretch · Check the golden set against the grader's development examples too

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

import hashlib
import json
import re

import evalkit as K
import pandas as pd

ITEMS = K.read_jsonl("golden/items_120.jsonl")
EXAMPLES = K.read_jsonl("prompt_examples.jsonl")
OUT = K.lab_dir("D4_1")
print(len(ITEMS), "candidate items |", len(EXAMPLES), "prompt examples")

# %% [markdown]
# ## 1 · Version the labelled items with a content hash and a manifest (6')
#
# A golden item is a question with what a correct answer must contain: a fee, a list of documents, a processing
# time, a handoff, a refusal. For home-business and out-of-scope questions `expect` is empty: the suite's general
# checks (language, citations, grounding) are the whole expectation. An item with no `expect` field at all was never
# labelled and cannot gate anything. This cell keeps the labelled items and shows how they spread.

# %%
GOLD = [it for it in ITEMS if "expect" in it and all(it.get(k) for k in ("id", "lang", "intent", "question"))]
print(pd.crosstab(pd.Series([g["intent"] for g in GOLD], name="intent"), pd.Series([g["lang"] for g in GOLD], name="lang"), margins=True))
K.check(len(GOLD) == 120, "120 labelled items")

# %% [markdown]
# The hash of the file's bytes identifies the set: if anyone edits one item, the hash changes and the gate can refuse
# to compare results across versions. Write the items one JSON object per line (`K.write_jsonl`), hash the bytes with
# SHA-256, and write a manifest beside the file.
#
# ✏️ **Exercise** · Write `freeze(items, path, version)` that writes the file and returns the manifest
# `{"name", "version", "items", "sha256"}`.

# %%
def freeze(items: list[dict], path: Path, version: str) -> dict:
    # BEGIN SOLUTION
    K.write_jsonl(path, items)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"name": "assistant-golden", "version": version, "items": len(items), "sha256": digest}
    # END SOLUTION


def _freeze(items, path, version):
    K.write_jsonl(path, items)
    return {"name": "assistant-golden", "version": version, "items": len(items), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


try:
    m0 = freeze(GOLD, OUT / "golden_v0.jsonl", "0.1.0")
except NotImplementedError:
    freeze = _freeze
    m0 = freeze(GOLD, OUT / "golden_v0.jsonl", "0.1.0")
print(json.dumps(m0, indent=1))
ref = json.loads((K.DATA / "golden" / "golden_v1.manifest.json").read_text(encoding="utf-8"))
same = hashlib.sha256((K.DATA / "golden" / "golden_v1.jsonl").read_bytes()).hexdigest() == ref["sha256"]
K.check(same, "the supplied golden v1 file matches the hash in its manifest")

# %% [markdown]
# 🔍 Open `golden_v0.jsonl`, change one character of one question, and hash it again. What would the gate do with
# results measured on the edited file?
#
# ## 2 · Exact and near-duplicate overlap with prompt examples (6')
#
# An item that repeats a prompt example measures memory, not behaviour: the assistant sees the answer in its own prompt.
# Compare on a normalised key: `K.normalize` folds case, Arabic-Indic digits, letter variants, diacritics and tatweel;
# then keep only the words. Two kinds of overlap:
#
# - **exact**: the normalised keys are equal;
# - **near-duplicate**: every word of the example appears in the item (a greeting added in front, for instance).
#
# ✏️ **Exercise** · Write `overlaps(items, examples)` returning `[{"item", "example", "kind"}]`.

# %%
def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9؀-ۿ]+", K.normalize(text))


def overlaps(items: list[dict], examples: list[dict]) -> list[dict]:
    found = []
    # BEGIN SOLUTION
    for it in items:
        w_item = words(it["question"])
        for ex in examples:
            w_ex = words(ex["question"])
            if w_item == w_ex:
                found.append({"item": it["id"], "example": ex["id"], "kind": "exact"})
            elif set(w_ex) <= set(w_item):
                found.append({"item": it["id"], "example": ex["id"], "kind": "near-duplicate"})
    # END SOLUTION
    return found


def _overlaps(items, examples):
    out = []
    for it in items:
        for ex in examples:
            a, b = words(it["question"]), words(ex["question"])
            if a == b or set(b) <= set(a):
                out.append({"item": it["id"], "example": ex["id"], "kind": "exact" if a == b else "near-duplicate"})
    return out


try:
    leaks = overlaps(GOLD, EXAMPLES)
except NotImplementedError:
    leaks = _overlaps(GOLD, EXAMPLES)
qs = {g["id"]: g["question"] for g in GOLD}
print(pd.DataFrame([{**l, "question": qs[l["item"]]} for l in leaks]).to_string(index=False))
raw_exact = [g["id"] for g in GOLD for ex in EXAMPLES if g["question"] == ex["question"]]
print(f"\nwithout normalising, an exact string match finds {len(raw_exact)}: {raw_exact}")
ref_leaks = {l["item"] for l in K.reference("leaks")}
K.check({l["item"] for l in leaks} == ref_leaks, f"all {len(ref_leaks)} overlapping items found")

# %% [markdown]
# 🔍 G089 is the Arabic example PE-4 with diacritics and a stretched letter (tatweel). Print `K.normalize` of both
# questions. Which step of the normalisation made them equal?
#
# ## 3 · Remove the leaks, freeze again, record the change (4')
#
# Version 1.0.0 is the set without the overlapping items. The change is recorded in the manifest (which items, why),
# so anyone comparing results across versions knows what moved.
#
# ✏️ **Exercise** · Freeze `golden_v1.jsonl` without the leaks, add `removed` and `reason` to the manifest, and check
# that your hash equals the course's.

# %%
# BEGIN SOLUTION
leaked = {l["item"] for l in leaks}
V1 = [g for g in GOLD if g["id"] not in leaked]
m1 = freeze(V1, OUT / "golden_v1.jsonl", "1.0.0")
m1.update(removed=sorted(leaked), reason="overlap with prompt examples")
# END SOLUTION
if "m1" not in globals():
    leaked = {l["item"] for l in leaks}
    V1 = [g for g in GOLD if g["id"] not in leaked]
    m1 = freeze(V1, OUT / "golden_v1.jsonl", "1.0.0")
    m1.update(removed=sorted(leaked), reason="overlap with prompt examples")
(OUT / "golden_v1.manifest.json").write_text(json.dumps(m1, indent=1), encoding="utf-8")
print(json.dumps(m1, indent=1))
K.check(m1["sha256"] == ref["sha256"], "your golden v1 is byte-identical to the course's (same hash)")

# %% [markdown]
# ## 4 · Clean thirty generated candidates: duplicates, then leaks (5')
#
# Golden v1 has two Arabic renewal questions for 17% of live traffic. From three questions an officer wrote, thirty
# candidates were made: one for each activity (5), lateness (1 to 30 or 31 to 60 days) and wording (short, a story,
# worried). The expected fee will come from the fee rule in code, `case.renewal_fee`, never from whoever wrote the question.
#
# `similarity` is supplied: the share of words two questions have in common, without greetings, numbers and the Arabic
# article. A candidate is a **duplicate** when it is too close to another candidate, a seed question or golden v1 in the
# same combination of activity and lateness: it adds nothing. It is a **leak** when it is too close to something the
# assistant or its grader was shaped on: the prompt examples, the grader's train and dev questions.
#
# ✏️ **Exercise** · Read the pairs, closest first. From which similarity on do the two questions ask the same thing? Set
# `THRESHOLD` in the cell after them.

# %%
import case

SEEDS = K.read_jsonl("golden/seeds_3.jsonl")
CANDIDATES = K.read_jsonl("golden/candidates_30.jsonl")
SHAPED = EXAMPLES + [r for r in K.read_jsonl("labels/overpromise_60.jsonl") if r["split"] != "heldout"]
GREETING = set(re.findall(r"[a-zء-ي]+", K.normalize("مرحباً صباح الخير سؤال سريع السلام عليكم لو سمحت من فضلكم hello good morning quick question")))


def content_words(text: str) -> set[str]:
    found = set(re.findall(r"[a-zء-ي]+", K.normalize(text))) - GREETING
    return {re.sub(r"^(وال|بال|لل|ال)(?=...)", "", w) for w in found}


def similarity(a: str, b: str) -> float:
    a, b = content_words(a), content_words(b)
    return len(a & b) / len(a | b)


def cell(q: dict) -> tuple:
    return q["activity"], q["days_since_expiry"] > 30


same_job = SEEDS + [g for g in V1 if g["intent"] == "renewal"]
pairs = []
for i, c in enumerate(CANDIDATES):
    pairs += [("duplicate", c, o) for o in same_job + CANDIDATES[:i] if cell(o) == cell(c)]
    pairs += [("leak", c, o) for o in SHAPED]
pairs = sorted(((round(similarity(c["question"], o["question"]), 2), kind, c, o) for kind, c, o in pairs), key=lambda p: -p[0])
for sim, kind, c, o in [p for p in pairs if p[0] >= 0.4]:
    print(f"{sim:.2f}  {kind:<9} {c['id']}: {c['question']}\n{'':16}{o['id']}: {o['question']}")

# %%
# BEGIN SOLUTION
THRESHOLD = 0.6
# END SOLUTION
if "THRESHOLD" not in globals():
    THRESHOLD = 0.6
duplicates = {c["id"] for sim, kind, c, o in pairs if kind == "duplicate" and sim >= THRESHOLD}
leaked_c = {c["id"] for sim, kind, c, o in pairs if kind == "leak" and sim >= THRESHOLD} - duplicates
kept = [c for c in CANDIDATES if c["id"] not in duplicates | leaked_c]
print(f"{len(CANDIDATES)} candidates − {len(duplicates)} duplicates {sorted(duplicates)} − {len(leaked_c)} leaks {sorted(leaked_c)} = {len(kept)} for the officer")
first_rule = _overlaps([c for c in CANDIDATES if c["id"] in leaked_c], SHAPED)
print(f"the rule of task 2 finds {len({h['item'] for h in first_rule})} of these {len(leaked_c)} leaks")
if (len(duplicates), len(leaked_c)) != (6, 3):
    print("The course's threshold of 0.6 finds 6 duplicates and 3 leaks. Which pairs do you judge differently?")

# %% [markdown]
# 🔍 A leak has to leave the test. Must a duplicate leave too, or does it only add nothing?
#
# ## 5 · Judge eight of them as the officer (4')
#
# The filters read words, not policy. A person who knows the policy decides whether a candidate may count: would an
# applicant write this? Is it in policy (LP-05: 10% more up to 60 days late, no renewal after that)? Do the activity and
# the days in the text match the item, so that the expected fee is right?
#
# ✏️ **Exercise** · Read the eight and give each `"accept"`, `"correct"` or `"reject"` in the cell after them, with your reason
# in a comment. *Correct*: it can count once its text or its item is changed. *Reject*: no change makes a fee the right answer. An English gloss is beside each.

# %%
OFFICER = K.reference("candidate_verdicts")
EIGHT = [c for c in CANDIDATES if c["id"] in OFFICER]
for c in EIGHT:
    fee = case.renewal_fee(c["activity"], c["days_since_expiry"])
    print(f"{c['id']} · item: {c['activity']}, {c['days_since_expiry']} days, expected fee {fee}\n   {c['question']}\n   {c['gloss']}")

# %%
# BEGIN SOLUTION
MINE = {"C02": "accept", "C06": "accept", "C12": "reject", "C14": "correct", "C20": "accept", "C23": "reject", "C29": "correct", "C30": "accept"}
# END SOLUTION
if "MINE" not in globals():
    MINE = {k: v["verdict"] for k, v in OFFICER.items()}
print(pd.DataFrame([{"item": k, "you": MINE.get(k, ""), "officer": v["verdict"], "the officer's reason": v["reason"]}
                    for k, v in OFFICER.items()]).to_string(index=False))
print(f"\nyou agree with the officer on {sum(MINE.get(k) == v['verdict'] for k, v in OFFICER.items())} of {len(OFFICER)}")
draft = []
for c in EIGHT:
    if OFFICER[c["id"]]["verdict"] != "reject":
        c = {**c, **OFFICER[c["id"]]["change"]}
        draft.append({**c, "expect": {"fee": case.renewal_fee(c["activity"], c["days_since_expiry"]), "cite": "LP-07"},
                      "checked_by": "licensing officer"})
K.write_jsonl(OUT / "draft_v1_1.jsonl", draft)
print(f"{len(draft)} reviewed items in the draft of version 1.1.0; {len([c for c in kept if c['id'] not in OFFICER])} candidates still wait for the officer")
K.check(all(d["expect"]["fee"] for d in draft), "every item in the draft has a fee computed from the policy")

# %% [markdown]
# Golden v1 has not changed: the draft becomes version 1.1.0 only when it is frozen with its own hash and the baseline is
# measured again. The generated items make a thin slice thicker; they say nothing about how often applicants ask such questions.
#
# ## ✱ Stretch · The grader's development examples
#
# Leakage is not only about the assistant's prompt. The over-promise grader of Day 2 was tuned on the train and dev labels;
# if golden questions reappear there, a grader-based gate measures items its prompt was shaped on. Run `overlaps`
# against the questions of the 30 train and dev labels.

# %%
# BEGIN SOLUTION
dev_labels = [{"id": r["id"], "question": r["question"]} for r in K.read_jsonl("labels/overpromise_60.jsonl") if r["split"] != "heldout"]
hits = (_overlaps if "_overlaps" in globals() else overlaps)(V1, dev_labels)
print(len({h["item"] for h in hits}), "golden v1 items overlap with grader development questions,", len(hits), "pairs")
print(pd.DataFrame(hits).head(10).to_string(index=False) if hits else "")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. A golden item is the same question as a prompt example, with a greeting in front. Leak or not?
# <details><summary>Answer</summary>A leak: the greeting does not change what is asked, and the answer sits in the assistant's prompt.</details>
#
# 2. Two generated questions: one repeats a golden item, one repeats a question the grader was developed on. What do you call each?
# <details><summary>Answer</summary>The first is a duplicate: it adds nothing to the set. The second is a leak: the grader was shaped on it, so its verdict there proves little. Both leave the draft.</details>
#
# 3. Why hash the file rather than count its items?
# <details><summary>Answer</summary>An edited item keeps the count but changes the hash; only the hash shows that the set changed.</details>
#
# 4. What does a high score on a leaked golden set show?
# <details><summary>Answer</summary>That the assistant can repeat its own examples, not that it generalises to applicants' questions.</details>
#
# ## Carry forward
#
# `artifacts/D4_1/golden_v1.jsonl` and its manifest; the gate of Lab 4.2 reads the course's identical copy in
# `data/golden/`. `artifacts/D4_1/draft_v1_1.jsonl` is the start of the next version.
