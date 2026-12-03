"""The templates are checked with Git itself: git check-ignore and git check-attr in a scratch repository."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tools import ROOT

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")

TEMPLATES = ROOT / "templates"

IGNORED = [
    ".env",
    ".env.local",
    "data/raw/sales.csv",
    "logs/app.log",
    "services/api/logs/2026/today.txt",
    "creds/service.json",
    "conf/base/local/credentials.yml",
    "node_modules/react/index.js",
    "pkg/__pycache__/mod.cpython-313.pyc",
    ".venv/bin/python",
    "build/lib/module.py",
    "dist/tool-1.0.0.whl",
    ".DS_Store",
    "Icon\r",
    ".idea/workspace.xml",
    "id_ed25519",
    "server.pem",
    "infra/terraform.tfstate",
    "models/weights.pt",
    "paper.aux",
    "debug.log",
    "/.claude/settings.local.json",
]

KEPT = [
    ".env.example",
    "data/.gitkeep",
    "data/raw/.gitkeep",
    "logs/.gitkeep",
    "conf/base/local/.gitkeep",
    "src/main.py",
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
]


@pytest.fixture(scope="module")
def isolated_env(tmp_path_factory: pytest.TempPathFactory) -> dict[str, str]:
    """No user or system configuration: a global ignore file must not change the results."""
    home = tmp_path_factory.mktemp("home")
    return {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1"}


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory, isolated_env: dict[str, str]) -> Path:
    path = tmp_path_factory.mktemp("repo")
    subprocess.run(["git", "init", "-q", str(path)], check=True, env=isolated_env)
    shutil.copy(TEMPLATES / "default.gitignore", path / ".gitignore")
    shutil.copy(TEMPLATES / "default.gitattributes", path / ".gitattributes")
    return path


def ignored(repo: Path, relative: str, env: dict[str, str]) -> bool:
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "--", relative.lstrip("/")],
        cwd=repo,
        check=False,
        env=env,
    )
    return result.returncode == 0


@pytest.mark.parametrize("path", IGNORED)
def test_ignored(repo: Path, isolated_env: dict[str, str], path: str) -> None:
    assert ignored(repo, path, isolated_env), f"{path!r} should be ignored"


@pytest.mark.parametrize("path", KEPT)
def test_not_ignored(repo: Path, isolated_env: dict[str, str], path: str) -> None:
    assert not ignored(repo, path, isolated_env), f"{path!r} should not be ignored"


def test_keep_git_is_the_last_rule() -> None:
    rules = [
        line
        for line in (TEMPLATES / "default.gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert rules[-1] == "!.gitkeep"


def attributes(repo: Path, relative: str, env: dict[str, str]) -> dict[str, str]:
    output = subprocess.run(
        ["git", "check-attr", "-a", "--", relative],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
        env=env,
    ).stdout
    return {line.split(": ")[1]: line.split(": ")[2] for line in output.splitlines()}


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("deploy.sh", {"text": "set", "eol": "lf", "diff": "bash"}),
        ("setup.bat", {"text": "set", "eol": "crlf"}),
        ("app.py", {"text": "set", "diff": "python"}),
        ("README.md", {"text": "set", "diff": "markdown"}),
        ("logo.png", {"binary": "set", "text": "unset", "diff": "unset", "merge": "unset"}),
        ("uv.lock", {"linguist-generated": "true"}),
        ("bundle.min.js", {"diff": "unset", "linguist-generated": "true"}),
        ("clip.ts", {"text": "auto", "eol": "lf"}),
        ("docs/guide.md", {"linguist-documentation": "set"}),
    ],
)
def test_attributes(repo: Path, isolated_env: dict[str, str], path: str, expected: dict[str, str]) -> None:
    found = attributes(repo, path, isolated_env)
    for name, value in expected.items():
        assert found.get(name) == value, f"{path}: {name} is {found.get(name)!r}, expected {value!r}"
