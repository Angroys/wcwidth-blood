"""Hyperlinks in a terminal (OSC 8)."""
from typing import NamedTuple

from ._native import builtin as _builtin, exact as _exact
from ._width import width as _width
from .escape_sequences import _sequences


def _link_twin(text):
    return _link(_exact(text))


def _close_twin(text, start):
    return _close(_exact(text), min(max(start, 0), len(text)))


_link = _builtin("link", "link", _link_twin)
_close = _builtin("close", "close", _close_twin)


class HyperlinkParams(NamedTuple):
    """The address, the parameters and the ending of a sequence that opens a link."""

    url: str
    params: str = ""
    terminator: str = "\x07"

    @classmethod
    def parse(cls, seq):
        """Reads a sequence that opens or closes a link; None for any other text."""
        found = _link(seq)
        return found and cls(*found)

    def make_open(self):
        """The sequence that opens the link."""
        return f"\x1b]8;{self.params};{self.url}{self.terminator}"

    def make_close(self):
        """The sequence that closes it."""
        return f"\x1b]8;;{self.terminator}"


class Hyperlink(NamedTuple):
    """A link and its text."""

    params: HyperlinkParams
    text: str

    @classmethod
    def find_close(cls, text, open_end):
        """Where the next closing sequence starts and ends, or `(-1, -1)`."""
        return _close(text, open_end)

    @classmethod
    def parse(cls, text, start=0):
        """The link that starts at `start`; None when there is none, or it does not close."""
        first = next(iter(_sequences(text[start:])), None)
        params = HyperlinkParams.parse(first[0]) if first and first[1] else None
        if params is None:
            return None
        after = max(start if start >= 0 else len(text) + start, 0) + len(first[0])
        end, _ = cls.find_close(text, after)
        return None if end == -1 else cls(params, text[after:end])

    def make_sequence(self):
        """The whole link."""
        return self.params.make_open() + self.text + self.params.make_close()

    def display_width(self, *, control_codes="parse", tabsize=8, ambiguous_width=1):
        """The columns of the text."""
        return _width(self.text, control_codes=control_codes, tabsize=tabsize, ambiguous_width=ambiguous_width)
