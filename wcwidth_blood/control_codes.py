"""Control characters by what a terminal does with them."""


def _chars(*ranges):
    return frozenset(chr(c) for lo, hi in ranges for c in range(lo, hi + 1))


ILLEGAL_CTRL = _chars((1, 6), (16, 26), (28, 31), (127, 159))
VERTICAL_CTRL = _chars((10, 12))
HORIZONTAL_CTRL = _chars((8, 9), (13, 13))
ZERO_WIDTH_CTRL = _chars((0, 0), (7, 7), (14, 15))
ALL_CTRL = _chars((0, 31), (127, 159))
