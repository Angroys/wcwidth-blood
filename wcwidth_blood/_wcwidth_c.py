"""The built-in functions of the package. The original has a C extension with this name; this one is Blood."""
from . import _native as _n
from ._native import builtin as _builtin, parse as _parse, exact as _exact
from ._native import tidy_mode as _mode, tidy_term as _term, tidy_wide as _wide

ASSERTS_ENABLED = 0


def _wcwidth_twin(*args, **kwargs):
    wc, _, wide = _parse("O|OO", "wc unicode_version ambiguous_width", args, kwargs, None, None, 1)
    wide = _wide(wide)
    if isinstance(wc, str):
        if len(wc) > 1:
            raise TypeError(f"ord() expected a character, but string of length {len(wc)} found")
        return wcwidth(_exact(wc), None, wide)
    if not wc:
        return 0
    raise TypeError(f"ord() expected a character, but object of type {type(wc).__name__!r} found")


def _count(n):
    """`n` for `wcswidth`: `None`, or a number of characters."""
    if n is None:
        return n
    if not hasattr(n, "__index__"):
        raise TypeError("an integer is required")
    return _parse("n", "n", (n,), {}, 0)[0]


def _wcswidth_twin(*args, **kwargs):
    text, n, _, wide = _parse("U|OOO", "pwcs n unicode_version ambiguous_width", args, kwargs, None, None, None, 1)
    return wcswidth(_exact(text), _count(n), None, _wide(wide))


def _wcstwidth_twin(*args, **kwargs):
    text, n, _, wide, term = _parse("U|OOOO", "pwcs n unicode_version ambiguous_width term_program", args, kwargs,
                                    None, None, None, 1, True)
    return wcstwidth(_exact(text), _count(n), None, _wide(wide), _term(term))


def _width_twin(*args, **kwargs):
    if len(args) > 1:
        raise TypeError(f"width() takes 1 positional argument but {len(args)} were given")
    text, mode, tab, wide, term = _parse("U|OiOO", "text control_codes tabsize ambiguous_width term_program", args,
                                         kwargs, None, None, 8, 1, False)
    return width(_exact(text), control_codes=_mode(mode), tabsize=max(tab, 0), ambiguous_width=_wide(wide),
                 term_program=_term(term))


def _graphemes_twin(name, again):
    def twin(*args, **kwargs):
        text, start, end = _parse("O|OO:" + name, "unistr start end", args, kwargs, None, 0, None)
        if not isinstance(text, str):
            if text:
                len(text)
                raise TypeError(f"ord() expected string of length 1, but {type(text).__name__} found")
            return again()("")
        if start is None:
            raise TypeError("an integer is required")
        return again()(_exact(text), _count(start), _count(end))
    return twin


def _boundary_twin(*args, **kwargs):
    text, pos = _parse("Un:grapheme_boundary_before", "unistr pos", args, kwargs, None, 0)
    return grapheme_boundary_before(_exact(text), pos)


wcwidth = _builtin("wcwidth", "wcwidth", _wcwidth_twin, "wc unicode_version ambiguous_width",
                   "Columns a terminal uses for one character: -1, 0, 1 or 2.")
wcswidth = _builtin("wcswidth", "wcswidth", _wcswidth_twin, "pwcs n unicode_version ambiguous_width",
                    "Columns a terminal uses for a string, or -1 if it holds a control character.")
wcstwidth = _builtin("wcstwidth", "wcstwidth", _wcstwidth_twin, "pwcs n unicode_version ambiguous_width term_program",
                     "Like wcswidth(), with what is known about the terminal program.")
width = _builtin("width", "width", _width_twin, "text control_codes tabsize ambiguous_width term_program",
                 "Columns that text reaches, with control characters and escape sequences.")
iter_graphemes = _builtin("iter_graphemes", "graphemes", _graphemes_twin("iter_graphemes", lambda: iter_graphemes),
                          "unistr start end", "Iterates over the grapheme clusters of a string.")
iter_graphemes_reverse = _builtin(
    "iter_graphemes_reverse", "graphemes",
    _graphemes_twin("iter_graphemes_reverse", lambda: iter_graphemes_reverse),
    "unistr start end", "Iterates over the grapheme clusters of a string, last to first.", first=True)
grapheme_boundary_before = _builtin("grapheme_boundary_before", "boundary", _boundary_twin, "unistr pos",
                                    "Where the grapheme cluster before `pos` starts.")


def _strip_twin(*args, **kwargs):
    text, = _parse("U", "text", args, kwargs, None)
    return strip_sequences(_exact(text))


def _propagate_twin(*args, **kwargs):
    lines, = _parse("O", "lines", args, kwargs, None)
    if not isinstance(lines, (list, tuple)):
        try:
            iter(lines)
        except TypeError:
            raise TypeError("lines must be an iterable of strings") from None
    lines = list(lines)
    for line in lines:
        if not isinstance(line, str):
            raise TypeError(f"expected str, got {type(line).__name__}")
    return propagate_sgr([_exact(line) for line in lines])


def _align_twin(name):
    def twin(*args, **kwargs):
        if len(args) > 3:
            raise TypeError(f"{name}() takes 3 positional arguments but {len(args)} were given")
        text, dest, fill, mode, wide, term = _parse(
            "Un|OOOO", "text dest_width fillchar control_codes ambiguous_width term_program", args, kwargs,
            None, 0, " ", None, 1, False)
        if mode is not None and not isinstance(mode, str):
            raise TypeError("control_codes must be a string")
        if any("\ud800" <= c <= "\udfff" for c in text + str(fill)):
            from . import align
            return getattr(align, name)(text, dest, fill, control_codes=mode, ambiguous_width=wide, term_program=term)
        text, rest = _exact(text), dict(control_codes=_mode(mode), ambiguous_width=_wide(wide), term_program=_term(term))
        if isinstance(fill, str) and len(fill) == 1:
            return globals()[name](text, dest, _exact(fill), **rest)
        pad = len(ljust(text, dest, **rest)) - len(text)
        left = {"ljust": 0, "rjust": pad, "center": pad // 2 + (pad & dest & 1)}[name]
        return fill * left + text + fill * (pad - left)
    return twin


def _breaks_twin(*args, **kwargs):
    text, hyphens = _parse("U|p:line_breaks", "text hyphens", args, kwargs, None, 1)
    return line_breaks(_exact(text), bool(hyphens))


def _clip_twin(*args, **kwargs):
    text, start, end, fill, tab, wide, sgr, mode, term = _parse(
        "U|nn$OiOpOO", "text start end fillchar tabsize ambiguous_width propagate_sgr control_codes term_program",
        args, kwargs, None, 0, -1, " ", 8, 1, 1, None, False)
    if start < 0 or end < 0:
        raise ValueError("clip() requires non-negative start and end; normalize them in Python before calling")
    if not isinstance(fill, str):
        raise TypeError("fillchar must be a string")
    if len(fill) != 1:
        return None
    return clip(_exact(text), start, end, fillchar=_exact(fill), tabsize=max(tab, 0), ambiguous_width=_wide(wide),
                propagate_sgr=bool(sgr), control_codes=_mode(mode), term_program=_term(term))


strip_sequences = _builtin("strip_sequences", "strip", _strip_twin, "text", "The text without escape sequences.")
propagate_sgr = _builtin("propagate_sgr", "propagate", _propagate_twin, "lines",
                         "Makes each line start and end with its own colour sequences.")
_align = "text dest_width fillchar control_codes ambiguous_width term_program"
ljust = _builtin("ljust", "align", _align_twin("ljust"), _align, "Pads text on the right to a width in columns.")
rjust = _builtin("rjust", "align", _align_twin("rjust"), _align, "Pads text on the left to a width in columns.",
                 first=True)
center = _builtin("center", "align", _align_twin("center"), _align, "Pads text on both sides to a width in columns.",
                  first=False)
line_breaks = _builtin("line_breaks", "breaks", _breaks_twin, "text hyphens",
                       "Where a line may end, as (index, mandatory) pairs.")
clip = _builtin("clip", "clip_c", _clip_twin,
                "text start end fillchar tabsize ambiguous_width propagate_sgr control_codes term_program",
                "The columns start..end of text; None if the text needs the general function in _clip.")
del _align
