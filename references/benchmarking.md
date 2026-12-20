# Benchmark (optional)

Run only when the user agrees. State the call count and upper-bound cost first.

## Three arms

| Arm | Config | When to run | Shows |
| :-- | :----- | :---------- | :---- |
| A | old model, old prompts | before any edit | starting point |
| B | new model, old prompts | after API fixes, before prompt changes | what a find-and-replace gives |
| C | new model, migrated prompts | after all changes | what the migration adds (C − B) |

A retired or rerouted source has no Arm A: compare B and C. If Arm A's response
`model` is not the source, stop.

## Metrics

Pick those that matter for the route.

| Metric | Measure |
| :----- | :------ |
| Task success | checks or a fixed-rubric judge model, same judge for all arms |
| Output contract | parse rate through the real parser |
| Tool calls | right tool, valid arguments, no call when none is needed |
| Latency | p50 and p95, 20 or more runs per case, label cold or warm cache |
| Cost per request | all calls in the interaction, including thinking and cache writes |
| Refusals | rate on a factual and adversarial set |

## Keep it honest

- Same cases, same order, all arms.
- Set effort explicitly per arm: defaults differ between models. Sweep it on
  the new model before judging cost or quality.
- Report `n`. Small `n` makes deltas indicative only.
- Optional single score: `0.5 quality + 0.3 cost + 0.2 speed`. Show the rows
  behind it.
- Never present example numbers as measured.

## Report

One table, arms as columns, then `model delta (B−A)`, `skill delta (C−B)`,
`net (C−A)`.
