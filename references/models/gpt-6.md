# Migrating to GPT-6.x (6.3 Astra, 6.2 Sol, 6.1 Terra, 6 Luna): breaking changes and fixes

What changes when you move code to the GPT-6 family, the fix for each, and what to re-tune.

Model IDs: `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`
Context / output: 1,050,000 tokens (922,000 max input) / 128,000 tokens
Last verified: 2026-12-20
Source: OpenAI model pages, the "Using GPT-6", "Using GPT-6.2", and "Using
GPT-6.3" guides, the changelog, and the deprecations page

## Current variants

| Variant | Model ID | Use case | Price in / cached / out per 1M |
| :------ | :------- | :------- | :----------------------------- |
| GPT-6.3 Astra | `gpt-6.3-astra` | Flagship: complex coding, visual design, research | $8 / $0.40 / $40 |
| GPT-6.2 Sol | `gpt-6.2-sol` | Everyday coding and agents | $2 / $0.10 / $10 |
| GPT-6.1 Terra | `gpt-6.1-terra` | Fast visual reasoning, computer use, writing | $1 / $0.05 / $5 |
| GPT-6 Luna | `gpt-6-luna` | Cheapest, high-volume focused tasks | $0.10 / $0.01 / $0.50 |

Prompts over 272K input tokens bill the whole request at 2x input and cache
rates and 1.5x output. Fast mode is 2x, Batch is 50% off.
Cache writes are billed: 1.25x input for 30-minute retention, 2.5x for 12
hours. GPT-5.5 lists no write price, so re-check cost estimates.

## Earlier GPT-6 models still served

| Model ID | Price in / out | Note |
| :------- | :------------- | :--- |
| `gpt-6.2-astra` | $8 / $40 | Move to 6.3 Astra |
| `gpt-6.1-sol` | $2 / $10 | Move to 6.2 Sol |
| `gpt-6-astra` | $10 / $50 | Move to 6.3 Astra |
| `gpt-6-sol` | $2 / $10 | Move to 6.2 Sol |

## Reasoning effort

Set `reasoning.effort` (Responses) or `reasoning_effort` (Chat Completions).

| Model | `none` | Notes |
| :---- | :----- | :---- |
| 6.3 Astra, 6.2 Astra, 6.2 Sol, 6.1 Sol, 6 Astra | Rejected | Use `low`. `low` to `max`. |
| 6.1 Terra, 6 Sol, 6 Luna | Supported | `none` to `max`, default `medium`. |

`minimal` is not a level: start at `low` and compare. For a new 6.2
integration start at `medium`.

## Required changes

| Area | Change |
| :--- | :----- |
| Tool calling | Use the **Responses API** on 6.x. Chat Completions works without tools. 6 Sol and 6 Luna allow Chat Completions functions only with effort `none`. |
| Sampling | When effort is not `none`, remove `temperature`, `top_p`, `top_logprobs`. Chat Completions: also `logprobs`. Responses: remove `message.output_text.logprobs` from `include`. |
| Prompt caching | From GPT-5.5 or earlier, replace `prompt_cache_retention` with `prompt_cache_options.ttl: "30m"`. |
| Pro mode (to 6.3 Astra) | Remove `reasoning.mode: "pro"`. Not supported. |
| Ultrafast (to 6.3 Astra) | Change `service_tier: "ultrafast"` to `"fast"` or omit. In the Agents API, set it in the same request as the model or the update fails. |
| Flex (6.2 Astra and Sol) | `service_tier: flex` is not supported. Use Standard, Batch, or background completion windows. |

## Silent changes (6.2 and later)

| Change | Action |
| :----- | :----- |
| Editing earlier input drops reasoning items (also some model, user, or org changes) | Keep the prefix unchanged. Quality drops and tokens rise otherwise. |
| Top-level `instructions` is appended after `input` | Move stable instructions to a `developer` message first in `input`, or they stop caching. |
| More concise by default | Revisit "be concise" instructions. |
| May propose a next step and wait | For long tasks, say to assume reasonably and continue. |

## New API features

- Async tool calling (`async: true`), mid-turn steering, and
  `configuration_update` items to change effort without breaking the cache.
- 6.3 Astra: audio input, video understanding tool, persistent reasoning
  (beta, up to 24h per turn; omit reasoning effort).

## Prompt and behavior tuning (optional)

- Remove broad formatting, coding-style, and frontend instructions one at a
  time, comparing on the same tasks.
- For unsupervised runs, name the outcome, how to verify it, and which
  decisions need the user.
- State project conventions and when to add tests.
- Carry-over from GPT-5.5: outcome-first prompts, drop legacy scaffolding.

## Upgrade paths

| From | Apply |
| :--- | :---- |
| Assistants API | Removed 2026-08-26. Port to the Responses and Conversations APIs first. |
| `chat-latest` | Pin a GPT-6 ID. The alias follows ChatGPT's model and moves. |
| `gpt-6.2-astra` | Change the ID. Check pro mode and Ultrafast. |
| Other 6.x | Change the ID, then check effort `none` and tool calling on Chat Completions. |
| GPT-5.x, GPT-4o, o-series | `gpt-5-5.md` steps first (Responses API, effort, structured outputs), then this guide. |

## Replacements for retired and retiring models

OpenAI's named replacement, except the 2026-10-23 rows: OpenAI named GPT-5.6
then, so those map to the matching GPT-6 tier.

| Model | Shutdown | Replacement |
| :---- | :------- | :---------- |
| `gpt-4`, `gpt-4-turbo`, `o1`, `o3-mini` | 2026-10-23 (passed) | `gpt-6.2-sol` |
| `o1-pro` | 2026-10-23 (passed) | `gpt-6.2-sol` with `reasoning.mode: "pro"` |
| `o4-mini` | 2026-10-23 (passed) | `gpt-6.1-terra` |
| `gpt-3.5-turbo`, `gpt-4.1-nano` | 2026-10-23 (passed) | `gpt-6-luna` |
| `gpt-5`, `o3` | 2026-12-11 (passed) | `gpt-6.2-sol` |
| `gpt-5-pro`, `o3-pro` | 2026-12-11 (passed) | `gpt-6.2-sol` with `reasoning.mode: "pro"` |
| `gpt-5-mini` | 2026-12-11 (passed) | `gpt-6.1-terra` |
| `gpt-5-nano` | 2026-12-11 (passed) | `gpt-6-luna` |
| `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` | 2027-01-14 | `gpt-6-luna` |
| `gpt-5.1`, `gpt-5.3-codex` | 2027-04-01 | `gpt-6.2-sol` |
| `gpt-5.4-nano` | 2027-04-01 | `gpt-6-luna` |

## Model ID reference

| Version | Model ID | Status |
| :------ | :------- | :----- |
| GPT-6.3 Astra | `gpt-6.3-astra` | Current |
| GPT-6.2 Sol | `gpt-6.2-sol` | Current |
| GPT-6.1 Terra | `gpt-6.1-terra` | Current |
| GPT-6 Luna | `gpt-6-luna` | Current |
| GPT-6.2 Astra, 6.1 Sol, 6 Astra, 6 Sol | see above | Active |
| GPT-5.5 | `gpt-5.5` | Previous generation (see `gpt-5-5.md`) |
