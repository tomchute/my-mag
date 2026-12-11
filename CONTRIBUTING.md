# Contributing

Thanks for helping. This is a small, friendly project: a personal magazine that people run
for themselves. Contributions that make it easier to set up, nicer to read, or kinder to
publishers are very welcome.

## Ways to help
- **Report a bug** or **suggest an idea** with the issue templates.
- **Add or fix a starter source pack** in `starter/packs/`. Packs should only contain feeds
  that accept automated readers and are reliable week to week. Run a gather on your own copy
  first to check every feed responds.
- **Improve the playbooks** in `playbooks/`. They're plain markdown, so keep them tool-neutral:
  they should work with any capable AI agent, not one product.
- **Improve the code** in `mag/`.

## Making a change
1. Fork the repository and create a branch.
2. Install the development requirements and run the tests:
   ```sh
   pip install -r requirements-dev.txt
   python -m pytest -q
   ```
   With Java installed, the tests also validate a built EPUB with epubcheck.
3. Keep changes focused, and add or update tests for code changes.
4. Open a pull request using the template, and say what changed and why.

## Ground rules
These protect the people whose writing the magazine carries. Pull requests that break them won't be merged:
- **Never commit article text**, EPUBs, or excerpts longer than the short summaries gather keeps.
- **Respect refusals.** If a site returns 403/429 or a post is paywalled, accept it. No
  disguised user agents, headless-browser workarounds or paywall bypassing.
- **Never commit personal data or secrets.** Test fixtures use made-up names and addresses.
  Mail passwords live only in GitHub secrets.

## Style
- Python 3.12, standard library first, small functions, and docstrings where the why isn't obvious.
- Plain British English in docs and messages, without hype.
- Commit messages: `<area>: <imperative summary>`, e.g. `covers: tidy the journal masthead`.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
