"""Runs the test suite of wcwidth against wcwidth-blood: python tests/original_suite.py SOURCE [pytest arguments]

SOURCE is the unpacked source distribution of wcwidth 0.9.6. A temporary folder gets its tests, and this package under
the name `wcwidth`.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

source, *more = sys.argv[1:]
source = pathlib.Path(source).resolve()
package = pathlib.Path(__file__).resolve().parents[1] / "wcwidth_blood"
with tempfile.TemporaryDirectory() as folder:
    for name in ("tests", "libwcwidth"):
        shutil.copytree(source / name, pathlib.Path(folder, name))
    for name in ("setup.py", "pyproject.toml"):
        shutil.copy(source / name, folder)
    shutil.copytree(package, pathlib.Path(folder, "wcwidth"), ignore=shutil.ignore_patterns("__pycache__"))
    sys.exit(subprocess.run(
        [sys.executable, "-m", "pytest", "-c", os.devnull, "--rootdir=.", "-p", "no:cacheprovider", "-q",
         "--ignore=tests/test_check_release.py", "tests", *more], cwd=folder, env={**os.environ, "PYTHONPATH": folder}
    ).returncode)
