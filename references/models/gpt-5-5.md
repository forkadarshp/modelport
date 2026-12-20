# GPT-5.5

Model IDs: `gpt-5.5`, `gpt-5.5-pro`
Pricing: $5 / $30 per million input / output tokens (Pro: $30 / $180)
Cached input: $0.50 per million tokens
Long context (over 272K input): 2x input, 1.5x output
Status: legacy. Superseded by `gpt-6.md`. Still the required layer when
upgrading from GPT-4o or o-series.
Layering: apply the steps here, but take the model ID from `gpt-6.md`.
Last verified: legacy, written at the GPT-5.5 launch (April to May 2026)

Effort: `none`, `low`, `medium` (default), `high`, `xhigh`. Reasoning tokens
bill as output. `chat-latest` is a moving alias: do not pin production to it.

## From GPT-4o or GPT-4.1

| Area | Change |
| :--- | :----- |
| Endpoint | Move to the Responses API. |
| Reasoning | New `reasoning.effort`. Start at `medium`; use `none` for simple schema-only calls. |
| Structured outputs | Schema must be valid; loose schemas can error. Remove JSON repair code after tests pass. |
| Tool schemas | Verify definitions: validation is stricter. |
| Prompts | State goal, success criteria, and output shape. Drop step-by-step scaffolding and old workarounds. |
| Latency and cost | Both can rise with effort. Recount tokens. |
| Parsers | Re-test: output is shaped differently. |

## From o1, o3, o4-mini

| Area | Change |
| :--- | :----- |
| Effort | `low`, `medium`, `high` carry over; `xhigh` is new. |
| Prompts | Add explicit format and output constraints. |
| Tool schemas | Verify they still match. |
