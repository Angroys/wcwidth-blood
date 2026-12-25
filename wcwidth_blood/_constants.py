"""What is known about terminals, and sets of characters."""
from collections import namedtuple as _namedtuple
from functools import lru_cache
from operator import index as _index
import os as _os

from . import table_ambiguous, table_grapheme, table_mc, table_overrides, table_wide, table_zero
from .table_term_programs import ALIASES, KNOWN_TERMINALS
from .unicode_versions import list_versions

__all__ = ("_REGIONAL_INDICATOR_SET", "_ISC_VIRAMA_SET", "_LATEST_VERSION", "_CATEGORY_MC_TABLE", "_EMOJI_ZWJ_SET",
           "_FITZPATRICK_RANGE", "_ZERO_WIDTH_TABLE", "_WIDE_EASTASIAN_TABLE", "_AMBIGUOUS_TABLE", "resolve_terminal",
           "get_term_overrides", "list_term_programs")
_LATEST_VERSION = list_versions()[-1]
_FITZPATRICK_RANGE = (0x1F3FB, 0x1F3FF)


def _members(*tables):
    return frozenset(c for table in tables for lo, hi in table for c in range(lo, hi + 1))


_MAKE = {
    "_REGIONAL_INDICATOR_SET": lambda g=table_grapheme: _members(g.GRAPHEME_REGIONAL_INDICATOR[:1]),
    "_ISC_VIRAMA_SET": lambda g=table_grapheme: _members(g.ISC_VIRAMA, g.ISC_INVISIBLE_STACKER),
    "_EMOJI_ZWJ_SET": lambda g=table_grapheme: _members(g.EXTENDED_PICTOGRAPHIC, g.GRAPHEME_REGIONAL_INDICATOR[:1]),
    "_CATEGORY_MC_TABLE": lambda: table_mc.CATEGORY_MC[_LATEST_VERSION],
    "_ZERO_WIDTH_TABLE": lambda: table_zero.ZERO_WIDTH[_LATEST_VERSION],
    "_WIDE_EASTASIAN_TABLE": lambda: table_wide.WIDE_EASTASIAN[_LATEST_VERSION],
    "_AMBIGUOUS_TABLE": lambda: table_ambiguous.AMBIGUOUS_EASTASIAN[_LATEST_VERSION],
}


def __getattr__(name):
    if name in _MAKE:
        value = globals()[name] = _MAKE[name]()
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def list_term_programs():
    """The names that `term_program` takes, sorted."""
    return tuple(sorted({*KNOWN_TERMINALS, *ALIASES}))


def _merge_ranges(*tuples):
    """All ranges in one sorted tuple; ranges that overlap become one."""
    merged = []
    for lo, hi in sorted((r for ranges in tuples for r in ranges), key=lambda r: r[0]):
        if merged and lo <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return tuple(merged)


TerminalOverrides = _namedtuple(
    "TerminalOverrides", "narrower vs16_narrower vs15_wider zeroer narrow_wider narrow_zeroer")
_EMPTY_OVERRIDES = TerminalOverrides((), (), (), (), (), ())


@lru_cache(maxsize=32)
def get_term_overrides(term_canonical):
    """The characters whose width differs on a terminal."""
    def of(table, kind):
        return getattr(table_overrides, table + "_OVERRIDES").get(term_canonical, {}).get(kind, ())
    found = TerminalOverrides(
        _merge_ranges(*(of(t, "narrower") for t in ("WIDE", "SRI", "SFZ"))), of("VS16", "narrower"), of("VS15", "wider"),
        _merge_ranges(*(of(t, "zeroer") for t in ("WIDE", "SRI", "SFZ"))), of("NARROW", "wider"),
        of("NARROW", "narrow_zeroer"))
    return found if any(found) else _EMPTY_OVERRIDES


@lru_cache(maxsize=32)
def resolve_terminal(term_program=False):
    """The terminal's main name; None for one that is not known. True asks the environment."""
    if term_program is True:
        term_program = _os.environ.get("TERM_PROGRAM", "") or _os.environ.get("TERM", "")
    if not term_program:
        return None
    name = term_program.strip().lower()
    name = ALIASES.get(name, name)
    return name if name in KNOWN_TERMINALS else None


def _clamp_ambiguous_width(ambiguous_width):
    return min(max(_index(ambiguous_width), 1), 2)
