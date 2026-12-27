---
course: "Evaluation-Driven Development for Language Model Applications"
code: "AE-303"
version: "2027.6.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-303/index.html"
---

# Evaluation-Driven Development for Language Model Applications

التطوير المبني على التقييم لتطبيقات النماذج اللغوية

AI Engineering Track · 4 teaching days + capstone day · 26 hours · Level 300

Turn the failures of a language model application into checks you trust, and let them decide what ships

Participants treat evaluation as the specification of a language model application. Working on one synthetic case, a bilingual service assistant for a fictional licensing office, they read traces, name the failure modes, turn them into code-based checks and calibrated model-graded checks, evaluate an agent over repeated trials, compare two configurations with a sound statistical test, and wire the suite into a regression gate. Every number a participant reports comes from a run they executed.

**Who it is for:** Practitioners. Engineers who have completed the level 200 set or can show equivalent work: a deployed model or language model application they built and can explain.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**A city licensing office.** The case organisation is a fictional city licensing office that issues shop, cafe, home-business, signage and food-truck licences, and its bilingual assistant answers applicants in Arabic and English from eight policy documents and a licence register and, as an agent, opens renewals. Participants read 100 of the assistant's traces, build a failure taxonomy, write code and model graders, calibrate one against a licensing officer's labels, run the agent over repeated trials, compare two configurations and gate a release in CI; all data is synthetic, written by one generator with a fixed seed, and no record holds real personal data.

## The course

### Day 1: See the failures

Slides: https://sdaiaacademy.github.io/ae-303/slides/day1.md

- **Session 1: Evaluation is the specification**
  - Explain why the same input can give different outputs and what that means for testing
  - Contrast a public benchmark with an evaluation of one application
  - Choose code, a model grader or a person as the cheapest reliable check for a failure
  - [Lab 1.1: Twenty inputs, in your own words](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_1_twenty_inputs.ipynb)
- **Session 2: Traces are the raw material**
  - Record a trace with its input, retrieval, model call and output
  - Flatten traces into a table that a person can review
  - Sample traces by language and intent for review
  - [Lab 1.2: A hundred traces in a table](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_2_traces.ipynb)
- **Session 3: Open coding**
  - Write an open code for the first failure in a trace
  - Label a trace pass or fail before describing it
  - Measure agreement with a second reader and settle disagreements
  - [Lab 1.3: Fifty traces and a neighbour](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_3_open_coding.ipynb)
- **Session 4: From codes to a failure taxonomy**
  - Merge open codes into failure modes with definitions
  - Count each mode and show when the taxonomy is saturated
  - Rank failure modes by frequency and severity, by language
  - [Lab 1.4: A failure taxonomy with counts](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_4_taxonomy.ipynb)

### Day 2: Build the instruments

Slides: https://sdaiaacademy.github.io/ae-303/slides/day2.md

- **Session 1: Checks you can write in code**
  - Write assertions that test structure, policy and language
  - Run a suite unattended and read pass rates per failure mode
  - Find the false alarms of a code check
  - [Lab 2.1: Three assertions](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_1_assertions.ipynb)
- **Session 2: Grounding and citation checks**
  - Check that cited documents exist, were retrieved and are in force
  - Check that numbers in an answer appear in the cited passage
  - Normalise Arabic digits and letters before comparing text
  - [Lab 2.2: Groundedness with Arabic sources](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_2_groundedness.ipynb)
- **Session 3: Model graders with binary criteria**
  - Decide which failure modes need a model grader
  - Write a binary grader prompt with definitions and examples
  - Test a grader on labelled examples and revise it once
  - [Lab 2.3: One grader, twenty labels](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_3_grader.ipynb)
- **Session 4: Is the grader valid in every category?**
  - Measure true-positive and true-negative rates on a held-out set, with intervals
  - Measure the same rates per category and find where the grader is weak
  - Route weak categories to human review and size the daily load
  - [Lab 2.4: Grader validity by category](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_4_calibration.ipynb)

### Day 3: Agents and comparisons

Slides: https://sdaiaacademy.github.io/ae-303/slides/day3.md

- **Session 1: Grading a transcript and an outcome**
  - Grade an agent run by its final state
  - Write a process rule over a transcript
  - Explain what outcome grading and process grading each miss
  - [Lab 3.1: Five runs, outcome and process](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb)
- **Session 2: Consistency and simulated users**
  - Plan repeated trials within a fixed budget of model calls
  - Compute success in every trial and in any trial, with an interval over tasks
  - Test an agent in conversation with a simulated user, and report the result with its limits
  - [Lab 3.2: Ten tasks, five trials, one budget](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb)
- **Session 3: Is B better than A**
  - Run two configurations on the same items and pair the results
  - Compute a paired bootstrap interval for the difference
  - Decide against a minimum effect of interest stated in advance
  - [Lab 3.3: A paired bootstrap](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_3_paired_bootstrap.ipynb)
- **Session 4: Slices and the production mix**
  - Compute pass rates per language and intent for two configurations
  - Reweight an overall pass rate to the production mix
  - Apply a decision rule to quality on both mixes, cost and latency
  - [Lab 3.4: Weighted to the traffic applicants send](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_4_production_mix.ipynb)

### Day 4: Gate the release

Slides: https://sdaiaacademy.github.io/ae-303/slides/day4.md

- **Session 1: Golden sets, leakage and generated cases**
  - Freeze a golden set with a content hash and a manifest, and record a change as a new version
  - Detect exact and near-duplicate overlap with prompt examples
  - Grow a golden set with generated cases that a person has checked
  - [Lab 4.1: Freeze golden v1](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb)
- **Session 2: A regression gate in continuous integration**
  - Set a threshold per critical failure mode with a noise margin
  - Run the gate on a baseline and on a seeded regression
  - Read the gate's logs as evidence for a release decision
  - [Lab 4.2: A gate that fails on purpose](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_2_regression_gate.ipynb)
- **Session 3: From offline suites to online monitoring**
  - Define online signals that track the critical failure modes
  - Design a review queue with a sampling rule and a daily size
  - Classify trace fields to decide what may leave the organisation
  - [Lab 4.3: Three signals and a review queue](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_3_online_monitoring.ipynb)
- **Session 4: A/B tests when offline gains do not transfer**
  - Plan an online A/B test with a unit, a primary metric, guardrails and a length
  - Check the split and estimate the effect with its interval
  - Explain why an offline gain did not transfer and decide
  - [Lab 4.4: An online A/B test and the capstone plan](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_4_online_ab.ipynb)

### Capstone: Capstone: an evaluation suite and its release gate

Slides: https://sdaiaacademy.github.io/ae-303/slides/capstone.md

## Capstone

An evaluation suite and release gate for an application of the participant's choice, submitted as a public repository whose README reports results from at least two measured runs, followed by an eight-minute defence and four minutes of questions

**What you submit:** A public GitHub repository link. The README reports results from at least two measured runs (per failure mode, with intervals), and the repository holds the suite, the taxonomy, the grader's validity by category, the gate workflow with one passing and one failing run, and run logs with timestamps. In the defence the participant re-runs one evaluator and explains a failure the assessor selects.

**Rubric:**

- Working suite: 25%
- Error analysis: 25%
- Calibration and statistics: 20%
- Release gate: 20%
- Reproducibility: 10%

## Outcomes

- **LO1** Distinguish code-based checks, model-graded checks and human review, and state when each is the cheapest reliable instrument, given six described failure modes of the case assistant (Awareness) Evidence: a decision table that matches the reference on at least five of six rows
- **LO2** Carry out open and axial coding of traces to produce a failure taxonomy with counts, given 100 Arabic and English traces from the case assistant (Applied) Evidence: a taxonomy file with at least five failure modes, each with a definition, three trace ids and a frequency
- **LO3** Implement code-based evaluators for structure, grounding and policy rules, given the taxonomy and a provided harness (Applied) Evidence: a suite that runs unattended and reports pass rates per failure mode
- **LO4** Calibrate a model-graded evaluator against human labels on a held-out set and in every category it will judge, and route the categories where it is weak to human review, given 60 labelled examples and a 360-answer audit by intent and language (Applied) Evidence: a validity report with true-positive and true-negative rates per category, with intervals, and a routing rule with its daily review load
- **LO5** Evaluate an agent on multi-step tasks for outcome and consistency over repeated trials, given ten tasks, five trials each, and a fixed budget of model calls (Performance) Evidence: a results table with success in every trial, success in any trial and cost per completed task
- **LO6** Decide between two configurations using a paired comparison weighted by the production mix, with cost and latency, given the evaluation suite, live traffic shares and a stated minimum effect of interest (Performance) Evidence: a decision table with the gain on the golden and the production mix, cost per completed task and p95 latency, and the rule applied
- **LO7** Build a regression gate that blocks a change when a critical failure mode gets worse, given a repository with continuous integration (Performance) Evidence: a pipeline run that passes on the baseline and fails on a seeded regression, with logs
- **LO8** Read an online A/B test of two configurations: check the split, estimate the effect on the primary metric with its interval, apply the guardrails and explain an offline gain that did not transfer, given two weeks of randomised logs (Performance) Evidence: a decision note with the sample-ratio check, the interval of the difference, the guardrails and the reasons

## Tools

- **Language model access through a chat-completions style endpoint:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Evaluation harness:** Inspect, promptfoo, pytest with custom assertions
- **Trace store and viewer:** Langfuse, Arize Phoenix, OpenTelemetry with a notebook viewer
- **Statistics:** SciPy, statsmodels
- **Continuous integration:** GitHub Actions, GitLab CI

## Prerequisites

- AE-203 Building Applications on Language Models
- AE-201 Machine Learning Foundations and Model Evaluation
- Reads a confusion matrix and computes precision and recall
- Has run a test suite in continuous integration
- Setup: a laptop CPU with uv, or Google Colab. A key for a free hosted model (OpenRouter by default) is optional: without one the labs run on a scripted stand-in model. Nothing downloads a model. Run 00_setup_check before Day 1; see labs/README.md.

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

---

SDAIA Academy · AI Engineering Track · Evaluation-Driven Development for Language Model Applications

Course version 2027.6.0 · engine 1.1.3 · built 2026-12-27 · commit ab27cd4
