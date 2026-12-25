"""Characters that are one or two columns wide by context (East Asian Ambiguous)."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "AMBIGUOUS_EASTASIAN",
))
