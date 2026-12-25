"""Terminal escape sequences. The functions are Blood; the patterns are part of the module's interface."""
import re

from ._native import builtin as _builtin, exact as _exact
from ._wcwidth_c import strip_sequences
from .sgr_state import _SGR_PATTERN

_END = r"(?:\x07|\x1b\\)"
_BODY = r"[^\x07\x1b]*"
TEXT_SIZING_PATTERN = re.compile(rf"\x1b\]66;([^;\x07\x1b]*)(?:;({_BODY}))?(\x07|\x1b\\)")
ZERO_WIDTH_PATTERN = re.compile("|".join((
    r"\x1b\[[\x30-\x3f]*[\x20-\x2f]*[\x40-\x7e]",                        # CSI
    *(rf"\x1b{start}{_BODY}{_END}" for start in (r"\]", "_", "P", r"\^")),  # OSC, APC, DCS, PM
    r"\x1b[()](?s:.)",                                                   # a character set
    r"\x1b[\x20-\x2f]+[\x30-\x7e]", r"\x1b[\x40-\x5f]", r"\x1b[\x30-\x3f]", r"\x1b[\x60-\x7e]")))
CURSOR_RIGHT_SEQUENCE = re.compile(r"\x1b\[(\d*)C")
CURSOR_LEFT_SEQUENCE = re.compile(r"\x1b\[(\d*)D")
CURSOR_HPA_SEQUENCE = re.compile(r"\x1b\[(\d*)G")
CURSOR_MOVEMENT_SEQUENCE = re.compile(r"\x1b\[(\d*)[CDG]")
_HORIZONTAL_CURSOR_MOVEMENT = re.compile(r"[\x08\r]|\x1b\[(\d*)[CDG]")
# What changes the screen in a way that text alone does not tell.
INDETERMINATE_EFFECT_SEQUENCE = re.compile("|".join(f"(?:{p})" for p in (
    r"\x1b\[\d+;\d+[rH]", r"\x1b\[\d*[KJHABPML@STd]", r"\x1b\[\d+X", r"\x1b\[\?(?:1049|47)[hl]", r"\x1b[8DMc]")))


def _twin(text):
    if not isinstance(text, str):
        return [(text, False)] if len(text) else []
    return _sequences(_exact(text))


_sequences = _builtin("sequences", "sequences", _twin, "text")


def iter_sequences(text):
    """Yields `(piece, is_sequence)` for each escape sequence and the text between them."""
    yield from _sequences(text)
