# <picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" alt="ModelPort: swaps retired Claude, GPT and Gemini model IDs for current ones" width="840"></picture>

[![CI](https://github.com/forkadarshp/modelport/actions/workflows/ci.yml/badge.svg)](https://github.com/forkadarshp/modelport/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-59636e)](LICENSE)
[![skills.sh](https://skills.sh/b/forkadarshp/modelport)](https://skills.sh/forkadarshp/modelport)

**Move your app to a new LLM without breaking it.**
An LLM model migration agent skill for Claude Code, Codex, and Cursor.

![ModelPort scanning a demo app, fixing it, and reporting it unverified until a live request](assets/demo.gif)

<sub>Scanner output is real, from [`examples/demo-app`](examples/demo-app). The edits and report are an example.</sub>

## Install

```bash
npx skills add forkadarshp/modelport
```

Then tell your agent: `migrate this repo to claude-opus-5-5`

## Seen one of these?

```text
"thinking.type.disabled" is not supported for this model.
tool_choice: type "tool" and "any" are not supported for this model.
'claude-opus-5-5' does not support tool types: computer_20251124.
temperature / top_p rejected after moving to GPT-6
thinking_budget and thinking_level in one request → 400
claude-sonnet-4-5, gpt-5, o3: retired, now errors
replies cut off: thinking now counts toward max_tokens
```

[Every error and its fix](references/breaking-changes.md)

## How it works

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg"><img src="assets/flow-light.svg" alt="Scan, decide, fix, prove, report" width="840"></picture>

Asks before paid calls. Never commits or deploys unasked. Without a live
request it reports **unverified**.

## Scan without an agent

No API key, no tokens. Lists retired models and breaking settings.

```bash
git clone https://github.com/forkadarshp/modelport
python3 modelport/scripts/scan.py path/to/your/repo
```

## Supported models

| Provider | Dedicated guides |
| :------- | :--------------- |
| Anthropic | Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 |
| OpenAI | GPT-6.3 Astra, 6.2 Sol, 6.1 Terra, 6 Luna |
| Google | Gemini 4 Carbon, Neon, Helium, Hydrogen, 3.8 Flash |

[Upgrade paths](references/models/INDEX.md), older models included. Other
targets: [field map](references/provider-checklists.md) plus their docs.

## More

[Prompts](examples/example-prompts.md) ·
[Example report](examples/example-output.md) ·
[Old-vs-new benchmark](harness/README.md) ·
[Contributing](CONTRIBUTING.md) ·
[Security](SECURITY.md) ·
[MIT](LICENSE)

<details markdown="1">
<summary>Other ways to install</summary>

Claude Code plugin:

```text
/plugin install modelport --marketplace forkadarshp/modelport
```

Local copy (Codex example):

```bash
git clone https://github.com/forkadarshp/modelport.git
ln -s "$(pwd)/modelport" ~/.codex/skills/modelport-skill
```

Without skills support, paste the
[starter prompt](templates/migration-starter-prompt.md).

</details>

<details markdown="1">
<summary>FAQ</summary>

### How do I fix "thinking.type.disabled is not supported for this model"?

Remove `thinking` and set `output_config.effort` to `low`. On Sonnet 5.5, use
`{type: "between_tools"}` if a route must stay thinking-off.

### How do I fix "tool_choice any is not supported"?

Use `tool_choice: {type: "auto"}`, `strict: true` on the tool, and ask for the
call in the prompt. If you only wanted JSON, use structured outputs.

### Why are replies cut off after upgrading Claude?

Thinking counts toward `max_tokens`. Raise it or lower `effort`, and read
content blocks by `type`.

### Why is `temperature` not supported on GPT-6?

GPT-6 rejects `temperature`, `top_p`, and `logprobs` while reasoning is on.
Remove them.

### Does Gemini 4 return a 400 for `thinking_budget`?

Not alone: it warns. With `thinking_level` in the same request it returns 400.

### How do I migrate to Claude Opus 5.5?

Ask your agent: `migrate this repo to claude-opus-5-5`. Older Opus versions
layer through the [Opus 4.8 guide](references/models/claude-opus-4-8.md).

### Is my model retired?

See [retired and retiring models](references/breaking-changes.md#retired-and-retiring-models),
or run the scanner.

</details>
