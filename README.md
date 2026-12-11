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
private workflow artifact kept for 14 days. The repository holds titles, links and summaries
of up to 60 words, plus anything your agent writes (Book Club pieces, the journal).

## What you need
- A **GitHub** account. Your copy should be **private**: it will hold your interests and reading history.
- An **email account** that can send (SMTP) and, for newsletters, receive (IMAP) with an app
  password. Gmail and Fastmail work out of the box. Other providers work if they offer SSL
  SMTP on port 465.
- A **Kindle** (or the Kindle app), or any e-reader app that opens EPUBs from email
  (Apple Books, Kobo, KOReader…).
- An **AI coding agent** that can work in a git repository, run commands and search the web.
  The playbooks are plain markdown, so most agents can follow them. You can also make the
  picks by hand.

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
- **Look** (`profile.yaml`): magazine name, cover words, subtitles and library titles.
  Covers carry the issue number large: the ISO week (`50`), with extras that week as
  decimals (`50.1`), and the month for journals.
- **Editions** (`profile.yaml`): Book Club `weekly`, `adhoc` or `off`; journal `monthly` or `off`.

## Picking without an agent
After gather, open `issues/<week>/candidates.json`, note the ids you want, and commit
`issues/<week>/picks.yaml` to `main`:
```yaml
note: An optional editor's note for the first page.
picks:
  - id: c03
  - id: c12
    note: Why it's here.
```

## Running things by hand
- **Gather only:** Actions → gather → Run workflow (tick *force* to replace a week's candidates after picks).
- **Rebuild or resend:** Actions → build-send → Run workflow with an issue id. *dry_run* builds
  the EPUB as a downloadable artifact without emailing it.
- **Locally:** `pip install -r requirements-dev.txt`, then `python -m pytest -q` and `python -m mag --help`.

## Good behaviour
This is a personal reading tool, and it's built to behave like one:
- **Article text is never committed or published.** Issues go only to you, and the build
  artifacts are private and expire.
- **It identifies itself** with an honest user agent, and treats a site's refusal (403/429)
  as final. No disguising, no headless-browser workarounds, no paywall bypassing.
- **Paid newsletters** reach you as the email your subscription sends, nothing more.
- Please keep it that way in forks and contributions.

## Licence
MIT. See `LICENSE`.
