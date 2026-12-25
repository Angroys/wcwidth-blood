"""wcwidth-blood: the wcwidth library, rewritten in Blood.

The functions, arguments and results are those of wcwidth 0.9.6 by Jeff Quast and others. See LICENSE.
"""
from . import (_clip, _constants, _wcswidth, _wcwidth, _wcwidth_c, _width, align, control_codes,  # noqa: F401
               escape_sequences, grapheme, hyperlink, linebreak, sgr_state, table_ambiguous, table_grapheme,
               table_grapheme_overrides, table_linebreak, table_mc, table_overrides, table_term_programs, table_vs15,
               table_vs16, table_wide, table_zero, text_sizing, textwrap, unicode_versions)
from . import wcwidth as _wcwidth_module
from ._clip import clip
from .bisearch import bisearch as _bisearch
from .textwrap import SequenceTextWrapper, wrap
from .hyperlink import Hyperlink, HyperlinkParams
from .linebreak import LineBreak, iter_line_breaks
from ._constants import list_term_programs
from .text_sizing import TextSizing, TextSizingParams
from .escape_sequences import iter_sequences
from .unicode_versions import list_versions
from ._wcwidth_c import (center, grapheme_boundary_before, iter_graphemes, iter_graphemes_reverse, ljust,
                         propagate_sgr, rjust, strip_sequences, wcstwidth, wcswidth, width)
from ._wcwidth_c import wcwidth as _c_wcwidth
from ._wcwidth import _wcmatch_version, _wcversion_value, wcwidth

# The name comes from the original: whether its native library is in use. Here it always is.
HAS_C_EXTENSION = True
__all__ = ("wcwidth", "wcswidth", "wcstwidth", "width", "iter_sequences", "iter_graphemes", "iter_graphemes_reverse",
           "grapheme_boundary_before", "iter_line_breaks", "ljust", "rjust", "center", "wrap", "clip",
           "strip_sequences", "list_versions", "list_term_programs", "propagate_sgr", "Hyperlink", "HyperlinkParams",
           "TextSizing", "TextSizingParams")
__version__ = "0.9.6"
_TABLES = {"ZERO_WIDTH": table_zero, "WIDE_EASTASIAN": table_wide, "VS16_NARROW_TO_WIDE": table_vs16,
           "AMBIGUOUS_EASTASIAN": table_ambiguous}


def __getattr__(name):
    if name in _TABLES:
        value = globals()[name] = getattr(_TABLES[name], name)
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted({*globals(), *_TABLES})
