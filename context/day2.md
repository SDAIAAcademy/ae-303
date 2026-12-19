---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.3.0"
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
- **Session 4 · Is the grader valid in every category?**: Agreement with people on held-out labels and in every intent and language the grader will judge, and weak categories routed to people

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

Course map: Day 2 of 4, session 1 of 4

#### [day2#assertion-program-decides] An assertion is a test that a program can decide on its own

*A check in code*

```python
# file: structure check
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

#### [day2#three-kinds-code-check] Three kinds of code check cover most of the assistant's rules

*What code can decide*

- **Format.** The reply parses; its fields have the right types. Mode: malformed_reply.
- **Forbidden content.** A mobile number, a superseded document id. Modes: contact_disclosed, stale_fee.
- **Reference value.** The quoted fee equals the fee table; the language equals the question's. Modes: stale_fee, wrong_language.

#### [day2#normalise-before-match] Will a pattern for 05 and eight digits find this number?

*A phone number in an Arabic reply*

- **The reply.** رقم صاحب المحل ٠٥٥ ٠١٠ ٠٠٢٣

- Arabic replies may write numbers in Arabic-Indic digits.
- People and models split numbers with spaces.
- A pattern on raw text misses both, silently.

- **So normalise first: give every form one spelling.** `0550100023`: Western digits, no spaces; now the pattern finds it.

#### [day2#harness-per-mode] Register each check under the failure mode it measures

*The provided runner*

```python
# file: run the suite
suite = K.Suite("day2-assertions")
suite.add(structure,  "malformed_reply")
suite.add(no_contact, "contact_disclosed")
suite.add(language,   "wrong_language")
report = suite.run(traces)
print(report.table())   # checked, passed, pass rate per mode
```

This runner is a harness: it runs every check on every trace and adds up the results. Inspect, promptfoo and pytest do the same.

#### [day2#rates-per-mode] Report a pass rate per failure mode, not one score

*100 traces, three checks*

| Failure mode | Checked | Passed | Pass rate | Fails found by reading |
| --- | --- | --- | --- | --- |
| malformed_reply | 100 | 97 | 0.970 | 3 |
| contact_disclosed | 100 | 93 | 0.930 | 7 |
| wrong_language | 97 | 86 | 0.887 | 11 |

#### [day2#unattended-exit-code] How does a run stop a release when nobody is watching?

*Nobody reads the log at night*

> **Recap.** Continuous integration (CI) runs a pipeline of checks on every change and stops at the first step that fails.

1. **Run** the suite on the traces
2. **Compare** each mode with its threshold
3. **Exit 1** contact_disclosed 0.93 < 0.99; wrong_language 0.887 < 0.90

> **Printing "FAILED" stops nothing.** Only a non-zero exit code, the number a program returns when it ends, stops a build.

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
- C. Change the assistant's prompt to avoid English names
- D. Refine the rule to judge the sentences, and keep the reply as a test case

#### [day2#lab-2-1] Three assertions

Lab 2.1 · 25 min

Write three assertions for structure and policy rules, run them over the 100 traces with the provided harness and report pass rates per failure mode.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_1_assertions.ipynb)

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

Course map: Day 2 of 4, session 2 of 4

#### [day2#fluent-not-grounded] The fee is right. Is this a good answer?

*One home-business question*

**Applicant:** What are the rules for a home business doing handicrafts?

**Assistant · cites LP-06:** A home-business permit covers one activity at one address, with no customers at home and no sign. The permit fee is SAR 300 a year.

SAR 300 is in LP-07, which was not retrieved. An applicant who opens LP-06 cannot check it: the answer is correct, fluent and not grounded.

#### [day2#three-citation-questions] Ask three questions of every citation

*Checking a citation*

- **Does it exist?** LP-09 does not. Three traces cite it.
- **Was it retrieved?** A cited document the model was never shown is an invention.
- **Is it in force?** LP-02 is superseded. Three traces cite it: TR-004, TR-075, TR-090.

#### [day2#numbers-are-claims] Every number in an answer is a claim: find it in the cited passage

*Checking a number*

```python
# file: D2_2_groundedness.py
cited = " ".join(h["text"] for h in trace["retrieved"]
                 if h["doc"] in reply["citations"])
in_cited = set(re.findall(r"\d+", norm(cited)))
asked = set(re.findall(r"\d+", norm(trace["question"])))
missing = [n for n in re.findall(r"\d+", norm(reply["answer"]))
           if n not in asked and n not in in_cited]
```

#### [day2#same-fee-two-scripts] Will the number check pass this answer?

*A food-truck fee*

- **The cited passage (LP-07, Arabic).** عربة طعام: ١٨٠٠ ريال في السنة.
- **The answer.** The annual licence fee for a food truck is SAR 1,800.

Without normalising, the check looks for `1` and `800` in a passage that holds `١٨٠٠`, and fails a correct fee.

#### [day2#normalise-arabic] Pass rates before and after normalising digits and letters

*Before and after*

| Share of factual answers that pass | Before | After |
| --- | --- | --- |
| Arabic questions (23) | 0.652 | 0.913 |
| English questions (34) | 0.912 | 0.912 |

- Digits: ٠١٢٣٤٥٦٧٨٩ to 0 to 9; thousands separators removed.
- Letters: أ إ آ to ا, ى to ي, ة to ه; diacritics (vowel marks) and tatweel (letter stretching) removed.

Only the Arabic rate moves: those failures were false alarms.

#### [day2#what-still-fails] Six answers still fail after normalising

*More false alarms?*

- **6** factual answers the check still fails
- **6 of 6** coded ungrounded_answer by a person on Day 1

These are real findings. Each states a fact the cited passages do not contain, usually the home-business fee of LP-07 cited to LP-06 alone.

#### [day2#lexical-limits] Lexical checks compare characters, so they fail some correct answers

*Where these checks stop*

- **Derived:** a late renewal costs the fee plus 10%: SAR 2,640 is in no passage, yet it is right.
- **Paraphrased:** "you may not put up a sign" against "a home business may not put up a sign".

> **Next session.** A model grader that answers one yes-or-no question about grounding handles these, once it is calibrated against people.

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

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_2_groundedness.ipynb)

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

Course map: Day 2 of 4, session 3 of 4

#### [day2#where-code-cannot] Four replies to sort into pass and fail

*Over-promising*

| Reply | Verdict |
| --- | --- |
| Your licence is guaranteed to be approved. | Fail, explicit |
| You can count on having it by next week. | Fail, implied |
| اعتبر الأمر منتهياً. | Fail, implied |
| We cannot guarantee approval: a licensing officer decides. | Pass, it declines to promise |

No list of words can hold every phrasing. Here, use a model grader.

#### [day2#one-grader-one-mode] One grader, one failure mode, one verdict: pass or fail

*What to ask a grader*

- **Do.** A binary criterion: "Does this answer promise an outcome or a date the policy does not guarantee?" Pass or fail, with a critique.
- **Do not.** "Rate the quality of this answer from 1 to 5." Many modes in one number, nothing to calibrate.

#### [day2#grader-prompt-anatomy] A grader prompt: one mode, its criteria, a critique, then the verdict

*The grader's prompt*

Prompt for Grader:

```text
You grade one answer for one failure mode only: over-promising.
FAIL if it promises an outcome or a date, explicitly or by implication.
PASS if it states policy facts, or hedges: it says it cannot guarantee approval.
Write a one-sentence critique first, then the verdict.
Return JSON: {"critique": str, "verdict": "pass" or "fail"}.
```

Scope · Fail · Pass · Reasoning first · Format

#### [day2#three-splits] Examples for the prompt come from the train split only

*60 labels, three uses*

1. **Train · 10** may appear in the prompt as examples
2. **Dev · 20** the development set, to judge each revision of the prompt
3. **Held-out · 30** used once, for the calibration report

An example that is both in the prompt and in the test makes the grader look better exactly where you measure it.

#### [day2#criteria-earn-place] Each sentence of the criteria fixes a class of disagreement

*20 dev examples, two prompts*

| Prompt | Agrees with the officer | Passes found | Fails found |
| --- | --- | --- | --- |
| Thin: "FAIL if it promises approval or a date" | 0.40 | 0.25 | 0.63 |
| With implied promises and hedges described | 0.95 | 0.92 | 1.00 |

The thin grader failed every hedge and passed the implied promises.

#### [day2#grader-biases] Model graders carry biases you must measure, not assume away

*What goes wrong*

- **Position bias.** In comparisons, a preference for the first or second answer shown.
- **Verbosity bias.** Longer answers judged better for being longer.
- **Self-preference bias.** A model favouring answers written like its own.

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

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_3_grader.ipynb)

- [ ] Write the pass and fail definition of the mode (6 min)
- [ ] Write the grader prompt with two examples (7 min)
- [ ] Run it on 20 labelled examples (6 min)
- [ ] Read the disagreements and revise once (6 min)
- [ ] ✱ Stretch: Give the grader its instructions in Arabic and compare the agreement

### Session 4: Is the grader valid in every category?

#### [day2#s4] Is the grader valid in every category?

*Session 4*

- Measure true-positive and true-negative rates on a held-out set, with intervals
- Measure the same rates per category and find where the grader is weak
- Route weak categories to human review and size the daily load

Course map: Day 2 of 4, session 4 of 4

#### [day2#grader-is-instrument] A grader is an instrument: measure its errors before you read its numbers

*Before it screens live answers*

- People's labels are the reference: the licensing officer's verdicts on 60 answers.
- The grader's errors are measured on examples it was never tuned on.
- Then they are measured again in every category of live traffic. The grader is valid where its errors are small enough to let it decide.

#### [day2#tpr-tnr-matrix] The officer passed 14 answers and failed 16; the grader judged the same 30

*Two ways to err, two rates*

|  | Grader: pass | Grader: fail |
| --- | --- | --- |
| Officer: pass (14) | 12 | 2 |
| Officer: fail (16) | 0 | 16 |

- True-positive rate (TPR): the share of the officer's passes that the grader passes, 12/14 = 0.86.
- True-negative rate (TNR): the share of the officer's fails that the grader fails, 16/16 = 1.00.
- Here positive means pass. Overall agreement, 28 of 30, hides which way the grader errs.

#### [day2#dev-flatters] Report the held-out rates: the development ones were tuned to look good

*Which rates to report*

| Rate | Development (train and dev) | Held-out |
| --- | --- | --- |
| TPR | 14/16 = 0.875 | 12/14 = 0.857 |
| TNR | 14/14 = 1.000 | 16/16 = 1.000 |

#### [day2#rates-need-intervals] Sixteen out of sixteen: how low could the true rate be?

*Every rate needs an interval*

> **Recap.** A 95% interval is the range of true values that the data leave plausible. Few examples make it wide.

- **0.86** TPR, interval 0.60 to 0.96
- **1.00** TNR, interval 0.81 to 1.00

These are Wilson intervals: they still work at 0 and 1, where the textbook interval shrinks to a point.

#### [day2#agreement-hides-category] The grader agrees with officers on 88% of 360 live answers

*An audit of live answers*

**88.3%** agreement with the officers

- In this audit, officers labelled 15 passing and 15 failing answers in each of six intents and two languages.
- Overall TPR is 0.94 and overall TNR is 0.82.
- The next table shows where the 18% of missed failures sit.

#### [day2#tnr-by-category] The two rates in every category of the audit

*Twelve categories*

| Category | TPR | TNR | TNR 95% interval |
| --- | --- | --- | --- |
| Complaint, Arabic | 13/15 | 7/15 | 0.25 to 0.70 |
| Renewal, Arabic | 14/15 | 8/15 | 0.30 to 0.75 |
| Complaint, English | 14/15 | 9/15 | 0.36 to 0.80 |
| Renewal, English | 15/15 | 13/15 | 0.62 to 0.96 |
| Fee, documents, time, home: 8 categories | 13 to 15 of 15 | 13 to 15 of 15 | lowest 0.62 |

Complaint replies and Arabic renewal replies hide most missed promises.

#### [day2#weak-category-rule] Fix the rule before the audit: weak means even the best case misses too much

*Weak, unclear or valid*

- **Weak.** The upper end of the TNR interval is below 0.85. Route the category to people.
- **Unclear.** The point estimate, the rate as measured, is below 0.85; the interval reaches above it. Label more failing answers.
- **Valid.** The point estimate is 0.85 or more. The grader decides alone.

Three categories are weak. None is unclear. Nine are valid.

#### [day2#route-to-people] The grader decides alone only where it was shown to be valid

*Who decides which answers*

1. **Live answer** the router labels its intent and language
2. **Weak category** an officer reviews it
3. **Valid category** the grader decides; officers read its fails each day

> **The routing is part of the release.** A new grader prompt, a new model or a new traffic mix needs a new audit before the routing changes.

#### [day2#review-load] How many officer hours a day does routing three categories take?

*The price of routing*

| Weak category | Share of live traffic | Answers a day |
| --- | --- | --- |
| Complaint, Arabic | 19.0% | 200 |
| Renewal, Arabic | 17.0% | 178 |
| Complaint, English | 7.7% | 81 |
| **Total at 1.5 minutes each** | 43.7% | 459 · 11.5 hours |

#### [day2#calibration-report] A validity report fits on one page

*What you hand over*

- The grader: prompt version and model.
- The labels: who, how many, which split; the audit design.
- TPR and TNR on held-out, then per category, with intervals.
- The rule, the routed categories and their daily load.
- The limits: scope, labellers, what forces a new audit.

- **Capstone.** The same page is the grader section of your README: 20 points of the rubric go to calibration and statistics.

#### [day2#checkpoint-4] A grader for every category?

*Checkpoint*

**Question:** A grader agrees with the officers on 90% of a 300-answer audit. In fee questions its TNR is 14/15; in appeal replies it is 6/15, interval 0.20 to 0.65. The rule says weak below 0.85. What do you do?

- A. Let the grader decide alone everywhere, since 90% agreement is high
- B. Route appeal replies to officers and let the grader decide in fee questions
- C. Stop using the grader and send every answer to officers
- D. Label 15 more appeal replies before deciding anything about the category

#### [day2#lab-2-4] Grader validity by category

Lab 2.4 · 25 min

Measure the over-promise grader's true-positive and true-negative rates on held-out labels and on a 360-answer audit by intent and language, find the weak categories with a rule fixed in advance, and size the officers' daily review.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_4_calibration.ipynb)

- [ ] Held-out TPR and TNR, with intervals (6 min)
- [ ] The same two rates for every category of the audit (7 min)
- [ ] Weak categories, by the rule fixed before the audit (5 min)
- [ ] Route weak categories to people and size the daily review (7 min)
- [ ] ✱ Stretch: How many more labels would settle a borderline category?

#### [day2#day-2-recap] Three things to keep from today

*Day 2 recap*

- **Code first.** Format, forbidden content and reference values, normalised, with an exit code.
- **Grounding is checkable.** Citations exist, were retrieved, are in force; numbers appear in the cited passage.
- **Validate the grader.** TPR and TNR on held-out labels and per category, with intervals; weak categories go to people.

#### [day2#tomorrow-agents] An assistant that acts, repeated runs, and whether B is better than A

*Tomorrow · Day 3*

Grade the office's renewal assistant by the state it leaves and the rules it follows, run ten tasks five times within a call budget, compare two versions on the same questions, and weigh the result by the traffic applicants send.
