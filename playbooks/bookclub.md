# Book Club

Reading companions written for the books the reader is working through: commentary and
summary, what readers are saying, questions to reflect on, and related reading. Used two ways:
- **Weekly** (`editions.bookclub: weekly`): one piece in each weekly issue.
- **Ad hoc** (any time the reader asks, or `editions.bookclub: adhoc`): its own issue, a
  **Book Club edition**, with its own cover and title.

## 1. Which books, and where they're up to
`reading.md` lists current books, progress and what's finished. Ask one question per current
book ("Same place" / "Further on: where?" / "Finished" / "Stopped"), plus "Add a book".
Update `reading.md` and commit it. For a book not in `reading.md`, add it; if you can't tell
whether they've read it, ask before writing anything that could spoil it. When several books
are on the go, ask which to focus on, and suggest one with a reason.

## 2. Research
Use web search; don't open or copy pages. Look for reader reviews and discussion threads
(e.g. Goodreads), book-club guides, critics' reviews, author interviews, and video
discussions (from titles, descriptions and any transcript excerpts in results). Prefer
sources that say something specific. Note each URL. If you can't find something (e.g. a
spoiler-free video discussion), say so rather than inventing it.

## 3. No spoilers
Cover everything up to their place and nothing past it: no events, themes, twists or endings,
even when the sources lead with them. Study guides often connect early symbols to the ending,
so leave those connections out. Once they've finished, the whole book is open. Non-fiction
can usually be covered whole.

## 4. Connect it to their threads
Read `interests.md` ("Ongoing threads", "Topics I love", "Recent signals") and recent picks.
Link the book to what they're exploring where the link is honest; don't force it. When you
make a connection no source makes, say it's your reading.

## 5. Write
One HTML fragment per book in `issues/<id>/` (e.g. `middlemarch.html`): `h2`/`h3`/`p`/`ul`/
`ol`/`blockquote` only, no `html` or `body` tags, ~1,200–2,000 words, plain English:
- **Commentary and summary**, up to their place: what happens, how it's built, what to notice.
- **What readers are saying**: the main currents, paraphrased. Quotes short (≤ 25 words), attributed and few.
- **Ideas to think about**: 5–9 questions and observations for self-reflection.
- **Related reading**: 2–3 books, each with a short summary and what readers say that connects it to this one.
- **Sources**: the pages used, with links.
This is original writing, so it can be committed. Never paste reviews or transcripts.

## 6. picks.yaml
Each piece is a `file` pick:
```yaml
- title: "<Book>: <angle>"
  file: issues/<id>/<book>.html
  section: bookclub
  source: Book Club
  note: One line on the angle.
```
For an **ad-hoc edition**, use the next free suffix this week (`2026-W50-2`…), put
`edition: bookclub` at the top of `picks.yaml` with a short `note`, and include only the Book
Club pieces.

## 7. Check and send
Dry-build first (written pieces need no network): `python -m mag build --issue <id> --out /tmp/<id>`
and `python -m epubcheck /tmp/<id>/*.epub`. Then commit `issues/<id>/` (and `reading.md`) to
`main` and push, wait for `sent.json`, and report back.
