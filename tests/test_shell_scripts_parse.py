# tests/test_shell_scripts_parse.py
"""Every committed shell script must parse.

Why this exists
---------------
Commit 2a3a85e ("Remove the realtime surface") deleted a `case` *pattern* from
`scripts/test_31_endpoints.sh` and left its body behind:

    "POST /v1/images/edits"|…)
      jq -nc '{note:"smoke test …"}'
      ;;
      jq -nc --arg model "$RESPONSES_MODEL" '{model:$model}'   <- orphaned
      ;;

`bash -n` rejects that, so the script could not run at all. Nobody noticed for
four months, because the suite runs Python and nothing ever parsed the shell.

That is the same shape as the route removals this repo keeps getting wrong: the
code goes, a reference stays, and the only thing that would have caught it was a
check nobody had written. `bash -n` is nearly free, so there is no reason to find
out the next one by running it.

This parses only; it does not execute. A script that parses can still be wrong.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

REPO = Path(__file__).resolve().parent.parent


def _scripts() -> list[Path]:
    git = shutil.which("git")
    if git is None:  # pragma: no cover - git is present wherever the suite runs
        return []
    # Fixed argv, no shell, and the only inputs are this repo's own tracked paths.
    out = subprocess.run(  # noqa: S603
        [git, "ls-files", "*.sh"], cwd=REPO, capture_output=True, text=True, check=True
    )
    return [REPO / line for line in out.stdout.split()]


def test_there_are_scripts_to_check() -> None:
    """Guards against the glob silently matching nothing."""
    assert _scripts(), "git ls-files '*.sh' matched nothing — did the scripts move?"


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash not available")
@pytest.mark.parametrize("script", _scripts(), ids=lambda p: p.name)
def test_script_parses(script: Path) -> None:
    bash = shutil.which("bash")
    assert bash  # guaranteed by the skipif above
    # -n parses without executing, so nothing in the script runs.
    result = subprocess.run(  # noqa: S603
        [bash, "-n", str(script)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, (
        f"{script.relative_to(REPO)} is not valid bash, so it cannot run:\n"
        f"{result.stderr.strip()}"
    )
