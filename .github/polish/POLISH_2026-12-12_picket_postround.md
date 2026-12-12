# Polish: Picket (whole repo), round 1 re-rate

*Generated 2026-12-12 by Claude via the Polish protocol (Endenza `plugins/endenza/skills/polish/`).*

Re-rated every one of the 29 categories from evidence at the cleanup head (`7f95179`), not from round 0's notes. Same subject, objectives, bars and weights as `.github/polish/POLISH_2026-12-12_picket.md`. Ratings file: `.github/polish/dossier/ratings/round-1.json`.

## Summary

```
Polish round 1: OVERALL 67.6/100 -> 73.5/100 (+5.9)
  craft 68.1 -> 73.6/100 · fit 67.1 -> 73.5/100

Top 3 closed gaps:
1. docs.architecture (Architecture doc): 3.5 -> 8.3
2. showcase.evidence (Evidence it works): 3.0 -> 7.3
3. showcase.story (Story for a cold reviewer): 5.5 -> 7.3

Top 3 still open:
1. ops.first-run: at 4.0; the diff scan cannot run on a fresh install, and the fix needs an owner design call
2. docs.claims: at 5.5; README.md overstates three things and is held for open PR #6
3. docs.readme: at 6.5; README.md does not name all passes or link the new docs, also held for PR #6

Reports:
- .github/polish/POLISH_2026-12-12_picket.md (audit + plan)
- .github/polish/POLISH_2026-12-12_picket_postround.md (re-rate)
```

Bars: none met yet (OVERALL 73.5 against 85; nine categories below 7; four weight-5 categories below 8).

## What round 1 changed

- `ARCHITECTURE.md` (new): passes, data flow, tier order, a gate table with file and line, what leaves the machine, state files, known gaps.
- `examples/scan-walkthrough/` (new): a synthetic delta, the real review and dry-run apply output, and a README; checked by `tests/test_example_walkthrough.py`.
- `picket/sec_scan.py`: version parsing fix. Building the example showed that a multi-digit major version lost its leading digits ("^17.0.2" read as 7.0.2), so a 17.x to 27.x bump could classify as a patch and land in tier 1. Round 0 rated tiering without catching this; round 0's 8.0 craft for safety.tiering was too generous at the time. Now fixed and pinned by `tests/test_sec_scan_versions.py`.
- `picket/apply.py`: `--ntfy-topic` and `--escalate-cmd` default to `PICKET_NTFY_TOPIC` and `PICKET_ESCALATE_CMD`, as the other passes already do; two tests.
- `tests/test_delta.py` (new): `picket/delta.py` against a throwaway local git repo.
- `SETUP.md`: names the claude CLI as a prerequisite of the audit sprint only, links ARCHITECTURE.md.
- Comments in `picket/sec_scan.py`, `picket/prefilter.py` and one test no longer point at a private instance's history; `.gitignore` adds `.venv/` and `.DS_Store`.
- Tests: 96 passed at `c22f70f`, 111 passed at `7f95179`. `ruff check .` clean before and after.

Nothing here touches README.md, picket/fix_proposer.py, tests/test_fix_proposer.py or any workflow file (open PRs #3-#6).

## 2. Per-theme tables

### Documentation

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| DOCS1 | README first screen | 7.0 | 6.0 | 5 | 6.5 | 4.0 | One-line pitch (README.md:3-5), a tier table (README.md:21-25), a quickstart (README.md:30-58) and test commands (README.md:88-93). It does not mention the deep-audit sprint (bin/audit-sprint.sh), model-drafted fixes (picket/fix_proposer.py) or the orphan-alert pass (bin/run-once.sh:57-62), and has no status line. It says Python 3.11+ (README.md:86) while ruff targets py39 (pyproject.toml:7). Unchanged this round: README.md is held for open PR #6. ARCHITECTURE.md and examples/ now exist for it to link. Fit: Serves the tiered-autonomy pitch, but hides the most AI-relevant layer from the reviewer the portfolio is aimed at. Weight: The portfolio links here; the README is the first and often only thing read. Evidence: `README.md:21`, `README.md:86`, `bin/audit-sprint.sh`, `ARCHITECTURE.md`, `pyproject.toml:7` |
| DOCS2 | Claims match the code | 5.5 | 5.5 | 5 | 5.5 | 4.5 | README.md is unchanged (held for PR #6), so its three mismatches stand: 'enables auto-merge' (README.md:77-80) against a direct squash-merge (picket/automerge.py:209-216); 'nothing leaves your GitHub' (README.md:67-68) against the drafting call (picket/fix_proposer.py:130) and Telegram/ntfy; a quickstart dry run that scans no diffs on a fresh install (picket/delta.py:45-47). Fit: ARCHITECTURE.md now states the true data flow and the first-run gap, so an honest account exists in the repo; the front page still overstates. Weight: A security tool that overstates what it does loses the reader's trust at once. Evidence: `README.md:67`, `README.md:77`, `picket/automerge.py:209`, `ARCHITECTURE.md`, `picket/delta.py:45` |
| DOCS3 | SETUP guide | 8.5 | 8.5 | 3 | 8.5 | 1.5 | Least-privilege table (SETUP.md:16-24), key storage (SETUP.md:42-47), and now a section naming the claude CLI as a prerequisite of the audit sprint only, plus a link to ARCHITECTURE.md (SETUP.md:59-70). Fit: Covers every prerequisite a user meets; it still does not mention the first-run gap, which ARCHITECTURE.md carries. Weight: Needed to run Layer 2, but a reviewer reads it second, if at all. Evidence: `SETUP.md:16`, `SETUP.md:59`, `ARCHITECTURE.md` |
| DOCS4 | Architecture doc | 8.0 | 8.5 | 4 | 8.3 | 2.0 | ARCHITECTURE.md maps the five passes (ARCHITECTURE.md:11-19), the diff-scan data flow and tier order (ARCHITECTURE.md:24-56), a ten-row gate table with file:line (ARCHITECTURE.md:77-90), what leaves the machine, state files and three known gaps (ARCHITECTURE.md:115-128). Line references will drift as code moves; picket/checkpoints.py is described but not named. Fit: Puts the tiered-autonomy design in one place a reviewer can read in five minutes; not yet linked from the README. Weight: Fifteen modules and three passes; without a map a reviewer cannot see the design. Evidence: `ARCHITECTURE.md:77`, `ARCHITECTURE.md:115`, `picket/apply.py:142` |
| DOCS5 | Overview site | 7.5 | 6.5 | 3 | 7.0 | 3.5 | Single static page with reduced-motion support (docs/index.html:153) and mobile breakpoints (docs/index.html:50, docs/index.html:110); local assets resolve (docs/favicon.svg). Read as code only; not rendered in a browser in this pass. Fit: Matches the README, so it carries the same gaps: no audit sprint, no model drafting. Weight: The README links it first; it is the visual pitch, but the code is what gets judged. Evidence: `docs/index.html:153`, `docs/index.html:50`, `docs/favicon.svg` |
| DOCS6 | Repo metadata | 5.0 | 5.0 | 1 | 5.0 | 5.0 | Description is set, but the repo has no homepage field and no topics (GitHub API, read 2026-12-12), while the README links the site (README.md:7). Fit: A reviewer on the GitHub page does not see the site link in the sidebar. Weight: Helps discovery from the GitHub page; nothing breaks without it. Evidence: `README.md:7` |

### Safety model and tiered autonomy

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SAFETY1 | Tier classification | 8.0 | 8.5 | 5 | 8.3 | 2.0 | classify_finding orders secrets, auth/payment, dependencies, then defaults to review (picket/tiers.py:99-141). Building the example exposed a feeder bug round 0 missed: the version regex read '^17.0.2' as 7.0.2, so a 17.x to 27.x bump classified as a patch (tier 1). Fixed in picket/sec_scan.py:24-26 and pinned by tests/test_sec_scan_versions.py. Rules still carry no docstrings; substring path markers over-escalate (picket/tiers.py:81-85). Fit: Implements the three-tier promise exactly; ambiguous input lands in tier 2. Weight: Load-bearing: every action Picket takes follows from the tier. Evidence: `picket/tiers.py:99`, `picket/sec_scan.py:26`, `tests/test_sec_scan_versions.py`, `tests/test_tiers.py:30` |
| SAFETY2 | Dry-run default and live gates | 9.0 | 9.0 | 5 | 9.0 | 1.0 | A write needs --live, --execute and an allowlisted repo (picket/apply.py:142-143); the allowlist ships empty (config/live_allowlist.txt); checkpoints only on live runs (picket/apply.py:311); audit sprint shadow by default (picket/fix_proposer.py:204). New: tests/test_example_walkthrough.py runs review then apply with --live and an allowlisted repo in dry-run and asserts zero runner commands and no checkpoint file. Fit: Exactly the 'dry-run safe' promise in README.md:27-28. Weight: Load-bearing: 'ships dry-run safe' is the first promise a user relies on. Evidence: `picket/apply.py:142`, `picket/apply.py:311`, `config/live_allowlist.txt`, `tests/test_example_walkthrough.py` |
| SAFETY3 | Secret redaction | 8.0 | 8.5 | 5 | 8.3 | 2.0 | Values are masked at the source and key names kept (picket/redact.py:21-35, picket/sec_scan.py:143); the deep sweep redacts too (picket/auditors.py); CI does not upload state/ (.github/workflows/picket.yml:49-53). Eight tests (tests/test_redact.py, tests/test_sec_scan_redaction.py). Fit: Keeps alerts actionable without exposing the value, which is the stated aim. Weight: A security tool must never be the thing that spreads a secret. Evidence: `picket/redact.py:21`, `picket/sec_scan.py:143`, `.github/workflows/picket.yml:49`, `tests/test_sec_scan_redaction.py:39` |
| SAFETY4 | Trusted-author auto-merge | 7.5 | 7.5 | 4 | 7.5 | 2.5 | evaluate_pr is a pure function that lists every reason to skip (picket/automerge.py:93-117); eighteen tests (tests/test_automerge.py:35-238). A security item is held for the owner. Fit: Matches the 'only when green, not a fork, no sensitive path' rule; the held item keeps it from full marks. Weight: The one path where Picket merges code by itself. Evidence: `picket/automerge.py:93`, `tests/test_automerge.py:47` |
| SAFETY5 | Model-drafted fix safety | 6.0 | 6.5 | 4 | 6.3 | 4.0 | Shadow by default (picket/fix_proposer.py:204); a second model call must PASS, else the finding escalates (picket/fix_proposer.py:229-233); tested (tests/test_fix_proposer.py:119). On main there is no git apply check or file-scope check before the review; open PR #6 adds both. A further security item is held for the owner. Fit: Fits 'only asks you about the rest', but the hard gates are not yet on main. Weight: The AI part a lab reviewer will look at hardest. Evidence: `picket/fix_proposer.py:204`, `picket/fix_proposer.py:229`, `tests/test_fix_proposer.py:119` |
| SAFETY6 | Workflow permissions | 7.0 | 7.5 | 3 | 7.3 | 3.0 | test.yml and picket.yml are read-only (.github/workflows/test.yml:8-9, .github/workflows/picket.yml:16-17); auto-merge.yml runs on pull_request_target without checking out PR code and only for dependabot (.github/workflows/auto-merge.yml:16). Actions are pinned by tag, not commit. A security item is held for the owner. Fit: Mostly least-privilege, which matches the project's own advice. Weight: A security repo's own CI is part of its credibility. Evidence: `.github/workflows/test.yml:8`, `.github/workflows/auto-merge.yml:16` |

### Engineering craft

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| ENG1 | Module structure | 8.0 | 8.0 | 4 | 8.0 | 2.0 | Fifteen modules with one job each; a Runner protocol makes every shell-out injectable (picket/apply.py:22-49), which is why the tests need no network. tiers, review, delta, checkpoints and prefilter have no module docstring (picket/tiers.py:1). Fit: The seams follow the passes, so each tier rule can be read alone. Weight: Clean seams are what make the safety rules testable. Evidence: `picket/apply.py:22`, `picket/tiers.py:1` |
| ENG2 | Error handling | 7.5 | 8.0 | 3 | 7.8 | 2.5 | One bad repo is skipped with a warning (picket/prefilter.py:208-216); an unreadable alert endpoint counts as none, with a warning (picket/prefilter.py:157-166); one failed merge does not stop the rest (picket/automerge.py:215-220). But bin/run-once.sh:28 prints only '(skipped <repo>)' and hides the reason. Fit: Keeps the 'quiet helper' running across a whole account. Weight: A sweep over dozens of repos must not die on one. Evidence: `picket/prefilter.py:208`, `picket/automerge.py:215`, `bin/run-once.sh:28` |
| ENG3 | Lint, format and versions | 7.0 | 6.5 | 3 | 6.8 | 3.5 | ruff check passes with E, F, I, UP, B, SIM (pyproject.toml:10-11). ruff format would change 13 of 34 files. ruff targets py39 (pyproject.toml:7), CI runs 3.12, README says 3.11+. No type checker. Fit: Clean lint, but the version story is three different numbers. Weight: Cheap signals a reviewer checks in seconds. Evidence: `pyproject.toml:7`, `pyproject.toml:11`, `README.md:86` |
| ENG4 | CLI ergonomics | 6.5 | 7.0 | 2 | 6.8 | 3.5 | argparse throughout, but several flags do nothing: --json and --dry-run in picket/review.py:240-241, --dry-run in picket/delta.py:80 and picket/prefilter.py:229. Most flags have no help text (picket/apply.py:322-336). Fit: Works for the wrapper scripts; a user reading --help learns little. Weight: Users run the shell wrappers; the Python CLIs are internal steps. Evidence: `picket/review.py:240`, `picket/apply.py:322` |
| ENG5 | Shell scripts | 8.0 | 8.0 | 2 | 8.0 | 2.0 | All five use set -euo pipefail; bash 3.2 empty-array guard (bin/changed_repos.sh:68-73); bash -n passes on all five. No shellcheck in CI. Fit: Portable to the macOS default bash the project targets. Weight: Thin wrappers; they matter because they are the entry points. Evidence: `bin/changed_repos.sh:68`, `bin/run-once.sh:10` |

### Testing and verification

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| TEST1 | Unit test suite | 8.0 | 8.0 | 5 | 8.0 | 2.0 | 111 tests pass in about 0.5 s offline (python3 -m pytest -q at HEAD), up from 96. New: tests/test_delta.py runs fetch_delta against a throwaway local git repo; tests/test_sec_scan_versions.py pins version parsing. bin/gh_app_token.py still has no tests. Fit: Covers the decision logic well; the plumbing that feeds it is untested. Weight: Load-bearing: the tests are the proof behind every safety claim. Evidence: `tests/test_delta.py`, `tests/test_sec_scan_versions.py`, `bin/gh_app_token.py` |
| TEST2 | Safety invariants pinned by tests | 8.5 | 9.0 | 4 | 8.8 | 1.5 | Each gate pinned (tests/test_tiers.py:30, tests/test_apply_and_escalate.py:46, tests/test_automerge.py:65), and now a diff-to-action test (tests/test_example_walkthrough.py) and a test that a multi-digit major bump stays tier 2 (tests/test_sec_scan_versions.py). The drafting gates wait on PR #6. Fit: Pins the tiered-autonomy promise gate by gate. Weight: Each gate needs a test that fails if the gate is removed. Evidence: `tests/test_example_walkthrough.py`, `tests/test_sec_scan_versions.py`, `tests/test_automerge.py:65` |
| TEST3 | CI runs the checks | 7.5 | 7.0 | 3 | 7.3 | 3.0 | test.yml runs ruff and pytest on every PR (.github/workflows/test.yml:19-24), but lints only picket and tests, not bin (.github/workflows/test.yml:22), on one Python (3.12). Fit: Guards the code; not the scripts, and not the README's 3.11 floor. Weight: Shows the badge-level discipline a reviewer expects. Evidence: `.github/workflows/test.yml:22` |

### Operations

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| OPS1 | First run end to end | 4.0 | 4.0 | 5 | 4.0 | 6.0 | Unchanged code: a repo with no checkpoint is listed as new (picket/prefilter.py:78), refused for having no last_sha (picket/delta.py:45-47), and expected in a local clone no script creates (picket/delta.py:28-29); bin/run-once.sh:28 prints only '(skipped)'. Now pinned by tests/test_delta.py and written down in ARCHITECTURE.md (Known gaps). Fit: A user is now told the diff scan will not run on a fresh install; it still does not run. Weight: Load-bearing: the diff scan is Layer 2's headline and step 3 of the quickstart. Evidence: `picket/delta.py:45`, `picket/prefilter.py:78`, `bin/run-once.sh:28`, `ARCHITECTURE.md:117` |
| OPS2 | Scheduled operation | 6.0 | 5.5 | 3 | 5.8 | 4.5 | The Action skips cleanly when no App is set (.github/workflows/picket.yml:39-43) and keeps state/ off the public runner (.github/workflows/picket.yml:49-53), so checkpoints never persist between scheduled runs and every run starts fresh (and meets the first-run gap). A launchd template is provided, shadow by default (infra/com.example.picket-audit.plist). Fit: Still cannot scan incrementally from the cloud; ARCHITECTURE.md now tells the user to run the diff scan locally or keep state private. Weight: Unattended runs are how the bot is meant to live. Evidence: `.github/workflows/picket.yml:39`, `.github/workflows/picket.yml:49`, `infra/com.example.picket-audit.plist`, `ARCHITECTURE.md:123` |
| OPS3 | Configuration | 8.5 | 8.5 | 3 | 8.5 | 1.5 | config.example.env explains every key; secrets gitignored (.gitignore:1-5). picket.apply now defaults --ntfy-topic and --escalate-cmd to PICKET_NTFY_TOPIC and PICKET_ESCALATE_CMD (picket/apply.py:333-334), like picket/orphan_alerts.py:131-132, with two tests (tests/test_apply_and_escalate.py). Fit: Every pass now honours the one env file. Weight: Every setting a user needs goes through one env file. Evidence: `picket/apply.py:333`, `picket/orphan_alerts.py:131`, `config.example.env:14`, `tests/test_apply_and_escalate.py` |
| OPS4 | Notifications | 7.0 | 7.5 | 2 | 7.3 | 3.0 | Dry runs record what would be sent and send nothing (picket/apply.py:63-87); five tests (tests/test_apply_and_escalate.py:183-240). A security item is held for the owner. Fit: Delivers the 'nudge only when needed' promise. Weight: Optional add-on; matters only once a user goes live. Evidence: `picket/apply.py:63`, `tests/test_apply_and_escalate.py:197` |
| OPS5 | Cost at rest | 8.0 | 8.5 | 3 | 8.3 | 2.0 | The change check uses repo metadata and alert cursors only (picket/prefilter.py:67-98); the review step uses no model (picket/review.py:20-37); the audit sprint is gated per repo per dimension (picket/audit_ledger.py:1-11). No measured numbers for API calls or tokens per run. Fit: Matches 'costs nothing at rest' by design; not yet shown with numbers. Weight: 'Token-frugal' is in the pitch. Evidence: `picket/prefilter.py:67`, `picket/review.py:20`, `picket/audit_ledger.py:1` |

### Showcase readiness

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SHOWCASE1 | Story for a cold reviewer | 7.5 | 7.0 | 5 | 7.3 | 3.0 | ARCHITECTURE.md lays out the design (passes, tier order, gate table, data flow) and examples/scan-walkthrough/README.md walks one diff through all three tiers. The README (README.md:1-28) still pitches only Layers 1 and 2 and links neither. Fit: The material a lab reviewer wants now exists, one click deeper than it should be. Weight: The portfolio exists for this reader. Evidence: `ARCHITECTURE.md`, `examples/scan-walkthrough/README.md`, `README.md:1` |
| SHOWCASE2 | Evidence it works | 7.5 | 7.0 | 4 | 7.3 | 3.0 | examples/scan-walkthrough/ holds a synthetic delta, the real picket.review output and the real dry-run picket.apply output, with regeneration commands; tests/test_example_walkthrough.py fails if they drift. Building it found and fixed a real tiering bug. Still synthetic: no measured run on real repos. Fit: Shows a finding moving through every tier; a real-world run with numbers would make it stronger. Weight: Claims without output are what a reviewer discounts first. Evidence: `examples/scan-walkthrough/review.json`, `examples/scan-walkthrough/apply-dry-run.json`, `tests/test_example_walkthrough.py` |
| SHOWCASE3 | License and attribution | 9.0 | 9.0 | 2 | 9.0 | 1.0 | MIT LICENSE with year and holder (LICENSE:1-3); README states it (README.md:95-97). Fit: A template people copy needs a clear license, and has one. Weight: Needed for a template repo; a solved problem. Evidence: `LICENSE`, `README.md:95` |
| SHOWCASE4 | Repo hygiene | 7.5 | 7.0 | 3 | 7.3 | 3.0 | Comments in picket/sec_scan.py, picket/prefilter.py and tests/test_sec_scan_redaction.py no longer lean on a private instance's history; .gitignore adds .venv/ and .DS_Store (.gitignore:19-21). picket/fix_proposer.py:3, :15 and :232 still do (held for PR #6). Fit: A stranger meets references they cannot follow. Weight: A public template should read as made for strangers. Evidence: `picket/sec_scan.py:14`, `picket/prefilter.py:212`, `picket/fix_proposer.py:15`, `.gitignore` |

## 3. Composite score (importance-weighted /100)

```
theme                              CRAFT/10  FIT/10    WEIGHT(Σraw)   contrib
─────────────────────────────────────────────────────────────────────────────
Documentation (6 cats)                 7.02    6.74      21 (20.4%)     14.05
Safety model and tiered autonomy (6 cats)     7.69    8.02      26 (25.2%)     19.91
Engineering craft (5 cats)             7.46    7.54      14 (13.6%)     10.23
Testing and verification (3 cats)      8.04    8.08      12 (11.7%)      9.43
Operations (5 cats)                    6.34    6.41      16 (15.5%)      9.94
Showcase readiness (4 cats)            7.71    7.29      14 (13.6%)     10.25
─────────────────────────────────────────────────────────────────────────────
Σraw weight = 103
Overall Craft /100 = 10 × Σ(wᵢ·craftᵢ) = 73.6
Overall Fit   /100 = 10 × Σ(wᵢ·fitᵢ)   = 73.5
OVERALL       /100 = (Craft + Fit) / 2 = 73.5
```

**OVERALL 73.5 / 100** (craft 73.6, fit 73.5).

Bars: OVERALL ≥ 85: not met. No craft or fit below 7: not met (docs.readme, docs.claims, docs.site, docs.repo-meta, safety.drafting, eng.lint, eng.cli, ops.first-run, ops.schedule). Every weight-5 category at 8 or more: not met (docs.readme, docs.claims, ops.first-run, showcase.story).

## 4. Top 10 highest-leverage gaps

| # | Gap | Category | Gap × weight | Estimated cost | Round target |
|---|---|---|---|---|---|
| 1 | Owner design call, then seed-path and clone-path. | ops.first-run First run end to end | 30.0 | M | R2 |
| 2 | After PR #6: fix merge-wording and data-flow in README.md; quickstart-true needs the first-run fix. | docs.claims Claims match the code | 22.5 | S | R2 |
| 3 | After PR #6 lands: add all-passes, status and arch-link to README.md. | docs.readme README first screen | 20.0 | S | R2 |
| 4 | Land PR #6 (hard-gates); then re-rate. | safety.drafting Model-drafted fix safety | 16.0 | M | deferred |
| 5 | After PR #6: readme-links. | showcase.story Story for a cold reviewer | 15.0 | S | R2 |
| 6 | Owner design call on state-persists (private cache or local schedule only). | ops.schedule Scheduled operation | 13.5 | M | deferred |
| 7 | Add a redacted digest from a real dry run on the owner's own repos, if the owner approves. | showcase.evidence Evidence it works | 12.0 | S | R2 |
| 8 | Add all-passes to docs/index.html after the README settles; render-check it. | docs.site Overview site | 10.5 | M | R2 |
| 9 | After PR #6 (it touches fix_proposer.py): format-clean and one-version. | eng.lint Lint, format and versions | 10.5 | S | R2 |
| 10 | Add rules-documented (docstrings in picket/tiers.py). | safety.tiering Tier classification | 10.0 | S | R2 |

## Deltas against round 0

OVERALL 67.6 → 73.5 (Δ +5.9); craft 68.1 → 73.6; fit 67.1 → 73.5.

| Category | Before | After | Δ |
|---|---|---|---|
| docs.claims Claims match the code | 5.3 | 5.5 | +0.2 |
| docs.setup SETUP guide | 7.5 | 8.5 | +1.0 |
| docs.architecture Architecture doc | 3.5 | 8.3 | +4.8 |
| safety.dry-run Dry-run default and live gates | 8.8 | 9.0 | +0.2 |
| test.unit Unit test suite | 7.5 | 8.0 | +0.5 |
| test.safety-tests Safety invariants pinned by tests | 8.3 | 8.8 | +0.5 |
| ops.first-run First run end to end | 3.8 | 4.0 | +0.2 |
| ops.schedule Scheduled operation | 5.5 | 5.8 | +0.3 |
| ops.config Configuration | 7.5 | 8.5 | +1.0 |
| showcase.story Story for a cold reviewer | 5.5 | 7.3 | +1.8 |
| showcase.evidence Evidence it works | 3.0 | 7.3 | +4.3 |
| showcase.hygiene Repo hygiene | 6.8 | 7.3 | +0.5 |

## Stall guard

One round done. Round 1 closed 5.9 of the 17.4 points between round 0 and the 85 bar (34% of the remaining gap), well above the 10% weak-round line, so another round is worth running.

Round 2 would, after PR #6 merges:

1. README.md: name all four passes, add a status line with the first-run gap, link ARCHITECTURE.md and the walkthrough, fix the auto-merge wording and say what leaves GitHub (docs.readme, docs.claims, showcase.story).
2. First run, after the owner picks a design: seed checkpoints for new repos, create or refresh the clone the delta step reads, print why a repo was skipped (ops.first-run, eng.resilience).
3. Code polish: docstrings for the tier rules and the five modules without one, help text on every flag, one Python floor, `ruff format` across the tree, self-contained comments in fix_proposer.py, tests for bin/gh_app_token.py (safety.tiering, eng.structure, eng.cli, eng.lint, showcase.hygiene, test.unit).

If all three land, the estimate is OVERALL in the low 80s. The last points to 85 sit in the deferred rows: the drafting gates (PR #6), the held security items, the workflow work after dependabot PRs #3-#5, and one real measured run.

## Open questions for human judgment

1. **First run:** seed new repos with a baseline (scan nothing until the next push), or scan the default branch once on first sight?
2. **Scheduled Action:** document the cloud schedule as auto-merge and orphan passes only, or keep checkpoints somewhere private so it can scan diffs?
3. **README scope:** present the deep-audit sprint and model drafting as a third layer, or as an advanced, opt-in section?
4. **Real evidence:** may a redacted digest from a dry run on your own repos be added to `examples/`?
5. **Repo settings:** set the homepage field to the overview site and add topics?
6. **Held security items:** each needs an owner call; details are in the private report, not in this file.
