"""Characters that U+FE0E makes narrow."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "VS15_WIDE_TO_NARROW",
))
