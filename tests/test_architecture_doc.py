"""ARCHITECTURE.md cites code by file:line. Fail when a citation drifts off its code."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
REF = re.compile(r"`?((?:picket|bin|tests|\.github)/[\w./-]+\.(?:py|sh|yml)):(\d+)`?")

# What each cited line must contain, so a citation cannot silently slide onto
# unrelated code when the file changes.
EXPECTED = {
    ("picket/prefilter.py", 75): "def changed_repos(",
    ("picket/delta.py", 70): "def fetch_delta(",
    ("picket/tiers.py", 124): "def classify_finding(",
    ("picket/apply.py", 71): "def notify(",
    ("picket/apply.py", 159): "def live_repo_enabled(",
    ("picket/apply.py", 209): "declared = _changed_files_for_finding(finding)",
    ("picket/apply.py", 273): "Only a tier-1 finding may merge itself",
    ("picket/apply.py", 293): "def apply_review(",
    ("picket/apply.py", 312): "if tier is Tier.TIER_3:",
    ("picket/apply.py", 366): "if write_checkpoint and not dry_run:",
    ("picket/automerge.py", 97): "def evaluate_pr(",
    ("picket/automerge.py", 216): "enabled = live_repo_enabled(",
    ("picket/automerge.py", 233): "--match-head-commit",
    ("picket/audit_sprint.py", 125): "shadow: bool = True",
    ("picket/audit_sprint.py", 132): "load_allowlist(",
    ("picket/fix_proposer.py", 230): "self_checker(",
    ("picket/seed.py", 39): "def seed_checkpoints(",
    (".github/workflows/picket.yml", 49): "do NOT upload state/",
}


def citations() -> set[tuple[str, int]]:
    return {(path, int(line)) for path, line in REF.findall(DOC)}


def test_every_citation_has_an_expected_anchor() -> None:
    assert citations() == set(EXPECTED), "update EXPECTED when ARCHITECTURE.md cites new lines"


def test_every_citation_points_at_its_code() -> None:
    for (path, line), anchor in EXPECTED.items():
        lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
        assert line <= len(lines), f"{path}:{line} is past the end of the file"
        assert anchor in lines[line - 1], f"{path}:{line} no longer holds {anchor!r}"


def test_every_named_file_exists() -> None:
    for path in re.findall(r"`((?:picket|bin|tests|config|infra|examples)/[\w./-]+)`", DOC):
        assert (ROOT / path.rstrip("/")).exists(), path
