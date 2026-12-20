# Migrating to Claude Fable 5.2: breaking changes and fixes

What breaks when you move code to `claude-fable-5-2`, the fix for each, and what to re-tune.

Model ID: `claude-fable-5-2` (verified organizations: `claude-mythos-5-2`)
Pricing: $8 / $40 per million input / output tokens (Fable 5.1: $10 / $50)
Cache reads: $0.20 per million tokens
Context / output: 1M tokens / 128K tokens
Last verified: 2026-12-20
Source: Anthropic "Claude Fable 5.2 and Claude Mythos 5.2 migration guide",
"What's new" and pricing pages (platform docs)

Anthropic's most capable widely released model. **Migrate here only when the
user explicitly chose it.** The default upgrade target for "latest model" is
`claude-opus-5-5`.

On Amazon Bedrock the ID is `global.anthropic.claude-fable-5-2` or
`us.anthropic.claude-fable-5-2`, served by the `bedrock-runtime` endpoint only.

## Changelog (vs Fable 5.1)

- 20% cheaper per token.
- Prefix checks fail with a 400 on every account.
- Thinking blocks cannot be read by Fable 5.1 or other earlier models.
- `computer_20251124` removed outside Amazon Bedrock.
- Advisor pairing narrowed.
- New `cryptanalysis` refusal category.
- Fast mode: $16 / $80 per million tokens on the Claude API.

## Required changes (will 400)

Apply `claude-fable-5-1.md` first for thinking config, sampling parameters,
prefill, and forced `tool_choice`. All of those still apply.

| Change | Detail |
| :----- | :----- |
| Prefix check | A replayed thinking block after an edit to `system`, `tools`, or earlier `messages` returns 400 (`The block is bound to a different conversation`) on **every** account. Retrying the same body does not clear it. |
| Computer use | `computer_20251124` 400s on every platform except Amazon Bedrock. Declare `{"type": "computer_toolset_20260801"}` (no beta header, `name`, or display size) and update the agent loop. |
| Advisor tool | A 5.2 executor accepts only `claude-fable-5-2` or `claude-mythos-5-2` as advisor. Changing the advisor edits `tools`, so do it in new conversations. |
| Structured outputs with CMEK | Only if the organization uses CMEK (ask; code cannot show it): those get neither `strict: true` nor `output_config.format`. Remove them and validate in code. |
| Priority Tier | Not supported (Fable 5 was). A Priority Tier request fails validation. |
| Data retention | 30 days required, unless Anthropic expressly authorized zero data retention. |

To find history edits before switching traffic: send beta
`thinking-binding-controls-2026-08-01` with
`thinking.block_binding.prefix_mismatch_behavior: "drop_block"`, then log
`input_transformations` and fix every `prefix_binding_mismatch`. `drop_block`
is a stopgap: dropped blocks can raise output tokens.

## Silent changes

| Change | Action |
| :----- | :----- |
| Other models cannot read 5.2 thinking blocks | A router switch, retry, or refusal fallback drops them, unbilled. Keep sending the whole conversation. |
| Blocks are tied to the producing account | Replay a stored conversation through the same or a linked account. |
| `cryptanalysis` refusals | Handle every `stop_details.category`. An explicit `fallbacks` list may name only permitted targets. Prefer `fallbacks: "default"` (beta `server-side-fallback-2026-07-01`). |
| "Don't think" prompt lines ignored at `medium` effort and above | Remove them. Lower `effort` instead. |
| Small `max_tokens` | Thinking can consume it and end with `stop_reason: "max_tokens"` and no text. Raise the cap. |
| Subagent self-review at `xhigh` and `max` | Re-check cost. State a delegation limit if unwanted. |
| Separate rate limit | Not shared with Fable 5.1 or 5. Check before moving production traffic. |

## Upgrade paths

| From | Apply, in order |
| :--- | :-------------- |
| Fable 5.1 | This guide only. |
| Fable 5 | `claude-fable-5-1.md`, then this guide. |
| Opus 5.5 | This guide, plus `claude-fable-5-1.md` for sampling, prefill, and refusal handling. Re-baseline cost. |
| Opus 5 or older | The Opus path in `INDEX.md`, then this guide. |

## Validation notes

- Smoke test: assert `response.model.startswith("claude-fable-5-2")`.
- Test a long tool loop with thinking blocks replayed unchanged.
- Re-run the effort sweep and re-baseline cost and latency.

## Model ID reference

| Version | Model ID | Status |
| :------ | :------- | :----- |
| Fable 5.2 | `claude-fable-5-2` | Current |
| Fable 5.1 | `claude-fable-5-1` | Active |
| Fable 5 | `claude-fable-5` | Active |
| Mythos 5.2 | `claude-mythos-5-2` | Verified organizations only |
