# Claude Sonnet 4.5

Model ID: `claude-sonnet-4-5`
Pricing: $3 / $15 per million input / output tokens
Status: legacy. **Retired on the Claude API 2026-11-30.** Never target it.
Layering: apply the steps here, but take the model ID from
`claude-sonnet-5-5.md`.
Last verified: legacy, written at the Sonnet 4.5 launch (September 2025)

## From Sonnet 4

Same API surface: no required code change.

## From Sonnet 3.7 or earlier

| Area | Change |
| :--- | :----- |
| API version | Update it: some request and response fields changed. |
| Tool schemas | Verify definitions: schema validation is stricter. |
| System prompts | Review: instructions are followed more literally. |
| Output parsing | Re-test parsers: formatting and stop behavior differ. |
| Beta headers | Remove legacy `anthropic-beta` values no longer needed. |
