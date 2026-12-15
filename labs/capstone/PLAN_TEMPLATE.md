# Capstone plan: {application}

Participant: {name} · Written: {date}

## The application

{application}: {what_it_does}

Languages: {languages} · Data: {data_source} (synthetic or permitted only; no personal data in the repository)

## Failure modes I expect (to be confirmed by reading traces)

{modes}

## Instruments

- Code-based checks: {code_checks}
- One model grader (binary): {grader}, labelled by {labeller} ({n_labels} labels: train, dev, held-out)
- Human review: {human_review}

## Comparison and gate

- Configurations compared: {configs}
- Minimum effect of interest, fixed now: {mei}
- Critical modes for the gate: {critical}

## Order of work (the evening of Day 4 and the capstone day)

1. Traces first: read and code traces of the application, then the taxonomy with definitions and counts.
2. The suite: one check per failure mode; the grader, its labels and its validity on held-out labels and per category.
3. Golden set v1 with a hash; two measured runs; the comparison with a paired interval against the minimum effect.
4. The gate with one passing and one failing run and their logs; the README with its limits and one re-run command.

After the course (the tracked follow-up, within four weeks): run the gate on your own application and send the logs
of one passing and one failing run.
