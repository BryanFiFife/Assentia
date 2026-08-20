from __future__ import annotations

from .engine import choose_action
from .policy import VALID_MODES, default_policy_path, load_policy, save_policy


def consent_choose(
    banner_state: str | None = None,
    banner_text: str | None = None,
    domain: str | None = None,
) -> dict:
    """Return the consent action permitted by the active local policy."""
    return choose_action(
        load_policy(),
        banner_state=banner_state,
        banner_text=banner_text,
        domain=domain,
    )


def consent_get_policy(domain: str | None = None) -> dict:
    """Return the stored policy and the effective mode for an optional domain."""
    policy = load_policy()
    result = {"path": str(default_policy_path()), "policy": policy}
    if domain:
        from .policy import effective_mode

        result["domain"] = domain
        result["effective_mode"] = effective_mode(policy, domain)
    return result


def consent_set_policy(mode: str, domain: str | None = None) -> dict:
    """Set the global mode or a domain-specific mode."""
    if mode not in VALID_MODES:
        raise ValueError(f"mode must be one of {sorted(VALID_MODES)}")

    policy = load_policy()
    if domain:
        from .policy import _normalise_domain

        host = _normalise_domain(domain)
        if not host:
            raise ValueError("domain cannot be empty")
        policy.setdefault("domains", {})[host] = mode
    else:
        policy["mode"] = mode

    save_policy(policy)
    return {
        "ok": True,
        "path": str(default_policy_path()),
        "policy": load_policy(),
    }
