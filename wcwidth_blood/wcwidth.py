"""The module that held everything in old versions."""
from ._clip import clip
from .align import center, ljust, rjust
from ._width import width
from ._wcwidth import wcwidth, _wcmatch_version, _wcversion_value
from .bisearch import bisearch as _bisearch
from ._wcswidth import wcstwidth, wcswidth
from .grapheme import iter_graphemes
from .control_codes import HORIZONTAL_CTRL, ILLEGAL_CTRL, VERTICAL_CTRL, ZERO_WIDTH_CTRL
from .escape_sequences import (CURSOR_LEFT_SEQUENCE, CURSOR_RIGHT_SEQUENCE, INDETERMINATE_EFFECT_SEQUENCE,
                               ZERO_WIDTH_PATTERN, iter_sequences, strip_sequences)
from .unicode_versions import list_versions

__all__ = ("ZERO_WIDTH", "WIDE_EASTASIAN", "AMBIGUOUS_EASTASIAN", "VS16_NARROW_TO_WIDE", "list_versions",
           "wcwidth", "wcswidth", "wcstwidth", "width", "iter_sequences", "ljust", "rjust", "center", "clip",
           "strip_sequences", "_wcmatch_version", "_wcversion_value")


def __getattr__(name):
    from . import _TABLES, __getattr__ as get
    if name in _TABLES:
        return get(name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
