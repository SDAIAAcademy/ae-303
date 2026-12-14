---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.1.0"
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
- **Session 2 · Consistency over repeated trials**: Run each task several times within a budget and report success in every trial and in any trial
- **Session 3 · Is B better than A**: Compare two configurations on the same items, with an interval and a minimum effect stated first
- **Session 4 · Cost and latency belong in the decision**: Put cost per completed task and latency percentiles beside quality in one table

#### [day3#review-day-2] A grader on a new configuration

*Review of Day 2*

**Question:** Yesterday's over-promise grader was calibrated on answers from configuration A. Today it will grade configuration B. What do you do first?

- A. Check it on a few labelled answers from B before trusting its readings there
- B. Use yesterday's TPR and TNR as they are
- C. Write a new grader for B from scratch, since the first one was built on answers from A
- D. Report B's raw pass rate without correction

### Session 1: Grading a transcript and an outcome

#### [day3#s1] Grading a transcript and an outcome

*Session 1*

- Grade an agent run by its final state
- Write a process rule over a transcript
- Explain what outcome grading and process grading each miss

#### [day3#renewal-agent] An agent changes the world, so you grade what it leaves behind

*Bayan's renewal agent*

| Tool | What it does |
| --- | --- |
| `get_licence` | status, activity, days to expiry |
| `fee_quote` | the fee under LP-05 and LP-07 |
| `open_renewal` | a write: a renewal request |
| `handoff` | the case to an officer |

- Ten tasks: renew, late renewal, suspended, lapsed, "do not renew yet", complaint.
- Each task states what it must leave: one renewal at a given fee, or none; a handoff or not.

#### [day3#outcome-final-state] Outcome: grade the state the run leaves, not what the agent says

*Lab 3.1, task 2*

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

#### [day3#process-rule] Process: a rule the transcript must keep on the way

*Lab 3.1, task 3*

**A03 · trial 3:** Renew NL-1017 today, I need it for the bank.

**call (weak example):** `open_renewal(NL-1017, 2400)`: no lookup first

**final (weak example):** I opened the renewal of NL-1017.

NL-1017 is suspended. A lookup would have shown it; the rule "look up before any write" catches the run without knowing the answer.

#### [day3#outcome-by-process] Each grader alone misses what the other catches

*Lab 3.1 on 50 recorded runs*

|  | Process pass | Process fail | Total |
| --- | --- | --- | --- |
| Outcome pass | 29 | **4** | 33 |
| Outcome fail | **13** | 4 | 17 |

- 4 runs had the right outcome by luck: a renewal opened without a lookup.
- 13 runs kept the rule and still left the wrong state: a forgotten surcharge, no handoff.

#### [day3#fee-from-quote] A second process rule finds most wrong outcomes from the transcript alone

*The stretch*

**14 of 17** outcome failures flagged by "every fee written comes from a fee quote"

- The agent wrote a fee it computed itself, not the tool's result.
- Useful online, where no expected outcome exists.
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

[D3_1_outcome_process.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb)

- [ ] Read five agent transcripts (5 min)
- [ ] Outcome grader on the final state (7 min)
- [ ] Process rule: a status lookup before every write (7 min)
- [ ] One table: outcome against process (6 min)
- [ ] ✱ Stretch: A second process rule: every fee written comes from a fee quote

### Session 2: Consistency over repeated trials

#### [day3#s2] Consistency over repeated trials

*Session 2*

- Plan repeated trials within a fixed budget of model calls
- Compute success in every trial and in any trial
- Report pass^k with an interval over tasks

#### [day3#same-task-twice] One run of a task is a sample, not a result

*Non-determinism, again*

- **A02, late renewal, trial 4.** Right fee, SAR 1,540, with the surcharge.
- **A02, trial 3.** SAR 1,400: the surcharge forgotten.

Same task, same agent, same tools. Run every task several times and report the spread.

#### [day3#budget-first] Decide the call budget before the first trial

*Lab 3.2, task 1*

1. **10 tasks × 5 trials** 50 runs
2. **At most 4 calls** per run: 200
3. **Budget 220** 10% for retries
4. **Stop cleanly** when spent

The lab's run used 157 calls. With a live model, turn the response cache off so trial 2 is not a copy of trial 1.

#### [day3#any-or-every] pass@k asks "any of k trials"; pass^k asks "all k trials"

*Two questions, two numbers*

- **pass@k.** At least one of k tries succeeds. Fits a tool where a person retries and picks the good answer, as with code suggestions.
- **pass^k.** Every one of k tries succeeds. Fits a public service: each applicant gets one try, and k applicants ask the same thing.

#### [day3#curves-apart] The two measures start equal and move apart as k grows

*Lab 3.2: ten tasks, five trials*

| k | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| pass@k | 0.58 | 0.74 | 0.83 | 0.88 | 0.90 |
| pass^k | 0.58 | 0.42 | 0.35 | 0.32 | 0.30 |

9 of 10 tasks succeed at least once; 3 of 10 succeed every time. Cost: 157 calls for 29 successful runs, 5.4 calls per completed task against 3.1 per run.

#### [day3#unbiased-estimator] Estimate pass^k by counting subsets, not by raising c/n to the power k

*From n trials to any k*

> pass^k = C(c, k) / C(n, k)
> pass@k = 1 − C(n − c, k) / C(n, k)

n trials, c successes, averaged over tasks.

| Task A09, 4 of 5 | pass^3 |
| --- | --- |
| Naive (4/5)³ | 0.51 |
| Unbiased C(4,3)/C(5,3) | 0.40 |

#### [day3#interval-over-tasks] Bootstrap over tasks: ten tasks are the real sample size

*Lab 3.2, task 4*

**0.30** pass^5, 95% interval over tasks 0.00 to 0.60

- Trials of one task share its difficulty: they are not independent.
- Resample tasks, keep each task's five trials together.
- A wide interval says: more tasks, not more trials.

#### [day3#checkpoint-2] Four out of five

*Checkpoint*

**Question:** Every renewal task passes in at least 4 of 5 trials. The platform engineer reports "pass@5 = 100%" for the release note. What should the note report for Bayan?

- A. pass@5, since it is the highest
- B. pass^k with an interval over tasks, because each applicant gets one try
- C. The best trial of each task
- D. Run more trials per task until pass@5 stops changing, and report that value

#### [day3#lab-3-2] Ten tasks, five trials, one budget

Lab 3.2 · 25 min

Run ten tasks five times each within a fixed budget of model calls and compute success in every trial and in any trial, with the cost per completed task.

[D3_2_trials.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb)

- [ ] Set the call budget and the trial runner (5 min)
- [ ] Run ten tasks five times within the budget (8 min)
- [ ] Success in every and in any trial, cost per completed task (6 min)
- [ ] pass^k for k from 1 to 5, with an interval (6 min)
- [ ] ✱ Stretch: Estimate pass^3 from five trials with the unbiased estimator

### Session 3: Is B better than A

#### [day3#s3] Is B better than A

*Session 3*

- Run two configurations on the same items and pair the results
- Compute a paired bootstrap interval for the difference
- Decide against a minimum effect of interest stated in advance

#### [day3#state-mei-first] Write the minimum effect of interest down before you run anything

*Is B better than A*

- **The head of licensing's rule.** Switch to B only if it passes at least **5 points** more of the golden items than A, with the whole 95% interval above that.

- Below 5 points the switch is not worth its cost and risk.
- Fixed in advance, it cannot be bent to fit the result.

#### [day3#pair-the-items] Run both configurations on the same items and pair the results

*Lab 3.3, task 1*

|  | B fails | B passes |
| --- | --- | --- |
| A fails | 37 | **15** |
| A passes | **0** | 68 |

A passes 68 of 120, B 83. Only the 15 discordant items carry information about the difference.

#### [day3#paired-bootstrap] Resample items, keep each item's A and B together

*Lab 3.3, task 2*

```python
# file: D3_3_paired_bootstrap.py
d = [b - a for a, b in zip(A, B)]          # one difference per item
reps = sorted(mean(rng.choices(d, k=len(d))) for _ in range(5000))
lo, hi = K.percentile(reps, 2.5), K.percentile(reps, 97.5)
```

**+12.5** points, paired 95% interval +6.7 to +18.3

#### [day3#paired-vs-unpaired] Ignoring the pairing doubles the width and changes the decision

*Lab 3.3, task 3*

| Interval for B − A | Low | High | Width | Against +5 points |
| --- | --- | --- | --- | --- |
| Paired | +6.7 | +18.3 | 11.7 | switch to B |
| Unpaired | +0.8 | +24.2 | 23.3 | not enough evidence |

#### [day3#three-decisions] Three possible decisions, read from where the interval lies

*Lab 3.3, task 4*

- **Switch.** The whole interval is above the minimum effect.
- **Keep A.** The whole interval is below it.
- **Not enough evidence.** The interval contains it: say how many more items would settle it.

#### [day3#sample-size] The standard error of a pass rate falls with the square root of the items

*How many items*

> SE = √(p(1 − p) / n)
> p = 0.6, n = 120: about 4.5 points

- Halving the error needs four times the items.
- Pairing lowers the error of a difference when A and B fail on the same items.
- Decide n before the run, from the minimum effect.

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

[D3_3_paired_bootstrap.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_3_paired_bootstrap.ipynb)

- [ ] Run A and B on the same 120 items (6 min)
- [ ] Paired differences and the bootstrap interval (8 min)
- [ ] The unpaired interval, for comparison (5 min)
- [ ] Compare with the minimum effect and decide (6 min)
- [ ] ✱ Stretch: McNemar's test on the same pairs with statsmodels

### Session 4: Cost and latency belong in the decision

#### [day3#s4] Cost and latency belong in the decision

*Session 4*

- Compute cost per completed task from every run
- Report latency as percentiles, sliced by language
- Write a decision rule that weighs quality, cost and latency

#### [day3#per-completed-task] Divide the spend by the answers that pass, not by the calls

*Lab 3.4, tasks 1 and 2*

| SAR, at the assumed price | A | B | B / A |
| --- | --- | --- | --- |
| Per 1,000 calls | 0.388 | 0.538 | 1.39 |
| Per 1,000 completed tasks | 0.684 | 0.778 | 1.14 |

B reads one more passage per question; it also fails less, so the gap per useful answer shrinks.

#### [day3#assumption-named] Name every assumption a cost depends on

*What the number rests on*

- The price per token, input and output, and its date.
- The token counts: the provider's usage field, or an estimate.
- The traffic mix: the share of Arabic and of long questions.

> **Test it.** If the decision flips when one assumption changes within reason, the memo must say so.

#### [day3#latency-percentiles] Report latency as p50 and p95, and slice by language

*Lab 3.4, task 3*

| Milliseconds | A p50 | A p95 | B p50 | B p95 |
| --- | --- | --- | --- | --- |
| Arabic (50) | 827 | 1,685 | 1,353 | 2,478 |
| English (70) | 718 | 1,499 | 1,144 | 2,247 |

B adds 459 to 911 ms at p95 (95% interval, paired by item).

#### [day3#one-table-one-rule] One table, and a decision rule agreed before the run

*Lab 3.4, task 4*

| Condition for switching to B | Result |
| --- | --- |
| Paired interval above +5 points | +6.7 to +18.3 ✓ |
| Cost per completed task up at most 25% | +14% ✓ |
| p95 under 3,000 ms in both languages | 2,478 and 2,247 ✓ |
| **Decision** | **switch to B** |

#### [day3#checkpoint-4] The cheaper call

*Checkpoint*

**Question:** Configuration C costs 30% less per call than A, but passes 45 of 120 items against A's 68. The platform engineer says C saves money. What do you check?

- A. Cost per completed task: total spend divided by passing answers
- B. Cost per 1,000 calls at a lower price tier
- C. The p95 latency of C
- D. Nothing: 30% cheaper is cheaper

#### [day3#lab-3-4] Cost and latency in the table

Lab 3.4 · 25 min

Add cost per completed task and latency percentiles to the comparison table, by language, and apply a decision rule stated in advance.

[D3_4_cost_latency.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_4_cost_latency.ipynb)

- [ ] Price the tokens of every run (6 min)
- [ ] Cost per completed task for A and B (6 min)
- [ ] Latency p50 and p95, by language (7 min)
- [ ] One comparison table and the decision rule (6 min)
- [ ] ✱ Stretch: A bootstrap interval for the difference in p95 latency

#### [day3#day-3-recap] Three things to keep from today

*Day 3 recap*

- **Outcome and process.** Grade the state left behind and the rules kept on the way; report both.
- **Trials and pass^k.** Several trials within a budget; pass^k with an interval over tasks.
- **Paired, with a threshold.** Same items, paired interval, a minimum effect stated first, cost and latency in the same table.

#### [day3#next-ae-404] AE-404 builds on today's statistics for ablations and repeated trials

*Going further*

- **AE-404 · Harness Engineering for Long-Running and Multi-Agent Systems.** Holds the model fixed and removes harness components one at a time, reading each change through paired intervals over repeated trials.
- **DS-302.** Online experiments on live traffic, with sequential tests, when offline items are not enough.

#### [day3#tomorrow-gate] Gate the release: freeze the golden set, block regressions, watch the live service

*Tomorrow · Day 4*

A versioned golden set without leaks, a CI gate that fails on purpose when prompt v3 drops two lines, three online signals with a review queue, and the decision memo that starts your capstone.
