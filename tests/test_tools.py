from __future__ import annotations

from pathlib import Path

from assentia import tools


def test_tool_policy_round_trip(monkeypatch, tmp_path: Path) -> None:
    policy_path = tmp_path / "policy.yaml"
    monkeypatch.setenv("ASSENTIA_POLICY_PATH", str(policy_path))

    initial = tools.consent_get_policy()
    assert initial["policy"]["mode"] == "essential_only"

    updated = tools.consent_set_policy("strict", "Example.COM")
    assert updated["ok"] is True
    assert updated["policy"]["domains"]["example.com"] == "strict"

    decision = tools.consent_choose(
        banner_text="Accept all | Reject all",
        domain="https://www.example.com",
    )
    assert decision["policy_mode"] == "strict"
    assert decision["permitted_action"] == "reject_all"
