<!-- academy:title -->
# Evaluation-Driven Development for Language Model Applications

التطوير المبني على التقييم لتطبيقات النماذج اللغوية

AI Engineering Track · SDAIA Academy · AE-303 · Level 300

Turn the failures of a language model application into checks you trust, and let them decide what ships

Participants treat evaluation as the specification of a language model application. Working on one synthetic case, a bilingual service assistant for a fictional licensing office, they read traces, name the failure modes, turn them into code-based checks and calibrated model-graded checks, evaluate an agent over repeated trials, compare two configurations with a sound statistical test, and wire the suite into a regression gate. Every number a participant reports comes from a run they executed.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/ae-303/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Distinguish code-based checks, model-graded checks and human review, and state when each is the cheapest reliable instrument, given six described failure modes of the case assistant | Awareness | a decision table that matches the reference on at least five of six rows |
| LO2 | Carry out open and axial coding of traces to produce a failure taxonomy with counts, given 100 Arabic and English traces from the case assistant | Applied | a taxonomy file with at least five failure modes, each with a definition, three trace ids and a frequency |
| LO3 | Implement code-based evaluators for structure, grounding and policy rules, given the taxonomy and a provided harness | Applied | a suite that runs unattended and reports pass rates per failure mode |
| LO4 | Calibrate a model-graded evaluator against human labels on a held-out set and in every category it will judge, and route the categories where it is weak to human review, given 60 labelled examples and a 360-answer audit by intent and language | Applied | a validity report with true-positive and true-negative rates per category, with intervals, and a routing rule with its daily review load |
| LO5 | Evaluate an agent on multi-step tasks for outcome and consistency over repeated trials, given ten tasks, five trials each, and a fixed budget of model calls | Performance | a results table with success in every trial, success in any trial and cost per completed task |
| LO6 | Decide between two configurations using a paired comparison weighted by the production mix, with cost and latency, given the evaluation suite, live traffic shares and a stated minimum effect of interest | Performance | a decision table with the gain on the golden and the production mix, cost per completed task and p95 latency, and the rule applied |
| LO7 | Build a regression gate that blocks a change when a critical failure mode gets worse, given a repository with continuous integration | Performance | a pipeline run that passes on the baseline and fails on a seeded regression, with logs |
| LO8 | Read an online A/B test of two configurations: check the split, estimate the effect on the primary metric with its interval, apply the guardrails and explain an offline gain that did not transfer, given two weeks of randomised logs | Performance | a decision note with the sample-ratio check, the interval of the difference, the guardrails and the reasons |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | See the failures | Evaluation is the specification; Traces are the raw material; Open coding; From codes to a failure taxonomy | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Build the instruments | Checks you can write in code; Grounding and citation checks; Model graders with binary criteria; Is the grader valid in every category? | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Agents and comparisons | Grading a transcript and an outcome; Consistency and simulated users; Is B better than A; Slices and the production mix | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Gate the release | Golden sets, leakage and generated cases; A regression gate in continuous integration; From offline suites to online monitoring; A/B tests when offline gains do not transfer | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone: an evaluation suite and its release gate |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**The case organisation.** A fictional city licensing office that issues shop, cafe, home-business, signage and food-truck licences. Its bilingual assistant answers applicants in Arabic and English from eight policy documents (LP-01 to LP-08, one of them superseded) and a register of 60 licences, and as an agent it opens renewal requests. Participants read 100 of the assistant's traces, build a failure taxonomy, write code checks and a model grader, calibrate the grader against a senior licensing officer's labels, run the agent over repeated trials within a call budget, compare two configurations, and gate a release in continuous integration.

All data is synthetic and written by `labs/prepare_data.py` with a fixed seed: no record holds real personal data, and the phone numbers in the register are invented. The failures are planted at known rates, and the trainer's answer key (`labs/solutions/answer_key.md`) lists where.

### How the labs run without a paid key

Every lab calls the model through one helper. With a key for a free hosted model (OpenRouter by default) the labs call that model; nothing is downloaded to a laptop. Without a key, or when the key is refused, a **scripted stand-in** answers in the model's place: it looks the question up in the case's item table, writes the right answer and plants failures at fixed rates, so every participant gets the same numbers. The reference runs shipped with the course were recorded with the stand-in, and the slides say so wherever they quote them. Live runs give other numbers, which is part of the point.

## How the course is organised

Four teaching days of four sessions, each about 50 minutes: 20 to 25 minutes of ideas and a demonstration, a checkpoint, then a 25-minute lab. A capstone day follows.

- **Guided pre-work:** run `labs/00_setup_check.ipynb` (a few minutes) and read ten of the supplied traces in `labs/data/traces/traces_100.jsonl` with the policy documents beside them.
- **Labs:** every lab starts from a supplied reference state and has a solution in `labs/solutions/`, so no lab depends on an earlier one.
- **Tracked follow-up task:** within four weeks of the course, run the regression gate of Lab 4.2 on your own application and submit its log of one passing and one failing run.

## Assessment

- The capstone repository, scored on the rubric below: 75%.
- A live defence of one design decision: 25%.

Passing needs 70% overall and at least 60% on the capstone rubric. The certificate is a completion certificate with assessed work.

AI use: none in Lab 1.3, where participants code the traces themselves; in the other labs the course assistant hints one step at a time and does not write the evaluator; in the capstone AI use is open, and the participant defends the work live.

## Responsible use

Results are sliced by language, traces are synthetic and carry no personal data, high-impact outputs (an appeal, a disclosed contact) go to human review, and the capstone README states the limits of its evaluation. Lab 4.3 applies the data classification levels to decide which fields of a trace may leave the organisation.

<!-- academy:labs -->
## Labs

Every lab is a notebook in `labs/`. Open it in Google Colab from the course page, or run it locally with `uv`. Exercises raise `NotImplementedError` until they are done; the reference versions are in `labs/solutions/`.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Twenty inputs, in your own words | [`D1_1_twenty_inputs.ipynb`](labs/D1_1_twenty_inputs.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_1_twenty_inputs.ipynb) |
| 1.2 | Day 1 · Session 2 | A hundred traces in a table | [`D1_2_traces.ipynb`](labs/D1_2_traces.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_2_traces.ipynb) |
| 1.3 | Day 1 · Session 3 | Fifty traces and a neighbour | [`D1_3_open_coding.ipynb`](labs/D1_3_open_coding.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_3_open_coding.ipynb) |
| 1.4 | Day 1 · Session 4 | A failure taxonomy with counts | [`D1_4_taxonomy.ipynb`](labs/D1_4_taxonomy.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_4_taxonomy.ipynb) |
| 2.1 | Day 2 · Session 1 | Three assertions | [`D2_1_assertions.ipynb`](labs/D2_1_assertions.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_1_assertions.ipynb) |
| 2.2 | Day 2 · Session 2 | Groundedness with Arabic sources | [`D2_2_groundedness.ipynb`](labs/D2_2_groundedness.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_2_groundedness.ipynb) |
| 2.3 | Day 2 · Session 3 | One grader, twenty labels | [`D2_3_grader.ipynb`](labs/D2_3_grader.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_3_grader.ipynb) |
| 2.4 | Day 2 · Session 4 | Grader validity by category | [`D2_4_calibration.ipynb`](labs/D2_4_calibration.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_4_calibration.ipynb) |
| 3.1 | Day 3 · Session 1 | Five runs, outcome and process | [`D3_1_outcome_process.ipynb`](labs/D3_1_outcome_process.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb) |
| 3.2 | Day 3 · Session 2 | Ten tasks, five trials, one budget | [`D3_2_trials.ipynb`](labs/D3_2_trials.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb) |
| 3.3 | Day 3 · Session 3 | A paired bootstrap | [`D3_3_paired_bootstrap.ipynb`](labs/D3_3_paired_bootstrap.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_3_paired_bootstrap.ipynb) |
| 3.4 | Day 3 · Session 4 | Weighted to the traffic applicants send | [`D3_4_production_mix.ipynb`](labs/D3_4_production_mix.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_4_production_mix.ipynb) |
| 4.1 | Day 4 · Session 1 | Freeze golden v1 | [`D4_1_golden_set.ipynb`](labs/D4_1_golden_set.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb) |
| 4.2 | Day 4 · Session 2 | A gate that fails on purpose | [`D4_2_regression_gate.ipynb`](labs/D4_2_regression_gate.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_2_regression_gate.ipynb) |
| 4.3 | Day 4 · Session 3 | Three signals and a review queue | [`D4_3_online_monitoring.ipynb`](labs/D4_3_online_monitoring.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_3_online_monitoring.ipynb) |
| 4.4 | Day 4 · Session 4 | An online A/B test and the capstone plan | [`D4_4_online_ab.ipynb`](labs/D4_4_online_ab.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_4_online_ab.ipynb) |
<!-- /academy:labs -->

## Capstone

An evaluation suite and release gate for an application of the participant's choice, submitted as a public repository whose README reports results from at least two measured runs, followed by an eight-minute defence and four minutes of questions

**Submission:** a public GitHub repository link. The README reports results from at least two measured runs (pass rates per failure mode, with intervals, sliced by language), and the repository holds the suite, the taxonomy, the grader's validity by category, the gate workflow with one passing and one failing run, and run logs with timestamps. In the defence the participant re-runs one evaluator and explains a failure the assessor selects. `labs/capstone/` holds a README template and a starter.

| Criterion | Weight |
|---|---|
| Working suite | 25 |
| Error analysis | 25 |
| Calibration and statistics | 20 |
| Release gate | 20 |
| Reproducibility | 10 |

## Prerequisites

- AE-203 Building Applications on Language Models
- AE-201 Machine Learning Foundations and Model Evaluation
- Reads a confusion matrix and computes precision and recall
- Has run a test suite in continuous integration

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Language model access through a chat-completions style endpoint:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Evaluation harness:** Inspect, promptfoo, pytest with custom assertions
- **Trace store and viewer:** Langfuse, Arize Phoenix, OpenTelemetry with a notebook viewer
- **Statistics:** SciPy, statsmodels
- **Continuous integration:** GitHub Actions, GitLab CI
<!-- /academy:tools -->

<!-- academy:sources -->
## Sources

### Error analysis and model graders

- [Hamel Husain and Shreya Shankar: AI evals, frequently asked questions](https://hamel.dev/blog/posts/evals-faq/)
- [Hamel Husain: A field guide to rapidly improving AI products](https://hamel.dev/blog/posts/field-guide/)
- [Hamel Husain: Using a language model as a judge](https://hamel.dev/blog/posts/llm-judge/)
- [Shankar et al.: Who Validates the Validators? Aligning LLM-assisted evaluation with human preferences](https://arxiv.org/abs/2404.12272)
- [Zheng et al.: Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)
- [Eugene Yan: Evaluating the effectiveness of LLM-evaluators](https://eugeneyan.com/writing/llm-evaluators)
- [Wang et al.: Self-Instruct, aligning language models with self-generated instructions](https://arxiv.org/abs/2212.10560)

### Agents, trials and statistics

- [Anthropic: Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Yao et al.: tau-bench, a benchmark for tool-agent-user interaction (pass^k, simulated users)](https://arxiv.org/abs/2406.12045)
- [Barres et al.: τ²-bench, evaluating conversational agents (errors of the user simulator)](https://arxiv.org/abs/2506.07982)
- [Mind the Sim2Real Gap in User Simulation for Agentic Tasks](https://arxiv.org/abs/2603.11245)
- [Seshadri et al.: Lost in Simulation, LLM-simulated users are unreliable proxies for human users in agentic evaluations](https://arxiv.org/abs/2601.17087)
- [Evan Miller: Adding error bars to evals](https://arxiv.org/abs/2411.00640)
- [Anthropic: A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals)
- [SciPy: scipy.stats.bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)
- [statsmodels: proportion_confint](https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportion_confint.html)
- [Kohavi, Tang and Xu: Trustworthy Online Controlled Experiments, companion site](https://experimentguide.com/)

### Harnesses, traces and delivery

- [Inspect (UK AI Security Institute)](https://inspect.aisi.org.uk/)
- [promptfoo documentation](https://www.promptfoo.dev/docs/intro/)
- [promptfoo: simulated user](https://www.promptfoo.dev/docs/providers/simulated-user/)
- [Langfuse documentation](https://langfuse.com/docs)
- [Arize Phoenix documentation](https://arize.com/docs/phoenix)
- [OpenTelemetry: semantic conventions for generative AI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- [GitHub Actions: workflow syntax](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
- [OpenRouter: API rate limits](https://openrouter.ai/docs/api/reference/limits)

### National references

- [Personal Data Protection Law (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation of the Personal Data Protection Law (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf)
- [Data Classification Policy (National Data Management Office)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [Principles of AI Ethics (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf)
- [Generative AI Guideline for Government (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
- [National AI Risk Management Framework, English executive summary (SDAIA)](https://sdaia.gov.sa/en/MediaCenter/KnowledgeCenter/ResearchLibrary/ExecutiveSummaryEn.pdf)
<!-- /academy:sources -->
