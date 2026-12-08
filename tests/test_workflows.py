"""The workflows of .github/workflows/ keep a promise that no run of CI checks.

An action called by tag runs whatever commit the tag points to that day: every action
is pinned to a commit, with its version in a comment for the reader and for Dependabot.
GitHub refuses a run that calls an action by tag (a setting of the repository); this
test says so before the push.
"""

from pathlib import Path
import re

import pytest
from tools import ROOT

WORKFLOWS: list[Path] = sorted((ROOT / ".github" / "workflows").glob(pattern="*.yml"))
USES: re.Pattern[str] = re.compile(
    pattern=r"\s*(?:- )?uses: (?P<action>\S+)@(?P<ref>\S+?)(?: # (?P<version>\S+))?"
)


def actions_of(workflow: Path) -> list[re.Match[str]]:
    """Each `uses:` line of a workflow: the action, what it is pinned to, its comment."""
    lines: list[str] = workflow.read_text(encoding="utf-8").splitlines()
    called: list[str] = [
        line for line in lines if re.match(pattern=r"\s*(- )?uses: [^.]", string=line)
    ]
    found: list[re.Match[str]] = [
        match for line in called if (match := USES.fullmatch(string=line))
    ]
    assert len(found) == len(called), f"{workflow.name}: a `uses:` line was not read"
    return found


def test_the_workflows_are_found() -> None:
    assert WORKFLOWS, "no workflow found in .github/workflows/"


@pytest.mark.parametrize(
    argnames="workflow", argvalues=WORKFLOWS, ids=lambda workflow: workflow.name
)
def test_every_action_is_pinned_to_a_commit(workflow: Path) -> None:
    for used in actions_of(workflow=workflow):
        where: str = f"{workflow.name}: {used['action']}"
        assert re.fullmatch(pattern=r"[0-9a-f]{40}", string=used["ref"]), (
            f"{where} is pinned to '{used['ref']}', not to a commit hash"
        )
        assert re.fullmatch(pattern=r"v?\d+(\.\d+)*", string=used["version"] or ""), (
            f"{where} has no version in a comment after its hash"
        )
