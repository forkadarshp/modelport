#!/usr/bin/env python3
"""Render assets/demo.gif from real scanner output on examples/demo-app, before and after a fix.

Usage: python3 assets/make_demo.py   (needs rsvg-convert and ImageMagick)
"""

import difflib
import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "examples" / "demo-app"
WHITE, MUTED, RED, GREEN, AMBER = "#fafafa", "#a1a1aa", "#f43f5e", "#10b981", "#f59e0b"
PROMPT = "❯ migrate this app to the latest models"
FIXES = [
    ("agent.py", 'model="claude-sonnet-4-5"', 'model="claude-sonnet-5-5"'),
    ("agent.py", "max_tokens=50,\n        temperature=0.2,\n        tools=[LABEL],",
     'max_tokens=4096,\n        output_config={"effort": "low"},\n        tools=[{**LABEL, "strict": True}],'),
    ("agent.py", '{"type": "any"}', '{"type": "auto"}'),
    ("agent.py", 'reply.content[0].input["category"]',
     'next(b.input["category"] for b in reply.content if b.type == "tool_use")'),
    ("agent.py", '{"type": "enabled", "budget_tokens": 2048}', '{"type": "adaptive"}'),
    ("summarize.ts", "openai.beta.threads.create()", "openai.conversations.create()"),
    ("summarize.ts", '"gpt-5"', '"gpt-6.2-sol"'),
    ("summarize.ts", '"gpt-4o-mini"', '"gpt-6-luna"'),
    ("config.yaml", "gemini-2.5-flash", "gemini-3.5-flash-lite"),
    ("config.yaml", "thinking_budget: 2048", "thinking_level: low"),
]


def scan(path: Path) -> list[str]:
    run = subprocess.run([sys.executable, str(ROOT / "scripts" / "scan.py"), str(path)],
                         capture_output=True, text=True)
    return run.stdout.strip().splitlines()


def fixed_app(folder: Path) -> Path:
    app = Path(shutil.copytree(DEMO, folder / "app"))
    for name, old, new in FIXES:
        text = (app / name).read_text()
        if old not in text:
            sys.exit(f"demo app changed: {old!r} is not in {name}")
        (app / name).write_text(text.replace(old, new))
    return app


def screens(app: Path):
    """(lines, centiseconds) pairs; the full scan leads because thumbnails show frame one."""
    head = [(PROMPT, WHITE), ("", WHITE), ("● Scan", GREEN)]
    *hits, _, total, _ = scan(DEMO)
    color = {"FIX": RED, "SOON": AMBER, "CHECK": MUTED}
    rows = [(line, color[line.split()[0]]) for line in hits]
    full = head + rows + [("", WHITE), (total, WHITE)]
    yield full, 180
    for end in (2, 16, 28, len(PROMPT)):
        yield [(PROMPT[:end] + "▋", WHITE)], 20
    yield head, 60
    yield head + rows[:6], 80
    yield head + rows, 80
    yield full, 300

    diff = difflib.unified_diff((DEMO / "agent.py").read_text().splitlines(),
                                (app / "agent.py").read_text().splitlines(), n=0, lineterm="")
    changed = [(f"  {line[0]} {line[1:].strip()}", RED if line[0] == "-" else GREEN)
               for line in list(diff)[2:] if line[0] in "+-"]
    yield [("● Fix   agent.py", GREEN), ("", WHITE)] + changed, 400

    after = [("● Re-scan", GREEN), (scan(app)[-2], WHITE)]
    yield after, 120
    yield after + [("", WHITE), ("● Report: unverified", AMBER),
                   ("  No live request yet. Approve one per route?", WHITE),
                   ("  Rollback: restore 3 files (old Claude ID is retired).", MUTED)], 500


def svg(lines) -> str:
    text = "".join(
        f'<text x="24" y="{70 + 22 * i}" fill="{color}" xml:space="preserve">{html.escape(line)}</text>'
        for i, (line, color) in enumerate(lines))
    dots = "".join(f'<circle cx="{24 + 20 * i}" cy="20" r="6" fill="{c}"/>'
                   for i, c in enumerate((RED, AMBER, GREEN)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="920" height="460" '
            'font-family="Menlo, DejaVu Sans Mono, monospace" font-size="14">'
            f'<rect width="920" height="460" fill="#09090b"/>{dots}'
            f'<text x="896" y="25" fill="{MUTED}" text-anchor="end">example run on examples/demo-app</text>'
            f"{text}</svg>")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder, args = Path(tmp), []
        for i, (lines, delay) in enumerate(screens(fixed_app(folder))):
            (folder / f"{i}.svg").write_text(svg(lines))
            png = str(folder / f"{i}.png")
            subprocess.run(["rsvg-convert", str(folder / f"{i}.svg"), "-o", png], check=True)
            args += ["-delay", str(delay), png]
        subprocess.run(["magick", *args, "-loop", "0", "-layers", "OptimizePlus",
                        str(ROOT / "assets" / "demo.gif")], check=True)
        for keep in sys.argv[1:]:
            shutil.copy(folder / f"{keep}.png", f"{tempfile.gettempdir()}/demo-frame-{keep}.png")


if __name__ == "__main__":
    main()
