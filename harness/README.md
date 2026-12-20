# Migration Benchmark Harness

A runnable, closed-loop evaluator for the three-arm migration benchmark
described in [`../references/benchmarking.md`](../references/benchmarking.md).
Run a scenario, read the leaderboard and the failing cases, tighten the
enhanced system, and re-run — iterating until the migrated system measurably
beats both the baseline and a raw model swap.

## The three arms

| Arm | Config | Isolates |
| --- | --- | --- |
| A baseline | old model + baseline prompt | starting point |
| B naive swap | new model + baseline prompt | raw model delta |
| C ModelPort | new model + enhanced prompt | the skill's added value |

## Quickstart

```bash
# offline, deterministic — no API key needed
python3 run.py --provider sim

# real measured numbers — needs an API key or auth token and `pip install anthropic`
python3 run.py --provider anthropic

# sweep a sequence of prompt revisions and watch the score trajectory
python3 iterate.py
```

Output: a leaderboard (task success, output-contract conformance, tool-call
accuracy, p95 latency, cost/req, weighted composite), an attribution line
(model delta B−A, skill delta C−B, net C−A), and the list of cases the
ModelPort arm still fails — your to-do list for the next iteration.

## The loop

1. Run the harness.
2. Read the leaderboard + failing cases.
3. Tighten the enhanced prompt/config for the failing dimension(s).
4. Re-run; confirm the composite and the skill delta (C−B) went up.

This is exactly how the bundled scenario was tuned: a vague enhanced prompt
scored a **negative** skill delta (it cost more without lifting quality); making
the contract explicit (JSON-only, enumerated schema, no prose) moved ModelPort
from last place to a clear win.

## Automated sweep (`iterate.py`)

`iterate.py` runs that loop for you — a sequence of cumulative prompt revisions,
one technique each, with the score trajectory:

```bash
python3 iterate.py
```

On the bundled scenario the curve climbs from composite 0.68 to 0.78 over the
first eight steps (task/contract/tool 64% → 93%, failing cases 6 → 1), then
**plateaus**: the last two steps (lowercase rule, few-shot example) add prompt
length and cost without lifting the capped scores, so the composite dips
slightly. Two real takeaways the harness surfaces:

- the pre-plateau step is the optimum — more prompt is not better;
- the final failing case isn't solvable by prompting alone (it needs a fallback
  or output validator), which is a design signal, not a prompt bug.

## Providers

- **`sim`** — offline and deterministic. Outputs are a *simulation* driven only
  by prompt explicitness and a per-model "literalness" knob (the documented
  Opus 4.7+ trait: newer models follow instructions more literally, punishing
  vague prompts and rewarding precise ones). The grading, scoring, and
  leaderboard pipeline is real; **the numbers are illustrative, not measured.**
- **`anthropic`** — real Messages API calls. Same graders, real numbers. Safe
  for current models: it never sends `temperature`, `thinking`, prefill, or a
  forced `tool_choice` (all rejected by Opus 5.5, Sonnet 5.5, Haiku 5.5, and
  Fable), reads content blocks by type, and treats a `refusal` stop reason as a
  failed case. A tool call gets one stub result back, so the JSON contract is
  graded on the final answer; latency and tokens cover both calls. More than one
  tool call fails the tool grade. Add an optional `request` block to a scenario to set
  `effort` and `max_tokens` (default 4096, which leaves room for always-on
  thinking).

## Define your own scenario

Copy `scenarios/support_triage.json` and edit:

- `models` — old/new model IDs
- `request` — optional `{"effort": "low", "max_tokens": 4096}` for `--provider anthropic`
- `prompts.baseline` / `prompts.enhanced` — the configs for arms A/B vs C
- `tools`, `categories` — the task surface
- `eval_cases` — inputs + expected `{category, tool, args}` and a `difficulty`
- `sim` — one entry per model in `models`: simulator knobs plus `price_in` and
  `price_out` per token. Prices feed the cost column on every provider.

## Files

- `run.py` — orchestrates the three arms, grades, prints the leaderboard
- `iterate.py` — prompt-optimization sweep (score trajectory across revisions)
- `graders.py` — provider-agnostic scoring (contract, tool, task)
- `providers.py` — `SimProvider` (offline) + `AnthropicProvider` (real)
- `scenarios/` — fixtures: `support_triage` (contract-focused, plateaus ~93%)
  and `ops_routing` (harder multi-tool routing, plateaus ~79% — several
  compound/ambiguous cases prompting can't fix). Add `--scenario` to target one.
- `tests/` — `python3 -m unittest discover -s tests`
