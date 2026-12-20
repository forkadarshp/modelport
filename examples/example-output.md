# Example Migration Report

Illustrative. Paths, results, and numbers are made up to show the format.

## Result

`unverified`: `claude-sonnet-4-5` to `claude-sonnet-5-5`, 3 files. Tests pass;
no live request yet.

## Fixed

| Where | Change | Why |
| :---- | :----- | :-- |
| `agent.py:8` | model ID to `claude-sonnet-5-5` | source retired, requests fail today |
| `agent.py:9` | `max_tokens` 50 to 4096 | thinking counts toward the cap |
| `agent.py:10` | removed `temperature` | 400 on the target |
| `agent.py:11` | removed `budget_tokens`, set effort `low` | 400 on the target |
| `agent.py:12` | `tool_choice` to `auto`, `strict: true` on the tool | 400 on the target |
| `agent.py:15` | read blocks by `type` | first block can be thinking |

## Optional

- `system.md`: drop the "think step by step" line; the model already does.

## Proof

- `pytest tests/test_agent.py`: 12 passed
- `python3 scan.py .`: 0 to fix

## Needs you

- Approve one live request (`claude-sonnet-5-5`, under $0.01).
- Re-check cost per ticket after a day: thinking adds output tokens.

## Rollback

Restore `agent.py`, then set a model that is still active: the source ID is
retired and cannot be the fallback.
