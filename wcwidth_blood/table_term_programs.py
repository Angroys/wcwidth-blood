"""The names of terminals."""
from ._tables import lazy as _lazy, table as _table


def _make(name):
    value = _table("term_programs." + name)
    return value if name == "ALIASES" else frozenset(value)


__getattr__, __dir__ = _lazy(__name__, globals(), ("KNOWN_TERMINALS", "ALIASES", "UNDETECTABLE_TERMINALS"), _make)
