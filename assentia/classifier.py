from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Callable
from urllib import request

BANNER_STATES = {
    "essential_only_present",
    "accept_all_present",
    "no_reject_option",
    "unknown",
}

_PATTERNS = {
    "reject_all": (
        r"\breject\s+(?:all|optional)\b",
        r"\bdecline\s+(?:all|optional)\b",
        r"\brefuse\s+(?:all|optional)\b",
        r"\bdo\s+not\s+(?:accept|allow)\b",
    ),
    "essential_only": (
        r"\b(?:essential|necessary)\s+(?:cookies\s+)?only\b",
        r"\bonly\s+(?:essential|necessary)(?:\s+cookies)?\b",
        r"\bcontinue\s+with\s+(?:essential|necessary)\b",
    ),
    "accept_all": (
        r"\baccept\s+all\b",
        r"\ballow\s+all\b",
        r"\bagree\s+to\s+all\b",
        r"\baccept\s+cookies\b",
    ),
    "settings": (
        r"\bmanage\s+(?:cookies|preferences|options)\b",
        r"\bcookie\s+settings\b",
        r"\b(?:manage|customi[sz]e)\s+preferences\b",
    ),
}

Classifier = Callable[[str], dict]
_override_classifier: Classifier | None = None


@dataclass(frozen=True)
class OllamaConfig:
    model: str
    url: str = "http://127.0.0.1:11434/api/generate"
    timeout: float = 8.0


def _normalise_text(text: str) -> str:
    return " ".join((text or "").casefold().split())


def _match_any(text: str, patterns: tuple[str, ...]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def classify_with_rules(text: str) -> dict:
    normalised = _normalise_text(text)
    actions = {
        key: _match_any(normalised, patterns)
        for key, patterns in _PATTERNS.items()
    }

    if actions["reject_all"] or actions["essential_only"]:
        state = "essential_only_present"
    elif actions["accept_all"] and actions["settings"]:
        state = "accept_all_present"
    elif actions["accept_all"]:
        state = "no_reject_option"
    else:
        state = "unknown"

    return {
        "state": state,
        "actions": actions,
        "classifier": "rules",
    }


def classify_with_ollama(text: str, config: OllamaConfig) -> dict:
    prompt = (
        "Classify the visible cookie consent banner. Return JSON only with keys "
        '"state" and "actions". "state" must be one of: '
        "essential_only_present, accept_all_present, no_reject_option, unknown. "
        '"actions" must contain booleans for reject_all, essential_only, accept_all, settings. '
        "Do not suggest or perform any browser action. Banner text follows:\n\n"
        + text[:16000]
    )
    body = json.dumps(
        {
            "model": config.model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }
    ).encode("utf-8")
    req = request.Request(
        config.url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=config.timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    result = json.loads(payload["response"])
    state = result.get("state", "unknown")
    if state not in BANNER_STATES:
        state = "unknown"
    supplied = result.get("actions") or {}
    actions = {
        name: bool(supplied.get(name, False))
        for name in ("reject_all", "essential_only", "accept_all", "settings")
    }
    return {"state": state, "actions": actions, "classifier": "ollama"}


def set_classifier(classifier: Classifier | None) -> None:
    global _override_classifier
    _override_classifier = classifier


def classify_banner(text: str) -> dict:
    if _override_classifier is not None:
        result = _override_classifier(text)
        if result.get("state") not in BANNER_STATES:
            raise ValueError("custom classifier returned an invalid state")
        return result

    backend = os.environ.get("ASSENTIA_CLASSIFIER", "rules").casefold()
    if backend == "rules":
        return classify_with_rules(text)
    if backend == "ollama":
        model = os.environ.get("ASSENTIA_OLLAMA_MODEL", "gemma3:4b")
        url = os.environ.get("ASSENTIA_OLLAMA_URL", OllamaConfig.url)
        timeout = float(os.environ.get("ASSENTIA_OLLAMA_TIMEOUT", "8"))
        return classify_with_ollama(text, OllamaConfig(model=model, url=url, timeout=timeout))
    raise ValueError(f"unsupported classifier backend: {backend}")
