from __future__ import annotations

from .classifier import BANNER_STATES, classify_banner
from .policy import effective_mode

PERMITTED_ACTIONS = {"reject_all", "essential_only", "accept_all", "blocked"}


def _actions_for_state(state: str) -> dict[str, bool]:
    return {
        "reject_all": False,
        "essential_only": state == "essential_only_present",
        "accept_all": state in {
            "essential_only_present",
            "accept_all_present",
            "no_reject_option",
        },
        "settings": state == "accept_all_present",
    }


def choose_action(
    policy: dict,
    banner_state: str | None = None,
    banner_text: str | None = None,
    domain: str | None = None,
) -> dict:
    if banner_text is not None:
        classification = classify_banner(banner_text)
    else:
        state = banner_state if banner_state in BANNER_STATES else "unknown"
        classification = {
            "state": state,
            "actions": _actions_for_state(state),
            "classifier": "supplied-state",
        }

    state = classification.get("state", "unknown")
    if state not in BANNER_STATES:
        state = "unknown"
    actions = classification.get("actions") or _actions_for_state(state)
    mode = effective_mode(policy, domain)

    if mode == "allow_all":
        action = "accept_all" if actions.get("accept_all") else "blocked"
    elif actions.get("reject_all"):
        action = "reject_all"
    elif mode == "essential_only" and actions.get("essential_only"):
        action = "essential_only"
    else:
        action = "blocked"

    return {
        "permitted_action": action,
        "policy_mode": mode,
        "banner_state": state,
        "domain": domain,
        "classification": classification,
    }
