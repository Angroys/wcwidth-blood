"""Where terminals differ from the tables, by terminal and kind."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "WIDE_OVERRIDES", "SRI_OVERRIDES", "SFZ_OVERRIDES", "VS16_OVERRIDES", "VS15_OVERRIDES", "NARROW_OVERRIDES",
))
