"""Fetch one repo's new diff and its open alerts, for the review step.

Diffs the checkpointed commit (``last_sha``) to the remote's current default
branch head in a local clone under ``state/repos/`` (cloned on first use), and
collects open code-scanning, Dependabot and secret-scanning alerts. A repo with
no ``last_sha`` is refused: seed it first with ``python3 -m picket.seed``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from picket.checkpoints import load_checkpoints, normalized_alert_cursors, repo_checkpoint
from picket.prefilter import ALERT_KINDS, GhClient, newest_alert_cursor


def run_git(repo_dir: Path, args: list[str]) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def slug(repo: str) -> str:
    return repo.replace("/", "__")


def default_repo_dir(repo: str) -> Path:
    return Path("state/repos") / slug(repo)


def collect_alerts(client: GhClient, repo: str) -> dict[str, list[dict[str, Any]]]:
    return {kind: client.alerts(repo, kind) for kind in ALERT_KINDS}


def repo_pushed_at(client: GhClient, repo: str) -> str | None:
    """The repo's pushedAt, or None if it cannot be read (the next pass re-checks)."""
    try:
        view = client.repo_view(repo)
    except (subprocess.CalledProcessError, json.JSONDecodeError, ValueError, OSError):
        return None
    return str(view.get("pushedAt") or "") or None


def ensure_clone(repo: str, repo_dir: Path, gh_bin: str) -> bool:
    """Clone the repo into repo_dir if it is not there yet. Returns True if it cloned."""
    if (repo_dir / ".git").exists():
        return False
    if repo_dir.exists() and any(repo_dir.iterdir()):
        raise ValueError(f"{repo_dir} exists but is not a git clone; move it or pass --repo-dir")
    repo_dir.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [gh_bin, "repo", "clone", repo, str(repo_dir), "--", "--quiet"],
        check=True,
        capture_output=True,
        text=True,
    )
    return True


def fetch_delta(
    *,
    repo: str,
    repo_dir: Path,
    checkpoint_path: Path,
    gh_bin: str,
) -> dict[str, Any]:
    checkpoints = load_checkpoints(checkpoint_path)
    checkpoint = repo_checkpoint(checkpoints, repo)
    base_sha = checkpoint.get("last_sha")
    if not base_sha:
        raise ValueError(
            f"checkpoint for {repo} has no last_sha; seed it first: "
            f"python3 -m picket.seed --repo {repo} --write"
        )

    client = GhClient(gh_bin)
    # Read pushedAt before fetching, so a push that lands mid-run is newer than
    # what the checkpoint records and the next pass picks it up.
    pushed_at = repo_pushed_at(client, repo)
    ensure_clone(repo, repo_dir, gh_bin)
    # Diff against the remote's default branch as it is now, not the clone's
    # checked-out commit (a fetch does not move the working tree).
    run_git(repo_dir, ["fetch", "--quiet", "origin", "HEAD"])
    head_sha = run_git(repo_dir, ["rev-parse", "FETCH_HEAD"]).strip()
    span = f"{base_sha}..{head_sha}"
    files = [line for line in run_git(repo_dir, ["diff", "--name-only", span]).splitlines() if line]
    patch = run_git(repo_dir, ["diff", "--no-ext-diff", "--unified=80", span])
    alerts = collect_alerts(client, repo)

    return {
        "repo": repo,
        "repo_dir": str(repo_dir),
        "base_sha": base_sha,
        "head_sha": head_sha,
        "pushed_at": pushed_at,
        "files": files,
        "patch": patch,
        "alerts": alerts,
        "alert_cursors": {
            kind: newest_alert_cursor(alerts.get(kind, []), kind) for kind in ALERT_KINDS
        },
        "previous_alert_cursors": normalized_alert_cursors(checkpoint),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch a minimal git diff and current alert payloads."
    )
    parser.add_argument("--repo", required=True, help="owner/repo to diff")
    parser.add_argument(
        "--repo-dir", help="local clone to use (default: state/repos/<owner>__<repo>, cloned once)"
    )
    parser.add_argument("--checkpoint", default="state/checkpoints.json", help="checkpoint file")
    parser.add_argument(
        "--output-dir", default="state/deltas", help="where to write <owner>__<repo>.json"
    )
    parser.add_argument("--gh-bin", default="gh", help="path to the gh CLI")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="accepted for symmetry; this step writes only the delta file and the local clone",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo_dir = Path(args.repo_dir) if args.repo_dir else default_repo_dir(args.repo)
    delta = fetch_delta(
        repo=args.repo,
        repo_dir=repo_dir,
        checkpoint_path=Path(args.checkpoint),
        gh_bin=args.gh_bin,
    )
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{slug(args.repo)}.json"
    payload = json.dumps(delta, indent=2, sort_keys=True) + "\n"
    # The patch is raw repo content, so the delta file is readable by its owner only.
    fd = os.open(output_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(payload)
    json.dump({"delta": str(output_path), "repo": args.repo}, sys.stdout, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
