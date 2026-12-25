"""The width of text with control characters, read as the original's Python code reads it.

It differs from the built-in `width` of the package only for odd sequences: see the README.
"""
from ._constants import _clamp_ambiguous_width
from ._native import builtin as _builtin, exact as _exact, tidy_term as _term

_WIDTH_FAST_PATH_MIN_LEN = 20


def _twin(text, *, control_codes="parse", tabsize=8, ambiguous_width=1, term_program=False):
    if text.isascii() and text.isprintable():
        return len(text)
    wide = _clamp_ambiguous_width(ambiguous_width)
    mode = next((m for m in ("parse", "strict", "ignore") if m == control_codes), None)
    return width(_exact(text), control_codes=mode, tabsize=int(min(max(tabsize, 0), 2**31 - 1)), ambiguous_width=wide,
                 term_program=_term(term_program))


_twin.__name__ = _twin.__qualname__ = "width"
width = _builtin("width", "width", _twin, "text control_codes tabsize ambiguous_width term_program",
                 "Columns that text reaches, with control characters and escape sequences.", second=True)
