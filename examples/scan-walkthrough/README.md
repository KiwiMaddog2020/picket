# Scan walkthrough: one diff through the three tiers

This folder shows Picket's diff scan on one small, made-up change set, from the
delta it fetches to the action it would take. The input is synthetic (no real
repo, no real secrets). The two output files are the real output of the code at
this commit, and `tests/test_example_walkthrough.py` fails if they ever drift.

## The input: `delta.json`

The shape `picket.delta` writes for one repo: the base and head commits, the
push time, the changed files, the unified diff, any open alerts and the newest
alert per kind (the review carries the last three through so a live run can
write a complete checkpoint). This diff makes four changes:

| Change | File | What Picket sees |
|---|---|---|
| `django` 4.2.1 to 4.2.2 | `requirements.txt` | a patch-level dependency bump |
| `react` 17.0.2 to 18.2.0 | `package.json` | a major dependency bump |
| `eval(expression)` added | `app/views.py` | an unsafe code pattern |
| `pickle.loads(data)` added | `app/auth/session.py` | an unsafe code pattern on an auth path |

## Step 1: review (`review.json`)

`python3 -m picket.review` scans only the added lines and sorts each finding
into a tier (rules in `picket/tiers.py`). No model is called.

| Finding | Tier | Why |
|---|---|---|
| django patch bump | 1 | patch or minor dependency update; an auto-merge candidate |
| react major bump | 2 | a major bump always needs a person |
| `eval` in `app/views.py` | 2 | a code-scanning finding needs review |
| `pickle.loads` in `app/auth/session.py` | 3 | the path touches auth, so it is alert-only and never written to |

The review's one-line proposal is "Escalate tier-3 findings; do not write to the
repo."

## Step 2: apply, dry run (`apply-dry-run.json`)

`python3 -m picket.apply` is dry-run by default. It reports what it *would* do
(open three PRs, escalate one finding), runs no git or gh command, sends no
notification and writes no checkpoint. A real write needs `--live --execute`
and the repo listed in `config/live_allowlist.txt`, which ships empty.

## Regenerate

From the repo root, with no `PICKET_*` notification variables set:

```sh
python3 -m picket.review examples/scan-walkthrough/delta.json > examples/scan-walkthrough/review.json
python3 -m picket.apply examples/scan-walkthrough/review.json > examples/scan-walkthrough/apply-dry-run.json
python3 -m pytest tests/test_example_walkthrough.py -q
```

How the passes fit together is in [ARCHITECTURE.md](../../ARCHITECTURE.md).
