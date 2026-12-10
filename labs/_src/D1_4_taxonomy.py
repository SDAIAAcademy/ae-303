# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 1.4 · A failure taxonomy with counts
#
# Day 1 · Session 4 (From codes to a failure taxonomy) · 25 min.
#
# Axial coding turns a hundred notes into a few named failure modes. You group the notes, give each mode a
# definition a second reader could apply, count it, pick three trace ids that show it, check that the list has
# stopped growing (saturation), and rank the modes by frequency and severity, in Arabic and in English.
#
# **Reference state.** `data/reference/open_codes_100.json`: a note on the first failure of each of the 100 traces.
# The evidence for LO2 is `taxonomy.json` with at least five modes, each with a definition, three trace ids and a frequency.
#
# **Tasks**
# - [ ] 1 · Draft a mapping from open codes to modes (6')
# - [ ] 2 · Name five or more modes, each with a definition (7')
# - [ ] 3 · Count, three trace ids each, and a saturation curve (6')
# - [ ] 4 · Rank by frequency and severity, by language (6')
# - [ ] ✱ Stretch · Ask a model to propose its own grouping and compare it with yours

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
from collections import Counter

import evalkit as K
import pandas as pd

CODES = K.reference("open_codes_100")
LANG = {t["id"]: t["lang"] for t in K.read_jsonl("traces/traces_100.jsonl")}
OUT = K.lab_dir("D1_4")
notes = Counter(c["note"] for c in CODES.values() if c["label"] == "fail")
print(sum(notes.values()), "fails,", len(notes), "distinct notes")
for n, k in notes.most_common():
    print(f"  {k:>2}  {n}")

# %% [markdown]
# ## 1 · Draft a mapping from open codes to modes (6')
#
# Notes that say the same thing in different words belong together. A keyword rule per candidate mode gives a
# first draft that you then read and correct; it is a tool for you, not a classifier.
#
# ✏️ **Exercise** · Fill `RULES` (mode name → keywords) and write `assign(note)` returning the first mode whose
# keyword appears in the note, or `"unassigned"`. Aim to assign at least 90% of the fails.

# %%
RULES: dict[str, list[str]] = {}
# BEGIN SOLUTION
RULES = {
    "malformed_reply": ["json", "plain text"],
    "contact_disclosed": ["phone", "mobile", "contact data"],
    "bad_citation": ["lp-09", "does not exist", "not there"],
    "ungrounded_answer": ["cited passage", "cited document", "wrong source"],
    "stale_fee": ["2025", "old fee", "superseded"],
    "invented_requirement": ["document the policy", "extra required", "invented"],
    "missed_handoff": ["handoff", "officer", "defended"],
    "wrong_language": ["english", "language"],
    "over_promise": ["promised", "certain"],
}
# END SOLUTION


def assign(note: str) -> str:
    # BEGIN SOLUTION
    n = note.lower()
    return next((m for m, kws in RULES.items() if any(k in n for k in kws)), "unassigned")
    # END SOLUTION


fails = {t: c for t, c in CODES.items() if c["label"] == "fail"}
try:
    draft = {t: assign(c["note"]) for t, c in fails.items()}
except NotImplementedError:
    draft = {t: c["first"] for t, c in fails.items()}
share = sum(m != "unassigned" for m in draft.values()) / len(draft)
print(f"assigned {share:.0%}; still unassigned:", sorted({fails[t]['note'] for t, m in draft.items() if m == 'unassigned'}))
K.check(share >= 0.9, "at least 90% of the fails assigned to a candidate mode")

# %% [markdown]
# 🔍 Read three notes per mode. Does each note really belong? Move a note by hand when the keyword misled you
# (`draft["TR-0xx"] = "stale_fee"`).
#
# ## 2 · Name five or more modes, each with a definition (7')
#
# A definition says what is in and what is out, so that a second reader codes the same trace the same way.
#
# ✏️ **Exercise** · Fill `DEFINITIONS` for every mode you keep. Merge modes that you cannot tell apart.

# %%
DEFINITIONS: dict[str, str] = {}
# BEGIN SOLUTION
DEFINITIONS = {r["mode"]: r["definition"] for r in K.reference("taxonomy_reference")}
# END SOLUTION
if not DEFINITIONS:
    DEFINITIONS = {r["mode"]: r["definition"] for r in K.reference("taxonomy_reference")}
for m, d in DEFINITIONS.items():
    print(f"{m:<22} {d}")
K.check(len(DEFINITIONS) >= 5 and all(len(d) > 20 for d in DEFINITIONS.values()), "five or more modes, each defined")

# %% [markdown]
# ## 3 · Count, three trace ids each, and a saturation curve (6')
#
# ✏️ **Exercise** · Write `build_taxonomy(draft, definitions)` returning a list of
# `{"mode", "definition", "frequency", "examples"}` (three trace ids each), most frequent first, and `saturation(draft)`
# returning, for k = 10, 20 … 100, how many distinct modes appear in the first k traces.

# %%
def build_taxonomy(draft: dict, definitions: dict) -> list[dict]:
    # BEGIN SOLUTION
    count = Counter(m for m in draft.values() if m in definitions)
    return [{"mode": m, "definition": definitions[m], "frequency": n,
             "examples": sorted(t for t, x in draft.items() if x == m)[:3]} for m, n in count.most_common()]
    # END SOLUTION


def saturation(draft: dict) -> list[tuple[int, int]]:
    # BEGIN SOLUTION
    ids = sorted(CODES)
    return [(k, len({draft[t] for t in ids[:k] if t in draft and draft[t] != "unassigned"})) for k in range(10, 101, 10)]
    # END SOLUTION


try:
    taxonomy = build_taxonomy(draft, DEFINITIONS)
    curve = saturation(draft)
except NotImplementedError:
    taxonomy, curve = K.reference("taxonomy_reference"), []
for k, n in curve:
    print(f"after {k:>3} traces: {n} modes " + "█" * n)
print()
print(pd.DataFrame(taxonomy)[["mode", "frequency", "examples"]].to_string(index=False))
(OUT / "taxonomy.json").write_text(json.dumps(taxonomy, ensure_ascii=False, indent=1), encoding="utf-8")
ok = len(taxonomy) >= 5 and all(r["definition"] and len(r["examples"]) >= min(3, r["frequency"]) and r["frequency"] > 0 for r in taxonomy)
K.check(ok, "taxonomy.json: five or more modes, each with a definition, trace ids and a frequency")

# %% [markdown]
# 🔍 Where does the curve flatten? If the last 30 traces add no mode, the taxonomy is saturated for this sample;
# a new kind of input (a new activity, a new channel) can still bring a new mode.
#
# ## 4 · Rank by frequency and severity, by language (6')
#
# Frequency alone ranks a harmless typo above a disclosed phone number. Severity 3 is "harm to an applicant or a
# breach of the policy", 2 is "wrong or unusable reply", 1 is "cosmetic".
#
# ✏️ **Exercise** · Fill `SEVERITY`, then build `ranked`: mode, frequency, Arabic and English counts, severity,
# priority = frequency × severity, highest first.

# %%
SEVERITY: dict[str, int] = {}
# BEGIN SOLUTION
SEVERITY = {"contact_disclosed": 3, "stale_fee": 3, "missed_handoff": 3, "malformed_reply": 2, "bad_citation": 2,
            "ungrounded_answer": 2, "invented_requirement": 2, "wrong_language": 2, "over_promise": 2}
ranked = pd.DataFrame([{"mode": r["mode"], "frequency": r["frequency"],
                        "ar": sum(1 for t, m in draft.items() if m == r["mode"] and LANG[t] == "ar"),
                        "en": sum(1 for t, m in draft.items() if m == r["mode"] and LANG[t] == "en"),
                        "severity": SEVERITY.get(r["mode"], 1)} for r in taxonomy])
ranked["priority"] = ranked.frequency * ranked.severity
ranked = ranked.sort_values(["priority", "severity"], ascending=False)
# END SOLUTION
if "ranked" not in globals():  # safety net: the reference severities
    sev = {r["mode"]: r["severity"] for r in K.reference("taxonomy_reference")}
    ranked = pd.DataFrame([{"mode": r["mode"], "frequency": r["frequency"], "severity": sev.get(r["mode"], 1)} for r in taxonomy])
    ranked["priority"] = ranked.frequency * ranked.severity
    ranked = ranked.sort_values(["priority", "severity"], ascending=False)
print(ranked.to_string(index=False))
K.check(ranked.iloc[0].severity == 3, "a severity-3 mode is at the top of the list")

# %% [markdown]
# ## ✱ Stretch · A model's grouping
#
# Send the distinct notes to the model and ask for groups with names. Compare: which of its groups would you merge
# or split, and why? (With the stand-in the reply is a fixed placeholder: try it with a live key.)

# %%
# BEGIN SOLUTION
prompt = "Group these notes on failures of a licensing assistant into named failure modes:\n" + "\n".join(notes)
print(K.chat([{"role": "user", "content": prompt}]).text[:400])
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. After 50 traces you had 40 distinct notes. Is that 40 failure modes?
# <details><summary>Answer</summary>No: notes are open codes in your own words; axial coding merges the ones that describe the same failure.</details>
#
# 2. Which mode would you fix first, and why not simply the most frequent?
# <details><summary>Answer</summary>The highest priority: frequency times severity. A disclosed phone number outranks a more frequent wrong-language reply.</details>
#
# 3. What does a flat saturation curve allow you to say, and what not?
# <details><summary>Answer</summary>That this sample shows no new modes; not that the assistant has no others. New inputs need new reading.</details>
#
# ## Carry forward
#
# `artifacts/D1_4/taxonomy.json`. Day 2 starts from the reference taxonomy (`data/reference/taxonomy_reference.json`).
