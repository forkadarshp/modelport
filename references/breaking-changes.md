# LLM upgrade errors and fixes: Claude 5.x, GPT-6, Gemini 4

Symptom to cause to fix, across providers. Use it when a model swap starts
returning errors or behaving differently. Each row points at the guide that
has the full migration. Facts verified 2026-12-20 against provider docs (see
each guide's `Source:` line). Exact error text is quoted where the provider
documents it. Where it is not documented here, the symptom is described
instead of guessing a string.

## Request errors (HTTP 400)

| You send | Fails on | Error or symptom | Fix |
| :------- | :------- | :--------------- | :-- |
| `thinking: {type: "disabled"}` | Claude Opus 5.5, Fable | `"thinking.type.disabled" is not supported for this model. Use "thinking.type.adaptive" and "output_config.effort" to control thinking behavior.` | Omit `thinking`. Set `output_config.effort` to `low` for speed. |
| `thinking: {type: "disabled"}` | Claude Sonnet 5.5 | `"thinking.type.disabled" is not supported for this model. Use "thinking.type.between_tools" for the lowest thinking setting, or ...` | Try adaptive + `effort: "low"`. Else `{type: "between_tools"}` at effort `high` or below. |
| `thinking: {type: "enabled", budget_tokens: N}` | Claude Opus 4.7 and later, Sonnet 5 and later, Haiku 5.5, Fable | 400 | `{type: "adaptive"}` + `output_config.effort`. |
| `thinking: {type: "disabled"}` with effort `xhigh` or `max` | Claude Opus 5, Haiku 5.5 | `output_config.effort 'xhigh' is not supported when thinking is disabled on this model. Use effort 'high' or below, or enable thinking.` | Lower effort or enable thinking. |
| `thinking: {type: "between_tools"}` | Any model except Claude Sonnet 5.5 | `"thinking.type.between_tools" is not supported for this model.` | Drop the field when re-sending to another model. |
| `tool_choice: {type: "any"}` or `{type: "tool", ...}` | Claude Opus 5.5, Sonnet 5.5, Fable 5.1 and 5.2 | `tool_choice: type "tool" and "any" are not supported for this model.` | `auto` + `strict: true` + prompt instruction, or `output_config.format` for JSON. Check a call happened. |
| `computer_20251124` tool | Claude Opus 5.5, Sonnet 5.5 on Claude API and Google Cloud | `'claude-opus-5-5' does not support tool types: computer_20251124.` | `{"type": "computer_toolset_20260801"}`. Amazon Bedrock still accepts the old tool. |
| `computer_20251124` tool | Claude Fable 5.2, everywhere except Amazon Bedrock | 400 | `computer_toolset_20260801`. |
| `computer_20250124` tool | Claude Haiku 5.5 on Claude API and Google Cloud | 400 | `computer_toolset_20260801`. |
| `temperature`, `top_p`, `top_k` (non-default) | Claude Opus 4.7 and later, Sonnet 5 and later, Haiku 5.5, Fable | 400 | Omit them. |
| `temperature`, `top_p`, `top_k` (any value) | **Every** Claude model on API version `2026-10-21` (default in Python SDK 2.0.0, TypeScript SDK 1.0.0, and the other new majors) | 400 | Omit them. To keep a non-default value on an older model, stay on `2023-06-01`. |
| `document` block in an `assistant` message | API version `2026-10-21` | 400 | Send documents in `user` messages. |
| `citations` on a `text` block in a `user` message | API version `2026-10-21` | 400 | Remove them. |
| Assistant prefill (last message is `assistant`) | Claude Opus 4.6 and later, Sonnet 4.6 and later, Haiku 5.5, Fable | 400 | End with a user turn. Use `output_config.format` or a prompt instruction. |
| Replayed thinking block after editing `system`, `tools`, or earlier messages | Claude Fable 5.2, Mythos 5.2 and 5.1 (always); Fable 5.1, Opus 5.5, Sonnet 5.5, Haiku 5.5 (may or may not error) | `The block is bound to a different conversation` | Keep history append-only. See `claude-fable-5-2.md`. |
| `speed: "fast"` | Claude Opus 4.8 | Error since 2026-11-30 | Remove `speed`, or move to Claude Opus 5.5. |
| Advisor other than a 5.2 model | Claude Fable 5.2 executor | 400 | Set the advisor to `claude-fable-5-2`. |
| `fallbacks` on Haiku 5.5 | Claude Haiku 5.5 | A model list returns 400. `"default"` leaves a decline declined. | Handle the refusal in the client. |
| `thinking_budget` and `thinking_level` together | Gemini 3.x | 400 | Send only `thinking_level`. |
| `thinking_level: "minimal"` | Gemini 3.8 Flash, Gemini 4 Neon and Hydrogen | Error | Use `low`. |
| `cached_content`, `caches.create` | Gemini 4 | Unsupported | Remove. Implicit caching is automatic. |
| Out-of-range `temperature`, `top_p`, `top_k` | Gemini 3.5 Flash and later, all Gemini 4 | 400 | Remove them. In-range values are silently ignored. |
| Request ending with a `model` turn (prefill) | Gemini 3.6 Flash and later | 400 | Use `system_instruction` or structured outputs. |
| `reasoning.effort: "none"` or `"minimal"` | GPT-6 Astra, 6.1 Sol, 6.2 Astra, 6.2 Sol, 6.3 Astra | Rejected | Use `low`. |
| `reasoning.mode: "pro"` or `service_tier: "ultrafast"` | GPT-6.3 Astra | Unsupported | Remove `mode`; use `fast` or omit the tier. |
| `temperature`, `top_p`, `top_logprobs`, `logprobs` with reasoning on | GPT-6 family | Unsupported | Remove them. |
| Tool calling on Chat Completions | GPT-6.x (6 Sol and Luna only with effort `none`) | Unsupported | Use the Responses API. |

## Silent changes (no error, output differs)

| Change | Models | Effect | Fix |
| :----- | :----- | :----- | :-- |
| Thinking on by default | Claude Opus 5, Sonnet 5, Haiku 5.5 | `max_tokens` shared with thinking. Replies truncate. `content[0]` may be a `thinking` block. | Raise `max_tokens` (64K for long agent turns). Read blocks by `type`. |
| Default effort `medium` | Claude Opus 5.5, Haiku 5.5 | Less thinking than the old `high` default. | Set `effort` explicitly. Re-run the sweep. |
| `thinking.display` default `"omitted"` | Claude Opus 4.7 and later, Sonnet 5 and later, Fable | Thinking text is empty. UI shows a long pause. | `display: "summarized"`. |
| Progress notes moved into `thinking` blocks | Claude Opus 5.5, Sonnet 5.5, Fable 5.1 and 5.2 | UI goes quiet between tool calls. | `display: "updates"` (beta) and render non-empty `thinking` blocks. |
| New tokenizer, about 30% more tokens | Claude Sonnet 5 and later (vs 4.6), Haiku 5.5 (vs 4.5) | Cost and context budgets shift. | Recount with `count_tokens`. |
| Classifier refusals (HTTP 200, `stop_reason: "refusal"`) | Claude Fable, Opus 5 and 5.5, Sonnet 5.5, Haiku 5.5 | Code reading `content[0]` breaks. | Branch on `stop_reason`. Add a fallback where supported. |
| More literal instruction following | Claude Opus 4.7 and later | Vague prompts behave differently. | State format, verbosity, and scope. |
| More tool-call iteration, smaller reasoning steps | Gemini 3.8 Flash | More tokens on long tasks. | Lower `thinking_level`. |
| Proposes a next step and waits | GPT-6 Astra and later | Stalls on autonomous work. | Prompt for action. See `gpt-6.md`. |
| Prefix edits drop reasoning | GPT-6.2 and later | Lower quality, more tokens, no error. | Keep earlier input unchanged. |
| `instructions` appended after `input` | GPT-6.2 and later | Stable instructions stop caching. | Move them to a leading `developer` message. |
| Default level `high`, one shared 1M window | Gemini 4 Neon, Helium, Hydrogen | Cost and latency shift. | Set `thinking_level` explicitly. |
| Video `AUTO` and image-only PDF defaults | Gemini Helium | Different sampling, no extracted PDF text. | Set `media_processing` and `content_layers`. |
| Cache writes billed | GPT-6.x; all Gemini 4 from 2027-01-12 | Writes cost 1.25x input or more. | Re-check cost estimates. |
| Automatic rerouting | `gemini-2.5-pro`, `gemini-2.5-flash`, `gemini-3.5-flash`, `gemini-3.7-flash`, `gemini-4-argon` | Another model answers under the old ID. | Update the model string. |

## Claude SDK major versions

A major SDK upgrade moves to API version `2026-10-21` (rows above) and can
break more than model parameters:

- API keys are sent as `Authorization: Bearer`. A proxy or gateway that reads
  `X-Api-Key` stops seeing them.
- Text Completions is removed (TypeScript, Go, Java, Ruby SDKs and the CLI).
- Tool-runner client-side compaction is removed (TypeScript, Ruby).

## Retired and retiring models

A request to a retired model fails or is rerouted. Check this before anything
else. The table lists the main text and reasoning models. For audio, realtime,
image, video, and embedding models, read the provider's deprecations page.

| Model | When | What happens | Move to |
| :---- | :--- | :----------- | :------ |
| `claude-sonnet-4-5` | Retired 2026-11-30 | Error | `claude-sonnet-5-5` |
| `claude-3-*`, `claude-2*`, `claude-instant-*` | Retired | Error | `claude-sonnet-5-5`, `claude-haiku-5-5` |
| `claude-opus-4-1`, `claude-opus-4-20250514`, `claude-sonnet-4-20250514` | Retired | Error | `claude-opus-5-5`, `claude-sonnet-5-5` |
| `claude-opus-4-5` | Retires 2027-01-22 | Deprecated | `claude-opus-5-5` |
| `gpt-4`, `gpt-4-turbo`, `gpt-3.5-turbo`, `gpt-4.1-nano`, `o1`, `o1-pro`, `o3-mini`, `o4-mini` | Shut down 2026-10-23 | Error | See `models/gpt-6.md` |
| OpenAI Assistants API | Removed 2026-08-26 | Error | Responses and Conversations APIs |
| OpenAI `/v1/prompts` reusable prompts, Agent Builder, Evals platform | Shut down 2026-11-30 | Error | Move prompts into code; Agents SDK; your own eval runner |
| `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `o3`, `o3-pro`, `gpt-5-pro` | Shut down 2026-12-11 | Error | See `models/gpt-6.md` |
| `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` | Shuts down 2027-01-14 | Deprecated | `gpt-6-luna` |
| `gpt-5.1`, `gpt-5.3-codex`, `gpt-5.4-nano` | Shuts down 2027-04-01 | Deprecated | See `models/gpt-6.md` |
| `gemini-2.5-pro` | Since 2026-12-01 | Routed to `gemini-3.8-flash` | `gemini-helium` or `gemini-4-neon` |
| `gemini-2.5-flash` | Since 2026-12-01 | Routed to `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` |
| `gemini-2.0-flash`, `gemini-2.0-flash-lite` | Shut down 2026-06-01 | Error | `gemini-helium`, `gemini-3.5-flash-lite` |
| `gemini-3-pro-preview` | Shut down 2026-03-09 | Error | `gemini-4-neon` |

Dates are for each provider's own API. Cloud platforms set their own.

## Where to go next

- Model-specific steps: `models/INDEX.md`.
- Rollout and rollback: `migration-playbook.md`, `migration-patterns.md`.
- Proving it worked: `validation-proof.md`, `benchmarking.md`.
