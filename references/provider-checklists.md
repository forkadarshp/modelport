# Switching Providers

Read the target model's guide for IDs, limits, and breaking changes. This page
covers what moves between providers.

## Field map

| Concept | Anthropic Messages | OpenAI Responses | Gemini `generateContent` |
| :------ | :----------------- | :--------------- | :----------------------- |
| System prompt | `system` | `instructions` or `developer` message | `system_instruction` |
| Output cap | `max_tokens` (required) | `max_output_tokens` | `max_output_tokens` |
| Reasoning depth | `output_config.effort` | `reasoning.effort` | `thinking_level` |
| Tool declaration | `tools[].input_schema` | `tools[].parameters` | `function_declarations` |
| Model asks for a tool | `tool_use` block | `function_call` item | `functionCall` part |
| You return the result | `tool_result` block, `tool_use_id` | `function_call_output` item, `call_id` | `functionResponse` part |
| JSON schema output | `output_config.format` | `text.format` | `response_json_schema` |
| Why it stopped | `stop_reason` | `status`, `incomplete_details` | `finishReason` |

Token usage fields differ too: read the SDK's `usage` object, and add thinking
tokens to cost.

## Order of work

1. Put one adapter between callers and the SDK. Callers keep one shape in and
   out.
2. Keep the output contract fixed. Change prompts only after it passes.
3. Re-declare tools and re-check every argument type and required field.
4. Return each tool result with the ID from its own call, including parallel
   calls.
5. Recount tokens with the target's tokenizer. Reset caps and cost budgets.
6. Re-do prompt caching: rules and minimum sizes differ.
7. Handle refusals and safety blocks: each provider reports them differently.

## Self-hosted or open-weight targets

- Check context window, chat template, stop sequences, and tokenizer.
- Test tool calling through the serving layer, not the model card.
- Re-tune prompts that relied on vendor-specific behavior.
- Measure latency and throughput under real load.
- For every provider check the deprecations page: [Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations),
  [OpenAI](https://developers.openai.com/api/docs/deprecations),
  [Google](https://ai.google.dev/gemini-api/docs/deprecations).
