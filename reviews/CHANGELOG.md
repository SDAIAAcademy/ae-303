# Changes

## 2027.6.0 (2026-12-27)

- Added, Day 3 Session 2 and Lab 3.2: a simulated user for a text agent (a card with a goal, facts and a persona, and a stop rule) and the check that comes before any grade: did the simulated user keep to its card? Three slides; new files `labs/simuser.py`, `data/agent/user_cards.jsonl` and `data/reference/sim_runs_30.jsonl`. Both sides of the thirty conversations are scripted, and the slides and the lab say so.
- Added, Day 4 Session 1 and Lab 4.1: generated test cases for a thin slice (vary on chosen axes, remove duplicates and leaks, a person judges the rest). Three slides; new files `data/golden/seeds_3.jsonl`, `data/golden/candidates_30.jsonl` and `data/reference/candidate_verdicts.json`. A script wrote the thirty candidates, with planted faults.
- To make room: Lab 4.1 supplies the choice of labelled items (its tasks 1 and 2 are now one) and the earlier tasks of Lab 3.2 take fewer minutes. Fifteen slides of Days 3 and 4 are shorter; none is removed.
- Two session titles changed: "Consistency and simulated users" and "Golden sets, leakage and generated cases".
- After the separate review: smoother Arabic in two candidates (C06, C15) and in the currency of four conversations, clearer exercise wording in Labs 3.2 and 4.1, and two more exact speaker notes. No figure moved.
- Practice: four new questions (48 in all). No existing question, checkpoint key, data file, golden version or figure changed.

## 2027.5.0 (2026-12-22)

- Changed (wording only): Lab 4.3 and the Day 4 slides now say that the week of logs is a sample of 260 conversations a day, about one in four of the 1,050 the service handles in Labs 2.4 and 4.4. The officer's limit of 40 reviews a day applies to that sample. No data, code or result changed.

## 2027.4.0 (2026-12-20)

The public text promises only what the course has. No lab, data, checkpoint or answer key changed.

- Removed: the supervised entry and exit checks, which had no paper in the course. Their 20% is shared between the other two parts: the capstone repository is now 75% of the result and the live defence 25%. Passing still needs 70% overall and at least 60% on the capstone rubric.
- Changed: the AI policy in the README names Lab 1.3, whose traces participants code themselves, as the lab without AI.

## 2027.3.1 (2026-12-20)

- Corrections, checked against the lab runs on the stand-in:
  - Day 1: the 100 traces are 59 English and 41 Arabic.
  - Day 2: two traces cite LP-09, not three. Five answers still fail after normalising, not six, and the notes name the two ungrounded answers the number check misses. The appeal interval in the checkpoint on categories ends at 0.64.
  - Day 2 and Lab 2.4: officers read the grader's fails each day; these do not join the review queue of Day 4.
  - Day 3 and Lab 3.4: fee and document questions are two in five of the golden items; complaints, renewals and personal-data questions are about two thirds of live traffic.
  - Day 4: with every critical floor at its baseline, an unchanged system fails most runs, not a third. Friday has 500 conversations and Sunday 1,200; Lab 4.4 labels its weekday counts as two-week totals. One week of the A/B test would only just separate 3 points from zero. The flag for a holder's phone is Restricted. The notes say that the workflow on the slide is shortened.
  - Lab 1.3: the first checkpoint names the two failures the neighbour passed.
  - README: the eight outcomes as in `course.json`; the capstone repository holds the grader's validity by category.
- Checkpoints and practice: the stem or an option reworded in two Day 1 checkpoints and two practice items, so that only the key is right. Keys unchanged.

## 2027.3.0 (2026-12-19)

- Pacing: slides open with the question or the case and reveal the answer step by step; the notes say what each press shows. Kickers name ideas, and the lab task numbers moved to the notes.
- Terms: every technical term is introduced with a one-line definition before a slide, checkpoint or lab relies on it. `course.json` lists them in `terms`.
- Day 1 opens with a course map and a short refresher (token, system prompt, retrieval, grounded). Short recaps for Cohen's kappa, continuous integration, 95% intervals, agents and data classification sit where they are used.
- Capstone: "Keep going" no longer points to AE-404, which is archived.
- Labs 1.1, 1.3, 2.2 and 2.3: wording only, no code or number changed. Practice bank: three items reworded to use terms already taught; keys unchanged.

## 2027.2.0 (2026-12-14)

- Case names: the case organisation is described instead of named ("a city licensing office", short form "the office"; «مكتب تراخيص في مدينة خيالية»). The 60 licence holders carry coded labels ("Bakery R-64884"), chosen so that the stand-in's planted failures, every count and every pass rate stay as they were; only some simulated latencies moved (Day 1's table now shows 380 ms for TR-033), and golden v1 has a new hash (`ed57a1a6446a1cc2…`, also in `ci/baseline.json`). LP-01 calls Bayan «مساعد مكتبنا», and a prompt example no longer names a cafe. The slide `nafitha-and-bayan` is now `office-and-bayan`.
- Day 2, session 4: "Calibrating a grader against people" becomes "Is the grader valid in every category?". The held-out TPR and TNR with Wilson intervals stay; new slides `agreement-hides-category`, `tnr-by-category`, `weak-category-rule`, `route-to-people` and `review-load` measure the two rates for every intent and language, mark weak categories by a rule fixed before the audit, route them to officers and size the daily review. Removed `correct-observed-rate` and `when-correction-fails`: correcting a grader's pass rate for its errors is taught in DS-403, which `calibration-report` now points to.
- Lab 2.4 "Grader validity by category" (`D2_4_calibration`, same file name): held-out rates, a 360-answer audit by category (`labs/data/labels/grader_audit_360.jsonl`), weak categories and the officers' daily load; writes `validity_report.md`.
- Day 3, session 4: "Cost and latency belong in the decision" becomes "Slices and the production mix": pass rates per language and intent, the golden mix against four weeks of live traffic, and the gain reweighted to the traffic applicants send (+12.5 points on the golden mix, +4.1 on the production mix, so the rule keeps A). Cost per completed task and p95 latency stay as columns of the decision table; AE-312 goes deeper on cost. New slides `slice-gains`, `golden-vs-live-mix`, `reweight-formula`, `two-mixes-two-gains`, `small-slice-big-weight`, `mix-decides`, `weights-from-logs`; removed `per-completed-task`, `assumption-named`, `latency-percentiles`. Lab 3.4 replaced: `D3_4_production_mix` (data: `labs/data/online/production_mix.json`).
- Day 3: the closing slide `next-ae-404` is replaced by `next-ds-403`, a pointer to DS-403, the shared course on clustered and paired intervals, sizing an evaluation, grader correction and release criteria. The notes of `interval-over-tasks` and the capstone's "Keep going" slide point there too.
- Day 4, session 4: "Reporting results people can act on" becomes "A/B tests when offline gains do not transfer": randomising applicants, one primary metric and three guardrails, a rough size from the standard error of a proportion, full weeks, the sample-ratio check, the result against the minimum effect, the guardrails and why the offline gain shrank online. Removed `memo-six-parts`, `memo-from-numbers`, `rerun-reproduces`; `capstone-plan` stays. Lab 4.4 replaced: `D4_4_online_ab` (data: `labs/data/online/ab_test.csv` and `ab_plan.json`, two weeks of synthetic randomised logs); the capstone plan stays as its last step.
- Outcomes: LO4 now covers validity per category and routing to people; LO6 weighs the comparison by the production mix; new LO8 reads an online A/B test.
- Practice bank: 44 exam-style items. 24 added (one or more per session, two "choose TWO"); 20 kept and rewritten at exam length; 24 removed, among them the items on the pass-rate correction, the decision memo and the re-run of `compare.py`.
- Capstone: the calibration section of the README template and `calibration.md` report validity per category and the routed categories instead of a corrected pass rate.
- `labs/prepare_data.py` writes the three new data sets with their own seeds; all earlier data are unchanged.
- Sources: removed judgy (the pass-rate correction left with its slides); added the companion site of Kohavi, Tang and Xu, Trustworthy Online Controlled Experiments.
- Independent review fixes:
  - The assistant has no invented name any more: it is "the office's assistant" or "the assistant" («المساعد الآلي لمكتبنا» in the Arabic policy text). The prompts say "You are the online assistant of a local licensing office"; greetings in the generated questions are "Dear office," and «السلام عليكم،». The lab modules are now `labs/assistant.py` and `labs/assistant_suite.py`, the golden manifest is `assistant-golden`, and the Day 1 slide on the case is now `office-and-assistant`. The stand-in seeds each answer on the question's text, so the greeting questions drew again and the data were regenerated with the same seeds. The greetings were chosen so that every decision holds (B − A on the golden mix +12.5 points, paired interval +6.7 to +18.3; +4.1 points on the production mix; the A/B test unchanged). Figures that moved: Lab 1.1 (6 of 20 replies with a problem), the first-failure taxonomy (contact, ungrounded and wrong-language 7 each; missed handoffs 5) and its priorities, Lab 2.1 (wrong_language 86 of 97, also below its threshold), Lab 2.2 (Arabic 0.913 after normalising), the thin grader prompt (0.40, 0.25, 0.63), Lab 3.3 (A 69 and B 84 of 120; unpaired +0.0 to +24.2), Lab 3.4 (golden 57.5% and 70.0%, production 56.1% and 60.2%, cost SAR 0.671 to 0.766, English p95 2,096 ms), golden v1's hash (`2bedb4add523…`, also in `ci/baseline.json`) and the gate's baselines and floors (contact 0.965 and 0.931, missed handoffs 0.667 and 0.449). Lab 4.1's stretch now counts distinct items: five golden items overlap the grader's development questions, in six pairs.
  - Day 1, session 3: Cohen's kappa is recalled from AE-201, not taught again. The slide `kappa-above-chance` becomes `agreement-recall`; Lab 1.3, task 3 computes agreement and where the readers disagree and reads kappa from statsmodels. AE-201 is added to the prerequisites.
  - `labs/solutions/answer_key.md` now covers the three data sets added in 2027.2.0: the grader audit by category, the production mix with both gains, and the A/B test with its split, interval, guardrails and planted effects.
  - Depth: Day 3 adds `clean-state` (every agent run starts from a fresh state, never the office's systems) and `task-spread` (read the tasks that sometimes pass); Day 4 adds `grow-golden` (where new golden items come from), `golden-overuse` (tuning against the golden set spends its value), `baseline-update` (the baseline moves only by a reviewed change) and `pin-model` (pin the model version the gate runs). Words on slides without tables: Day 3 1,955, Day 4 1,905.
  - Practice bank: the kappa item is replaced by `q-disagreements-first` (settling disagreements before counting); eight items state the rule they apply (the guide's order, the three outcomes, the routing actions, the live-traffic rule) or define p95, TNR and pass^5; `q-pass-k-choice` uses figures that ten tasks of five runs can give (0.90 and 0.60).
