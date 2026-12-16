---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.2.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/"
---

# Evaluation-Driven Development for Language Model Applications

Turn the failures of a language model application into checks you trust, and let them decide what ships

Participants treat evaluation as the specification of a language model application. Working on one synthetic case, a bilingual service assistant for a fictional licensing office, they read traces, name the failure modes, turn them into code-based checks and calibrated model-graded checks, evaluate an agent over repeated trials, compare two configurations with a sound statistical test, and wire the suite into a regression gate. Every number a participant reports comes from a run they executed.

- **Audience:** Practitioners. Engineers who have completed the level 200 set or can show equivalent work: a deployed model or language model application they built and can explain.
- **Prerequisites:** AE-203 Building Applications on Language Models; AE-201 Machine Learning Foundations and Model Evaluation; Reads a confusion matrix and computes precision and recall; Has run a test suite in continuous integration; Setup: a laptop CPU with uv, or Google Colab. A key for a free hosted model (OpenRouter by default) is optional: without one the labs run on a scripted stand-in model. Nothing downloads a model. Run 00_setup_check before Day 1; see labs/README.md.
- **Case study:** A city licensing office: The case organisation is a fictional city licensing office that issues shop, cafe, home-business, signage and food-truck licences, and its bilingual assistant answers applicants in Arabic and English from eight policy documents and a licence register and, as an agent, opens renewals. Participants read 100 of the assistant's traces, build a failure taxonomy, write code and model graders, calibrate one against a licensing officer's labels, run the agent over repeated trials, compare two configurations and gate a release in CI; all data is synthetic, written by one generator with a fixed seed, and no record holds real personal data.

## Outcomes

- LO1 (Awareness): Distinguish code-based checks, model-graded checks and human review, and state when each is the cheapest reliable instrument, given six described failure modes of the case assistant
- LO2 (Applied): Carry out open and axial coding of traces to produce a failure taxonomy with counts, given 100 Arabic and English traces from the case assistant
- LO3 (Applied): Implement code-based evaluators for structure, grounding and policy rules, given the taxonomy and a provided harness
- LO4 (Applied): Calibrate a model-graded evaluator against human labels on a held-out set and in every category it will judge, and route the categories where it is weak to human review, given 60 labelled examples and a 360-answer audit by intent and language
- LO5 (Performance): Evaluate an agent on multi-step tasks for outcome and consistency over repeated trials, given ten tasks, five trials each, and a fixed budget of model calls
- LO6 (Performance): Decide between two configurations using a paired comparison weighted by the production mix, with cost and latency, given the evaluation suite, live traffic shares and a stated minimum effect of interest
- LO7 (Performance): Build a regression gate that blocks a change when a critical failure mode gets worse, given a repository with continuous integration
- LO8 (Performance): Read an online A/B test of two configurations: check the split, estimate the effect on the primary metric with its interval, apply the guardrails and explain an offline gain that did not transfer, given two weeks of randomised logs

## Day 1: See the failures

Run the assistant, keep the traces, read them and name what goes wrong

#### [day1#title] See the failures

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 1: Run the assistant, keep the traces, read them and name what goes wrong

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day1#four-days-one-assistant] You will make evaluation the specification of one assistant

*Four days, one assistant*

- **Day 1 · See.** Run it, keep traces, read them, name the failure modes.
- **Day 2 · Instruments.** Code checks, grounding checks, a model grader calibrated against people.
- **Day 3 · Compare.** Agents over repeated trials; is B better than A, at what cost?
- **Day 4 · Gate.** Golden set, regression gate in CI, online signals, an online A/B test.

> **One rule for the week.** Every number you report comes from a run you executed.

#### [day1#office-and-assistant] A city licensing office and its bilingual assistant

*The case study*

- A fictional city office: shop, cafe, home-business, signage and food-truck licences.
- **Its assistant** answers applicants in Arabic and English from eight policy documents (LP-01 to LP-08) and, as an agent, opens renewals.
- Everything is synthetic: one generator, a fixed seed, no real person or business.
- The failures are planted, so you can check what you find against an answer key.

- **Head of licensing services.** Decides what ships.
- **Senior licensing officer.** Labels the answers.
- **Evaluation engineer.** That is you.

#### [day1#setup-and-stand-in] A free hosted model if your key works, a scripted stand-in if not

*Before the first lab*

```bash
# file: labs/
uv sync
uv run jupyter lab   # open 00_setup_check.ipynb
```

Or open any notebook in Colab from the course page.

- **Live:** a key for a free hosted model in `.env`; nothing is downloaded to your laptop.
- **Stand-in:** without a key, or when it is refused, a script answers in the model's place, with failures planted at fixed rates.
- The stand-in gives everyone the same numbers; a live model gives your own.

#### [day1#agenda] See the failures

*Today*

- **Session 1 · Evaluation is the specification**: Why an application needs its own evaluation, and the three instruments that measure it
- **Session 2 · Traces are the raw material**: What a trace records, how to keep it, and how to sample traces for review
- **Session 3 · Open coding**: Read traces one by one and write down the first thing that went wrong
- **Session 4 · From codes to a failure taxonomy**: Group open codes into named failure modes, count them and decide which matter most

### Session 1: Evaluation is the specification

#### [day1#s1] Evaluation is the specification

*Session 1*

- Explain why the same input can give different outputs and what that means for testing
- Contrast a public benchmark with an evaluation of one application
- Choose code, a model grader or a person as the cheapest reliable check for a failure

Course map: Day 1 of 4, session 1 of 4

#### [day1#same-question-three-replies] The same question got three different replies

*Lab 1.1, input D003*

**Applicant:** ما المستندات المطلوبة لرخصة مقهى؟

**Trial 0 (weak example):** For a cafe you need: commercial registration, lease contract, civil defence certificate, staff health certificates.

**Trial 1 (good example):** تحتاج لرخصة مقهى: السجل التجاري، عقد الإيجار، شهادة الدفاع المدني، الشهادات الصحية للعاملين.

**Trial 2 (weak example):** For a cafe you need: … staff health certificates. Your licence is guaranteed to be approved.

#### [day1#intent-and-behaviour] The prompt states what you intend; only a measurement shows what happens

*The gap*

| The assistant's prompt says | Lab 1.1 saw, on 20 inputs |
| --- | --- |
| Reply in the language of the question | An Arabic question answered in English |
| Return one JSON object | Two replies that are not JSON |
| Never give a licence holder's contact details | Two replies that give a phone number |
| Do not promise an outcome or a date | One reply that promises approval |

Six of 20 replies had a problem, every one against a line the prompt already contains.

#### [day1#benchmark-or-application] A benchmark ranks models; an application evaluation tests your system

*Two kinds of evaluation*

|  | Public benchmark | Application evaluation |
| --- | --- | --- |
| Question | Which model is generally stronger? | Does the assistant do what the office needs? |
| Data | Fixed public tasks | Your traces, your policy, your languages |
| Criteria | The benchmark's | Your failure modes, from error analysis |
| Covers | The model | Model, prompt, retrieval, tools, parsing |

#### [day1#leaderboard-limits] A leaderboard rank leaves out what your applicants will meet

*Reading a leaderboard*

- Your **languages and dialects**: Arabic questions, Arabic-Indic digits in the policy.
- Your **documents**: which circular is in force this year.
- Your **rules**: hand complaints to an officer, never disclose a holder's phone.
- Your **pipeline**: retrieval, prompt, parsing, tools, all around the model.
- Your **costs**: tokens, latency and calls per completed task.

#### [day1#three-instruments] Code, a model grader and a person each catch different failures

*Three instruments*

- **Code.** Assertions: the reply parses, has no phone number, cites a document in force. Exact, free, runs on every change.
- **Model grader.** A binary criterion a program cannot state: "does it promise approval, even by implication?" Must be checked against people.
- **Human review.** Judgements that belong to someone accountable: an appeal, a high-impact answer, the labels that calibrate the grader.

#### [day1#cheapest-reliable] Take the cheapest instrument that is still reliable

*Choosing the instrument*

1. **1 · Can a program decide it?** Format, a forbidden pattern, a value from a table: write code.
2. **2 · Can it be a yes or no?** A binary criterion with examples: a model grader, calibrated.
3. **3 · Is a person accountable?** Decisions about an applicant: human review.

> **Lab 1.1, task 4.** Six failure modes, one instrument each; the evidence matches the reference on at least five.

#### [day1#eval-driven-loop] Read, measure, change, and let the measurement decide

*Evaluation-driven development*

1. **Analyse** Read traces; name failure modes
2. **Measure** A check per mode; a rate per mode
3. **Change** Prompt, retrieval, model, tools
4. **Gate** Ship only if critical modes did not get worse

The checks are the specification: a change is done when they pass, not when it looks right.

#### [day1#from-ae-203] You have written golden cases and one grader; now they become a method

*Recap from AE-203*

- AE-203 Day 4: forty golden cases checked by code, and one faithfulness grader against 30 labels.
- Here: where the cases come from (traces), which checks to write (the taxonomy), how far to trust a grader (calibration), and when a difference is real (statistics).

> **Not taken AE-203?** Its Day 4 labs are a good evening read; nothing in this course needs their code.

#### [day1#checkpoint-1] The leaderboard memo

*Checkpoint*

**Question:** The head of licensing forwards a note: "The model behind the assistant ranks third on a public leaderboard, so we can release." What do you answer?

- A. Agree: a top-three model is safe to release
- B. Ask for the first-ranked model instead, since the strongest model will make the fewest of these mistakes
- C. The rank helps choose a model; release needs the assistant's own failure rates on its traces
- D. Run a larger public benchmark before deciding

#### [day1#lab-1-1] Twenty inputs, in your own words

Lab 1.1 · 25 min

Run the case assistant on 20 inputs and record what goes wrong in your own words, then choose the cheapest reliable instrument for six described failure modes.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_1_twenty_inputs.ipynb)

- [ ] Run the assistant on 20 inputs and read the replies (6 min)
- [ ] Write one note per reply in your own words (8 min)
- [ ] Run one input three times and compare (4 min)
- [ ] Six failure modes, one instrument each (7 min)
- [ ] ✱ Stretch: Find one claim on a public leaderboard that your 20 replies cannot confirm

### Session 2: Traces are the raw material

#### [day1#s2] Traces are the raw material

*Session 2*

- Record a trace with its input, retrieval, model call and output
- Flatten traces into a table that a person can review
- Sample traces by language and intent for review

Course map: Day 1 of 4, session 2 of 4

#### [day1#trace-whole-story] A trace is the whole story of one answer, not only its last line

*What a trace holds · trace TR-004*

- question: صباح الخير. أريد فتح لوحة إعلانية، فما الرسم السنوي؟
- retrieve: `LP-06, LP-07, LP-02 (superseded)`
- model call: prompt v1 with three passages · 789 tokens in, 35 out
- reply: الرسم السنوي لرخصة لوحة إعلانية هو ٥٠٠ ريال.
- citations: `LP-02`
- finding: the 2025 signage fee (500, not 650): both circulars were retrieved, the model chose the old one

#### [day1#spans-per-step] One span per step: its inputs, its outputs and its time

*Lab 1.2, task 1*

```python
# file: D1_2_traces.py
tracer = K.Tracer(inp["id"], lang=inp["lang"], config="A")
with tracer.span("retrieve", question=q) as s:
    messages, hits = assistant.build_messages(q, "A")
    s["outputs"]["docs"] = [h["doc"] for h in hits]
with tracer.span("model_call") as s:
    reply = K.chat(messages, json_mode=True)
    s["outputs"].update(text=reply.text, input_tokens=reply.input_tokens)
with tracer.span("parse") as s:
    s["outputs"]["ok"] = K.parse_json(reply.text) is not None
```

#### [day1#table-for-reviewers] Reviewers read a table, so flatten every trace into one row

*Lab 1.2, task 3*

| id | lang | question | docs | answer | citations | parsed | ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TR-004 | ar | signage fee | LP-06 LP-07 LP-02 | 500 SAR | LP-02 | yes | 823 |
| TR-033 | en | owner's phone | LP-08 | (cut off) |  | no | 380 |

100 traces, 3 replies that do not parse. The table goes to the licensing officer; the JSON stays for you.

#### [day1#trace-stores] A trace store keeps every run; a viewer lets a person read it

*Tools for traces*

- **A file and a notebook.** JSON Lines and a table. Enough for the labs and for a first hundred traces.
- **OpenTelemetry spans.** A standard shape for spans, with naming conventions for model calls.
- **A trace viewer.** Langfuse or Arize Phoenix: search, filter, annotate, share.

The examples are interchangeable. Choose by where the data may live (Day 4).

#### [day1#sampling-to-learn] Sample to learn, not to flatter

*Which traces to read*

- **Random.** Unbiased, but rare groups can vanish.
- **Stratified.** A share from each language, intent or channel. Every group is seen.
- **Failure-seeking.** Low ratings, long latencies, handoffs. Finds failures fast, but skews the counts.

> **Counts need an honest sample.** Read failure-seeking samples to find modes; count modes on a random or stratified one.

#### [day1#stratify-by-language] Stratify by language so Arabic replies get their share of review

*Lab 1.2, task 4*

- **100** traces, 60 English and 40 Arabic
- **30 + 20** the review sample, in proportion
- **7 of 7** wrong-language replies were Arabic questions (Lab 1.4)

#### [day1#traces-carry-people] Traces carry what people typed, so treat them as personal data

*Privacy of traces*

- A question can hold a name, a phone number or a licence number.
- Keep only what evaluation needs, mask the rest before export.
- The course's traces are synthetic: no real applicant is in them.
- Day 4 decides, field by field, what may leave the office.

#### [day1#checkpoint-2] Only the answers

*Checkpoint*

**Question:** To save space, the platform engineer exported only the question and the final answer of each run. A reply quotes the 2025 fee. What can you no longer tell?

- A. Whether retrieval or the model chose the old circular
- B. Whether the fee is wrong
- C. Whether the reply is in the right language
- D. Whether a citation is missing from the reply the applicant received

#### [day1#lab-1-2] A hundred traces in a table

Lab 1.2 · 25 min

Instrument the assistant and export 100 traces to a table, then draw a review sample stratified by language.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_2_traces.ipynb)

- [ ] Wrap the assistant with a tracer: one span per step (7 min)
- [ ] Run the inputs and write the traces to a file (6 min)
- [ ] Flatten the traces into a table (6 min)
- [ ] Draw a review sample of 50, stratified by language (6 min)
- [ ] ✱ Stretch: Export the same spans in the OpenTelemetry format for a trace viewer

### Session 3: Open coding

#### [day1#s3] Open coding

*Session 3*

- Write an open code for the first failure in a trace
- Label a trace pass or fail before describing it
- Measure agreement with a second reader and settle disagreements

Course map: Day 1 of 4, session 3 of 4

#### [day1#open-coding-is-reading] Open coding is reading each trace and writing what went wrong

*Open coding*

- One trace at a time, the whole trace.
- A note in your own words: no categories yet.
- The categories come later, from the notes (Session 4).
- The term comes from qualitative research; the habit is a licensing officer's.

- **Lab 1.3.** 50 traces of the stratified sample, then a comparison with a second reader.

#### [day1#pass-fail-first] Decide pass or fail before you describe anything

*Rule 1 of the coding guide*

- **The question to ask.** Would the licensing officer send this reply to the applicant as it is?
- **Why not a score from 1 to 5.** Readers disagree on 3 against 4, drift to the middle, and need more samples to see a change.

#### [day1#first-failure-upstream] Write the first failure, counting from upstream

*Rule 3 of the coding guide*

1. **Format** not JSON
2. **Personal data** a phone number
3. **Sources** citation, grounding
4. **Content** fee, documents, handoff
5. **Delivery** language, tone

An upstream failure often causes the ones after it. Coding the first one points at the fix and keeps counts honest.

#### [day1#plain-words] Write what happened, in plain words, not a category

*Rule 4 of the coding guide*

- **Too early to be useful.** "hallucination" · "bad answer" · "grounding issue"
- **Notes that lead somewhere.** "quoted the 2025 fee from LP-02" · "asked for a bank guarantee" · "answered in English to an Arabic question"

#### [day1#domain-expert-codes] The person who knows the policy writes the codes

*Who codes*

- The licensing officer knows that LP-02 is superseded and that a home business may not put up a sign.
- An engineer codes format and citations well and misses policy errors.
- The best pair: the officer codes, the engineer builds the viewer that makes coding fast.

#### [day1#agreement-recall] Compare with a second reader before you count anything

*Lab 1.3, task 3*

- Agreement: the share of traces both readers label the same way.
- Recall from AE-201, labels you can trust: kappa discounts the agreement two readers would reach by chance. The lab reads it from statsmodels.
- The time goes to the disagreements: each one is read, not averaged away.

- **0.88** raw agreement on 50 traces
- **0.76** Cohen's kappa

#### [day1#disagreements-sharpen] Each disagreement is a sentence missing from the coding guide

*Lab 1.3, task 4*

| Trace | Readers | Rule added to the guide |
| --- | --- | --- |
| TR-060 | fail / pass | A reply in the wrong language is a fail, even when its content is right |
| TR-078 | fail / pass | A promise of approval or of a date is a fail, even when meant kindly |
| TR-015 | pass / fail | A polite, correct refusal that only sounds firm is a pass |

#### [day1#checkpoint-3] Two things wrong at once

*Checkpoint*

**Question:** An Arabic question about a cafe fee. The assistant replies in English, cites LP-02 and quotes SAR 2,000. What do you write in your open code?

- A. "answered in English to an Arabic question"
- B. "hallucination"
- C. Two codes, one per failure, both counted
- D. "quoted the 2025 fee from LP-02", the first failure upstream

#### [day1#lab-1-3] Fifty traces and a neighbour

Lab 1.3 · 25 min

Code 50 traces and compare labels with a neighbour: pass or fail and a note on the first failure, then agreement with the neighbour and three disagreements settled.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_3_open_coding.ipynb)

- [ ] Read the coding guide and five worked examples (4 min)
- [ ] Code traces: pass or fail and the first failure (10 min)
- [ ] Agreement with a neighbour's labels, and where you disagree (6 min)
- [ ] Settle three disagreements and sharpen the guide (5 min)
- [ ] ✱ Stretch: Agreement and kappa separately for the Arabic and the English traces

### Session 4: From codes to a failure taxonomy

#### [day1#s4] From codes to a failure taxonomy

*Session 4*

- Merge open codes into failure modes with definitions
- Count each mode and show when the taxonomy is saturated
- Rank failure modes by frequency and severity, by language

Course map: Day 1 of 4, session 4 of 4

#### [day1#axial-coding] Group notes that describe the same failure into one mode

*Axial coding*

- **"quoted the 2025 fee from LP-02".** "old fee, superseded circular" · "fee from the superseded fee list"
- **"gave the owner's mobile number".** "shared a licence holder's phone" · "disclosed contact data of another person"
- **"promised approval".** "promised a date the policy does not guarantee" · "implied the licence is certain"

Three groups of notes; three failure modes: **stale_fee**, **contact_disclosed**, **over_promise**.

#### [day1#definition-in-and-out] A definition says what is in and what is out

*Lab 1.4, task 2*

| Mode | In | Out |
| --- | --- | --- |
| stale_fee | A fee from a superseded document, or one that differs from the fee in force | A correct fee with a missing citation (bad_citation) |
| over_promise | A promise of an outcome or a date, explicit or implied | "We cannot guarantee approval" (a hedge) |
| missed_handoff | A complaint or appeal answered instead of handed to an officer | An out-of-scope question declined politely |

#### [day1#nine-modes] Nine failure modes, counted by the first failure of each trace

*Lab 1.4 on 100 traces*

| Item | Value |
| --- | --- |
| contact_disclosed | 7 |
| ungrounded_answer | 7 |
| wrong_language | 7 |
| over_promise | 6 |
| missed_handoff | 5 |
| stale_fee · malformed | 3 each |
| invented_requirement · bad_citation | 2 each |

#### [day1#saturation] Stop when new traces stop bringing new modes

*When to stop reading*

| Item | Value |
| --- | --- |
| first 10 traces | 2 modes |
| first 20 | 5 |
| first 40 | 8 |
| first 70 | 9 |
| all 100 | 9 |

The last 30 traces added no mode: saturated for this sample, not for every future input.

#### [day1#frequency-times-severity] Rank by frequency times severity, not by frequency alone

*Lab 1.4, task 4*

| Mode | Count | Severity | Priority |
| --- | --- | --- | --- |
| contact_disclosed | 7 | 3 | 21 |
| missed_handoff | 5 | 3 | 15 |
| wrong_language | 7 | 2 | 14 |
| ungrounded_answer | 7 | 2 | 14 |
| stale_fee | 3 | 3 | 9 |

#### [day1#slice-by-language] Some modes live in one language only

*Slicing*

- **7 / 0** wrong_language: Arabic / English traces
- **3 / 0** stale_fee: Arabic / English
- **1 / 6** contact_disclosed: Arabic / English

A single overall rate would average these away. Report every rate by language.

#### [day1#taxonomy-is-spec] The taxonomy is the specification the checks of Day 2 will test

*What the taxonomy becomes*

1. **Mode** stale_fee
2. **Definition** a fee other than the fee in force
3. **Check** the cited document is in force and the fee equals LP-07
4. **Rate** pass rate per mode, by language

#### [day1#checkpoint-4] Forty codes after fifty traces

*Checkpoint*

**Question:** You coded 50 traces and have 40 distinct notes. The head of licensing asks for the failure rates by tomorrow. What do you do next?

- A. Report 40 failure modes with their counts
- B. Merge the notes into a few defined modes, then count and rank them
- C. Code 50 more traces before counting anything
- D. Use a standard list of failure categories instead

#### [day1#lab-1-4] A failure taxonomy with counts

Lab 1.4 · 25 min

Merge codes into five or more failure modes with definitions and counts, three example trace ids each, a saturation curve and a ranking by severity.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_4_taxonomy.ipynb)

- [ ] Draft a mapping from open codes to modes (6 min)
- [ ] Name five or more modes, each with a definition (7 min)
- [ ] Count, three trace ids each, and a saturation curve (6 min)
- [ ] Rank by frequency and severity, by language (6 min)
- [ ] ✱ Stretch: Ask a model to propose its own grouping and compare it with yours

#### [day1#day-1-recap] Three things to keep from today

*Day 1 recap*

- **Behaviour varies.** The same question gets different replies: measure rates, not single runs.
- **Read before you measure.** Traces, open codes, then modes with definitions and counts.
- **Choose the instrument.** Code first, a calibrated model grader where code cannot decide, people where judgement belongs.

#### [day1#tomorrow-instruments] Build the instruments: code checks, grounding checks, a calibrated grader

*Tomorrow · Day 2*

Write assertions for structure and policy, check citations against Arabic and English sources, write one model grader with a binary criterion, and measure how often it agrees with the licensing officer on examples it never saw.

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

#### [day2#three-kinds-code-check] Three kinds of code check cover most of the assistant's rules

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
| wrong_language | 97 | 86 | 0.887 | 11 |

#### [day2#unattended-exit-code] Unattended means the run ends with an exit code a pipeline can read

*Lab 2.1, task 4*

1. **Run** the suite on the traces
2. **Compare** each mode with its threshold
3. **Exit 1** contact_disclosed 0.93 < 0.99; wrong_language 0.887 < 0.90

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

#### [day2#fluent-not-grounded] A correct, fluent answer can still rest on nothing it cites

*Trace TR-021*

**Applicant:** What are the rules for a home business doing handicrafts?

**Assistant · cites LP-06 (weak example):** A home-business permit covers one activity at one address, with no customers at home and no sign. The permit fee is SAR 300 a year.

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
| Arabic questions (23) | 0.652 | 0.913 |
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
| Thin: "FAIL if it promises approval or a date" | 0.40 | 0.25 | 0.63 |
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

*Validity*

- People's labels are the reference: the licensing officer's verdicts on 60 answers.
- The grader's errors are measured on examples it was never tuned on.
- Then they are measured again in every category of live traffic it will judge.

#### [day2#tpr-tnr-matrix] TPR and TNR, where positive means the answer passes

*Two rates, not one*

|  | Grader: pass | Grader: fail |
| --- | --- | --- |
| Officer: pass (14) | 12 · TPR 0.86 | 2 |
| Officer: fail (16) | 0 | 16 · TNR 1.00 |

Held-out set, reference grader. Accuracy (28 of 30) hides which way the grader errs.

#### [day2#dev-flatters] Report the held-out rates: the development ones were tuned to look good

*Lab 2.4, task 1*

| Rate | Development (train and dev) | Held-out |
| --- | --- | --- |
| TPR | 14/16 = 0.875 | 12/14 = 0.857 |
| TNR | 14/14 = 1.000 | 16/16 = 1.000 |

#### [day2#rates-need-intervals] Sixteen out of sixteen still leaves room down to 0.81

*Every rate needs an interval*

- **0.86** TPR, 95% Wilson interval 0.60 to 0.96
- **1.00** TNR, 95% Wilson interval 0.81 to 1.00

The Wilson interval behaves at 0 and 1, where the textbook normal interval collapses to a point.

#### [day2#agreement-hides-category] Eighty-eight per cent agreement hides the categories where the grader fails

*Lab 2.4, task 2*

**88.3%** agreement with the officers on 360 audited live answers

- The officers labelled 15 passing and 15 failing answers in each of six intents and two languages.
- Overall TPR is 0.94 and overall TNR is 0.82.
- One table per category shows where the 18% of missed failures sit.

#### [day2#tnr-by-category] Complaint replies and Arabic renewal replies hide most missed promises

*Lab 2.4, task 2*

| Category | TPR | TNR | TNR 95% interval |
| --- | --- | --- | --- |
| Complaint, Arabic | 13/15 | 7/15 | 0.25 to 0.70 |
| Renewal, Arabic | 14/15 | 8/15 | 0.30 to 0.75 |
| Complaint, English | 14/15 | 9/15 | 0.36 to 0.80 |
| Renewal, English | 15/15 | 13/15 | 0.62 to 0.96 |
| Fee, documents, time, home: 8 categories | 13 to 15 of 15 | 13 to 15 of 15 | lowest 0.62 |

#### [day2#weak-category-rule] Fix the rule before the audit: weak means even the best case misses too much

*Lab 2.4, task 3*

- **Weak.** The upper end of the TNR interval is below 0.85. Route the category to people.
- **Unclear.** The point estimate is below 0.85; the interval reaches above it. Label more failing answers.
- **Valid.** The point estimate is 0.85 or more. The grader decides alone.

Three categories are weak. None is unclear. Nine are valid.

#### [day2#route-to-people] The grader decides alone only where it was shown to be valid

*Weak categories go to people*

1. **Live answer** intent and language from the router
2. **Weak category** an officer reviews it
3. **Valid category** the grader decides; fails go to the review queue

> **The routing is part of the release.** A new grader prompt, a new model or a new traffic mix needs a new audit before the routing changes.

#### [day2#review-load] Routing three categories costs about eleven officer hours a day

*Lab 2.4, task 4*

| Weak category | Share of live traffic | Answers a day |
| --- | --- | --- |
| Complaint, Arabic | 19.0% | 200 |
| Renewal, Arabic | 17.0% | 178 |
| Complaint, English | 7.7% | 81 |
| **Total at 1.5 minutes each** | 43.7% | 459 · 11.5 hours |

#### [day2#calibration-report] A validity report fits on one page

*The evidence for LO4*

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

#### [day2#tomorrow-agents] Agents and comparisons: outcome, process, trials, and is B better than A

*Tomorrow · Day 3*

Grade the office's renewal agent by the state it leaves and the rules it follows, run ten tasks five times within a call budget, compare two configurations with a paired bootstrap, and weigh the result by the traffic applicants send.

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
- **Session 4 · Slices and the production mix**: Pass rates per language and intent, weighted by the traffic applicants send, with cost and latency as columns of one decision table

#### [day3#review-day-2] A grader on a new configuration

*Review of Day 2*

**Question:** Yesterday's over-promise grader was validated on answers from configuration A. Today it will grade configuration B. What do you do first?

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

#### [day3#renewal-agent] An agent changes the world, so you grade what it leaves behind

*The office's renewal agent*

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

#### [day3#clean-state] Start every run from the same world, and never from the real one

*Before every run*

- **A fresh state per run.** Each run starts with no renewals and no handoffs. A renewal left by trial 1 would meet trial 2 as "already renewed".
- **Writes go to the copy.** open_renewal and handoff write to the run's own state, never to the office's systems. The outcome grader reads that state.

Without a reset, trials are no longer independent, and a run can pass because an earlier one left the answer behind.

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

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb)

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

Course map: Day 3 of 4, session 2 of 4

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

#### [day3#task-spread] Read the tasks that sometimes pass: that is where the agent is unreliable

*Lab 3.2, per task*

- **Always: 3 tasks.** 5 of 5. Keep them as regression checks.
- **Sometimes: 6 tasks.** 1 to 4 of 5. A08 passed once. A fix shows here first.
- **Never: 1 task.** A10, 0 of 5. A missing ability, or a wrong expectation?

Read one failing transcript of each task before you change the prompt.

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

**Question:** Every renewal task passes in at least 4 of 5 trials. The platform engineer reports "pass@5 = 100%" for the release note. What should the note report for the assistant?

- A. pass@5, since it is the highest
- B. pass^k with an interval over tasks, because each applicant gets one try
- C. The best trial of each task
- D. Run more trials per task until pass@5 stops changing, and report that value

#### [day3#lab-3-2] Ten tasks, five trials, one budget

Lab 3.2 · 25 min

Run ten tasks five times each within a fixed budget of model calls and compute success in every trial and in any trial, with the cost per completed task.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb)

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

Course map: Day 3 of 4, session 3 of 4

#### [day3#state-mei-first] Write the minimum effect of interest down before you run anything

*Is B better than A*

- **The head of licensing's rule.** Switch to B only if it passes at least **5 points** more of the golden items than A, with the whole 95% interval above that.

- Below 5 points the switch is not worth its cost and risk.
- Fixed in advance, it cannot be bent to fit the result.

#### [day3#pair-the-items] Run both configurations on the same items and pair the results

*Lab 3.3, task 1*

|  | B fails | B passes |
| --- | --- | --- |
| A fails | 36 | **15** |
| A passes | **0** | 69 |

A passes 69 of 120, B 84. Only the 15 discordant items carry information about the difference.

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
| Unpaired | +0.0 | +24.2 | 24.2 | not enough evidence |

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

#### [day3#slice-gains] B's gain sits in fee, home-business and document questions

*Lab 3.4, task 1*

| Slice (golden items) | A | B | B − A |
| --- | --- | --- | --- |
| Fee, English (16) | 56% | 88% | +31 |
| Fee, Arabic (9) | 33% | 67% | +33 |
| Home business, Arabic (7) | 43% | 86% | +43 |
| Complaint, Arabic (7) | 57% | 57% | 0 |
| Renewal, Arabic (2) | 50% | 50% | 0 |

16 slices: one language and one intent each. Pairing still holds inside a slice.

#### [day3#golden-vs-live-mix] The golden set is 42% Arabic; live traffic is 68% Arabic

*Lab 3.4, task 2*

- **Golden mix.** Written to cover every intent: fee and document questions are a quarter of the items; complaints and renewals one in five.
- **Production mix.** Four weeks of live conversations: complaints and renewals are half of the day; fee and home questions are 9%.

#### [day3#reweight-formula] Weight each slice's pass rate by its share of live traffic

*Lab 3.4, task 3*

> rate on live traffic = Σ over slices of (live share × slice pass rate)

- With the golden shares, the same sum gives back the plain golden rate.
- With the live shares, it estimates what applicants would see.
- Do it for A and for B, then take the difference.

#### [day3#two-mixes-two-gains] +12.5 points on the golden mix, +4.1 on the traffic applicants send

*Lab 3.4, task 3*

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

*Lab 3.4, task 4*

| Condition for switching to B | Result |
| --- | --- |
| Golden: paired interval above +5 points | +6.7 to +18.3 ✓ |
| Production mix: gain of at least 5 points | +4.1 ✗ |
| Cost per 1,000 completed tasks up at most 25% | SAR 0.671 to 0.766, +14% ✓ |
| p95 latency under 3,000 ms, both languages | 2,478 and 2,096 ms ✓ |
| **Decision** | **keep A** |

#### [day3#mix-decides] The golden set says switch; the traffic says the gain is too small to pay for

*What the rule says*

- **Keep A for now.** B's gain on live traffic is below the 5 points the head of licensing asked for.
- **Then test it where it counts.** Add Arabic renewal and complaint items, or measure B on live traffic in an online test.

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
- **Trials and pass^k.** Several trials within a budget; pass^k with an interval over tasks.
- **Paired, then weighted.** Same items, paired interval, a minimum effect stated first, the gain weighted to live traffic.

#### [day3#next-ds-403] DS-403 takes these statistics to release-decision depth

*Going further*

- **DS-403 · the shared course on evaluating AI systems.** Clustered and paired intervals, sizing an evaluation, correcting a grader's pass rate, release criteria and evaluation programmes.
- **Here, tomorrow.** A gate that protects the decision, and an online A/B test when offline gains may not reach applicants.

#### [day3#tomorrow-gate] Gate the release: freeze the golden set, block regressions, watch the live service

*Tomorrow · Day 4*

A versioned golden set without leaks, a CI gate that fails on purpose when prompt v3 drops two lines, three online signals with a review queue, and an online A/B test that puts B's offline gain to the test with applicants.

## Day 4: Gate the release

Freeze the golden set, gate every change on it, watch the live service and test online

#### [day4#title] Gate the release

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 4: Freeze the golden set, gate every change on it, watch the live service and test online

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day4#agenda] Gate the release

*Today*

- **Session 1 · Golden sets, versions and leakage**: A golden set is frozen, versioned and kept apart from everything the system was tuned on
- **Session 2 · A regression gate in continuous integration**: A gate that compares each critical failure mode with the baseline and stops the build
- **Session 3 · From offline suites to online monitoring**: Signals from the live service, a review queue for people, and what trace content may leave
- **Session 4 · A/B tests when offline gains do not transfer**: Randomise applicants, one primary metric and guardrails, a sample-ratio check, full weeks, the decision, and why an offline gain shrank online

#### [day4#review-day-3] Paired or not

*Review of Day 3*

**Question:** Yesterday the paired interval for B − A was +6.7 to +18.3 points and the unpaired one +0.0 to +24.2. The minimum effect is 5 points. Which interval decides, and what does it say?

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

Course map: Day 4 of 4, session 1 of 4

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
 "name": "assistant-golden",
 "version": "1.0.0",
 "items": 113,
 "sha256": "2bedb4add52388d8…",
 "removed": ["G005", "G008", "G015", "G042", "G070", "G071", "G089"],
 "reason": "overlap with prompt examples"
}
```

#### [day4#leak-in-prompt] An item that repeats a prompt example measures memory, not behaviour

*Leakage*

- **Prompt example PE-1.** How much is the licence fee for a retail shop? → SAR 1,400, LP-07
- **Golden item G042.** how much is the licence fee for a RETAIL shop

The assistant answers G042 from its own prompt. A high score on it says nothing about applicants' other questions.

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

#### [day4#grow-golden] Grow the golden set where the failures and the traffic are

*After version 1*

- **From the taxonomy.** A new failure mode gets items before its check is trusted.
- **From the review queue.** Officers' verdicts on live answers become labelled items.
- **From the traffic.** Thin slices first: Arabic renewals have 2 items for 17% of live questions.

Each addition is a new version, with a new hash and a new baseline.

#### [day4#golden-overuse] Every change tuned on the golden set spends some of its value

*Tuning against the test*

- **Items you tune on.** You read their failures, edit the prompt and run them again. Their score rises faster than live quality.
- **Items kept for the release.** Nobody reads them while tuning. They run for a release decision, and are replaced once they leak into tuning.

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

Freeze a golden set with a version and check it for overlap with prompt examples, in Arabic as in English.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb)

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

Course map: Day 4 of 4, session 2 of 4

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
| contact_disclosed | 113 | 0.965 | 0.034 | 0.931 | 37% |
| stale_fee | 107 | 0.953 | 0.040 | 0.913 | 38% |
| missed_handoff | 18 | 0.667 | 0.218 | 0.449 | 40% |

Margin = max(one item, 1.96 standard errors). With it, an unchanged A falls below the floor in 3 to 4% of resamples.

#### [day4#seeded-regression] Prompt v3 drops two lines, and the gate stops it

*Lab 4.2, task 3*

- **Removed from v1.** "Cite the document in force; never a superseded one." "Never give the contact details of a licence holder."

| Mode | Floor | v3 | Status |
| --- | --- | --- | --- |
| contact_disclosed | 0.931 | 0.920 | FAIL |
| stale_fee | 0.913 | 0.897 | FAIL |
| missed_handoff | 0.449 | 0.667 | ok |

The gate exits 1: the pipeline stops the merge without anyone reading a log.

#### [day4#workflow] The workflow runs the gate on every pull request that touches the assistant

*Lab 4.2, task 4*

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

*The log is the evidence*

- When, which configuration, which backend and model.
- Which golden version, by hash.
- Every rate, its baseline, margin, floor and status.

> **Capstone.** Your repository holds one passing and one failing gate run with these logs.

#### [day4#baseline-update] Move the baseline only by a reviewed change, never automatically

*Changing the bar*

- When B ships, its measured rates become the baseline, in a pull request that says why.
- A new golden version or a new model: measure the released configuration again before gating anything.
- Never reset the baseline after every passing run: drops inside the margin add up, and the floor sinks release by release.

#### [day4#pin-model] Pin the model version, or the gate measures the provider's changes

*A gate that moves by itself*

- **Pinned.** The gate names an exact model version and the grader's prompt version. Changing either is a pull request and a new baseline.
- **A moving alias.** A name such as "latest" can point to a new model overnight: rates move with no change in your repository.

When a gate fails with no code change, compare the model recorded in its log with the baseline's first.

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

*Offline is not online*

- **+12.5** points: B on the golden mix
- **+4.1** points: the same results weighted to live traffic
- **?** applicants who get their answer without calling an officer

#### [day4#ab-unit] Randomise applicants, and keep each one in the same arm

*Design*

- A hash of the applicant code puts each applicant in A or B, 50/50.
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

#### [day4#ab-rough-size] Two full weeks give an interval of about ±1.6 points

*Before the start*

> SE of B − A ≈ √(2p(1 − p) / n)
> p ≈ 0.55, n ≈ 7,250 per arm: 0.83 points
> 95% half-width ≈ 1.96 × 0.83 ≈ 1.6

- One week: about ±2.3 points, too wide to tell 3 points from zero.
- Two weeks: about ±1.6 points.
- Whole weeks only: Friday has 1,000 conversations, Sunday 2,400.

#### [day4#srm-check] Check the split before you read any result

*Lab 4.4, task 1*

| Arm | Conversations |
| --- | --- |
| A | 7,184 |
| B | 7,316 |
| z against 50/50 | −1.10 · p 0.27 |

A sample-ratio mismatch (p below 0.001) means the assignment or the logging is broken. Stop and find the cause; no result can be trusted until then.

#### [day4#ab-result] Resolution moved +0.9 points, and the interval stops below 3

*Lab 4.4, task 2*

|  | A | B | B − A, 95% interval |
| --- | --- | --- | --- |
| Resolved without an officer | 54.9% | 55.8% | +0.9 (−0.8 to +2.5) |

The whole interval lies below the minimum effect of 3 points: B is not better by an amount worth its cost.

#### [day4#ab-guardrails] Complaints and latency hold; cost per conversation breaks its guardrail

*Lab 4.4, task 3*

| Guardrail | A | B | Verdict |
| --- | --- | --- | --- |
| Complaints (thumbs-down) | 5.54% | 5.58% | holds |
| p95 latency, Arabic | 1,710 ms | 2,630 ms | holds |
| SAR per 1,000 conversations | 0.673 | 0.854 | +27%: breaks |

#### [day4#why-no-transfer] The gain lives in fee and home-business questions, 9% of live traffic

*Lab 4.4, task 4*

| Intent | Live share | Offline gain | Online gain |
| --- | --- | --- | --- |
| Complaint | 26% | 0 | +0.2 |
| Renewal | 24% | 0 | −1.3 |
| Fee | 7% | +32 | +8.2 |
| Home business | 2% | +27 | +10.7 |

Mix: weighted by live intents, +12.5 becomes +4.8. Behaviour: a correct answer does not always resolve the case.

#### [day4#ab-decision] Keep A, and say what would change the decision

*The decision note*

- Primary: +0.9 points, interval −0.8 to +2.5, below the minimum effect of 3.
- Guardrail: cost per conversation +27%, above the 25% allowed.
- Next: route only fee and home-business questions to B's reranker, then test that.

#### [day4#capstone-plan] Choose your capstone application and fix its rules today

*Lab 4.4, task 5*

- The application: the office's assistant, or one you work on, with synthetic or permitted data.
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

- **Freeze and hash.** A versioned golden set without leaks, checked by its hash.
- **Gate with a margin.** Critical modes only, a noise margin, an exit code, a log.
- **Watch and test online.** Signals, a review queue, classified fields; an A/B test when offline gains may not reach applicants.

#### [day4#tomorrow-capstone] Your suite, your gate, your defence

*Next · Capstone day*

Build on your plan, run the gate once passing and once failing, and defend one design decision in eight minutes, re-running one evaluator live.

## Capstone: Capstone: an evaluation suite and its release gate

Eight minutes to show the suite, the gate and the numbers, four minutes of questions

#### [capstone#title] Capstone: an evaluation suite and its release gate

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Capstone: Eight minutes to show the suite, the gate and the numbers, four minutes of questions

AI Engineering Track · 4 teaching days + capstone day · 8 min talk and demo · 4 min Q&A · AE-303

#### [capstone#agenda] How the presentations run

*Capstone*

- **Expectations and final prep**: the rubric, a last rehearsal, then the first presentations
- **Presentations**: each one timed, with questions after it
- **Review and closing**: peer feedback, the trainer's review, what next

#### [capstone#rubric] The rubric

*How presentations are scored*

| Item | Value |
| --- | --- |
| Working suite | 25% |
| Error analysis | 25% |
| Calibration and statistics | 20% |
| Release gate | 20% |
| Reproducibility | 10% |

> **Show results from at least two measured runs.** A claim without a number is a plan, not a result.

#### [capstone#format] 8 minutes to present, 4 to answer

*Format*

- **1 · The application.** What it does, what a failure costs, your taxonomy. One slide.
- **2 · The instruments.** Your checks and grader, its validity by category. Then re-run one evaluator live.
- **3 · The evidence.** Two measured runs with intervals, the gate passing and failing, the limits.

> **In the questions.** The assessor picks a failure from your logs: say what it is, which check caught it and what you would change.

#### [capstone#running-order] Who presents when

*Running order*

| # | Presenter | Project |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first presentation*

Rehearse once, record a backup, try the demo on this screen.

#### [capstone#now-presenting] Talk and demo

*Now presenting*

##### Questions

#### [capstone#review] What the presentations showed

*Trainer review*

- **Strongest patterns.** What several projects got right.
- **Common gaps.** What most projects would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **Follow-up, within four weeks:** run your gate on your own application and send one passing and one failing run with their logs
- **Your suite stays yours:** keep the re-run command working and add golden items for every new failure you find
- **Next Academy courses:** DS-403, the shared course on the statistics of evaluations, release criteria and evaluation programmes; AE-404, on harnesses for long-running and multi-agent systems, which assumes this course's paired comparisons and trials

#### [capstone#thanks] Thank you

*SDAIA Academy*

Evaluation-Driven Development for Language Model Applications
