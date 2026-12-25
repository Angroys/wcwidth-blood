"""Text in another size (OSC 66)."""
from typing import NamedTuple

from ._native import builtin as _builtin, exact as _exact
from ._wcswidth import wcswidth as _wcswidth


class _FieldMeta(NamedTuple):
    name: str
    low: int
    high: int
    default: int


TEXT_FIELD_MAPPING = {
    "s": _FieldMeta("scale", 1, 7, 1),
    "w": _FieldMeta("width", 0, 7, 0),
    "n": _FieldMeta("numerator", 0, 15, 0),
    "d": _FieldMeta("denominator", 0, 15, 0),
    "v": _FieldMeta("vertical_align", 0, 2, 0),
    "h": _FieldMeta("horizontal_align", 0, 2, 0),
}


def _sizing_twin(raw, mode):
    return _sizing(_exact(raw), mode)


_sizing = _builtin("sizing", "sizing", _sizing_twin)


def _refuse(raw):
    """Raises what is wrong with settings that strict reading refuses."""
    for part in raw.split(":"):
        key, equals, value = part.partition("=")
        if not equals:
            raise ValueError(f"Expected '=' in text sizing parameter (key=val), got {part!r} in OSC 66 sequence, {raw!r}")
        field = TEXT_FIELD_MAPPING.get(key)
        if field is None:
            raise ValueError(f"Unknown text sizing field '{key}' in OSC 66 sequence, {raw!r}")
        try:
            number = int(value)
        except ValueError as exc:
            raise ValueError(f"Illegal text sizing value '{value}' in OSC 66 sequence, {raw!r}: {exc}") from exc
        if not field.low <= number <= field.high:
            raise ValueError(f"Out of bounds text sizing value '{value}' in OSC 66 sequence, {raw!r}: "
                             f"allowed range for '{key}' ({field.name}) is {field.low} to {field.high}")


class TextSizingParams(NamedTuple):
    """The settings of sized text."""

    scale: int = 1
    width: int = 0
    numerator: int = 0
    denominator: int = 0
    vertical_align: int = 0
    horizontal_align: int = 0

    def __repr__(self):
        given = (f"{f.name}={v}" for f, v in zip(TEXT_FIELD_MAPPING.values(), self) if v != f.default)
        return f"{type(self).__name__}({', '.join(given)})"

    def make_sequence(self):
        """The settings as they stand in a sequence, without defaults."""
        return ":".join(f"{key}={v}" for (key, f), v in zip(TEXT_FIELD_MAPPING.items(), self) if v != f.default)

    @classmethod
    def from_params(cls, raw, control_codes="parse"):
        """Reads settings. Wrong ones are left out or brought into range; `'strict'` raises ValueError."""
        if not raw:
            return cls()
        strict = control_codes == "strict"
        found = _sizing(raw, "strict" if strict else "parse")
        if found is None:
            _refuse(raw)
            found = _sizing(raw, "parse")
        return cls(*found)


class TextSizing(NamedTuple):
    """Sized text: its settings, the text and the ending."""

    params: TextSizingParams
    text: str
    terminator: str

    @classmethod
    def from_match(cls, match, control_codes="parse"):
        """From a match of `TEXT_SIZING_PATTERN`."""
        raw, text, terminator = match.group(1, 2, 3)
        return cls(TextSizingParams.from_params(raw, control_codes), text or "", terminator)

    def display_width(self, ambiguous_width=1):
        """The columns it takes."""
        cells = self.params.width if self.params.width > 0 else max(_wcswidth(self.text, None, "auto", ambiguous_width), 0)
        return self.params.scale * cells

    def make_sequence(self):
        """The whole sequence."""
        return f"\x1b]66;{self.params.make_sequence()};{self.text}{self.terminator}"
