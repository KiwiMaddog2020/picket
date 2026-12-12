from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from picket import delta
from picket.checkpoints import write_checkpoints_atomic


def git(cwd: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    )
    return completed.stdout.strip()


def make_clone(tmp_path: Path) -> tuple[Path, str]:
    """A bare origin and a clone of it with one base commit. Returns (clone, base_sha)."""
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True)
    git(clone, "config", "user.name", "Picket Test")
    git(clone, "config", "user.email", "picket-test@example.invalid")
    git(clone, "config", "commit.gpgsign", "false")
    (clone / "requirements.txt").write_text("django==4.2.1\n", encoding="utf-8")
    git(clone, "add", "requirements.txt")
    git(clone, "commit", "-q", "-m", "base")
    git(clone, "push", "-q", "origin", "HEAD")
    return clone, git(clone, "rev-parse", "HEAD")


def test_slug_and_default_repo_dir() -> None:
    assert delta.slug("octocat/example") == "octocat__example"
    assert delta.default_repo_dir("octocat/example") == Path("state/repos/octocat__example")


def test_fetch_delta_refuses_a_repo_with_no_checkpoint(tmp_path: Path) -> None:
    # A repo Picket has never seen has no last_sha, so there is no base to diff
    # against. The step refuses rather than guessing (see ARCHITECTURE.md, known gaps).
    with pytest.raises(ValueError, match="no last_sha"):
        delta.fetch_delta(
            repo="octocat/example",
            repo_dir=tmp_path,
            checkpoint_path=tmp_path / "missing.json",
            gh_bin="gh",
        )


def test_fetch_delta_returns_only_the_new_diff(tmp_path: Path, monkeypatch) -> None:
    clone, base_sha = make_clone(tmp_path)
    (clone / "requirements.txt").write_text("django==4.2.2\n", encoding="utf-8")
    (clone / "app.py").write_text("print('hi')\n", encoding="utf-8")
    git(clone, "add", "requirements.txt", "app.py")
    git(clone, "commit", "-q", "-m", "bump")
    head_sha = git(clone, "rev-parse", "HEAD")

    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {"octocat/example": {"last_sha": base_sha}}})
    monkeypatch.setattr(delta, "collect_alerts", lambda client, repo: {"dependabot": []})

    result = delta.fetch_delta(
        repo="octocat/example", repo_dir=clone, checkpoint_path=checkpoint, gh_bin="gh"
    )

    assert result["base_sha"] == base_sha
    assert result["head_sha"] == head_sha
    assert sorted(result["files"]) == ["app.py", "requirements.txt"]
    assert "-django==4.2.1" in result["patch"]
    assert "+django==4.2.2" in result["patch"]
    assert result["alerts"] == {"dependabot": []}
    assert result["previous_alert_cursors"] == {}


def test_main_writes_the_delta_file(tmp_path: Path, monkeypatch, capsys) -> None:
    clone, base_sha = make_clone(tmp_path)
    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {"octocat/example": {"last_sha": base_sha}}})
    monkeypatch.setattr(delta, "collect_alerts", lambda client, repo: {})
    out_dir = tmp_path / "deltas"

    code = delta.main(
        [
            "--repo",
            "octocat/example",
            "--repo-dir",
            str(clone),
            "--checkpoint",
            str(checkpoint),
            "--output-dir",
            str(out_dir),
        ]
    )

    assert code == 0
    written = out_dir / "octocat__example.json"
    data = json.loads(written.read_text(encoding="utf-8"))
    assert data["files"] == []
    assert data["patch"] == ""
    assert json.loads(capsys.readouterr().out) == {
        "delta": str(written),
        "repo": "octocat/example",
    }
