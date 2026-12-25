"""Cutting text to a range of columns."""
import sys

from ._constants import _clamp_ambiguous_width
from ._native import builtin as _builtin, exact as _exact, tidy_term as _term
from ._wcwidth_c import clip as _c_clip
from .sgr_state import _unpacked


def _twin_of(name):
    def twin(text, start, end, fillchar, tabsize, ambiguous_width, propagate_sgr, control_codes, term_program, overtyping):
        text.isascii
        fillchar = _exact(str.__add__(fillchar, ""))
        mode = next((m for m in ("parse", "strict", "ignore") if m == control_codes), None)
        return globals()[name](
            _exact(text), min(start, sys.maxsize), min(end, sys.maxsize), fillchar, min(max(tabsize, 0), 2**31 - 1),
            _clamp_ambiguous_width(ambiguous_width), bool(propagate_sgr), mode, _term(term_program),
            None if overtyping is None else bool(overtyping))
    return twin


_clip_any = _builtin("clip", "clip", _twin_of("_clip_any"))
_paint = _builtin("clip_painter", "clip", _twin_of("_paint"), first=True)
_simple = _builtin("clip_simple", "clip", _twin_of("_simple"), first=False)


def _parts(function, overtyping, text, start, end, propagate_sgr, ambiguous_width, term_program, fillchar, tabsize,
           control_codes):
    result, first, last = function(text, start, end, fillchar, tabsize, ambiguous_width, propagate_sgr, control_codes,
                                   term_program, overtyping)
    return result, first and _unpacked(first), last and _unpacked(last)


def _clip_simple(text, start, end, *, propagate_sgr, ambiguous_width, term_program, fillchar, tabsize, control_codes):
    """Clips text that only moves forward: the result without the styles around it, and those styles."""
    return _parts(_simple, False, text, start, end, propagate_sgr, ambiguous_width, term_program, fillchar, tabsize,
                  control_codes)


def _clip_painter(text, start, end, *, propagate_sgr, ambiguous_width, term_program, fillchar, tabsize, control_codes):
    """Clips text that may write over itself; gives the same as `_clip_simple`."""
    return _parts(_paint, True, text, start, end, propagate_sgr, ambiguous_width, term_program, fillchar, tabsize,
                  control_codes)


def clip(text, start=0, end=-1, *, fillchar=" ", tabsize=8, ambiguous_width=1, propagate_sgr=True,
         control_codes="parse", overtyping=None, term_program=False):
    """The part of `text` in the columns `start` to `end`; -1 is the end of the text.

    A wide character cut in half becomes `fillchar`. Escape sequences stay. With `propagate_sgr` the result starts with
    the colours that hold there and ends with a reset. `overtyping` tells to follow the cursor when it moves back; None
    does so when the text needs it.
    """
    start = max(start, 0)
    if end < 0:
        if end != -1:
            raise ValueError(f"end must be -1 (to end of line) or non-negative, got {end}")
        end = sys.maxsize
    if end <= start:
        return ""
    if text.isascii() and text.isprintable():
        return text[start:end]
    if (_c_clip is not None and control_codes == "parse" and overtyping is not True and tabsize > 0
            and len(fillchar) == 1 and fillchar.isascii()):
        result = _c_clip(text, start, end, fillchar=fillchar, tabsize=tabsize, ambiguous_width=ambiguous_width,
                         propagate_sgr=propagate_sgr, control_codes=control_codes, term_program=term_program)
        if result is not None:
            return result
    return _clip_any(text, start, end, fillchar, tabsize, ambiguous_width, propagate_sgr, control_codes, term_program,
                     overtyping)
