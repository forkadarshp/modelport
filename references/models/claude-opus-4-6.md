# Claude Opus 4.6

Model ID: `claude-opus-4-6`
Pricing: $5 / $25 per million input / output tokens
Status: legacy. Superseded by `claude-opus-4-8.md` and `claude-opus-5-5.md`.
Layering: apply the steps here, but take the model ID from the target guide.
Last verified: legacy, written at the Opus 4.6 launch (February 2026)

## From Opus 4.5 or earlier

| Area | Change |
| :--- | :----- |
| Extended thinking | Replace `budget_tokens` with `{type: "adaptive"}` and set `effort`. |
| Long inputs | 1M context: drop chunking or context workarounds you no longer need. |
| Long outputs | 128K output: drop output chunking. |
| Computer use | Retest: behavior changed. |

## From Opus 4 or 4.1

All of the above, plus:

- Re-check prompts: instructions are followed more literally.
- Verify tool schemas: validation is stricter.
