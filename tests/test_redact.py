from __future__ import annotations

from picket.redact import MASK, redact


def test_masks_quoted_secret_keeps_key() -> None:
    out = redact("api_key = 'sk-live-abcd1234efgh'")
    assert "sk-live-abcd1234efgh" not in out
    assert "api_key" in out
    assert MASK in out


def test_masks_double_quoted() -> None:
    out = redact('token = "ghp_AAAABBBBCCCCDDDD"')
    assert "ghp_AAAABBBBCCCCDDDD" not in out
    assert MASK in out


def test_masks_bare_value_after_separator() -> None:
    out = redact("AWS_SECRET=abcd1234efgh5678")
    assert "abcd1234efgh5678" not in out
    assert "AWS_SECRET" in out


def test_leaves_short_non_secret_text_alone() -> None:
    # a short version number or a plain sentence has nothing secret-shaped to mask
    assert redact("version = 1.2.3") == "version = 1.2.3"
    assert redact("the deploy finished cleanly") == "the deploy finished cleanly"


def test_empty_is_safe() -> None:
    assert redact("") == ""
