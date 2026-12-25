"""The tables are in the Blood library; a table module makes its Python objects when they are first asked for."""
from ._native import builtin as _builtin

table = _builtin("table", "table", keywords="name")
clusters = _builtin("clusters", "clusters", keywords="number")
property_of = _builtin("property_of", "property", keywords="character bit")


def lazy(module, namespace, names, make=table, prefix=None):
    """`__getattr__` and `__dir__` for a module whose `names` are tables."""
    prefix = module.rpartition(".")[2].removeprefix("table_") if prefix is None else prefix

    def get(name):
        if name in names:
            value = make(f"{prefix}.{name}" if make is table else name)
            namespace[name] = value
            return value
        raise AttributeError(f"module {module!r} has no attribute {name!r}")
    return get, lambda: sorted({*namespace, *names})
