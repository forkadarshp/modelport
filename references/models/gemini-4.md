# Migrating to Gemini 4 (Carbon, Neon, Helium, Hydrogen): changes and fixes

What changes when you move code from Gemini 3.x or older to Gemini 4, the fix for each, and what to re-tune.

Model IDs: `gemini-4-carbon`, `gemini-4-neon`, `gemini-helium`, `gemini-4-hydrogen`
Context: 1,048,576 tokens shared by input, thinking, and output
Last verified: 2026-12-20
Source: Google "What's new" pages for Carbon, Neon, Hydrogen, and Helium, the
"Latest Gemini models" page, the pricing page, and the deprecations page

Note the Helium ID has no `4`: `gemini-helium`.

## Variants

| Model | Model ID | Price in / out per 1M | Thinking levels (default) | Use |
| :---- | :------- | :-------------------- | :------------------------ | :-- |
| Carbon | `gemini-4-carbon` | $4 / $20, paid tier only | `low`, `medium`, `high` (`medium`) | Hardest architecture, debugging, science, security |
| Neon | `gemini-4-neon` | $3 / $15, paid tier only | `low`, `medium`, `high`, `xhigh` (`high`) | Complex engineering and knowledge work, faster |
| Helium | `gemini-helium` | $1.50 / $7.50 | `minimal`, `low`, `medium`, `high`, `xhigh` (`high`) | High volume, subagents, everyday coding |
| Hydrogen | `gemini-4-hydrogen` | $1.50 / $7.50 | `low`, `medium`, `high`, `xhigh` (`high`) | Superseded by Helium |

Implicit cache reads are 95% off. From 2027-01-12, cache writes on all Gemini
4 models cost 1.25x the input rate.

`gemini-4-argon` is deprecated. Since 2026-12-15 existing projects are routed to
`gemini-4-carbon` at Carbon rates, and new projects cannot call it.

Coming from Gemini 3.8 Flash, default to `gemini-helium`. It costs twice the
3.8 Flash introductory rate ($0.75 / $3.75) and matches its rate from
2027-01-01.

## Required changes

| Area | Change |
| :--- | :----- |
| Explicit context caching | `cachedContents`, `caches.create`, and `cached_content` are not supported. Remove them. Implicit caching runs on prompts of 4,096 tokens or more. |
| `thinking_level` | `minimal` is Helium only; Neon and Hydrogen return an error. Carbon lists `low`, `medium`, `high`: map `minimal` to `low` and `xhigh` to `high`. |
| `thinking_budget` | Replace with `thinking_level`. The budget still maps to the nearest level but returns a warning. Sending both returns 400. |
| Sampling parameters | Remove `temperature`, `top_p`, `top_k`, `candidate_count`. In-range values are silently ignored; out-of-range values return 400. |
| Output caps | Remove low `max_output_tokens` values. Single-request cap is 65,536 (Carbon non-streaming: 32,768). |
| Client timeouts | Set HTTP timeouts to at least 20 minutes. |
| Tool calls | Declare tools natively or use structured output. Prompting for raw JSON tool calls with no declared tools can return `MALFORMED_FUNCTION_CALL`. |
| Thought signatures | Return prior model turns and signatures unchanged. Do not copy a signature across parallel `functionCall` parts. |

## Silent changes

| Change | Action |
| :----- | :----- |
| Default level differs (`medium` on Carbon, `high` on the rest) | Set `thinking_level` explicitly and re-run evals. |
| One shared context window | Budget input, thinking, and output together. |
| Thinking and grounding instructions are billed | Re-check cost estimates. |
| Helium: omitted `media_processing` on video means `AUTO` | Set `STATIC` for fixed sampling. `video_metadata` with explicit `AUTO` returns 400. |
| Helium: PDFs send page images only by default | Set `content_layers: ["PAGE_IMAGE", "PAGE_TEXT"]` to keep extracted text (billed). |

## Long output

Above 65,536 tokens use `google-genai>=2.30.1` or `@google/genai>=2.29.1`,
where `automatic_continuation` is on by default, or add a `continuation_token`
loop.

## Upgrade paths

| From | Apply |
| :--- | :---- |
| Gemini 4 Argon | Change the model ID. Carbon thinks longer: keep `medium`, raise caps to at least 32,768. |
| Another Gemini 4 model | Change the model ID. Re-check the default level and whether `minimal` is sent. |
| Gemini 3.x | `gemini-3-8-flash.md` checklist, then this guide. |
| Gemini 2.5 | Same as 3.x. See the retirement table in `../breaking-changes.md`. |
| Another provider | Follow `provider-checklists.md` (cross-provider section), then this guide. |

## Validation notes

- Smoke test each target model and level you route to.
- Grep for `cached_content`, `caches.create`, `thinking_budget`, `temperature`.
- Test a multi-turn function-calling loop with thought signatures returned.

## Model ID reference

| Version | Model ID | Status |
| :------ | :------- | :----- |
| Gemini 4 Carbon | `gemini-4-carbon` | Current |
| Gemini 4 Neon | `gemini-4-neon` | Current |
| Gemini Helium | `gemini-helium` | Current |
| Gemini 4 Hydrogen | `gemini-4-hydrogen` | Active, superseded by Helium |
| Gemini 4 Argon | `gemini-4-argon` | Deprecated, routes to Carbon |
