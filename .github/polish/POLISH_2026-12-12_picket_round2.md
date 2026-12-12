# Polish: Picket, after round 2

*Generated 2026-12-12 by Claude via the Polish protocol (Endenza `plugins/endenza/skills/polish/`).*

Round 2 of the push to 80. Every one of the 29 categories was re-rated from evidence at the round-2 code head (`7484bb2`), with the same objectives and weights as round 0 and the target bar set to 80. README.md, picket/fix_proposer.py, tests/test_fix_proposer.py and all three workflow files are changed by other open PRs (#3-#6), so nothing here touches them; the categories they hold were re-read but could not move.

**Polish complete: OVERALL 73.5/100 → 78.7/100 (Δ +5.2)**
craft 73.6 → 80.1 · fit 73.5 → 77.3

Top 3 closed gaps:
1. ops.first-run (First run end to end): 4.0 → 7.3 (a seed command, clone on first use, and a diff against the remote head)
2. eng.cli (CLI ergonomics): 6.8 → 8.3 (help text on every flag; inert flags say so)
3. safety.automerge (Trusted-author auto-merge): 7.5 → 8.5 (see private notes)

Top 3 still open:
1. docs.claims: at 6.0; README.md still overstates two things and is held for PR #6
2. docs.readme: at 6.5; README.md does not name all passes, the seed step or the docs, held for PR #6
3. showcase.story: at 7.3; the design material exists but the README does not link it, held for PR #6

Reports:
- .github/polish/POLISH_2026-12-12_picket.md (audit + plan)
- .github/polish/POLISH_2026-12-12_picket_postround.md (round 1)
- .github/polish/POLISH_2026-12-12_picket_round2.md (this file)

**What round 2 changed:**

- `picket/seed.py` (new): records each unseeded repo's current head; dry run unless `--write`; never moves an existing checkpoint; leaves alert cursors unset so open alerts are still reviewed. SETUP.md gains a seeding step; ARCHITECTURE.md a First run section.
- `picket/delta.py`: clones into `state/repos/` on first use and diffs to the fetched remote default-branch head. Before this, the diff ran against the clone's checked-out commit, which a fetch never moves, so new commits did not reach the scan. It also records push time and alert cursors, which `picket/review.py` now carries through, so a live `--write-checkpoint` run records a complete checkpoint (before, quiet repos with alerts were re-listed every pass).
- `picket/apply.py`, `picket/automerge.py`, `picket/prefilter.py`, `bin/gh_app_token.py`: hardened (see private notes), each change pinned by tests.
- `bin/run-once.sh` prints why a repo was skipped.
- Docstrings on every module, the tier rules beside `classify_finding`, help text on every flag.
- New tests: `tests/test_gh_app_token.py`, `tests/test_seed.py`, `tests/test_redaction_exits.py`, `tests/test_architecture_doc.py` (fails when a file:line citation drifts) and `tests/test_run_once_dry_run.py` (runs `bin/run-once.sh` end to end against a stand-in `gh`: no write call without an allowlisted repo, a complete checkpoint on a live run, 8 API reads for a quiet repo).
- `ruff format` on every file except `picket/fix_proposer.py` (held).

**Checks at the round 2 head:**

- `python3 -m pytest -q`: 155 passed (111 at round 1).
- `ruff check .` (picket, tests and bin): clean. `ruff format --check .`: 45 of 46 files formatted; the one left is `picket/fix_proposer.py`, held for PR #6.
- `shellcheck bin/*.sh` (shellcheck-py 0.11): no findings. `bash -n` on all five scripts: clean.
- `python3 -m picket.<module> --help` for apply, automerge, delta, prefilter, review, seed, orphan_alerts and audit_sprint: every flag has help text.

## 2. Per-theme tables

### Documentation

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| DOCS1 | README first screen | 7.0 | 6.0 | 5 | 6.5 | 4.0 | Unchanged and held for open PR #6, which edits README.md: one-line pitch (README.md:3-5), tier table (README.md:21-25), quickstart (README.md:30-58). It names neither the deep-audit sprint (bin/audit-sprint.sh), model drafting (picket/fix_proposer.py) nor the orphan-alert pass, has no status line, and does not mention the new seed step (picket/seed.py) or link ARCHITECTURE.md. Fit: Serves the tiered-autonomy pitch but hides the most AI-relevant layer and the first-run step from the reviewer the portfolio aims at. Weight: The portfolio links here; the README is the first and often only thing read. Evidence: `README.md:21`, `README.md:86`, `bin/audit-sprint.sh`, `picket/seed.py` |
| DOCS2 | Claims match the code | 6.0 | 6.0 | 5 | 6.0 | 4.0 | README.md is still held for PR #6, so 'enables auto-merge' (README.md:77-80, against the direct squash-merge in picket/automerge.py:233-237) and 'nothing leaves your GitHub' (README.md:67-68) stand. The first-run part moved: a fresh-install dry run now prints why each repo is skipped and the exact seed command (bin/run-once.sh:27-33, pinned by tests/test_run_once_dry_run.py), and SETUP.md:51-65 documents seeding, but the README quickstart still does not. Fit: ARCHITECTURE.md and SETUP.md are now accurate end to end; the front page is the one place that still overstates. Weight: A security tool that overstates what it does loses the reader's trust at once. Evidence: `README.md:67`, `README.md:77`, `picket/automerge.py:233`, `bin/run-once.sh:27`, `SETUP.md:51` |
| DOCS3 | SETUP guide | 9.0 | 9.0 | 3 | 9.0 | 1.0 | Least-privilege table (SETUP.md:16-24), key storage (SETUP.md:40-49), and a new step 4 that seeds repos with a preview and a write command and links the first-run section (SETUP.md:51-65); the claude CLI is named as a sprint-only prerequisite (SETUP.md:75-79). Fit: A user following it top to bottom now gets a working diff scan; it says plainly what seeding leaves out. Weight: Needed to run Layer 2, but a reviewer reads it second, if at all. Evidence: `SETUP.md:51`, `SETUP.md:16`, `picket/seed.py` |
| DOCS4 | Architecture doc | 9.0 | 8.5 | 4 | 8.8 | 1.5 | ARCHITECTURE.md now has a first-run section, a gate table of thirteen rows including the patch-scope and merge-pinning gates, and a table of every PICKET_* variable. tests/test_architecture_doc.py fails when any file:line citation stops holding its expected code; it caught one drift (picket/seed.py:38 to :39) while this round was written. Fit: One page a reviewer can read in five minutes, and it cannot silently go stale; still not linked from the README. Weight: Fifteen modules and three passes; without a map a reviewer cannot see the design. Evidence: `ARCHITECTURE.md`, `tests/test_architecture_doc.py`, `picket/apply.py:209` |
| DOCS5 | Overview site | 7.5 | 6.5 | 3 | 7.0 | 3.5 | Unchanged: single static page with reduced-motion support (docs/index.html:153) and mobile breakpoints (docs/index.html:50, docs/index.html:110). Not rendered in a browser this round. Fit: Matches the README, so it carries the same gaps: no audit sprint, no model drafting. Weight: The README links it first; it is the visual pitch, but the code is what gets judged. Evidence: `docs/index.html:153`, `docs/index.html:50`, `docs/favicon.svg` |
| DOCS6 | Repo metadata | 5.0 | 5.0 | 1 | 5.0 | 5.0 | Unchanged: description set, no homepage field and no topics (GitHub API, read 2026-12-12), while the README links the site (README.md:7). Fit: A reviewer on the GitHub page does not see the site link in the sidebar. Weight: Helps discovery from the GitHub page; nothing breaks without it. Evidence: `README.md:7` |

### Safety model and tiered autonomy

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SAFETY1 | Tier classification | 8.5 | 8.5 | 5 | 8.5 | 1.5 | classify_finding now carries the six rules and their order in its docstring (picket/tiers.py:124-140), and each helper says what it matches and why (picket/tiers.py:71, :90, :109). Its feeder changed this round: picket/delta.py diffed base..HEAD of a clone that was fetched but never advanced, so new commits never reached the tiering at all; it now diffs against the fetched remote head (picket/delta.py:93-97, tests/test_delta.py). Substring path markers still over-escalate (picket/tiers.py:102). Fit: Implements the three-tier promise, and now on the commits that actually landed. Weight: Load-bearing: every action Picket takes follows from the tier. Evidence: `picket/tiers.py:124`, `picket/delta.py:93`, `tests/test_delta.py`, `tests/test_tiers.py` |
| SAFETY2 | Dry-run default and live gates | 9.5 | 9.0 | 5 | 9.3 | 1.0 | A write still needs --live, --execute and an allowlisted repo (picket/apply.py:159-160); the allowlist ships empty. New: tests/test_run_once_dry_run.py runs bin/run-once.sh end to end with real git and Python against a stand-in gh, with no flags and with --live --execute --write-checkpoint, and asserts no PR, merge, label or clone call in either case. Fit: The 'dry-run safe' promise in README.md:27-28 is now pinned at the shell level, where users run it. Weight: Load-bearing: 'ships dry-run safe' is the first promise a user relies on. Evidence: `picket/apply.py:159`, `tests/test_run_once_dry_run.py`, `config/live_allowlist.txt` |
| SAFETY3 | Secret redaction | 8.5 | 9.0 | 5 | 8.8 | 1.5 | Values are masked at the source (picket/redact.py:29, picket/sec_scan.py:156). New: tests/test_redaction_exits.py sends one raw value through the diff and checks four exits for it: review JSON, audit ledger, audit digest and notification text. See private notes. Fit: Each place Picket writes or sends now has a test that fails if a raw value reaches it. Weight: A security tool must never be the thing that spreads a secret. Evidence: `tests/test_redaction_exits.py`, `picket/redact.py:29`, `picket/sec_scan.py:156`, `picket/delta.py:150` |
| SAFETY4 | Trusted-author auto-merge | 8.5 | 8.5 | 4 | 8.5 | 1.5 | evaluate_pr is a pure function that lists every reason to skip (picket/automerge.py:97-126), and the merge call sits at picket/automerge.py:233-241; 22 tests (tests/test_automerge.py). See private notes. Fit: Matches the 'only when green, not a fork, no sensitive path' rule; see private notes. Weight: The one path where Picket merges code by itself. Evidence: `picket/automerge.py:97`, `picket/automerge.py:233`, `tests/test_automerge.py` |
| SAFETY5 | Model-drafted fix safety | 6.5 | 7.0 | 4 | 6.8 | 3.5 | picket/fix_proposer.py is unchanged (held for open PR #6, which adds an apply check, a file-scope check and stricter verdict parsing before the model review). The executor every drafted fix goes through gained deterministic gates this round (picket/apply.py:209-224, :273-276), pinned in tests/test_apply_and_escalate.py. See private notes. Fit: The write path now has deterministic gates; the pre-review gates still wait on PR #6. Weight: The AI part a lab reviewer will look at hardest. Evidence: `picket/apply.py:209`, `picket/apply.py:273`, `tests/test_apply_and_escalate.py`, `picket/fix_proposer.py:230` |
| SAFETY6 | Workflow permissions | 7.0 | 7.5 | 3 | 7.3 | 3.0 | Unchanged; all three workflow files are held by dependabot PRs #3-#5. test.yml and picket.yml are read-only (.github/workflows/test.yml:8-9, .github/workflows/picket.yml:16-17); actions are pinned by tag. See private notes. Fit: Mostly least-privilege, which matches the project's own advice. Weight: A security repo's own CI is part of its credibility. Evidence: `.github/workflows/test.yml:8`, `.github/workflows/auto-merge.yml:16` |

### Engineering craft

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| ENG1 | Module structure | 8.5 | 8.5 | 4 | 8.5 | 1.5 | Sixteen modules with one job each (picket/seed.py is new); the Runner protocol keeps every shell-out injectable (picket/apply.py:30-57). Every module now opens with a docstring saying what it does and what it never does (picket/tiers.py:1, picket/delta.py:1, picket/checkpoints.py:1). Fit: The seams follow the passes, and each file now says which pass it serves. Weight: Clean seams are what make the safety rules testable. Evidence: `picket/apply.py:30`, `picket/tiers.py:1`, `picket/seed.py:1` |
| ENG2 | Error handling | 8.5 | 8.5 | 3 | 8.5 | 1.5 | One bad repo is skipped with a warning (picket/prefilter.py:223-235); an unreadable alert endpoint counts as none (picket/prefilter.py:164-177); one failed merge does not stop the rest (picket/automerge.py:239-241). bin/run-once.sh now prints the last line of each skip's error (bin/run-once.sh:27-33), and a stray non-git directory under state/repos/ is refused with a clear message (picket/delta.py:58-59). Fit: Keeps the quiet helper running across an account and tells the user why a repo was passed over. Weight: A sweep over dozens of repos must not die on one. Evidence: `bin/run-once.sh:27`, `picket/prefilter.py:223`, `picket/delta.py:58` |
| ENG3 | Lint, format and versions | 7.5 | 6.5 | 3 | 7.0 | 3.5 | ruff check . is clean over picket/, tests/ and bin/. ruff format --check leaves one file of 46 unformatted: picket/fix_proposer.py, held for PR #6. Versions still disagree: ruff targets py39 (pyproject.toml:7), CI runs 3.12, README says 3.11+; moving ruff to py311 flags picket/fix_proposer.py:29, so it waits on PR #6 too. No type checker. Fit: Clean lint and format outside the held file; the version story is still three numbers. Weight: Cheap signals a reviewer checks in seconds. Evidence: `pyproject.toml:7`, `picket/fix_proposer.py:29` |
| ENG4 | CLI ergonomics | 8.5 | 8.0 | 2 | 8.3 | 2.0 | Every flag of every python -m picket.* entry point and of bin/gh_app_token.py now has help text; the flags kept for symmetry say so (--json and --dry-run in picket/review.py:67-78, --dry-run in picket/delta.py:129-134 and picket/prefilter.py:259-264). Checked with --help on each module. Fit: A user reading --help now learns what each flag does and which ones are inert. Weight: Users run the shell wrappers; the Python CLIs are internal steps. Evidence: `picket/review.py:67`, `picket/apply.py:375`, `bin/gh_app_token.py` |
| ENG5 | Shell scripts | 8.5 | 8.0 | 2 | 8.3 | 2.0 | All five scripts use set -euo pipefail; shellcheck 0.11 (pip shellcheck-py) reports nothing on bin/*.sh and bash -n passes; bin/run-once.sh is now exercised end to end by tests/test_run_once_dry_run.py. shellcheck is not in CI (workflow files held). Fit: Portable to macOS bash 3.2; lint is clean, but only checked by hand. Weight: Thin wrappers; they matter because they are the entry points. Evidence: `bin/run-once.sh:10`, `tests/test_run_once_dry_run.py` |

### Testing and verification

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| TEST1 | Unit test suite | 9.0 | 8.5 | 5 | 8.8 | 1.5 | 155 tests pass offline in under 10 s (python3 -m pytest -q at 7484bb2), up from 111. New: tests/test_gh_app_token.py (15 tests, openssl and curl stubbed), tests/test_seed.py, clone and remote-head cases in tests/test_delta.py, tests/test_redaction_exits.py, tests/test_architecture_doc.py, and an end-to-end shell test. Fit: The plumbing that feeds the decision logic (token, clone, seed, wrapper script) is now covered too. Weight: Load-bearing: the tests are the proof behind every safety claim. Evidence: `tests/test_gh_app_token.py`, `tests/test_seed.py`, `tests/test_run_once_dry_run.py` |
| TEST2 | Safety invariants pinned by tests | 9.0 | 9.0 | 4 | 9.0 | 1.0 | Each gate pinned (tests/test_tiers.py, tests/test_apply_and_escalate.py, tests/test_automerge.py), and this round adds pins for the patch-scope, tier-1-only merge and merge-pinning gates, plus a shell-level no-write test (tests/test_run_once_dry_run.py). The drafting gates of PR #6 bring their own tests. Fit: Pins the tiered-autonomy promise gate by gate, now including the wrapper users run. Weight: Each gate needs a test that fails if the gate is removed. Evidence: `tests/test_apply_and_escalate.py`, `tests/test_automerge.py`, `tests/test_run_once_dry_run.py` |
| TEST3 | CI runs the checks | 7.5 | 7.0 | 3 | 7.3 | 3.0 | Unchanged workflow (held by dependabot PRs): test.yml runs ruff on picket and tests and pytest on 3.12 (.github/workflows/test.yml:19-24); the new tests run there automatically, bin/ is not linted in CI. Fit: Guards the code; not the scripts, and not the README's 3.11 floor. Weight: Shows the badge-level discipline a reviewer expects. Evidence: `.github/workflows/test.yml:22` |

### Operations

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| OPS1 | First run end to end | 7.5 | 7.0 | 5 | 7.3 | 3.0 | python3 -m picket.seed records each unseeded repo's current head (dry run unless --write; never moves an existing checkpoint; alert cursors left unset so open alerts are still reviewed) (picket/seed.py:39-63). picket/delta.py clones into state/repos/ on first use (picket/delta.py:54-67) and diffs to the fetched remote head. A skipped repo prints the seed command (bin/run-once.sh:27-33). Pinned by tests/test_seed.py, tests/test_delta.py and tests/test_run_once_dry_run.py. Fit: A fresh install works after one documented step (SETUP.md:51-65); the README quickstart does not show that step yet, and seeding baselines at the current head rather than scanning history (a choice documented in ARCHITECTURE.md, First run). Weight: Load-bearing: the diff scan is Layer 2's headline and step 3 of the quickstart. Evidence: `picket/seed.py:39`, `picket/delta.py:54`, `bin/run-once.sh:27`, `SETUP.md:51` |
| OPS2 | Scheduled operation | 6.0 | 5.5 | 3 | 5.8 | 4.5 | Unchanged: the Action skips cleanly with no App (.github/workflows/picket.yml:39-43) and keeps state/ off the public runner (.github/workflows/picket.yml:49-53), so every scheduled run starts unseeded and the diff scan skips each repo there, now with the reason printed. A launchd template is shadow by default (infra/com.example.picket-audit.plist). Fit: Still cannot scan incrementally from the cloud; ARCHITECTURE.md now tells the user to run the diff scan locally or keep state private. Weight: Unattended runs are how the bot is meant to live. Evidence: `.github/workflows/picket.yml:39`, `.github/workflows/picket.yml:49`, `infra/com.example.picket-audit.plist`, `ARCHITECTURE.md:123` |
| OPS3 | Configuration | 9.0 | 9.0 | 3 | 9.0 | 1.0 | config.example.env explains every key; ARCHITECTURE.md now lists every PICKET_* variable, the passes that read it and its meaning in one table, including the path overrides read only by the shell wrappers (bin/changed_repos.sh:5-6, bin/fetch_delta.sh:5-6). picket.seed defaults --owner to PICKET_OWNER like the other passes. Fit: One env file, one table that says who reads what. Weight: Every setting a user needs goes through one env file. Evidence: `ARCHITECTURE.md`, `config.example.env:14`, `picket/seed.py` |
| OPS4 | Notifications | 8.5 | 8.5 | 2 | 8.5 | 1.5 | Dry runs record what would be sent and send nothing (picket/apply.py:71-101); eight tests (tests/test_apply_and_escalate.py). See private notes. Fit: Delivers the 'nudge only when needed' promise; see private notes. Weight: Optional add-on; matters only once a user goes live. Evidence: `picket/apply.py:71`, `picket/apply.py:112`, `tests/test_apply_and_escalate.py` |
| OPS5 | Cost at rest | 9.0 | 8.5 | 3 | 8.8 | 1.5 | The change check reads metadata and alert cursors only (picket/prefilter.py:75-106); review uses no model. Round 1 rated this 8.0 while a gap made it untrue in practice: review dropped push time and alert cursors, so a live run never recorded them and every repo with alerts was re-listed each pass. Now carried through (picket/review.py:45-49). Measured: tests/test_run_once_dry_run.py counts 8 GitHub reads, no clone and no model call for a whole pass over a quiet repo, published in ARCHITECTURE.md (Cost at rest). Fit: 'Costs nothing at rest' holds and is shown with a number for the diff scan; the audit sprint's token use is still unmeasured, so the objective stays open. Weight: 'Token-frugal' is in the pitch. Evidence: `tests/test_run_once_dry_run.py`, `picket/review.py:45`, `ARCHITECTURE.md` |

### Showcase readiness

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SHOWCASE1 | Story for a cold reviewer | 7.5 | 7.0 | 5 | 7.3 | 3.0 | ARCHITECTURE.md and examples/scan-walkthrough/README.md carry the design; the README (README.md:1-28) still pitches only Layers 1 and 2 and links neither (held for PR #6). Fit: The material a lab reviewer wants now exists, one click deeper than it should be. Weight: The portfolio exists for this reader. Evidence: `ARCHITECTURE.md`, `examples/scan-walkthrough/README.md`, `README.md:1` |
| SHOWCASE2 | Evidence it works | 8.0 | 7.0 | 4 | 7.5 | 3.0 | examples/scan-walkthrough/ holds a synthetic delta (now with push time and alert cursors), the real review and dry-run apply output, checked by tests/test_example_walkthrough.py. New: tests/test_run_once_dry_run.py drives the whole pass through real git with a stand-in gh, showing a diff become a tier-1 finding and a complete checkpoint. Still no measured run on real repos. Fit: Shows the full pass working, but synthetic; a real-world run with numbers would close it. Weight: Claims without output are what a reviewer discounts first. Evidence: `examples/scan-walkthrough/review.json`, `tests/test_run_once_dry_run.py` |
| SHOWCASE3 | License and attribution | 9.0 | 9.0 | 2 | 9.0 | 1.0 | MIT LICENSE with year and holder (LICENSE:1-3); README states it (README.md:95-97). Unchanged. Fit: A template people copy needs a clear license, and has one. Weight: Needed for a template repo; a solved problem. Evidence: `LICENSE`, `README.md:95` |
| SHOWCASE4 | Repo hygiene | 7.5 | 7.0 | 3 | 7.3 | 3.0 | Unchanged: picket/fix_proposer.py:3, :15 and :232 still lean on a private instance's history (held for PR #6). The new files read for strangers. Fit: A stranger meets references they cannot follow. Weight: A public template should read as made for strangers. Evidence: `picket/sec_scan.py:14`, `picket/prefilter.py:212`, `picket/fix_proposer.py:15`, `.gitignore` |

## 3. Composite score (importance-weighted /100)

```
theme                              CRAFT/10  FIT/10    WEIGHT(Σraw)   contrib
─────────────────────────────────────────────────────────────────────────────
Documentation (6 cats)                 7.40    6.93      21 (20.4%)     14.61
Safety model and tiered autonomy (6 cats)     8.21    8.35      26 (25.2%)     20.90
Engineering craft (5 cats)             8.29    7.93      14 (13.6%)     11.02
Testing and verification (3 cats)      8.62    8.29      12 (11.7%)      9.85
Operations (5 cats)                    7.91    7.56      16 (15.5%)     12.01
Showcase readiness (4 cats)            7.86    7.29      14 (13.6%)     10.29
─────────────────────────────────────────────────────────────────────────────
Σraw weight = 103
Overall Craft /100 = 10 × Σ(wᵢ·craftᵢ) = 80.1
Overall Fit   /100 = 10 × Σ(wᵢ·fitᵢ)   = 77.3
OVERALL       /100 = (Craft + Fit) / 2 = 78.7
```

**OVERALL 78.7 / 100** (craft 80.1, fit 77.3).

Bars: OVERALL ≥ 80: not met. No craft or fit below 7: not met (docs.readme, docs.claims, docs.site, docs.repo-meta, safety.drafting, eng.lint, ops.schedule). Every weight-5 category at 8 or more: not met (docs.readme, docs.claims, ops.first-run, showcase.story).

## 4. Top 10 highest-leverage gaps

| # | Gap | Category | Gap × weight | Estimated cost | Round target |
|---|---|---|---|---|---|
| 1 | After PR #6 lands: add all-passes, status and arch-link to README.md, and the seed step to the quickstart. | docs.readme README first screen | 20.0 | S | R2 |
| 2 | After PR #6: fix merge-wording and data-flow in README.md, and add the seed step to its quickstart (quickstart-true). | docs.claims Claims match the code | 20.0 | S | R2 |
| 3 | After PR #6: add the seed step to the README quickstart. Owner check: baseline-at-head is the chosen first-run policy. | ops.first-run First run end to end | 15.0 | M | R3 |
| 4 | After PR #6: readme-links. | showcase.story Story for a cold reviewer | 15.0 | S | R2 |
| 5 | Land PR #6 (hard-gates); then re-rate and resolve the remaining held item. | safety.drafting Model-drafted fix safety | 14.0 | M | deferred |
| 6 | Owner design call on state-persists (private cache or local schedule only). | ops.schedule Scheduled operation | 13.5 | M | deferred |
| 7 | Add a redacted digest from a real dry run on the owner's own repos, if the owner approves. | showcase.evidence Evidence it works | 12.0 | S | R2 |
| 8 | Add all-passes to docs/index.html after the README settles; render-check it. Live page: needs Kevin's review of any wording. | docs.site Overview site | 10.5 | M | R2 |
| 9 | After PR #6: format picket/fix_proposer.py and set one Python floor (one-version). | eng.lint Lint, format and versions | 10.5 | S | R2 |
| 10 | After dependabot PRs #3-#5: sha-pin and owner-item. | safety.ci-hardening Workflow permissions | 9.0 | S | deferred |

## Deltas against round 1

OVERALL 73.5 → 78.7 (Δ +5.2); craft 73.6 → 80.1; fit 73.5 → 77.3.

| Category | Before | After | Δ |
|---|---|---|---|
| docs.claims Claims match the code | 5.5 | 6.0 | +0.5 |
| docs.setup SETUP guide | 8.5 | 9.0 | +0.5 |
| docs.architecture Architecture doc | 8.3 | 8.8 | +0.5 |
| safety.tiering Tier classification | 8.3 | 8.5 | +0.2 |
| safety.dry-run Dry-run default and live gates | 9.0 | 9.3 | +0.3 |
| safety.redaction Secret redaction | 8.3 | 8.8 | +0.5 |
| safety.automerge Trusted-author auto-merge | 7.5 | 8.5 | +1.0 |
| safety.drafting Model-drafted fix safety | 6.3 | 6.8 | +0.5 |
| eng.structure Module structure | 8.0 | 8.5 | +0.5 |
| eng.resilience Error handling | 7.8 | 8.5 | +0.7 |
| eng.lint Lint, format and versions | 6.8 | 7.0 | +0.2 |
| eng.cli CLI ergonomics | 6.8 | 8.3 | +1.5 |
| eng.shell Shell scripts | 8.0 | 8.3 | +0.3 |
| test.unit Unit test suite | 8.0 | 8.8 | +0.8 |
| test.safety-tests Safety invariants pinned by tests | 8.8 | 9.0 | +0.2 |
| ops.first-run First run end to end | 4.0 | 7.3 | +3.3 |
| ops.config Configuration | 8.5 | 9.0 | +0.5 |
| ops.notify Notifications | 7.3 | 8.5 | +1.2 |
| ops.cost Cost at rest | 8.3 | 8.8 | +0.5 |
| showcase.evidence Evidence it works | 7.3 | 7.5 | +0.2 |

## Stall guard

Round 2 closed 5.2 of the 6.5 points between round 1 and the 80 target (80%), so it is not a weak round. The remaining 1.3 points sit almost entirely in categories held by other open PRs: README.md (docs.readme, docs.claims, showcase.story, the quickstart part of ops.first-run) and picket/fix_proposer.py (safety.drafting, eng.lint, showcase.hygiene) are changed by PR #6, and the workflow files (safety.ci-hardening, test.ci-tests, eng.shell) by PRs #3-#5. A third round before those land would move less than 10% of the gap, so the push stops here until they do.

## Open questions for human judgment

- First-run policy: seeding baselines each repo at its current head, so existing code is never diff-scanned (the deep-audit sprint covers it) while open alerts still are. Keep this, or diff new repos against their full history?
- Once PR #6 lands: README edits for all passes, the seed step, the merge wording and what leaves GitHub, then a re-rate; these are the steps to 80.
- Scheduled Action: persist state privately, or keep the diff scan local only.
- Repo metadata: set the homepage field and topics.
