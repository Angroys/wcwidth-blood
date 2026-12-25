"""Grapheme clusters: what a person sees as one character (UAX #29)."""
from enum import IntEnum

from ._tables import property_of as _property
from ._wcwidth_c import grapheme_boundary_before, iter_graphemes, iter_graphemes_reverse

MAX_GRAPHEME_SCAN = 16
GCB = IntEnum("GCB", "OTHER CR LF CONTROL EXTEND ZWJ REGIONAL_INDICATOR PREPEND SPACING_MARK L V T LV LVT", start=0,
              module=__name__)


def _grapheme_cluster_break(ucs):
    """The Grapheme_Cluster_Break class of a character."""
    return GCB(_property(ucs, 32))


def _find_cluster_start(text, pos):
    """The start of the cluster before `pos`, which is at least 1."""
    return grapheme_boundary_before(text, pos)
