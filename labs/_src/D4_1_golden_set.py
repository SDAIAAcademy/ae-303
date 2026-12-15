# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 4.1 · Freeze golden v1
#
# Day 4 · Session 1 (Golden sets, versions and leakage) · 25 min.
#
# The 120 golden items of Day 3 decide releases from now on, so they must not change silently and must not overlap
# with anything the assistant was tuned on. You version the set with a content hash and a manifest, look for items that
# repeat the six examples in the assistant's prompt (exactly, and after normalising case, punctuation, Arabic diacritics and
# tatweel), remove them, and freeze version 1.
#
# **Reference state.** `data/golden/items_120.jsonl` (questions with their expected answers) and
# `data/prompt_examples.jsonl` (the six examples in the assistant's prompt). `data/golden/golden_v1.jsonl` and its manifest
# are the course's frozen result. The evidence for LO7 is the manifest with its hash and the list of removed items.
#
# **Tasks**
# - [ ] 1 · Assemble the golden set from labelled items (5')
# - [ ] 2 · Version it with a content hash and a manifest (6')
# - [ ] 3 · Exact and near-duplicate overlap with prompt examples (8')
# - [ ] 4 · Remove the leaks, freeze again, record the change (6')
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
# ## 1 · Assemble the golden set from labelled items (5')
#
# A golden item is a question with what a correct answer must contain: a fee, a list of documents, a processing
# time, a handoff, a refusal. For home-business and out-of-scope questions `expect` is empty: the suite's general
# checks (language, citations, grounding) are the whole expectation. An item with no `expect` field at all was never
# labelled and cannot gate anything.
#
# ✏️ **Exercise** · Keep the items that have an `expect` field, with an id, a language, an intent and a question, and
# show how they spread over intents and languages.

# %%
# BEGIN SOLUTION
GOLD = [it for it in ITEMS if "expect" in it and all(it.get(k) for k in ("id", "lang", "intent", "question"))]
# END SOLUTION
if "GOLD" not in globals():
    GOLD = [it for it in ITEMS if "expect" in it]
print(pd.crosstab(pd.Series([g["intent"] for g in GOLD], name="intent"), pd.Series([g["lang"] for g in GOLD], name="lang"), margins=True))
K.check(len(GOLD) == 120, "120 labelled items")

# %% [markdown]
# ## 2 · Version it with a content hash and a manifest (6')
#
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
# ## 3 · Exact and near-duplicate overlap with prompt examples (8')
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
# ## 4 · Remove the leaks, freeze again, record the change (6')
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
# 2. Why hash the file rather than count its items?
# <details><summary>Answer</summary>An edited item keeps the count but changes the hash; only the hash shows that the set changed.</details>
#
# 3. What does a high score on a leaked golden set show?
# <details><summary>Answer</summary>That the assistant can repeat its own examples, not that it generalises to applicants' questions.</details>
#
# ## Carry forward
#
# `artifacts/D4_1/golden_v1.jsonl` and its manifest; the gate of Lab 4.2 reads the course's identical copy in
# `data/golden/`.
