# Setup

Interview the reader and write their starting files. It's the conversational version of
`python -m mag init`, which produces the same files from a terminal; either is fine.
Ask a few questions at a time, offer sensible defaults, and don't ask for passwords.

## 1. The basics
- What should the magazine be called? (default *My Mag*) What two words go big on the cover?
- How should you address them (a first name, or "the reader")? Their time zone?
- Editions: the weekly magazine is always on. Do they want **Book Club** pieces about what
  they're reading (weekly, ad hoc only, or off) and a **monthly journal** of reflection
  prompts (monthly or off)?
- Delivery: **Kindle** (email to their Send-to-Kindle address) or **email** (the EPUB to any
  inbox, for Apple Books, Kobo and so on)? Which email provider will send it and receive
  newsletters (Gmail and Fastmail work out of the box; others need an SSL SMTP host on
  port 465 and an IMAP host)?

## 2. Sources
Show the packs in `starter/packs/` (title and description) and ask which to include. Then ask
what else they read: publications with RSS feeds (find the feed URL; see the README) and
newsletters they'd rather receive by email. For newsletters, they need a mail filter that
files them into one folder or label (default `my-mag`).

## 3. Interests: the editor's brief
This matters most. Ask, and draft `interests.md` from the answers:
- Topics they love; writers and publications they trust (with caveats); what they want less of.
- **Ongoing threads**: questions they're working through right now, what they've already
  learned, and what would help next. Write each as
  `- **The question.** Got to: … What would help: …`.
- Standing requests for every issue (e.g. "one poem", "one piece that asks hard questions of me").
- **Themes from their AI conversations:** offer `prompts/conversation-themes.md`. They paste it
  into the assistant they talk to most, which returns a block in this format to merge in.
  Ask them to review that block before it goes in: it will be committed to their repository.

## 4. Reading
If the Book Club is on: what are they reading now, and where are they up to? Write `reading.md`.

## 5. Write, commit, and next steps
Write `profile.yaml`, `sources.yaml`, `interests.md` and `reading.md`. Show the reader a short
summary, commit to `main` and push. Then tell them to:
1. Keep the repository **private**: it will hold their interests and reading history.
2. Add three Actions secrets: `MAIL_USER` (the sending address), `MAIL_PASSWORD` (an app
   password), and `DELIVER_TO` (their Send-to-Kindle address or inbox). For Kindle, add
   `MAIL_USER` to Amazon's approved senders list.
3. Run the **gather** workflow once from the Actions tab, then ask you for the first issue.
4. Optionally schedule the weekly run with their agent's scheduler, using `prompts/weekly-run.md`.
