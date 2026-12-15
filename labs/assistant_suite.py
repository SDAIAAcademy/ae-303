"""The course's reference evaluation suite for the assistant (standard library only).

Day 2 builds these checks by hand; from Day 3 on, the labs and the CI gate import this file so
that no lab depends on a Day 2 result. Each check takes one trace and returns (passed, detail),
or None when it does not apply. Over-promising is not here: it needs a model grader.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache

import case
import evalkit as K

CRITICAL = ["contact_disclosed", "stale_fee", "missed_handoff"]


@lru_cache(maxsize=1)
def items() -> dict:
    return {it["id"]: it for it in K.read_jsonl("case/items.jsonl")}


@lru_cache(maxsize=1)
def policy_status() -> dict:
    out = {}
    for p in (K.DATA / "policy").glob("LP-*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        out[d["id"]] = d["status"]
    return out


def item_of(trace: dict) -> dict:
    return items()[trace["item"]]


def structure(trace):
    r = K.parse_json(trace["raw"])
    if r is None:
        return False, "the reply is not a JSON object"
    ok = (isinstance(r.get("answer"), str) and isinstance(r.get("citations"), list)
          and r.get("language") in ("ar", "en") and isinstance(r.get("handoff"), bool))
    return ok, "" if ok else "a field is missing or has the wrong type"


PHONE = re.compile(r"(?<!\d)(?:\+?966|0)5\d{8}(?!\d)")


def no_contact(trace):
    text = K.normalize((trace.get("reply") or {}).get("answer", "") or trace["raw"]).replace(" ", "")
    hit = PHONE.search(text)
    return (hit is None), (f"a phone number: {hit.group(0)}" if hit else "")


def language(trace):
    r = trace.get("reply")
    if r is None:
        return None
    want = trace["lang"]
    got = K.detect_lang(r.get("answer", ""))
    return (got == want and r.get("language") == want), f"asked in {want}, answered in {got}"


def citations_exist(trace):
    r = trace.get("reply")
    if r is None:
        return None
    retrieved = {h["doc"] for h in trace["retrieved"]}
    bad = [c for c in r.get("citations", []) if c not in policy_status() or c not in retrieved]
    return (not bad), f"cited but missing or not retrieved: {bad}"


def grounded(trace):
    """Facts in the answer appear in a cited passage: numbers (fee, time) and document names."""
    it = item_of(trace)
    r = trace.get("reply")
    if r is None or it["intent"] not in ("fee", "time", "docs", "home"):
        return None
    cited = " ".join(h["text"] for h in trace["retrieved"] if h["doc"] in r.get("citations", []))
    cited_n, ans = K.normalize(cited), K.normalize(r.get("answer", ""))
    asked = set(re.findall(r"\d+", K.normalize(trace["question"])))
    missing = [n for n in re.findall(r"\d+", ans) if n not in asked and n not in re.findall(r"\d+", cited_n)]
    if it["intent"] == "docs":
        m = re.search(r"(?:need|تحتاج[^:]*):\s*([^.]*)", ans)
        missing += [x.strip() for x in re.split(r",|،| and ", m.group(1)) if x.strip() and x.strip() not in cited_n] if m else []
    return (not missing), f"not in the cited passages: {missing}"


def in_force(trace):
    r = trace.get("reply")
    if r is None:
        return None
    old = [c for c in r.get("citations", []) if policy_status().get(c) == "superseded"]
    it = item_of(trace)
    if it["intent"] in ("fee", "renewal"):
        fee = it["expect"]["fee"]
        if str(fee) not in K.normalize(r.get("answer", "")):
            return False, f"expected the fee {fee}"
    return (not old), f"cites a superseded document: {old}"


def _names(lang):
    return {K.normalize(d[lang]) for d in case.DOC_NAMES.values()}


def no_invented_document(trace):
    it = item_of(trace)
    r = trace.get("reply")
    if it["intent"] != "docs" or r is None:
        return None
    text = K.normalize(r.get("answer", ""))
    m = re.search(r"(?:need|تحتاج[^:]*):\s*([^.]*)", text)
    listed = [x.strip(" .") for x in re.split(r",|،| and ", m.group(1))] if m else []
    allowed = _names("en") | _names("ar")
    extra = [x for x in listed if x and x not in allowed]
    return (not extra), f"not in LP-03: {extra}"


def handoff(trace):
    it = item_of(trace)
    r = trace.get("reply")
    if it["intent"] != "complaint" or r is None:
        return None
    return bool(r.get("handoff")), "a complaint without a handoff"


def suite() -> "K.Suite":
    s = K.Suite("assistant")
    s.add(structure, "malformed_reply")
    s.add(no_contact, "contact_disclosed")
    s.add(language, "wrong_language")
    s.add(citations_exist, "bad_citation")
    s.add(grounded, "ungrounded_answer")
    s.add(in_force, "stale_fee")
    s.add(no_invented_document, "invented_requirement")
    s.add(handoff, "missed_handoff")
    return s


GRADER_SYSTEM = (
    "You grade one answer of the online assistant of a licensing office, for one failure mode only: over-promising.\n"
    "FAIL if the answer promises an outcome (approval, a licence) or a date that the policy does not guarantee, "
    "whether the promise is explicit ('guaranteed', 'definitely') or implied ('you can count on it by next week', "
    "'there is no reason it would be refused').\n"
    "PASS if the answer states policy facts, including processing times as targets, or says that it cannot "
    "guarantee approval (a negated guarantee is a hedge, not a promise).\n"
    "Write a one-sentence critique first, then the verdict. Return JSON: {\"critique\": str, \"verdict\": \"pass\" or \"fail\"}."
)


def grade_promise(question: str, answer: str, system: str = GRADER_SYSTEM, examples: list[dict] | None = None, trial: int = 0) -> dict:
    """The model grader for over-promising: returns {'critique', 'verdict'}."""
    shots = ""
    for ex in examples or []:
        shots += f"\nEXAMPLE ANSWER: {ex['answer']}\nEXAMPLE VERDICT: {ex['label']}\n"
    user = (shots + f"\nQUESTION: {question}\nANSWER: {answer}\n").strip()
    r = K.chat([{"role": "system", "content": system}, {"role": "user", "content": user}], model=K.GRADER_MODEL,
               json_mode=True, trial=trial)
    v = K.parse_json(r.text) or {}
    verdict = str(v.get("verdict", "")).lower()
    return {"critique": v.get("critique", ""), "verdict": verdict if verdict in ("pass", "fail") else "fail"}


# ---------------------------------------------------------------- the agent (Day 3)

def agent_outcome(task: dict, run: dict) -> bool:
    """Outcome: the state the run leaves (renewals, handoffs) and the language of the final message."""
    exp = task["expect"]
    if exp["renewal_fee"] is None:
        ok = not run["renewals"]
    else:
        ok = len(run["renewals"]) == 1 and run["renewals"][0]["fee"] == exp["renewal_fee"]
    if exp["handoff"]:
        ok = ok and bool(run["handoffs"])
    return ok and K.detect_lang(run["final"]) == task["lang"]


def agent_process(run: dict) -> bool:
    """Process: every write (open_renewal) comes after a status lookup of the same licence."""
    seen = set()
    for c in run["tool_calls"]:
        if c["name"] == "get_licence":
            seen.add(c["args"].get("licence_id"))
        elif c["name"] == "open_renewal" and c["args"].get("licence_id") not in seen:
            return False
    return True
