"""Spacing marks (category Mc)."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "CATEGORY_MC",
))
