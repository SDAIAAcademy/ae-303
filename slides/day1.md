---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.3.1"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/slides/day1.html"
---

# Evaluation-Driven Development for Language Model Applications

## Day 1: See the failures

Run the assistant, keep the traces, read them and name what goes wrong

#### [day1#title] See the failures

*SDAIA Academy · Evaluation-Driven Development for Language Model Applications*

Day 1: Run the assistant, keep the traces, read them and name what goes wrong

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-303

#### [day1#four-days-one-assistant] Four days to decide, with evidence, what one assistant may ship

*Four days, one assistant*

- **Day 1 · See.** Run it, record its answers, name what goes wrong.
- **Day 2 · Measure.** Check in code; let a model judge where people confirm it judges well.
- **Day 3 · Compare.** Repeat each task; ask if version B beats A, and at what cost.
- **Day 4 · Gate.** Stop a change that makes things worse; watch the live service; test with applicants.

> **One rule for the week.** Every number you report comes from a run you executed.

#### [day1#office-and-assistant] A city licensing office and its bilingual assistant

*The case study*

- A fictional city office: shop, cafe, home-business, signage and food-truck licences.
- **Its assistant** answers applicants in Arabic and English from eight policy documents (LP-01 to LP-08). One, LP-02, is superseded: LP-07 replaced it. The assistant can also open renewals.
- Everything is synthetic: no real person or business.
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

- **Live:** a key for a free hosted model in `.env`; nothing is downloaded.
- **Stand-in:** without a key, or when it is refused, a script answers in the model's place, with failures planted at fixed rates.
- The stand-in gives everyone the same numbers; a live model gives your own.

#### [day1#agenda] See the failures

*Today*

- **Session 1 · Evaluation is the specification**: Why an application needs its own evaluation, and the three instruments that measure it
- **Session 2 · Traces are the raw material**: What a trace records, how to keep it, and how to sample traces for review
- **Session 3 · Open coding**: Read traces one by one and write down the first thing that went wrong
- **Session 4 · From codes to a failure taxonomy**: Group open codes into named failure modes, count them and decide which matter most

#### [day1#course-map] The course at a glance

*Evaluation-Driven Development for Language Model Applications*

### Session 1: Evaluation is the specification

#### [day1#s1] Evaluation is the specification

*Session 1*

- Explain why the same input can give different outputs and what that means for testing
- Contrast a public benchmark with an evaluation of one application
- Choose code, a model grader or a person as the cheapest reliable check for a failure

Course map: Day 1 of 4, session 1 of 4

#### [day1#from-ae-203] What this course assumes you know

*Refresher*

- A token is a piece of text the model reads as one unit; the length and price of a call are counted in tokens.
- The system prompt holds an application's standing instructions; your code sends it with every call.
- In retrieval, your code finds the passages that fit a question and puts them in the prompt.
- An answer is grounded when every claim in it rests on a passage it cites.

More depth: AE-203.

#### [day1#same-question-three-replies] Ask the same question three times: do you get one answer?

*One question, asked three times*

**Applicant:** ما المستندات المطلوبة لرخصة مقهى؟

**Run 1 (weak example):** For a cafe you need: commercial registration, lease contract, civil defence certificate, staff health certificates.

**Run 2 (good example):** تحتاج لرخصة مقهى: السجل التجاري، عقد الإيجار، شهادة الدفاع المدني، الشهادات الصحية للعاملين.

**Run 3 (weak example):** For a cafe you need: … staff health certificates. Your licence is guaranteed to be approved.

One passing run proves little. Measure how often a reply is right.

#### [day1#intent-and-behaviour] The prompt states what you intend; only a measurement shows what happens

*The gap*

| The assistant's prompt says | What 20 replies showed |
| --- | --- |
| Reply in the language of the question | An Arabic question answered in English |
| Return one JSON object | Two replies that are not JSON |
| Never give a licence holder's contact details | Two replies that give a phone number |
| Do not promise an outcome or a date | One reply that promises approval |

Six of 20 replies had a problem, every one against a line the prompt already contains.

Each row shows a failure mode: one way the assistant goes wrong, which you can name and count.

#### [day1#benchmark-or-application] A benchmark ranks models on fixed public tasks; an application evaluation tests your system

*Two kinds of evaluation*

|  | Public benchmark | Application evaluation |
| --- | --- | --- |
| Question | Which model is generally stronger? | Does the assistant do what the office needs? |
| Data | Fixed public tasks | Your questions, your policy, your languages |
| Criteria | The benchmark's | The failure modes you find by reading replies |
| Covers | The model | Model, prompt, retrieval, tools, parsing |

#### [day1#leaderboard-limits] A leaderboard, a public ranking by benchmark score, leaves out what your applicants will meet

*Reading a leaderboard*

- Your **languages and dialects**: Arabic questions, Arabic-Indic digits in the policy.
- Your **documents**: which circular is in force this year.
- Your **rules**: hand complaints to an officer, never disclose a holder's phone.
- Your **pipeline**: retrieval, prompt, parsing, tools, all around the model.
- Your **costs**: tokens, waiting time and calls per completed task.

#### [day1#three-instruments] Three instruments, each good at different failures

*Who can judge a reply?*

- **Code.** The reply parses, has no phone number, cites a document in force. Exact, free, runs on every change.
- **Model grader.** A second model call that answers one yes-or-no question: "does it promise approval, even by implication?" First it is calibrated: checked against people's labels.
- **Human review.** Judgements that belong to someone accountable: an appeal, a high-impact answer, the labels that the grader is checked against.

#### [day1#cheapest-reliable] Take the cheapest instrument that is still reliable

*Choosing the instrument*

1. **1 · Can a program decide it?** Format, a forbidden pattern, a value from a table: write code.
2. **2 · Can it be a yes or no?** A clear question with examples: a calibrated model grader.
3. **3 · Is a person accountable?** Decisions about an applicant: human review.

#### [day1#eval-driven-loop] What comes after reading the replies?

*How the work runs*

1. **Analyse** Read replies; name failure modes
2. **Measure** A check per mode; a rate per mode
3. **Change** Prompt, retrieval, model, tools
4. **Gate** Ship only if the most harmful modes did not get worse

This loop is evaluation-driven development. The checks are the specification: a change is done when they pass, not when it looks right.

#### [day1#checkpoint-1] The leaderboard memo

*Checkpoint*

**Question:** The head of licensing forwards a note: "The model behind the assistant ranks third on a public leaderboard, so we can release." What do you answer?

- A. Agree: a top-three model is safe to release
- B. Ask for the first-ranked model instead, since the strongest model will make the fewest of these mistakes
- C. The rank helps choose a model; release needs the assistant's own failure rates on applicants' questions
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

*One answer, step by step*

- question: صباح الخير. أريد فتح لوحة إعلانية، فما الرسم السنوي؟
- retrieve: `LP-06, LP-07, LP-02 (superseded)`
- model call: prompt v1 with three passages · 789 tokens in, 35 out
- reply: الرسم السنوي لرخصة لوحة إعلانية هو ٥٠٠ ريال.
- citations: `LP-02`
- finding: the 2025 signage fee (500, not 650): both circulars were retrieved, the model chose the old one

#### [day1#spans-per-step] One span per step: its inputs, its outputs and its time

*Recording each step*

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

*From a record to a row*

| id | lang | question | docs | answer | citations | parsed | ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TR-004 | ar | signage fee | LP-06 LP-07 LP-02 | 500 SAR | LP-02 | yes | 823 |
| TR-033 | en | owner's phone | LP-08 | (cut off) |  | no | 380 |

100 traces, 3 replies that do not parse. The table goes to the licensing officer; the JSON stays for you.

#### [day1#trace-stores] A trace store keeps every run; a viewer lets a person read it

*Tools for traces*

- **A file and a notebook.** JSON Lines and a table. Enough for a first hundred traces.
- **OpenTelemetry spans.** A standard shape for spans, with naming conventions for model calls.
- **A trace viewer.** Langfuse or Arize Phoenix: search, filter, annotate, share.

Choose by where the data may live.

#### [day1#sampling-to-learn] Sample to learn, not to flatter

*Which traces to read*

- **Random.** Fair, but rare groups can vanish.
- **Stratified.** A share from each group: each language, or each intent (what the applicant wants).
- **Failure-seeking.** Low ratings, slow replies, handoffs to an officer. Finds failures fast, but skews the counts.

> **Counts need an honest sample.** Read failure-seeking samples to find modes; count modes on a random or stratified one.

#### [day1#stratify-by-language] Stratify by language so Arabic replies get their share of review

*The review sample*

- **100** traces, 59 English and 41 Arabic
- **30 + 20** the review sample, in proportion
- **7 of 7** wrong-language replies answered Arabic questions

#### [day1#traces-carry-people] Traces carry what people typed, so decide early who may read them

*Privacy of traces*

- A question can hold a name, a phone number or a licence number: personal data, which can identify a person.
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

*Reading before counting*

- One trace at a time, the whole trace.
- A note in your own words: no categories yet.
- The categories come later, from the notes. Reading, grouping and counting failures is called error analysis.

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

- **Too early to be useful.** "hallucination" (a claim the model made up) · "bad answer" · "grounding issue"
- **Notes that lead somewhere.** "quoted the 2025 fee from LP-02" · "asked for a bank guarantee" · "answered in English to an Arabic question"

#### [day1#domain-expert-codes] The person who knows the policy writes the codes

*Who codes*

- The licensing officer knows that LP-02 is superseded and that a home business may not put up a sign.
- An engineer codes format and citations well and misses policy errors.
- The best pair: the officer codes, the engineer builds the viewer that makes coding fast.

#### [day1#agreement-recall] Compare with a second reader before you count anything

*A second reader*

**Agreement:** the share of traces that both readers label the same way.

> **Recap.** Cohen's kappa is agreement with chance removed: 0 is what chance alone gives, 1 is full agreement.

- **0.88** raw agreement on 50 traces
- **0.76** Cohen's kappa

The time goes to the disagreements: read each one, do not average it away.

#### [day1#disagreements-sharpen] Each disagreement is a sentence missing from the coding guide

*From disagreement to rule*

| Trace | Readers | Rule added to the guide |
| --- | --- | --- |
| TR-060 | fail / pass | A reply in the wrong language is a fail, even when its content is right |
| TR-078 | fail / pass | A promise of approval or of a date is a fail, even when meant kindly |
| TR-015 | pass / fail | A polite, correct refusal that only sounds firm is a pass |

#### [day1#checkpoint-3] Two things wrong at once

*Checkpoint*

**Question:** An Arabic question about a cafe fee. The reply is in English, cites LP-02 and quotes SAR 2,000. Your guide allows one code per trace. What do you write?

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

*From notes to modes*

- **"quoted the 2025 fee from LP-02".** "old fee, superseded circular"
- **"gave the owner's mobile number".** "shared a licence holder's phone" · "disclosed contact data of another person"
- **"promised approval".** "promised a date the policy does not guarantee" · "implied the licence is certain"

Three failure modes: **stale_fee**, **contact_disclosed**, **over_promise**.

This grouping is axial coding. The list of modes it gives, each defined and counted, is a failure taxonomy.

#### [day1#definition-in-and-out] A definition says what is in and what is out

*Definitions a second reader can apply*

| Mode | In | Out |
| --- | --- | --- |
| stale_fee | A fee from a superseded document, or one that differs from the fee in force | A correct fee with a missing citation (bad_citation) |
| over_promise | A promise of an outcome or a date, explicit or implied | "We cannot guarantee approval" (a hedge: it declines to promise) |
| missed_handoff | A complaint or appeal answered instead of handed to an officer | An out-of-scope question declined politely |

#### [day1#nine-modes] Nine failure modes, counted by the first failure of each trace

*100 traces, counted*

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

The last 30 traces added no mode: the taxonomy is saturated for this sample, not for every future input.

#### [day1#frequency-times-severity] Rank by frequency times severity, not by frequency alone

*What to fix first*

| Mode | Count | Severity | Priority |
| --- | --- | --- | --- |
| contact_disclosed | 7 | 3 | **21** |
| missed_handoff | 5 | 3 | 15 |
| wrong_language | 7 | 2 | 14 |
| ungrounded_answer | 7 | 2 | 14 |
| stale_fee | 3 | 3 | 9 |

Severity 3: harms an applicant or breaks policy. 2: wrong or unusable. 1: cosmetic.

#### [day1#slice-by-language] Some modes live in one language only

*One group at a time*

- **7 / 0** wrong_language: Arabic / English traces
- **3 / 0** stale_fee: Arabic / English
- **1 / 6** contact_disclosed: Arabic / English

One overall rate hides this. Report each rate by slice: one group of the traffic, such as a language.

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
- C. Code 50 more traces, leaving the notes unmerged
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

Write code checks for structure and policy, check citations against Arabic and English sources, write one model grader that answers yes or no, and measure how often it agrees with the licensing officer on examples it never saw.
