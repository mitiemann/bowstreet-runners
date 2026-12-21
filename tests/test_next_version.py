"""The release version derivation in ``scripts/next-version.sh``.

Each test builds a throwaway git repository, so the rules are checked against
real ``git tag`` and ``git log`` output rather than a reimplementation.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "next-version.sh"

pytestmark = pytest.mark.skipif(
    shutil.which("git") is None or shutil.which("bash") is None,
    reason="needs git and bash",
)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "commit.gpgsign", "false")
    _git(tmp_path, "config", "tag.gpgsign", "false")
    return tmp_path


def _commit(repo: Path, message: str) -> None:
    _git(repo, "commit", "-q", "--allow-empty", "-m", message)


def _tag(repo: Path, tag: str) -> None:
    _git(repo, "tag", tag)


def _version(repo: Path, mode: str = "next") -> str:
    result = subprocess.run(
        ["bash", str(SCRIPT), mode],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def test_first_release_without_tags(repo: Path) -> None:
    _commit(repo, "feat!: everything")
    assert _version(repo, "last") == ""
    assert _version(repo) == "0.1.0"


@pytest.mark.parametrize(
    ("subjects", "expected"),
    [
        (["fix: a bug"], "0.1.1"),
        (["docs: words", "chore: tidy"], "0.1.1"),
        (["not conventional at all"], "0.1.1"),
        (["feat: a feature"], "0.2.0"),
        (["feat(cli): a scoped feature"], "0.2.0"),
        (["fix!: breaking, but still 0.x"], "0.2.0"),
        (["refactor(model)!: scoped and breaking"], "0.2.0"),
        (["fix: one", "feat: two", "docs: three"], "0.2.0"),
    ],
)
def test_pre_1_0_bumps(repo: Path, subjects: list[str], expected: str) -> None:
    _commit(repo, "chore: initial")
    _tag(repo, "v0.1.0")
    for subject in subjects:
        _commit(repo, subject)
    assert _version(repo) == expected


def test_breaking_change_footer_pre_1_0(repo: Path) -> None:
    _commit(repo, "chore: initial")
    _tag(repo, "v0.1.0")
    _commit(repo, "fix: rename a thing\n\nBREAKING CHANGE: the old name is gone")
    assert _version(repo) == "0.2.0"


@pytest.mark.parametrize(
    ("subject", "expected"),
    [
        ("fix: a bug", "1.2.4"),
        ("feat: a feature", "1.3.0"),
        ("feat!: breaking", "2.0.0"),
        ("fix: x\n\nBREAKING CHANGE: y", "2.0.0"),
    ],
)
def test_post_1_0_bumps(repo: Path, subject: str, expected: str) -> None:
    _commit(repo, "chore: initial")
    _tag(repo, "v1.2.3")
    _commit(repo, subject)
    assert _version(repo) == expected


def test_highest_release_tag_wins_and_strays_are_ignored(repo: Path) -> None:
    _commit(repo, "chore: one")
    _tag(repo, "v0.9.0")
    _commit(repo, "chore: two")
    _tag(repo, "v0.10.0")  # must rank above v0.9.0, not lexically below
    _tag(repo, "v0.11.0-rc.1")  # not a release
    _tag(repo, "0.99.0")  # no "v": not a release tag
    _commit(repo, "fix: three")
    assert _version(repo, "last") == "0.10.0"
    assert _version(repo) == "0.10.1"


def test_only_commits_since_the_last_release_count(repo: Path) -> None:
    _commit(repo, "feat: already released")
    _tag(repo, "v0.2.0")
    _commit(repo, "fix: new")
    assert _version(repo) == "0.2.1"
