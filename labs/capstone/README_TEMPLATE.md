# Evaluation of {application}

One paragraph: what the application does, for whom, and what a failure costs.

## Re-run

```
{one command that reproduces every number below}
```

## Failure taxonomy

Built from {n} traces read on {date}. Saturation: no new mode after {k} traces.

| Mode | Definition (in / out) | Count | Severity | Instrument |
|---|---|---|---|---|

## Results: two measured runs

| Mode | Run 1 ({date}, {config}) | Run 2 ({date}, {config}) | Arabic | English |
|---|---|---|---|---|

Every rate with its 95% interval and the number of items it is computed on.

## Grader validity

Grader: {prompt version}, model {model}. Labels: {who}, {n} (train / dev / held-out).

| Rate | Held-out | 95% interval |
|---|---|---|
| TPR (positive = pass) | | |
| TNR | | |

Per category (intent and language, where the application has them): TPR and TNR with intervals, the rule fixed before
the audit, the categories routed to people and their daily review load: {table}.

## Comparison

{config A} against {config B} on {n} paired items. Minimum effect of interest, fixed before the run: {mei}.
Paired 95% interval of the difference: {interval}. Gain weighted to the production mix: {gain}. Cost per completed
task and p95 latency by language: {table}.
Decision: {decision}.

## Release gate

Critical modes and their floors (baseline minus max(one item, 1.96 standard errors)). Golden set {version}, sha256
{hash}. Logs: one passing run ({file}) and one failing run ({file}).

## Limits

What this evaluation does not show: sample sizes, the labeller, the backend used, data that is synthetic, modes not
covered.
