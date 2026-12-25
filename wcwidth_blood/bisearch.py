"""Search in a table of ranges."""
from bisect import bisect_right as _bisect_right


def bisearch(ucs, table):
    """1 if `ucs` is in one of the sorted `(first, last)` ranges of `table`, else 0."""
    if ucs < table[0][0]:
        return 0
    return int(ucs <= table[_bisect_right(table, (ucs, float("inf"))) - 1][1])
