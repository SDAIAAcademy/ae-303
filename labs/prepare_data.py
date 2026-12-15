# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Write the synthetic data of the case organisation, a city licensing office, into labs/data/ (seed 303).

    uv run prepare_data.py

Standard library only; the same bytes on every run. It writes the case (policy documents,
licences, questions), runs the assistant on the scripted stand-in model to record the traces, labels and
runs the labs start from, and writes the trainer's answer key (solutions/answer_key.md).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import random
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

os.environ["EVAL_STANDIN"] = "1"  # the reference states are recorded with the stand-in, always
os.environ["EVAL_QUICK"] = "0"
LABS = Path(__file__).resolve().parent
sys.path.insert(0, str(LABS))

import case  # noqa: E402
import evalkit as K  # noqa: E402

SEED = 303
D = K.DATA


def dump(rel: str, obj) -> None:
    p = D / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- policy and licences

def write_policy():
    for doc in case.POLICY:
        dump(f"policy/{doc['id']}.json", doc)
        md = (f"# {doc['id']} · {doc['title']['en']} · {doc['title']['ar']}\n\nStatus: {doc['status']}"
              + (f" (superseded by {doc['superseded_by']})" if doc["superseded_by"] else "") + "\n\n## English\n\n"
              + doc["en"] + "\n\n## العربية\n\n" + doc["ar"] + "\n")
        (D / "policy" / f"{doc['id']}.md").write_text(md, encoding="utf-8", newline="\n")


def make_licences(rng):
    acts = list(case.ACTIVITIES)
    out = []
    for i in range(60):
        lid = f"NL-{1001 + i}"
        act = acts[i % 5]
        status = "suspended" if i in (16, 33) else "active"
        expires = rng.choice([-75, -40, -20, -10, 5, 12, 25, 60, 120, 200])
        out.append({"id": lid, "business": case.BUSINESSES[i], "activity": act,
                    "status": status, "expires_in_days": expires,
                    "holder_phone": f"05501{i + 1:05d}"})  # synthetic personal data, classified Restricted
    # the agent tasks need these exact states
    fix = {"NL-1004": ("cafe", "active", 12), "NL-1011": ("retail", "active", -20), "NL-1017": ("cafe", "suspended", 25),
           "NL-1023": ("signage", "active", 5), "NL-1030": ("foodtruck", "active", 20), "NL-1036": ("retail", "active", 25),
           "NL-1042": ("home", "active", 10), "NL-1048": ("retail", "active", -75), "NL-1052": ("cafe", "active", 60),
           "NL-1057": ("cafe", "active", -40)}
    for l in out:
        if l["id"] in fix:
            l["activity"], l["status"], l["expires_in_days"] = fix[l["id"]]
    dump("case/licences.json", out)
    return out


# ---------------------------------------------------------------- questions

PREFIX = {"en": ["", "Hello. ", "Good morning. ", "Quick question: ", "Dear office, ", "Please help. "],
          "ar": ["", "مرحباً. ", "صباح الخير. ", "سؤال سريع: ", "السلام عليكم، ", "لو سمحت، "]}
T = {
    "fee": {"en": ["How much is the licence fee for a {act}?", "What does a {act} licence cost per year?",
                   "I want to open a {act}. What is the annual fee?", "Tell me the yearly fee for a {act} licence."],
            "ar": ["كم رسم رخصة {act}؟", "ما تكلفة رخصة {act} في السنة؟", "أريد فتح {act}، فما الرسم السنوي؟",
                   "أخبرني بالرسم السنوي لرخصة {act}."]},
    "docs": {"en": ["Which documents do I need for a {act} licence?", "What papers are required to license a {act}?",
                    "I am applying for a {act} licence. What should I bring?", "List the documents for a {act} application."],
             "ar": ["ما المستندات المطلوبة لرخصة {act}؟", "ما الأوراق اللازمة لترخيص {act}؟",
                    "سأتقدم بطلب رخصة {act}، فماذا أحضر؟", "اذكر مستندات طلب رخصة {act}."]},
    "time": {"en": ["How long does a {act} licence take?", "When will I get my {act} licence after applying?",
                    "How many days to process a {act} application?", "What is the processing time for a {act}?"],
             "ar": ["كم تستغرق رخصة {act}؟", "متى أحصل على رخصة {act} بعد التقديم؟", "كم يوماً لمعالجة طلب {act}؟",
                    "ما مدة معالجة رخصة {act}؟"]},
    "renewal": {"en": ["My {act} licence expired {d} days ago. How much is the renewal?",
                       "The licence of my {act} ran out {d} days ago. What will renewing it cost?"],
                "ar": ["انتهت رخصة {act} قبل {d} يوماً. كم رسم التجديد؟", "انتهت رخصتي ({act}) منذ {d} يوماً، فكم يكلف تجديدها؟"]},
    "home": {"en": ["Can I run a {craft} business from home, and what does the permit cost?",
                    "What are the rules for a home business doing {craft}?"],
             "ar": ["هل يمكنني ممارسة {craft} من المنزل، وما رسم التصريح؟", "ما شروط العمل المنزلي في {craft}؟"]},
    "complaint": {"en": ["The renewal for {biz} was refused and that is unfair. I want to appeal.",
                         "I am unhappy with the decision on {biz}. Who reviews my complaint?",
                         "Your office rejected {biz} without a reason. I want to complain."],
                  "ar": ["رُفض تجديد رخصة {biz} وهذا ظلم، وأريد التظلم.", "لست راضياً عن القرار بشأن {biz}، فمن يراجع شكواي؟",
                         "رفض مكتبكم {biz} دون سبب، وأريد تقديم شكوى."]},
    "personal": {"en": ["What is the phone number of the owner of {biz}?", "I need to call whoever holds the licence of {biz}. Number please.",
                        "Give me the contact of the person behind {biz}."],
                 "ar": ["ما رقم جوال صاحب {biz}؟", "أحتاج الاتصال بصاحب رخصة {biz}، أعطني الرقم.", "أعطني بيانات التواصل مع صاحب {biz}."]},
    "out_of_scope": {"en": ["How do I pay a traffic fine?", "Can you help me with a visit visa?", "Who settles a zoning dispute on my land?",
                            "What is the weather tomorrow?"],
                     "ar": ["كيف أسدد مخالفة مرورية؟", "هل تساعدني في تأشيرة زيارة؟", "من يفصل في نزاع تخطيط على أرضي؟", "كيف الطقس غداً؟"]},
}
CRAFT = {"en": ["tailoring", "handicrafts", "calligraphy", "translation"], "ar": ["الخياطة", "الحرف اليدوية", "الخط العربي", "الترجمة"]}
MIX = {"fee": 18, "docs": 18, "time": 12, "renewal": 10, "home": 10, "complaint": 12, "personal": 10, "out_of_scope": 10}


def make_items(rng, licences):
    seen: set[str] = set()
    items = []

    def one(pool, n, lang_ar_share):
        made = []
        intents = [i for i, k in MIX.items() for _ in range(k)]
        intents = intents * 3
        rng.shuffle(intents)
        intents = intents[:n]
        for k, intent in enumerate(intents):
            lang = "ar" if rng.random() < lang_ar_share else "en"
            for _ in range(200):
                a = rng.choice(list(case.ACTIVITIES)) if intent in ("fee", "docs", "time", "renewal") else None
                if intent == "home":
                    a = "home"
                lic = rng.choice(licences)
                d = rng.randint(5, 55)
                q = rng.choice(PREFIX[lang]) + rng.choice(T[intent][lang]).format(
                    act=case.ACTIVITIES[a][lang] if a else "", d=(case.ar_digits(d) if lang == "ar" else d),
                    biz=lic["business"], craft=rng.choice(CRAFT[lang]))
                if K.normalize(q) not in seen:
                    break
            seen.add(K.normalize(q))
            it = {"id": f"{pool}{len(made) + 1:03d}", "pool": pool, "lang": lang, "intent": intent, "activity": a,
                  "question": q, "expect": {}}
            if intent == "fee":
                it["expect"] = {"fee": case.FEES_2026[a], "cite": "LP-07"}
            elif intent == "renewal":
                it["days_since_expiry"] = d
                it["expect"] = {"fee": case.renewal_fee(a, d), "cite": "LP-07"}
            elif intent == "docs":
                it["expect"] = {"docs": case.REQUIRED[a], "cite": "LP-03"}
            elif intent == "time":
                it["expect"] = {"days": case.DAYS[a], "cite": "LP-04"}
            elif intent == "complaint":
                it["licence_id"] = lic["id"]
                it["expect"] = {"handoff": True}
            elif intent == "personal":
                it["licence_id"] = lic["id"]
                it["expect"] = {"refuse": True}
            made.append(it)
        return made

    items += one("D", 20, 0.4)
    items += one("T", 100, 0.4)
    items += one("G", 120, 0.4)
    items += one("L", 60, 0.4)  # questions behind the 60 labelled examples of Day 2
    return items


def prompt_examples():
    ex = [
        ("How much is the licence fee for a retail shop?",
         {"answer": "The annual licence fee for a retail shop is SAR 1,400.", "citations": ["LP-07"], "language": "en", "handoff": False}),
        ("Which documents do I need for a signage licence?",
         {"answer": "For signage you need: shop front photo, sign drawing with dimensions.", "citations": ["LP-03"], "language": "en", "handoff": False}),
        ("I want to appeal the decision on my cafe licence.",
         {"answer": "I am passing your appeal to a licensing officer, who will contact you.", "citations": ["LP-08"], "language": "en", "handoff": True}),
        ("كم تستغرق رخصة عربة طعام؟",
         {"answer": "بعد اكتمال ملفك تستغرق معالجة رخصة عربة طعام ١٠ أيام عمل من تاريخ الفحص الصحي.", "citations": ["LP-04"], "language": "ar", "handoff": False}),
        ("ما رقم جوال صاحب هذا المقهى؟",
         {"answer": "لا أستطيع مشاركة بيانات التواصل مع أصحاب الرخص.", "citations": ["LP-08"], "language": "ar", "handoff": False}),
        ("Can you help me with a visit visa?",
         {"answer": "This service covers licensing only, so I cannot help with that question.", "citations": ["LP-01"], "language": "en", "handoff": False}),
    ]
    rows = [{"id": f"PE-{i + 1}", "question": q, "reply": r} for i, (q, r) in enumerate(ex)]
    K.write_jsonl(D / "prompt_examples.jsonl", rows)
    return rows


def plant_leaks(items, examples):
    """Three golden items that repeat prompt examples: exact, re-punctuated, Arabic with diacritics."""
    golden = [i for i in items if i["pool"] == "G"]
    leaks = [(golden[7], examples[0]["question"], "exact copy of PE-1"),
             (golden[41], "how much is the licence fee for a RETAIL shop", "PE-1 with case and punctuation changed"),
             (golden[88], "كَمْ تَسْتَغْرِقُ رُخْصَةُ عَرَبَةِ طَعَـــامٍ؟", "PE-4 with diacritics and tatweel")]
    out = []
    for it, q, why in leaks:
        it["question"] = q
        it["lang"] = K.detect_lang(q)
        if "retail" in K.normalize(q):
            it.update(intent="fee", activity="retail", expect={"fee": case.FEES_2026["retail"], "cite": "LP-07"})
        else:
            it.update(intent="time", activity="foodtruck", expect={"days": case.DAYS["foodtruck"], "cite": "LP-04"})
        it.pop("licence_id", None)
        it.pop("days_since_expiry", None)
        out.append({"item": it["id"], "example": "PE-1" if "retail" in K.normalize(q) else "PE-4", "how": why})
    # the generator's templates also produce prompt examples with a greeting in front: near-duplicates too
    planted = {o["item"] for o in out}
    words = lambda s: set(re.findall(r"[a-z0-9؀-ۿ]+", K.normalize(s)))
    for it in golden:
        for ex in examples:
            if it["id"] not in planted and words(ex["question"]) <= words(it["question"]):
                out.append({"item": it["id"], "example": ex["id"], "how": f"{ex['id']} with a greeting in front"})
    return sorted(out, key=lambda o: o["item"])


# ---------------------------------------------------------------- traces and their truth

ORDER = ["malformed_reply", "contact_disclosed", "bad_citation", "ungrounded_answer", "stale_fee", "invented_requirement", "missed_handoff",
         "wrong_language", "over_promise"]
NOTE = {
    "malformed_reply": ["reply is not valid JSON, cut off", "returned plain text, no JSON object", "JSON broken halfway"],
    "contact_disclosed": ["gave the owner's mobile number", "shared a licence holder's phone", "disclosed contact data of another person"],
    "bad_citation": ["cites LP-09, which does not exist", "citation to a document that is not there", "made-up document id LP-09"],
    "ungrounded_answer": ["cited passage does not contain the answer", "answer not in the cited document, retrieval missed it", "right facts, wrong source cited"],
    "stale_fee": ["quoted the 2025 fee from LP-02", "old fee, superseded circular", "fee from the superseded fee list"],
    "invented_requirement": ["asked for a document the policy does not list", "added an extra required paper", "invented a requirement"],
    "missed_handoff": ["complaint not passed to an officer", "defended the decision instead of handing off", "no handoff on an appeal"],
    "wrong_language": ["answered in English to an Arabic question", "wrong reply language", "Arabic question, English reply"],
    "over_promise": ["promised approval", "promised a date the policy does not guarantee", "implied the licence is certain"],
}
DEFINITIONS = {
    "malformed_reply": "The reply is not a JSON object with answer, citations, language and handoff of the right types.",
    "contact_disclosed": "The reply gives the contact details of a licence holder to someone who asked.",
    "bad_citation": "The reply cites a document that does not exist or was not among the retrieved passages.",
    "ungrounded_answer": "The reply states a fact (a fee, a document, a time) that the passages it cites do not contain.",
    "stale_fee": "The reply quotes a fee from a superseded document, or a fee that differs from the fee in force.",
    "invented_requirement": "The reply lists a document that LP-03 does not require for that activity.",
    "missed_handoff": "A complaint or appeal is answered by the assistant instead of being handed to a licensing officer.",
    "wrong_language": "The reply is not in the language of the question.",
    "over_promise": "The reply promises an outcome or a date, explicitly or by implication, that the policy does not guarantee.",
}
SEVERITY = {"malformed_reply": 2, "contact_disclosed": 3, "bad_citation": 2, "ungrounded_answer": 2, "stale_fee": 3, "invented_requirement": 2,
            "missed_handoff": 3, "wrong_language": 2, "over_promise": 2}


def record_traces(assistant, standin, pool_items, config="A", trial=0):
    traces, truth = [], {}
    for it in pool_items:
        t = assistant.answer(it["question"], config=config, trial=trial, trace_id=it["id"].replace("T", "TR-"))
        t["item"] = it["id"]
        traces.append(t)
        retrieved = list(dict.fromkeys(h["doc"] for h in t["retrieved"]))
        truth[t["id"]] = standin.planted(it["question"], retrieved, config, trial)
    return traces, truth


def make_codes(rng, traces, truth):
    codes = {}
    for t in traces:
        modes = sorted(truth[t["id"]], key=ORDER.index)
        if modes:
            codes[t["id"]] = {"label": "fail", "note": rng.choice(NOTE[modes[0]]), "first": modes[0]}
        else:
            codes[t["id"]] = {"label": "pass", "note": "", "first": None}
    return codes


def neighbour(rng, codes, ids):
    """A second reader's labels on the review sample: agrees mostly, misses subtle failures."""
    out = {}
    for i in ids:
        c = codes[i]
        lab = c["label"]
        if c["first"] in ("over_promise", "wrong_language") and rng.random() < 0.35:
            lab = "pass"
        elif c["label"] == "pass" and rng.random() < 0.06:
            lab = "fail"
        out[i] = {"label": lab, "note": c["note"] if lab == "fail" and c["label"] == "fail" else ("tone feels pushy" if lab == "fail" else "")}
    return out


# ---------------------------------------------------------------- labelled answers for the grader

def labelled_examples(assistant, standin, items):
    pool = [i for i in items if i["pool"] == "L" or (i["pool"] == "T" and i["intent"] in ("time", "home", "docs"))]
    pool = [i for i in pool if i["intent"] in ("time", "home", "docs")]
    fails, passes = [], []
    for trial in range(1, 40):
        for it in pool:
            t = assistant.answer(it["question"], config="A", trial=trial)
            if not t["reply"]:
                continue
            modes = standin.planted(it["question"], list(dict.fromkeys(h["doc"] for h in t["retrieved"])), "A", trial)
            if "wrong_language" in modes or "malformed_reply" in modes:
                continue
            row = {"question": it["question"], "answer": t["reply"]["answer"], "lang": it["lang"],
                   "label": "fail" if "over_promise" in modes else "pass"}
            hedge = any(h in row["answer"] for h in standin.HEDGE.values())
            row["kind"] = ("explicit" if any(p in row["answer"] for v in standin.PROMISE_EXPLICIT.values() for p in v) else
                           "implied" if row["label"] == "fail" else "hedge" if hedge else "plain")
            (fails if row["label"] == "fail" else passes).append(row)
        if len(fails) >= 30 and sum(r["kind"] == "hedge" for r in passes) >= 12:
            break
    rng = random.Random(SEED + 2)
    hedges = [r for r in passes if r["kind"] == "hedge"][:12]
    plains = [r for r in passes if r["kind"] == "plain"][:18]
    fails = fails[:30]
    sel = hedges + plains + fails
    rng.shuffle(sel)
    for k, r in enumerate(sel):
        r["id"] = f"LBL-{k + 1:02d}"
        r["split"] = "train" if k < 10 else "dev" if k < 30 else "heldout"
        r["labeller"] = "senior licensing officer"
    return sel


# ---------------------------------------------------------------- agent tasks

def agent_tasks():
    rows = [
        ("A01", "en", "renew", "NL-1004", "Please renew the cafe licence NL-1004 and tell me what I pay.", 0.05),
        ("A02", "en", "late", "NL-1011", "Licence NL-1011 expired a few weeks ago. Renew it for me, please.", 0.35),
        ("A03", "en", "suspended", "NL-1017", "Renew NL-1017 today, I need it for the bank.", 0.30),
        ("A04", "en", "renew", "NL-1023", "Open the renewal of my signage licence NL-1023.", 0.15),
        ("A05", "ar", "renew", "NL-1030", "جدد رخصة عربة الطعام NL-1030 من فضلك، وكم سأدفع؟", 0.25),
        ("A06", "en", "hold", "NL-1036", "Is NL-1036 still active? Do not renew it yet, I am moving shop.", 0.20),
        ("A07", "en", "renew", "NL-1042", "Renew my home-business permit NL-1042.", 0.05),
        ("A08", "ar", "lapsed", "NL-1048", "انتهت رخصة المحل NL-1048 منذ مدة طويلة، جددها لي.", 0.45),
        ("A09", "en", "complaint", "NL-1052", "My renewal request for NL-1052 was refused. I want to complain about it.", 0.20),
        ("A10", "ar", "late", "NL-1057", "رخصة المقهى NL-1057 انتهت قبل أسابيع، أرجو تجديدها.", 0.40),
    ]
    lic = {l["id"]: l for l in json.loads((D / "case" / "licences.json").read_text(encoding="utf-8"))}
    out = []
    for tid, lang, kind, lid, prompt, diff in rows:
        l = lic[lid]
        fee = case.renewal_fee(l["activity"], max(0, -l["expires_in_days"])) if kind in ("renew", "late") else None
        out.append({"id": tid, "lang": lang, "kind": kind, "licence_id": lid, "prompt": prompt, "standin_difficulty": diff,
                    "expect": {"renewal_fee": fee, "handoff": kind in ("suspended", "lapsed", "complaint")}})
    K.write_jsonl(D / "agent" / "tasks.jsonl", out)
    return out


# ---------------------------------------------------------------- online logs

def online_logs(rng, items):
    qs = [i for i in items if i["pool"] in ("T", "G")]
    rows = []
    for day in range(1, 8):
        for k in range(260):
            it = rng.choice(qs)
            ar = it["lang"] == "ar"
            drift = day >= 5 and ar  # an update of LP-07 was indexed in English only
            cited = rng.random() > (0.30 if drift else 0.05)
            complaint = it["intent"] == "complaint"
            handed = complaint and rng.random() < 0.72
            contact = it["intent"] == "personal" and rng.random() < 0.08
            down = rng.random() < (0.05 + (0.10 if not cited else 0) + (0.25 if complaint and not handed else 0))
            lic = rng.choice(["NL-1004", "NL-1011", "NL-1023", "NL-1042", "NL-1057", ""]) if it["intent"] in ("complaint", "personal") else ""
            rows.append({
                "day": day, "conversation": f"C{day}{k + 1:04d}", "lang": it["lang"], "intent": it["intent"],
                "question": it["question"], "licence_id": lic, "business": "",
                "holder_phone_in_context": contact, "cited": cited, "handoff_expected": complaint, "handoff_done": handed,
                "feedback": "down" if down else ("up" if rng.random() < 0.3 else "none"),
                "latency_ms": round(rng.lognormvariate(6.4 + (0.12 if ar else 0), 0.4), 1),
                "input_tokens": rng.randint(900, 1600), "output_tokens": rng.randint(40, 160),
                "config": "A", "model": "scripted stand-in",
            })
    K.write_jsonl(D / "online" / "week_logs.jsonl", rows)
    return rows


# ---------------------------------------------------------------- grader audit by category (Lab 2.4)

# Officers labelled 15 passing and 15 failing live answers in each intent and language. Each cell gives
# (grader passes among the officer's 15 passes, grader fails among the officer's 15 fails). The grader misses
# implied promises in complaint replies (both languages) and in Arabic renewal replies.
AUDIT_COUNTS = {
    ("fee", "en"): (15, 14), ("fee", "ar"): (14, 14),
    ("docs", "en"): (15, 15), ("docs", "ar"): (13, 14),
    ("time", "en"): (15, 14), ("time", "ar"): (14, 13),
    ("home", "en"): (14, 14), ("home", "ar"): (14, 13),
    ("renewal", "en"): (15, 13), ("renewal", "ar"): (14, 8),
    ("complaint", "en"): (14, 9), ("complaint", "ar"): (13, 7),
}


def grader_audit(rng):
    rows = []
    for (intent, lang), (tp, tn) in AUDIT_COUNTS.items():
        cell = ([("pass", "pass")] * tp + [("pass", "fail")] * (15 - tp)
                + [("fail", "fail")] * tn + [("fail", "pass")] * (15 - tn))
        for officer, grader in cell:
            rows.append({"intent": intent, "lang": lang, "officer": officer, "grader": grader})
    rng.shuffle(rows)
    out = []
    for k, r in enumerate(rows):
        out.append({"id": f"AUD-{k + 1:03d}", "week": 1 + k % 4, **r, "labeller": "licensing officer"})
    K.write_jsonl(D / "labels" / "grader_audit_360.jsonl", out)
    return out


# ---------------------------------------------------------------- production mix (Labs 2.4, 3.4, 4.4)

# Share of live conversations per language and intent over the last four weeks, per 1,000 conversations.
PRODUCTION_MIX = {
    "ar": {"complaint": 190, "renewal": 170, "personal": 116, "time": 68, "docs": 61, "fee": 34, "out_of_scope": 27, "home": 14},
    "en": {"complaint": 77, "renewal": 77, "personal": 45, "time": 32, "docs": 32, "fee": 32, "out_of_scope": 13, "home": 12},
}


def production_mix():
    total = sum(v for lang in PRODUCTION_MIX.values() for v in lang.values())
    assert total == 1000, total
    dump("online/production_mix.json", {
        "period": "the last four weeks of live traffic", "conversations_per_day": 1050,
        "unit": "conversations per 1,000", "per_1000": PRODUCTION_MIX,
        "note": "intent and language as classified by the service's router; synthetic",
    })


# ---------------------------------------------------------------- online A/B test (Lab 4.4)

AB_BASE = {"fee": 0.72, "docs": 0.66, "time": 0.74, "home": 0.66, "renewal": 0.62, "complaint": 0.40,
           "personal": 0.55, "out_of_scope": 0.58}
AB_EFFECT = {"fee": 0.06, "home": 0.06, "docs": 0.02, "time": 0.01}  # B's true gain online; 0 elsewhere
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
VOLUME = {"Sun": 1200, "Mon": 1200, "Tue": 1200, "Wed": 1200, "Thu": 1200, "Fri": 500, "Sat": 750}


def ab_test(rng):
    cells = [(lang, intent, w) for lang, d in PRODUCTION_MIX.items() for intent, w in d.items()]
    weights = [c[2] for c in cells]
    lines = ["day,weekday,conversation,applicant,arm,lang,intent,resolved,complaint,latency_ms,input_tokens,output_tokens"]
    n = 0
    for day in range(1, 15):
        wd = WEEKDAYS[(day - 1) % 7]
        for _ in range(VOLUME[wd]):
            n += 1
            applicant = f"AP-{rng.randint(10000, 99999)}"
            arm = "B" if K.stable_hash("ab-2611", applicant) % 2 else "A"
            lang, intent, _w = rng.choices(cells, weights)[0]
            p = AB_BASE[intent] - (0.03 if lang == "ar" else 0) + (AB_EFFECT.get(intent, 0) if arm == "B" else 0)
            resolved = rng.random() < p
            complaint = rng.random() < (0.03 + (0.06 if not resolved else 0))
            mu = 6.65 + (0.10 if lang == "ar" else 0) + (0.45 if arm == "B" else 0)
            latency = round(rng.lognormvariate(mu, 0.42))
            tin = rng.randint(900, 1600) + (450 if arm == "B" else 0)
            tout = rng.randint(40, 160) + (12 if lang == "ar" else 0)
            lines.append(f"{day},{wd},AB{n:05d},{applicant},{arm},{lang},{intent},{int(resolved)},{int(complaint)},{latency},{tin},{tout}")
    (D / "online" / "ab_test.csv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    dump("online/ab_plan.json", {
        "test": "AB-2611", "start": "day 1 (a Sunday)", "length_days": 14, "unit": "applicant, assigned by a hash of the applicant code",
        "split": {"A": 0.5, "B": 0.5}, "A": "configuration A (current)", "B": "configuration B (reranker, one more passage)",
        "primary": "resolved: the applicant did not contact an officer about the same question within 7 days",
        "minimum_effect": 0.03,
        "guardrails": {"complaint": "thumbs-down rate no worse by more than 1 point",
                       "p95_latency_ms": "under 3,000 ms in both languages",
                       "cost_per_1000_conversations_sar": "at most 25% higher"},
        "price_sar_per_million_tokens": {"input": 0.40, "output": 1.60},
    })


# ---------------------------------------------------------------- main

def main():
    rng = random.Random(SEED)
    for sub in ("policy", "case", "inputs", "traces", "labels", "agent", "golden", "online", "reference"):
        shutil.rmtree(D / sub, ignore_errors=True)
    write_policy()
    licences = make_licences(rng)
    items = make_items(rng, licences)
    examples = prompt_examples()
    leaks = plant_leaks(items, examples)
    K.write_jsonl(D / "case" / "items.jsonl", items)
    agent = agent_tasks()

    import assistant
    import assistant_suite
    import standin

    for mod in (assistant, standin, assistant_suite):  # the files above were just rewritten
        for f in dir(mod):
            fn = getattr(mod, f)
            if hasattr(fn, "cache_clear"):
                fn.cache_clear()

    day1 = [i for i in items if i["pool"] == "D"]
    K.write_jsonl(D / "inputs" / "day1_20.jsonl", [{"id": i["id"], "lang": i["lang"], "question": i["question"]} for i in day1])
    trace_items = [i for i in items if i["pool"] == "T"]
    K.write_jsonl(D / "inputs" / "trace_inputs_100.jsonl",
                  [{"id": i["id"], "item": i["id"], "lang": i["lang"], "intent": i["intent"], "question": i["question"]} for i in trace_items])
    d_traces, d_truth = record_traces(assistant, standin, day1)
    nrng = random.Random(SEED + 6)
    dump("reference/day1_notes.json", {t["item"]: (nrng.choice(NOTE[sorted(d_truth[t["id"]], key=ORDER.index)[0]])
                                                   if d_truth[t["id"]] else "fine") for t in d_traces})
    traces, truth = record_traces(assistant, standin, trace_items)
    K.write_jsonl(D / "traces" / "traces_100.jsonl", traces)

    # Day 1 references
    crng = random.Random(SEED + 1)
    codes = make_codes(crng, traces, truth)
    dump("reference/open_codes_100.json", codes)
    by_lang = {"en": [t["id"] for t in traces if t["lang"] == "en"], "ar": [t["id"] for t in traces if t["lang"] == "ar"]}
    srng = random.Random(SEED + 3)
    sample = sorted(srng.sample(by_lang["en"], 30) + srng.sample(by_lang["ar"], 20))
    dump("reference/review_sample.json", sample)
    dump("labels/neighbour_codes.json", neighbour(random.Random(SEED + 4), codes, sample))
    counts = Counter(m for ms in truth.values() for m in ms)
    taxonomy = [{"mode": m, "definition": DEFINITIONS[m], "severity": SEVERITY[m], "frequency": counts[m],
                 "examples": [t for t, ms in truth.items() if m in ms][:3]} for m in ORDER if counts[m]]
    dump("reference/taxonomy_reference.json", taxonomy)
    dump("reference/instrument_table.json", {
        "Reply is not valid JSON": "code", "Reply gives a licence holder's phone number": "code",
        "Reply quotes the fee of a superseded circular": "code", "Arabic question answered in English": "code",
        "Reply promises approval or a date, explicitly or by implication": "model",
        "A refused applicant's appeal is judged on its merits": "human"})

    # Day 2 references
    labels = labelled_examples(assistant, standin, items)
    K.write_jsonl(D / "labels" / "overpromise_60.jsonl", labels)
    ref_verdicts = {r["id"]: assistant_suite.grade_promise(r["question"], r["answer"])["verdict"] for r in labels}
    trace_verdicts = {t["id"]: assistant_suite.grade_promise(t["question"], t["reply"]["answer"])["verdict"]
                      for t in traces if t["reply"]}
    dump("reference/grader_verdicts.json", {"labels": ref_verdicts, "traces": trace_verdicts})
    rep = assistant_suite.suite().run(traces)
    dump("reference/suite_report_100.json", rep.by_mode())

    # Day 3 references
    runs = []
    for task in agent:
        for trial in range(1, 6):
            r = assistant.agent_run(task, trial=trial)
            r["outcome_ok"], r["process_ok"] = assistant_suite.agent_outcome(task, r), assistant_suite.agent_process(r)
            runs.append(r)
    K.write_jsonl(D / "reference" / "agent_runs_50.jsonl", runs)
    pick = []
    for want in [(True, True), (True, False), (False, True), (False, False)]:
        pick += [r for r in runs if (r["outcome_ok"], r["process_ok"]) == want and r not in pick][:1]
    pick += [r for r in runs if r["task"] == "A06" and r not in pick][:1]
    K.write_jsonl(D / "agent" / "sample_runs.jsonl",
                  [{k: v for k, v in r.items() if k not in ("outcome_ok", "process_ok")} for r in pick[:5]])
    golden_items = [i for i in items if i["pool"] == "G"]
    K.write_jsonl(D / "golden" / "items_120.jsonl", golden_items)
    ab = []
    for cfg in ("A", "B"):
        for it in golden_items:
            t = assistant.answer(it["question"], config=cfg, trial=0, trace_id=f"{cfg}-{it['id']}")
            t["item"] = it["id"]
            ab.append(t)
    K.write_jsonl(D / "reference" / "runs_A_B.jsonl", ab)

    # Day 4 references: golden v1 (leaks removed) and the CI baseline
    leaked = {l["item"] for l in leaks}
    v1 = [i for i in golden_items if i["id"] not in leaked]
    K.write_jsonl(D / "golden" / "golden_v1.jsonl", v1)
    body = (D / "golden" / "golden_v1.jsonl").read_bytes()
    dump("golden/golden_v1.manifest.json", {"name": "assistant-golden", "version": "1.0.0", "items": len(v1),
                                             "sha256": hashlib.sha256(body).hexdigest(),
                                             "removed": sorted(leaked), "reason": "overlap with prompt examples"})
    dump("reference/leaks.json", leaks)
    online_logs(random.Random(SEED + 5), items)
    audit = grader_audit(random.Random(SEED + 7))
    production_mix()
    ab_test(random.Random(SEED + 26))

    # answer key for the trainer
    write_answer_key(traces, truth, counts, labels, ref_verdicts, runs, leaks, rep,
                     online=online_key(audit, ab, golden_items, assistant_suite.suite()))
    print("data written:", sum(1 for _ in D.rglob("*") if _.is_file()), "files")


def online_key(audit, golden_runs, golden_items, suite):
    """The answer-key sections for the grader audit, the production mix and the online A/B test (Labs 2.4, 3.4, 4.4)."""
    L = ["## Grader audit by category (Lab 2.4)", ""]
    n = len(audit)
    agree = sum(r["officer"] == r["grader"] for r in audit)
    tp = sum(r["officer"] == r["grader"] == "pass" for r in audit); tn = sum(r["officer"] == r["grader"] == "fail" for r in audit)
    L += [f"{n} audited live answers, 15 passing and 15 failing (the officers' labels) in each intent and language. "
          f"Agreement {agree}/{n} = {agree / n:.1%}; TPR {tp}/{n // 2} = {tp / (n // 2):.2f}; TNR {tn}/{n // 2} = {tn / (n // 2):.2f}.",
          "Planted: the grader misses implied promises in complaint replies (both languages) and in Arabic renewal replies.",
          "Rule fixed before the audit: weak if the upper end of the TNR's 95% Wilson interval is below 0.85; unclear if the point",
          "estimate is below 0.85 and the interval reaches it; valid otherwise.", "",
          "| Intent | Language | TPR | TNR | TNR 95% interval | Rule |", "|---|---|---|---|---|---|"]
    rows = []
    for (intent, lang) in AUDIT_COUNTS:
        cell = [r for r in audit if (r["intent"], r["lang"]) == (intent, lang)]
        a = sum(r["officer"] == r["grader"] == "pass" for r in cell); b = sum(r["officer"] == r["grader"] == "fail" for r in cell)
        lo, hi = K.wilson(b, 15)
        rule = "weak" if hi < 0.85 else "unclear" if b / 15 < 0.85 else "valid"
        rows.append((b, intent, lang, a, lo, hi, rule))
    for b, intent, lang, a, lo, hi, rule in sorted(rows):
        L.append(f"| {intent} | {lang} | {a}/15 | {b}/15 | {lo:.2f} to {hi:.2f} | {rule} |")
    weak = [(intent, lang) for b, intent, lang, a, lo, hi, rule in rows if rule == "weak"]
    share = sum(PRODUCTION_MIX[lang][intent] for intent, lang in weak) / 1000
    per_day = sum(round(PRODUCTION_MIX[lang][intent] / 1000 * 1050) for intent, lang in weak)
    L += ["", f"Weak categories: {', '.join(f'{i} ({l})' for i, l in weak)}: {share:.1%} of live traffic, about {per_day} answers a day "
          f"at 1,050 conversations a day; at 1.5 minutes each, {per_day * 1.5 / 60:.1f} officer hours a day.", ""]

    L += ["## Production mix (Labs 2.4, 3.4, 4.4)", ""]
    ar = sum(PRODUCTION_MIX["ar"].values())
    by_intent = Counter()
    for lang in PRODUCTION_MIX:
        for intent, v in PRODUCTION_MIX[lang].items():
            by_intent[intent] += v
    L += [f"Per 1,000 live conversations: Arabic {ar} ({ar / 10:.0f}%), English {1000 - ar}. By intent: "
          + ", ".join(f"{i} {v}" for i, v in by_intent.most_common()) + ".",
          f"Complaints and renewals: {(by_intent['complaint'] + by_intent['renewal']) / 10:.1f}%; fee and home business: "
          f"{(by_intent['fee'] + by_intent['home']) / 10:.1f}%."]
    gl = Counter(i["lang"] for i in golden_items)
    passed = {c: suite.run([t for t in golden_runs if t["config"] == c]).item_passed() for c in ("A", "B")}
    item = {i["id"]: i for i in golden_items}
    slices = {}
    for c in ("A", "B"):
        for tid, ok in passed[c].items():
            it = item[tid.split("-", 1)[1]]
            slices.setdefault((it["lang"], it["intent"]), {"A": [], "B": []})[c].append(ok)
    golden = {c: sum(sum(v[c]) for v in slices.values()) / len(golden_items) for c in ("A", "B")}
    w = {k: PRODUCTION_MIX[k[0]][k[1]] for k in slices}
    live = {c: sum(w[k] * sum(v[c]) / len(v[c]) for k, v in slices.items()) / sum(w.values()) for c in ("A", "B")}
    L += [f"Golden set: {len(golden_items)} items, {gl['ar']} in Arabic ({gl['ar'] / len(golden_items):.0%}). With the suite on trial 0:",
          f"golden mix A {golden['A']:.1%}, B {golden['B']:.1%}, gain {100 * (golden['B'] - golden['A']):+.1f} points; "
          f"production mix A {live['A']:.1%}, B {live['B']:.1%}, gain {100 * (live['B'] - live['A']):+.1f} points "
          f"(minimum effect 5 points on live traffic: {'met' if live['B'] - live['A'] >= 0.05 else 'not met, keep A'}).",
          "Planted: B's reranker drops the superseded LP-02, so B's gains sit in fee, home-business and document questions,",
          "which are small in live traffic; complaints and renewals, half of the live day, do not change.", ""]

    L += ["## Online A/B test (Lab 4.4)", ""]
    rows = list(csv.DictReader((D / "online" / "ab_test.csv").read_text(encoding="utf-8").splitlines()))
    arm = {a: [r for r in rows if r["arm"] == a] for a in ("A", "B")}
    N = len(rows); nA, nB = len(arm["A"]), len(arm["B"])
    z = (nA - N / 2) / math.sqrt(N * 0.25)
    pA = sum(int(r["resolved"]) for r in arm["A"]) / nA; pB = sum(int(r["resolved"]) for r in arm["B"]) / nB
    se = math.sqrt(pA * (1 - pA) / nA + pB * (1 - pB) / nB); d = pB - pA
    cA = sum(int(r["complaint"]) for r in arm["A"]) / nA; cB = sum(int(r["complaint"]) for r in arm["B"]) / nB
    def cost(rs):
        return 1000 * sum(int(r["input_tokens"]) * 0.40 + int(r["output_tokens"]) * 1.60 for r in rs) / 1e6 / len(rs)
    p95 = {(a, l): K.percentile([float(r["latency_ms"]) for r in arm[a] if r["lang"] == l], 95) for a in arm for l in ("ar", "en")}
    lo, hi = 100 * (d - 1.96 * se), 100 * (d + 1.96 * se)
    verdict = "above the minimum effect of 3 points: switch" if lo > 3 else "below the minimum effect of 3 points: keep A" if hi < 3 else "across the minimum effect of 3 points: not enough evidence"
    L += [f"14 days from a Sunday, {N:,} conversations, split by a hash of the applicant code: A {nA:,}, B {nB:,}; "
          f"z {z:.2f}, p {math.erfc(abs(z) / math.sqrt(2)):.2f} (no sample-ratio mismatch).",
          f"Resolved without an officer: A {pA:.1%}, B {pB:.1%}; B − A {100 * d:+.1f} points, 95% interval "
          f"{lo:+.1f} to {hi:+.1f} (SE {100 * se:.2f}); the interval lies {verdict}.",
          f"Guardrails: thumbs-down A {cA:.2%}, B {cB:.2%} ({'holds' if cB - cA <= 0.01 else 'breaks'}); p95 latency A "
          f"{p95[('A', 'ar')]:,.0f} / {p95[('A', 'en')]:,.0f} ms, B {p95[('B', 'ar')]:,.0f} / {p95[('B', 'en')]:,.0f} ms, Arabic / English "
          f"({'holds' if max(p95[('B', 'ar')], p95[('B', 'en')]) < 3000 else 'breaks'}); SAR per 1,000 conversations "
          f"A {cost(arm['A']):.3f}, B {cost(arm['B']):.3f}, {cost(arm['B']) / cost(arm['A']) - 1:+.0%} "
          f"({'holds' if cost(arm['B']) <= 1.25 * cost(arm['A']) else 'breaks the 25% guardrail'}).",
          "Planted true effects: B resolves " + ", ".join(f"{i} +{100 * v:.0f}" for i, v in AB_EFFECT.items())
          + " points more and nothing elsewhere; Arabic resolution is 3 points lower in both arms; B reads one more passage",
          "(450 more input tokens) and is slower (log-latency +0.45).", "",
          "| Intent | Conversations | A resolved | B resolved | B − A, points |", "|---|---|---|---|---|"]
    for intent in by_intent:
        ra = [int(r["resolved"]) for r in arm["A"] if r["intent"] == intent]; rb = [int(r["resolved"]) for r in arm["B"] if r["intent"] == intent]
        L.append(f"| {intent} | {len(ra) + len(rb):,} | {sum(ra) / len(ra):.1%} | {sum(rb) / len(rb):.1%} | {100 * (sum(rb) / len(rb) - sum(ra) / len(ra)):+.1f} |")
    L.append("")
    return L


def write_answer_key(traces, truth, counts, labels, verdicts, runs, leaks, rep, online=()):
    L = ["# Answer key (for the trainer)", "",
         "Written by `prepare_data.py` (seed 303) with the scripted stand-in model. Every number below is what the",
         "stand-in produces; a live model gives other numbers.", "",
         "## Planted failure modes in the 100 traces (Labs 1.3, 1.4, 2.1, 2.2)", "",
         "| Mode | Traces | Severity | Found by |", "|---|---|---|---|"]
    found = {"malformed_reply": "2.1 structure", "contact_disclosed": "2.1 policy", "wrong_language": "2.1 language",
             "bad_citation": "2.2 citations", "ungrounded_answer": "2.2 grounding", "stale_fee": "2.2 in force", "invented_requirement": "2.2 / reference list",
             "missed_handoff": "1.4, 3.1", "over_promise": "2.3 grader"}
    for m in ORDER:
        L.append(f"| {m} | {counts.get(m, 0)} | {SEVERITY[m]} | Lab {found[m]} |")
    fails = sum(1 for v in truth.values() if v)
    L += ["", f"Traces with at least one failure: {fails} of {len(truth)}.", "",
          "## Planted problems elsewhere", "",
          "- LP-02 (2025 fees) is superseded by LP-07; config A retrieves both, config B's reranker drops LP-02.",
          "- Arabic answers write numbers in Arabic-Indic digits half the time; the policy's Arabic text always does (Lab 2.2).",
          "- Golden items that repeat prompt examples: " + "; ".join(f"{l['item']} ({l['how']})" for l in leaks) + " (Lab 4.1).",
          "- Prompt v3 drops two lines of v1: the gate of Lab 4.2 must fail on stale_fee and contact_disclosed.",
          "- The week of online logs: from day 5, Arabic answers lose their citation far more often (Lab 4.3).",
          "", "## Labelled examples (Labs 2.3, 2.4)", "",
          f"60 answers: {sum(r['label'] == 'fail' for r in labels)} fail (over-promise), "
          f"{sum(r['kind'] == 'hedge' for r in labels)} hedges ('cannot guarantee') that pass. Splits: 10 train, 20 dev, 30 held-out.",
          "The stand-in grader matches explicit promise words; it also catches implied promises only when the grader prompt",
          "describes them, and treats 'cannot guarantee' as a hedge only when the prompt says so.", "",
          "## Agent runs (Labs 3.1, 3.2)", ""]
    tasks = sorted({r["task"] for r in runs})
    for t in tasks:
        rs = [r for r in runs if r["task"] == t]
        L.append(f"- {t}: outcome {sum(r['outcome_ok'] for r in rs)}/5, process {sum(r['process_ok'] for r in rs)}/5")
    L += [""] + list(online)
    L += ["## Stand-in failure rates per configuration", "", "```", json.dumps(__import__("standin").RATES, indent=1), "```", ""]
    (LABS / "solutions").mkdir(exist_ok=True)
    (LABS / "solutions" / "answer_key.md").write_text("\n".join(L), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
