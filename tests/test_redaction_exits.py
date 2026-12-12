"""A secret the scan finds must not reach any place Picket writes or sends.

One raw value goes in at the diff; each exit is checked for it: the review JSON
on disk, the audit ledger, the audit digest, and the notification text.
"""

from __future__ import annotations

import json

from picket.apply import Escalator, apply_review
from picket.audit_ledger import record_audit
from picket.audit_sprint import render_audit_digest
from picket.fix_proposer import plan_fix
from picket.review import review_delta

RAW = "AKIA1REALLYLONGSECRET2VALUE"
PATCH = (
    "--- a/config.py\n"
    "+++ b/config.py\n"
    "@@ -1,0 +1,2 @@\n"
    f"+api_key = 'sk-live-{RAW}'\n"
    f"+DB_PASSWORD={RAW}9\n"
)


def reviewed() -> dict:
    return review_delta({"repo": "octocat/example", "patch": PATCH, "alerts": {}})


def test_review_json_holds_no_raw_value() -> None:
    review = reviewed()
    assert len(review["findings"]) == 2
    assert all(f["tier"] == "tier-3" for f in review["findings"])
    assert RAW not in json.dumps(review)


def test_audit_ledger_holds_no_raw_value() -> None:
    ledger = record_audit(
        {"repos": {}},
        "octocat/example",
        "secret",
        input_hash="h",
        findings=reviewed()["findings"],
        now="2026-12-12T00:00:00Z",
    )
    assert RAW not in json.dumps(ledger)


def test_audit_digest_holds_no_raw_value() -> None:
    plans = [plan_fix(finding) for finding in reviewed()["findings"]]
    digest = render_audit_digest(
        {"proposed": [], "rotations": plans, "escalations": plans, "deferred": []},
        sprint_index=1,
        repos_audited=["octocat/example"],
        shadow=True,
    )
    assert "ROTATE" in digest
    assert RAW not in digest


def test_notifications_hold_no_raw_value() -> None:
    escalator = Escalator(dry_run=True)
    apply_review(reviewed(), allowlist=set(), escalator=escalator)
    assert escalator.notifications
    assert RAW not in "\n".join(escalator.notifications)
    assert RAW not in json.dumps(escalator.events)
