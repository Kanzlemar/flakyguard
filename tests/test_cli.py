import io
import sys
from contextlib import redirect_stdout

# Ensure the src directory is on sys.path for import
sys.path.append("src")

from flakyguard import cli

JUNIT_RUN1 = """<?xml version='1.0'?>
<testsuite name='suite'>
  <testcase classname='SampleTest' name='testA' />
  <testcase classname='SampleTest' name='testB' />
</testsuite>
"""

JUNIT_RUN2 = """<?xml version='1.0'?>
<testsuite name='suite'>
  <testcase classname='SampleTest' name='testA'>
    <failure message='flaky' />
  </testcase>
  <testcase classname='SampleTest' name='testB'>
    <failure message='flaky' />
  </testcase>
</testsuite>
"""


def _write_report(tmp_path, filename, content):
    p = tmp_path / filename
    p.write_text(content)
    return str(p)


def test_cli_top_limits_output(tmp_path):
    # Create two runs with two flaky tests
    r1 = _write_report(tmp_path, "run1.xml", JUNIT_RUN1)
    r2 = _write_report(tmp_path, "run2.xml", JUNIT_RUN2)

    # Without --top: both flaky tests should be listed
    f = io.StringIO()
    with redirect_stdout(f):
        exit_code = cli.main([r1, r2])
    out = f.getvalue().splitlines()
    test_lines = [ln for ln in out if "testA" in ln or "testB" in ln]
    assert len(test_lines) == 2
    assert exit_code == 0

    # With --top 1: only one flaky test should be listed
    f = io.StringIO()
    with redirect_stdout(f):
        exit_code = cli.main([r1, r2, "--top", "1"])
    out = f.getvalue().splitlines()
    test_lines = [ln for ln in out if "testA" in ln or "testB" in ln]
    assert len(test_lines) == 1
    assert exit_code == 0
