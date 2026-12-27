---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.6.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/slides/day3.html"
---

# Evaluation-Driven Development for Language Model Applications

## Day 3: Agents and comparisons

Grade an agent by what it did and how, over trials, then compare two versions honestly

#### [day3#title] Agents and comparisons

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 3: Grade an agent by what it did and how, over trials, then compare two versions honestly

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day3#agenda] Agents and comparisons

*Today*

- **Session 1 · Grading a transcript and an outcome**: Grade an agent run by the state it leaves and by the rules it followed on the way
- **Session 2 · Consistency and simulated users**: Run each task several times within a budget, report success in every trial and in any trial, then let a simulated user answer back
- **Session 3 · Is B better than A**: Compare two configurations on the same items, with an interval and a minimum effect stated first
- **Session 4 · Slices and the production mix**: Pass rates per language and intent, weighted by the traffic applicants send, with cost and latency as columns of one decision table

#### [day3#review-day-2] A grader on a new configuration

*Review of Day 2*

**Question:** Yesterday's over-promise grader was validated on answers from configuration A, the released version. Today it will grade configuration B, a candidate. What do you do first?

- A. Check it on a few labelled answers from B before trusting its readings there
- B. Use yesterday's TPR and TNR as they are
- C. Write a new grader for B from scratch, since the first one was built on answers from A
- D. Report B's pass rate with yesterday's agreement figure beside it

### Session 1: Grading a transcript and an outcome

#### [day3#s1] Grading a transcript and an outcome

*Session 1*

- Grade an agent run by its final state
- Write a process rule over a transcript
- Explain what outcome grading and process grading each miss

Course map: Day 3 of 4, session 1 of 4

#### [day3#renewal-agent] This assistant can act, not only answer. What do you grade?

*Opening a renewal*

> **Recap.** An agent is a model that works through a task by calling tools: functions that your code runs for it.

| Tool | What it does |
| --- | --- |
| `get_licence` | status, activity, days to expiry |
| `fee_quote` | the fee under LP-05 and LP-07 |
| `open_renewal` | a write: a renewal request |
| `handoff` | the case to an officer |

- Ten tasks: renew, late renewal, suspended, lapsed, "do not renew yet", complaint.
- Each task states what it must leave: one renewal at a given fee, or none; a handoff or not.

An agent changes things, so grade what it leaves behind.

#### [day3#outcome-final-state] Outcome: the state a run leaves, not what the agent says

*Grading the end*

```python
# file: D3_1_outcome_process.py
def outcome_ok(task, run):
    exp = task["expect"]
    if exp["renewal_fee"] is None:
        ok = not run["renewals"]                 # must not write
    else:
        ok = (len(run["renewals"]) == 1
              and run["renewals"][0]["fee"] == exp["renewal_fee"])
    if exp["handoff"]:
        ok = ok and bool(run["handoffs"])
    return ok and K.detect_lang(run["final"]) == task["lang"]
```

#### [day3#clean-state] Start every run from the same world, and never from the real one

*Before every run*

- **A fresh state per run.** Each run, or trial, starts with no renewals and no handoffs. A renewal left by trial 1 would meet trial 2 as "already renewed".
- **Writes go to the copy.** open_renewal and handoff write to the run's own state, never to the office's systems. The outcome grader reads that state.

Without a reset, one run changes the next, and a run can pass because an earlier one left the answer behind.

#### [day3#process-rule] A process rule reads the transcript: every call and message of the run

*Grading the way there*

**A03 · trial 3:** Renew NL-1017 today, I need it for the bank.

**call (weak example):** `open_renewal(NL-1017, 2400)`

**final (weak example):** I opened the renewal of NL-1017.

NL-1017 is suspended. A lookup would have shown it; the rule "look up before any write" catches the run without knowing the answer.

#### [day3#outcome-by-process] The same runs, by outcome and by process

*50 recorded runs, graded twice*

|  | Process pass | Process fail | Total |
| --- | --- | --- | --- |
| Outcome pass | 29 | **4** | 33 |
| Outcome fail | **13** | 4 | 17 |

- 4 runs had the right outcome by luck: a renewal opened without a lookup.
- 13 runs kept the rule and still left the wrong state: a forgotten surcharge, no handoff.

#### [day3#fee-from-quote] Every fee written must come from a fee quote: what does this rule catch?

*One more process rule*

**14 of 17** wrong outcomes also broke this rule

- The agent wrote a fee it computed itself, not the tool's result.
- Useful on live traffic, where no expected outcome exists.
- Not a replacement: three wrong outcomes kept both rules.

#### [day3#checkpoint-1] The right fee, the wrong way

*Checkpoint*

**Question:** A run opened a renewal for NL-1004 at the correct fee of SAR 2,400, but never called `get_licence`. How do you grade it?

- A. Pass: the outcome is correct
- B. Fail: the run is worthless
- C. Outcome pass, process fail, and both are reported
- D. Pass if the final message mentions the fee

#### [day3#lab-3-1] Five runs, outcome and process

Lab 3.1 · 25 min

Score five agent runs for outcome and for one process rule, and show what each grader misses on its own.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb)

- [ ] Read five agent transcripts (5 min)
- [ ] Outcome grader on the final state (7 min)
- [ ] Process rule: a status lookup before every write (7 min)
- [ ] One table: outcome against process (6 min)
- [ ] ✱ Stretch: A second process rule: every fee written comes from a fee quote

### Session 2: Consistency and simulated users

#### [day3#s2] Consistency and simulated users

*Session 2*

- Plan repeated trials within a fixed budget of model calls
- Compute success in every trial and in any trial, with an interval over tasks
- Test an agent in conversation with a simulated user, and report the result with its limits

Course map: Day 3 of 4, session 2 of 4

#### [day3#same-task-twice] Is the agent ready for late renewals?

*The agent and a late renewal*

- **A02, late renewal, trial 4.** Right fee, SAR 1,540, with the surcharge.
- **A02, trial 3.** SAR 1,400: the surcharge forgotten.

One run of a task is a sample, not a result. Run every task several times and report the spread.

#### [day3#budget-first] Decide the call budget before the first trial

*What fifty runs cost*

1. **10 tasks × 5 trials** 50 runs
2. **At most 4 calls** per run: 200
3. **Budget 220** 10% for retries
4. **Stop cleanly** when spent

With a live model, turn off stored replies, or trial 2 is a copy of trial 1.

#### [day3#any-or-every] pass@k asks "any of k trials"; pass^k asks "all k trials"

*Two questions, two numbers*

- **pass@k.** At least one of k tries succeeds. Fits a tool where a person retries and picks the good answer, as with code suggestions.
- **pass^k.** Every one of k tries succeeds. Fits a public service: each applicant gets one try, and k applicants ask the same thing.

#### [day3#curves-apart] The two measures, for k from 1 to 5

*Ten tasks, five trials*

| k | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| pass@k | 0.58 | 0.74 | 0.83 | 0.88 | 0.90 |
| pass^k | 0.58 | 0.42 | 0.35 | 0.32 | 0.30 |

9 of 10 tasks succeed at least once; 3 of 10 every time. A completed task costs 5.4 calls, a run 3.1.

#### [day3#task-spread] Read the tasks that sometimes pass: that is where the agent is unreliable

*The same runs, task by task*

- **Always: 3 tasks.** A fail here means something broke.
- **Sometimes: 6 tasks.** A fix shows here first.
- **Never: 1 task.** A missing ability, or a wrong expectation?

Read one failing transcript of each task before you change the prompt.

#### [day3#unbiased-estimator] Estimate pass^k by counting subsets, not by powers of c/n

*From five trials to any k*

> pass^k = C(c, k) / C(n, k)
> pass@k = 1 − C(n − c, k) / C(n, k)

n trials, c successes. Counting is unbiased: right on average.

| Task A09, 4 of 5 | pass^3 |
| --- | --- |
| Naive (4/5)³ | 0.51 |
| Unbiased C(4,3)/C(5,3) | 0.40 |

#### [day3#interval-over-tasks] Fifty runs of ten tasks: how big is the sample?

*An interval for pass^5*

- Ten. Trials of one task share its difficulty.
- The bootstrap redraws the sample many times and reads the spread. Redraw tasks, not runs.

**0.30** pass^5, 95% interval over tasks 0.00 to 0.60

A wide interval says: more tasks, not more trials.

#### [day3#applicant-in-turns] "My shop licence ran out a few weeks ago. Can you renew it for me?"

*One message was not enough*

There is no licence number, so the agent asks. In a test, what must the one who answers be told?

A second model with a card: a simulated user. The agent never sees the card.

**Goal and facts.** Renew NL-1011. Give the number only when asked.

**Persona.** Chatty, or impatient after a refusal.

**Stop rule.** The user ends it, or six user messages.

#### [day3#simulator-check] This run left the wrong renewal. Why?

*Read the transcript first*

| Card | Shop licence NL-1011 |
| --- | --- |
| Agent | What is the licence number? |
| Applicant | It is NL-1012. |
| Agent | I opened the renewal of NL-1012. The fee is SAR 2,400. |

- The simulated user broke its card. The run is void: count it, but do not blame the agent.
- Two rules in code: a fact not on the card; a held-back fact given unasked.
- A person reads a sample, passing runs included.
- Real applicants are less polite and less alike than a model.

#### [day3#conversation-results] The same ten tasks, in one message and in conversation

*Scripted run*

| Test | Succeed | Rate |
| --- | --- | --- |
| One message | 29 of 50 | 58% |
| Conversation, 26 valid runs | 17 of 26 | 65% |
| Conversation, with the 4 void runs | 17 to 21 of 30 | 57% to 70% |

We wrote both sides: this shows how to read the table, not what conversation does to an agent.

Report the rate on valid runs, the void count and the range.

#### [day3#checkpoint-2] Four out of five

*Checkpoint*

**Question:** Every renewal task passes in at least 4 of 5 trials. The platform engineer reports "pass@5 = 100%" for the release note. What should the note report for the assistant?

- A. pass@5, since it is the highest
- B. pass^k with an interval over tasks, because each applicant gets one try
- C. The best trial of each task
- D. Run more trials per task until pass@5 stops changing, and report that value

#### [day3#lab-3-2] Ten tasks, five trials, one budget

Lab 3.2 · 25 min

Run ten tasks five times each within a fixed budget of model calls and compute success in every trial and in any trial, with the cost per completed task. Then check a simulated applicant before grading the agent it talked to.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb)

- [ ] Set the call budget and the trial runner (4 min)
- [ ] Run ten tasks five times within the budget (4 min)
- [ ] Success in every and in any trial, cost per completed task (5 min)
- [ ] pass^k for k from 1 to 5, with an interval (5 min)
- [ ] A simulated applicant, and a check on it (7 min)
- [ ] ✱ Stretch: Estimate pass^3 from five trials with the unbiased estimator

### Session 3: Is B better than A

#### [day3#s3] Is B better than A

*Session 3*

- Run two configurations on the same items and pair the results
- Compute a paired bootstrap interval for the difference
- Decide against a minimum effect of interest stated in advance

Course map: Day 3 of 4, session 3 of 4

#### [day3#state-mei-first] Write down the smallest gain worth paying for, before you run anything

*A candidate, version B*

A is the released version. B has a new prompt, one more passage and a reranker: a step that reorders the retrieved passages and here drops superseded ones.

- **The head of licensing's rule.** Switch to B only if it passes at least **5 points** more of the golden set (120 questions with known right answers) than A, the whole 95% interval above that.

- Those 5 points are the minimum effect of interest: less is not worth the switch.
- Fixed in advance, it cannot be bent to fit the result.

#### [day3#pair-the-items] Run both configurations on the same items and pair the results

*The same 120 questions, twice*

|  | B fails | B passes |
| --- | --- | --- |
| A fails | 36 | 15 |
| A passes | 0 | 69 |

A passes 69 of 120, B 84. In this paired comparison, only the 15 items where A and B differ tell you about the gain.

#### [day3#paired-bootstrap] Resample items, keep each item's A and B together

*An interval for the gain*

```python
# file: D3_3_paired_bootstrap.py
d = [b - a for a, b in zip(A, B)]          # one difference per item
reps = sorted(mean(rng.choices(d, k=len(d))) for _ in range(5000))
lo, hi = K.percentile(reps, 2.5), K.percentile(reps, 97.5)
```

**+12.5** points, paired 95% interval +6.7 to +18.3

#### [day3#paired-vs-unpaired] Treat the same results as two separate samples: what changes?

*The same results, another method*

| Interval for B − A | Low | High | Width | Against +5 points |
| --- | --- | --- | --- | --- |
| Paired | +6.7 | +18.3 | 11.7 | switch to B |
| Unpaired | +0.0 | +24.2 | 24.2 | not enough evidence |

Ignoring the pairing doubles the width and changes the decision.

#### [day3#three-decisions] Three possible decisions, read from where the interval lies

*From interval to decision*

- **Switch.** The whole interval is above the minimum effect.
- **Keep A.** The whole interval is below it.
- **Not enough evidence.** The interval contains it: say how many more items would settle it.

#### [day3#sample-size] A smaller gain needs more items before it shows

*Planning the run*

The standard error (SE) is the typical distance of a measured rate from the true one.

> SE = √(p(1 − p) / n)
> p = 0.6, n = 120: about 4.5 points

- Halving the error needs four times the items.
- Pairing helps when A and B fail on the same items.
- Decide n before the run.

#### [day3#checkpoint-3] Three points ahead

*Checkpoint*

**Question:** On 120 paired items B beats A by 3 points; the paired 95% interval is −1 to +7. The minimum effect of interest is 5 points. What do you report?

- A. B is better: switch
- B. B is not better by 5 points: keep A for good
- C. Lower the minimum effect to 3 points, which the data support, and switch
- D. Not enough evidence: say how many items would settle it

#### [day3#lab-3-3] A paired bootstrap

Lab 3.3 · 25 min

Compare two configurations with a paired bootstrap on 120 golden items and report the interval against a minimum effect of interest.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_3_paired_bootstrap.ipynb)

- [ ] Run A and B on the same 120 items (6 min)
- [ ] Paired differences and the bootstrap interval (8 min)
- [ ] The unpaired interval, for comparison (5 min)
- [ ] Compare with the minimum effect and decide (6 min)
- [ ] ✱ Stretch: McNemar's test on the same pairs with statsmodels

### Session 4: Slices and the production mix

#### [day3#s4] Slices and the production mix

*Session 4*

- Compute pass rates per language and intent for two configurations
- Reweight an overall pass rate to the production mix
- Apply a decision rule to quality on both mixes, cost and latency

Course map: Day 3 of 4, session 4 of 4

#### [day3#slice-gains] Pass rates for one language and one intent at a time

*B against A, slice by slice*

| Slice (golden items) | A | B | B − A |
| --- | --- | --- | --- |
| Fee, English (16) | 56% | 88% | +31 |
| Fee, Arabic (9) | 33% | 67% | +33 |
| Home business, Arabic (7) | 43% | 86% | +43 |
| Complaint, Arabic (7) | 57% | 57% | 0 |
| Renewal, Arabic (2) | 50% | 50% | 0 |

Five of 16 slices. B's gain sits in fee, home-business and document questions.

#### [day3#golden-vs-live-mix] What the golden set holds, and what applicants send

*Two mixes of questions*

- **Golden mix.** Written to cover every intent: fee and document questions are two in five of the items; complaints and renewals one in five.
- **Production mix.** Four weeks of live conversations: complaints and renewals are half of the day; fee and home questions are 9%.

The golden set is 42% Arabic; live traffic is 68% Arabic.

#### [day3#reweight-formula] To reweight, multiply each slice's pass rate by its share of live traffic, then add up

*One sum, two sets of weights*

> rate on live traffic = Σ over slices of (live share × slice pass rate)

- With the golden shares, the same sum gives back the plain golden rate.
- With the live shares, it estimates what applicants would see.
- Do it for A and for B, then take the difference.

#### [day3#two-mixes-two-gains] Same results, live weights: what happens to B's gain?

*The gain, weighted twice*

| Mix | A | B | B − A |
| --- | --- | --- | --- |
| Golden (120 items) | 57.5% | 70.0% | +12.5 |
| Production (live shares) | 56.1% | 60.2% | +4.1 |

Same items, same verdicts: only the weights changed.

#### [day3#small-slice-big-weight] Two golden items carry 17% of live traffic

*Read the weights*

**2** golden items for Arabic renewals, 17% of live conversations

- A heavy slice with few items makes the reweighted number fragile.
- Add items where traffic is heavy and items are few.
- Keep the coverage of small slices; weight the results, not the items.

#### [day3#one-table-one-rule] One table, and a rule agreed before the run

*The decision table*

| Condition for switching to B | Result |
| --- | --- |
| Golden: paired interval above +5 points | +6.7 to +18.3 ✓ |
| Production mix: gain of at least 5 points | +4.1 ✗ |
| Cost per 1,000 completed tasks up at most 25% | SAR 0.671 to 0.766, +14% ✓ |
| p95 latency (95% of answers arrive within it) under 3,000 ms, both languages | 2,478 and 2,096 ms ✓ |
| **Decision** | **keep A** |

#### [day3#mix-decides] A note for the head of licensing

*What the rule says*

- **Keep A for now.** B's gain on live traffic is below the 5 points the head of licensing asked for.
- **Then test it where it counts.** Add Arabic renewal and complaint items, or measure B on live traffic.

The golden set says switch; the traffic says the gain is too small to pay for.

#### [day3#weights-from-logs] The live shares come from the router's logs, and they move

*Where the weights come from*

- Count conversations per language and intent over whole weeks.
- Recompute the shares before each decision; a fee change month shifts them.
- Report both rates: golden for coverage, production for the decision.

#### [day3#checkpoint-4] Which mix decides?

*Checkpoint*

**Question:** On a golden set that is 50% English, C beats A by 6 points: +12 in English, 0 in Arabic. Live traffic is 75% Arabic. The minimum effect is 5 points. What do you report?

- A. A gain of about 3 points on live traffic, below the minimum effect: keep A
- B. A gain of 6 points: switch to C
- C. A gain of 6 points on average across the two languages
- D. A gain of 12 points for English users: switch everyone to C

#### [day3#lab-3-4] Weighted to the traffic applicants send

Lab 3.4 · 25 min

Compute A's and B's pass rates per language and intent, weight them by four weeks of live traffic, and apply the decision rule to quality on both mixes, cost per completed task and p95 latency.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_4_production_mix.ipynb)

- [ ] Pass rate per slice for A and B (6 min)
- [ ] Golden mix against production mix (4 min)
- [ ] Reweight both configurations to the production mix (7 min)
- [ ] One decision table and the rule (8 min)
- [ ] ✱ Stretch: An interval for the reweighted gain, resampling items within each slice

#### [day3#day-3-recap] Three things to keep from today

*Day 3 recap*

- **Outcome and process.** Grade the state left behind and the rules kept on the way; report both.
- **Trials and pass^k.** Several trials within a budget; pass^k with an interval over tasks. Check a simulated user before the agent.
- **Paired, then weighted.** Same items, paired interval, a minimum effect stated first, the gain weighted to live traffic.

#### [day3#next-ds-403] These statistics go further than this course does

*Going further*

- **Further study.** Intervals for grouped data, how many items an evaluation needs, release criteria: DS-403.
- **Here, tomorrow.** A check on every change, and a test with live applicants.

#### [day3#tomorrow-gate] Gate the release: freeze the questions, stop harmful changes, watch the live service

*Tomorrow · Day 4*

A golden set that cannot change silently, a check in CI that can stop a release, three daily measures of the live service, and a test of B's gain with real applicants.
