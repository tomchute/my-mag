# Weekly prompt for a chat assistant

Use this if your assistant is a chat (claude.ai, ChatGPT, Gemini…) rather than an agent that
works in the repository. The assistant does the editing; you carry two things to and from
GitHub each week. It takes a couple of minutes.

**1. Attach** these files from your repository (download them from GitHub, or paste them in):
- `issues/<this week>/candidates.json` (written by the Monday `gather` run)
- `interests.md`
- `reading.md`, if the Book Club is on

**2. Paste** this prompt:

---

> You're the editor of my weekly personal magazine. Attached are this week's candidates
> (`candidates.json`), my interests (`interests.md`) and, if present, what I'm reading
> (`reading.md`).
>
> 1. **Shortlist.** Score each candidate on fit with `interests.md` (especially "Ongoing
>    threads"), substance (prefer `words` ≥ 800; skip link roundups, announcements and
>    sponsored posts) and novelty. Follow its trust notes, "Less of this" and "Every issue".
>    Show newsletters (up to ~12), then the best 2–4 per feed section. Star the 3–5 strongest
>    with one honest line on why, tied to a named interest where it really fits. Mark
>    candidates with `"preview": true` as "(preview, ~N words)" and don't star them. Show each
>    one's id (like `c03`), title, source and length.
> 2. **Ask** which I want. I'll reply with ids, "the stars", or changes.
> 3. **When I've chosen**, give me:
>    - the ids on one line, e.g. `c03 c12 c17`, to paste into the **pick** form on GitHub;
>    - an optional editor's note of one or two sentences for the first page;
>    - 2–4 dated lines for the "Recent signals" section of `interests.md`: what I chose and
>      skipped, and any pattern you notice.
>
> Only use what's in the files: don't invent articles or links.

---

**3. Send it.** On GitHub, open **Actions → pick → Run workflow**, paste the ids (and the
note, if you like) and run it. It writes `picks.yaml`, commits it and starts `build-send`,
which emails the issue.

**4. Teach it.** Open `interests.md` on GitHub, click the pencil, add the "Recent signals"
lines under that heading, and commit. Next week's shortlist will take them into account.

The pick form takes candidate ids only. Public-domain pieces "From the Shelf", Book Club
companions and the monthly journal need files written into the repository, so they're best
done with an agent that can work there (see `playbooks/`). You can still follow those
playbooks in a chat and add the files through GitHub's *Add file* button if you're happy to.
