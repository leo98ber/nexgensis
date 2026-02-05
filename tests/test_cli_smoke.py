from __future__ import annotations

import sys
from contextlib import redirect_stdout
from io import StringIO

import pytest

from fastbox.entrypoints.cli import main


@pytest.mark.parametrize("scenario", ["basic", "midday"])
def test_cli_main_runs_for_scenarios(scenario: str) -> None:
    argv_backup = sys.argv
    try:
        sys.argv = [argv_backup[0], "--scenario", scenario]
        buf = StringIO()
        with redirect_stdout(buf):
            main()
        output = buf.getvalue()
        assert "FastBox" in output or "SCENARIO" in output
    finally:
        sys.argv = argv_backup
