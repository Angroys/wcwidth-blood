"""Colours and text styles (SGR sequences)."""
import re
from typing import NamedTuple, Optional, Tuple

from ._native import builtin as _builtin, exact as _exact

_SGR_PATTERN = re.compile(r"\x1b\[([\d;:]*)m")
_SGR_QUICK_CHECK = re.compile(r"\x1b\[[\d;:]*m")
_SGR_RESET = "\x1b[0m"


class _SGRState(NamedTuple):
    """The styles that are on, and the two colours."""

    bold: bool = False
    dim: bool = False
    italic: bool = False
    underline: bool = False
    blink: bool = False
    rapid_blink: bool = False
    inverse: bool = False
    hidden: bool = False
    strikethrough: bool = False
    double_underline: bool = False
    foreground: Optional[Tuple[int, ...]] = None
    background: Optional[Tuple[int, ...]] = None


_SGR_STATE_DEFAULT = _SGRState()
_after = _builtin("style_after", "style_after")
_params = _builtin("style_params", "style_after", first=True)
_text = _builtin("style_text", "style_text")


def _packed(state):
    """A state as Blood holds it: bit k for code k, bit 10 for 21; then the colours."""
    return sum(2 << i for i in range(10) if state[i]), state[10], state[11]


def _unpacked(style):
    on, foreground, background = style
    return _SGRState(*(bool(on & 2 << i) for i in range(10)), foreground, background)


def _sgr_state_is_active(state):
    """Whether any style or colour is on."""
    return any(state[:10]) or state.foreground is not None or state.background is not None


def _sgr_state_to_sequence(state):
    """The sequence that turns a state on; empty for none."""
    return _text(*_packed(state))


def _parse_sgr_params(sequence):
    """The numbers of a sequence: `int`, or a tuple for numbers joined with colons."""
    return _params(0, None, None, _exact(sequence))


def _sgr_state_update(state, sequence):
    """The state after a sequence."""
    return _unpacked(_after(*_packed(state), _exact(sequence)))


def _twin(lines):
    if not lines:
        return list(lines)
    return propagate_sgr([_exact(line) for line in lines])


propagate_sgr = _builtin("propagate_sgr", "propagate", _twin, "lines",
                         "Makes each line start and end with its own colour sequences.", first=True)
