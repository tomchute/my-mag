# Monthly journal

Once a month: about ten questions to sit with, drawing together the month's reading, the
pieces the reader chose and the threads they're working on. It gets its own cover and title
(`<name> Monthly Journal - DEC 2026`). Runs on the last weekly run of the month when
`editions.journal` is `monthly`, or whenever the reader asks.

## 1. Gather the month
- **Book Club:** `reading.md`, and Book Club pieces sent this month (`issues/*/sent.json` with
  section `bookclub`; the HTML is in the issue folders).
- **Magazine:** this month's `issues/*/picks.yaml` and `sent.json`: what they chose, and
  especially any For Reflection pieces.
- **Their threads:** `interests.md`: "Ongoing threads", "Every issue", and this month's
  "Recent signals", including what they pointedly skipped.
You can't see the reader's conversations with other assistants; `interests.md` is the bridge.
If a recent conversation mattered and isn't reflected there, ask for a line about it first.

## 2. Write about ten prompts
`issues/<YYYY>-M<MM>/journal.html`, an HTML fragment:
- A short opening (3–4 sentences): the month's shape and the threads that ran through it.
- About ten prompts under 3–4 headings by theme. Each one starts from something specific
  they read (name it, with a one-line reminder of the idea) and asks a real question:
  personal, concrete, answerable on paper. Mix kinds: a memory to examine, a pattern to
  notice, a belief to test, one small experiment for the coming month.
- A closing practice: one question to return to each week of the next month.
Gentle but not soft. No therapy-speak. Quotes ≤ 25 words.

## 3. Send
`issues/<YYYY>-M<MM>/picks.yaml`:
```yaml
edition: journal
note: One or two sentences on the month.
picks:
  - title: "<Month>: ten questions to sit with"
    file: issues/<YYYY>-M<MM>/journal.html
    section: reflection
    source: Monthly Journal
```
Dry-build and check as in `playbooks/bookclub.md`, then commit to `main` and push, wait for
`sent.json`, and report back.
