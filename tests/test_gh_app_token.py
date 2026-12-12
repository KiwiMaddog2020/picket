"""bin/gh_app_token.py: JWT shape, installation lookup, and how the token is handled.

openssl and curl are stubbed, so these run offline and need no App key.
"""

from __future__ import annotations

import base64
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "gh_app_token.py"
_spec = importlib.util.spec_from_file_location("gh_app_token", SCRIPT)
assert _spec and _spec.loader
tok = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tok)


def _decode(segment: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4)))


def test_base64url_strips_padding() -> None:
    assert tok.base64url(b"a") == "YQ"
    assert "=" not in tok.base64url(b"ab")


def test_build_jwt_has_rs256_header_and_a_ten_minute_window(monkeypatch) -> None:
    signed: list[str] = []

    def fake_sign(signing_input: str, key_path: Path, openssl_bin: str = "openssl") -> str:
        signed.append(signing_input)
        return "SIG"

    monkeypatch.setattr(tok, "sign_rs256", fake_sign)
    jwt = tok.build_jwt("12345", Path("key.pem"), now=1_000_000)

    header, payload, signature = jwt.split(".")
    assert _decode(header) == {"alg": "RS256", "typ": "JWT"}
    # Backdated 60 s for clock skew; GitHub caps App JWTs at 10 minutes.
    assert _decode(payload) == {"iat": 999_940, "exp": 1_000_540, "iss": "12345"}
    assert signature == "SIG"
    assert signed == [f"{header}.{payload}"]


def test_sign_rs256_pipes_the_input_to_openssl(monkeypatch) -> None:
    calls: list[tuple[list[str], bytes]] = []

    def fake_run(cmd, *, input, check, capture_output):
        calls.append((cmd, input))
        return subprocess.CompletedProcess(cmd, 0, stdout=b"\x01\x02", stderr=b"")

    monkeypatch.setattr(tok.subprocess, "run", fake_run)
    assert tok.sign_rs256("head.body", Path("/k.pem")) == "AQI"
    assert calls == [(["openssl", "dgst", "-sha256", "-sign", "/k.pem", "-binary"], b"head.body")]


def test_gh_api_json_keeps_the_token_off_the_command_line(monkeypatch) -> None:
    seen: dict = {}

    def fake_run(cmd, *, input, check, capture_output, text):
        seen["cmd"], seen["input"] = cmd, input
        return subprocess.CompletedProcess(cmd, 0, stdout='{"ok": true}', stderr="")

    monkeypatch.setattr(tok.subprocess, "run", fake_run)
    result = tok.gh_api_json(["/app/installations/7/access_tokens", "-X", "POST"], token="j.w.t")

    assert result == {"ok": True}
    assert seen["cmd"][:4] == ["curl", "-fsS", "-X", "POST"]
    assert seen["cmd"][-1] == "https://api.github.com/app/installations/7/access_tokens"
    assert not any("j.w.t" in part for part in seen["cmd"])
    assert seen["input"] == 'header = "Authorization: Bearer j.w.t"\n'


def test_gh_api_json_refuses_a_token_that_could_break_the_config_line() -> None:
    with pytest.raises(RuntimeError):
        tok.gh_api_json(["/app"], token='x"\nurl = "https://example.invalid')


def test_gh_api_json_returns_none_on_an_empty_body(monkeypatch) -> None:
    monkeypatch.setattr(
        tok.subprocess,
        "run",
        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout="  \n", stderr=""),
    )
    assert tok.gh_api_json(["/app"], token="t") is None


def _installations(monkeypatch, payload) -> None:
    monkeypatch.setattr(tok, "gh_api_json", lambda args, *, token, gh_bin="gh": payload)


def test_explicit_installation_id_wins(monkeypatch) -> None:
    _installations(monkeypatch, AssertionError("should not be called"))
    found = tok.resolve_installation_id(
        app_jwt="j", explicit_installation_id="99", owner="octocat", gh_bin="gh"
    )
    assert found == "99"


def test_installation_is_found_by_owner(monkeypatch) -> None:
    _installations(
        monkeypatch,
        [{"id": 1, "account": {"login": "someone"}}, {"id": 2, "account": {"login": "octocat"}}],
    )
    found = tok.resolve_installation_id(
        app_jwt="j", explicit_installation_id=None, owner="octocat", gh_bin="gh"
    )
    assert found == "2"


def test_unknown_owner_is_an_error(monkeypatch) -> None:
    _installations(monkeypatch, [{"id": 1, "account": {"login": "someone"}}])
    with pytest.raises(RuntimeError, match="no GitHub App installation"):
        tok.resolve_installation_id(
            app_jwt="j", explicit_installation_id=None, owner="octocat", gh_bin="gh"
        )


def test_single_installation_is_used_without_an_owner(monkeypatch) -> None:
    _installations(monkeypatch, [{"id": 5, "account": {"login": "someone"}}])
    found = tok.resolve_installation_id(
        app_jwt="j", explicit_installation_id=None, owner=None, gh_bin="gh"
    )
    assert found == "5"


def test_several_installations_without_an_owner_is_an_error(monkeypatch) -> None:
    _installations(monkeypatch, [{"id": 5}, {"id": 6}])
    with pytest.raises(RuntimeError, match="multiple installations"):
        tok.resolve_installation_id(
            app_jwt="j", explicit_installation_id=None, owner=None, gh_bin="gh"
        )


def test_mint_requires_a_token_in_the_response(monkeypatch) -> None:
    monkeypatch.setattr(tok, "build_jwt", lambda app_id, key_path: "jwt")
    _installations(monkeypatch, {"expires_at": "soon"})
    with pytest.raises(RuntimeError, match="did not return an installation token"):
        tok.mint_installation_token(
            app_id="1", key_path=Path("k"), installation_id="3", owner=None, gh_bin="gh"
        )


def test_main_prints_metadata_but_never_the_token(monkeypatch, tmp_path, capsys) -> None:
    key = tmp_path / "app.pem"
    key.write_text("not a real key", encoding="utf-8")
    monkeypatch.setattr(
        tok,
        "mint_installation_token",
        lambda **kw: {"token": "ghs_SECRETVALUE", "installation_id": "3", "expires_at": "later"},
    )

    assert tok.main(["--app-id", "1", "--key", str(key)]) == 0
    out = capsys.readouterr().out
    assert "ghs_SECRETVALUE" not in out
    assert json.loads(out) == {"expires_at": "later", "installation_id": "3", "token_minted": True}


def test_main_exec_passes_the_token_in_the_environment(monkeypatch, tmp_path) -> None:
    key = tmp_path / "app.pem"
    key.write_text("not a real key", encoding="utf-8")
    monkeypatch.setattr(
        tok,
        "mint_installation_token",
        lambda **kw: {"token": "ghs_X", "installation_id": "3", "expires_at": None},
    )
    execs: list[tuple] = []
    monkeypatch.setattr(tok.os, "execvpe", lambda file, args, env: execs.append((file, args, env)))

    tok.main(["--app-id", "1", "--key", str(key), "--exec", "bin/run-once.sh", "--live"])

    (file, args, env) = execs[0]
    assert (file, args) == ("bin/run-once.sh", ["bin/run-once.sh", "--live"])
    assert env["GH_TOKEN"] == "ghs_X"


def test_main_needs_an_app_id_and_an_existing_key(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("PICKET_APP_ID", raising=False)
    monkeypatch.delenv("APP_ID", raising=False)
    with pytest.raises(SystemExit, match="PICKET_APP_ID"):
        tok.main(["--key", "k.pem"])
    with pytest.raises(SystemExit, match="does not exist"):
        tok.main(["--app-id", "1", "--key", str(tmp_path / "missing.pem")])
