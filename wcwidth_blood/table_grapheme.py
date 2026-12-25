"""Properties for splitting text into grapheme clusters."""
from ._tables import lazy as _lazy

__getattr__, __dir__ = _lazy(__name__, globals(), (
    "GRAPHEME_CR", "GRAPHEME_LF", "GRAPHEME_CONTROL", "GRAPHEME_EXTEND", "GRAPHEME_ZWJ",
    "GRAPHEME_REGIONAL_INDICATOR", "GRAPHEME_PREPEND", "GRAPHEME_SPACINGMARK", "GRAPHEME_L", "GRAPHEME_V",
    "GRAPHEME_T", "GRAPHEME_LV", "GRAPHEME_LVT", "EXTENDED_PICTOGRAPHIC", "INCB_LINKER", "INCB_CONSONANT",
    "INCB_EXTEND", "ISC_CONSONANT", "ISC_VIRAMA", "ISC_INVISIBLE_STACKER",
))
