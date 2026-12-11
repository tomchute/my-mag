# Scheduled weekly prompt

If your agent can run on a schedule, have it send this every Monday morning, after the
`gather` workflow's slot (04:17 UTC), in your time zone:

---

> It's Monday: time for this week's magazine. Pull `main` and follow `playbooks/weekly.md`
> from the top: make sure this week's candidates are fresh (start the `gather` workflow and
> wait for it if they're missing or stale), read `interests.md` and recent picks, and build
> the shortlist. Send me a short notification if you can, and post the shortlist. When I
> reply with picks, write `picks.yaml`, commit to `main` and push, wait for `sent.json`, tell
> me whether it was delivered, then add signals to `interests.md`. Never commit article text.
> Don't fetch articles yourself: the workflows do all fetching and sending.

---

No scheduler? Ask for "this week's magazine" whenever you like; it's the same playbook.
