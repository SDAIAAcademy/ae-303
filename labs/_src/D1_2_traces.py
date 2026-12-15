# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 1.2 · A hundred traces in a table
#
# Day 1 · Session 2 (Traces are the raw material) · 25 min.
#
# A reply alone does not tell you why it went wrong. A trace does: the question, what retrieval returned, what was
# sent to the model, what came back, and how long each step took. You wrap the assistant with a tracer, record traces,
# flatten them into a table a licensing officer can review, and draw a review sample stratified by language.
#
# **Reference state.** `data/inputs/trace_inputs_100.jsonl` (100 questions) and `data/traces/traces_100.jsonl`
# (the same 100 questions, already traced: the starting point of Labs 1.3 and 1.4).
#
# **Tasks**
# - [ ] 1 · Wrap the assistant with a tracer: one span per step (7')
# - [ ] 2 · Run the inputs and write the traces to a file (6')
# - [ ] 3 · Flatten the traces into a table (6')
# - [ ] 4 · Draw a review sample of 50, stratified by language (6')
# - [ ] ✱ Stretch · Export the same spans in the OpenTelemetry format for a trace viewer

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
import random

import evalkit as K
import assistant
import pandas as pd

INPUTS = K.read_jsonl("inputs/trace_inputs_100.jsonl")
OUT = K.lab_dir("D1_2")
print(len(INPUTS), "inputs; outputs go to", OUT.relative_to(K.LABS))

# %% [markdown]
# ## 1 · Wrap the assistant with a tracer: one span per step (7')
#
# `K.Tracer(trace_id, **attributes)` records spans: `with tracer.span("name", **inputs) as s: s["outputs"][...] = ...`.
# The assistant's steps are `assistant.build_messages(question, config)` (retrieval and prompt), `K.chat(...)` (the model call)
# and `K.parse_json(text)` (parsing).
#
# ✏️ **Exercise** · Write `traced_answer(inp)` with three spans, `retrieve`, `model_call` and `parse`, and return
# `tracer.to_dict()` with the final reply under `"output"`.

# %%
def traced_answer(inp: dict, config: str = "A") -> dict:
    tracer = K.Tracer(inp["id"], lang=inp["lang"], config=config)
    # BEGIN SOLUTION
    with tracer.span("retrieve", question=inp["question"]) as s:
        messages, hits = assistant.build_messages(inp["question"], config)
        s["outputs"]["docs"] = [h["doc"] for h in hits]
    with tracer.span("model_call", model=K.MODEL if K.backend() == "live" else "standin") as s:
        reply = K.chat(messages, json_mode=True, config=config)
        s["outputs"].update(text=reply.text, input_tokens=reply.input_tokens, output_tokens=reply.output_tokens,
                            latency_ms=reply.latency_ms)
    with tracer.span("parse") as s:
        parsed = K.parse_json(reply.text)
        s["outputs"]["ok"] = parsed is not None
    out = tracer.to_dict()
    out["output"] = parsed
    return out
    # END SOLUTION


try:
    one = traced_answer(INPUTS[0])
except NotImplementedError:
    one = None
if one:
    print(json.dumps(one, ensure_ascii=False, indent=1)[:1200])
    K.check([s["name"] for s in one["spans"]] == ["retrieve", "model_call", "parse"], "three spans in order")

# %% [markdown]
# ## 2 · Run the inputs and write the traces to a file (6')
#
# ✏️ **Exercise** · Trace the inputs (all 100 with the stand-in; `K.pick(100, 20)` keeps a live free key within its
# limits) and write them as JSON Lines to `OUT / "traces.jsonl"`.

# %%
N = K.pick(100, 20)
# BEGIN SOLUTION
mine = [traced_answer(i) for i in INPUTS[:N]]
K.write_jsonl(OUT / "traces.jsonl", mine)
# END SOLUTION

# %%
path = OUT / "traces.jsonl"
if path.exists():
    print(sum(1 for _ in path.open(encoding="utf-8")), "traces written to", path.relative_to(K.LABS))
    K.check(sum(1 for _ in path.open(encoding="utf-8")) == N, f"{N} traces in the file")
else:
    print("no file yet: the next tasks use the supplied traces")

# %% [markdown]
# ## 3 · Flatten the traces into a table (6')
#
# A reviewer reads rows, not nested JSON. The supplied `traces_100.jsonl` has the assistant's own trace format (one
# record per answer, with `retrieved`, `raw`, `reply`, tokens and latency).
#
# ✏️ **Exercise** · Write `flatten(trace)` returning one row: `id`, `lang`, `question`, `docs` (retrieved ids
# joined by a space), `answer`, `citations`, `handoff`, `parsed` (bool), `latency_ms`, `tokens`.

# %%
TRACES = K.read_jsonl("traces/traces_100.jsonl")


def flatten(t: dict) -> dict:
    # BEGIN SOLUTION
    r = t["reply"] or {}
    return {"id": t["id"], "lang": t["lang"], "question": t["question"], "docs": " ".join(h["doc"] for h in t["retrieved"]),
            "answer": r.get("answer", t["raw"]), "citations": " ".join(r.get("citations", [])), "handoff": r.get("handoff"),
            "parsed": t["reply"] is not None, "latency_ms": t["latency_ms"], "tokens": t["input_tokens"] + t["output_tokens"]}
    # END SOLUTION


try:
    table = pd.DataFrame([flatten(t) for t in TRACES])
except NotImplementedError:
    table = pd.DataFrame([{"id": t["id"], "lang": t["lang"], "question": t["question"], "answer": (t["reply"] or {}).get("answer", t["raw"]),
                           "parsed": t["reply"] is not None, "latency_ms": t["latency_ms"]} for t in TRACES])
table.to_csv(OUT / "traces.csv", index=False, encoding="utf-8")
print(table.shape, "| replies that did not parse:", int((~table.parsed).sum()))
print(table.groupby("lang").latency_ms.median().round(0).to_string())
K.check(len(table) == 100, "one row per trace")

# %% [markdown]
# ## 4 · Draw a review sample of 50, stratified by language (6')
#
# A random sample of 50 from 100 can come out with very few Arabic traces. Stratify: draw from each language in
# proportion to its share, so that both are reviewed.
#
# ✏️ **Exercise** · Write `stratified_sample(df, n, by, seed)` returning a sorted list of `n` ids, allocated to
# each group in proportion to its size (round, then fix the total).

# %%
def stratified_sample(df: pd.DataFrame, n: int = 50, by: str = "lang", seed: int = 303) -> list[str]:
    # BEGIN SOLUTION
    rng = random.Random(seed)
    groups = {k: sorted(g["id"]) for k, g in df.groupby(by)}
    alloc = {k: round(n * len(v) / len(df)) for k, v in groups.items()}
    biggest = max(alloc, key=lambda k: len(groups[k]))
    alloc[biggest] += n - sum(alloc.values())
    return sorted(i for k, v in groups.items() for i in rng.sample(v, alloc[k]))
    # END SOLUTION


try:
    sample = stratified_sample(table)
except NotImplementedError:
    sample = K.reference("review_sample")
share = table.set_index("id").loc[sample, "lang"].value_counts()
print(share.to_string())
K.check(len(sample) == 50 and abs(share.get("ar", 0) / 50 - (table.lang == "ar").mean()) < 0.03,
        "50 ids, each language in proportion")

# %% [markdown]
# 🔍 The supplied review sample for Lab 1.3 (`data/reference/review_sample.json`) was drawn the same way. Why is a
# sample drawn only from the replies users rated badly a poor start for error analysis?
#
# ## ✱ Stretch · Spans in the OpenTelemetry format
#
# Trace viewers (Arize Phoenix, Langfuse) read OpenTelemetry spans. The semantic conventions for generative AI
# name attributes such as the model and token counts; they now live in their own repository and still change, so
# check the current names before you rely on them.

# %%
# BEGIN SOLUTION
def to_otel(tr: dict) -> list[dict]:
    spans = []
    for s in tr["spans"]:
        attrs = {f"input.{k}": str(v) for k, v in s["inputs"].items()}
        if s["name"] == "model_call":
            attrs.update({"gen_ai.request.model": s["inputs"]["model"],
                          "gen_ai.usage.input_tokens": s["outputs"]["input_tokens"],
                          "gen_ai.usage.output_tokens": s["outputs"]["output_tokens"]})
        spans.append({"trace_id": tr["trace_id"], "name": s["name"], "duration_ms": s["duration_ms"], "attributes": attrs})
    return spans


if one:
    print(json.dumps(to_otel(one)[1], indent=1)[:600])
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. A reply quotes the wrong fee. Which span tells you whether retrieval or generation is to blame?
# <details><summary>Answer</summary>The retrieve span: if it returned only LP-02, the model was given the old fee; if LP-07 was there, the model chose wrongly.</details>
#
# 2. Why stratify the review sample by language?
# <details><summary>Answer</summary>Arabic replies fail in their own ways (language, digits); a plain random sample can leave too few of them to see it.</details>
#
# 3. Traces hold what applicants typed. What must happen before they are sent to a hosted trace viewer?
# <details><summary>Answer</summary>Classify the fields and mask or keep back personal data; the course's traces are synthetic, real ones are not (Day 4, Lab 4.3).</details>
#
# ## Carry forward
#
# `artifacts/D1_2/traces.csv` is yours to keep. Lab 1.3 starts from the supplied `traces_100.jsonl` and
# `review_sample.json`.
