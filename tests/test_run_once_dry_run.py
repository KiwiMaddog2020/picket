"""bin/run-once.sh end to end against a stand-in gh, with real git and Python.

A copy of the repo's bin/, picket/ and config/ runs in a scratch directory, so
nothing touches the working tree's state/. The stand-in gh answers the read
calls and logs every call, so the test can prove a pass writes nothing.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

FAKE_GH = r"""#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
heads = json.loads(os.environ["FAKE_GH_HEADS"])
if args[:2] == ["repo", "view"]:
    repo = args[2]
    print(json.dumps({"nameWithOwner": repo, "pushedAt": "2026-12-01T00:00:00Z",
                      "defaultBranchRef": {"target": {"oid": heads[repo]}}}))
elif args[:1] == ["api"]:
    print("[]")
elif args[:2] == ["search", "prs"]:
    print(json.dumps([{"repository": {"nameWithOwner": "octocat/example"}}]))
elif args[:2] == ["pr", "list"]:
    print(json.dumps([{"number": 5, "author": {"login": "dependabot[bot]"}, "isDraft": False,
                       "headRepositoryOwner": {"login": "octocat"}, "isCrossRepository": False,
                       "mergeStateStatus": "CLEAN", "headRefOid": "f" * 40, "changedFiles": 1,
                       "title": "Bump django", "files": [{"path": "requirements.txt"}]}]))
else:
    sys.exit("fake gh: refusing unexpected call " + " ".join(args))
"""

WRITE_CALLS = (["pr", "merge"], ["pr", "create"], ["label", "create"], ["repo", "clone"])


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def _identity(repo: Path) -> None:
    git(repo, "config", "user.name", "Picket Test")
    git(repo, "config", "user.email", "picket-test@example.invalid")
    git(repo, "config", "commit.gpgsign", "false")


@pytest.fixture()
def install(tmp_path: Path) -> dict:
    if shutil.which("bash") is None or shutil.which("git") is None:
        pytest.skip("needs bash and git")
    work = tmp_path / "picket"
    for name in ("bin", "picket", "config"):
        shutil.copytree(ROOT / name, work / name)
    (work / "config" / "repos.txt").write_text("octocat/example\noctocat/fresh\n", encoding="utf-8")

    # A local origin with a base commit and one new commit that bumps django.
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
    clone = work / "state" / "repos" / "octocat__example"
    subprocess.run(["git", "clone", "-q", str(origin), str(clone)], check=True)
    _identity(clone)
    (clone / "requirements.txt").write_text("django==4.2.1\n", encoding="utf-8")
    git(clone, "add", "requirements.txt")
    git(clone, "commit", "-q", "-m", "base")
    git(clone, "push", "-q", "origin", "HEAD")
    base = git(clone, "rev-parse", "HEAD")
    (clone / "requirements.txt").write_text("django==4.2.2\n", encoding="utf-8")
    git(clone, "commit", "-q", "-am", "bump")
    git(clone, "push", "-q", "origin", "HEAD")
    head = git(clone, "rev-parse", "HEAD")
    git(clone, "reset", "-q", "--hard", base)  # the clone lags the remote, as it would

    checkpoint = work / "state" / "checkpoints.json"
    checkpoint.write_text(
        json.dumps({"repos": {"octocat/example": {"last_sha": base}}}, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )

    fake_bin = tmp_path / "fakebin"
    fake_bin.mkdir()
    gh = fake_bin / "gh"
    gh.write_text(FAKE_GH.replace("/usr/bin/env python3", sys.executable, 1), encoding="utf-8")
    gh.chmod(0o755)
    py = fake_bin / "python3"
    py.symlink_to(sys.executable)

    log = tmp_path / "gh.log"
    env = {
        **{k: v for k, v in os.environ.items() if not k.startswith("PICKET_")},
        "PATH": f"{fake_bin}{os.pathsep}{os.environ.get('PATH', '')}",
        "FAKE_GH_LOG": str(log),
        "FAKE_GH_HEADS": json.dumps({"octocat/example": head, "octocat/fresh": "1" * 40}),
        "PICKET_OWNER": "octocat",
    }
    return {"work": work, "env": env, "log": log, "checkpoint": checkpoint}


def run_once(install: dict, *flags: str) -> str:
    done = subprocess.run(
        ["bash", str(install["work"] / "bin" / "run-once.sh"), *flags],
        cwd=install["work"],
        env=install["env"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


def gh_calls(install: dict) -> list[list[str]]:
    lines = install["log"].read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


@pytest.mark.parametrize("flags", [(), ("--live", "--execute", "--write-checkpoint")])
def test_a_pass_writes_nothing_without_an_allowlisted_repo(install: dict, flags) -> None:
    before = install["checkpoint"].read_text(encoding="utf-8")

    out = run_once(install, *flags)

    # The changed repo was diffed and reviewed: the django bump is a tier-1 finding.
    review = json.loads((install["work"] / "state" / "review.json").read_text(encoding="utf-8"))
    (example,) = [r for r in review if r["repo"] == "octocat/example"]
    assert [(f["file"], f["tier"]) for f in example["findings"]] == [("requirements.txt", "tier-1")]
    # The unseeded repo is skipped, and the output says how to fix it.
    assert (
        "(skipped octocat/fresh: ValueError: checkpoint for octocat/fresh has no last_sha;" in out
    )
    assert "python3 -m picket.seed --repo octocat/fresh --write" in out
    # No call that writes to GitHub, and the auto-merge candidate was only previewed.
    for call in gh_calls(install):
        assert call[:2] not in [list(w) for w in WRITE_CALLS], call
    assert '"would_merge"' in out or '"blocked_by_live_allowlist"' in out
    # Only a live run with --write-checkpoint moves the local checkpoint; a dry run never does.
    if flags:
        assert install["checkpoint"].read_text(encoding="utf-8") != before
    else:
        assert install["checkpoint"].read_text(encoding="utf-8") == before


def test_allowlisted_live_run_records_a_complete_checkpoint(install: dict) -> None:
    (install["work"] / "config" / "live_allowlist.txt").write_text(
        "octocat/example\n", encoding="utf-8"
    )
    # The tier-1 finding has no drafted patch, so even a live run opens no PR.
    out = run_once(install, "--live", "--execute", "--write-checkpoint")

    entry = json.loads(install["checkpoint"].read_text(encoding="utf-8"))["repos"][
        "octocat/example"
    ]
    assert entry["last_sha"] == json.loads(install["env"]["FAKE_GH_HEADS"])["octocat/example"]
    assert entry["last_pushed_at"] == "2026-12-01T00:00:00Z"
    assert set(entry["last_alert_cursor"]) == {"code_scanning", "dependabot", "secret_scanning"}
    assert '"blocked_missing_fix_patch"' in out


def test_a_quiet_repo_costs_four_reads_and_no_clone(install: dict) -> None:
    """The cost-at-rest figure in ARCHITECTURE.md: measured here, call by call."""
    (install["work"] / "config" / "repos.txt").write_text("octocat/example\n", encoding="utf-8")
    (install["work"] / "config" / "live_allowlist.txt").write_text(
        "octocat/example\n", encoding="utf-8"
    )
    run_once(install, "--live", "--execute", "--write-checkpoint")  # records a full checkpoint
    install["log"].write_text("", encoding="utf-8")

    out = run_once(install)

    assert "Picket: no changed repos to scan." in out
    calls = gh_calls(install)
    change_check = [c for c in calls if c[:2] == ["repo", "view"] or c[0] == "api"][:4]
    assert [c[0] if c[0] == "api" else c[:2] for c in change_check] == [
        ["repo", "view"],
        "api",
        "api",
        "api",
    ]
    # Whole pass for one quiet, allowlisted repo: 4 change-check reads, 2 for
    # auto-merge (search, PR list), 2 for orphan alerts (alerts, PR list).
    assert len(calls) == 8
    assert not any(c[:2] == ["repo", "clone"] for c in calls)
