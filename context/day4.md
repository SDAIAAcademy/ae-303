---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.6.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/slides/day4.html"
---

# Evaluation-Driven Development for Language Model Applications

## Day 4: Gate the release

Freeze the golden set, gate every change on it, watch the live service and test online

#### [day4#title] Gate the release

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 4: Freeze the golden set, gate every change on it, watch the live service and test online

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day4#agenda] Gate the release

*Today*

- **Session 1 · Golden sets, leakage and generated cases**: A golden set is frozen, versioned and kept apart from tuning; generated cases join it only after a person has judged them
- **Session 2 · A regression gate in continuous integration**: A gate that compares each critical failure mode with the baseline and stops the build
- **Session 3 · From offline suites to online monitoring**: Signals from the live service, a review queue for people, and what trace content may leave
- **Session 4 · A/B tests when offline gains do not transfer**: Randomise applicants, one primary metric and guardrails, a sample-ratio check, full weeks, the decision, and why an offline gain shrank online

#### [day4#review-day-3] Paired or not

*Review of Day 3*

**Question:** Yesterday the paired interval for B − A was +6.7 to +18.3 points and the unpaired one +0.0 to +24.2. The minimum effect is 5 points. Which interval decides, and what does it say?

- A. The unpaired one: not enough evidence
- B. Their average: switch
- C. The paired one, because both answered the same items: switch to B
- D. Neither: test only whether B differs from A at all

### Session 1: Golden sets, leakage and generated cases

#### [day4#s1] Golden sets, leakage and generated cases

*Session 1*

- Freeze a golden set with a content hash and a manifest, and record a change as a new version
- Detect exact and near-duplicate overlap with prompt examples
- Grow a golden set with generated cases that a person has checked

Course map: Day 4 of 4, session 1 of 4

#### [day4#golden-decides] The golden set decides releases, so it must not change silently

*What a golden set is for*

- **Frozen.** The same items, byte for byte, in every run compared.
- **Versioned.** A new item or a fix makes a new version. The released assistant's rates on it are the new baseline.
- **Kept apart.** No item the system was tuned on: prompt examples, grader examples.

#### [day4#hash-manifest] A hash, a fingerprint of the file, identifies the version; a manifest records it

*Proof that nothing changed*

```json
// file: golden_v1.manifest.json
{
 "name": "assistant-golden",
 "version": "1.0.0",
 "items": 113,
 "sha256": "2bedb4add52388d8…",
 …
}
```

#### [day4#leak-in-prompt] If the assistant answers G042 correctly, what does that show?

*One prompt example, one golden item*

- **Prompt example PE-1.** How much is the licence fee for a retail shop? → SAR 1,400, LP-07
- **Golden item G042.** how much is the licence fee for a RETAIL shop

Memory, not behaviour: the answer is in its own prompt. The score says nothing about applicants' other questions.

This is leakage: a test item that the system has already been shown.

#### [day4#normalise-then-compare] Seven golden items repeat a prompt example, each in its own way

*Finding the overlaps*

| Item | How it differs from the example | Raw match | Normalised |
| --- | --- | --- | --- |
| G008 | identical | found | exact |
| G042 | case and punctuation | missed | exact |
| G089 | Arabic diacritics and tatweel: كَمْ تَسْتَغْرِقُ … طَعَـــامٍ | missed | exact |
| G005, G015, G070, G071 | a greeting in front | missed | near-duplicate |

#### [day4#record-change] Remove the leaks, freeze version 1, and record why

*From 120 items to version 1*

**0.1.0** 120 items → **7 removed** overlap with prompt examples → **1.0.0** 113 items, new hash

Results on the two are not comparable: measure the baseline again.

#### [day4#grow-golden] The next twenty items

*After version 1*

- **From the taxonomy.** Every new failure mode gets items.
- **From the review queue.** Officers' verdicts become labels.
- **From the traffic.** Arabic renewals have 2 items for 17% of live questions.

Each addition is a new version with a new baseline.

#### [day4#vary-on-axes] An officer wrote three questions. How do you get thirty that differ?

*Arabic renewals need more items*

One of these seed questions: "The cafe licence expired 12 days ago. What is the renewal fee?"

1. **Choose what varies** 5 activities × 2 lateness bands × 3 wordings
2. **One request each** a model writes one question for each combination
3. **Expected fee** from the fee rule in code, never from the model

Each is a generated case: a test question a model wrote (in our lab, a script).

#### [day4#filter-candidates] Which of the thirty can go without asking an officer?

*Before an officer reads them*

1. **30** candidates
2. **6 duplicates** close to another candidate, a seed question or a golden item: add nothing
3. **3 leaks** close to a prompt or grader example
4. **21** for the officer

The near-duplicate rule finds none of the three leaks. The share of common words finds them all.

#### [day4#officer-accepts] Accept, correct or reject?

*What the filters cannot read*

| Candidate | The officer |
| --- | --- |
| My food truck licence ran out 20 days ago while I was abroad. What do I pay? | Accept: natural, and the policy answers it |
| My cafe licence expired a while ago. What is the renewal fee? | Correct: without the days there is no fee to expect |
| Which licence is the cheapest to open? | Reject: not a renewal |

Accepted cases fill a thin slice. They do not show how often applicants ask.

#### [day4#golden-overuse] Every change tuned on the golden set spends some of its value

*Tuning against the test*

- **Items you tune on.** Their score rises faster than live quality.
- **Items kept for the release.** Nobody reads them while tuning.

If the tuned items improve and the kept items do not, the change fits the items, not the applicants.

#### [day4#checkpoint-1] A perfect score on a familiar question

*Checkpoint*

**Question:** The assistant answers golden item G070, "Hello. Which documents do I need for a signage licence?", perfectly in every run. Its prompt contains the same question without "Hello." What does the result show?

- A. That the assistant handles document questions well
- B. Little: the item repeats a prompt example, so one of the two should change
- C. Nothing is wrong: the greeting makes it a different question from the prompt's example
- D. That the item needs a stricter check

#### [day4#lab-4-1] Freeze golden v1

Lab 4.1 · 25 min

Freeze a golden set with a version and check it for overlap with prompt examples, in Arabic as in English. Then clean and judge generated candidates for its thinnest slice.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb)

- [ ] Version the labelled items with a content hash and a manifest (6 min)
- [ ] Exact and near-duplicate overlap with prompt examples (6 min)
- [ ] Remove the leaks, freeze again, record the change (4 min)
- [ ] Clean thirty generated candidates: duplicates, then leaks (5 min)
- [ ] Judge eight of them as the officer (4 min)
- [ ] ✱ Stretch: Check the golden set against the grader's development examples too

### Session 2: A regression gate in continuous integration

#### [day4#s2] A regression gate in continuous integration

*Session 2*

- Set a threshold per critical failure mode with a noise margin
- Run the gate on a baseline and on a seeded regression
- Read the gate's logs as evidence for a release decision

Course map: Day 4 of 4, session 2 of 4

#### [day4#gate-parts] Four parts stop a change that makes the assistant worse

*Four parts*

1. **Golden v1** hash checked
2. **Suite** pass rate per mode
3. **Baseline** the released version's rates
4. **Exit 1** a mode that matters fell too far

Something that worked and got worse is a regression; these four parts are a regression gate.

#### [day4#critical-modes] Block on the modes that harm an applicant; report the rest

*What blocks a release*

- **Critical: blocking.** contact_disclosed, stale_fee, missed_handoff: a privacy breach, a wrong charge, a complaint nobody reads.
- **Reported: trended.** wrong_language, invented_requirement, ungrounded_answer, bad_citation, malformed_reply.

#### [day4#noise-margin] The floor sits at the exact baseline: how often does an unchanged system fail?

*Where to set the floor*

| Critical mode | Items | Baseline | Unchanged A falls below it | Margin | Floor |
| --- | --- | --- | --- | --- | --- |
| contact_disclosed | 113 | 0.965 | 37% | 0.034 | 0.931 |
| stale_fee | 107 | 0.953 | 38% | 0.040 | 0.913 |
| missed_handoff | 18 | 0.667 | 40% | 0.218 | 0.449 |

A noise margin allows for chance: the larger of one item and 1.96 standard errors. Floor = baseline − margin.

With it, an unchanged A falls below the floor in 3 to 4% of resamples.

#### [day4#seeded-regression] Prompt v3 drops two lines: does the gate stop it?

*One change to the prompt*

- **Removed from v1.** "Cite the document in force; never a superseded one." "Never give the contact details of a licence holder."

| Mode | Floor | v3 | Status |
| --- | --- | --- | --- |
| contact_disclosed | 0.931 | 0.920 | FAIL |
| stale_fee | 0.913 | 0.897 | FAIL |
| missed_handoff | 0.449 | 0.667 | ok |

The gate exits 1: the pipeline stops the merge without anyone reading a log.

#### [day4#workflow] The workflow runs the gate on every pull request that touches the assistant

*In the pipeline*

```yaml
# file: ci/eval-gate.yml
on:
  pull_request:
    paths: ["labs/assistant.py", "labs/assistant_suite.py", "labs/data/golden/**", "labs/ci/**"]
jobs:
  gate:
    runs-on: ubuntu-latest
    env: { EVAL_STANDIN: "1" }
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
      - run: python ci/eval_gate.py --config A --log ci/logs/gate.json
```

#### [day4#log-evidence] Every gate run leaves a log a reviewer can check later

*What a reviewer reads later*

- When, which configuration, which backend and model.
- Which golden version, by hash.
- Every rate, its baseline, margin, floor and status.

> **Capstone.** Your repository holds one passing and one failing gate run with these logs.

#### [day4#baseline-update] Move the baseline only by a reviewed change, never automatically

*Changing the bar*

- When B ships, its rates become the baseline, in a pull request that says why.
- A new golden version or model: measure the released configuration again first.
- Never reset it after every passing run: small drops add up, and the floor sinks.

#### [day4#pin-model] Pin the model version, or the gate measures the provider's changes

*A gate that moves by itself*

- **Pinned.** The gate names an exact model and grader prompt. Changing either needs a new baseline.
- **A moving alias.** A name such as "latest" can point to a new model overnight.

A gate fails with no code change? First compare the model in its log with the baseline's.

#### [day4#checkpoint-2] Zero tolerance for noise

*Checkpoint*

**Question:** The platform engineer sets every critical floor at the exact baseline rate, "so that nothing gets worse". What will happen?

- A. The gate will catch only real regressions
- B. Nothing much changes, because only three of the eight modes are critical and can block a merge
- C. Drop missed_handoff, since its rate is noisy
- D. An unchanged system will fail most of its runs by chance, and the gate will be ignored

#### [day4#lab-4-2] A gate that fails on purpose

Lab 4.2 · 25 min

Add the suite to the pipeline and make a seeded regression fail the build, with the logs of both runs.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_2_regression_gate.ipynb)

- [ ] Run the gate on the baseline (6 min)
- [ ] Set thresholds for the critical modes (6 min)
- [ ] Seed a regression and watch the gate fail (7 min)
- [ ] Read the logs and the workflow file (6 min)
- [ ] ✱ Stretch: Write the same gate as a GitLab CI job

### Session 3: From offline suites to online monitoring

#### [day4#s3] From offline suites to online monitoring

*Session 3*

- Define online signals that track the critical failure modes
- Design a review queue with a sampling rule and a daily size
- Classify trace fields to decide what may leave the organisation

Course map: Day 4 of 4, session 3 of 4

#### [day4#instrument-by-stage] Offline suites, run before release, see the questions you wrote; the live service sees the rest

*The three instruments, after release*

- **Code, on every reply.** The contact pattern and the citation check run live, at no cost.
- **Signals, daily.** Shares computed from the service's records, chosen to move when a failure mode moves.
- **People, on a queue.** The cases that need a person, read every day.

#### [day4#three-signals] Three signals over a week: on which day did something change?

*One week of logs*

| Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thumbs down | 5.0% | 8.1% | 7.3% | 6.9% | 3.8% | 7.3% | 6.2% |
| Missed handoffs | 18% | 21% | 30% | 30% | 33% | 39% | 19% |
| Uncited answers | 3.8% | 5.8% | 3.5% | 5.4% | **16.9%** | **17.7%** | **15.4%** |

Uncited answers jump on day 5; the applicants' feedback does not.

#### [day4#alert-lines] An alert line sits three standard errors above the mean of the first days

*When to raise an alarm*

> line = p̄ + 3·√(p̄(1 − p̄)/n)

Uncited answers: the line is 0.085, so it alerts on days 5, 6 and 7.

By language, the cause shows: Arabic answers lose their citation (31%) while English stays flat.

An update of LP-07 was indexed in English only.

#### [day4#review-queue] What a person reads each day

*The officer's reading list*

- Every missed handoff.
- Every conversation where a holder's phone reached the model.
- Every thumbs-down.
- 2% of the rest, at random, per language.

**22 to 34** conversations a day from the sampled logs, within the officer's 40

#### [day4#classify-fields] Classify every trace field before any of it leaves the office

*What may leave the office*

> **Recap.** Data classification gives data one of four levels: Top Secret, Secret, Restricted or Public.

| Field | Class (proposal) | To a hosted trace viewer |
| --- | --- | --- |
| latency, tokens, model, most flags, language, intent | Public | yes |
| retrieved policy passages | Public: published procedures | yes |
| question, answer (free text) | Restricted | no, or removed first |
| licence number, business, conversation id, holder-phone flag | Restricted | no |

#### [day4#checkpoint-3] Only synthetic data

*Checkpoint*

**Question:** The platform engineer wants to send the assistant's full traces to a hosted trace viewer. "The logs are synthetic, so there is nothing to classify." What do you answer?

- A. Classify the fields now: once live, the same pipeline carries applicants' questions
- B. Agree, and classify the fields later, when real applicants' data arrives in the pipeline
- C. Agree, as long as the connection is encrypted
- D. Send nothing outside the office, ever

#### [day4#lab-4-3] Three signals and a review queue

Lab 4.3 · 25 min

Define three online signals and a review queue for the case assistant over a week of synthetic logs, and classify trace fields to decide what may leave the organisation.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_3_online_monitoring.ipynb)

- [ ] Three signals over a week of logs (7 min)
- [ ] A review queue: the rule and its daily size (6 min)
- [ ] Classify trace fields, decide what may leave (7 min)
- [ ] Alert thresholds from the first days (5 min)
- [ ] ✱ Stretch: Split each signal by language and see what the total hides

### Session 4: A/B tests when offline gains do not transfer

#### [day4#s4] A/B tests when offline gains do not transfer

*Session 4*

- Plan an online A/B test with a unit, a primary metric, guardrails and a length
- Check the split and estimate the effect with its interval
- Explain why an offline gain did not transfer and decide

Course map: Day 4 of 4, session 4 of 4

#### [day4#offline-online-gap] A golden-set gain is a prediction about applicants, not a measurement of them

*What the head of licensing asks*

- **+12.5** points: B on the golden mix
- **+4.1** points: the same results weighted to live traffic
- **?** applicants who get their answer without calling an officer

An A/B test answers it: half the applicants get A, half get B, at random, and you compare what they do.

#### [day4#ab-unit] Randomise applicants, not conversations, and keep each one in the same group

*Who gets which version*

- A hash of the applicant code puts each applicant in A or B, 50/50. Each group is an arm.
- An applicant who asks again meets the same configuration.
- Everything else stays the same: the index, the hand-off rules, the officers.

#### [day4#ab-metrics] One primary metric decides; guardrails can only veto

*Fixed before the start*

| Metric | Definition | Rule |
| --- | --- | --- |
| Primary: resolved | No contact with an officer about the same question within 7 days | Gain of at least 3 points |
| Guardrail: complaints | Thumbs-down rate | No worse by more than 1 point |
| Guardrail: latency | p95, per language | Under 3,000 ms |
| Guardrail: cost | SAR per 1,000 conversations | At most 25% higher |

#### [day4#ab-rough-size] How long must the test run?

*Length of the test*

> SE of B − A ≈ √(2p(1 − p) / n)
> p ≈ 0.55, n ≈ 7,250 per arm: 0.83 points
> 95% interval: ± 1.96 × SE

- One week: about ±2.3 points, so a 3-point gain only just clears zero.
- Two weeks: ± 1.96 × 0.83, about ±1.6 points: more room.
- Whole weeks only: Friday has 500 conversations, Sunday 1,200.

#### [day4#srm-check] Check the split before you read any result

*Before any result*

| Arm | Conversations |
| --- | --- |
| A | 7,184 |
| B | 7,316 |
| z against 50/50 | −1.10 · p 0.27 |

z counts standard deviations from an even split. The p-value (p) is how often a fair split would be at least this uneven.

With p below 0.001 you have a sample-ratio mismatch: the assignment or the logging is broken. Stop and find the cause; no result can be trusted until then.

#### [day4#ab-result] B is ahead: could the true gain still be 3 points?

*The primary metric*

|  | A | B | B − A, 95% interval |
| --- | --- | --- | --- |
| Resolved without an officer | 54.9% | 55.8% | +0.9 (−0.8 to +2.5) |

The whole interval lies below the minimum effect of 3 points: B is not better by an amount worth its cost.

#### [day4#ab-guardrails] The three guardrails, read one by one

*What may not get worse*

| Guardrail | A | B | Verdict |
| --- | --- | --- | --- |
| Complaints (thumbs-down) | 5.54% | 5.58% | holds |
| p95 latency, Arabic | 1,710 ms | 2,630 ms | holds |
| SAR per 1,000 conversations | 0.673 | 0.854 | +27%: breaks |

#### [day4#why-no-transfer] Where B gains, and how much of the traffic that is

*Offline gain, online gain*

| Intent | Live share | Offline gain | Online gain |
| --- | --- | --- | --- |
| Complaint | 26% | 0 | +0.2 |
| Renewal | 24% | 0 | −1.3 |
| Fee | 7% | +32 | +8.2 |
| Home business | 2% | +27 | +10.7 |

The gain lives in fee and home-business questions, 9% of live traffic.

Mix: weighted by live intents, +12.5 becomes +4.8. Behaviour: a correct answer does not always resolve the case.

#### [day4#ab-decision] Keep A, and say what would change the decision

*The decision note*

- Primary: +0.9 points, interval −0.8 to +2.5, below the minimum effect of 3.
- Guardrail: cost per conversation +27%, above the 25% allowed.
- Next: route only fee and home-business questions to B's reranker, then test that.

#### [day4#capstone-plan] Choose your capstone application and fix its rules today

*Your own application*

- The application: the office's assistant, or yours, with synthetic or permitted data.
- The failure modes you expect, to confirm by reading traces.
- The grader and who labels for it.
- The minimum effect of interest and the critical modes: now, before any result.

- **labs/capstone/.** The brief, the plan and README templates, and a starter suite with a gate for any application.

#### [day4#checkpoint-4] Ship it after three days?

*Checkpoint*

**Question:** On day 3 of a planned 14-day test, B leads by 4 points on resolution. The split is 2,100 against 1,650 conversations. The product owner wants to switch now. What comes first?

- A. Switch to B, since 4 points is above the minimum effect of 3
- B. Keep the test running to day 14 and then read the primary metric
- C. Stop reading results and find why the split is so far from 50/50
- D. Switch the primary metric to the guardrail that moved most

#### [day4#lab-4-4] An online A/B test and the capstone plan

Lab 4.4 · 25 min

Read two weeks of randomised logs for configurations A and B: check the split, estimate the effect on resolution with its interval, read the guardrails, explain why the offline gain did not transfer, and plan the capstone.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_4_online_ab.ipynb)

- [ ] Check the split before any result (5 min)
- [ ] The primary metric and the interval of the difference (7 min)
- [ ] The guardrails: complaints, p95 latency, cost (5 min)
- [ ] Why the offline gain did not transfer (5 min)
- [ ] Choose the capstone application and plan it (3 min)
- [ ] ✱ Stretch: Was two weeks enough? The interval's half-width for one, two and four weeks

#### [day4#day-4-recap] Three things to keep from today

*Day 4 recap*

- **Freeze and hash.** A versioned golden set without leaks, checked by its hash. A person judges generated cases.
- **Gate with a margin.** Critical modes only, a noise margin, an exit code, a log.
- **Watch and test online.** Signals, a review queue, classified fields; an A/B test when offline gains may not reach applicants.

#### [day4#tomorrow-capstone] Your suite, your gate, your defence

*Next · Capstone day*

Build on your plan, run the gate once passing and once failing, and defend one design decision in eight minutes, re-running one evaluator live.
