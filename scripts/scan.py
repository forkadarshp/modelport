#!/usr/bin/env python3
"""List model IDs and request settings that a migration must change.

Usage: python3 scripts/scan.py [path]   (exit 1 when something fails today)
Prints only the matched token, never the line, so secrets are not echoed.
"""

from __future__ import annotations

import os
import re
import sys
from bisect import bisect_left
from collections import Counter
from fnmatch import fnmatch
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "references" / "breaking-changes.md"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", "vendor",
             ".next", "target", ".claude", ".agents", ".codex"}
PRINT_LIMIT = 20
LLM_FILE = re.compile(
    r"anthropic|openai|genai|gemini|claude|gpt-\d|messages\.(?:create|stream)\b|responses\.create\b"
    r"|completions\.create\b|generate_?content|tool_?choice|budget_?tokens",
    re.I,
)
O_SERIES = r"(o[134](?:-mini|-pro)?)(?:-\d{4}-\d\d-\d\d)?"
MODEL = re.compile(
    r"(?<![\w-])(claude-(?:fable|opus|sonnet|haiku|mythos|instant|\d)[\w.\-]*"
    r"|gpt-\d[\w.\-]*|gemini-(?:\d|helium)[\w.\-]*)"
    rf"|[\"'`]{O_SERIES}\\?[\"'`]"
    rf"|(?:(?i:model)\w{{0,40}}\s*[:=]\s*|--model |openai/){O_SERIES}(?![\w.-])"
)
SNAPSHOT = re.compile(r"(-v\d+|-latest|-\d{8}|-\d{4}-\d\d-\d\d|-\d{3,4})$")

RULES = [
    (severity, re.compile(pattern), why)
    for severity, pattern, why in (
        ("CHECK", r"\bbudget(?:_t|T)okens\b", "400 on Claude 4.7+ and 5.x: use effort"),
        ("CHECK", r"(thinking)[^;)}]{0,60}?[\"'](disabled)[\"']", "400 on Opus/Sonnet 5.5, Fable: remove it"),
        ("CHECK", r"(tool_?[cC]hoice)[^;)}]{0,60}?[\"'](any|tool)[\"']", "400 on Opus/Sonnet 5.5, Fable: use auto"),
        ("CHECK", r"computer_2025(?:1124|0124)", "400 on current Claude API: computer_toolset_20260801"),
        ("FIX", r"\bmax_tokens_to_sample\b", "Text Completions removed: use Messages"),
        ("FIX", r"\bbeta\.(?:assistants|threads)\b", "Assistants API removed: use Responses"),
        ("FIX", r"\bpmpt_[A-Za-z0-9]{3,}", "reusable prompts shut down: move into code"),
        ("CHECK", r"\bcached_content\b|\bcachedContents?\b|\bcaches\.create\b", "not on Gemini 4: remove"),
        ("CHECK", r"\bthinking_budget\b|\bthinkingBudget\b", "Gemini: use thinking_level"),
        ("CHECK", r"thinking_?[lL]evel[\"']?\s*[:=]\s*[\"']minimal[\"']", "error on some Gemini models: use low"),
        ("CHECK", r"effort[\"']?\s*[:=]\s*[\"'](?:none|minimal)[\"']", "some GPT-6 models reject it: use low"),
        ("CHECK", r"\breasoning[^;)}]{0,60}?mode[\"']?\s*[:=]\s*[\"']pro[\"']", "not on GPT-6.3 Astra: remove it"),
        ("CHECK", r"service_?[tT]ier[\"']?\s*[:=]\s*[\"']ultrafast[\"']", "not on GPT-6.3 Astra"),
        ("CHECK", r"\bprompt_cache_retention\b", "GPT-6: use prompt_cache_options.ttl"),
        ("CHECK", r"\bspeed[\"']?\s*[:=]\s*[\"']fast[\"']", "errors on Claude Opus 4.8"),
        ("CHECK", r"\b(?:temperature|top_p|top_k|topP|topK|Temperature|TopP|TopK)[\"']?\s*[:=]"
                  r"|\.(?:temperature|topP|topK)\(", "current models may reject it"),
        ("CHECK", r"content\[0\]\.(?:text|input)\b", "first block can be thinking: select by type"),
        ("CHECK", r"\b(?:max_(?:output_|completion_)?tokens|[mM]ax(?:Output|Completion)?Tokens)"
                  r"[\"']?\s*[:=]\s*[1-4]?\d{1,2}\b", "thinking counts toward the cap"),
    )
]


def retired(table: Path = TABLE) -> list[tuple[str, str, str, str | None, list[str]]]:
    """(id pattern, severity, when, paired target, all targets) from the retirement table."""
    text = table.read_text(encoding="utf-8").split("## Retired and retiring models")[1]
    out = []
    for line in text.split("\n## ")[0].splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not line.startswith("| ") or len(cells) != 4:
            continue
        names, when, happens, move = cells
        targets = re.findall(r"`((?:claude|gpt|gemini)-[\w.\-]+)`", move) or ["see models/gpt-6.md"]
        ids = re.findall(r"`([\w.\-*]+)`", names)
        for i, name in enumerate(ids):
            paired = targets[i] if len(ids) == len(targets) else None
            out.append((name, "SOON" if happens == "Deprecated" else "FIX", when, paired, targets))
    return out


def lookup(model: str, rows) -> tuple[str, str] | None:
    names = [model, SNAPSHOT.sub("", model), SNAPSHOT.sub("", SNAPSHOT.sub("", model))]
    for pattern, severity, when, paired, targets in rows:
        if any(fnmatch(n, pattern) for n in names):
            family = re.search(r"opus|sonnet|haiku", model)
            same = [t for t in targets if family and family.group() in t]
            return severity, f"{when.lower()} -> {paired or (same or targets)[0]}"
    return None


def files(root: Path):
    if root.is_file():
        yield root
        return
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(folder) / name
            if not path.is_symlink() and path.is_file():
                yield path


def scan(root: Path) -> tuple[list[tuple[str, str, int, str, str]], set[str], list[str]]:
    rows, found, models, skipped = retired(), [], set(), []
    for path in files(root):
        try:
            data = path.read_bytes() if path.stat().st_size <= 1_000_000 else None
        except OSError:
            data = None
        if data is None:
            skipped.append(str(path))
            continue
        if b"\0" in data:
            continue
        text = data.decode("utf-8", "replace")
        llm = LLM_FILE.search(text)
        if not llm and not MODEL.search(text):
            continue
        name = str(path.relative_to(root)) if path != root else path.name
        hits = []
        for number, line in enumerate(text.split("\n"), 1):
            for match in MODEL.finditer(line):
                model = (match[1] or match[2] or match[3]).rstrip(".-")
                models.add(model)
                hit = lookup(model, rows)
                cloud = line[:match.start()].endswith("anthropic.") or line[match.end():].startswith("@")
                if hit and cloud:
                    hit = ("CHECK", hit[1] + " (Claude API date; your cloud platform sets its own)")
                if hit:
                    hits.append((hit[0], name, number, model, hit[1]))
        if llm:
            hits += settings(name, text)
        found += sorted(hits, key=lambda h: h[2])
    return found, models, skipped


def settings(name: str, text: str) -> list[tuple[str, str, int, str, str]]:
    """Rules run over the whole file because formatters split settings across lines."""
    breaks, hits = [m.start() for m in re.finditer("\n", text)], []
    for severity, pattern, why in RULES:
        last = 0
        for match in pattern.finditer(text):
            number = bisect_left(breaks, match.start()) + 1
            if number == last:
                continue
            last = number
            raw = f"{match[1]}={match[2]}" if "\n" in match[0] else match[0]
            token = re.sub(r"\{?[\"']type[\"']\s*:\s*|type\s*=\s*|[\"']", "", raw).rstrip(" :=")
            hits.append((severity, name, number, " ".join(token.split()), why))
    return hits


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not root.exists():
        sys.exit(f"scan: no such path: {root}")
    found, models, skipped = scan(root)
    width = max((len(f"{f}:{n}") for _, f, n, _, _ in found), default=0)
    seen = Counter()
    for severity, name, number, token, why in found:
        seen[name, severity] += 1
        if seen[name, severity] <= PRINT_LIMIT:
            print(f"{severity:<5}  {f'{name}:{number}':<{width}}  {token[:30]:<30}  {why}")
    for (name, severity), total in seen.items():
        if total > PRINT_LIMIT:
            print(f"{severity:<5}  {name}: {total - PRINT_LIMIT} more not shown, search the file")
    count = {s: sum(f[0] == s for f in found) for s in ("FIX", "SOON", "CHECK")}
    print(f"\n{count['FIX']} to fix, {count['SOON']} retiring, {count['CHECK']} to check")
    print("models: " + (", ".join(sorted(models)) or "none found"))
    if skipped:
        print(f"not read ({len(skipped)}, over 1 MB or unreadable): " + ", ".join(skipped[:5]))
    sys.exit(1 if count["FIX"] else 0)


if __name__ == "__main__":
    main()
