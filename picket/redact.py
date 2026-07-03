"""Mask secret VALUES so Picket never copies a secret it found into the ledger,
a build artifact, the digest, or the logs.

A security tool must not be the thing that spreads your secrets. When the regex
scanners catch a line like `api_key = "sk-live-abcd1234"`, the matched line is the
finding's evidence, and that evidence flows into state/*.json on disk, the Telegram
digest (a cloud service), and the logs. (The CI upload of state/ as a public
artifact was removed as the primary fix; this masks the value at the source
regardless.) This masks the value while keeping the key name, so the
alert is still actionable ("api_key leaked in config.py:14") without exposing the
secret itself.

Applied only to secret-class evidence, so over-masking a long token here is the
safe direction: better to mask a non-secret than to leak a real one.
"""

from __future__ import annotations

import re

MASK = "***REDACTED***"

# A quoted value of 4+ chars: 'sk-live-...' / "ghp_...".
_QUOTED = re.compile(r"(['\"])[^'\"]{4,}(['\"])")
# A bare value of 8+ chars after a key/value separator: token=abc12345, KEY: abc123...
_BARE = re.compile(r"([:=]\s*)([A-Za-z0-9_\-./+]{8,})")


def redact(text: str) -> str:
    """Replace secret-looking values with MASK, leaving surrounding context."""
    if not text:
        return text
    text = _QUOTED.sub(lambda m: f"{m.group(1)}{MASK}{m.group(2)}", text)
    text = _BARE.sub(lambda m: f"{m.group(1)}{MASK}", text)
    return text
