"""Keep examples/scan-walkthrough/ honest: it must be what the code produces today.

If this fails after an intended change, regenerate the example with the two
commands in examples/scan-walkthrough/README.md and review the diff.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from picket.apply import Escalator, apply_reviews
from picket.review import review_delta

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "scan-walkthrough"


@dataclass
class RecordingRunner:
    commands: list[list[str]] = field(default_factory=list)

    def run(self, command, *, cwd=None, input_text=None) -> str:
        self.commands.append(command)
        return ""


def load(name: str):
    return json.loads((EXAMPLE / name).read_text(encoding="utf-8"))


def test_review_output_matches_the_checked_in_example() -> None:
    assert [review_delta(load("delta.json"))] == load("review.json")


def test_each_finding_lands_in_the_documented_tier() -> None:
    findings = load("review.json")[0]["findings"]
    tiers = {(f["file"], f["tier"]) for f in findings}
    assert tiers == {
        ("requirements.txt", "tier-1"),
        ("package.json", "tier-2"),
        ("app/views.py", "tier-2"),
        ("app/auth/session.py", "tier-3"),
    }
    by_tier = {f["tier"]: f for f in findings}
    assert by_tier["tier-1"]["auto_merge_candidate"] is True
    assert by_tier["tier-3"]["repo_write_allowed"] is False


def test_dry_run_apply_matches_the_example_and_runs_no_command(tmp_path: Path) -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=True, runner=runner)
    allowlist = tmp_path / "allowlist.txt"
    allowlist.write_text("example-org/example-app\n", encoding="utf-8")

    # Even with the repo allowlisted and --live set, a dry run writes nothing.
    result = apply_reviews(
        load("review.json"),
        checkpoint_path=tmp_path / "checkpoints.json",
        allowlist_path=tmp_path / "empty.txt",
        live=False,
        dry_run=True,
        write_checkpoint=True,
        runner=runner,
        escalator=escalator,
    )
    assert result == load("apply-dry-run.json")

    live_but_dry = apply_reviews(
        load("review.json"),
        checkpoint_path=tmp_path / "checkpoints.json",
        allowlist_path=allowlist,
        live=True,
        dry_run=True,
        write_checkpoint=True,
        runner=runner,
        escalator=escalator,
    )
    assert live_but_dry["checkpoint_written"] is False
    assert runner.commands == []
    assert not (tmp_path / "checkpoints.json").exists()
    # Notifications are recorded so a dry run shows what it would send, but none is sent.
    assert len(escalator.notifications) == 6
