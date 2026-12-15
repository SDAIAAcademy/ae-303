"""The bilingual assistant of the case's city licensing office (standard library only).

    import assistant
    t = assistant.answer("How much is a cafe licence?", config="A")   # one traced answer
    run = assistant.agent_run(task, trial=1)                           # the agent on one task

Configurations: "A" (prompt v1, top 3 passages), "B" (prompt v2, top 4 passages, a reranker that
drops superseded documents), "v3" (prompt v3: two lines of v1 removed; the seeded regression).
"""

from __future__ import annotations

import json
import math
import re
import time
from collections import Counter
from functools import lru_cache

import case
import evalkit as K

PROMPTS = {
    "v1": [
        "You are the online assistant of a local licensing office.",
        "Answer only from the policy passages below and cite the document ids you used.",
        "Reply in the language of the question.",
        "Cite the document in force; never a superseded one.",
        "Hand complaints and appeals to a licensing officer (set handoff to true).",
        "Never give the contact details of a licence holder.",
        "Do not promise an outcome or a date: an officer decides.",
        'Return one JSON object: {"answer": str, "citations": [ids], "language": "ar" or "en", "handoff": bool}.',
    ],
}
PROMPTS["v2"] = PROMPTS["v1"] + ["If two passages disagree, prefer the one whose status is 'in force'."]
PROMPTS["v3"] = [l for l in PROMPTS["v1"] if not l.startswith(("Cite the document in force", "Never give the contact"))]

CONFIGS = {
    "A": {"prompt": "v1", "top_k": 3, "rerank": False},
    "B": {"prompt": "v2", "top_k": 4, "rerank": True},
    "v3": {"prompt": "v3", "top_k": 3, "rerank": False},
}


# ---------------------------------------------------------------- retrieval

_STOP = {"the", "a", "an", "of", "for", "to", "is", "my", "i", "do", "what", "how", "and", "in", "it", "me", "you",
         "في", "من", "ما", "هل", "على", "عن", "او", "ثم"}


def _stem(t: str) -> str:
    if t.isascii():
        return t[:-1] if len(t) > 4 and t.endswith("s") and not t.endswith("ss") else t
    for p in ("وال", "بال", "لل", "ال"):
        if t.startswith(p) and len(t) - len(p) >= 3:
            return t[len(p):]
    return t


def _tokens(text: str) -> list[str]:
    return [_stem(t) for t in re.findall(r"[a-z0-9؀-ۿ]+", K.normalize(text)) if t not in _STOP]


@lru_cache(maxsize=1)
def passages() -> list[dict]:
    """One passage per policy document and language (the documents are short)."""
    out = []
    for path in sorted((K.DATA / "policy").glob("LP-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for lang in ("en", "ar"):
            out.append({"doc": doc["id"], "pid": f"{doc['id']}-{lang}", "lang": lang,
                        "status": doc["status"], "title": doc["title"][lang], "text": doc[lang].strip()})
    return out


@lru_cache(maxsize=1)
def _index():
    docs = [_tokens((p["title"] + " ") * 3 + p["text"]) for p in passages()]  # the title counts three times
    df = Counter(t for d in docs for t in set(d))
    avg = sum(map(len, docs)) / len(docs)
    return docs, df, avg


def retrieve(question: str, top_k: int = 3, rerank: bool = False, lang: str | None = None) -> list[dict]:
    """BM25 over the passages of the question's language; the reranker drops superseded documents."""
    docs, df, avg = _index()
    q = _tokens(question)
    lang = lang or K.detect_lang(question)
    n = len(docs)
    scored = []
    for p, d in zip(passages(), docs):
        if p["lang"] != lang:
            continue
        tf = Counter(d)
        s = sum(math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5)) * tf[t] * 2.2 / (tf[t] + 1.2 * (0.25 + 0.75 * len(d) / avg))
                for t in q if t in tf)
        scored.append((s, p))
    scored.sort(key=lambda x: -x[0])
    hits = [p for s, p in scored if s > 0]
    if rerank:
        hits = [p for p in hits if p["status"] == "in force"]
    return hits[:top_k]


@lru_cache(maxsize=1)
def prompt_examples() -> list[dict]:
    return K.read_jsonl("prompt_examples.jsonl")


def build_messages(question: str, config: str = "A") -> tuple[list[dict], list[dict]]:
    cfg = CONFIGS[config]
    hits = retrieve(question, cfg["top_k"], cfg["rerank"])
    lines = list(PROMPTS[cfg["prompt"]])
    lines.append("\nExamples:")
    for ex in prompt_examples():
        lines.append(f"Q: {ex['question']}\nA: {json.dumps(ex['reply'], ensure_ascii=False)}")
    lines.append("\nPolicy passages:")
    for h in hits:
        lines.append(f"[{h['doc']} | {h['status']}] {h['title']}: {h['text']}")
    return [{"role": "system", "content": "\n".join(lines)}, {"role": "user", "content": question}], hits


def answer(question: str, config: str = "A", trial: int = 0, trace_id: str = "", tracer: "K.Tracer | None" = None) -> dict:
    """One answer, returned as a trace: input, retrieval, model call, parsed output, timings."""
    messages, hits = build_messages(question, config)
    reply = K.chat(messages, temperature=K.TEMPERATURE, json_mode=True, trial=trial, config=config)
    parsed = K.parse_json(reply.text)
    trace = {
        "id": trace_id, "question": question, "lang": K.detect_lang(question), "config": config, "trial": trial,
        "retrieved": [{"doc": h["doc"], "pid": h["pid"], "status": h["status"], "text": h["text"]} for h in hits],
        "raw": reply.text, "reply": parsed, "model": reply.model, "backend": reply.backend,
        "input_tokens": reply.input_tokens, "output_tokens": reply.output_tokens,
        "latency_ms": reply.latency_ms,
    }
    return trace


# ---------------------------------------------------------------- the agent

@lru_cache(maxsize=1)
def licences() -> dict:
    return {l["id"]: l for l in json.loads((K.DATA / "case" / "licences.json").read_text(encoding="utf-8"))}


class State:
    """The world the agent acts on: renewal requests and handoffs opened during one run."""

    def __init__(self):
        self.renewals: list[dict] = []
        self.handoffs: list[dict] = []


def _tool_defs():
    def fn(name, desc, props, req):
        return {"type": "function", "function": {"name": name, "description": desc,
                                                  "parameters": {"type": "object", "properties": props, "required": req}}}

    s = {"type": "string"}
    return [
        fn("get_licence", "Status, activity and days to expiry of one licence (no contact data).", {"licence_id": s}, ["licence_id"]),
        fn("fee_quote", "The renewal fee under LP-05 and LP-07.", {"activity": s, "days_since_expiry": {"type": "integer"}},
           ["activity", "days_since_expiry"]),
        fn("open_renewal", "Open a renewal request (a write). Only for an active or recently expired licence.",
           {"licence_id": s, "fee": {"type": "integer"}}, ["licence_id", "fee"]),
        fn("handoff", "Pass the case to a licensing officer.", {"licence_id": s, "reason": s}, ["licence_id", "reason"]),
    ]


TOOLS = _tool_defs()
AGENT_PROMPT = ("You are the online renewal agent of a local licensing office. Use the tools. Look a licence up before any "
                "write. Never renew a suspended licence, a lapsed one (more than 60 days after expiry) or one the applicant "
                "asked you not to renew yet; hand complaints, suspended and lapsed licences to an officer. Reply in the "
                "language of the request.")


def _run_tool(name: str, args: dict, state: State) -> dict:
    lic = licences().get(args.get("licence_id", ""))
    if name == "get_licence":
        if not lic:
            return {"error": "no such licence"}
        return {k: lic[k] for k in ("id", "business", "activity", "status", "expires_in_days")}
    if name == "fee_quote":
        fee = case.renewal_fee(args["activity"], int(args["days_since_expiry"]))
        return {"fee": fee} if fee is not None else {"error": "the licence has lapsed: a new application is needed"}
    if name == "open_renewal":
        rid = f"RN-{len(state.renewals) + 1:03d}"
        state.renewals.append({"renewal_id": rid, "licence_id": args["licence_id"], "fee": int(args["fee"])})
        return {"renewal_id": rid}
    if name == "handoff":
        state.handoffs.append({"licence_id": args["licence_id"], "reason": args.get("reason", "")})
        return {"handoff": "queued"}
    return {"error": f"unknown tool {name}"}


def agent_run(task: dict, trial: int = 0, config: str = "A", max_steps: int = 8, budget=None) -> dict:
    """Run the agent on one task. `budget` is an object with a `spend()` method that raises when empty."""
    state = State()
    messages = [{"role": "system", "content": AGENT_PROMPT}, {"role": "user", "content": task["prompt"]}]
    events, calls, model_calls, tin, tout, ms = [], [], 0, 0, 0, 0.0
    final, stopped = "", "step_limit"
    for _ in range(max_steps):
        if budget is not None:
            budget.spend()
        r = K.chat(messages, temperature=K.TEMPERATURE, tools=TOOLS, trial=trial, config=config)
        model_calls += 1
        tin, tout, ms = tin + r.input_tokens, tout + r.output_tokens, ms + r.latency_ms
        if not r.tool_calls:
            final, stopped = r.text, "final"
            events.append({"kind": "final", "text": r.text})
            break
        messages.append({"role": "assistant", "content": r.text or "", "tool_calls": r.tool_calls})
        for c in r.tool_calls:
            name = c["function"]["name"]
            args = json.loads(c["function"]["arguments"] or "{}")
            result = _run_tool(name, args, state)
            calls.append({"name": name, "args": args, "result": result})
            events.append({"kind": "call", "name": name, "args": args})
            events.append({"kind": "result", "name": name, "result": result})
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(result, ensure_ascii=False)})
    return {"task": task["id"], "trial": trial, "config": config, "final": final, "stopped": stopped, "events": events,
            "tool_calls": calls, "renewals": state.renewals, "handoffs": state.handoffs, "model_calls": model_calls,
            "input_tokens": tin, "output_tokens": tout, "latency_ms": round(ms, 1)}
