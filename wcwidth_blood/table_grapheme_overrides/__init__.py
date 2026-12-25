"""Clusters that a terminal measures its own way."""
import importlib
import importlib.util
import sys
from functools import lru_cache

from .._tables import clusters as _clusters, table as _table
from ._registry import _REGISTRY


class _Finder:
    """Makes the modules `_known_<hash>`, one for each set in the library."""

    @staticmethod
    def find_spec(name, path=None, target=None):
        package, _, key = name.rpartition("._known_")
        if package == __name__ and key in _table("grapheme_overrides.sets"):
            return importlib.util.spec_from_loader(name, _Finder)
        return None

    @staticmethod
    def create_module(spec):
        return None

    @staticmethod
    def exec_module(module):
        sets = _table("grapheme_overrides.sets")
        module.GRAPHEMES = _clusters(sets.index(module.__name__.rpartition("_known_")[2]))


if not any(getattr(f, "_wcwidth_blood", None) == __name__ for f in sys.meta_path):
    _Finder._wcwidth_blood = __name__
    sys.meta_path.append(_Finder)


@lru_cache(maxsize=32)
def get(term_canonical):
    """The dict from cluster to width for a terminal; empty when it has none."""
    try:
        return importlib.import_module("._known_" + _REGISTRY[term_canonical], __name__).GRAPHEMES
    except (KeyError, ImportError):
        return {}
