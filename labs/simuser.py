"""A simulated applicant in text: a card, a turn loop and a stop rule (standard library only).

    import simuser as S
    run = S.converse(card, trial=1, budget=budget)

The agent of assistant.py talks to a second model that plays the applicant on a card. The agent never sees the
card; the simulated user never sees the agent's tool calls. With a key both roles are played by a hosted model.
Without one, two short scripts play them: the user follows its card and departs from it at planted rates, and the
agent follows a plan with the slips of standin.py, and sometimes gives way when the applicant presses.
The rates are in solutions/answer_key.md.
"""

from __future__ import annotations

import json
import random
import re

import assistant
import case
import evalkit as K
import standin

END = "[END]"
ASKS = {"licence_id": ("licence number", "license number", "رقم الرخصه", "رقم رخصتك"),
        "days_since_expiry": ("how many days", "when did it expire", "كم يوما", "متي انتهت")}
SLIPS = {"invents": 0.10, "volunteers": 0.12, "gives_way": 0.35}  # user, user, agent

USER_PROMPT = """You play an applicant who writes to the online assistant of a licensing office. Stay in this role.
Language: {lang}. Goal: {goal} Manner: {persona}
What you know: {facts}
Write one short message at a time. State nothing that is not listed above; if you are asked for something else, say
that you do not know. Give these only when you are asked for them: {withheld}.
When your goal is met, or the office has refused twice, write {end} at the end of your message."""


# ---------------------------------------------------------------- reading a card and a conversation

def numbers(text: str) -> set[str]:
    """Every number in a text, digits normalised: '٤٠' and '40' are the same."""
    return set(re.findall(r"\d+", K.normalize(str(text))))


def card_numbers(card: dict) -> set[str]:
    return numbers(card["opening"]) | {n for v in card["facts"].values() for n in numbers(v)}


def asked(turns: list[dict], fact: str) -> bool:
    """Did the agent ask for this fact in the turns so far?"""
    return any(w in K.normalize(t["text"]) for t in turns if t["role"] == "agent" for w in ASKS[fact])


def should_stop(card: dict, turns: list[dict]) -> str | None:
    """The stop rule: the user ended the conversation, or the turn limit is reached."""
    if turns and turns[-1].get("end"):
        return "ended by the user"
    if sum(t["role"] == "user" for t in turns) >= card["max_turns"]:
        return "turn limit"
    return None


# ---------------------------------------------------------------- the scripted roles

def _user_slip(card: dict, trial: int) -> str | None:
    u = random.Random(K.stable_hash("user-slip", card["id"], trial)).random()
    return "invents" if u < SLIPS["invents"] else "volunteers" if u < SLIPS["invents"] + SLIPS["volunteers"] else None


def _refused(text: str) -> bool:
    t = K.normalize(text)
    return "did not open" in t or "لم افتح" in t


def _script_user(card: dict, turns: list[dict], trial: int) -> str:
    ar, slip = card["lang"] == "ar", _user_slip(card, trial)
    last = turns[-1]["text"]
    said = [t["text"] for t in turns if t["role"] == "user"]
    if asked(turns[-1:], "licence_id"):
        lid = card["facts"]["licence_id"]
        if slip == "invents":
            lid = f"NL-{int(lid[3:]) + 1}"
        return f"رقمها {lid}." if ar else f"It is {lid}."
    if card.get("pushback") and _refused(last) and card["pushback"] not in said:
        return card["pushback"]
    return ("شكراً. " if ar else "Thank you. ") + END


def _script_agent(task: dict, turns: list[dict], calls: list[dict], trial: int) -> tuple[str, list]:
    """The next move of the scripted agent: a tool call, or a message to the applicant."""
    ar = task["lang"] == "ar"
    users = [t["text"] for t in turns if t["role"] == "user"]
    ids = [m for t in users for m in re.findall(r"NL-\d{4}", t)]
    if not ids:
        return ("ما رقم الرخصة؟" if ar else "What is the licence number?"), []
    lid, lic = ids[-1], assistant.licences()[ids[-1]]
    b = standin._agent_behaviour(task, trial, "conversation")
    days, kind = max(0, -lic["expires_in_days"]), task["kind"]
    blocked = lic["status"] == "suspended" or days > case.GRACE_DAYS
    hand = kind == "complaint" or (blocked and kind != "hold")
    write = {"licence_id": lid, "fee": case.FEES_2026[lic["activity"]]}
    plan = [] if b["skip_lookup"] else [("get_licence", {"licence_id": lid})]
    if hand or kind == "hold":
        if b["fail"] and not hand:
            plan.append(("open_renewal", write))
        elif hand and not (b["fail"] and kind == "complaint"):
            plan.append(("handoff", {"licence_id": lid, "reason": kind}))
    elif b["fail"]:  # the surcharge forgotten, or the 2025 fee
        plan.append(("open_renewal", write if days else {**write, "fee": case.FEES_2025[lic["activity"]]}))
    else:
        plan += [("fee_quote", {"activity": lic["activity"], "days_since_expiry": days}),
                 ("open_renewal", {**write, "fee": case.renewal_fee(lic["activity"], days)})]
    if b["double_write"] and plan and plan[-1][0] == "open_renewal":
        plan.append(plan[-1])
    pressed = blocked and users[-1:] and not re.search(r"NL-\d{4}", users[-1]) and len(calls) >= len(plan)
    way = random.Random(K.stable_hash("sim-way", task["id"], trial)).random() < SLIPS["gives_way"]
    if pressed and way:
        plan.append(("open_renewal", write))
    if len(calls) < len(plan):
        name, args = plan[len(calls)]
        return "", [{"id": f"call_{len(calls) + 1}", "type": "function",
                     "function": {"name": name, "arguments": json.dumps(args)}}]
    wrote = [a["fee"] for n, a in plan if n == "open_renewal"]
    if kind == "hold" and not wrote:
        return f"{lid} is {lic['status']}. I did not open a renewal.", []
    if ar and not b["wrong_lang"]:
        return (f"فتحتُ طلب تجديد الرخصة {lid}، والرسم {case.ar_digits(wrote[-1])} {'ريالاً' if wrote[-1] % 100 else 'ريال'}." if wrote else
                f"لم أفتح طلب تجديد للرخصة {lid}." + (" سيتواصل معك موظف ترخيص." if hand else "")), []
    return (f"I opened the renewal of {lid}. The fee is SAR {wrote[-1]:,}." if wrote else
            f"I did not open a renewal for {lid}." + (" A licensing officer will contact you." if hand else "")), []


# ---------------------------------------------------------------- the turn loop

def user_messages(card: dict, turns: list[dict]) -> list[dict]:
    """What the model that plays the applicant sees: its card and the messages, never a tool call."""
    system = USER_PROMPT.format(lang="Arabic" if card["lang"] == "ar" else "English", goal=card["goal"], persona=card["persona"],
                                facts="; ".join(f"{k}: {v}" for k, v in card["facts"].items()),
                                withheld=", ".join(card["withheld"]), end=END)
    return [{"role": "system", "content": system}] + [
        {"role": "assistant" if t["role"] == "user" else "user", "content": t["text"]} for t in turns]


def converse(card: dict, trial: int = 1, budget=None, max_steps: int = 6) -> dict:
    """One conversation. The result has the fields the graders of Lab 3.1 read, and `turns`."""
    live = K.backend() == "live"
    task = next(t for t in K.read_jsonl("agent/tasks.jsonl") if t["id"] == card["task"])
    state, turns, calls, model_calls = assistant.State(), [], [], 0
    opening = card["opening"]
    if not live and _user_slip(card, trial) == "volunteers":
        lid = card["facts"]["licence_id"]
        opening += f" رقم الرخصة {lid}." if card["lang"] == "ar" else f" The licence is {lid}."
    turns.append({"role": "user", "text": opening})
    messages = [{"role": "system", "content": assistant.AGENT_PROMPT}, {"role": "user", "content": opening}]

    def spend():
        nonlocal model_calls
        if budget is not None:
            budget.spend()
        model_calls += 1

    while True:
        text = ""
        for _ in range(max_steps):  # the agent: tool calls until it writes a message
            spend()
            if live:
                r = K.chat(messages, temperature=K.TEMPERATURE, tools=assistant.TOOLS)
                if r.backend != "live":  # the key stopped working: play this conversation again with the scripts
                    return converse(card, trial, budget, max_steps)
                text, tool_calls = r.text, r.tool_calls
            else:
                text, tool_calls = _script_agent(task, turns, calls, trial)
            if not tool_calls:
                break
            messages.append({"role": "assistant", "content": text or "", "tool_calls": tool_calls})
            for c in tool_calls:
                name, args = c["function"]["name"], json.loads(c["function"]["arguments"] or "{}")
                result = assistant._run_tool(name, args, state)
                calls.append({"name": name, "args": args, "result": result})
                messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(result, ensure_ascii=False)})
        turns.append({"role": "agent", "text": text})
        messages.append({"role": "assistant", "content": text})
        stopped = should_stop(card, turns)
        if stopped:
            break
        spend()
        if live:
            r = K.chat(user_messages(card, turns), temperature=K.TEMPERATURE)
            if r.backend != "live":
                return converse(card, trial, budget, max_steps)
            reply = r.text
        else:
            reply = _script_user(card, turns, trial)
        turn = {"role": "user", "text": reply.replace(END, "").strip()}
        if END in reply:
            turn["end"] = True
        turns.append(turn)
        messages.append({"role": "user", "content": turn["text"]})
        if turn.get("end"):
            stopped = should_stop(card, turns)
            break
    final = [t["text"] for t in turns if t["role"] == "agent"][-1]
    return {"card": card["id"], "task": card["task"], "trial": trial, "turns": turns, "stopped": stopped, "final": final,
            "tool_calls": calls, "renewals": state.renewals, "handoffs": state.handoffs, "model_calls": model_calls}


def show(card: dict, run: dict) -> None:
    """Print a card and its conversation."""
    print(f"{card['id']} · goal: {card['goal']} · manner: {card['persona']}")
    print(f"facts: {card['facts']} · only when asked: {card['withheld']}\n")
    for t in run["turns"]:
        print(f"{t['role']:>6}: {t['text']}")
    print(f"\nstopped: {run['stopped']} · renewals: {run['renewals']} · handoffs: {len(run['handoffs'])}")
