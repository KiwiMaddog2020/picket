from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from picket.apply import Escalator, apply_review, checkpoint_for_review, load_allowlist
from picket.checkpoints import empty_checkpoints, write_checkpoints_atomic


@dataclass
class RecordingRunner:
    commands: list[list[str]] = field(default_factory=list)
    inputs: list[str | None] = field(default_factory=list)

    def run(
        self,
        command: list[str],
        *,
        cwd: str | Path | None = None,
        input_text: str | None = None,
    ) -> str:
        self.commands.append(command)
        self.inputs.append(input_text)
        if command[:3] == ["gh", "pr", "create"]:
            return "https://github.com/octocat/example/pull/1"
        if command[:3] == ["git", "diff", "--name-only"]:
            return "requirements.txt\n"
        return ""


def tier_1_review() -> dict[str, object]:
    return {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "findings": [
            {
                "tier": "tier-1",
                "auto_merge_candidate": True,
                "title": "django dependency bump",
                "file": "requirements.txt",
                "fix_patch": "diff --git a/requirements.txt b/requirements.txt\n",
            }
        ],
    }


def test_empty_live_allowlist_blocks_repo_writes_even_with_live_flag(tmp_path: Path) -> None:
    allowlist = tmp_path / "live_allowlist.txt"
    allowlist.write_text("\n", encoding="utf-8")
    runner = RecordingRunner()

    result = apply_review(
        tier_1_review(),
        allowlist=load_allowlist(allowlist),
        live=True,
        dry_run=False,
        runner=runner,
    )

    assert runner.commands == []
    assert result["actions"] == [
        {"action": "blocked_by_live_allowlist", "repo": "octocat/example", "tier": "tier-1"}
    ]


def test_tier_1_allowed_repo_creates_pr_and_enables_auto_merge_on_green_ci() -> None:
    runner = RecordingRunner()

    result = apply_review(
        {**tier_1_review(), "repo_dir": "/tmp/example"},
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
    )

    assert result["actions"][0]["action"] == "created_pr"
    assert result["actions"][0]["auto_merge"] == "enabled_on_green_ci"
    assert any(command[:3] == ["gh", "pr", "create"] for command in runner.commands)
    assert any(
        command[:3] == ["gh", "pr", "merge"] and "--auto" in command for command in runner.commands
    )


def test_secret_finding_escalates_and_never_creates_pr() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, runner=runner)
    review = {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "findings": [{"tier": "tier-3", "title": "Secret scanning alert", "secret": True}],
    }

    result = apply_review(
        review,
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
        escalator=escalator,
    )

    assert result["actions"][0]["action"] == "escalated"
    assert escalator.events
    assert not any(command[:3] == ["gh", "pr", "create"] for command in runner.commands)
    assert not any(command[:3] == ["gh", "pr", "merge"] for command in runner.commands)


def test_checkpoint_write_is_idempotent_for_same_review(tmp_path: Path) -> None:
    checkpoint = tmp_path / "checkpoints.json"
    write_checkpoints_atomic(checkpoint, empty_checkpoints())
    review = {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "pushed_at": "2026-06-20T00:00:00Z",
        "alert_cursors": {"dependabot": "dependabot:2026-06-20T00:00:00Z:7"},
        "findings": [],
    }

    first = checkpoint_for_review(json.loads(checkpoint.read_text(encoding="utf-8")), review)
    write_checkpoints_atomic(checkpoint, first)
    first_payload = checkpoint.read_text(encoding="utf-8")
    second = checkpoint_for_review(json.loads(first_payload), review)
    write_checkpoints_atomic(checkpoint, second)

    assert checkpoint.read_text(encoding="utf-8") == first_payload


def test_tier_1_without_auto_merge_candidate_creates_pr_but_does_not_merge() -> None:
    runner = RecordingRunner()
    review = {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "repo_dir": "/tmp/example",
        "findings": [
            {
                "tier": "tier-1",
                "auto_merge_candidate": False,
                "title": "low-risk config finding",
                "file": "config.yml",
                "fix_patch": "diff --git a/config.yml b/config.yml\n",
            }
        ],
    }

    result = apply_review(
        review,
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
    )

    assert result["actions"][0]["action"] == "created_pr"
    assert "auto_merge" not in result["actions"][0]
    assert not any(command[:3] == ["gh", "pr", "merge"] for command in runner.commands)


def tier_2_review() -> dict[str, object]:
    return {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "repo_dir": "/tmp/example",
        "findings": [
            {
                "tier": "tier-2",
                "title": "major django bump",
                "file": "requirements.txt",
                "fix_patch": "diff --git a/requirements.txt b/requirements.txt\n",
            }
        ],
    }


def _telegram_calls(runner: RecordingRunner) -> list[list[str]]:
    return [
        command
        for command, stdin in zip(runner.commands, runner.inputs)
        if command and command[0] == "curl" and "api.telegram.org" in (stdin or "")
    ]


def test_telegram_notify_sends_on_live_run_when_configured() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, telegram_token="TT", telegram_chat_id="42", runner=runner)

    result = escalator.notify("review needed in repo X")

    assert result == {"notified": True}
    assert escalator.notifications == ["review needed in repo X"]
    sent = _telegram_calls(runner)
    assert sent
    assert 'url = "https://api.telegram.org/botTT/sendMessage"' in runner.inputs[0]
    # The token reaches curl on stdin only, never on the command line.
    assert not any("TT" in part for part in sent[0])
    assert "chat_id=42" in sent[0]
    assert "text=review needed in repo X" in sent[0]


def test_telegram_notify_is_silent_in_dry_run() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=True, telegram_token="TT", telegram_chat_id="42", runner=runner)

    result = escalator.notify("review needed")

    assert result == {"notified": False, "reason": "dry_run"}
    assert escalator.notifications == ["review needed"]
    assert _telegram_calls(runner) == []


def test_telegram_notify_skipped_when_unconfigured() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, runner=runner)

    result = escalator.notify("review needed")

    assert result == {"notified": False, "reason": "telegram_not_configured"}
    assert _telegram_calls(runner) == []


def test_tier_3_escalation_notifies_telegram() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, telegram_token="TT", telegram_chat_id="42", runner=runner)
    review = {
        "repo": "octocat/example",
        "head_sha": "abcdef123456",
        "findings": [{"tier": "tier-3", "title": "Secret scanning alert", "secret": True}],
    }

    apply_review(
        review,
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
        escalator=escalator,
    )

    assert escalator.notifications
    assert _telegram_calls(runner)


def test_tier_2_pr_notifies_telegram() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, telegram_token="TT", telegram_chat_id="42", runner=runner)

    apply_review(
        tier_2_review(),
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
        escalator=escalator,
    )

    assert any("review needed in octocat/example" in note for note in escalator.notifications)
    assert _telegram_calls(runner)


def test_cli_reads_ntfy_topic_and_escalate_cmd_from_env(monkeypatch) -> None:
    # The env file documents PICKET_NTFY_TOPIC and PICKET_ESCALATE_CMD for tier-3
    # pings; the main scan must honour them like the orphan and audit passes do.
    from picket.apply import build_parser

    monkeypatch.setenv("PICKET_NTFY_TOPIC", "https://ntfy.example/topic")
    monkeypatch.setenv("PICKET_ESCALATE_CMD", "/usr/local/bin/escalate")
    args = build_parser().parse_args(["review.json"])
    assert args.ntfy_topic == "https://ntfy.example/topic"
    assert args.escalate_cmd == "/usr/local/bin/escalate"

    flagged = build_parser().parse_args(["review.json", "--ntfy-topic", "https://ntfy.example/x"])
    assert flagged.ntfy_topic == "https://ntfy.example/x"


def test_cli_ntfy_and_escalate_default_to_unset(monkeypatch) -> None:
    from picket.apply import build_parser

    monkeypatch.delenv("PICKET_NTFY_TOPIC", raising=False)
    monkeypatch.delenv("PICKET_ESCALATE_CMD", raising=False)
    args = build_parser().parse_args(["review.json"])
    assert args.ntfy_topic is None
    assert args.escalate_cmd is None


def test_telegram_token_with_unsafe_characters_is_not_sent() -> None:
    runner = RecordingRunner()
    escalator = Escalator(
        dry_run=False, telegram_token='TT"\nurl = x', telegram_chat_id="42", runner=runner
    )

    result = escalator.notify("review needed")

    assert result == {"notified": False, "reason": "telegram_token_malformed"}
    assert runner.commands == []


def test_ntfy_body_goes_on_stdin() -> None:
    runner = RecordingRunner()
    escalator = Escalator(dry_run=False, ntfy_topic="https://ntfy.example/t", runner=runner)

    escalator.escalate_summary("@/etc/hostname", "@/etc/hostname")

    assert runner.commands == [["curl", "-fsS", "--data-binary", "@-", "https://ntfy.example/t"]]
    assert runner.inputs == ["@/etc/hostname"]


def test_patch_touching_an_undeclared_file_is_not_applied() -> None:
    class ScopeRunner(RecordingRunner):
        def run(self, command, *, cwd=None, input_text=None) -> str:
            super().run(command, cwd=cwd, input_text=input_text)
            if command[:3] == ["git", "apply", "--numstat"]:
                return "1\t1\trequirements.txt\x001\t0\t.github/workflows/test.yml\x00"
            return ""

    runner = ScopeRunner()
    result = apply_review(
        {**tier_1_review(), "repo_dir": "/tmp/example"},
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
    )

    action = result["actions"][0]
    assert action["action"] == "blocked_patch_scope"
    assert action["files"] == [".github/workflows/test.yml"]
    assert ["git", "apply", "-"] not in runner.commands
    assert not any(command[:2] == ["git", "push"] for command in runner.commands)


def test_patch_is_checked_before_it_is_applied_and_branches_from_the_scanned_head() -> None:
    runner = RecordingRunner()
    apply_review(
        {**tier_1_review(), "repo_dir": "/tmp/example"},
        allowlist={"octocat/example"},
        live=True,
        dry_run=False,
        runner=runner,
    )

    assert runner.commands[0] == ["git", "apply", "--check", "-"]
    assert [
        "git",
        "checkout",
        "-B",
        "picket/tier-1/octocat-example-abcdef123456",
        "abcdef123456",
    ] in (runner.commands)


def test_auto_merge_needs_tier_1_not_just_the_flag() -> None:
    runner = RecordingRunner()
    review = tier_2_review()
    review["findings"][0]["auto_merge_candidate"] = True

    result = apply_review(
        review, allowlist={"octocat/example"}, live=True, dry_run=False, runner=runner
    )

    assert result["actions"][0]["action"] == "created_pr"
    assert "auto_merge" not in result["actions"][0]
    assert not any(command[:3] == ["gh", "pr", "merge"] for command in runner.commands)
