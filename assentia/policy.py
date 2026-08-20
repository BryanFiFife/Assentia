from __future__ import annotations

import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yaml

VALID_MODES = {"essential_only", "strict", "allow_all"}
DEFAULT_POLICY = {"mode": "essential_only", "domains": {}}


def default_policy_path() -> Path:
    configured = os.environ.get("ASSENTIA_POLICY_PATH")
    return Path(configured or "~/.assentia/policy.yaml").expanduser()


def _normalise_domain(value: str | None) -> str | None:
    if not value:
        return None
    candidate = value.strip()
    parsed = urlparse(candidate if "://" in candidate else f"//{candidate}")
    host = parsed.hostname or candidate
    return host.casefold().strip(".")


def validate_policy(policy: dict) -> dict:
    if not isinstance(policy, dict):
        raise ValueError("policy must be a mapping")
    mode = policy.get("mode", "essential_only")
    if mode not in VALID_MODES:
        raise ValueError(f"mode must be one of {sorted(VALID_MODES)}")

    domains = policy.get("domains") or {}
    if not isinstance(domains, dict):
        raise ValueError("domains must be a mapping")

    clean_domains: dict[str, str] = {}
    for raw_domain, raw_mode in domains.items():
        domain = _normalise_domain(str(raw_domain))
        if not domain:
            raise ValueError("domain override cannot be empty")
        override_mode = raw_mode.get("mode") if isinstance(raw_mode, dict) else raw_mode
        if override_mode not in VALID_MODES:
            raise ValueError(f"invalid mode for {domain}: {override_mode}")
        clean_domains[domain] = override_mode

    return {"mode": mode, "domains": clean_domains}


def load_policy(path: Path | None = None) -> dict:
    target = path or default_policy_path()
    if not target.exists():
        return {"mode": DEFAULT_POLICY["mode"], "domains": {}}
    data = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    return validate_policy(data)


def save_policy(policy: dict, path: Path | None = None) -> None:
    target = path or default_policy_path()
    clean_policy = validate_policy(policy)
    target.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            yaml.safe_dump(clean_policy, handle, sort_keys=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def effective_mode(policy: dict, domain: str | None) -> str:
    clean_policy = validate_policy(policy)
    host = _normalise_domain(domain)
    if host:
        matches = [
            key
            for key in clean_policy["domains"]
            if host == key or host.endswith(f".{key}")
        ]
        if matches:
            return clean_policy["domains"][max(matches, key=len)]
    return clean_policy["mode"]
