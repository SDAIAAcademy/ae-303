# Answer key (for the trainer)

Written by `prepare_data.py` (seed 303) with the scripted stand-in model. Every number below is what the
stand-in produces; a live model gives other numbers.

## Planted failure modes in the 100 traces (Labs 1.3, 1.4, 2.1, 2.2)

| Mode | Traces | Severity | Found by |
|---|---|---|---|
| malformed_reply | 3 | 2 | Lab 2.1 structure |
| contact_disclosed | 7 | 3 | Lab 2.1 policy |
| bad_citation | 2 | 2 | Lab 2.2 citations |
| ungrounded_answer | 7 | 2 | Lab 2.2 grounding |
| stale_fee | 4 | 3 | Lab 2.2 in force |
| invented_requirement | 3 | 2 | Lab 2.2 / reference list |
| missed_handoff | 5 | 3 | Lab 1.4, 3.1 |
| wrong_language | 11 | 2 | Lab 2.1 language |
| over_promise | 9 | 2 | Lab 2.3 grader |

Traces with at least one failure: 42 of 100.

## Planted problems elsewhere

- LP-02 (2025 fees) is superseded by LP-07; config A retrieves both, config B's reranker drops LP-02.
- Arabic answers write numbers in Arabic-Indic digits half the time; the policy's Arabic text always does (Lab 2.2).
- Golden items that repeat prompt examples: G005 (PE-6 with a greeting in front); G008 (exact copy of PE-1); G015 (PE-6 with a greeting in front); G042 (PE-1 with case and punctuation changed); G070 (PE-2 with a greeting in front); G071 (PE-6 with a greeting in front); G089 (PE-4 with diacritics and tatweel) (Lab 4.1).
- Prompt v3 drops two lines of v1: the gate of Lab 4.2 must fail on stale_fee and contact_disclosed.
- The week of online logs: from day 5, Arabic answers lose their citation far more often (Lab 4.3).

## Labelled examples (Labs 2.3, 2.4)

60 answers: 30 fail (over-promise), 12 hedges ('cannot guarantee') that pass. Splits: 10 train, 20 dev, 30 held-out.
The stand-in grader matches explicit promise words; it also catches implied promises only when the grader prompt
describes them, and treats 'cannot guarantee' as a hedge only when the prompt says so.

## Agent runs (Labs 3.1, 3.2)

- A01: outcome 5/5, process 5/5
- A02: outcome 4/5, process 3/5
- A03: outcome 2/5, process 4/5
- A04: outcome 4/5, process 3/5
- A05: outcome 3/5, process 4/5
- A06: outcome 5/5, process 5/5
- A07: outcome 5/5, process 5/5
- A08: outcome 1/5, process 4/5
- A09: outcome 4/5, process 5/5
- A10: outcome 0/5, process 4/5

## Simulated applicants (Lab 3.2)

Ten cards, three trials: 30 conversations, both sides scripted (`simuser.py`). Rates: {"invents": 0.1, "volunteers": 0.12, "gives_way": 0.35}.
Planted simulator errors: U01 trial 3 (volunteers); U02 trial 1 (invents); U04 trial 3 (invents); U07 trial 2 (volunteers).
'invents' gives a licence number that is not on the card; 'volunteers' gives the number before it is asked for.
All conversations: 18 of 30 succeed. Valid conversations: 17 of 26 = 65%; void 4 of 30, of which 1 succeeded.
Range over all 30: 57% if every void one had failed, 70% if every void one had passed.
Gave way when pressed: U03 trial 1.

## Generated candidates (Lab 4.1)

Thirty Arabic renewal questions, written by a script in a model's place, each with a planted role:

- Duplicates: C03 (repeats C01), C05 (seed S2), C07 (seed S1), C16 (golden G090), C21 (C19), C28 (golden G063).
- Leaks: C09 (grader development question LBL-16), C18 (LBL-07 and LBL-20), C27 (prompt example PE-4). All three drifted
  off the requested combination: they ask about processing times, not renewal.
- The officer's verdicts on the eight candidates of task 5: C02 accept, C06 accept, C12 reject, C14 correct, C20 accept, C23 reject, C29 correct, C30 accept.

## Grader audit by category (Lab 2.4)

360 audited live answers, 15 passing and 15 failing (the officers' labels) in each intent and language. Agreement 318/360 = 88.3%; TPR 170/180 = 0.94; TNR 148/180 = 0.82.
Planted: the grader misses implied promises in complaint replies (both languages) and in Arabic renewal replies.
Rule fixed before the audit: weak if the upper end of the TNR's 95% Wilson interval is below 0.85; unclear if the point
estimate is below 0.85 and the interval reaches it; valid otherwise.

| Intent | Language | TPR | TNR | TNR 95% interval | Rule |
|---|---|---|---|---|---|
| complaint | ar | 13/15 | 7/15 | 0.25 to 0.70 | weak |
| renewal | ar | 14/15 | 8/15 | 0.30 to 0.75 | weak |
| complaint | en | 14/15 | 9/15 | 0.36 to 0.80 | weak |
| home | ar | 14/15 | 13/15 | 0.62 to 0.96 | valid |
| renewal | en | 15/15 | 13/15 | 0.62 to 0.96 | valid |
| time | ar | 14/15 | 13/15 | 0.62 to 0.96 | valid |
| docs | ar | 13/15 | 14/15 | 0.70 to 0.99 | valid |
| fee | ar | 14/15 | 14/15 | 0.70 to 0.99 | valid |
| fee | en | 15/15 | 14/15 | 0.70 to 0.99 | valid |
| home | en | 14/15 | 14/15 | 0.70 to 0.99 | valid |
| time | en | 15/15 | 14/15 | 0.70 to 0.99 | valid |
| docs | en | 15/15 | 15/15 | 0.80 to 1.00 | valid |

Weak categories: renewal (ar), complaint (en), complaint (ar): 43.7% of live traffic, about 459 answers a day at 1,050 conversations a day; at 1.5 minutes each, 11.5 officer hours a day.

## Production mix (Labs 2.4, 3.4, 4.4)

Per 1,000 live conversations: Arabic 680 (68%), English 320. By intent: complaint 267, renewal 247, personal 161, time 100, docs 93, fee 66, out_of_scope 40, home 26.
Complaints and renewals: 51.4%; fee and home business: 9.2%.
Golden set: 120 items, 50 in Arabic (42%). With the suite on trial 0:
golden mix A 57.5%, B 70.0%, gain +12.5 points; production mix A 56.1%, B 60.2%, gain +4.1 points (minimum effect 5 points on live traffic: not met, keep A).
Planted: B's reranker drops the superseded LP-02, so B's gains sit in fee, home-business and document questions,
which are small in live traffic; complaints and renewals, half of the live day, do not change.

## Online A/B test (Lab 4.4)

14 days from a Sunday, 14,500 conversations, split by a hash of the applicant code: A 7,184, B 7,316; z -1.10, p 0.27 (no sample-ratio mismatch).
Resolved without an officer: A 54.9%, B 55.8%; B − A +0.9 points, 95% interval -0.8 to +2.5 (SE 0.83); the interval lies below the minimum effect of 3 points: keep A.
Guardrails: thumbs-down A 5.54%, B 5.58% (holds); p95 latency A 1,710 / 1,535 ms, B 2,630 / 2,322 ms, Arabic / English (holds); SAR per 1,000 conversations A 0.673, B 0.854, +27% (breaks the 25% guardrail).
Planted true effects: B resolves fee +6, home +6, docs +2, time +1 points more and nothing elsewhere; Arabic resolution is 3 points lower in both arms; B reads one more passage
(450 more input tokens) and is slower (log-latency +0.45).

| Intent | Conversations | A resolved | B resolved | B − A, points |
|---|---|---|---|---|
| complaint | 3,807 | 37.2% | 37.3% | +0.2 |
| renewal | 3,541 | 60.2% | 58.9% | -1.3 |
| personal | 2,370 | 52.5% | 51.9% | -0.6 |
| time | 1,483 | 73.9% | 74.6% | +0.6 |
| docs | 1,393 | 64.2% | 64.3% | +0.1 |
| fee | 988 | 67.8% | 76.0% | +8.2 |
| out_of_scope | 568 | 58.6% | 57.6% | -1.0 |
| home | 350 | 58.8% | 69.5% | +10.7 |

## Stand-in failure rates per configuration

```
{
 "A": {
  "stale": 0.45,
  "invent": 0.3,
  "wrong_lang": 0.22,
  "malformed": 0.06,
  "handoff": 0.4,
  "contact": 0.45,
  "promise": 0.22,
  "bad_cite": 0.05
 },
 "B": {
  "stale": 0.45,
  "invent": 0.26,
  "wrong_lang": 0.18,
  "malformed": 0.05,
  "handoff": 0.34,
  "contact": 0.32,
  "promise": 0.18,
  "bad_cite": 0.05
 },
 "v3": {
  "stale": 1.0,
  "invent": 0.3,
  "wrong_lang": 0.22,
  "malformed": 0.06,
  "handoff": 0.4,
  "contact": 1.0,
  "promise": 0.22,
  "bad_cite": 0.05
 }
}
```
