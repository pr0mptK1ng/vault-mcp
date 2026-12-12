import pytest

from vault_mcp.vault import Vault, VaultError


@pytest.fixture
def vault(tmp_path):
    (tmp_path / "ideas.md").write_text("# Ideas\nbuild an MCP server\n", encoding="utf-8")
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "todo.md").write_text("- review PR\n- MCP docs\n", encoding="utf-8")
    (tmp_path / ".obsidian").mkdir()
    (tmp_path / ".obsidian" / "config.md").write_text("mcp hidden", encoding="utf-8")
    return Vault(tmp_path)


def test_missing_folder_raises(tmp_path):
    with pytest.raises(VaultError):
        Vault(tmp_path / "nope")


def test_list_notes_skips_hidden_folders(vault):
    assert vault.list_notes() == ["ideas.md", "work/todo.md"]


def test_read_note_accepts_name_without_extension(vault):
    assert vault.read_note("ideas").startswith("# Ideas")


def test_read_missing_note_raises(vault):
    with pytest.raises(VaultError):
        vault.read_note("ghost")


def test_create_note_makes_folders_and_refuses_overwrite(vault):
    assert vault.create_note("daily/2026-01-01", "hola") == "daily/2026-01-01.md"
    assert vault.read_note("daily/2026-01-01") == "hola"
    with pytest.raises(VaultError):
        vault.create_note("daily/2026-01-01", "otra vez")


def test_append_adds_on_new_line(vault):
    vault.append_note("ideas", "second line")
    assert vault.read_note("ideas").endswith("build an MCP server\nsecond line\n")


@pytest.mark.parametrize("bad", ["../secret", "/etc/passwd", "a/../../b", ""])
def test_paths_cannot_escape_vault(vault, bad):
    with pytest.raises(VaultError):
        vault.read_note(bad)


def test_search_is_case_insensitive_and_skips_hidden(vault):
    hits = vault.search_notes("mcp")
    assert [(h.path, h.line_number) for h in hits] == [("ideas.md", 2), ("work/todo.md", 2)]


def test_search_respects_limit(vault):
    assert len(vault.search_notes("e", limit=1)) == 1


def test_empty_search_raises(vault):
    with pytest.raises(VaultError):
        vault.search_notes("   ")
