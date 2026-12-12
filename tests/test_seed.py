from __future__ import annotations

import json
import subprocess
from pathlib import Path

from picket import seed
from picket.checkpoints import load_checkpoints, write_checkpoints_atomic
from picket.prefilter import RepoSnapshot, changed_repos


class FakeClient:
    def __init__(self, heads: dict[str, str | None], broken: set[str] = frozenset()) -> None:
        self.heads = heads
        self.broken = broken
        self.viewed: list[str] = []

    def repo_view(self, repo: str) -> dict:
        self.viewed.append(repo)
        if repo in self.broken:
            raise subprocess.CalledProcessError(1, ["gh", "repo", "view", repo])
        head = self.heads.get(repo)
        target = {"oid": head} if head else None
        return {"nameWithOwner": repo, "defaultBranchRef": {"target": target}}


def test_seed_records_the_current_head_only() -> None:
    client = FakeClient({"octocat/new": "abc123"})

    updated, results = seed.seed_checkpoints({"repos": {}}, ["octocat/new"], client=client)

    entry = updated["repos"]["octocat/new"]
    assert entry["last_sha"] == "abc123"
    # Push time and alert cursors stay unset so the next pass still reviews open alerts.
    assert "last_pushed_at" not in entry
    assert "last_alert_cursor" not in entry
    assert results == [{"repo": "octocat/new", "action": "seeded", "last_sha": "abc123"}]


def test_seeded_repo_is_still_listed_for_its_alerts() -> None:
    updated, _ = seed.seed_checkpoints(
        {"repos": {}}, ["octocat/new"], client=FakeClient({"octocat/new": "abc123"})
    )
    snapshot = RepoSnapshot(
        repo="octocat/new",
        pushed_at="2026-12-01T00:00:00Z",
        head_sha="abc123",
        alert_cursors={"dependabot": "dependabot:2026-11-30T00:00:00Z:4"},
    )
    (listed,) = changed_repos(updated, [snapshot])
    assert "dependabot_alerts" in listed["reasons"]
    assert "head_sha" not in listed["reasons"]


def test_seed_never_moves_an_existing_checkpoint() -> None:
    client = FakeClient({"octocat/old": "new-head"})
    existing = {"repos": {"octocat/old": {"last_sha": "old-head"}}}

    updated, results = seed.seed_checkpoints(existing, ["octocat/old"], client=client)

    assert updated["repos"]["octocat/old"]["last_sha"] == "old-head"
    assert results == [{"repo": "octocat/old", "action": "already_seeded"}]
    assert client.viewed == []


def test_unreadable_or_empty_repos_are_skipped_with_a_reason() -> None:
    client = FakeClient({"octocat/empty": None}, broken={"octocat/gone"})

    updated, results = seed.seed_checkpoints(
        {"repos": {}}, ["octocat/gone", "octocat/empty"], client=client
    )

    assert updated == {"repos": {}}
    assert results == [
        {"repo": "octocat/gone", "action": "skipped", "reason": "CalledProcessError"},
        {"repo": "octocat/empty", "action": "skipped", "reason": "no_default_branch_head"},
    ]


def test_main_is_a_dry_run_unless_told_to_write(tmp_path: Path, monkeypatch, capsys) -> None:
    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, {"repos": {}})
    monkeypatch.setattr(seed, "GhClient", lambda gh_bin: FakeClient({"octocat/new": "abc123"}))
    argv = ["--checkpoint", str(checkpoint), "--repo", "octocat/new"]

    assert seed.main(argv) == 0
    assert json.loads(capsys.readouterr().out)["written"] is False
    assert load_checkpoints(checkpoint) == {"repos": {}}

    assert seed.main([*argv, "--write"]) == 0
    assert json.loads(capsys.readouterr().out)["written"] is True
    assert load_checkpoints(checkpoint)["repos"]["octocat/new"]["last_sha"] == "abc123"


def test_main_needs_some_repos(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setattr(seed, "GhClient", lambda gh_bin: FakeClient({}))
    code = seed.main(["--repos-file", str(tmp_path / "none.txt")])
    assert code == 2
    assert "pass --repo" in capsys.readouterr().err
