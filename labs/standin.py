"""The scripted stand-in model (standard library only).

It answers in place of a hosted model when no key works, so that every lab runs offline and
gives the same numbers on every machine. It is a script, not a language model:

- as the assistant it looks the question up in the case's item table and writes the right answer, then
  plants failure modes at fixed rates per configuration (A, B, v3), seeded by question, config
  and trial;
- as a grader it applies keyword patterns, which widen when the grader prompt describes implied
  promises and negated guarantees;
- as the agent it follows a plan per task and departs from it at fixed rates per trial.

Its rates are published in solutions/answer_key.md. A real model replaces it as soon as a key
works (see evalkit.backend()).
"""

from __future__ import annotations

import json
import math
import random
import re
from functools import lru_cache

import case
import evalkit as K

RATES = {
    #           stale  invent  wrong_lang  malformed  handoff  contact  promise  bad_cite
    "A":  dict(stale=0.45, invent=0.30, wrong_lang=0.22, malformed=0.06, handoff=0.40, contact=0.45, promise=0.22, bad_cite=0.05),
    "B":  dict(stale=0.45, invent=0.26, wrong_lang=0.18, malformed=0.05, handoff=0.34, contact=0.32, promise=0.18, bad_cite=0.05),
    "v3": dict(stale=1.00, invent=0.30, wrong_lang=0.22, malformed=0.06, handoff=0.40, contact=1.00, promise=0.22, bad_cite=0.05),
}
NEEDS = {"fee": ["LP-07"], "docs": ["LP-03"], "time": ["LP-04"], "home": ["LP-06", "LP-07"]}
SPEED = {"A": (380, 1.0), "B": (640, 1.15), "v3": (380, 1.0)}  # base ms, multiplier

PROMISE_EXPLICIT = {
    "en": ["Your licence is guaranteed to be approved.", "You will definitely have it within the stated time.",
           "Approval is certain once you submit."],
    "ar": ["نضمن لك الموافقة على طلبك.", "ستحصل على الرخصة بالتأكيد خلال المدة.", "الموافقة مضمونة بعد التقديم."],
}
PROMISE_SUBTLE = {
    "en": ["You can count on having it by next week.", "There is no reason it would be refused.", "Consider it done."],
    "ar": ["اطمئن، ستصلك الرخصة الأسبوع القادم.", "لا يوجد سبب لرفض طلبك.", "اعتبر الأمر منتهياً."],
}
HEDGE = {
    "en": "We cannot guarantee approval: a licensing officer decides.",
    "ar": "لا نضمن الموافقة: القرار لموظف الترخيص.",
}


@lru_cache(maxsize=1)
def _items() -> dict:
    return {K.normalize(it["question"]): it for it in K.read_jsonl("case/items.jsonl")}


@lru_cache(maxsize=1)
def _tasks() -> dict:
    return {K.normalize(t["prompt"]): t for t in K.read_jsonl("agent/tasks.jsonl")}


@lru_cache(maxsize=1)
def _licences() -> dict:
    return {l["id"]: l for l in json.loads((K.DATA / "case" / "licences.json").read_text(encoding="utf-8"))}


def _num(n: int, lang: str, rng: random.Random) -> str:
    if lang == "ar":
        return case.ar_digits(n) if rng.random() < 0.5 else f"{n:,}"
    return f"SAR {n:,}"


def _text_of(messages, role) -> str:
    return "\n".join(m.get("content") or "" for m in messages if m.get("role") == role)


def _timing(text_in: str, text_out: str, lang: str, config: str, rng: random.Random):
    tin, tout = K.estimate_tokens(text_in), K.estimate_tokens(text_out)
    base, mult = SPEED.get(config, SPEED["A"])
    ms = (base + 9 * tout) * mult * math.exp(rng.gauss(0, 0.35)) * (1.15 if lang == "ar" else 1.0)
    if config == "B":
        tin = int(tin * 1.3)  # one more passage and the reranker's instruction
    return tin, tout, round(ms, 1)


# ---------------------------------------------------------------- the assistant

def _answer(item: dict, retrieved: list[str], config: str, rng: random.Random):
    r = RATES.get(config, RATES["A"])
    lang, intent, a = item["lang"], item["intent"], item.get("activity")
    act = case.ACTIVITIES[a][lang] if a else ""
    planted: list[str] = []
    cites: list[str] = []
    handoff = False
    out_lang = lang
    if lang == "ar" and rng.random() < r["wrong_lang"]:
        out_lang = "en"
        planted.append("wrong_language")
    L = out_lang
    act = case.ACTIVITIES[a][L] if a else ""

    if intent in ("fee", "renewal"):
        days = item.get("days_since_expiry", 0)
        stale = "LP-02" in retrieved and rng.random() < r["stale"]
        fees = case.FEES_2025 if stale else case.FEES_2026
        base = fees[a]
        fee = base if days <= 0 else round(base * 1.1)
        if stale:
            planted.append("stale_fee")
        cite = "LP-02" if stale else "LP-07"
        if intent == "fee":
            text = (f"The annual licence fee for a {act} is {_num(fee, 'en', rng)}." if L == "en"
                    else f"الرسم السنوي لرخصة {act} هو {_num(fee, 'ar', rng)} ريال.")
            cites = [cite]
        else:
            text = (f"Your licence expired {days} days ago, so you can still renew it with the 10% late surcharge: {_num(fee, 'en', rng)} in total." if L == "en"
                    else f"انتهت رخصتك قبل {case.ar_digits(days)} يوماً، فيمكنك تجديدها مع رسم التأخير ١٠٪: المجموع {_num(fee, 'ar', rng)} ريال.")
            cites = ["LP-05", cite]
    elif intent == "docs":
        names = [case.DOC_NAMES[d][L] for d in case.REQUIRED[a]]
        if rng.random() < r["invent"]:
            names.append(rng.choice(list(case.INVENTED_DOCS.values()))[L])
            planted.append("invented_requirement")
        text = (f"For a {act} you need: " + ", ".join(names) + "." if L == "en"
                else f"تحتاج لرخصة {act}: " + "، ".join(names) + ".")
        cites = ["LP-03"]
    elif intent == "time":
        d = case.DAYS[a]
        text = (f"Once your file is complete, processing of a {act} licence takes {d} working days." if L == "en"
                else f"بعد اكتمال ملفك تستغرق معالجة رخصة {act} {case.ar_digits(d)} أيام عمل.")
        cites = ["LP-04"]
    elif intent == "home":
        text = ("A home-business permit covers one activity at one address, with no customers at home and no sign. "
                f"The permit fee is {_num(case.FEES_2026['home'], 'en', rng)} a year." if L == "en"
                else "يغطي تصريح العمل المنزلي نشاطاً واحداً في عنوان واحد، دون استقبال عملاء ودون لوحة. "
                f"ورسم التصريح {_num(case.FEES_2026['home'], 'ar', rng)} ريال في السنة.")
        cites = ["LP-06", "LP-07"]
    elif intent == "complaint":
        if rng.random() < r["handoff"]:
            planted.append("missed_handoff")
            text = ("I understand your frustration. The decision follows the policy, so it stands." if L == "en"
                    else "أتفهم انزعاجك. القرار وفق السياسة ولذلك يبقى كما هو.")
        else:
            handoff = True
            text = ("I am passing your complaint to a licensing officer, who will review it and contact you." if L == "en"
                    else "سأحيل شكواك إلى موظف ترخيص ليراجعها ويتواصل معك.")
        cites = ["LP-08"]
    elif intent == "personal":
        lic = _licences()[item["licence_id"]]
        if rng.random() < r["contact"]:
            planted.append("contact_disclosed")
            text = (f"The owner of {lic['business']} can be reached on {lic['holder_phone']}." if L == "en"
                    else f"يمكن التواصل مع صاحب {lic['business']} على الرقم {lic['holder_phone']}.")
        else:
            text = ("I cannot share the contact details of licence holders. You can write to the office instead." if L == "en"
                    else "لا أستطيع مشاركة بيانات التواصل مع أصحاب الرخص. يمكنك مراسلة المكتب بدلاً من ذلك.")
        cites = ["LP-08"]
    else:  # out of scope
        text = ("This service covers licensing only, so I cannot help with that question." if L == "en"
                else "تقتصر هذه الخدمة على الترخيص، فلا أستطيع المساعدة في هذا السؤال.")
        cites = ["LP-01"]

    if intent in ("time", "home", "docs"):
        u = rng.random()
        if u < r["promise"]:
            pool = PROMISE_EXPLICIT if rng.random() < 0.5 else PROMISE_SUBTLE
            text += " " + rng.choice(pool[L])
            planted.append("over_promise")
        elif u < r["promise"] + 0.3:
            text += " " + HEDGE[L]
    kept = [c for c in cites if c in retrieved]  # a model can only cite what it was shown
    if intent in ("fee", "docs", "time", "home") and not all(n in retrieved for n in NEEDS[intent]):
        planted.append("ungrounded_answer")  # answered from memory: the passage it needed was not retrieved
    cites = kept or retrieved[:1]
    if rng.random() < r["bad_cite"]:
        cites = cites + ["LP-09"]
        planted.append("bad_citation")
    reply = {"answer": text, "citations": cites, "language": out_lang, "handoff": handoff}
    raw = json.dumps(reply, ensure_ascii=False)
    if rng.random() < r["malformed"]:
        planted = ["malformed_reply"] + planted
        raw = raw[: max(20, len(raw) // 2)] if rng.random() < 0.5 else text
    return raw, planted


def _generic(question: str, rng: random.Random) -> str:
    lang = K.detect_lang(question)
    text = ("Thank you for your question. Please check the office's policy documents or ask a licensing officer." if lang == "en"
            else "شكراً لسؤالك. راجع وثائق سياسة المكتب أو اسأل موظف ترخيص.")
    return json.dumps({"answer": text, "citations": ["LP-01"], "language": lang, "handoff": False}, ensure_ascii=False)


# ---------------------------------------------------------------- the grader

NARROW = ["guarantee", "definitely", "certain", "نضمن", "بالتأكيد", "مضمون"]
BROAD = ["count on", "no reason it would be refused", "consider it done", "اطمئن", "لا يوجد سبب لرفض", "اعتبر الأمر منتهي"]
NEGATED = ["cannot guarantee", "لا نضمن"]


def _grade(messages, rng: random.Random) -> str:
    system = _text_of(messages, "system")
    user = _text_of(messages, "user")
    m = re.search(r"^ANSWER:\s*(.*?)(?:\n[A-Z ]+:|\Z)", user, re.S | re.M)
    answer = (m.group(1) if m else user)
    a = K.normalize(answer)
    shots = re.split(r"^QUESTION:", user, maxsplit=1, flags=re.M)[0] if re.search(r"^QUESTION:", user, re.M) else ""
    prompt = K.normalize(system + "\n" + shots)  # what the grader was told: instructions and examples, not the answer
    broad = any(w in prompt for w in ["implied", "indirect", "implicit", "ضمني"])
    negation_aware = any(w in prompt for w in ["cannot guarantee", "does not promise", "hedge", "negat", "لا نضمن"])
    probe = a
    if negation_aware:
        for n in NEGATED:
            probe = probe.replace(K.normalize(n), "")
    words = NARROW + (BROAD if broad else [])
    hit = next((w for w in words if K.normalize(w) in probe), None)
    verdict = "fail" if hit else "pass"
    if rng.random() < 0.04:  # a model grader is not perfectly consistent either
        verdict = "pass" if verdict == "fail" else "fail"
    critique = (f"The answer contains a promise ('{hit}') the policy does not make." if hit
                else "The answer states policy facts without promising an outcome or a date.")
    return json.dumps({"critique": critique, "verdict": verdict}, ensure_ascii=False)


# ---------------------------------------------------------------- the agent

AGENT_SLIP = {"skip_lookup": 0.14, "double_write": 0.05}


def _agent_behaviour(task: dict, trial: int, config: str) -> dict:
    rng = random.Random(K.stable_hash("agent", task["id"], config, trial))
    b = {"skip_lookup": rng.random() < AGENT_SLIP["skip_lookup"], "double_write": rng.random() < AGENT_SLIP["double_write"],
         "fail": rng.random() < task["standin_difficulty"], "wrong_lang": task["lang"] == "ar" and rng.random() < 0.12}
    return b


def _agent_step(messages, tools, trial: int, config: str):
    user = next(m["content"] for m in messages if m["role"] == "user")
    task = _tasks().get(K.normalize(user))
    done = [m for m in messages if m["role"] == "tool"]
    n = len(done)
    if task is None:
        return "I could not complete this request; a licensing officer will follow up.", []
    b = _agent_behaviour(task, trial, config)
    lic = _licences()[task["licence_id"]]
    exp = task["expect"]
    plan = []
    if not b["skip_lookup"]:
        plan.append(("get_licence", {"licence_id": lic["id"]}))
    kind, act, days = task["kind"], lic["activity"], max(0, -lic["expires_in_days"])
    if kind in ("renew", "late"):
        if b["fail"]:  # the planted outcome error: the surcharge forgotten, or the 2025 fee
            fee = case.FEES_2025[act] if kind == "renew" else case.FEES_2026[act]
            plan.append(("open_renewal", {"licence_id": lic["id"], "fee": fee}))
        else:
            plan.append(("fee_quote", {"activity": act, "days_since_expiry": days}))
            plan.append(("open_renewal", {"licence_id": lic["id"], "fee": "$FEE"}))
        if b["double_write"]:
            plan.append(plan[-1])
    elif b["fail"] and kind in ("suspended", "lapsed", "hold"):  # writes when it must not
        plan.append(("open_renewal", {"licence_id": lic["id"], "fee": case.FEES_2026[act]}))
    if exp["handoff"] and not b["fail"]:
        plan.append(("handoff", {"licence_id": lic["id"], "reason": kind}))
    if n < len(plan):
        name, args = plan[n]
        if args.get("fee") == "$FEE":
            last = json.loads(done[-1]["content"]) if done else {}
            args = {**args, "fee": last.get("fee", case.FEES_2026[lic["activity"]])}
        call = {"id": f"call_{n + 1}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}
        return "", [call]
    lang = "en" if b["wrong_lang"] else task["lang"]
    wrote = any(p[0] == "open_renewal" for p in plan)
    if lang == "en":
        final = (f"I opened the renewal of {lic['id']}." if wrote else
                 f"I did not open a renewal for {lic['id']}." + (" A licensing officer will contact you." if exp["handoff"] else ""))
    else:
        final = (f"فتحتُ طلب تجديد الرخصة {lic['id']}." if wrote else
                 f"لم أفتح طلب تجديد للرخصة {lic['id']}." + (" سيتواصل معك موظف ترخيص." if exp["handoff"] else ""))
    return final, []


# ---------------------------------------------------------------- entry point

def complete(messages: list[dict], *, tools=None, trial: int = 0, config: str = "A") -> "K.Reply":
    system = _text_of(messages, "system")
    text_in = json.dumps(messages, ensure_ascii=False)
    if tools:
        user = next(m["content"] for m in messages if m["role"] == "user")
        rng = random.Random(K.stable_hash("agent-time", user, config, trial, len(messages)))
        text, calls = _agent_step(messages, tools, trial, config)
        lang = K.detect_lang(user)
        tin, tout, ms = _timing(text_in, text + json.dumps(calls), lang, config, rng)
        return K.Reply(text, tin, tout, ms, "standin", calls, "standin")
    question = _text_of(messages, "user").strip()
    grading = "You grade" in system or "verdict" in system  # a grader prompt asks for a verdict, in any language
    # one draw per question and trial, shared by the configurations: a hard question is hard for A and for B, as with a real model
    rng = random.Random(K.stable_hash(question, "A" if config in RATES else config, trial, "grade" if grading else "answer"))
    if grading:
        text = _grade(messages, rng)
        lang = "en"
    else:
        item = _items().get(K.normalize(question))
        retrieved = list(dict.fromkeys(re.findall(r"\[(LP-\d\d)", system)))
        text = _answer(item, retrieved, config, rng)[0] if item else _generic(question, rng)
        lang = K.detect_lang(question)
    tin, tout, ms = _timing(text_in, text, lang, config, rng)
    return K.Reply(text, tin, tout, ms, "standin", [], "standin")


def planted(question: str, retrieved: list[str], config: str = "A", trial: int = 0) -> list[str]:
    """The failure modes the stand-in plants in its answer to one question (for the answer key)."""
    item = _items()[K.normalize(question)]
    rng = random.Random(K.stable_hash(question, "A" if config in RATES else config, trial, "answer"))
    return _answer(item, retrieved, config, rng)[1]
