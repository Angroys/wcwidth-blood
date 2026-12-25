"""Characters that U+FE0F makes wide."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "VS16_NARROW_TO_WIDE",
))
