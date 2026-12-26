# wcwidth-blood: a wcwidth alternative in Blood for Python terminal text width

wcwidth-blood is an independent rewrite of [wcwidth](https://github.com/jquast/wcwidth) 0.9.6 in the [Blood](https://github.com/anomalyco/blood) language that measures terminal column widths and cuts, pads, and folds text by columns. It gives Python users on Apple silicon Macs a drop-in module with the names, arguments, defaults, results, and errors of the original by Jeff Quast and others (MIT, see `LICENSE`). It is not affiliated with the original project and runs only on macOS 15 or later with Apple silicon, with no pure-Python fallback.

```python
from wcwidth_blood import wcswidth, width, wrap
wcswidth("コンニチハ")            # 10
width("\x1b[31mred\x1b[0m")       # 3
```

Part of [Mac on Blood](https://github.com/Angroys/mac-on-blood), a collection of open source tools and Python libraries rebuilt in Blood.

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

## Questions

### Can wcwidth-blood replace wcwidth in existing Python projects?

It works as a drop-in module for `import wcwidth` on Apple silicon Macs running macOS 15 or later, where 2,028 of the original tests pass and 7 fail on the switch between C and Python code. It cannot replace wcwidth on Linux, Windows, PyPy, free-threaded Python, or code that relies on `WCWIDTH_PYTHON=1`, because those raise `ImportError` or have no pure-Python fallback. There are also edge-case differences in `clip` size limits, escape sequence numbers past 10**17, `wrap`, and some wrong-type error messages.

### How do I switch back to the original wcwidth after installing wcwidth-blood?

Set `BLOOD_OFF=wcwidth` in your environment to use the original wcwidth for one run if it is installed. Run `pip uninstall wcwidth-blood` to bring the original package back.

### How fast is wcwidth-blood compared to wcwidth?

In benchmarks measured by this project on Python 3.13 with an Apple silicon Mac, `wrap` on 100,000 characters took 7.96 ms compared to 60.9 ms for wcwidth, and `wcswidth` on 100,000 Japanese characters took 0.198 ms compared to 0.434 ms. Shorter or uncached calls can be slower here: `wcswidth` on 11 ASCII characters took 0.000065 ms versus 0.000052 ms, and `iter_graphemes` on 100,000 characters took 2.19 ms versus 1.54 ms. Peak memory on 100,000 characters measured by this project was 32 MB compared to 52 MB for the original.
