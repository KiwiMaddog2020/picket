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
| Seed new repos | `python3 -m picket.seed` | once per new repo | no (dry run; `--write` writes local state only) |
| Diff scan | `bin/run-once.sh` | on a schedule | no (dry run) |
| Trusted-author auto-merge | `python3 -m picket.automerge` (also called by `run-once.sh`) | every pass | no (dry run) |
| Orphaned-alert check | `python3 -m picket.orphan_alerts` (also called by `run-once.sh`) | every pass | no (read-only; escalates only with `--execute`) |
| Deep-audit sprint | `bin/audit-sprint.sh` | weekly (launchd template in `infra/`) | no (shadow) |

`bin/gh_app_token.py --exec <command>` mints a short-lived installation token for
the App and runs the command with it as `GH_TOKEN`.

## Diff scan, step by step

```
bin/changed_repos.sh  ->  picket/prefilter.py   which repos changed? (metadata + alert cursors, no clone, no model)
bin/fetch_delta.sh    ->  picket/delta.py       last_sha..remote head diff and open alerts -> state/deltas/<repo>.json
python3 -m picket.review  (picket/review.py)    scan added lines (picket/sec_scan.py), tier each finding (picket/tiers.py)
python3 -m picket.apply   (picket/apply.py)     per tier: PR, PR for review, or escalate; write the checkpoint
```

- **prefilter** compares each repo's `pushedAt`, default-branch head and newest
  alert per kind against `state/checkpoints.json` (`picket/prefilter.py:75`).
  Unchanged repos cost one metadata call and three alert reads.
- **delta** clones the repo into `state/repos/` the first time it needs it,
  fetches the remote's default branch, diffs the last checkpointed commit to that
  head, and collects open code-scanning, Dependabot and secret-scanning alerts
  (`picket/delta.py:70`). It records the push time and the newest alert per kind,
  which the review carries through so a live run can write a complete checkpoint.
  Secret-scanning alerts are requested without their values.
- **sec_scan** reads only added lines. It flags dependency bumps in known
  manifest files, secret-looking assignments, and a few dangerous calls (`eval(`,
  `exec(`, `shell=True`, `pickle.loads`), and turns alert payloads into findings
  (`picket/sec_scan.py`). Secret values are masked before they are stored
  (`picket/redact.py`).
- **tiers** decides each finding's tier (`picket/tiers.py:124`), in this order:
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
  auto-merge candidates, and escalates tier 3 (`picket/apply.py:293`). Before it
  applies a fix patch it runs `git apply --check` and refuses a patch that
  touches a file the finding does not name.

## First run

A repo Picket has never seen has no checkpoint, so there is no commit to diff
from and `picket/delta.py` refuses it; `bin/run-once.sh` prints the reason and
the command that fixes it. Seed once:

```sh
python3 -m picket.seed --repo octocat/example          # dry run: shows what it would record
python3 -m picket.seed --write                         # every repo in config/repos.txt
```

Seeding records only each repo's current default-branch head (`picket/seed.py:39`).
Code already on the branch is not diff-scanned; the deep-audit sprint covers
whole repos. Push time and alert cursors stay unset, so the next pass still
lists the repo and reviews its open alerts. A repo that already has a checkpoint
is never changed.

## Cost at rest

Measured by `tests/test_run_once_dry_run.py` against a stand-in `gh` that logs
every call: once a repo has a full checkpoint and nothing changed, a whole
`bin/run-once.sh` pass for it makes 8 GitHub API reads (4 for the change check:
one repo view and three alert lists; 2 for auto-merge; 2 for orphan alerts), no
clone, no fetch, and no model call. The diff scan never calls a model; only the
deep-audit sprint does, and its token use is not measured yet.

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
| A repo write needs `--live`, `--execute` and the repo in the allowlist | `picket/apply.py:159` |
| The allowlist ships empty | `config/live_allowlist.txt` |
| Tier 3 never writes; it only escalates | `picket/apply.py:312`, `picket/tiers.py:124` |
| A fix patch must pass `git apply --check` and touch only the files its finding names | `picket/apply.py:209` |
| Only a tier-1 finding gets auto-merge, whatever else the finding says | `picket/apply.py:273` |
| Checkpoints are written only on a live run with `--write-checkpoint` | `picket/apply.py:366` |
| Auto-merge needs a trusted author, not a draft, not a fork, a clean merge state, a complete file list and no sensitive path | `picket/automerge.py:97` |
| Auto-merge merges only the head commit it evaluated | `picket/automerge.py:233` |
| Auto-merge uses the same allowlist and dry-run default | `picket/automerge.py:216` |
| The audit sprint is shadow by default (`--go-live` to act) and covers allowlisted repos only | `picket/audit_sprint.py:125`, `picket/audit_sprint.py:132` |
| A drafted fix that fails the second check becomes an escalation, not a PR | `picket/fix_proposer.py:230` |
| Notifications are recorded but not sent in a dry run | `picket/apply.py:71` |
| CI never uploads `state/` from the public repo | `.github/workflows/picket.yml:49` |

The tests pin each of these: see `tests/test_apply_and_escalate.py`,
`tests/test_automerge.py`, `tests/test_tiers.py`, `tests/test_fix_proposer.py`,
`tests/test_example_walkthrough.py` and `tests/test_run_once_dry_run.py`, which
runs `bin/run-once.sh` end to end against a stand-in `gh` and checks that a pass
without an allowlisted repo makes no write call. `tests/test_architecture_doc.py`
fails if a `file:line` reference on this page stops pointing at its code.

## What leaves your machine

- Calls to the GitHub API, as the App.
- In the deep-audit sprint only: the flagged file's content and the finding, sent
  to the model behind the `claude` CLI to draft and check a fix. This happens in
  shadow mode too; shadow only stops the PR.
- If configured: Telegram messages and ntfy pings with a one-line summary of what
  needs you.

Secret values found by the scan are masked in stored findings and in
notifications. A file sent for drafting is sent as it is in the repo. Tokens
(the App JWT, the Telegram bot URL) are passed to `curl` on stdin, not on its
command line.

## State on disk

All under `state/` (gitignored): `checkpoints.json` (last seen commit, push time
and alert cursor per repo), `repos/` (one clone per scanned repo, made on first
use), `deltas/` (one delta per changed repo per run, readable by its owner only),
`review.json`, and `audit-ledger.json`.

## Configuration

Every setting is an environment variable, loaded from `~/.config/picket/.env`
(copy `config.example.env`). A flag of the same name overrides it.

| Variable | Used by | Meaning |
|---|---|---|
| `PICKET_OWNER` | `bin/changed_repos.sh`, seed, automerge, token | the account whose repos Picket watches |
| `PICKET_APP_ID`, `PICKET_APP_KEY` | `bin/gh_app_token.py` | the GitHub App and the path to its private key |
| `PICKET_APP_INSTALLATION_ID` | `bin/gh_app_token.py` | optional; found from the owner when unset |
| `PICKET_TRUSTED_PR_AUTHORS` | automerge | comma-separated logins; default `dependabot[bot]` |
| `PICKET_NTFY_TOPIC` | apply, orphan alerts, audit sprint | optional ntfy URL for loud pings |
| `PICKET_ESCALATE_CMD` | apply, orphan alerts, audit sprint | optional command run with the summary |
| `PICKET_TELEGRAM_BOT_TOKEN`, `PICKET_TELEGRAM_CHAT_ID` | apply, orphan alerts, audit sprint | optional Telegram heads-up |
| `PICKET_CHECKPOINT`, `PICKET_DELTA_DIR`, `PICKET_REPOS_FILE` | `bin/changed_repos.sh`, `bin/fetch_delta.sh` | override the default `state/` and `config/` paths |
| `GH_BIN` | shell wrappers | path to the `gh` CLI |

## Known gaps

- **The scheduled Action.** `.github/workflows/picket.yml` keeps `state/` off the
  public runner, so checkpoints do not persist between scheduled runs and each
  run starts unseeded: the diff scan skips every repo there, while the
  auto-merge and orphan passes still run. Run the diff scan locally, or keep
  state somewhere private.
- **Python version.** CI runs 3.12, the README asks for 3.11+, and ruff targets
  3.9. One floor is planned.
