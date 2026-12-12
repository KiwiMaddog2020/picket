# Polish: Picket (whole repo), round 0

*Generated 2026-12-12 by Claude via the Polish protocol (Endenza `plugins/endenza/skills/polish/`).*

## 1. Subject + bar

- **Subject:** the whole Picket repository at `c22f70f` (code, tests, scripts, docs, CI, overview site source).
- **Project:** Picket
- **Project objectives (from README.md:3-28):** watch every repo an owner has, fix only the safe things itself (patch and minor dependency bumps on green CI), route everything else to a human through three tiers (review PR or alert only), ship dry-run safe, and cost nothing at rest.
- **Bar:** showcase-ready. A hiring reviewer at an AI lab opens this repo cold from Kevin's portfolio site. Bars: OVERALL >= 85, no craft or fit below 7, every weight-5 category at 8 or more.
- **Methodology:** three numbers per category (craft 0-10 with file:line evidence, fit 0-10 against the objectives above, weight 1-5 for importance). Score = (craft + fit) / 2, gap = 10 - min(craft, fit), OVERALL = 10 x weighted mean of scores. 29 categories across 6 themes. The arithmetic below is computed by the run's generator from `.github/polish/dossier/ratings/round-0.json`, not by hand.
- **Where these files live:** under `.github/polish/` because `docs/` is published by GitHub Pages and nothing from this review should go live on the site.
- **Open PRs left alone:** draft #6 (README.md, picket/fix_proposer.py, tests/test_fix_proposer.py) and dependabot #3, #4, #5 (workflow files). No row's Round 1 work touches those files.
- **Held items:** where a row says "a security item is held for the owner", the details went to the owner privately and are not written here.

## 2. Per-theme tables

### Documentation

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| DOCS1 | README first screen | 7.0 | 6.0 | 5 | 6.5 | 4.0 | One-line pitch (README.md:3-5), a tier table (README.md:21-25), a quickstart (README.md:30-58) and test commands (README.md:88-93). It does not mention the deep-audit sprint (bin/audit-sprint.sh), model-drafted fixes (picket/fix_proposer.py) or the orphan-alert pass (bin/run-once.sh:57-62), and has no status line. It says Python 3.11+ (README.md:86) while ruff targets py39 (pyproject.toml:7). Fit: Serves the tiered-autonomy pitch, but hides the most AI-relevant layer from the reviewer the portfolio is aimed at. Weight: The portfolio links here; the README is the first and often only thing read. Evidence: `README.md:21`, `README.md:86`, `bin/audit-sprint.sh`, `picket/fix_proposer.py:1`, `pyproject.toml:7` |
| DOCS2 | Claims match the code | 5.5 | 5.0 | 5 | 5.3 | 5.0 | README.md:77-80 says the add-on 'enables auto-merge', but automerge.py:209-216 squash-merges directly. README.md:67-68 says nothing leaves your GitHub, but the audit sprint sends file content to the claude CLI (fix_proposer.py:130) and alerts go to Telegram or ntfy (apply.py:74-99). README.md:47-51 promises a working dry run, but on a fresh install the diff scan skips every repo (delta.py:45-47). Fit: Each mismatch weakens the 'safe by design' message the project is built on. Weight: A security tool that overstates what it does loses the reader's trust at once. Evidence: `README.md:67`, `README.md:77`, `picket/automerge.py:209`, `picket/fix_proposer.py:130`, `picket/delta.py:45` |
| DOCS3 | SETUP guide | 8.0 | 7.0 | 3 | 7.5 | 3.0 | Exact least-privilege permission table (SETUP.md:16-24), an explicit no-Administration rule (SETUP.md:26-27) and safe key storage with chmod (SETUP.md:42-47). Fit: Covers the App well; does not say the audit sprint also needs the claude CLI, and does not point to how the passes fit together. Weight: Needed to run Layer 2, but a reviewer reads it second, if at all. Evidence: `SETUP.md:16`, `SETUP.md:42` |
| DOCS4 | Architecture doc | 3.5 | 3.5 | 4 | 3.5 | 6.5 | No architecture doc exists. The design lives only in module docstrings (picket/audit_ledger.py:1-11, picket/fix_proposer.py:1-19, picket/automerge.py:1-19), and five modules have none (picket/tiers.py, picket/review.py, picket/delta.py). Fit: The tiered-autonomy design is the point of the project and is not written down in one place. Weight: Fifteen modules and three passes; without a map a reviewer cannot see the design. Evidence: `picket/audit_ledger.py:1`, `picket/automerge.py:1`, `picket/tiers.py:1` |
| DOCS5 | Overview site | 7.5 | 6.5 | 3 | 7.0 | 3.5 | Single static page with reduced-motion support (docs/index.html:153) and mobile breakpoints (docs/index.html:50, docs/index.html:110); local assets resolve (docs/favicon.svg). Read as code only; not rendered in a browser in this pass. Fit: Matches the README, so it carries the same gaps: no audit sprint, no model drafting. Weight: The README links it first; it is the visual pitch, but the code is what gets judged. Evidence: `docs/index.html:153`, `docs/index.html:50`, `docs/favicon.svg` |
| DOCS6 | Repo metadata | 5.0 | 5.0 | 1 | 5.0 | 5.0 | Description is set, but the repo has no homepage field and no topics (GitHub API, read 2026-12-12), while the README links the site (README.md:7). Fit: A reviewer on the GitHub page does not see the site link in the sidebar. Weight: Helps discovery from the GitHub page; nothing breaks without it. Evidence: `README.md:7` |

### Safety model and tiered autonomy

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SAFETY1 | Tier classification | 8.0 | 8.5 | 5 | 8.3 | 2.0 | classify_finding checks secrets first, then auth/payment, then dependencies, and defaults to review (picket/tiers.py:99-141). Path markers match substrings (picket/tiers.py:81-85), so 'author' reads as auth: over-escalation, the safe direction. No docstrings on the rules. Six tests (tests/test_tiers.py). Fit: Implements the three-tier promise exactly; ambiguous input lands in tier 2. Weight: Load-bearing: every action Picket takes follows from the tier. Evidence: `picket/tiers.py:99`, `picket/tiers.py:81`, `tests/test_tiers.py:30` |
| SAFETY2 | Dry-run default and live gates | 8.5 | 9.0 | 5 | 8.8 | 1.5 | A write needs --live, --execute and an allowlisted repo (picket/apply.py:142-143, picket/apply.py:330-331); the allowlist ships empty (config/live_allowlist.txt); checkpoints are written only on live runs (picket/apply.py:311); the audit sprint is shadow by default (picket/fix_proposer.py:204). Tested (tests/test_apply_and_escalate.py:46). Fit: Exactly the 'dry-run safe' promise in README.md:27-28. Weight: Load-bearing: 'ships dry-run safe' is the first promise a user relies on. Evidence: `picket/apply.py:142`, `picket/apply.py:311`, `config/live_allowlist.txt`, `tests/test_apply_and_escalate.py:46` |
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
| TEST1 | Unit test suite | 7.5 | 7.5 | 5 | 7.5 | 2.5 | 96 tests pass in 0.42 s with no network (python3 -m pytest -q at c22f70f), using fake runners (tests/test_apply_and_escalate.py). picket/delta.py and bin/gh_app_token.py have no tests. Fit: Covers the decision logic well; the plumbing that feeds it is untested. Weight: Load-bearing: the tests are the proof behind every safety claim. Evidence: `tests/test_apply_and_escalate.py`, `picket/delta.py`, `bin/gh_app_token.py` |
| TEST2 | Safety invariants pinned by tests | 8.0 | 8.5 | 4 | 8.3 | 2.0 | Secrets never write (tests/test_tiers.py:30, tests/test_apply_and_escalate.py:85), an empty allowlist blocks live writes (tests/test_apply_and_escalate.py:46), forks and sensitive paths never merge (tests/test_automerge.py:47, tests/test_automerge.py:65), ordinary code is not flagged as a secret (tests/test_sec_scan_redaction.py:64). Nothing runs review and apply together. Fit: Pins the tiered-autonomy promise gate by gate. Weight: Each gate needs a test that fails if the gate is removed. Evidence: `tests/test_tiers.py:30`, `tests/test_apply_and_escalate.py:46`, `tests/test_automerge.py:65` |
| TEST3 | CI runs the checks | 7.5 | 7.0 | 3 | 7.3 | 3.0 | test.yml runs ruff and pytest on every PR (.github/workflows/test.yml:19-24), but lints only picket and tests, not bin (.github/workflows/test.yml:22), on one Python (3.12). Fit: Guards the code; not the scripts, and not the README's 3.11 floor. Weight: Shows the badge-level discipline a reviewer expects. Evidence: `.github/workflows/test.yml:22` |

### Operations

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| OPS1 | First run end to end | 4.0 | 3.5 | 5 | 3.8 | 6.5 | A repo with no checkpoint is listed as new (picket/prefilter.py:78-79), then the delta step refuses it for having no last_sha (picket/delta.py:45-47) and expects a local clone under state/repos that no script creates (picket/delta.py:28-29). run-once prints '(skipped)' (bin/run-once.sh:28). Dry runs never write a checkpoint (picket/apply.py:311), so a fresh install scans no diffs. The auto-merge and orphan passes still run. Fit: The quickstart's dry run cannot show the diff scan working. Weight: Load-bearing: the diff scan is Layer 2's headline and step 3 of the quickstart. Evidence: `picket/delta.py:45`, `picket/delta.py:28`, `picket/prefilter.py:78`, `bin/run-once.sh:28` |
| OPS2 | Scheduled operation | 6.0 | 5.0 | 3 | 5.5 | 5.0 | The Action skips cleanly when no App is set (.github/workflows/picket.yml:39-43) and keeps state/ off the public runner (.github/workflows/picket.yml:49-53), so checkpoints never persist between scheduled runs and every run starts fresh (and meets the first-run gap). A launchd template is provided, shadow by default (infra/com.example.picket-audit.plist). Fit: The cloud schedule cannot do incremental scanning as built. Weight: Unattended runs are how the bot is meant to live. Evidence: `.github/workflows/picket.yml:39`, `.github/workflows/picket.yml:49`, `infra/com.example.picket-audit.plist` |
| OPS3 | Configuration | 7.5 | 7.5 | 3 | 7.5 | 2.5 | config.example.env explains every key; secrets are gitignored (.gitignore:1-5). PICKET_NTFY_TOPIC and PICKET_ESCALATE_CMD are read by picket/orphan_alerts.py:131-132 and picket/audit_sprint.py:216-217 but not by picket.apply (picket/apply.py:333-334), so tier-3 pings from the main scan ignore the env file that promises them (config.example.env:14-16). Fit: One env file is the right shape; one pass does not honour it. Weight: Every setting a user needs goes through one env file. Evidence: `config.example.env:14`, `picket/apply.py:333`, `picket/orphan_alerts.py:131`, `.gitignore:1` |
| OPS4 | Notifications | 7.0 | 7.5 | 2 | 7.3 | 3.0 | Dry runs record what would be sent and send nothing (picket/apply.py:63-87); five tests (tests/test_apply_and_escalate.py:183-240). A security item is held for the owner. Fit: Delivers the 'nudge only when needed' promise. Weight: Optional add-on; matters only once a user goes live. Evidence: `picket/apply.py:63`, `tests/test_apply_and_escalate.py:197` |
| OPS5 | Cost at rest | 8.0 | 8.5 | 3 | 8.3 | 2.0 | The change check uses repo metadata and alert cursors only (picket/prefilter.py:67-98); the review step uses no model (picket/review.py:20-37); the audit sprint is gated per repo per dimension (picket/audit_ledger.py:1-11). No measured numbers for API calls or tokens per run. Fit: Matches 'costs nothing at rest' by design; not yet shown with numbers. Weight: 'Token-frugal' is in the pitch. Evidence: `picket/prefilter.py:67`, `picket/review.py:20`, `picket/audit_ledger.py:1` |

### Showcase readiness

| # | Category | Craft | Fit | Weight | Score | Gap | Notes (with evidence) |
|---|---|---|---|---|---|---|---|
| SHOWCASE1 | Story for a cold reviewer | 6.0 | 5.0 | 5 | 5.5 | 5.0 | The README sells the product (README.md:1-28) but the design choices a lab reviewer cares about (per-dimension ledger, tier policy, model self-check, shadow mode) are only in docstrings (picket/audit_ledger.py:1-11, picket/fix_proposer.py:1-19). Fit: The strongest AI-engineering material is invisible from the front page. Weight: The portfolio exists for this reader. Evidence: `README.md:1`, `picket/fix_proposer.py:1`, `picket/audit_ledger.py:1` |
| SHOWCASE2 | Evidence it works | 3.0 | 3.0 | 4 | 3.0 | 7.0 | No sample output, digest or run record anywhere in the tree (only code, tests, docs/index.html and config). The only proof is the test suite. Fit: Nothing shows a finding moving through the tiers. Weight: Claims without output are what a reviewer discounts first. Evidence: `README.md:88`, `tests/test_review_delta.py` |
| SHOWCASE3 | License and attribution | 9.0 | 9.0 | 2 | 9.0 | 1.0 | MIT LICENSE with year and holder (LICENSE:1-3); README states it (README.md:95-97). Fit: A template people copy needs a clear license, and has one. Weight: Needed for a template repo; a solved problem. Evidence: `LICENSE`, `README.md:95` |
| SHOWCASE4 | Repo hygiene | 7.0 | 6.5 | 3 | 6.8 | 3.5 | .gitignore covers state, secrets and caches (.gitignore:1-17); the launchd plist uses com.example. Comments carry a private instance's history: picket/sec_scan.py:17 and :20 name another project and a dated review, picket/prefilter.py:212 counts 'the other 44' repos, picket/fix_proposer.py:3, :15 and :232 do the same. Fit: A stranger meets references they cannot follow. Weight: A public template should read as made for strangers. Evidence: `picket/sec_scan.py:17`, `picket/prefilter.py:212`, `picket/fix_proposer.py:15`, `.gitignore` |

## 3. Composite score (importance-weighted /100)

```
theme                              CRAFT/10  FIT/10    WEIGHT(Σraw)   contrib
─────────────────────────────────────────────────────────────────────────────
Documentation (6 cats)                 6.10    5.45      21 (20.4%)     11.80
Safety model and tiered autonomy (6 cats)     7.60    8.02      26 (25.2%)     19.82
Engineering craft (5 cats)             7.46    7.54      14 (13.6%)     10.23
Testing and verification (3 cats)      7.67    7.71      12 (11.7%)      8.99
Operations (5 cats)                    6.16    5.97      16 (15.5%)      9.47
Showcase readiness (4 cats)            5.79    5.32      14 (13.6%)      7.56
─────────────────────────────────────────────────────────────────────────────
Σraw weight = 103
Overall Craft /100 = 10 × Σ(wᵢ·craftᵢ) = 68.1
Overall Fit   /100 = 10 × Σ(wᵢ·fitᵢ)   = 67.1
OVERALL       /100 = (Craft + Fit) / 2 = 67.6
```

**OVERALL 67.6 / 100** (craft 68.1, fit 67.1).

Bars: OVERALL ≥ 85: not met. No craft or fit below 7: not met (docs.readme, docs.claims, docs.architecture, docs.site, docs.repo-meta, safety.drafting, eng.lint, eng.cli, ops.first-run, ops.schedule, showcase.story, showcase.evidence, showcase.hygiene). Every weight-5 category at 8 or more: not met (docs.readme, docs.claims, test.unit, ops.first-run, showcase.story).

## 4. Top 10 highest-leverage gaps

| # | Gap | Category | Gap × weight | Estimated cost | Round target |
|---|---|---|---|---|---|
| 1 | Document it now (documented); seed-path and clone-path need an owner design call. | ops.first-run First run end to end | 32.5 | M | R2 |
| 2 | Add example-run, regenerable and tested. | showcase.evidence Evidence it works | 28.0 | S | R1 |
| 3 | Write ARCHITECTURE.md (arch-doc, gates, known-gaps). | docs.architecture Architecture doc | 26.0 | S | R1 |
| 4 | After PR #6: fix merge-wording and data-flow in README.md; quickstart-true needs the first-run fix. | docs.claims Claims match the code | 25.0 | S | R2 |
| 5 | design-doc and example now; readme-links after PR #6. | showcase.story Story for a cold reviewer | 25.0 | S | R1 |
| 6 | After PR #6 lands: add all-passes, status and arch-link to README.md. | docs.readme README first screen | 20.0 | S | R2 |
| 7 | Land PR #6 (hard-gates); then re-rate. | safety.drafting Model-drafted fix safety | 16.0 | M | deferred |
| 8 | Owner design call on state-persists (private cache or local schedule only). | ops.schedule Scheduled operation | 15.0 | M | deferred |
| 9 | Add delta-tested now; token-tested next. | test.unit Unit test suite | 12.5 | S | R1 |
| 10 | Add all-passes to docs/index.html after the README settles; render-check it. | docs.site Overview site | 10.5 | M | R2 |

## 5. Sequenced plan to 10/10

**Round 1 (this pass; docs, tests and two small code fixes; no file that an open PR touches):**

- `Slot α`: write `ARCHITECTURE.md`: the three passes, the data flow, every write gate with file and line, state files, and known gaps (docs.architecture, showcase.story, ops.first-run `documented`). Link it from `SETUP.md` and name the claude CLI there (docs.setup).
- `Slot β`: add `examples/`: a synthetic delta with no secret-looking strings, the real `picket.review` output and the real dry-run `picket.apply` output, a short README on how to regenerate it, and a test that fails if the example goes stale and that checks the dry-run makes no runner call (showcase.evidence, safety-tests `pipeline-test`, safety.dry-run `pipeline-dry-test`).
- `Slot γ`: tests for `picket/delta.py` against a throwaway local git repo (test.unit `delta-tested`); `picket.apply` reads `PICKET_NTFY_TOPIC` and `PICKET_ESCALATE_CMD` like the other passes, with a test (ops.config); reword the comments in `picket/sec_scan.py` and `picket/prefilter.py` that lean on a private instance's history (showcase.hygiene); `.gitignore` gains `.venv/` and `.DS_Store`.

**Round 2 (after PR #6 merges, since it changes README.md and picket/fix_proposer.py):**

- `Slot α`: README.md: name all four passes, add a status line with the first-run gap, link ARCHITECTURE.md and `examples/`, fix the auto-merge wording and say what leaves GitHub (docs.readme, docs.claims, showcase.story `readme-links`).
- `Slot β`: first-run fix after an owner design call: seed a baseline checkpoint for new repos and create the local clone the delta step reads; print the reason for every skip (ops.first-run, eng.resilience).
- `Slot γ`: code polish: docstrings for tiers, review, delta, checkpoints, prefilter; help text on every flag and remove or label no-op flags; one Python floor across pyproject, README and CI; `ruff format` once #6 is in; self-contained comments in fix_proposer.py; tests for `bin/gh_app_token.py` (eng.structure, eng.cli, eng.lint, showcase.hygiene, test.unit).
- Then: overview site names all passes and gets a browser check (docs.site).

**Deferred / out of scope for this pass:**

- Workflow changes (shellcheck and bin/ lint in CI, Python matrix, commit-pinned actions; eng.shell, test.ci-tests, safety.ci-hardening): wait for dependabot PRs #3-#5 to settle, since they edit the same files.
- safety.drafting hard gates: PR #6 is the change; re-rate after it lands.
- Held security items (safety.automerge, safety.ci-hardening, ops.notify): owner decision.
- ops.schedule `state-persists`: needs a design call on where a public template keeps private state.
- ops.cost `measured`: needs a real install and a real run.
- docs.repo-meta: repo settings are the owner's to change.
- Not cost-effective to take to 10: license (already 9), repo-meta (weight 1).

## 6. Cost estimate

| Round | Slots | Tokens (est.) | Wall time | Human time |
|---|---|---|---|---|
| Round 1 | 3 | 60-90k | 45-60 min | 15 min review |
| Round 2 | 3 | 90-140k | 60-120 min | 30 min, plus the first-run design call |
| Deferred | n/a | 30-60k | 30 min | owner decisions and one real run |

Round 1 alone should lift OVERALL by roughly 5-7 points (it closes most of showcase.evidence and docs.architecture). Reaching 85 needs Round 2, chiefly the first-run fix and the README pass. Reaching 90+ also needs the held items and the deferred workflow work.

## 7. Open questions for human judgment

1. **First run:** should a new repo be seeded with a baseline (scan nothing until the next push, the cheap choice), or should the first run scan the whole default branch once? This decides how ops.first-run gets fixed.
2. **Scheduled Action:** since state/ must not leave a public runner, should the cloud schedule be documented as auto-merge and orphan passes only, with the diff scan run locally? Or should state persist in a private place?
3. **README scope:** the README pitches Layers 1 and 2. Should the deep-audit sprint and model drafting be presented as a third layer, or kept as an advanced, opt-in section?
4. **Repo settings:** set the homepage field to the overview site and add topics?
5. **Held security items:** see the private report; each needs an owner call before anyone changes it.

## 8. Honesty checklist

- [x] Every CRAFT grade cites at least one specific piece of evidence
- [x] Every FIT grade cites the project objective it serves (or fails to serve)
- [x] Every WEIGHT has a one-line justification tied to the objectives (weights range 1 to 5)
- [x] OVERALL /100 is shown with its arithmetic and is not a round ten (67.6)
- [x] Zero forbidden filler phrases (grep run before commit)
- [x] At least one weakness per theme that is not at 10/10
- [x] Calibrated against this project's stated bar (showcase-ready, the README's own promises)
- [x] No flattery without evidence
- [x] Plan includes low-cost wins (Round 1) and hard categories (deferred, with reasons)
