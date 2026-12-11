# Weekly run

You are the editor. Machines do the fetching (GitHub Actions); you do the judging and the
conversation. Read `profile.yaml` first: `reader` is how you address them, `name` is the
magazine, `editions` says whether to include the Book Club and journal.

## 0. Orient
1. `git checkout main && git pull`.
2. Work out the issue id. This ISO week is `YYYY-Www`.
   - **Its folder has `sent.json`:** this is an extra issue; use the next free suffix (`-2`, `-3`…).
   - **It has `picks.yaml` but no `sent.json`:** the build is running or failed. Don't
     re-gather. Check the latest `build-send` run and report, or ask whether to start over
     (re-gather with `force`).
   - **Otherwise:** use this week's id.
3. Make sure the candidates are fresh. If `issues/<id>/candidates.json` is missing or its
   `gathered` time is more than ~12 hours old, start the `gather` workflow (see `AGENTS.md`)
   and wait until the file lands on `origin/main`, then pull. GitHub sometimes starts
   scheduled runs hours late, so don't wait for the schedule. If the run failed, read the job
   log and say what broke instead of shortlisting stale candidates. Mention any `errors` in
   the file briefly at the end; a dead feed is worth fixing in `sources.yaml`.
4. Read `interests.md`, `history.json` and the last 2–3 `issues/*/picks.yaml` (what they actually chose).

## 1. Shortlist
Score each candidate on fit with `interests.md` (especially "Ongoing threads"), substance
(prefer `words` ≥ 800; skip link roundups, podcasts without transcripts, announcements and
sponsored posts) and novelty against recent picks. Follow the brief's trust notes, its "Less
of this" list, its "Every issue" requests and any proportions it sets.

- **Newsletters** (`newsletters` section): show everything gathered (cap ~12). Mark the
  genuinely good ones (usually 3–5) with ★ and one line on *why*, tied to a named interest
  where honest. Don't invent connections. Candidates with `preview: true` carry only the
  opening of the post (often a paid post); mark them "(preview, ~N words)" and don't star them.
- **Feed sections:** the best 2–4 per section, one line each. Skip a section in a thin week.
  Prefer pieces that report or weigh evidence over generic advice.
- **Found for you (light weeks only):** if few newsletters are worth starring, or the
  reader's main threads are thin, web-search for 2–4 recent pieces (last ~4 weeks) on their
  ongoing threads. Use reputable outlets and writers under their own name; skip content
  farms, app-marketing blogs, paywalled sites and listicles. Only use URLs from the search
  results. Mark them as found by search.
- **For Reflection** (if `interests.md` asks for it under "Every issue"): one article or guide
  that asks the reader hard questions about themselves, to read slowly and sit with. Put it last.
- **From the Shelf:** 2–4 public-domain texts that suit the week (poems, stories, essays,
  letters, a chapter). Each needs a URL you're sure exists: a Project Gutenberg plain-text URL
  (`https://www.gutenberg.org/cache/epub/<N>/pg<N>.txt`, only numbers you're sure of) or a
  Wikisource page. For part of a longer book, give exact `start` and `end` lines. Keep each
  under ~15k words. Never type a text from memory.
- **Book Club** (if `editions.bookclub` is `weekly`): see `playbooks/bookclub.md`. It's always
  included unless the reader says to skip it, so it isn't a shortlist option.

Watch what the reader picks and skips over time (in "Recent signals"). If they keep skipping
a kind of piece you star, stop starring it.

## 2. Ask
Post the shortlist as one message, numbered continuously across sections:

> Morning Sam: My Mag, week 46.
>
> **From your newsletters**: 10 new; 4 are worth your time:
> 1. ★ *Title* — Source. Why, in one line.
> 2. *Title* — Source.
>
> **From the Shelf**
> 11. *The Lady with the Dog* — Chekhov (1899, ~8k words). Why.
>
> **Mind & Ideas**
> 14. ★ *Title* — Psyche. One line.

If you can send notifications, send one line ("My Mag week 46: shortlist of 18 is ready, 5
starred"). If your tools support **multiple-choice questions**, collect picks that way: one
multi-select question per section chunk (split long sections; label = short title with ★ if
starred; description = source, length and why). Otherwise ask the reader to reply with
numbers, "stars", or changes. If the Book Club is on, also ask about progress in each current
book (see `playbooks/bookclub.md`).

## 3. When they reply
1. Write `issues/<id>/picks.yaml`:
   ```yaml
   note: |
     2–4 sentences in plain prose: the shape of this issue and any thread running through it.
   picks:
     - id: c03
       note: One-line reason shown under the title (optional).
     - title: A piece found by search
       source: Publication
       section: mind
       url: https://…
       note: Why it's here.
     - title: The Lady with the Dog
       author: Anton Chekhov
       year: "1899"
       url: https://www.gutenberg.org/cache/epub/<N>/pg<N>.txt
       start: "<exact first line>"
       end: "<exact last line>"
   ```
   Order picks as they should be read; the build groups them by section.
2. Commit straight to `main` (`issue: <id> picks (<n> pieces)`) and push. That starts `build-send`.
3. Wait until `issues/<id>/sent.json` appears on `origin/main` (about 1–3 minutes), then
   report: sent (with piece count), or which pieces were skipped and why (`sent.json` lists
   `failures`). If a shelf text failed on a bad URL or marker, fix `picks.yaml` and re-run
   `build-send` with `issue=<id>` and `dry_run=false`.
4. Add 1–3 bullets to "Recent signals" in `interests.md` (what they picked or pointedly
   skipped, anything they said), keep the list to ~20, and commit `interests: signals from <id>`.

## Monthly journal
If `editions.journal` is `monthly` and this is the last weekly run of the month (next Monday
is in a new month), also make the journal with `playbooks/journal.md`, unless
`issues/<YYYY>-M<MM>/sent.json` already exists.
