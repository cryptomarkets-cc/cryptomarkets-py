"""The programs in examples/: they compile, and with CRYPTOMARKETS_LIVE=1 they run against the API."""
import os
import pathlib
import subprocess
import sys

import pytest

PROGRAMS = sorted((pathlib.Path(__file__).parent.parent / "examples").glob("*/*.py"))
ARGUMENTS = {"delisting_watch.py": ["SOL"], "where_to_buy.py": ["SOL"], "withdrawals_suspended.py": ["SOL"]}


def test_every_folder_has_one_program_and_a_page():
    assert len(PROGRAMS) == 7
    for program in PROGRAMS:
        assert (program.parent / "README.md").read_text(encoding="utf-8").startswith("# ")


@pytest.mark.parametrize("program", PROGRAMS, ids=lambda p: p.name)
def test_compiles_without_dependencies(program):
    source = program.read_text(encoding="utf-8")
    compile(source, str(program), "exec")
    assert "import requests" not in source


@pytest.mark.live
@pytest.mark.skipif(os.environ.get("CRYPTOMARKETS_LIVE") != "1", reason="live API")
@pytest.mark.parametrize("program", [p for p in PROGRAMS if p.name != "newest_announcements.py"], ids=lambda p: p.name)
def test_runs(program):
    run = subprocess.run([sys.executable, str(program), *ARGUMENTS.get(program.name, [])], capture_output=True, text=True, timeout=60)
    if "HTTP Error 429" in run.stderr:
        pytest.skip("the API is busy")
    assert run.returncode in (0, 2), run.stderr
    assert run.stdout.strip()
