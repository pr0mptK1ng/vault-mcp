"""MCP server exposing a Markdown notes folder (Obsidian-compatible) to Claude.

Set VAULT_PATH to the folder with your notes. Defaults to the current directory.
"""

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from .vault import Vault, VaultError

mcp = FastMCP("vault-mcp")
vault = Vault(os.environ.get("VAULT_PATH", "."))


@mcp.tool()
def list_notes() -> list[str]:
    """List every Markdown note in the vault, as relative paths."""
    return vault.list_notes()


@mcp.tool()
def read_note(name: str) -> str:
    """Read the full text of a note. `name` can be with or without the .md extension."""
    return vault.read_note(name)


@mcp.tool()
def create_note(name: str, content: str = "") -> str:
    """Create a new note. Fails if a note with that name already exists."""
    return vault.create_note(name, content)


@mcp.tool()
def append_note(name: str, text: str) -> str:
    """Append text to the end of an existing note."""
    return vault.append_note(name, text)


@mcp.tool()
def search_notes(query: str, limit: int = 20) -> list[dict]:
    """Case-insensitive search across all notes. Returns matching lines with their location."""
    return [
        {"path": hit.path, "line": hit.line_number, "text": hit.line}
        for hit in vault.search_notes(query, limit)
    ]


def main() -> None:
    try:
        mcp.run()
    except VaultError as error:  # pragma: no cover - surfaced at startup
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
