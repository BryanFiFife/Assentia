from __future__ import annotations

import importlib
import sys
import types


def test_server_registers_public_mcp_names(monkeypatch) -> None:
    registered: list[str] = []

    class FakeFastMCP:
        def __init__(self, name, instructions=None):
            self.name = name
            self.instructions = instructions

        def tool(self, name):
            def register(fn):
                registered.append(name)
                return fn
            return register

        def run(self):
            return None

    fake_module = types.ModuleType("fastmcp")
    fake_module.FastMCP = FakeFastMCP
    monkeypatch.setitem(sys.modules, "fastmcp", fake_module)
    sys.modules.pop("assentia.server", None)
    module = importlib.import_module("assentia.server")

    assert module.mcp.name == "Assentia"
    assert registered == [
        "consent.choose",
        "consent.get_policy",
        "consent.set_policy",
    ]
