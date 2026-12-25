"""Loads _core.dylib, which is written in Blood (see ../blood), as Python built-in functions.

Blood handles the usual calls by itself. For any other call (wrong types, missing arguments, a subclass of `str`, large
numbers) it calls the function's twin below, which raises what the original raises or tidies the arguments.
"""
import ctypes as C
import os
import sys
import sysconfig
from operator import index as _index

if (sys.implementation.name != "cpython" or C.sizeof(C.c_void_p) != 8 or sys.platform != "darwin"
        or sysconfig.get_config_var("Py_GIL_DISABLED") or bytes.__basicsize__ != 33):
    raise ImportError("wcwidth-blood needs a standard 64-bit CPython on macOS")

_lib = C.PyDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_core.dylib"))
_api = C.pythonapi


def _address(f):
    return C.cast(f, C.c_void_p).value


def _layout():
    """Where a `str` keeps its flags and its text: it differs between Python versions."""
    ascii_at, wide_at = sys.getsizeof("a") - 2, sys.getsizeof(chr(256)) - 4
    # A flags word holds, from some bit on: the kind (3 bits), "compact" and "ASCII only".
    samples = ("a", 1 | 8 | 16), (chr(233), 1 | 8), (chr(256), 2 | 8), (chr(65536), 4 | 8)
    for shift in range(24):
        if all(C.c_uint32.from_address(id(s) + 32).value >> shift & 31 == flags for s, flags in samples):
            for s, unit in ("ab", C.c_uint8), (chr(256) + chr(8364), C.c_uint16), (chr(65536) + "x", C.c_uint32):
                at = id(s) + (ascii_at if s.isascii() else wide_at)
                if [unit.from_address(at + i * C.sizeof(unit)).value for i in (0, 1)] != [ord(c) for c in s]:
                    break
            else:
                return shift, ascii_at, wide_at
    raise ImportError("wcwidth-blood does not know how this Python stores text")


class _Member(C.Structure):
    _fields_ = [("name", C.c_char_p), ("meth", C.c_void_p), ("flags", C.c_int), ("doc", C.c_char_p)]


class _Slot(C.Structure):
    _fields_ = [("slot", C.c_int), ("pfunc", C.c_void_p)]


class _Spec(C.Structure):
    _fields_ = [("name", C.c_char_p), ("basicsize", C.c_int), ("itemsize", C.c_int), ("flags", C.c_uint),
                ("slots", C.POINTER(_Slot))]


_MODULE = "wcwidth_blood._wcwidth_c"
_kept = []


def _iterator(name, step):
    slots = (_Slot * 5)(
        _Slot(52, _address(_lib.wc_iter_free)), _Slot(62, _address(_api.PyObject_SelfIter)),
        _Slot(63, _address(step)), _Slot(0, None))
    spec = _Spec(name, 88, 0, 1 << 18 | (1 << 7 if sys.version_info >= (3, 10) else 0), slots)
    _kept.extend((slots, spec))
    make = C.PyDLL(None).PyType_FromSpec
    make.argtypes, make.restype = [C.c_void_p], C.py_object
    return make(C.addressof(spec))


_forward = _iterator(b"wcwidth_blood._wcwidth_c._grapheme_iterator", _lib.wc_iter_next)
_backward = _iterator(b"wcwidth_blood._wcwidth_c._grapheme_reverse_iterator", _lib.wc_iter_previous)

_digit = getattr(_api, "_PyUnicode_ToDecimalDigit", None)
_ids = (*_layout(), _address(_digit) if _digit else 1, id(str), id(int), id(_forward), id(_backward), id(list), id(tuple), id(None),
        id(True), id(False), id(1), id(2))
_words = [sys.intern(s) for s in ("parse", "strict", "ignore")]
_functions = [_address(getattr(_api, name)) for name in (
    "PyObject_Vectorcall PyLong_FromLongLong PyLong_AsLongLong PyErr_Occurred PyErr_Clear Py_IncRef Py_DecRef "
    "PyUnicode_FromKindAndData PyUnicode_New PyUnicode_Fill PyUnicode_CopyCharacters PyUnicode_Substring "
    "PyList_New PyList_SetItem PyTuple_New PyTuple_SetItem PyDict_New PyDict_SetItem getenv PyObject_Malloc PyObject_Init PyObject_Free").split()]
_new = C.PyDLL(None).PyCFunction_NewEx
_new.argtypes, _new.restype = [C.c_void_p, C.py_object, C.c_void_p], C.py_object


def _fail(kind, text, pos, n, col):
    """Raises the exception for work that Blood stopped."""
    if kind == 1:
        raise ValueError(f"Indeterminate cursor sequence at position {pos}, {text!r}")
    if kind == 2:
        raise ValueError(f"Indeterminate horizontal position at position {pos}, {text!r} (absolute column unknown)")
    if kind == 3:
        raise ValueError(f"Cursor left movement at position {pos} would move {n} cells left from column {col}, "
                         "exceeding string start")
    if kind == 4:
        raise ValueError(f"Illegal control character {ord(text):#x} at position {pos}")
    if kind == 5:
        raise ValueError(f"Vertical movement character {ord(text):#x} at position {pos}")
    if kind == 6:
        raise ValueError(f"Horizontal movement character \\r at position {pos}: indeterminate starting column")
    if kind == 7:
        int(text)
        raise OverflowError("wcwidth-blood does not take numbers past 10**17 in an escape sequence")
    if kind == 8:
        from .text_sizing import TextSizingParams
        TextSizingParams.from_params(text, "strict")
    if kind == 9:
        raise OverflowError("wcwidth-blood does not count columns past 10**18")
    if kind == 10:
        raise ValueError("placeholder too large for max width")
    if kind == 12:
        raise MemoryError("the result would be too long")
    raise SystemError("wcwidth-blood stopped for an unknown reason")


def _no_twin(*args, **kwargs):
    raise TypeError("wrong arguments")


_ITSELF = 1 + 10 + len(_ids) + 3 + 2 + 1


def builtin(name, entry, twin=_no_twin, keywords="", doc=None, first=None, second=None):
    """The Python function for the Blood function `wc_<entry>`; `keywords` are its arguments in order."""
    names = [id(sys.intern(k)) for k in keywords.split()]
    table = (id(twin), *names, *(0,) * (10 - len(names)), *_ids, *map(id, _words),
             id(first) if first is not None else 0, id(second) if second is not None else 0, id(_fail), 0, *_functions)
    cells = (C.c_uint64 * (len(table) + 4))(0, 0, 0, 0, *table)
    if entry == "graphemes":  # an iterator needs the table after the call: it uses this copy
        cells[4 + _ITSELF] = C.addressof(cells)
    member = _Member(name.encode(), _address(getattr(_lib, "wc_" + entry)), 0x82, doc.encode() if doc else None)
    _kept.extend((cells, member, twin, first, second, keywords.split()))
    return _new(C.addressof(member), bytes(cells)[32:], id(_MODULE))


_parse_args = _api.PyArg_ParseTupleAndKeywords
_parse_args.argtypes, _parse_args.restype = [C.py_object, C.py_object, C.c_char_p, C.c_void_p], C.c_int


def parse(form, names, args, kwargs, *defaults):
    """The arguments of a call as CPython reads them for `form`; raises what CPython raises."""
    names = names.split()
    words = (C.c_char_p * (len(names) + 1))(*(n.encode() for n in names), None)
    kinds = {"O": C.py_object, "U": C.py_object, "n": C.c_ssize_t, "i": C.c_int, "p": C.c_int}
    cells = [kinds[k](v) for k, v in zip((c for c in form.split(":")[0] if c in kinds), defaults)]
    _parse_args(args, kwargs, form.encode(), C.addressof(words), *(C.byref(c) for c in cells))
    return [c.value for c in cells]


def exact(text):
    """A `str` that is no instance of a subclass."""
    if type(text) is str:
        return text
    if not isinstance(text, str):
        text.isascii(), text.isprintable()  # raises, as in the original
    return str.__str__(text)


def tidy_wide(value):
    return min(max(_index(value), 1), 2)


def tidy_term(value):
    """`term_program` in the form Blood reads."""
    if value is None or value is True or value is False:
        return value
    if value and not isinstance(value, str):
        raise AttributeError(f"{type(value).__name__!r} object has no attribute 'strip'")
    return exact(value or "")


def tidy_mode(value):
    if value is None:
        return "parse"
    if not isinstance(value, str):
        raise TypeError("control_codes must be a string")
    return next((w for w in _words if w == value), "parse")
