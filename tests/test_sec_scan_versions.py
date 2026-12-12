from __future__ import annotations

import pytest

from picket.sec_scan import dependency_findings_from_patch
from picket.tiers import annotate_finding

REPO = "octocat/example"


def bump(path: str, before: str, after: str) -> str:
    return (
        f"--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-{before}\n+{after}\n"
    )


@pytest.mark.parametrize(
    ("path", "before", "after", "from_v", "to_v", "update_type"),
    [
        ("package.json", '"react": "^17.0.2"', '"react": "^18.2.0"', "17.0.2", "18.2.0", "major"),
        ("package.json", '"react": "^17.0.2"', '"react": "^27.0.3"', "17.0.2", "27.0.3", "major"),
        ("requirements.txt", "django==4.2.1", "django==4.2.2", "4.2.1", "4.2.2", "patch"),
        ("requirements.txt", "numpy==12.1.0", "numpy==12.2.0", "12.1.0", "12.2.0", "minor"),
        ("Cargo.toml", 'serde = "1.0.190"', 'serde = "1.0.193"', "1.0.190", "1.0.193", "patch"),
    ],
)
def test_versions_parse_whole_and_classify(path, before, after, from_v, to_v, update_type) -> None:
    findings = dependency_findings_from_patch(REPO, bump(path, before, after))
    assert len(findings) == 1
    finding = findings[0]
    assert (finding["from_version"], finding["to_version"]) == (from_v, to_v)
    assert finding["update_type"] == update_type


def test_multi_digit_major_bump_is_never_tier_1() -> None:
    # 17.x -> 27.x once read as 7.0.2 -> 7.0.3 (a patch), which would have made a
    # major bump an auto-merge candidate. It must stay review-only.
    patch = bump("package.json", '"react": "^17.0.2"', '"react": "^27.0.3"')
    finding = annotate_finding(dependency_findings_from_patch(REPO, patch)[0])
    assert finding["tier"] == "tier-2"
    assert finding["auto_merge_candidate"] is False
