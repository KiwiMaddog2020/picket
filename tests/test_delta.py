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
    # against. The step refuses rather than guessing, and names the seed command.
    with pytest.raises(ValueError, match=r"no last_sha; seed it first: python3 -m picket\.seed"):
        delta.fetch_delta(
            repo="octocat/example",
            repo_dir=tmp_path,
            checkpoint_path=tmp_path / "missing.json",
            gh_bin="gh",
        )


def no_network(monkeypatch, alerts=None, pushed_at="2026-12-01T00:00:00Z") -> None:
    monkeypatch.setattr(delta, "collect_alerts", lambda client, repo: alerts or {})
    monkeypatch.setattr(delta, "repo_pushed_at", lambda client, repo: pushed_at)


def push_upstream_change(tmp_path: Path) -> str:
    """Commit a change in a second clone and push it, so the scan clone is behind."""
    other = tmp_path / "other"
    subprocess.run(["git", "clone", "-q", str(tmp_path / "origin.git"), str(other)], check=True)
    git(other, "config", "user.name", "Picket Test")
    git(other, "config", "user.email", "picket-test@example.invalid")
    git(other, "config", "commit.gpgsign", "false")
    (other / "requirements.txt").write_text("django==4.2.2\n", encoding="utf-8")
    (other / "app.py").write_text("print('hi')\n", encoding="utf-8")
    git(other, "add", "requirements.txt", "app.py")
    git(other, "commit", "-q", "-m", "bump")
    git(other, "push", "-q", "origin", "HEAD")
    return git(other, "rev-parse", "HEAD")


def test_fetch_delta_returns_only_the_new_diff(tmp_path: Path, monkeypatch) -> None:
    clone, base_sha = make_clone(tmp_path)
    head_sha = push_upstream_change(tmp_path)

    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {"octocat/example": {"last_sha": base_sha}}})
    no_network(monkeypatch, alerts={"dependabot": []})

    result = delta.fetch_delta(
        repo="octocat/example", repo_dir=clone, checkpoint_path=checkpoint, gh_bin="gh"
    )

    # The clone itself was never pulled: the diff still reaches the remote head.
    assert git(clone, "rev-parse", "HEAD") == base_sha
    assert result["base_sha"] == base_sha
    assert result["head_sha"] == head_sha
    assert result["pushed_at"] == "2026-12-01T00:00:00Z"
    assert result["alert_cursors"] == {
        "code_scanning": "",
        "dependabot": "",
        "secret_scanning": "",
    }
    assert sorted(result["files"]) == ["app.py", "requirements.txt"]
    assert "-django==4.2.1" in result["patch"]
    assert "+django==4.2.2" in result["patch"]
    assert result["alerts"] == {"dependabot": []}
    assert result["previous_alert_cursors"] == {}


def test_main_writes_the_delta_file(tmp_path: Path, monkeypatch, capsys) -> None:
    clone, base_sha = make_clone(tmp_path)
    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {"octocat/example": {"last_sha": base_sha}}})
    no_network(monkeypatch)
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
    assert written.stat().st_mode & 0o777 == 0o600
    assert json.loads(capsys.readouterr().out) == {
        "delta": str(written),
        "repo": "octocat/example",
    }


def test_fetch_delta_clones_a_missing_repo_dir(tmp_path: Path, monkeypatch) -> None:
    _, base_sha = make_clone(tmp_path)
    head_sha = push_upstream_change(tmp_path)
    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {"octocat/example": {"last_sha": base_sha}}})
    no_network(monkeypatch)
    # A stand-in for `gh repo clone OWNER/REPO DIR -- --quiet` that clones the local origin.
    fake_gh = tmp_path / "fake-gh"
    fake_gh.write_text(
        f'#!/bin/sh\nexec git clone -q {tmp_path / "origin.git"} "$4"\n', encoding="utf-8"
    )
    fake_gh.chmod(0o755)
    target = tmp_path / "state" / "repos" / "octocat__example"

    result = delta.fetch_delta(
        repo="octocat/example", repo_dir=target, checkpoint_path=checkpoint, gh_bin=str(fake_gh)
    )

    assert (target / ".git").exists()
    assert result["head_sha"] == head_sha
    assert sorted(result["files"]) == ["app.py", "requirements.txt"]


def test_ensure_clone_refuses_a_non_git_directory(tmp_path: Path) -> None:
    (tmp_path / "stray.txt").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="not a git clone"):
        delta.ensure_clone("octocat/example", tmp_path, "gh")


def test_ensure_clone_leaves_an_existing_clone_alone(tmp_path: Path) -> None:
    clone, _ = make_clone(tmp_path)
    assert delta.ensure_clone("octocat/example", clone, "/nonexistent/gh") is False
