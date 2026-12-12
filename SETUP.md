# Setting up the Picket GitHub App

Layer 2 acts as a least-privilege **GitHub App** so it never uses your personal
token. This takes about five minutes, once.

## 1. Create the App

Go to **https://github.com/settings/apps/new** and set:

- **Name:** `picket-bot` (or anything you like)
- **Homepage URL:** this repo's URL
- **Webhook:** uncheck **Active** (Picket polls; it needs no webhook)

**Repository permissions** (least privilege — grant only these):

| Permission | Access |
|---|---|
| Contents | Read and write |
| Pull requests | Read and write |
| Dependabot alerts | Read-only |
| Code scanning alerts | Read-only |
| Secret scanning alerts | Read-only |
| Checks | Read-only |
| Metadata | Read-only (mandatory) |

Do **not** grant Administration — Picket must not be able to change repo
settings.

**Where can this GitHub App be installed?** Only on this account.

Create the app.

## 2. Install it and get a key

- On the App's page, **Install App** → choose **All repositories** (or pick the
  repos you want Picket to watch).
- Back on the App's settings, note the numeric **App ID**, then
  **Generate a private key** and download the `.pem`.

## 3. Store the key outside the repo

```sh
mkdir -p ~/.config/picket && chmod 700 ~/.config/picket
mv ~/Downloads/picket-bot.*.private-key.pem ~/.config/picket/app.pem
chmod 600 ~/.config/picket/app.pem
cp config.example.env ~/.config/picket/.env   # then edit it: App ID + your username
```

Never commit the `.pem` or the `.env` — they are gitignored by default.

## 4. Seed your repos once

The diff scan compares each repo with the commit it saw last time, so a repo it
has never seen needs a starting point. Record each repo's current head once
(local state only; nothing is written to GitHub):

```sh
set -a; . ~/.config/picket/.env; set +a
python3 bin/gh_app_token.py --exec python3 -m picket.seed --owner "$PICKET_OWNER"           # preview
python3 bin/gh_app_token.py --exec python3 -m picket.seed --owner "$PICKET_OWNER" --write   # record
```

From then on the scan reviews only new commits, plus each repo's open alerts.
Until you seed, `bin/run-once.sh` skips the diff scan for that repo and says so.
See [ARCHITECTURE.md](ARCHITECTURE.md#first-run) for what seeding does and does not cover.

## 5. (Optional) Run it from GitHub Actions

If you want the scheduled `.github/workflows/picket.yml` to run, add two
repository secrets under **Settings → Secrets and variables → Actions**:

- `PICKET_APP_ID` — the numeric App ID
- `PICKET_APP_KEY` — the full contents of the `.pem`

## 6. (Optional) The deep-audit sprint

`bin/audit-sprint.sh` drafts fixes with the `claude` CLI (Claude Code), so
install it and sign it in on the machine that runs the sprint. The diff scan,
auto-merge and orphan-alert passes do not need it.

That's it. Head back to the [README](README.md) quickstart to do a dry run. For
how the passes fit together, and the gates before any write, see
[ARCHITECTURE.md](ARCHITECTURE.md).
