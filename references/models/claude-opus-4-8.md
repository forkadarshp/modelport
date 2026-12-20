# Claude Opus 4.8

Model ID: `claude-opus-4-8`
Pricing: $5 / $25 per million input / output tokens
Status: legacy. Superseded by `claude-opus-5-5.md`. Still the required layer
when upgrading from Opus 4.7 or older.
Layering: apply the steps here, but take the model ID from the target guide.
Last verified: legacy, written at the Opus 4.8 launch (May 2026)

## From Opus 4.6 or earlier: Opus 4.7 breaking changes

| Change | Detail |
| :----- | :----- |
| Sampling parameters | Non-default `temperature`, `top_p`, `top_k` return 400. Remove them. |
| Extended thinking | Replace manual config with `{type: "adaptive"}` and `effort`. |
| Tokenizer | Changed: recount tokens, limits, and cost. |
| Assistant prefill | Returns 400. Use `output_config.format`. |

## From Opus 4.7

No breaking API changes.

- Re-baseline tuned effort levels: the budget per level changed.
- `speed: "fast"` errors since 2026-11-30. Remove it.
- Prompts: instructions are followed literally. State format, length, and scope.
