"""The width of one character."""
from functools import lru_cache

from ._wcwidth_c import wcwidth as _c_wcwidth
from .unicode_versions import list_versions as _list_versions

wcwidth = lru_cache(maxsize=1024)(_c_wcwidth)


@lru_cache(maxsize=128)
def _wcversion_value(ver_string):
    """A version as a tuple of numbers."""
    return tuple(int(part) for part in ver_string.split("."))


@lru_cache(maxsize=8)
def _wcmatch_version(given_version):
    """The version used for `given_version`: always the latest."""
    return _list_versions()[-1]
