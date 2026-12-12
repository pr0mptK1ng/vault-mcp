"""Core logic for reading and writing a folder of Markdown notes.

Kept free of any MCP dependency so it can be tested on its own.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

MAX_SEARCH_RESULTS = 200


class VaultError(ValueError):
    """Raised for any invalid vault operation (bad path, missing note, etc.)."""


@dataclass(frozen=True)
class SearchHit:
    path: str
    line_number: int
    line: str


class Vault:
    """A folder of Markdown notes. Hidden folders (like `.obsidian`) are ignored."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).expanduser().resolve()
        if not self.root.is_dir():
            raise VaultError(f"Vault folder does not exist: {self.root}")

    # ----- helpers -------------------------------------------------------

    def _note_path(self, name: str) -> Path:
        """Turn a user-supplied note name into a safe absolute path inside the vault."""
        cleaned = name.strip().replace("\\", "/").lstrip("/")
        if not cleaned:
            raise VaultError("Note name cannot be empty")
        if not cleaned.lower().endswith(".md"):
            cleaned += ".md"
        candidate = (self.root / cleaned).resolve()
        if self.root not in candidate.parents:
            raise VaultError("Note path must stay inside the vault")
        return candidate

    def _is_hidden(self, path: Path) -> bool:
        return any(part.startswith(".") for part in path.relative_to(self.root).parts)

    def _iter_notes(self):
        for path in sorted(self.root.rglob("*.md")):
            if path.is_file() and not self._is_hidden(path):
                yield path

    # ----- public API ----------------------------------------------------

    def list_notes(self) -> list[str]:
        """Return the relative paths of every note in the vault."""
        return [p.relative_to(self.root).as_posix() for p in self._iter_notes()]

    def read_note(self, name: str) -> str:
        path = self._note_path(name)
        if not path.is_file():
            raise VaultError(f"Note not found: {name}")
        return path.read_text(encoding="utf-8")

    def create_note(self, name: str, content: str = "") -> str:
        path = self._note_path(name)
        if path.exists():
            raise VaultError(f"Note already exists: {name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path.relative_to(self.root).as_posix()

    def append_note(self, name: str, text: str) -> str:
        path = self._note_path(name)
        if not path.is_file():
            raise VaultError(f"Note not found: {name}")
        separator = "" if path.read_text(encoding="utf-8").endswith("\n") else "\n"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(separator + text + "\n")
        return path.relative_to(self.root).as_posix()

    def search_notes(self, query: str, limit: int = 20) -> list[SearchHit]:
        """Case-insensitive substring search across all notes, line by line."""
        if not query.strip():
            raise VaultError("Search query cannot be empty")
        limit = max(1, min(limit, MAX_SEARCH_RESULTS))
        needle = query.lower()
        hits: list[SearchHit] = []
        for path in self._iter_notes():
            rel = path.relative_to(self.root).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            for number, line in enumerate(text.splitlines(), start=1):
                if needle in line.lower():
                    hits.append(SearchHit(rel, number, line.strip()))
                    if len(hits) >= limit:
                        return hits
        return hits
