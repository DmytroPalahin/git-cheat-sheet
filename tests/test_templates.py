"""The templates are checked with Git itself: git check-ignore and git check-attr in a scratch repository."""

import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest
from tools import ROOT

GIT: str | None = shutil.which(cmd="git")

pytestmark: pytest.MarkDecorator = pytest.mark.skipif(
    condition=GIT is None, reason="git is not installed"
)

TEMPLATES: Path = ROOT / "templates"


def git(
    *args: str, env: dict[str, str], cwd: Path | None = None, check: bool = True
) -> subprocess.CompletedProcess[str]:
    """Run the git found on PATH, by its full path, with the given environment."""
    # the arguments come from the tests themselves
    return subprocess.run(  # noqa: S603
        args=[str(object=GIT), *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=check,
    )


IGNORED = [
    ".env",
    ".env.local",
    "data/raw/sales.csv",
    "logs/app.log",
    "services/api/logs/2026/today.txt",
    "creds/service.json",
    "conf/base/local/credentials.yml",
    "conf/base/credentials.yml",
    "node_modules/react/index.js",
    "pkg/__pycache__/mod.cpython-313.pyc",
    ".venv/bin/python",
    "build/lib/module.py",
    "dist/tool-1.0.0.whl",
    ".DS_Store",
    "Icon\r",
    "desktop.ini",
    "installer/setup.msi",
    ".idea/workspace.xml",
    "id_ed25519",
    ".pypirc",
    "app/.streamlit/secrets.toml",
    ".terraformrc",
    "server.pem",
    "infra/terraform.tfstate",
    "models/weights.pt",
    "warehouse.duckdb",
    "app.sqlite-wal",
    ".databricks/bundle/dev/deploy.lock",
    "stats.json",
    "celerybeat-schedule.dir",
    "__marimo__/session/notebook.py.json",
    "tempCodeRunnerFile.py",
    ".output/server/index.mjs",
    "paper.aux",
    "paper.synctex(busy)",
    "debug.log",
    "/.claude/settings.local.json",
    "db.sqlite3-journal",
    "cache.db-journal",
    "analysis/model.duckdb.wal",
    ".Rhistory",
    "project/.Renviron",
    "id_ecdsa",
    "server.ppk",
    "client_secret_1234.apps.googleusercontent.com.json",
    "token.json",
    "kubeconfig",
    "staging.kubeconfig",
    "dump.rdb",
    "appendonly.aof",
    "mlartifacts/0/model/MLmodel",
    "catboost_info/learn_error.tsv",
    "notebooks/curve.sage.py",
    ".pybuilder/plugins/requirements.txt",
    "cython_debug/module.c",
    "compose.override.yml",
    "/.claude/worktrees/feature/README.md",
    "/.claude/agent-memory/notes.md",
]

KEPT = [
    ".env.example",
    "data/.gitkeep",
    "data/raw/.gitkeep",
    "logs/.gitkeep",
    "conf/base/local/.gitkeep",
    "src/main.py",
    "src/stats.json",
    "conf/base/parameters.yml",
    "outputs/report.md",
    "README.md",
    "package-lock.json",
    "uv.lock",
    "Project.toml",
    ".terraform.lock.hcl",
    ".github/workflows/ci.yml",
    ".python-version",
    "lib/util.py",
    "report.pdf",
    "Icon.png",
    "CLAUDE.md",
    ".claude/settings.json",
    "notebooks/curve.sage",
    "src/token.py",
    "docs/kubeconfig.md",
    "compose.yml",
    "packages/app/.claude/agent-memory/notes.md",
]


@pytest.fixture(scope="module")
def isolated_env(tmp_path_factory: pytest.TempPathFactory) -> dict[str, str]:
    """No user or system configuration: a global ignore file must not change the results."""
    home: Path = tmp_path_factory.mktemp(basename="home")
    return {
        **os.environ,
        "HOME": str(object=home),
        "XDG_CONFIG_HOME": str(object=home),
        "GIT_CONFIG_NOSYSTEM": "1",
    }


@pytest.fixture(scope="module")
def repo(
    tmp_path_factory: pytest.TempPathFactory, isolated_env: dict[str, str]
) -> Path:
    path: Path = tmp_path_factory.mktemp(basename="repo")
    git("init", "-q", str(object=path), env=isolated_env)
    shutil.copy(src=TEMPLATES / "default.gitignore", dst=path / ".gitignore")
    shutil.copy(src=TEMPLATES / "default.gitattributes", dst=path / ".gitattributes")
    return path


def ignored(repo: Path, relative: str, env: dict[str, str]) -> bool:
    result: subprocess.CompletedProcess[str] = git(
        "check-ignore",
        "--no-index",
        "-q",
        "--",
        relative.lstrip("/"),
        cwd=repo,
        env=env,
        check=False,
    )
    return result.returncode == 0


@pytest.mark.parametrize(argnames="path", argvalues=IGNORED)
def test_ignored(repo: Path, isolated_env: dict[str, str], path: str) -> None:
    assert ignored(repo=repo, relative=path, env=isolated_env), (
        f"{path!r} should be ignored"
    )


@pytest.mark.parametrize(argnames="path", argvalues=KEPT)
def test_not_ignored(repo: Path, isolated_env: dict[str, str], path: str) -> None:
    assert not ignored(repo=repo, relative=path, env=isolated_env), (
        f"{path!r} should not be ignored"
    )


def test_keep_git_is_the_last_rule() -> None:
    rules: list[str] = [
        line
        for line in (TEMPLATES / "default.gitignore")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert rules[-1] == "!.gitkeep"


def rules(path: Path) -> set[str]:
    """The lines that are not comments, with runs of spaces collapsed: alignment may differ."""
    lines: list[str] = path.read_text(encoding="utf-8").splitlines()
    return {
        " ".join(line.split())
        for line in lines
        if line.strip() and not line.startswith("#")
    }


@pytest.mark.parametrize(argnames="name", argvalues=[".gitignore", ".gitattributes"])
def test_the_repository_keeps_every_rule_of_its_template(name: str) -> None:
    missing: set[str] = rules(path=TEMPLATES / f"default{name}") - rules(
        path=ROOT / name
    )
    assert not missing, (
        f"{name} lacks rules of templates/default{name}: {sorted(missing)}"
    )


def attributes(repo: Path, relative: str, env: dict[str, str]) -> dict[str, str]:
    output: str = git("check-attr", "-a", "--", relative, cwd=repo, env=env).stdout
    return {
        line.split(sep=": ")[1]: line.split(sep=": ")[2] for line in output.splitlines()
    }


@pytest.mark.parametrize(
    argnames=("path", "expected"),
    argvalues=[
        ("deploy.sh", {"text": "set", "eol": "lf", "diff": "bash"}),
        ("setup.bat", {"text": "set", "eol": "crlf"}),
        ("app.py", {"text": "set", "diff": "python"}),
        ("analysis.R", {"text": "set", "diff": "r"}),
        ("analysis.r", {"text": "set", "diff": "r"}),
        ("makefile", {"text": "set", "eol": "lf"}),
        ("Containerfile.dev", {"text": "set", "eol": "lf"}),
        ("setup.ini", {"text": "set", "diff": "ini"}),
        ("README.md", {"text": "set", "diff": "markdown"}),
        (
            "logo.png",
            {"binary": "set", "text": "unset", "diff": "unset", "merge": "unset"},
        ),
        ("budget.xlsm", {"binary": "set"}),
        ("Module1.cls", {"text": "set", "diff": "tex"}),
        ("uv.lock", {"linguist-generated": "true"}),
        ("bundle.min.js", {"diff": "unset", "linguist-generated": "true"}),
        ("clip.ts", {"text": "auto", "eol": "lf"}),
        ("docs/guide.md", {"linguist-documentation": "set"}),
    ],
)
def test_attributes(
    repo: Path, isolated_env: dict[str, str], path: str, expected: dict[str, str]
) -> None:
    found: dict[str, str] = attributes(repo=repo, relative=path, env=isolated_env)
    for name, value in expected.items():
        assert found.get(name) == value, (
            f"{path}: {name} is {found.get(name)!r}, expected {value!r}"
        )


# A driver git does not know falls back silently to the default one, so check the hunk headers themselves:
# file, first git version with the driver, content, line to change, expected hunk header.
DRIVERS = [
    (
        "analysis.R",
        (2, 51),
        "f <- function(x) {\n"
        + "".join(f"x{i} <- {i}\n" for i in range(8))
        + "y <- 0\n}\n",
        "y <- 0",
        "f <- function(x) {",
    ),
    (
        "setup.ini",
        (2, 50),
        "[core]\n" + "".join(f"  k{i} = {i}\n" for i in range(8)) + "  last = 0\n",
        "last = 0",
        "[core]",
    ),
]


def git_version(env: dict[str, str]) -> tuple[int, int]:
    output: str = git("--version", env=env).stdout
    match: re.Match[str] | None = re.match(
        pattern=r"git version (\d+)\.(\d+)", string=output
    )
    assert match, output
    return int(match[1]), int(match[2])


@pytest.mark.parametrize(
    argnames=("name", "minimum", "content", "line", "header"), argvalues=DRIVERS
)
def test_diff_drivers_name_the_enclosing_block(
    repo: Path,
    isolated_env: dict[str, str],
    name: str,
    minimum: tuple[int, int],
    content: str,
    line: str,
    header: str,
) -> None:
    if git_version(env=isolated_env) < minimum:
        pytest.skip(reason=f"the driver of {name} needs git {minimum[0]}.{minimum[1]}")
    (repo / name).write_text(data=content, encoding="utf-8")
    git("add", "--", name, cwd=repo, env=isolated_env)
    (repo / name).write_text(
        data=content.replace(line, line.replace("0", "1")), encoding="utf-8"
    )
    diff: str = git("diff", "-U1", "--", name, cwd=repo, env=isolated_env).stdout
    hunk: str = next(row for row in diff.splitlines() if row.startswith("@@"))
    assert hunk.endswith(f"@@ {header}"), hunk


@pytest.mark.parametrize(
    argnames=("path", "documentation"),
    argvalues=[
        ("README.md", "false"),
        ("README.ru.md", "false"),
        ("README.uk.md", "false"),
        ("docs/README.md", "set"),
        ("docs/en/gitignore-gitattributes.md", "set"),
    ],
)
def test_the_language_bar_counts_the_readme_files_at_the_root_only(
    isolated_env: dict[str, str], path: str, documentation: str
) -> None:
    """This repository uncomments the template's /README*.md line; the slash keeps nested README files out."""
    assert (
        attributes(repo=ROOT, relative=path, env=isolated_env).get(
            "linguist-documentation"
        )
        == documentation
    )
