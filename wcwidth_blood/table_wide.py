"""Characters two columns wide."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "WIDE_EASTASIAN",
))
