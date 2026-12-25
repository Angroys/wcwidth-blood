# wcwidth-blood

[wcwidth](https://github.com/jquast/wcwidth) 0.9.6 rewritten in the [Blood](https://github.com/anomalyco/blood)
language: how many columns text takes in a terminal, and cutting, padding and folding text by columns. The names,
arguments, defaults, results and errors are those of the original, by Jeff Quast and others (MIT, see `LICENSE`).

```python
from wcwidth_blood import wcswidth, width, wrap
wcswidth("コンニチハ")            # 10
width("\x1b[31mred\x1b[0m")       # 3
```

## Install

Needs a Mac with Apple silicon, macOS 15 or later. No compiler, no Blood and no setup. Download the `.whl` file from the
[latest release](../../releases/latest), then:

```sh
pip install wcwidth_blood-0.9.6-py3-none-macosx_15_0_arm64.whl
```

Your code stays the same: `import wcwidth` now uses this version, whether or not the original is installed.

- `BLOOD_OFF=wcwidth` in the environment uses the original for one run, if it is installed.
- `pip uninstall wcwidth-blood` brings the original back.

The original's own tests, run on the installed package with `import wcwidth` unchanged: 2,028 pass; 7 fail that pass with the original, all about its switch between C and Python code.
In one mixed task with equal results it took 0.0132 ms, the original 0.0218 ms, with a peak memory of 26 MB against 48 MB
(fastest runs, Python 3.13, M4 Mac). More cases, also slower ones, are under the measurements below.

## What works

The whole public interface, and all modules of the original: `wcwidth`, `wcswidth`, `wcstwidth`, `width`,
`iter_sequences`, `iter_graphemes`, `iter_graphemes_reverse`, `grapheme_boundary_before`, `iter_line_breaks`, `ljust`,
`rjust`, `center`, `wrap`, `clip`, `strip_sequences`, `propagate_sgr`, `list_versions`, `list_term_programs`,
`Hyperlink`, `HyperlinkParams`, `TextSizing`, `TextSizingParams`, `SequenceTextWrapper`, and the tables.

The work is done in `blood/`. Python holds the classes, the regular expressions that are part of the interface, some
lookups in tables, and the first splitting of `wrap(line_break="ascii")`, which is the standard library's `textwrap`.

## What is missing or different

- No version without the native library: `WCWIDTH_PYTHON=1` has no effect. On PyPy, free-threaded Python, Linux and
  Windows the import raises `ImportError`.
- A number past 10**17 in an escape sequence raises `OverflowError` where the original's Python code would count on.
- `clip` raises `MemoryError` for a result past 67 million characters, or 8 million columns when text overwrites itself.
- `ESC [0G` followed by a move to the right: the original's C code overflows and gives 2147483647; this gives the
  real column.
- `wrap` gives a result for some texts of only spaces and sequences, for which the original raises `IndexError`.
- Some messages for arguments of a wrong type have other words, and in a few cases another exception type.

## Tests

- `python tests/original_suite.py SOURCE`: the original's own suite. 2,037 pass, 6 fail, 13 are skipped (the original:
  2,043 pass, 13 skipped, because the Unicode test files are not in the source distribution). Five of the 6 check the
  fallback to pure Python, one which internal function `clip` calls.
- `python tests/compare_width.py`, `tests/compare_rest.py`, `tests/compare_arguments.py`: against the original.

## Measurements

`bench.py`, Python 3.13, CPU time in ms on a busy Apple silicon Mac, median of 7 to 15 runs; the original with its C
extension. Full list in `bench.txt`.

| Case | wcwidth | wcwidth-blood |
|---|---:|---:|
| `wcswidth`, 11 ASCII characters | 0.000052 | 0.000065 |
| `wcswidth`, 100,000 Japanese characters | 0.434 | 0.198 |
| `wcwidth`, 5,000 characters not in its cache | 0.409 | 0.664 |
| `width`, 100,000 characters with colours | 0.438 | 0.353 |
| `iter_graphemes`, 100,000 characters | 1.54 | 2.19 |
| `strip_sequences`, 100,000 characters | 0.187 | 0.138 |
| `wrap`, 100,000 characters | 60.9 | 7.96 |

In the original `wrap` is Python code; the other rows are C. The shortest calls are slower here; the guard that a
Blood function sets up on each call, to turn a trap into an exit, is a likely part of that. Peak memory of a process that imports the package and uses it on 100,000
characters: 52 MB with the original, 32 MB with this one.
