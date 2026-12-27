# Evaluation-Driven Development for Language Model Applications: labs

Notebooks for the SDAIA Academy course **AE-303 Evaluation-Driven Development for Language Model Applications (التطوير المبني على التقييم لتطبيقات النماذج اللغوية)**. Every lab works on the bilingual assistant of the case organisation, **a fictional city licensing office** that issues shop, cafe, home-business, signage and food-truck licences. Each lab starts from a supplied reference state and has a solution, so none depends on an earlier one.

Nothing runs a model on your machine: a laptop processor or a Colab CPU runtime is enough.

## Quick start

**1 · A model (optional).** With a key for a free hosted model the labs call it; create one at <https://openrouter.ai/keys>. Free models (ids ending in `:free`) have per-minute and per-day request limits: see <https://openrouter.ai/docs/api/reference/limits>. **Without a key, or when it is refused, the labs use the scripted stand-in model** (below) and every lab still runs.

**2a · Google Colab.** Open a notebook from the [course page](https://sdaiaacademy.github.io/ae-303/), or `https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/<notebook>.ipynb`. For a live model, add `OPENROUTER_API_KEY` in the Secrets panel. The first cell clones the repository.

**2b · Locally**
```bash
git clone https://github.com/SDAIAAcademy/ae-303
cd ae-303/labs
cp .env.example .env            # optional: paste your key
uv sync                         # creates the environment from pyproject.toml and uv.lock
uv run jupyter lab              # open 00_setup_check.ipynb first
```
On Windows, if an import fails with "The filename or extension is too long", set `UV_PROJECT_ENVIRONMENT` to a short folder before `uv sync`.

## The scripted stand-in model

`standin.py` answers in place of a model. As the assistant it looks the question up in the case's item table, writes the right answer and plants failure modes at fixed rates per configuration; as a grader it applies keyword patterns that widen when the grader prompt describes implied promises and hedges; as the agent it follows a plan per task and departs from it at fixed rates per trial. It is a script, not a language model: it lets everyone reproduce the same numbers, and the reference runs in `data/reference/` were recorded with it. With a live model your numbers will differ.

| Setting (`.env`) | Default | Notes |
|---|---|---|
| `OPENROUTER_API_KEY` | empty | empty means the stand-in |
| `EVAL_MODEL` | `google/gemma-4-31b-it:free` | The assistant's model; any free model with JSON output |
| `EVAL_GRADER_MODEL` | `google/gemma-4-26b-a4b-it:free` | the model grader of Day 2 |
| `EVAL_FALLBACKS` | `google/gemma-4-26b-a4b-it:free,nvidia/nemotron-3.5-super-vl:free` | tried in order when a model is busy |
| `EVAL_STANDIN` | `0` | `1` forces the stand-in |
| `EVAL_QUICK` | `0` | `1` cuts the number of live calls (the stand-in always runs full size) |
| `EVAL_CACHE` | `1` | `0` sends every request again: needed for fresh samples in repeated trials |
| `EVAL_TEMPERATURE` | `0.7` | sampling temperature of the assistant and its agent on a live model; the grader always runs at 0 |

Free models change often. If a default disappears, pick another free model from <https://openrouter.ai/models?max_price=0>.

## Notebooks

| Day | Session | Notebook |
|---|---|---|
| 0 | Setup check | [`00_setup_check.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/00_setup_check.ipynb) |
| 1 | Evaluation is the specification | [`D1_1_twenty_inputs.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_1_twenty_inputs.ipynb) |
| 1 | Traces are the raw material | [`D1_2_traces.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_2_traces.ipynb) |
| 1 | Open coding | [`D1_3_open_coding.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_3_open_coding.ipynb) |
| 1 | From codes to a failure taxonomy | [`D1_4_taxonomy.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D1_4_taxonomy.ipynb) |
| 2 | Checks you can write in code | [`D2_1_assertions.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_1_assertions.ipynb) |
| 2 | Grounding and citation checks | [`D2_2_groundedness.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_2_groundedness.ipynb) |
| 2 | Model graders with binary criteria | [`D2_3_grader.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_3_grader.ipynb) |
| 2 | Is the grader valid in every category? | [`D2_4_calibration.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D2_4_calibration.ipynb) |
| 3 | Grading a transcript and an outcome | [`D3_1_outcome_process.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_1_outcome_process.ipynb) |
| 3 | Consistency and simulated users | [`D3_2_trials.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_2_trials.ipynb) |
| 3 | Is B better than A | [`D3_3_paired_bootstrap.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_3_paired_bootstrap.ipynb) |
| 3 | Slices and the production mix | [`D3_4_production_mix.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D3_4_production_mix.ipynb) |
| 4 | Golden sets, leakage and generated cases | [`D4_1_golden_set.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_1_golden_set.ipynb) |
| 4 | A regression gate in continuous integration | [`D4_2_regression_gate.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_2_regression_gate.ipynb) |
| 4 | From offline suites to online monitoring | [`D4_3_online_monitoring.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_3_online_monitoring.ipynb) |
| 4 | Online A/B tests when offline gains do not transfer | [`D4_4_online_ab.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/ae-303/blob/main/labs/D4_4_online_ab.ipynb) |

Exercises are marked **✏️ Exercise**. Inside a function they raise `NotImplementedError` until you write them; at the top of a cell they are an empty place to write. The cell after each exercise is a **safety net**: when your part is missing it uses the supplied reference, so every later cell still runs. Self-checks print ✅ or ❌. Cells marked **✱ Stretch** are optional. Complete versions are in `solutions/`.

Lab outputs go to `artifacts/<lab>/`, which git ignores. Delete `artifacts/` before running the course's `academy check`.

## The case study: a city licensing office

Synthetic and deterministic (seed 303, written by `prepare_data.py`); no real person or business.

| Data | File | Contents |
|---|---|---|
| Policy | `data/policy/LP-01 … LP-08` (`.json` and `.md`) | bilingual documents: scope, fees 2025 (LP-02, superseded), documents, processing times, renewal, home business, fees 2026 (LP-07), complaints and personal data |
| Case | `data/case/licences.json`, `data/case/items.jsonl` | 60 licences (synthetic contact numbers, personal data in the case's terms); 300 questions with expected facts |
| Inputs | `data/inputs/` | 20 questions for Lab 1.1, 100 for the traces |
| Traces | `data/traces/traces_100.jsonl` | The assistant's 100 traces (configuration A, stand-in) |
| Labels | `data/labels/` | a second reader's codes on 50 traces; 60 answers labelled for over-promising (train, dev, held-out); an audit of 360 live answers, 30 per intent and language (Lab 2.4) |
| Agent | `data/agent/tasks.jsonl`, `data/agent/sample_runs.jsonl` | ten renewal tasks; five recorded runs |
| Simulated applicants | `data/agent/user_cards.jsonl`, `data/reference/sim_runs_30.jsonl` | ten applicant cards, one for each task; thirty conversations with both sides scripted, planted faults included |
| Golden set | `data/golden/` | 120 items; `golden_v1.jsonl` (113 items, seven overlaps with prompt examples removed) frozen with its manifest |
| Generated candidates | `data/golden/seeds_3.jsonl`, `data/golden/candidates_30.jsonl` | three seed questions and thirty Arabic renewal candidates with an English gloss, written by a script in a model's place, planted faults included; the officer's verdicts on eight are in `data/reference/candidate_verdicts.json` |
| Online | `data/online/` | a week of synthetic production logs, a sample of about one conversation in four (Lab 4.3); the production mix of four weeks (Labs 2.4, 3.4); two weeks of a randomised A/B test with its plan (Lab 4.4) |
| Reference states | `data/reference/` | every lab's starting point and safety net |
| Prompt examples | `data/prompt_examples.jsonl` | the six few-shot examples in the assistant's prompt |

## Modules

| File | What it is |
|---|---|
| `evalkit.py` | paths, quick mode, reference states; `chat()` (live model with cache, or the stand-in); `Suite`, the small harness; statistics (`wilson`, `bootstrap`, `percentile`, `rogan_gladen`); Arabic `normalize`; `Tracer` |
| `assistant.py` | the assistant: retrieval, the prompts of configurations A, B and v3, `answer()`; the agent with its tools and `agent_run()` |
| `assistant_suite.py` | the course's reference suite (from Day 3 on), the reference over-promise grader, and the agent's outcome and process graders |
| `standin.py` | the scripted stand-in model |
| `simuser.py` | the simulated applicant of Lab 3.2: reading a card, the stop rule, the turn loop, and the scripts for both sides when no key works |
| `case.py` | the facts of the case: fees, documents, processing times |
| `compare.py` | A against B in one JSON: quality with the paired interval, cost, latency, the decision (Labs 3.3, 3.4); `--rerun` answers the items again |
| `ci/eval_gate.py` | the regression gate (Lab 4.2), a single-file script; `ci/baseline.json` is configuration A on golden v1; `ci/eval-gate.yml` is a GitHub Actions workflow to copy into `.github/workflows/` |
| `capstone/` | the capstone brief, the plan and README templates, and `starter_suite.py` (a suite, runner and gate for any application) |

The core modules use the Python standard library only, so the gate runs in CI with no install.
