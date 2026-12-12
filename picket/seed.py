"""Give repos with no checkpoint a starting point for the diff scan.

The diff scan compares a repo's last checkpointed commit with its current head.
A repo Picket has never seen has no such commit, so ``picket.delta`` refuses it.
This step records each new repo's current default-branch head as ``last_sha``.

What seeding does and does not cover:

* Code already on the default branch is not diff-scanned; only commits after the
  seed are. The deep-audit sprint (``bin/audit-sprint.sh``) reads whole repos.
* Push time and alert cursors are left unset, so the next pass still lists the
  repo and reviews its open alerts, then a live ``--write-checkpoint`` run
  records them.
* A repo that already has a ``last_sha`` is never changed.

Dry run by default: it prints what it would record. ``--write`` writes
``state/checkpoints.json`` (local state only; nothing is written to GitHub).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Any

from picket.checkpoints import (
    CheckpointData,
    load_checkpoints,
    repo_checkpoint,
    update_repo_checkpoint,
    write_checkpoints_atomic,
)
from picket.prefilter import GhClient, _head_sha_from_view, read_repos_file


def seed_checkpoints(
    checkpoints: CheckpointData,
    repos: list[str],
    *,
    client: GhClient,
) -> tuple[CheckpointData, list[dict[str, Any]]]:
    """Return updated checkpoints and one result row per repo. No I/O beyond ``client``."""
    updated = checkpoints
    results: list[dict[str, Any]] = []
    for repo in repos:
        if repo_checkpoint(updated, repo).get("last_sha"):
            results.append({"repo": repo, "action": "already_seeded"})
            continue
        try:
            view = client.repo_view(repo)
        except (subprocess.CalledProcessError, json.JSONDecodeError, ValueError) as exc:
            results.append({"repo": repo, "action": "skipped", "reason": type(exc).__name__})
            continue
        head_sha = _head_sha_from_view(view)
        if not head_sha:
            results.append({"repo": repo, "action": "skipped", "reason": "no_default_branch_head"})
            continue
        updated = update_repo_checkpoint(updated, repo, last_sha=head_sha)
        results.append({"repo": repo, "action": "seeded", "last_sha": head_sha})
    return updated, results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Record the current head of repos that have no checkpoint yet."
    )
    parser.add_argument("--checkpoint", default="state/checkpoints.json", help="checkpoint file")
    parser.add_argument(
        "--repos-file",
        default="config/repos.txt",
        help="one owner/repo per line; used when no --repo is given",
    )
    parser.add_argument(
        "--owner",
        default=os.environ.get("PICKET_OWNER") or None,
        help="seed this account's repos when there is no repos file (default: $PICKET_OWNER)",
    )
    parser.add_argument(
        "--repo", action="append", default=[], help="seed only this repo (repeatable)"
    )
    parser.add_argument("--gh-bin", default="gh", help="path to the gh CLI")
    parser.add_argument(
        "--write",
        action="store_true",
        help="write the checkpoint file (default: print what would be recorded)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = GhClient(args.gh_bin)
    repos = list(args.repo) or read_repos_file(args.repos_file)
    if not repos and args.owner:
        repos = client.list_repos(args.owner)
    if not repos:
        print("error: pass --repo, fill config/repos.txt, or pass --owner", file=sys.stderr)
        return 2

    checkpoints = load_checkpoints(args.checkpoint)
    updated, results = seed_checkpoints(checkpoints, repos, client=client)
    seeded = sum(1 for row in results if row["action"] == "seeded")
    if args.write and seeded:
        write_checkpoints_atomic(args.checkpoint, updated)
    json.dump(
        {"written": bool(args.write and seeded), "results": results},
        sys.stdout,
        indent=2,
        sort_keys=True,
    )
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
