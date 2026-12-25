"""Characters without a width."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "ZERO_WIDTH",
))
