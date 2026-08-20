from __future__ import annotations

from fastmcp import FastMCP

from .tools import consent_choose, consent_get_policy, consent_set_policy

mcp = FastMCP(
    "Assentia",
    instructions=(
        "Before interacting with cookie or tracking consent UI, call consent.choose. "
        "Perform only the returned permitted_action. If the action is blocked, do not "
        "grant consent and request human input when the workflow cannot continue safely."
    ),
)

mcp.tool(name="consent.choose")(consent_choose)
mcp.tool(name="consent.get_policy")(consent_get_policy)
mcp.tool(name="consent.set_policy")(consent_set_policy)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
