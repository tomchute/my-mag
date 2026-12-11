"""`python -m mag init`: a short terminal interview that writes your starting files.

Writes profile.yaml, sources.yaml, interests.md and reading.md from your answers. An AI
agent can do the same conversationally (see playbooks/setup.md); this is the manual route.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import yaml

from .config import ROOT

MAIL_PRESETS = {
    # Implicit-TLS (port 465) providers; the sender uses SMTP over SSL.
    "gmail": {"smtp_host": "smtp.gmail.com", "smtp_port": 465, "imap_host": "imap.gmail.com"},
    "fastmail": {"smtp_host": "smtp.fastmail.com", "smtp_port": 465, "imap_host": "imap.fastmail.com"},
}
FILES = ("profile.yaml", "sources.yaml", "interests.md", "reading.md")


def _split(text: str, sep: str) -> list[str]:
    return [p.strip() for p in text.split(sep) if p.strip()]


def packs(root: Path = ROOT) -> list[dict]:
    return [yaml.safe_load(p.read_text()) for p in sorted((root / "starter" / "packs").glob("*.yaml"))]


def build_files(a: dict, root: Path = ROOT) -> dict[str, str]:
    """Turn answers into file contents. Pure, so it can be tested without a terminal."""
    name = a.get("name") or "My Mag"
    masthead = a.get("masthead") or name.upper()
    mail = MAIL_PRESETS.get(a.get("mail", "gmail"), None) or {
        "smtp_host": a.get("smtp_host", ""), "smtp_port": int(a.get("smtp_port") or 465), "imap_host": a.get("imap_host", ""),
    }
    profile = {
        "name": name,
        "masthead": masthead,
        "reader": a.get("reader") or "the reader",
        "timezone": a.get("timezone") or "Europe/London",
        "editions": {"weekly": True, "bookclub": a.get("bookclub", "weekly"), "journal": a.get("journal", "monthly")},
        "delivery": {"method": a.get("delivery", "kindle")},
        "mail": mail,
        "cover_subtitles": {"weekly": "Weekly picks", "bookclub": "Reading companions", "journal": "Questions to sit with"},
        "titles": {
            "weekly": "{num} · {name} · {year}",
            "bookclub": "{num} · {name} Book Club · {year}",
            "journal": "{name} Monthly Journal - {MON} {year}",
        },
    }
    available = {p["id"]: p for p in packs(root)}
    chosen = [available[i] for i in a.get("packs", []) if i in available]
    sections = [{"id": "newsletters", "title": "From Your Newsletters", "feeds": []}]
    sections += [{"id": p["id"], "title": p["title"], "feeds": p["feeds"]} for p in chosen]
    if profile["editions"]["bookclub"] != "off":
        sections.append({"id": "bookclub", "title": "Book Club", "feeds": []})
    sections.append({"id": "reflection", "title": "For Reflection", "feeds": []})
    sources = {
        "lookback_days": 8,
        "max_per_feed": 4,
        "sections": sections,
        "newsletters": {"label": a.get("label") or None, "section": "newsletters", "route": {}, "exclude": []},
        "classics": {"id": "classics", "title": "From the Shelf"},
    }

    def bullets(items: list[str], fmt: str = "- {}") -> str:
        return "\n".join(fmt.format(i) for i in items) if items else ""

    interests = f"""# Interests

The editor's brief. The agent reads this every week and adds to "Recent signals" after each
issue. Keep the headings; rewrite everything else as often as you like.

## Ongoing threads
{bullets(a.get("threads", []), "- **{}** What would help: (fill in)")}

## Topics I love
{bullets(a.get("topics", []))}

## Writers and publications I trust
{bullets(a.get("trusted", []))}

## Every issue
{bullets(a.get("every_issue", []))}

## Less of this
{bullets(a.get("avoid", []))}

## Recent signals
"""
    reading = f"""# Reading

What you're reading now and where you're up to. The weekly run asks and updates this, and
Book Club pieces never go past these places (no spoilers).

## Current
{bullets(a.get("books", []))}

## Finished

## History
"""
    head = "# Written by `python -m mag init`. Edit freely.\n\n"
    return {
        "profile.yaml": head + yaml.safe_dump(profile, sort_keys=False, allow_unicode=True),
        "sources.yaml": head + yaml.safe_dump(sources, sort_keys=False, allow_unicode=True),
        "interests.md": interests,
        "reading.md": reading,
    }


def interview(ask: Callable[[str], str] = input, out: Callable[[str], None] = print, root: Path = ROOT) -> dict:
    def q(prompt: str, default: str = "") -> str:
        got = ask(f"{prompt}" + (f" [{default}]" if default else "") + ": ").strip()
        return got or default

    def choice(prompt: str, options: list[str], default: str) -> str:
        while True:
            got = q(f"{prompt} ({' / '.join(options)})", default).lower()
            if got in options:
                return got
            out(f"  Please answer one of: {', '.join(options)}")

    out("\nLet's set up your magazine. Press Enter to accept the [default].\n")
    a: dict = {}
    a["name"] = q("Magazine name", "My Mag")
    a["masthead"] = q("Two big words for the weekly cover", a["name"].upper())
    a["reader"] = q("How should the editor address you (e.g. a first name)", "the reader")
    a["timezone"] = q("Your time zone", "Europe/London")
    out("\nEditions: the weekly magazine is always on.")
    a["bookclub"] = choice("Book Club pieces about what you're reading", ["weekly", "adhoc", "off"], "weekly")
    a["journal"] = choice("A monthly journal of reflection prompts", ["monthly", "off"], "monthly")
    a["delivery"] = choice("\nDeliver to", ["kindle", "email"], "kindle")
    a["mail"] = choice("Your email provider (sends the issue, reads newsletters)", ["gmail", "fastmail", "other"], "gmail")
    if a["mail"] == "other":
        a["smtp_host"] = q("SMTP host (must support SSL on port 465)")
        a["smtp_port"] = q("SMTP port", "465")
        a["imap_host"] = q("IMAP host")
    out("\nStarter sources (you can add your own later in sources.yaml):")
    available = packs(root)
    for i, p in enumerate(available, 1):
        out(f"  {i}. {p['title']}: {p.get('description', '')}")
    default_ids = ",".join(str(i) for i, p in enumerate(available, 1) if p["id"] != "news")
    picked = q("Which packs? Numbers separated by commas", default_ids)
    a["packs"] = [available[int(n) - 1]["id"] for n in _split(picked, ",") if n.isdigit() and 0 < int(n) <= len(available)]
    label = q("Mail folder or label for newsletters ('none' to skip)", "my-mag")
    a["label"] = "" if label.lower() == "none" else label
    out("\nA first draft of your interests (the editor's brief). Separate items with ';'.")
    a["topics"] = _split(q("Topics you love"), ";")
    a["threads"] = _split(q("Questions you're working through right now"), ";")
    a["trusted"] = _split(q("Writers or publications you trust"), ";")
    a["avoid"] = _split(q("What you want less of"), ";")
    a["books"] = _split(q("Books you're reading now, with where you're up to"), ";")
    return a


def run(force: bool = False, ask: Callable[[str], str] = input, out: Callable[[str], None] = print, root: Path = ROOT) -> None:
    existing = [f for f in FILES if (root / f).exists()]
    if existing and not force:
        got = ask(f"This will replace {', '.join(existing)}. Continue? [y/N]: ").strip().lower()
        if got not in ("y", "yes"):
            out("Nothing changed.")
            return
    files = build_files(interview(ask, out, root), root)
    for name, text in files.items():
        (root / name).write_text(text)
    out(
        "\nWritten: " + ", ".join(files) + ".\n\nNext:\n"
        "  1. Add three repository secrets (Settings → Secrets and variables → Actions):\n"
        "     MAIL_USER (your email address), MAIL_PASSWORD (an app password), DELIVER_TO\n"
        "     (your Send-to-Kindle address, or the inbox to receive issues).\n"
        "  2. Commit and push these files.\n"
        "  3. Run the 'gather' workflow once from the Actions tab, then point your AI agent at\n"
        "     AGENTS.md and ask it to run the weekly playbook. See README for details.\n"
    )
