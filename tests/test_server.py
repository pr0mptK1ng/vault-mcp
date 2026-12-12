import asyncio

import pytest

pytest.importorskip("mcp")

from vault_mcp import server  # noqa: E402

EXPECTED_TOOLS = {"list_notes", "read_note", "create_note", "append_note", "search_notes"}


def test_server_registers_every_tool():
    tools = asyncio.run(server.mcp.list_tools())
    assert {tool.name for tool in tools} == EXPECTED_TOOLS


def test_every_tool_has_a_description():
    tools = asyncio.run(server.mcp.list_tools())
    assert all(tool.description for tool in tools)
