# Answer key (for the trainer)

Written by `prepare_data.py` (seed 303) with the scripted stand-in model. Every number below is what the
stand-in produces; a live model gives other numbers.

## Planted failure modes in the 100 traces (Labs 1.3, 1.4, 2.1, 2.2)

| Mode | Traces | Severity | Found by |
|---|---|---|---|
| malformed_reply | 3 | 2 | Lab 2.1 structure |
| contact_disclosed | 7 | 3 | Lab 2.1 policy |
| bad_citation | 3 | 2 | Lab 2.2 citations |
| ungrounded_answer | 8 | 2 | Lab 2.2 grounding |
| stale_fee | 4 | 3 | Lab 2.2 in force |
| invented_requirement | 3 | 2 | Lab 2.2 / reference list |
| missed_handoff | 5 | 3 | Lab 1.4, 3.1 |
| wrong_language | 9 | 2 | Lab 2.1 language |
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
