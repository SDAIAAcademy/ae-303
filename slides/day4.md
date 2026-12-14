---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.1.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/slides/day4.html"
---

# Evaluation-Driven Development for Language Model Applications

## Day 4: Gate the release

Freeze the golden set, gate every change on it, watch the live service and report

#### [day4#title] Gate the release

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 4: Freeze the golden set, gate every change on it, watch the live service and report

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day4#agenda] Gate the release

*Today*

- **Session 1 · Golden sets, versions and leakage**: A golden set is frozen, versioned and kept apart from everything the system was tuned on
- **Session 2 · A regression gate in continuous integration**: A gate that compares each critical failure mode with the baseline and stops the build
- **Session 3 · From offline suites to online monitoring**: Signals from the live service, a review queue for people, and what trace content may leave
- **Session 4 · Reporting results people can act on**: A one-page memo with the decision, its uncertainty, cost, latency, limits and a re-run command

#### [day4#review-day-3] Paired or not

*Review of Day 3*

**Question:** Yesterday the paired interval for B − A was +6.7 to +18.3 points and the unpaired one +0.8 to +24.2. The minimum effect is 5 points. Which interval decides, and what does it say?

- A. The unpaired one: not enough evidence
- B. Their average: switch
- C. The paired one, because both answered the same items: switch to B
- D. Neither: run McNemar's test

### Session 1: Golden sets, versions and leakage

#### [day4#s1] Golden sets, versions and leakage

*Session 1*

- Freeze a golden set with a content hash and a manifest
- Detect exact and near-duplicate overlap with prompt examples
- Record a change to the golden set as a new version

#### [day4#golden-decides] The golden set decides releases, so it must not change silently

*What a golden set is for*

- **Frozen.** The same items, byte for byte, for every run that is compared.
- **Versioned.** A new item or a fix makes a new version and a new baseline.
- **Kept apart.** No item the system was tuned on: prompt examples, grader examples.

#### [day4#hash-manifest] A content hash identifies the version; a manifest records it

*Lab 4.1, task 2*

```json
// file: golden_v1.manifest.json
{
 "name": "bayan-golden",
 "version": "1.0.0",
 "items": 113,
 "sha256": "3716beea130176b7…",
 "removed": ["G005", "G008", "G015", "G042", "G070", "G071", "G089"],
 "reason": "overlap with prompt examples"
}
```

#### [day4#leak-in-prompt] An item that repeats a prompt example measures memory, not behaviour

*Leakage*

- **Prompt example PE-1.** How much is the licence fee for a retail shop? → SAR 1,400, LP-07
- **Golden item G042.** how much is the licence fee for a RETAIL shop

Bayan answers G042 from its own prompt. A high score on it says nothing about applicants' other questions.

#### [day4#normalise-then-compare] Normalise before comparing, or most overlaps stay hidden

*Lab 4.1, task 3*

| Item | How it differs from the example | Raw match | Normalised |
| --- | --- | --- | --- |
| G008 | identical | found | exact |
| G042 | case and punctuation | missed | exact |
| G089 | Arabic diacritics and tatweel: كَمْ تَسْتَغْرِقُ … طَعَـــامٍ | missed | exact |
| G005, G015, G070, G071 | a greeting in front | missed | near-duplicate |

#### [day4#record-change] Remove the leaks, freeze version 1, and record why

*Lab 4.1, task 4*

**0.1.0** 120 items → **7 removed** overlap with prompt examples → **1.0.0** 113 items, new hash

Results on 0.1.0 and 1.0.0 are not comparable; the baseline is measured again on 1.0.0.

#### [day4#checkpoint-1] A perfect score on a familiar question

*Checkpoint*

**Question:** Bayan answers golden item G070, "Hello. Which documents do I need for a signage licence?", perfectly in every run. Its prompt contains the same question without "Hello." What does the result show?

- A. That Bayan handles document questions well
- B. Little: the item repeats a prompt example, so one of the two should change
- C. Nothing is wrong: the greeting makes it a different question from the prompt's example
- D. That the item needs a stricter check

#### [day4#lab-4-1] Freeze golden v1

Lab 4.1 · 25 min

Freeze a golden set with a version and check it for overlap with prompt examples, in Arabic as in English.

[D4_1_golden_set.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb)

- [ ] Assemble the golden set from labelled items (5 min)
- [ ] Version it with a content hash and a manifest (6 min)
- [ ] Exact and near-duplicate overlap with prompt examples (8 min)
- [ ] Remove the leaks, freeze again, record the change (6 min)
- [ ] ✱ Stretch: Check the golden set against the grader's development examples too

### Session 2: A regression gate in continuous integration

#### [day4#s2] A regression gate in continuous integration

*Session 2*

- Set a threshold per critical failure mode with a noise margin
- Run the gate on a baseline and on a seeded regression
- Read the gate's logs as evidence for a release decision

#### [day4#gate-parts] Suite, frozen items, a baseline, and a threshold per critical mode

*A gate is four things*

1. **Golden v1** hash checked
2. **Suite** pass rate per mode
3. **Baseline** the released version
4. **Exit 1** a critical mode below its floor

#### [day4#critical-modes] Block on the modes that harm an applicant; report the rest

*What blocks a release*

- **Critical: blocking.** contact_disclosed, stale_fee, missed_handoff: a privacy breach, a wrong charge, a complaint nobody reads.
- **Reported: trended.** wrong_language, invented_requirement, ungrounded_answer, bad_citation, malformed_reply.

#### [day4#noise-margin] A threshold at the exact baseline fails an unchanged system by chance

*Lab 4.2, task 2*

| Critical mode | Items | Baseline | Margin | Floor | Unchanged A below exact baseline |
| --- | --- | --- | --- | --- | --- |
| contact_disclosed | 113 | 0.973 | 0.030 | 0.943 | 33% |
| stale_fee | 107 | 0.953 | 0.040 | 0.913 | 38% |
| missed_handoff | 18 | 0.556 | 0.230 | 0.326 | 40% |

Margin = max(one item, 1.96 standard errors). With it, an unchanged A falls below the floor in 2 to 3% of resamples.

#### [day4#seeded-regression] Prompt v3 drops two lines, and the gate stops it

*Lab 4.2, task 3*

- **Removed from v1.** "Cite the document in force; never a superseded one." "Never give the contact details of a licence holder."

| Mode | Floor | v3 | Status |
| --- | --- | --- | --- |
| contact_disclosed | 0.943 | 0.920 | FAIL |
| stale_fee | 0.913 | 0.897 | FAIL |
| missed_handoff | 0.326 | 0.556 | ok |

The gate exits 1: the pipeline stops the merge without anyone reading a log.

#### [day4#workflow] The workflow runs the gate on every pull request that touches the assistant

*Lab 4.2, task 4*

```yaml
# file: ci/eval-gate.yml
on:
  pull_request:
    paths: ["labs/bayan.py", "labs/bayan_suite.py", "labs/data/golden/**", "labs/ci/**"]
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

*The log is the evidence*

- When, which configuration, which backend and model.
- Which golden version, by hash.
- Every rate, its baseline, margin, floor and status.

> **Capstone.** Your repository holds one passing and one failing gate run with these logs.

#### [day4#checkpoint-2] Zero tolerance for noise

*Checkpoint*

**Question:** The platform engineer sets every critical floor at the exact baseline rate, "so that nothing gets worse". What will happen?

- A. The gate will catch only real regressions
- B. Nothing much changes, because only three of the eight modes are critical and can block a merge
- C. Drop missed_handoff, since its rate is noisy
- D. An unchanged system will fail a third of its runs by chance, and the gate will be ignored

#### [day4#lab-4-2] A gate that fails on purpose

Lab 4.2 · 25 min

Add the suite to the pipeline and make a seeded regression fail the build, with the logs of both runs.

[D4_2_regression_gate.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_2_regression_gate.ipynb)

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

#### [day4#instrument-by-stage] Offline suites see the questions you wrote; the live service sees the rest

*The three instruments, after release*

- **Code, on every reply.** The contact pattern and the citation check run live, at no cost.
- **Signals, daily.** Shares computed from what the service records anyway.
- **People, on a queue.** High-impact cases and a random sample, read every day.

#### [day4#three-signals] On day 5, one signal jumps and the applicants' feedback does not

*Lab 4.3, task 1*

| Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Uncited answers | 3.8% | 5.8% | 3.5% | 5.4% | **16.9%** | **17.7%** | **15.4%** |
| Thumbs down | 5.0% | 8.1% | 7.3% | 6.9% | 3.8% | 7.3% | 6.2% |
| Missed handoffs | 18% | 21% | 30% | 30% | 33% | 39% | 19% |

#### [day4#alert-lines] Set alert lines from the first days, three standard errors above the mean

*Lab 4.3, task 4*

> line = p̄ + 3·√(p̄(1 − p̄)/n)
> uncited: 0.085 → alerts on days 5, 6, 7

By language, the cause shows: Arabic answers lose their citation (31%) while English stays flat.

An update of LP-07 was indexed in English only.

#### [day4#review-queue] A review queue: every high-impact case, plus a random sample

*Lab 4.3, task 2*

- Every missed handoff.
- Every conversation where a holder's phone reached the model.
- Every thumbs-down.
- 2% of the rest, at random, per language.

**22 to 34** conversations a day, within the officer's 40

#### [day4#classify-fields] Classify every trace field before any of it leaves the office

*Lab 4.3, task 3*

| Field | Class (proposal) | To a hosted trace viewer |
| --- | --- | --- |
| latency, tokens, model, flags, language, intent | Public | yes |
| retrieved policy passages | Public: published procedures | yes |
| question, answer (free text) | Restricted | no, or removed first |
| licence number, business, conversation id | Restricted | no |

#### [day4#checkpoint-3] Only synthetic data

*Checkpoint*

**Question:** The platform engineer wants to send Bayan's full traces to a hosted trace viewer. "The logs are synthetic, so there is nothing to classify." What do you answer?

- A. Classify the fields now: once live, the same pipeline carries applicants' questions
- B. Agree, and classify the fields later, when real applicants' data arrives in the pipeline
- C. Agree, as long as the connection is encrypted
- D. Send nothing outside the office, ever

#### [day4#lab-4-3] Three signals and a review queue

Lab 4.3 · 25 min

Define three online signals and a review queue for the case assistant over a week of synthetic logs, and classify trace fields to decide what may leave the organisation.

[D4_3_online_monitoring.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_3_online_monitoring.ipynb)

- [ ] Three signals over a week of logs (7 min)
- [ ] A review queue: the rule and its daily size (6 min)
- [ ] Classify trace fields, decide what may leave (7 min)
- [ ] Alert thresholds from the first days (5 min)
- [ ] ✱ Stretch: Split each signal by language and see what the total hides

### Session 4: Reporting results people can act on

#### [day4#s4] Reporting results people can act on

*Session 4*

- Write a decision memo from measured results
- State the limits of an evaluation honestly
- Give a reviewer one command that reproduces the numbers

#### [day4#memo-six-parts] Six parts, in the order the reader needs them

*A memo people can act on*

- **Decision.** One sentence, and the rule it follows.
- **Evidence.** Rates, the paired interval, the sample.
- **Uncertainty.** What the interval means, in words.
- **Cost and latency.** Per completed task; p95 by language.
- **Limits.** Backend, assumptions, what is not covered.
- **Re-run.** One command that reproduces every number.

#### [day4#memo-from-numbers] Every number in the memo comes from the comparison file, none typed by hand

*Lab 4.4, task 2*

Prompt for decision_memo.md:

```text
Decision. Switch to B, under the rule agreed before the run.
Evidence. On 120 golden items, B passes 83 (69.2%) and A 68 (56.7%): +12.5 points, paired 95% interval +6.7 to +18.3.
Cost and latency. +14% per completed task; Arabic p95 2,478 ms against 1,685.
Limits. The scripted stand-in, not a hosted model; an assumed price; synthetic items.
```

#### [day4#rerun-reproduces] Give the reviewer one command, and check that it reproduces the memo

*Lab 4.4, task 3*

```bash
# file: the memo's last line
cd labs && python compare.py --rerun
```

- On the stand-in: every number identical.
- On a hosted model: numbers inside the stated intervals, not identical; say so in the memo.

#### [day4#capstone-plan] Choose your capstone application and fix its rules today

*Lab 4.4, task 4*

- The application: Bayan, or one you work on, with synthetic or permitted data.
- The failure modes you expect, to confirm by reading traces.
- The grader and who labels for it.
- The minimum effect of interest and the critical modes: now, before any result.

- **labs/capstone/.** The brief, the plan and README templates, and a starter suite with a gate for any application.

#### [day4#checkpoint-4] "B is better"

*Checkpoint*

**Question:** The platform engineer's memo to the head of licensing reads, in full: "B is better than A on our golden set. Recommend switching." What does it most need before she can act on it?

- A. A longer explanation of how B works: the reranker, the new prompt and why each of them helps
- B. A chart of the pass rates
- C. The size of the gain with its interval, cost and latency, limits, and a re-run command
- D. The platform engineer's manager's approval

#### [day4#lab-4-4] Decision memo and capstone plan

Lab 4.4 · 25 min

Draft the decision memo from the comparison results, check that its re-run command reproduces them, and choose the capstone application.

[D4_4_decision_memo.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_4_decision_memo.ipynb)

- [ ] Load the comparison results (4 min)
- [ ] Write the memo from the numbers (9 min)
- [ ] A re-run command, checked to reproduce (6 min)
- [ ] Choose the capstone application and plan it (6 min)
- [ ] ✱ Stretch: Review a neighbour's memo with the reviewer's checklist

#### [day4#day-4-recap] Three things to keep from today

*Day 4 recap*

- **Freeze and hash.** A versioned golden set without leaks, checked by its hash.
- **Gate with a margin.** Critical modes only, a noise margin, an exit code, a log.
- **Watch and report.** Signals, a review queue, classified fields; a memo with a re-run command.

#### [day4#tomorrow-capstone] Your suite, your gate, your defence

*Next · Capstone day*

Build on your plan, run the gate once passing and once failing, and defend one design decision in eight minutes, re-running one evaluator live.
