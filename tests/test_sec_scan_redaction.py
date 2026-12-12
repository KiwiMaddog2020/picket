"""The diff scanner must never persist a raw secret value into a finding.

`code_findings_from_patch` evidence flows into state/*.json on disk, the Telegram
digest, and the logs (the CI upload of state/ as a public artifact was removed as
the primary fix; this masks the value at the source regardless). A secret-kind
finding must carry the masked line, not the real value.
"""

from __future__ import annotations

from picket.sec_scan import code_findings_from_patch

REPO = "o/r"

_PATCH_WITH_SECRET = (
    "--- a/config.py\n"
    "+++ b/config.py\n"
    "@@ -1,0 +1,1 @@\n"
    "+api_key = 'sk-live-AKIA1REALLYLONGSECRET2VALUE'\n"
)

_PATCH_WITH_BARE_SECRET = (
    "--- a/.env\n"
    "+++ b/.env\n"
    "@@ -1,0 +1,1 @@\n"
    "+api_key=AKIA1REALLYLONGSECRET2VALUE\n"
)

_PATCH_WITH_CODE_REFS = (
    "--- a/app.py\n"
    "+++ b/app.py\n"
    "@@ -1,0 +1,3 @@\n"
    "+password = request.POST\n"
    "+api_key = settings.API_KEY\n"
    "+secret = get_secret_value()\n"
)


def test_secret_diff_finding_masks_value_keeps_key() -> None:
    findings = code_findings_from_patch(REPO, _PATCH_WITH_SECRET)
    secret_findings = [f for f in findings if f.get("kind") == "secret"]
    assert secret_findings, "the injected api_key line should be flagged as a secret"
    evidence = secret_findings[0]["evidence"]
    # The raw value is gone; the key name survives so the alert stays actionable.
    assert "sk-live-AKIA1REALLYLONGSECRET2VALUE" not in evidence
    assert "***REDACTED***" in evidence
    assert "api_key" in evidence


def test_bare_unquoted_secret_is_detected_and_masked() -> None:
    # The scanner used to require a QUOTED value, so bare env/CI syntax like
    # `api_key=AKIA1...` slipped detection entirely (redact only runs on findings
    # that already exist). A token-shaped bare value (16+ chars, has a digit) must
    # now be flagged AND masked.
    findings = code_findings_from_patch(REPO, _PATCH_WITH_BARE_SECRET)
    secret_findings = [f for f in findings if f.get("kind") == "secret"]
    assert secret_findings, "a bare unquoted api_key= secret must be flagged"
    evidence = secret_findings[0]["evidence"]
    assert "AKIA1REALLYLONGSECRET2VALUE" not in evidence
    assert "***REDACTED***" in evidence
    assert "api_key" in evidence


def test_ordinary_code_references_are_not_flagged_as_secrets() -> None:
    # The bare-secret arm must not flag dotted attribute access or function calls
    # (request.POST, settings.API_KEY, get_secret_value()) as leaked credentials;
    # that would flood CI escalation with false positives and train people to ignore it.
    findings = code_findings_from_patch(REPO, _PATCH_WITH_CODE_REFS)
    secret_findings = [f for f in findings if f.get("kind") == "secret"]
    assert not secret_findings, f"ordinary code must not be flagged as secret: {secret_findings}"
