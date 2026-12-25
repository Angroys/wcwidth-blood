"""Line-break classes (UAX #14)."""
from enum import IntEnum

from ._tables import lazy as _lazy, table as _table

LINEBREAK_UNICODE_VERSION = "18.0.0"
LineBreak = IntEnum("LineBreak", (
    "BK CR LF CM NL SG WJ ZW GL SP ZWJ B2 BA BB HY HH CB CL CP EX IN NS OP QU IS NU PO PR SY AI AK AL AP AS CJ EB EM "
    "H2 H3 HL ID JL JV JT RI SA VF VI XX"), start=0, module=__name__)


def _make(name):
    value = _table("linebreak." + name)
    return tuple((a, b, LineBreak(c)) for a, b, c in value) if name == "LINEBREAK_RANGES" else value


__getattr__, __dir__ = _lazy(__name__, globals(), (
    "LINEBREAK_RANGES", "LINEBREAK_PI_QU", "LINEBREAK_PF_QU", "LINEBREAK_SA_CM", "LINEBREAK_EAST_ASIAN",
    "LINEBREAK_EXT_PICT_CN"), _make)
