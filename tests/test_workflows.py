"""The workflows of .github/workflows/ keep promises that no run of CI checks.

An action called by tag runs whatever commit the tag points to that day: every action
is pinned to a commit, with its version in a comment for the reader and for Dependabot.
GitHub refuses a run that calls an action by tag (a setting of the repository); this
test says so before the push.

A release is published by a workflow that only runs on a tag: what would stop it, a
check that does not run first or a run that GitHub cancels, is read from the files.
"""

from pathlib import Path
import re

import pytest

from tools import ROOT

FOLDER: Path = ROOT / ".github" / "workflows"
WORKFLOWS: list[Path] = sorted(FOLDER.glob(pattern="*.yml"))
# a workflow or an action of this repository: `$/path` is the file of the commit that is
# running, `./path` the file of the workspace, whatever a step wrote there
LOCAL: re.Pattern[str] = re.compile(pattern=r"\s*(?:- )?uses: (?P<form>\$/|\./)")
USES: re.Pattern[str] = re.compile(
    pattern=r"\s*(?:- )?uses: (?P<action>\S+)@(?P<ref>\S+?)(?: # (?P<version>\S+))?"
)


def actions_of(workflow: Path) -> list[re.Match[str]]:
    """Each `uses:` line that names another repository: the action, its pin, its comment."""
    lines: list[str] = workflow.read_text(encoding="utf-8").splitlines()
    called: list[str] = [
        line
        for line in lines
        if re.match(pattern=r"\s*(- )?uses: ", string=line)
        and not LOCAL.match(string=line)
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


def text_of(name: str) -> str:
    return (FOLDER / name).read_text(encoding="utf-8")


def group_of(name: str) -> str:
    """The concurrency group of a workflow, as written: its expressions are not evaluated."""
    found: re.Match[str] | None = re.search(
        pattern=r"^concurrency:\n(?:  #.*\n)*  group: (?P<group>.+?)(?: +#.*)?$",
        string=text_of(name=name),
        flags=re.MULTILINE,
    )
    assert found, f"{name} has no concurrency group"
    return found["group"]


@pytest.mark.parametrize(
    argnames="workflow", argvalues=WORKFLOWS, ids=lambda workflow: workflow.name
)
def test_a_file_of_the_repository_is_called_from_the_running_commit(
    workflow: Path,
) -> None:
    for line in workflow.read_text(encoding="utf-8").splitlines():
        if local := LOCAL.match(string=line):
            assert local["form"] == "$/", (
                f"{workflow.name}: `{line.strip()}` reads the workspace, write `$/...`"
            )


def test_a_release_waits_for_the_checks_of_ci() -> None:
    assert re.search(
        pattern=r"^  workflow_call:", string=text_of(name="ci.yml"), flags=re.MULTILINE
    ), "ci.yml cannot be called by another workflow"
    release: str = text_of(name="release.yml")
    called: re.Match[str] | None = re.search(
        pattern=r"^  (?P<job>[\w-]+):\n(?:    .*\n)*?    uses: \$/\.github/workflows/ci\.yml$",
        string=release,
        flags=re.MULTILINE,
    )
    assert called, "release.yml does not call ci.yml"
    assert re.search(
        pattern=rf"^    needs: \[?{called['job']}\]?(?: +#.*)?$",
        string=release,
        flags=re.MULTILINE,
    ), f"no job of release.yml waits for the job `{called['job']}`"


def test_the_called_workflow_does_not_take_the_group_of_its_caller() -> None:
    # called by release.yml, ci.yml sees the name of its caller in github.workflow; two
    # equal groups, compared without case, make GitHub cancel the run as a deadlock
    caller: re.Match[str] | None = re.search(
        pattern=r"^name: (?P<name>.+)$",
        string=text_of(name="release.yml"),
        flags=re.MULTILINE,
    )
    assert caller, "release.yml has no name"
    as_called: str = group_of(name="ci.yml").replace(
        "${{ github.workflow }}", caller["name"]
    )
    assert group_of(name="release.yml").lower() != as_called.lower()


def steps_of(name: str) -> list[str]:
    """Text of each step of a workflow, in the order of the file."""
    return re.split(pattern=r"\n(?= {6}- (?:name|uses): )", string=text_of(name=name))


def position(steps: list[str], pattern: str) -> int:
    """Index of the only step whose text matches a pattern."""
    found: list[int] = [
        index for index, step in enumerate(steps) if re.search(pattern, step)
    ]
    assert len(found) == 1, f"{len(found)} steps match {pattern!r}"
    return found[0]


def test_a_tag_is_checked_before_anything_is_built_or_published() -> None:
    """A tag is never moved: a wrong one must stop the run before it leaves a release."""
    steps: list[str] = steps_of(name="release.yml")
    check: int = position(steps=steps, pattern=r"run: make release-check VERSION=")
    assert check < position(steps=steps, pattern=r"run: \|\n(?: +.*\n)* +make pdf")
    assert check < position(
        steps=steps, pattern=r"uses: actions/attest-build-provenance@"
    )
    assert check < position(steps=steps, pattern=r"gh release create")
    # `git merge-base --is-ancestor HEAD origin/main` needs the history of main
    checkout: int = position(steps=steps, pattern=r"uses: actions/checkout@")
    assert "fetch-depth: 0" in steps[checkout]


def test_the_commit_messages_of_a_pull_request_are_checked() -> None:
    """The commit-msg hook only runs where a commit is made, when it is installed."""
    lint: str = text_of(name="ci.yml").split(sep="\n  test:\n")[0]
    assert "run: make commits" in lint
    assert "fetch-depth: 0" in lint, (
        "a shallow checkout has no origin/main to compare with"
    )


def test_the_size_of_every_tracked_file_is_checked() -> None:
    """Without --enforce-all the hook reads the files a commit adds: none in CI."""
    hooks: str = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    assert re.search(
        pattern=r"- id: check-added-large-files\n(?: +#.*\n)* +args: \[.*--enforce-all.*\]",
        string=hooks,
    )


# a file a test reads by its name: ROOT / "theme" / "screen.css"
READ: re.Pattern[str] = re.compile(pattern=r'ROOT((?: / "[^"]+")+)')
# what a build writes is never in a commit
BUILT: set[str] = {"dist"}


def test_the_tests_run_before_a_commit_that_changes_a_file_they_read() -> None:
    """The pytest hook starts on the files of its pattern: a file a test reads is one of them.

    The Makefile was not: a commit that changed it alone met no test before CI.
    """
    hooks: str = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    hook: re.Match[str] | None = re.search(
        pattern=r"- id: pytest\n(?: +(?!- id:).*\n)*? +files: (\S+)\n", string=hooks
    )
    assert hook
    started: re.Pattern[str] = re.compile(pattern=hook[1])
    read: set[str] = set()
    for test in sorted((ROOT / "tests").glob(pattern="*.py")):
        for written in READ.findall(string=test.read_text(encoding="utf-8")):
            read.add("/".join(re.findall(pattern=r'"([^"]+)"', string=written)))
    # a file this search does not find is not checked: it has to find those this test reads
    assert {"tests", ".pre-commit-config.yaml", "Makefile"} <= read
    for name in sorted(read - BUILT):
        path: Path = ROOT / name
        assert path.exists(), name
        assert started.search(string=f"{name}/" if path.is_dir() else name), name
