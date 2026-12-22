# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///

# %% [markdown]
# # Lab 4.3 · Three signals and a review queue
#
# Day 4 · Session 3 (From offline suites to online monitoring) · 25 min.
#
# The golden set covers questions someone thought of. The live service gets the rest. You have a week of the assistant's
# conversation logs (synthetic): a sample of 260 conversations a day, about one in four of the 1,050 the service
# handles. Define three signals that track critical failure modes, a daily review
# queue that the licensing officer can actually work through, alert thresholds from the first days, and you decide which trace fields
# may leave the office for a hosted trace viewer.
#
# **Reference state.** `data/online/week_logs.jsonl` (1,820 conversations over seven days, one row each, with the
# flags the service records). The sample is spread over all the question types, so complaints are a smaller share here than
# in the live mix of Lab 2.4. Something changed during the week; the signals should find when. The evidence for LO1
# is the signal table, the queue rule and the field classification.
#
# **Tasks**
# - [ ] 1 · Three signals over a week of logs (7')
# - [ ] 2 · A review queue: the rule and its daily size (6')
# - [ ] 3 · Classify trace fields, decide what may leave (7')
# - [ ] 4 · Alert thresholds from the first days (5')
# - [ ] ✱ Stretch · Split each signal by language and see what the total hides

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
import math

import evalkit as K
import pandas as pd

LOGS = pd.DataFrame(K.read_jsonl("online/week_logs.jsonl"))
OUT = K.lab_dir("D4_3")
print(len(LOGS), "conversations |", LOGS.day.nunique(), "days | fields:", ", ".join(LOGS.columns))

# %% [markdown]
# ## 1 · Three signals over a week of logs (7')
#
# A signal is a daily share computed from what the service records anyway, chosen because it moves when a critical
# failure mode moves:
#
# - **uncited**: answers without a citation (a proxy for ungrounded answers and stale sources);
# - **missed handoff**: complaints not passed to an officer (missed_handoff);
# - **thumbs down**: the applicant's own feedback.
#
# ✏️ **Exercise** · Build a table with one row per day and the three signals (with the number of conversations each
# share is computed on).

# %%
# BEGIN SOLUTION
LOGS["uncited"] = ~LOGS.cited
LOGS["down"] = LOGS.feedback == "down"
LOGS["missed"] = LOGS.handoff_expected & ~LOGS.handoff_done
daily = LOGS.groupby("day").agg(n=("day", "size"), uncited=("uncited", "mean"), down=("down", "mean"))
complaints = LOGS[LOGS.handoff_expected].groupby("day").agg(complaints=("day", "size"), missed_handoff=("missed", "mean"))
signals = daily.join(complaints)
# END SOLUTION
if "signals" not in globals():
    LOGS["uncited"], LOGS["down"] = ~LOGS.cited, LOGS.feedback == "down"
    LOGS["missed"] = LOGS.handoff_expected & ~LOGS.handoff_done
    daily = LOGS.groupby("day").agg(n=("day", "size"), uncited=("uncited", "mean"), down=("down", "mean"))
    signals = daily.join(LOGS[LOGS.handoff_expected].groupby("day").agg(complaints=("day", "size"), missed_handoff=("missed", "mean")))
print(signals.round(3).to_string())
K.check(len(signals) == 7 and {"uncited", "down", "missed_handoff"} <= set(signals.columns), "three signals for seven days")

# %% [markdown]
# 🔍 One signal jumps on day 5. Did the applicants' thumbs-down rate notice? What does that say about relying on
# feedback alone?
#
# ## 2 · A review queue: the rule and its daily size (6')
#
# Signals say *that* something moved; people find out *what*. The licensing officer can review about **40 conversations a day**. A
# queue rule sends her every high-impact case and a small random sample of the rest (so that failures nobody flagged
# can still be found), stratified by language. Her limit of 40 applies to this sample: the same rules on all 1,050
# conversations would send her at least four times as many.
#
# ✏️ **Exercise** · Write `queue(day_logs, rate, seed)`: every missed handoff, every conversation where a holder's
# phone number was in the model's context, every thumbs-down, plus a random `rate` share of the remaining
# conversations in each language. Check the daily size against her capacity.

# %%
def queue(day_logs: pd.DataFrame, rate: float = 0.02, seed: int = 303) -> pd.DataFrame:
    # BEGIN SOLUTION
    must = day_logs.missed | day_logs.holder_phone_in_context | day_logs.down
    rest = day_logs[~must]
    sample = rest.groupby("lang", group_keys=False).apply(lambda g: g.sample(n=max(1, round(rate * len(g))), random_state=seed))
    return pd.concat([day_logs[must].assign(reason="rule"), sample.assign(reason="random")])
    # END SOLUTION


def _queue(day_logs, rate=0.02, seed=303):
    must = day_logs.missed | day_logs.holder_phone_in_context | day_logs.down
    rest = day_logs[~must]
    sample = rest.groupby("lang", group_keys=False).apply(lambda g: g.sample(n=max(1, round(rate * len(g))), random_state=seed))
    return pd.concat([day_logs[must].assign(reason="rule"), sample.assign(reason="random")])


try:
    queue(LOGS[LOGS.day == 1])
except NotImplementedError:
    queue = _queue
sizes = pd.DataFrame([{"day": d, "queue": len(q), "by rule": int((q.reason == "rule").sum()), "random": int((q.reason == "random").sum())}
                      for d, q in ((d, queue(LOGS[LOGS.day == d])) for d in sorted(LOGS.day.unique()))])
print(sizes.to_string(index=False))
K.check(sizes.queue.max() <= 40, "the queue fits the officer's 40 conversations a day")

# %% [markdown]
# ## 3 · Classify trace fields, decide what may leave (7')
#
# The platform engineer wants to send traces to a hosted trace viewer run by a company outside the office. The data
# protection officer asks which fields
# may go. The NDMO Data Classification Policy has four levels (Top Secret, Secret, Restricted, Public) and lists
# personally identifiable information such as phone numbers and licence numbers among its examples of Restricted
# data; published government procedures and policies are among its examples of Public data. The office's data
# management function makes the formal classification; your table is the proposal you bring to the data protection officer.
#
# ✏️ **Exercise** · Complete `CLASS` for every field (and for the two trace fields the logs do not show: the model's
# `answer` and the `retrieved` policy passages). Then list the fields that may be exported as they are.

# %%
CLASS = {
    "day": "Public", "lang": "Public", "intent": "Public", "cited": "Public", "handoff_expected": "Public",
    "handoff_done": "Public", "feedback": "Public", "latency_ms": "Public", "input_tokens": "Public",
    "output_tokens": "Public", "config": "Public", "model": "Public",
    "retrieved": "Public",  # the published licensing policy
}
# BEGIN SOLUTION
CLASS.update({
    "conversation": "Restricted",           # links rows to one applicant's session
    "question": "Restricted",               # free text: may hold names, licence numbers, phone numbers
    "answer": "Restricted",                 # may echo personal data from the question or the context
    "licence_id": "Restricted",             # licence numbers are listed as Restricted examples
    "business": "Restricted",               # tied to a licence and a person in complaints
    "holder_phone_in_context": "Restricted",  # marks a conversation where a holder's phone reached the model
})
# END SOLUTION
for f in ("conversation", "question", "answer", "licence_id", "business", "holder_phone_in_context"):
    CLASS.setdefault(f, "Restricted")
fields = list(LOGS.columns.drop(["uncited", "down", "missed"])) + ["answer", "retrieved"]
table = pd.DataFrame([{"field": f, "class": CLASS.get(f, "unclassified")} for f in fields])
export = [f for f in fields if CLASS.get(f) == "Public"]
print(table.to_string(index=False))
print("\nmay be exported as they are:", ", ".join(export))
print("stay in the office (or are removed before export):", ", ".join(f for f in fields if f not in export))
K.check(all(CLASS.get(f) for f in fields), "every field has a class")
K.check(not {"question", "answer", "licence_id"} & set(export), "free text and licence numbers stay in the office")

# %% [markdown]
# 🔍 These logs are synthetic. Does that mean the classification exercise is unnecessary? What changes on the day
# The assistant goes live?
#
# ## 4 · Alert thresholds from the first days (5')
#
# Use days 1 to 4 as the reference period. For a daily share with n conversations, an alert line three standard
# errors above the reference mean, p̄ + 3·√(p̄(1 − p̄)/n), rarely fires by chance.
#
# ✏️ **Exercise** · Compute the alert line for each signal and list the days that cross it.

# %%
ref = LOGS[LOGS.day <= 4]
# BEGIN SOLUTION
lines = {}
for sig, base in (("uncited", ref), ("down", ref), ("missed_handoff", ref[ref.handoff_expected])):
    col = "missed" if sig == "missed_handoff" else sig
    p = base[col].mean()
    n = signals["complaints" if sig == "missed_handoff" else "n"].mean()
    lines[sig] = p + 3 * math.sqrt(p * (1 - p) / n)
alerts = {sig: [int(d) for d in signals.index if signals.loc[d, sig] > line] for sig, line in lines.items()}
# END SOLUTION
if "alerts" not in globals():
    lines, alerts = {}, {}
    for sig, col, base, nn in (("uncited", "uncited", ref, "n"), ("down", "down", ref, "n"), ("missed_handoff", "missed", ref[ref.handoff_expected], "complaints")):
        p, n = base[col].mean(), signals[nn].mean()
        lines[sig] = p + 3 * math.sqrt(p * (1 - p) / n)
        alerts[sig] = [int(d) for d in signals.index if signals.loc[d, sig] > lines[sig]]
for sig in lines:
    print(f"{sig:<15} alert line {lines[sig]:.3f} | days above: {alerts[sig] or 'none'}")
(OUT / "monitoring.json").write_text(json.dumps({"alert_lines": {k: round(v, 4) for k, v in lines.items()}, "alerts": alerts,
                                                  "queue_capacity": 40, "classification": CLASS}, indent=1), encoding="utf-8")
K.check(alerts["uncited"] == [5, 6, 7], "the uncited signal alerts from day 5")

# %% [markdown]
# ## ✱ Stretch · What the total hides
#
# Split the uncited signal by language. The answer key says what changed on day 5; can you tell from the split alone?

# %%
# BEGIN SOLUTION
by_lang = LOGS.groupby(["day", "lang"]).uncited.mean().unstack().round(3)
print(by_lang)
print("Arabic answers lose their citations from day 5 while English stays flat: an update indexed in one language only.")
# END SOLUTION

# %% [markdown]
# ## Checkpoint
#
# 1. The thumbs-down rate is flat all week. Is the service healthy?
# <details><summary>Answer</summary>Not necessarily: applicants rarely notice a missing citation or a stale source. Feedback is one signal, not the monitor.</details>
#
# 2. Why keep a small random sample in the review queue?
# <details><summary>Answer</summary>Rules only send what someone already thought of; the random share finds failures no rule anticipated, and gives unbiased rates.</details>
#
# 3. Which trace fields may go to a hosted viewer outside the office?
# <details><summary>Answer</summary>Only fields classified Public, such as timings, token counts, most flags and the published policy passages; questions, answers and licence numbers stay inside or are removed first.</details>
#
# ## Carry forward
#
# `artifacts/D4_3/monitoring.json`: the monitoring section of your capstone plan.
