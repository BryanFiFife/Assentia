"""Assentia: delegated consent enforcement for autonomous agents."""

from .engine import choose_action
from .classifier import classify_banner, set_classifier

__all__ = ["choose_action", "classify_banner", "set_classifier"]
__version__ = "1.0.0"
