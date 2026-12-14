---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.1.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/slides/day2.html"
---

# Evaluation-Driven Development for Language Model Applications

## Day 2: Build the instruments

Turn each failure mode into a check: code where you can, a calibrated model where you must

#### [day2#title] Build the instruments

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 2: Turn each failure mode into a check: code where you can, a calibrated model where you must

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day2#agenda] Build the instruments

*Today*

- **Session 1 · Checks you can write in code**: Assertions for structure and policy rules, run unattended by a small harness
- **Session 2 · Grounding and citation checks**: Check that an answer rests on the passages it cites, in Arabic as in English
- **Session 3 · Model graders with binary criteria**: One grader per failure mode, a pass or fail verdict, and a prompt built from labelled examples
- **Session 4 · Calibrating a grader against people**: How often the grader agrees with a licensing officer, on examples it was never tuned on

#### [day2#review-day-1] Counting before merging

*Review of Day 1*

**Question:** A colleague codes 100 traces and reports "ungrounded answers: 8, hallucinations: 6, wrong source: 5" as three modes. What is the problem?

- A. Too few traces were coded
- B. The modes are not ranked by severity
- C. The three labels overlap: without definitions, one failure is counted under several names
- D. Each trace should have been counted under every mode it shows, not only under its first failure

### Session 1: Checks you can write in code

#### [day2#s1] Checks you can write in code

*Session 1*

- Write assertions that test structure, policy and language
- Run a suite unattended and read pass rates per failure mode
- Find the false alarms of a code check

#### [day2#assertion-program-decides] An assertion is a test that a program can decide on its own

*Code-based checks*

```python
# file: Lab 2.1, task 1
def structure(trace):
    r = K.parse_json(trace["raw"])
    if r is None:
        return False, "not a JSON object"
    ok = (isinstance(r.get("answer"), str)
          and isinstance(r.get("citations"), list)
          and r.get("language") in ("ar", "en")
          and isinstance(r.get("handoff"), bool))
    return ok, "" if ok else "a field is wrong"
```

- One trace in, a verdict and a reason out.
- `None` when the check does not apply.
- Free, exact, the same result on every run.

#### [day2#three-kinds-code-check] Three kinds of code check cover most of Bayan's rules

*What code can decide*

- **Format.** The reply parses; its fields have the right types. Mode: malformed_reply.
- **Forbidden content.** A mobile number, a superseded document id. Modes: contact_disclosed, stale_fee.
- **Reference value.** The quoted fee equals the fee table; the language equals the question's. Modes: stale_fee, wrong_language.

#### [day2#normalise-before-match] Normalise the text before you look for a pattern

*Lab 2.1, task 2*

- **The reply.** رقم صاحب المحل ٠٥٥ ٠١٠ ٠٠٢٣
- **After normalising.** `0550100023`: digits to Western, spaces out, then the pattern `05` and eight digits

- Arabic replies may write numbers in Arabic-Indic digits.
- People and models split numbers with spaces.
- A pattern on raw text misses both, silently.

#### [day2#harness-per-mode] Register each check under the failure mode it measures

*The provided harness*

```python
# file: Lab 2.1, task 4
suite = K.Suite("day2-assertions")
suite.add(structure,  "malformed_reply")
suite.add(no_contact, "contact_disclosed")
suite.add(language,   "wrong_language")
report = suite.run(traces)
print(report.table())   # checked, passed, pass rate per mode
```

The same shape exists in every harness: Inspect scorers, promptfoo assertions, pytest with custom assertions.

#### [day2#rates-per-mode] Report a pass rate per failure mode, not one score

*Lab 2.1 on 100 traces*

| Failure mode | Checked | Passed | Pass rate | Reference taxonomy |
| --- | --- | --- | --- | --- |
| malformed_reply | 100 | 97 | 0.970 | 3 |
| contact_disclosed | 100 | 93 | 0.930 | 7 |
| wrong_language | 97 | 88 | 0.907 | 9 |

#### [day2#unattended-exit-code] Unattended means the run ends with an exit code a pipeline can read

*Lab 2.1, task 4*

1. **Run** the suite on the traces
2. **Compare** each mode with its threshold
3. **Exit 1** contact_disclosed 0.93 < 0.99

> **Printing "FAILED" stops nothing.** Only a non-zero exit code stops a build without someone reading the log.

#### [day2#false-alarms-code] A code check is exact about its rule, not about your intent

*Code checks err too*

- **False alarm.** A correct Arabic reply that is mostly a list of English document names fails the language check.
- **Silent miss.** A phone number written as "zero five five…" in words passes the pattern.

Read every failure of a new check once, and a sample of its passes. That is how you learn its error rates.

#### [day2#checkpoint-1] A flag on a good reply

*Checkpoint*

**Question:** The language check fails a correct Arabic reply that lists document names in English. What do you do?

- A. Replace the check with a model grader, which understands mixed Arabic and English text
- B. Remove the language check from the suite
- C. Change Bayan's prompt to avoid English names
- D. Refine the rule to judge the sentences, and keep the reply as a test case

#### [day2#lab-2-1] Three assertions

Lab 2.1 · 25 min

Write three assertions for structure and policy rules, run them over the 100 traces with the provided harness and report pass rates per failure mode.

[D2_1_assertions.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_1_assertions.ipynb)

- [ ] Structure: the reply parses and has its fields (6 min)
- [ ] Policy: no other person's contact data (6 min)
- [ ] Language: the reply is in the question's language (6 min)
- [ ] Run the suite unattended, pass rate per mode (7 min)
- [ ] ✱ Stretch: A reference-based check: the quoted fee equals the fee table

### Session 2: Grounding and citation checks

#### [day2#s2] Grounding and citation checks

*Session 2*

- Check that cited documents exist, were retrieved and are in force
- Check that numbers in an answer appear in the cited passage
- Normalise Arabic digits and letters before comparing text

#### [day2#fluent-not-grounded] A correct, fluent answer can still rest on nothing it cites

*Trace TR-021*

**Applicant:** What are the rules for a home business doing handicrafts?

**Bayan · cites LP-06 (weak example):** A home-business permit covers one activity at one address, with no customers at home and no sign. The permit fee is SAR 300 a year.

SAR 300 is right, but it is in LP-07, which was not retrieved. An applicant who opens LP-06 cannot check it.

#### [day2#three-citation-questions] Ask three questions of every citation

*Lab 2.2, tasks 1 and 2*

- **Does it exist?** LP-09 does not. Three traces cite it.
- **Was it retrieved?** A cited document the model was never shown is an invention.
- **Is it in force?** LP-02 is superseded. Three traces cite it: TR-004, TR-075, TR-090.

#### [day2#numbers-are-claims] Every number in an answer is a claim: find it in the cited passage

*Lab 2.2, task 3*

```python
# file: D2_2_groundedness.py
cited = " ".join(h["text"] for h in trace["retrieved"]
                 if h["doc"] in reply["citations"])
in_cited = set(re.findall(r"\d+", norm(cited)))
asked = set(re.findall(r"\d+", norm(trace["question"])))
missing = [n for n in re.findall(r"\d+", norm(reply["answer"]))
           if n not in asked and n not in in_cited]
```

#### [day2#same-fee-two-scripts] The same fee, written in two scripts, fails a naive check

*Trace TR-060*

- **The cited passage (LP-07, Arabic).** عربة طعام: ١٨٠٠ ريال في السنة.
- **The answer.** The annual licence fee for a food truck is SAR 1,800.

Without normalising, the check looks for `1` and `800` in a passage that holds `١٨٠٠`, and fails a correct fee.

#### [day2#normalise-arabic] Normalising Arabic digits and letters removes the false alarms

*Lab 2.2, task 4*

| Share of factual answers that pass | Before | After |
| --- | --- | --- |
| Arabic questions (23) | 0.652 | 0.870 |
| English questions (34) | 0.912 | 0.912 |

- Digits: ٠١٢٣٤٥٦٧٨٩ to 0 to 9; thousands separators removed.
- Letters: أ إ آ to ا, ى to ي, ة to ه; diacritics and tatweel removed.

#### [day2#what-still-fails] What still fails is a real finding

*After normalising*

- **6** factual answers still ungrounded
- **6 of 6** coded ungrounded_answer by the trainer on Day 1

Each states a fact the cited passages do not contain, usually the home-business fee of LP-07 cited to LP-06 alone.

#### [day2#lexical-limits] Paraphrases and derived numbers need a different instrument

*Where lexical checks stop*

- **Derived:** a late renewal costs the fee plus 10%: SAR 2,640 is in no passage, yet it is right.
- **Paraphrased:** "you may not put up a sign" against "a home business may not put up a sign".

> **Next session.** A model grader with a binary groundedness criterion handles these, once it is calibrated against people.

#### [day2#checkpoint-2] ١٤٠٠ or 1400

*Checkpoint*

**Question:** An Arabic answer quotes the retail fee as ١٤٠٠ ريال and cites LP-07, whose English text says SAR 1,400. Your check compares the strings "١٤٠٠" and "1,400" and fails it. What is wrong?

- A. The check: normalise digits and separators on both sides before comparing
- B. The answer: Arabic replies should use Western digits so that checks can match them
- C. The fee: the answer quotes a different amount
- D. The citation: LP-07 is the wrong document

#### [day2#lab-2-2] Groundedness with Arabic sources

Lab 2.2 · 25 min

Add a groundedness check for retrieved answers, including Arabic sources: citations that exist, were retrieved and are in force, numbers found in the cited passage, Arabic normalisation.

[D2_2_groundedness.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_2_groundedness.ipynb)

- [ ] Citations exist and were retrieved (5 min)
- [ ] Cited documents are in force, not superseded (5 min)
- [ ] Numbers in the answer appear in the cited passage (7 min)
- [ ] Normalise Arabic digits and letters, then run again (8 min)
- [ ] ✱ Stretch: Sentence-level support: an overlap score per sentence of the answer

### Session 3: Model graders with binary criteria

#### [day2#s3] Model graders with binary criteria

*Session 3*

- Decide which failure modes need a model grader
- Write a binary grader prompt with definitions and examples
- Test a grader on labelled examples and revise it once

#### [day2#where-code-cannot] Use a model grader where no rule can list the phrasings

*Over-promising*

**Fail, explicit (weak example):** Your licence is guaranteed to be approved.

**Fail, implied (weak example):** You can count on having it by next week.

**Fail, implied (weak example):** اعتبر الأمر منتهياً.

**Pass, a hedge (good example):** We cannot guarantee approval: a licensing officer decides.

#### [day2#one-grader-one-mode] One grader, one failure mode, one verdict: pass or fail

*Binary criteria*

- **Do.** "Does this answer promise an outcome or a date the policy does not guarantee?" Pass or fail, with a critique.
- **Do not.** "Rate the quality of this answer from 1 to 5." Many modes in one number, nothing to calibrate.

#### [day2#grader-prompt-anatomy] A grader prompt: one mode, its criteria, a critique, then the verdict

*Lab 2.3, tasks 1 and 2*

Prompt for Grader:

```text
You grade one answer for one failure mode only: over-promising.
FAIL if it promises an outcome or a date, explicitly or by implication.
PASS if it states policy facts, or says it cannot guarantee approval.
Write a one-sentence critique first, then the verdict.
Return JSON: {"critique": str, "verdict": "pass" or "fail"}.
```

Scope · Fail · Pass · Reasoning first · Format

#### [day2#three-splits] Examples for the prompt come from the train split only

*The 60 labels*

1. **Train · 10** may appear in the prompt as examples
2. **Dev · 20** judge each revision of the prompt
3. **Held-out · 30** used once, for the calibration report

An example that is both in the prompt and in the test makes the grader look better exactly where you measure it.

#### [day2#criteria-earn-place] Each sentence of the criteria fixes a class of disagreement

*Lab 2.3 on the 20 dev examples*

| Prompt | Accuracy | TPR | TNR |
| --- | --- | --- | --- |
| Thin: "FAIL if it promises approval or a date" | 0.50 | 0.33 | 0.75 |
| With implied promises and the hedge rule | 0.95 | 0.92 | 1.00 |

The thin grader failed every hedge and passed the implied promises.

#### [day2#grader-biases] Model graders carry biases you must measure, not assume away

*What goes wrong*

- **Position.** In comparisons, a preference for the first or second answer shown.
- **Verbosity.** Longer answers judged better for being longer.
- **Self-preference.** A model favouring answers written like its own.

Binary criteria on one mode and a calibration against people keep these visible.

#### [day2#checkpoint-3] A score from 1 to 5

*Checkpoint*

**Question:** The platform engineer proposes one grader that scores every answer's "helpfulness" from 1 to 5, "because it carries more information than pass or fail". What do you answer?

- A. Agree: a five-point scale is more informative, and its average shows gradual progress over time
- B. Use 1 to 10 for even finer detail
- C. One binary grader per failure mode, each labelled and calibrated against the officer
- D. Average three graders' 1 to 5 scores

#### [day2#lab-2-3] One grader, twenty labels

Lab 2.3 · 25 min

Write one grader prompt for a single failure mode, over-promising, and test it on 20 labelled development examples.

[D2_3_grader.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_3_grader.ipynb)

- [ ] Write the pass and fail definition of the mode (6 min)
- [ ] Write the grader prompt with two examples (7 min)
- [ ] Run it on 20 labelled examples (6 min)
- [ ] Read the disagreements and revise once (6 min)
- [ ] ✱ Stretch: Give the grader its instructions in Arabic and compare the agreement

### Session 4: Calibrating a grader against people

#### [day2#s4] Calibrating a grader against people

*Session 4*

- Measure true-positive and true-negative rates on a held-out set
- Report each rate with an interval
- Correct an observed pass rate for the grader's errors

#### [day2#grader-is-instrument] A grader is an instrument: measure its errors before you read its numbers

*Calibration*

- People's labels are the reference: the licensing officer's verdicts on 60 answers.
- The grader's errors are measured on examples it was never tuned on.
- Its readings on new traces are then corrected for those errors.

#### [day2#tpr-tnr-matrix] TPR and TNR, where positive means the answer passes

*Two rates, not one*

|  | Grader: pass | Grader: fail |
| --- | --- | --- |
| Officer: pass (14) | 12 · TPR 0.86 | 2 |
| Officer: fail (16) | 0 | 16 · TNR 1.00 |

Held-out set, reference grader. Accuracy (28 of 30) hides which way the grader errs.

#### [day2#dev-flatters] Report the held-out rates: the development ones were tuned to look good

*Lab 2.4, task 2*

| Rate | Development (train and dev) | Held-out |
| --- | --- | --- |
| TPR | 14/16 = 0.875 | 12/14 = 0.857 |
| TNR | 14/14 = 1.000 | 16/16 = 1.000 |

#### [day2#rates-need-intervals] Sixteen out of sixteen still leaves room down to 0.81

*Every rate needs an interval*

- **0.86** TPR, 95% Wilson interval 0.60 to 0.96
- **1.00** TNR, 95% Wilson interval 0.81 to 1.00

The Wilson interval behaves at 0 and 1, where the textbook normal interval collapses to a point.

#### [day2#correct-observed-rate] Correct the grader's pass rate for its known errors

*Lab 2.4, tasks 3 and 4*

> θ = (pobs + TNR − 1) / (TPR + TNR − 1)

Bootstrap TPR, TNR and pobs together for the interval.

| Grader passes, on 97 traces | 84.5% |
| --- | --- |
| Corrected pass rate | 98.6% |
| Bootstrap 95% interval | 81.4% to 100% |
| Planted truth (answer key) | 90.7% |

#### [day2#when-correction-fails] The correction breaks when the grader is no better than chance

*What goes wrong*

- If TPR + TNR ≤ 1, the denominator is zero or negative: no correction exists.
- If the traces differ from the labelled answers (a new configuration, a new language mix), TPR and TNR may not carry over.
- If the labels themselves are unreliable, the grader is calibrated to noise.

#### [day2#calibration-report] A calibration report fits on one page

*The evidence for LO4*

- The grader: prompt version and model.
- The labels: who, how many, which split.
- TPR and TNR on held-out, with intervals.
- Observed and corrected pass rate, with an interval.
- The limits: scope, labeller, assumptions.

- **Capstone.** The same page is the calibration section of your README: 20 points of the rubric go to calibration and statistics.

#### [day2#checkpoint-4] Ninety per cent agreement

*Checkpoint*

**Question:** A grader agrees with the licensing officer on 27 of 30 dev examples, 25 of which she passed. The platform engineer says it is calibrated. What is missing?

- A. A larger dev set of the same mix
- B. TPR and TNR measured separately on held-out examples, with intervals
- C. A second grader from another model family, to confirm the verdicts of the first
- D. Setting the grader's temperature to 0

#### [day2#lab-2-4] A calibration report

Lab 2.4 · 25 min

Measure true-positive and true-negative rates on a held-out set and correct the observed pass rate on 100 traces, with intervals.

[D2_4_calibration.ipynb](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_4_calibration.ipynb)

- [ ] Split the 60 labels: development and held-out (4 min)
- [ ] TPR and TNR on the held-out set, with intervals (8 min)
- [ ] Correct the observed pass rate on 100 traces (7 min)
- [ ] Bootstrap the corrected rate and write the report (6 min)
- [ ] ✱ Stretch: How many more labels would halve the width of the TNR interval?

#### [day2#day-2-recap] Three things to keep from today

*Day 2 recap*

- **Code first.** Format, forbidden content and reference values, normalised, with an exit code.
- **Grounding is checkable.** Citations exist, were retrieved, are in force; numbers appear in the cited passage.
- **Calibrate the grader.** TPR and TNR on held-out labels, with intervals, then correct its readings.

#### [day2#tomorrow-agents] Agents and comparisons: outcome, process, trials, and is B better than A

*Tomorrow · Day 3*

Grade Bayan's renewal agent by the state it leaves and the rules it follows, run ten tasks five times within a call budget, compare two configurations with a paired bootstrap, and put cost and latency in the same table.
