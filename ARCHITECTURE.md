# How Picket works

Picket is a small set of Python modules and shell wrappers that run against the
GitHub API with a least-privilege GitHub App token. There is no server. This page
maps the passes, the data that flows between them, and every gate that stands
between a finding and a write to a repo.

For setup see [SETUP.md](SETUP.md). For one diff traced end to end, see
[examples/scan-walkthrough](examples/scan-walkthrough/README.md).

## The passes

| Pass | Entry point | When | Writes by default? |
|---|---|---|---|
| Layer 1: Dependabot everywhere | the `gh api` loop in the README | once, by hand | GitHub settings only |
| Diff scan | `bin/run-once.sh` | on a schedule | no (dry run) |
| Trusted-author auto-merge | `python3 -m picket.automerge` (also called by `run-once.sh`) | every pass | no (dry run) |
| Orphaned-alert check | `python3 -m picket.orphan_alerts` (also called by `run-once.sh`) | every pass | no (read-only; escalates only with `--execute`) |
| Deep-audit sprint | `bin/audit-sprint.sh` | weekly (launchd template in `infra/`) | no (shadow) |

`bin/gh_app_token.py --exec <command>` mints a short-lived installation token for
the App and runs the command with it as `GH_TOKEN`.

## Diff scan, step by step

```
bin/changed_repos.sh  ->  picket/prefilter.py   which repos changed? (metadata + alert cursors, no clone, no model)
bin/fetch_delta.sh    ->  picket/delta.py       base..HEAD diff and open alerts for one repo -> state/deltas/<repo>.json
python3 -m picket.review  (picket/review.py)    scan added lines (picket/sec_scan.py), tier each finding (picket/tiers.py)
python3 -m picket.apply   (picket/apply.py)     per tier: PR, PR for review, or escalate; write the checkpoint
```

- **prefilter** compares each repo's `pushedAt`, default-branch head and newest
  alert per kind against `state/checkpoints.json` (`picket/prefilter.py:67`).
  Unchanged repos cost one metadata call and nothing else.
- **delta** diffs the last checkpointed commit to HEAD in a local clone and
  collects open code-scanning, Dependabot and secret-scanning alerts
  (`picket/delta.py:36`).
- **sec_scan** reads only added lines. It flags dependency bumps in known
  manifest files, secret-looking assignments, and a few dangerous calls (`eval(`,
  `exec(`, `shell=True`, `pickle.loads`), and turns alert payloads into findings
  (`picket/sec_scan.py`). Secret values are masked before they are stored
  (`picket/redact.py`).
- **tiers** decides each finding's tier (`picket/tiers.py:99`), in this order:
  1. a secret or credential: tier 3, never written to;
  2. a path that looks like auth or payment code: tier 3, never written to;
  3. a dependency bump: tier 1 if patch or minor (an auto-merge candidate), else tier 2;
  4. a code-scanning finding: tier 2;
  5. a finding marked low-risk config: tier 1, but never auto-merged;
  6. anything else: tier 2.

  Path matching is by substring, so it over-escalates (a path with `author` in
  it counts as auth). That is the safe direction.
- **apply** opens a branch and PR for tier 1 and 2 (labels `picket`, the tier,
  and `needs-review` for tier 2), enables auto-merge on green CI only for tier-1
  auto-merge candidates, and escalates tier 3 (`picket/apply.py:238`).

## The deep-audit sprint

`picket/audit_sprint.py` runs over the repos in `config/live_allowlist.txt` only.

- **What is due.** For each repo it hashes the blob SHAs of the files each of four
  dimensions reads (deps, secret, sast, config) from one git-tree call
  (`picket/audit_inputs.py`). The ledger (`picket/audit_ledger.py`) marks a
  (repo, dimension) pair due when its hash moved, when it has fewer than two
  clean audits, or after 90 days. Quiet repos cost one tree call.
- **Audits.** `picket/auditors.py` reads GitHub's own scanners and a few posture
  checks (workflow token scopes, scanning switched off, a committed `.env`, an
  unprotected default branch), with an optional regex sweep where a scanner is off.
- **Fix proposals.** `picket/fix_proposer.py` decides per finding: defer
  dependency findings to the auto-merge and orphan passes, escalate repo-setting
  findings, and draft a fix for the rest. Drafting calls the `claude` CLI with the
  finding and the flagged file's content; a second call must answer PASS, or the
  finding escalates instead. A leaked secret always also gets a "rotate it" item.
- **Digest.** One summary goes to Telegram and ntfy if configured.

## Gates before any write

| Gate | Where |
|---|---|
| A repo write needs `--live`, `--execute` and the repo in the allowlist | `picket/apply.py:142` |
| The allowlist ships empty | `config/live_allowlist.txt` |
| Tier 3 never writes; it only escalates | `picket/apply.py:257`, `picket/tiers.py:99` |
| Checkpoints are written only on a live run with `--write-checkpoint` | `picket/apply.py:311` |
| Auto-merge needs a trusted author, not a draft, not a fork, a clean merge state and no sensitive path | `picket/automerge.py:93` |
| Auto-merge uses the same allowlist and dry-run default | `picket/automerge.py:198` |
| The audit sprint is shadow by default (`--go-live` to act) and covers allowlisted repos only | `picket/audit_sprint.py:132`, `picket/audit_sprint.py:211` |
| A drafted fix that fails the second check becomes an escalation, not a PR | `picket/fix_proposer.py:229` |
| Notifications are recorded but not sent in a dry run | `picket/apply.py:63` |
| CI never uploads `state/` from the public repo | `.github/workflows/picket.yml:49` |

The tests pin each of these: see `tests/test_apply_and_escalate.py`,
`tests/test_automerge.py`, `tests/test_tiers.py`, `tests/test_fix_proposer.py`
and `tests/test_example_walkthrough.py`.

## What leaves your machine

- Calls to the GitHub API, as the App.
- In the deep-audit sprint only: the flagged file's content and the finding, sent
  to the model behind the `claude` CLI to draft and check a fix. This happens in
  shadow mode too; shadow only stops the PR.
- If configured: Telegram messages and ntfy pings with a one-line summary of what
  needs you.

Secret values found by the scan are masked in stored state and in notifications.
A file sent for drafting is sent as it is in the repo.

## State on disk

All under `state/` (gitignored): `checkpoints.json` (last seen commit, push time
and alert cursor per repo), `deltas/` (one delta per changed repo per run),
`review.json`, and `audit-ledger.json`. Configuration lives in
`~/.config/picket/.env` (see `config.example.env`).

## Known gaps

- **First run of the diff scan.** A repo with no checkpoint is listed as changed,
  but `picket/delta.py:45` refuses it because there is no base commit to diff
  from, and it reads a local clone under `state/repos/` that no script creates.
  Dry runs never write checkpoints. So on a fresh install the diff scan skips
  every repo; the auto-merge and orphan passes still run. A seeding step is
  planned.
- **The scheduled Action.** `.github/workflows/picket.yml` keeps `state/` off the
  public runner, so checkpoints do not persist between scheduled runs and each run
  meets the first-run gap. Run the diff scan locally, or keep state somewhere
  private.
- **Python version.** CI runs 3.12, the README asks for 3.11+, and ruff targets
  3.9. One floor is planned.
