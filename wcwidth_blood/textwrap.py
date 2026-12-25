"""Folding text into lines."""
import secrets
import textwrap
from math import ceil as _ceil, floor as _floor

from ._constants import _clamp_ambiguous_width
from ._native import builtin as _builtin, exact as _exact, tidy_term as _term
from ._width import width as _width_of
from .escape_sequences import _sequences
from .sgr_state import propagate_sgr as _propagate_sgr


def _split_twin(text, hyphens, chunks=None):
    if chunks is None:
        return _split_text(_exact(text), bool(hyphens))
    return _split_text(_exact(text), bool(hyphens), [_exact(chunk) for chunk in chunks])


def _whole(number, to):
    return int(to(min(number, 2**62)))


def _fold_twin(chunks, settings):
    width, lines, first, rest, mark, drop, long, hyphens, unicode, mode, tab, wide, term, name = settings
    return _fold([_exact(c) for c in chunks], (
        _whole(width, _floor), lines if lines is None else max(_whole(lines, _ceil), 0), _exact(first), _exact(rest),
        _exact(mark), drop, long, hyphens, unicode, mode, int(min(max(tab, 0), 2**31 - 1)), wide, term, name))


_split_text = _builtin("split", "split", _split_twin)
_bare = _builtin("bare", "bare", lambda text: _bare(_exact(text)))
_fold = _builtin("fold", "fold", _fold_twin)


class SequenceTextWrapper(textwrap.TextWrapper):
    """A `textwrap.TextWrapper` that counts columns, keeps escape sequences and breaks lines by the Unicode rules."""

    def __init__(self, width=70, *, control_codes="parse", tabsize=8, ambiguous_width=1, term_program=False,
                 line_break="unicode", **kwargs):
        super().__init__(width=width, **kwargs)
        if line_break not in ("unicode", "ascii"):
            raise ValueError(f"invalid line_break {line_break!r} (must be 'unicode' or 'ascii')")
        self.control_codes = control_codes
        self.tabsize = tabsize
        self.ambiguous_width = ambiguous_width
        self.term_program = term_program
        self.line_break = line_break

    @staticmethod
    def _next_hyperlink_id():
        return secrets.token_hex(4)

    def _width(self, text):
        return _width_of(text, control_codes=self.control_codes, tabsize=self.tabsize,
                         ambiguous_width=self.ambiguous_width, term_program=self.term_program)

    def _munge_whitespace(self, text):
        text = super()._munge_whitespace(text)
        if self.replace_whitespace and self.line_break == "unicode":
            for c in "\x85\u2028\u2029":
                text = text.replace(c, " ")
        return text

    def _split(self, text):
        if self.line_break == "ascii":
            return _split_text(text, True, super()._split(_bare(text)))
        return _split_text(text, bool(self.break_on_hyphens))

    def _wrap_chunks(self, chunks):
        if self.width <= 0:
            raise ValueError("invalid width %r (must be > 0)" % self.width)
        mode = next((m for m in ("parse", "strict", "ignore") if m == self.control_codes), None)
        return _fold(chunks, (
            self.width, self.max_lines, self.initial_indent, self.subsequent_indent, self.placeholder,
            bool(self.drop_whitespace), bool(self.break_long_words), bool(self.break_on_hyphens),
            self.line_break == "unicode", mode, self.tabsize, _clamp_ambiguous_width(self.ambiguous_width),
            _term(self.term_program), self._next_hyperlink_id))


def wrap(text, width=70, *, control_codes="parse", tabsize=8, expand_tabs=True, replace_whitespace=True,
         ambiguous_width=1, term_program=False, line_break="unicode", initial_indent="", subsequent_indent="",
         fix_sentence_endings=False, break_long_words=True, break_on_hyphens=True, drop_whitespace=True,
         max_lines=None, placeholder=" [...]", propagate_sgr=True):
    """Folds text into a list of lines of at most `width` columns.

    The arguments are those of `textwrap.wrap` and of `width()`. `line_break='ascii'` breaks where `textwrap` does. A
    link over several lines is closed and opened again on each, and with `propagate_sgr` so are colours.
    """
    lines = SequenceTextWrapper(
        width=width, control_codes=control_codes, tabsize=tabsize, expand_tabs=expand_tabs,
        replace_whitespace=replace_whitespace, ambiguous_width=ambiguous_width, term_program=term_program,
        line_break=line_break, initial_indent=initial_indent, subsequent_indent=subsequent_indent,
        fix_sentence_endings=fix_sentence_endings, break_long_words=break_long_words,
        break_on_hyphens=break_on_hyphens, drop_whitespace=drop_whitespace, max_lines=max_lines,
        placeholder=placeholder).wrap(text)
    return _propagate_sgr(lines) if propagate_sgr else lines
