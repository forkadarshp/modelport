# Model Guide Index

Registry of dedicated model guides. Read this first: find the source and
target model, open the guide, then follow its upgrade path.

Status values: **current** (default target), **active** (still served, not the
default target), **legacy** (superseded guide kept for layered upgrades).

## Anthropic

| Model | Model ID | Guide | Status |
| :---- | :------- | :---- | :----- |
| Claude Fable 5.2 | `claude-fable-5-2` | [claude-fable-5-2.md](claude-fable-5-2.md) | current (opt-in only) |
| Claude Opus 5.5 | `claude-opus-5-5` | [claude-opus-5-5.md](claude-opus-5-5.md) | current (default Opus target) |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | [claude-sonnet-5-5.md](claude-sonnet-5-5.md) | current |
| Claude Haiku 5.5 | `claude-haiku-5-5` | [claude-haiku-5-5.md](claude-haiku-5-5.md) | current |
| Claude Fable 5.1 | `claude-fable-5-1` | [claude-fable-5-1.md](claude-fable-5-1.md) | legacy (layer under Fable 5.2) |
| Claude Opus 4.8 | `claude-opus-4-8` | [claude-opus-4-8.md](claude-opus-4-8.md) | legacy (layer under Opus 5.5) |
| Claude Opus 4.6 | `claude-opus-4-6` | [claude-opus-4-6.md](claude-opus-4-6.md) | legacy |
| Claude Sonnet 4.5 | `claude-sonnet-4-5` | [claude-sonnet-4-5.md](claude-sonnet-4-5.md) | legacy |

Claude upgrade paths. Apply each step's code changes in order, then the target
guide. Only the target's model ID goes into the code.

| If you are on | Target | Path |
| :------------ | :----- | :--- |
| Opus 4.6 to 4.8 | `claude-opus-5-5` | `claude-opus-4-8.md`, then `claude-opus-5-5.md` |
| Opus 4.5 or older | `claude-opus-5-5` | `claude-opus-4-6.md`, `claude-opus-4-8.md`, then `claude-opus-5-5.md` |
| Opus 5 | `claude-opus-5-5` | `claude-opus-5-5.md` |
| Sonnet 4.x or older | `claude-sonnet-5-5` | `claude-sonnet-4-5.md`, then `claude-sonnet-5-5.md` |
| Sonnet 5 | `claude-sonnet-5-5` | `claude-sonnet-5-5.md` |
| Haiku 4.5 or older | `claude-haiku-5-5` | `claude-haiku-5-5.md` |
| Fable 5.1 | `claude-fable-5-2` | `claude-fable-5-2.md` |
| Fable 5 | `claude-fable-5-2` | `claude-fable-5-1.md`, then `claude-fable-5-2.md` |

Switching from another provider: the cross-provider section of
`references/provider-checklists.md`, then the target guide's required changes.

Default target when the user says "latest Claude model" and names no tier:
`claude-opus-5-5`.

## OpenAI

| Model | Model ID | Guide | Status |
| :---- | :------- | :---- | :----- |
| GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna | `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna` | [gpt-6.md](gpt-6.md) | current |
| GPT-6.2 Astra, GPT-6.1 Sol, GPT-6 Astra, GPT-6 Sol | `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol` | [gpt-6.md](gpt-6.md) | active |
| GPT-5.5 | `gpt-5.5` | [gpt-5-5.md](gpt-5-5.md) | legacy (layer under GPT-6) |

Default target when the user says "latest GPT model" and names no tier:
`gpt-6.3-astra`. For a route already on a Sol, Terra, or Luna tier, stay in
that tier.

| If you are on | Path |
| :------------ | :--- |
| GPT-6.x | `gpt-6.md` |
| GPT-5.x, GPT-4.x, o-series, GPT-3.5 | `gpt-5-5.md`, then `gpt-6.md` |

## Google

| Model | Model ID | Guide | Status |
| :---- | :------- | :---- | :----- |
| Gemini 4 Carbon, Neon, Helium, Hydrogen | `gemini-4-carbon`, `gemini-4-neon`, `gemini-helium`, `gemini-4-hydrogen` | [gemini-4.md](gemini-4.md) | current |
| Gemini 3.8 Flash | `gemini-3.8-flash` | [gemini-3-8-flash.md](gemini-3-8-flash.md) | active |

Default target when the user says "latest Gemini model" and names no tier:
`gemini-helium`. Use `gemini-4-carbon` when they ask for the strongest.

| If you are on | Path |
| :------------ | :--- |
| Gemini 4 | `gemini-4.md` |
| Gemini 3.x or older | `gemini-3-8-flash.md` checklist, then `gemini-4.md` |

## Not covered

No dedicated guide: other providers, open-weight models, older Gemini
releases. Use `../provider-checklists.md`, then research (see "Freshness"
below).

## Freshness

Every current guide carries a `Last verified:` date and a `Source:` line. Model facts
(IDs, prices, defaults, deprecations) change faster than guides do.

- Guide verified within 30 days of today: trust it, still smoke test.
- Older than 30 days, or the target model is missing from this index: fetch
  the provider's official migration page before editing. Record the page and
  date in the migration report.
- Facts from secondary sources are marked as such in the guide. Confirm them
  on the provider page before quoting prices or dates to the user.
- Maintainers working in this repo update `Last verified:` and this index
  after a refresh. During a user migration, never edit skill files.

All three vendors serve docs as markdown, which is cheaper to read than the
HTML page: append `.md` to Anthropic and OpenAI doc URLs, `.md.txt` to Google
ones.

Official sources:

- Anthropic: [models overview](https://platform.claude.com/docs/en/about-claude/models/overview)
  and [model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- OpenAI: [latest model guide](https://developers.openai.com/api/docs/guides/latest-model),
  the [models page](https://developers.openai.com/api/docs/models), and
  [deprecations](https://developers.openai.com/api/docs/deprecations)
- Google: [Gemini models](https://ai.google.dev/gemini-api/docs/models) and the
  [Gemini API changelog](https://ai.google.dev/gemini-api/docs/changelog), and
  [deprecations](https://ai.google.dev/gemini-api/docs/deprecations)
