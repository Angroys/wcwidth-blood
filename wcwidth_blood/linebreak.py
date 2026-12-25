"""Where a line may end (UAX #14)."""
from bisect import bisect_right as _bisect_right
from dataclasses import dataclass
from functools import lru_cache

from . import table_linebreak as _table
from ._wcwidth_c import line_breaks as _line_breaks
from .table_linebreak import LINEBREAK_UNICODE_VERSION, LineBreak

__all__ = ("BreakOpportunity", "LineBreak", "LINEBREAK_UNICODE_VERSION", "iter_line_breaks", "linebreak_class")
_C_LINE_BREAKS = _line_breaks


@dataclass(frozen=True)
class BreakOpportunity:
    """A place where a line may end, or must."""

    index: int
    mandatory: bool


@lru_cache(maxsize=1024)
def linebreak_class(ucs):
    """The Line_Break class of a character."""
    ranges = _table.LINEBREAK_RANGES
    i = _bisect_right(ranges, (ucs, float("inf"), 0)) - 1
    return ranges[i][2] if i >= 0 and ranges[i][0] <= ucs <= ranges[i][1] else LineBreak.XX


def iter_line_breaks(text, *, hyphens=True):
    """Yields a `BreakOpportunity` for each place; the last is the end of the text."""
    for index, mandatory in _break_positions(text, hyphens):
        yield BreakOpportunity(index, mandatory)


def _break_positions(text, hyphens):
    return (_C_LINE_BREAKS or _line_breaks)(text, hyphens) if text else ()
