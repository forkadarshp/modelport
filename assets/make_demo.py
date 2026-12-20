#!/usr/bin/env python3
"""Render the README art: demo.gif from real scanner output, plus the hero and flow SVGs.

Usage: python3 assets/make_demo.py   (needs rsvg-convert, ImageMagick, DINish and Commit Mono)
"""

import difflib
import html
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "examples" / "demo-app"
SANS, MONO = "DINish", "CommitMono"
THEMES = {"light": ("#ffffff", "#1f2328", "#59636e", "#cf222e", "#1a7f37", "#d1d9e0"),
          "dark": ("#0d1117", "#e6edf3", "#9198a1", "#ff7b72", "#3fb950", "#3d444d")}
PAPER, WHITE, MUTED, RED, GREEN, _ = THEMES["dark"]
AMBER = "#d29922"
MOVES = [("claude-sonnet-4-5", "claude-sonnet-5-5"), ("gpt-5", "gpt-6.2-sol"),
         ("gemini-2.5-flash", "gemini-3.5-flash-lite")]
STEPS = [("Scan", "every model ID", "and risky setting"), ("Decide", "scope, target,", "rollout"),
         ("Fix", "breakage first,", "tuning listed"), ("Prove", "tests + one", "live request"),
         ("Report", "no proof?", "says unverified")]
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


def label(x: int, y: int, size: int, color: str, content: str, face: str = SANS, weight: int = 400) -> str:
    return (f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" xml:space="preserve">{html.escape(content)}</text>')


def canvas(width: int, height: int, paper: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
            f'<rect width="{width}" height="{height}" fill="{paper}"/>{body}</svg>')


def terminal(lines) -> str:
    body = "".join(label(24, 70 + 22 * i, 14, color, line, MONO) for i, (line, color) in enumerate(lines))
    note = label(24, 30, 13, MUTED, "example run on examples/demo-app", MONO)
    return canvas(920, 460, PAPER, note + body)


def hero(paper: str, ink: str, muted: str, old: str, new: str, rule: str) -> str:
    body = label(0, 92, 96, ink, "ModelPort", weight=700)
    for row, (was, now) in enumerate(MOVES):
        y = 160 + 42 * row
        body += label(0, y, 26, old, f"- {was}", MONO) + label(340, y, 26, new, f"+ {now}", MONO)
    return canvas(840, 260, paper, body)


def flow(paper: str, ink: str, muted: str, old: str, new: str, rule: str) -> str:
    body = f'<path d="M7 14H679" stroke="{rule}" stroke-width="2"/>'
    for i, (name, first, second) in enumerate(STEPS):
        x = 168 * i
        body += (f'<circle cx="{x + 7}" cy="14" r="7" fill="{ink}"/>' + label(x, 64, 28, ink, name, weight=700)
                 + label(x, 98, 20, muted, first) + label(x, 124, 20, muted, second))
    return canvas(840, 136, paper, body)


def render(source: str, out: Path, kind: str) -> None:
    subprocess.run(["rsvg-convert", "-f", kind, "-o", str(out)], input=source, text=True, check=True,
                   env={**os.environ, "PANGOCAIRO_BACKEND": "fontconfig"})


def require_fonts() -> None:
    """A missing face would silently fall back and overwrite the committed art."""
    have = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, check=True).stdout
    missing = [face for face in (SANS, MONO) if face not in have]
    if missing:
        sys.exit(f"install {', '.join(missing)} first (see docs/PUBLISHING.md)")


def main() -> None:
    require_fonts()
    for theme, colors in THEMES.items():
        for name, draw in (("hero", hero), ("flow", flow)):
            render(draw(*colors), ROOT / "assets" / f"{name}-{theme}.svg", "svg")
    with tempfile.TemporaryDirectory() as tmp:
        folder, args = Path(tmp), []
        for i, (lines, delay) in enumerate(screens(fixed_app(folder))):
            png = folder / f"{i}.png"
            render(terminal(lines), png, "png")
            args += ["-delay", str(delay), str(png)]
        subprocess.run(["magick", *args, "-loop", "0", "-layers", "OptimizePlus",
                        str(ROOT / "assets" / "demo.gif")], check=True)
        for keep in sys.argv[1:]:
            shutil.copy(folder / f"{keep}.png", f"{tempfile.gettempdir()}/demo-frame-{keep}.png")


if __name__ == "__main__":
    main()
