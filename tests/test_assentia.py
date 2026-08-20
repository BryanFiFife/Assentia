from __future__ import annotations

from pathlib import Path

import pytest

from assentia.classifier import classify_banner, set_classifier
from assentia.engine import choose_action
from assentia.policy import effective_mode, load_policy, save_policy

ESSENTIAL = {"mode": "essential_only", "domains": {}}
STRICT = {"mode": "strict", "domains": {}}
ALLOW = {"mode": "allow_all", "domains": {}}


@pytest.mark.parametrize(
    ("text", "state", "action"),
    [
        (
            "We use cookies. Accept all | Reject all | Manage preferences",
            "essential_only_present",
            "reject_all",
        ),
        (
            "Accept all cookies | Manage preferences",
            "accept_all_present",
            "blocked",
        ),
        (
            "We use cookies to personalise content. Accept all",
            "no_reject_option",
            "blocked",
        ),
        ("Welcome to our website", "unknown", "blocked"),
    ],
)
def test_essential_policy_cases(text: str, state: str, action: str) -> None:
    result = classify_banner(text)
    assert result["state"] == state
    assert choose_action(ESSENTIAL, banner_text=text)["permitted_action"] == action


def test_essential_only_control_is_used_when_no_reject_button_exists() -> None:
    text = "Accept all | Necessary cookies only | Cookie settings"
    assert choose_action(ESSENTIAL, banner_text=text)["permitted_action"] == "essential_only"


def test_strict_rejects_when_reject_all_is_available() -> None:
    text = "Accept all | Reject all | Manage preferences"
    assert choose_action(STRICT, banner_text=text)["permitted_action"] == "reject_all"


def test_strict_blocks_when_only_essential_control_exists() -> None:
    text = "Accept all | Essential cookies only"
    assert choose_action(STRICT, banner_text=text)["permitted_action"] == "blocked"


def test_allow_all_accepts_when_available() -> None:
    result = choose_action(ALLOW, banner_text="Accept all cookies")
    assert result["permitted_action"] == "accept_all"


def test_allow_all_blocks_unknown_ui() -> None:
    assert choose_action(ALLOW, banner_text="Welcome")['permitted_action'] == "blocked"


def test_domain_override_applies_to_subdomains() -> None:
    policy = {"mode": "allow_all", "domains": {"example.com": "essential_only"}}
    result = choose_action(policy, banner_text="Accept all", domain="https://shop.example.com/cart")
    assert result["policy_mode"] == "essential_only"
    assert result["permitted_action"] == "blocked"


def test_most_specific_domain_override_wins() -> None:
    policy = {
        "mode": "allow_all",
        "domains": {
            "example.com": "strict",
            "shop.example.com": "essential_only",
        },
    }
    assert effective_mode(policy, "checkout.shop.example.com") == "essential_only"


def test_invalid_policy_mode_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "policy.yaml"
    path.write_text("mode: anything\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_policy(path)


def test_policy_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "policy.yaml"
    policy = {"mode": "strict", "domains": {"Example.COM": "allow_all"}}
    save_policy(policy, path)
    assert load_policy(path) == {"mode": "strict", "domains": {"example.com": "allow_all"}}


def test_custom_classifier_override() -> None:
    def custom(_: str) -> dict:
        return {
            "state": "essential_only_present",
            "actions": {
                "reject_all": True,
                "essential_only": False,
                "accept_all": True,
                "settings": False,
            },
            "classifier": "custom",
        }

    set_classifier(custom)
    try:
        result = choose_action(ESSENTIAL, banner_text="irrelevant")
        assert result["permitted_action"] == "reject_all"
        assert result["classification"]["classifier"] == "custom"
    finally:
        set_classifier(None)


def test_invalid_supplied_state_fails_closed() -> None:
    assert choose_action(ESSENTIAL, banner_state="made_up")["permitted_action"] == "blocked"


def test_ollama_classifier_parses_local_json(monkeypatch) -> None:
    import json
    from assentia import classifier as module

    class Response:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def read(self):
            inner = {
                "state": "essential_only_present",
                "actions": {
                    "reject_all": True,
                    "essential_only": False,
                    "accept_all": True,
                    "settings": True,
                },
            }
            return json.dumps({"response": json.dumps(inner)}).encode()

    monkeypatch.setattr(module.request, "urlopen", lambda *args, **kwargs: Response())
    result = module.classify_with_ollama(
        "Accept all | Reject all",
        module.OllamaConfig(model="local-test"),
    )
    assert result["classifier"] == "ollama"
    assert result["actions"]["reject_all"] is True


def test_custom_classifier_invalid_state_is_rejected() -> None:
    set_classifier(lambda _: {"state": "accept_everything"})
    try:
        with pytest.raises(ValueError):
            classify_banner("anything")
    finally:
        set_classifier(None)
