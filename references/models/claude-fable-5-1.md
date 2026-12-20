# Migrating to Claude Fable 5.1: breaking changes and fixes

Model ID: `claude-fable-5-1` (verified organizations: `claude-mythos-5-1`)
Pricing: $10 / $50 per million input / output tokens
Cache reads: $0.25 per million tokens
Context / output: 1M tokens / 128K tokens
Status: legacy. Superseded by `claude-fable-5-2.md`. Still the required layer
when upgrading from Fable 5 or older. The model itself remains active.
Layering: apply the steps here, but take the model ID from the target guide.
Last verified: legacy, content verified 2026-10-11

**Migrate here only when the user explicitly chose it.** The default upgrade
target for "latest model" is `claude-opus-5-5`.

## Required changes (will 400)

| Change | Detail |
| :----- | :----- |
| Thinking config | Thinking is always on. Omit `thinking` or send `{type: "adaptive"}`. `{type: "disabled"}` and `budget_tokens` both 400. |
| Sampling parameters | Non-default `temperature`, `top_p`, `top_k` 400. |
| Assistant prefill | 400. Use `output_config.format` or system prompt instructions. |
| Forced tool use | `tool_choice` `any` and `tool` 400. Use `auto` + `strict: true`, or structured outputs. |
| Preserved thinking | Replayed thinking blocks after an edit to `system`, `tools`, or earlier `messages` fail the prefix check, which may or may not return 400 (always on Mythos 5.1). Keep histories append-only: mid-conversation `role: "system"` messages, `tool_addition` / `tool_removal` blocks, server-side compaction or context editing. |
| Data retention | Requires 30-day retention. Zero-data-retention orgs get `400 invalid_request_error` unless Anthropic expressly authorized it. |
| Refusals | Classifiers can decline cyber, biology research, and similar requests. Check `stop_reason == "refusal"` before reading `content`. |

## Refusal fallback (ship from day one)

Fallbacks are not automatic. Add one, tell the user, and drop it only if they
decline.

| Platform | Mechanism |
| :------- | :-------- |
| Claude API, Claude Platform on AWS | Server-side: beta `server-side-fallback-2026-07-01` + `fallbacks: "default"` (routes by refusal category). Older array form: beta `server-side-fallback-2026-06-01` + `fallbacks: [{"model": "claude-opus-4-8"}]`. |
| Amazon Bedrock, Vertex AI, Foundry | SDK client middleware (`BetaRefusalFallbackMiddleware` + one `BetaFallbackState` per conversation). |
| Raw HTTP | Retry on another model. Use fallback credit (`fallback-credit-2026-07-01`) to keep cache-read pricing. The retry body must match the refused request exactly. |

Thinking blocks from Fable 5.1 are read only by Fable 5.1 and Mythos 5.1.
After a fallback, the next model runs without that reasoning. Do not strip
blocks yourself.

## Silent changes

| Change | Action |
| :----- | :----- |
| `thinking.display` default `"omitted"` | Set `"summarized"` for readable reasoning. Pass blocks back unchanged, empty ones included. |
| Turns run many minutes | Plan timeouts, streaming, and progress UX. Check in asynchronously. |
| Tokenizer | Roughly unchanged from Opus 4.7 and 4.8. From Opus 4.6, Sonnet, or Haiku, expect about 1x to 1.35x more tokens. Re-baseline with `count_tokens`. |
| Effort | Supports `low` to `max`. Lower levels often beat prior-generation `xhigh`. Sweep `low` and `medium` for routine work. |

## Prompt tuning (optional)

State goals and constraints; drop step-by-step scaffolding. Require progress
claims to match a tool result. Tell it to report findings and stop when the
user only described a problem. Do not show remaining-token counts.
