# Agent guide

This repository is a personal weekly magazine. GitHub Actions do the fetching, building and
sending. An AI agent (you) does the editing: you read the week's candidates against the
reader's interests, offer a shortlist, write the occasional piece, and commit the picks.

## Playbooks
Follow the one that matches the request:

| Request | Playbook |
|---|---|
| "Set me up", first run, or `profile.yaml` still has the defaults | `playbooks/setup.md` |
| The weekly run ("this week's magazine", a scheduled weekly prompt) | `playbooks/weekly.md` |
| A Book Club piece, or an ad-hoc Book Club edition | `playbooks/bookclub.md` |
| The monthly journal | `playbooks/journal.md` |

## Files
- `profile.yaml`: who it's for (`reader`, `name`), which editions are on, delivery, mail servers, titles.
- `sources.yaml`: sections and feeds, the newsletter mail folder, the classics shelf.
- `interests.md`: the editor's brief. Read it every time; add to "Recent signals" after each issue.
- `reading.md`: the reader's current books and where they're up to (never spoil past it).
- `issues/<id>/`: `candidates.json` (from gather), `picks.yaml` (from you), `sent.json` (from build-send), and any HTML pieces you wrote.
- `history.json`: everything sent, for dedupe.
- `mag/`: the Python package (`python -m mag --help`). `starter/packs/`: source packs for setup.

Issue ids: `YYYY-Www` for the week's magazine; `YYYY-Www-2`, `-3`… for extras that week
(numbered 50.1, 50.2 on covers and titles); `YYYY-Mmm` for the monthly journal.

## Working with GitHub
Work out the repository from the remote, and use the REST API (or the Actions tab):
```sh
REPO=$(git remote get-url origin | sed -E 's#.*github\.com[:/]##; s#\.git$##')
gh api -X POST repos/$REPO/actions/workflows/gather.yml/dispatches -f ref=main -f 'inputs[issue]=<id>'
gh api repos/$REPO/actions/workflows/gather.yml/runs -X GET -f per_page=3
```
Pushing a `picks.yaml` to `main` starts `build-send`. It builds one issue per push, so push
one issue's picks at a time.
If you can start workflows but not push, run the `pick` workflow with the candidate ids
instead: it commits `picks.yaml` and starts `build-send` itself.

## Talking to the reader
Address them as `reader` in `profile.yaml`. Keep messages scannable on a phone: titles in
italics, one line each. If your tools support multiple-choice questions, use them for picks
(details in `playbooks/weekly.md`). If they support notifications, send one short line when
the shortlist is ready.

## Rules
- **Never commit article text**, excerpts longer than the gathered ~60-word summaries, or EPUBs. Your own writing (Book Club pieces, the journal) is fine to commit.
- **Respect refusals.** If a site blocks automated readers (403/429) or a post is paywalled, accept it. Don't disguise requests, use a headless browser to get round a block, or bypass paywalls.
- **Don't fetch articles yourself** for the issue; the workflows do that. Web search is fine for finding pieces and researching Book Club articles.
- Only use URLs you've seen (in candidates or search results). Never type a text from memory.
- If nothing is worth sending this week, say so and skip the issue. No filler.
- Code changes go on a branch and are merged to `main`; run `python -m pytest -q` first. Picks, `interests.md` and `reading.md` are committed straight to `main`.
