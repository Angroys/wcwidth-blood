"""Padding text to a width in columns, read as the original's Python code reads it. The package's own are in C's way."""
from ._native import builtin as _builtin
from ._width import width


def _twin_of(name):
    def twin(text, dest_width, fillchar=" ", *, control_codes="parse", ambiguous_width=1, term_program=False):
        columns = width(text, control_codes=control_codes, ambiguous_width=ambiguous_width, term_program=term_program)
        pad = max(0, dest_width - columns)
        left = {"ljust": 0, "rjust": pad, "center": pad // 2 + (pad & dest_width & 1)}[name]
        return fillchar * left + text + fillchar * (pad - left)
    twin.__name__ = twin.__qualname__ = name
    return twin


def _make(name, doc, first):
    return _builtin(name, "align", _twin_of(name),
                    "text dest_width fillchar control_codes ambiguous_width term_program", doc, first, True)


ljust = _make("ljust", "Pads text on the right to a width in columns.", None)
rjust = _make("rjust", "Pads text on the left to a width in columns.", True)
center = _make("center", "Pads text on both sides to a width in columns.", False)
del _make, _twin_of
