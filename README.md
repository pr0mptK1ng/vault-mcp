# vault-mcp

Let Claude read, search and write your Markdown notes. Works with Obsidian vaults or any plain folder of `.md` files.

## Why this one

Most Obsidian MCP servers need a community plugin running inside Obsidian. ault-mcp reads the folder directly, so it works with a plain Markdown folder and with an Obsidian vault, with nothing extra to install.

![Demo generated from real vault calls](docs/demo.gif)

## Features

- **`list_notes`**: list every note in the vault.
- **`read_note`**: read a note. The `.md` extension is optional.
- **`search_notes`**: case-insensitive search that returns the matching line and its location.
- **`create_note`**: create a note. It never overwrites an existing one.
- **`append_note`**: add text to the end of a note.

Safety by design: every path is checked so it cannot leave the vault folder, and hidden folders such as `.obsidian` are ignored.

## Install

Requires Python 3.10 or newer.

```bash
git clone https://github.com/pr0mptK1ng/vault-mcp.git
cd vault-mcp
pip install -e ".[dev]"
```

## Use with Claude Code

```bash
claude mcp add vault -e VAULT_PATH=/path/to/your/notes -- vault-mcp
```

## Use with Claude Desktop

Add this to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "vault": {
      "command": "vault-mcp",
      "env": { "VAULT_PATH": "/path/to/your/notes" }
    }
  }
}
```

## Development

```bash
pytest
```

The core logic lives in `src/vault_mcp/vault.py` and has no MCP dependency, so the tests run without a server.

## Contributing

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Security problems: see [SECURITY.md](SECURITY.md). Changes: see [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)



