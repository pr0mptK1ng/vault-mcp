"""Render docs/demo.gif from real calls to the vault-mcp core.

Every line in the GIF is produced by running the code in src/vault_mcp/vault.py
against a temporary vault. Nothing is typed by hand.

Usage:
    python scripts/make_demo.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from vault_mcp.vault import Vault, VaultError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "demo.gif"
WIDTH, HEIGHT = 920, 460
LINE_HEIGHT = 22
BG, FG, PROMPT, OK, ERR = "#0d1117", "#c9d1d9", "#7ee787", "#79c0ff", "#ff7b72"


def _seed(folder: Path) -> None:
    (folder / "ideas.md").write_text("# Ideas\nBuild an MCP server for notes\n", encoding="utf-8")
    (folder / "work").mkdir()
    (folder / "work" / "todo.md").write_text("- Review PR\n- Write MCP docs\n", encoding="utf-8")


def run_session(vault: Vault) -> list[tuple[str, str]]:
    """Return (kind, text) pairs: kind is 'cmd', 'out' or 'err'."""
    lines: list[tuple[str, str]] = []

    def step(label: str, action) -> None:
        lines.append(("cmd", label))
        try:
            result = action()
            lines.append(("out", str(result)))
        except VaultError as error:
            lines.append(("err", f"error: {error}"))

    step("list_notes()", vault.list_notes)
    step("search_notes('mcp')", lambda: [f"{h.path}:{h.line_number}  {h.line}" for h in vault.search_notes("mcp")])
    step("create_note('daily/today', 'Shipped v0.1')", lambda: vault.create_note("daily/today", "Shipped v0.1"))
    step("append_note('daily/today', 'Next: demo GIF')", lambda: vault.append_note("daily/today", "Next: demo GIF"))
    step("read_note('daily/today')", lambda: vault.read_note("daily/today").strip())
    step("read_note('../secret')", lambda: vault.read_note("../secret"))
    return lines


def render(lines: list[tuple[str, str]], path: Path) -> None:
    font = ImageFont.load_default(size=16)
    frames: list[Image.Image] = []
    shown: list[tuple[str, str]] = []
    for item in lines:
        shown.append(item)
        image = Image.new("RGB", (WIDTH, HEIGHT), BG)
        draw = ImageDraw.Draw(image)
        y = 16
        for kind, text in shown[-16:]:
            if kind == "cmd":
                draw.text((16, y), "> " + text, fill=PROMPT, font=font)
            elif kind == "err":
                draw.text((32, y), text, fill=ERR, font=font)
            else:
                for part in text.splitlines() or [""]:
                    draw.text((32, y), part, fill=OK, font=font)
                    y += LINE_HEIGHT
                continue
            y += LINE_HEIGHT
        frames.append(image)
    durations = [900 if kind == "cmd" else 1400 for kind, _ in shown]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        _seed(folder)
        lines = run_session(Vault(folder))
    render(lines, OUT)
    print(f"Wrote {OUT} from {len(lines)} lines of real output")


if __name__ == "__main__":
    main()
