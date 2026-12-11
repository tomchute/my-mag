<p align="center"><img src="docs/images/header.jpg" alt="My Mag: the weekly magazine, Book Club and Monthly Journal covers lying on a wooden table, each showing a frog reading in an armchair" width="100%"></p>

# my-mag

A personal weekly magazine, edited by an AI agent and you, and delivered to your Kindle or
inbox as an EPUB.

Every Monday, GitHub Actions collect new articles from the feeds and newsletters you choose.
Your agent reads them against a short brief of your interests, offers a shortlist, and asks
which you want. Then Actions build an EPUB with a cover and contents page and email it to you.
Optional extras:
- **Book Club:** reading companions for the books you're working through, spoiler-free to where you are.
- **Monthly journal:** about ten reflection prompts drawn from the month's reading.

```
Mon 04:17 UTC  gather.yml       feeds + newsletter folder -> issues/<week>/candidates.json (titles, links, short summaries)
Mon morning    your agent       reads candidates + interests.md, sends a shortlist, asks which you want
You choose                      agent commits issues/<week>/picks.yaml to main
On that push   build-send.yml   fetch full text -> EPUB -> validate -> email -> record in history.json
```

Full article text exists only on the Actions runner while an issue is built, and in a
workflow artifact kept for 14 days (only while your repository is private; a public copy skips it). The repository holds titles, links and summaries
of up to 60 words, plus anything your agent writes (Book Club pieces, the journal).

## Three editions

<table>
<tr>
<td align="center" width="33%"><img src="docs/images/cover-weekly.png" alt="Weekly magazine cover: MY MAG masthead, issue 51, a frog reading in an armchair before a brick-red circle" width="240"></td>
<td align="center" width="33%"><img src="docs/images/cover-bookclub.png" alt="Book Club cover: BOOK CLUB masthead on dark green, issue 51.1, the frog reading before a gold circle" width="240"></td>
<td align="center" width="33%"><img src="docs/images/cover-journal.png" alt="Monthly journal cover: MONTHLY JOURNAL masthead, DEC 2026, the frog with a pen before a plum circle" width="240"></td>
</tr>
<tr>
<td valign="top"><b>Weekly magazine</b><br>Every week. The pieces you chose from your feeds and newsletters that week, plus public-domain classics and, if you like, one piece to reflect on. Titled <code>51 · My Mag · 2026</code>.</td>
<td valign="top"><b>Book Club</b><br>Reading companions for the books you're reading: commentary and summary up to where you are, what readers are saying, questions to reflect on, and related reading. Comes weekly inside the magazine, or ad hoc as its own edition. Titled <code>51.1 · My Mag Book Club · 2026</code>.</td>
<td valign="top"><b>Monthly journal</b><br>About ten questions to sit with and write about, drawn from the month's reading, the pieces you chose and the threads you're working on. Titled <code>My Mag Monthly Journal - DEC 2026</code>.</td>
</tr>
</table>

Each cover carries the issue number large: the ISO week (`51`), with extras that week as
decimals (`51.1`, `51.2`), and the month for the journal. Titles start with that number, so
issues sort together in your library. The name, cover words, subtitles and titles are yours to
change in `profile.yaml`, and you can turn the Book Club and journal on or off there.

## How your tastes and sources shape it

Four plain files in your copy hold everything personal. Your agent reads them every time.

| File | What it holds | How it's used |
|---|---|---|
| `sources.yaml` | Your **sources**: sections of RSS/Atom feeds, the mail folder your newsletters are filed into, and any senders to route or exclude. | `gather` collects only from these. Each section becomes a section of the magazine. |
| `interests.md` | Your **tastes**: ongoing questions you're working through, topics you love, writers you trust (with caveats), standing requests for every issue, and what you want less of. | The editor's brief. The agent scores every candidate against it, stars the strongest with a one-line reason tied to your threads, and leaves out what you've said you don't want. When your sources are thin, it searches for pieces on your threads. |
| `reading.md` | The **books** you're reading and where you're up to. | The Book Club writes about them and never spoils past your place. |
| `profile.yaml` | **Who it's for and how it arrives**: your name, editions, delivery, magazine name and covers. | Titles, covers, greetings, and which editions are made. |

**It learns as you go.** After each issue, the agent adds a few lines to "Recent signals" in
`interests.md`: what you picked, what you skipped, and anything you said. Next week's shortlist
takes those into account. If you keep passing on a kind of piece it starred, it stops starring
it. You can edit any of these files whenever you like; they're plain text.

**Bring your AI conversations in.** If you talk things through with an AI assistant,
`prompts/conversation-themes.md` asks it to summarise your recurring themes as an
`interests.md` section. Review it, then paste it in. The monthly journal draws on those threads
too.

## What you need
- A **GitHub** account. Your copy should be **private**: it will hold your interests and reading history.
- An **email account** that can send (SMTP) and, for newsletters, receive (IMAP) with an app
  password. Gmail and Fastmail work out of the box. Other providers work if they offer SSL
  SMTP on port 465.
- A **Kindle** (or the Kindle app), or any e-reader app that opens EPUBs from email
  (Apple Books, Kobo, KOReader…).
- An **AI assistant**. Best is a coding agent that can work in a git repository, run commands
  and search the web: the playbooks are plain markdown, so most agents can follow them. A
  chat assistant works too, with a little copying (see *Using a chat assistant*). You can
  also make the picks by hand.

## Setup

1. **Make your copy.** Use *Use this template* to create a **private** repository, then enable
   Actions if GitHub asks.
2. **Describe yourself.** Choose one route:
   - **With your agent:** open the repository in your agent and say "set me up". It follows
     `playbooks/setup.md`: a short interview about your name, editions, delivery, sources,
     interests and reading.
   - **In a terminal:**
     ```sh
     pip install -r requirements.txt
     python -m mag init
     ```
   Both write `profile.yaml`, `sources.yaml`, `interests.md` and `reading.md`. Commit and push them.
3. **Add secrets** (Settings → Secrets and variables → Actions):

   | Secret | Value |
   |---|---|
   | `MAIL_USER` | the email address that sends issues (and receives newsletters) |
   | `MAIL_PASSWORD` | an [app password](https://myaccount.google.com/apppasswords) for it, not your normal password |
   | `DELIVER_TO` | your Send-to-Kindle address (`…@kindle.com`), or any inbox |

   **For Kindle:** in Amazon's *Manage Your Content and Devices → Preferences → Personal
   Document Settings*, add `MAIL_USER` to the *Approved Personal Document E-mail List*.
4. **Newsletters (optional).** Many newsletters (all `*.substack.com` ones, for example) block
   feed readers, so subscribe by email instead. Make a folder or label (default `my-mag`) and
   a filter that files newsletters into it. Enable IMAP in your mail settings.
5. **First issue.** Run **Actions → gather → Run workflow** once. Then ask your agent for
   "this week's magazine". To have it run every Monday, schedule
   `prompts/weekly-run.md` with your agent's scheduler, if it has one.

## Making it yours
- **Interests** (`interests.md`): the editor's brief. The more specific your "Ongoing threads",
  the better the picks. `prompts/conversation-themes.md` helps you turn your AI conversations
  into a first draft. Your agent adds a few "Recent signals" lines after each issue, so it
  learns what you choose.
- **Sources** (`sources.yaml`): sections of RSS/Atom feeds. To find a site's feed, try
  `/feed`, `/rss`, `/feed.xml` or `/rss.xml` after its address. A `403` in a week's `errors`
  means the site blocks automated readers: respect that, or follow it by email instead.
  `starter/packs/` has ready-made sections; contributions are welcome.
- **Look** (`profile.yaml`): magazine name, cover words, subtitles and library titles (see
  *Three editions*). The cover illustrations are in `mag/art/`; replace them with any
  transparent PNGs of your own, keeping the file names.
- **Editions** (`profile.yaml`): Book Club `weekly`, `adhoc` or `off`; journal `monthly` or `off`.

## Using a chat assistant
No coding agent? A chat assistant (claude.ai, ChatGPT, Gemini…) can do the editing; you carry
the files across. Each week:

1. Attach `issues/<week>/candidates.json` and `interests.md` (plus `reading.md` for the Book
   Club) and paste the prompt in [`prompts/chat-weekly.md`](prompts/chat-weekly.md).
2. Choose from its shortlist. It gives you the ids on one line, an optional editor's note and
   a few "Recent signals" lines.
3. **Actions → pick → Run workflow**: paste the ids and the note. It commits `picks.yaml` and
   starts `build-send`.
4. Add the signals to `interests.md` on GitHub (the pencil icon), so it learns what you choose.

What you give up: the Monday run starting by itself, extra pieces found by web search in thin
weeks, and the Book Club and journal editions, which need files written into the repository.

## Picking without an agent
After gather, open `issues/<week>/candidates.json` and note the ids you want. Then either run
**Actions → pick → Run workflow** with the ids (e.g. `c03 c12 c17`), or commit
`issues/<week>/picks.yaml` to `main` yourself:
```yaml
note: An optional editor's note for the first page.
picks:
  - id: c03
  - id: c12
    note: Why it's here.
```

## Running things by hand
- **Gather only:** Actions → gather → Run workflow (tick *force* to replace a week's candidates after picks).
- **Pick by id:** Actions → pick → Run workflow writes `picks.yaml`, commits it and starts
  build-send. Untick *send* for a test build. `python -m mag pick --ids "c03 c12"` does the
  first part locally.
- **Rebuild or resend:** Actions → build-send → Run workflow with an issue id. *dry_run* builds
  the EPUB as a downloadable artifact without emailing it.
- **Locally:** `pip install -r requirements-dev.txt`, then `python -m pytest -q` and `python -m mag --help`.

## Good behaviour
This is a personal reading tool, and it's built to behave like one:
- **Article text is never committed or published.** Issues go only to you. Build artifacts
  are kept only in a private repository, and expire.
- **It identifies itself** with an honest user agent, and treats a site's refusal (403/429)
  as final. No disguising, no headless-browser workarounds, no paywall bypassing.
- **Paid newsletters** reach you as the email your subscription sends, nothing more.
- Please keep it that way in forks and contributions.

## Contributing
Bug reports, ideas, new starter source packs and playbook improvements are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Please report
security problems privately, as described in [SECURITY.md](SECURITY.md).

## Licence
MIT. See `LICENSE`. Headings are set in [Montagu Slab](https://fonts.google.com/specimen/Montagu+Slab), under the
SIL Open Font License (`mag/fonts/OFL.txt`).
