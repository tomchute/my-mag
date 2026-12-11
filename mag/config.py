"""Load profile.yaml (who it's for, editions, delivery) and sources.yaml (what it reads)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .util import issue_title

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Feed:
    name: str
    url: str


@dataclass
class Section:
    id: str
    title: str
    feeds: list[Feed] = field(default_factory=list)


@dataclass
class Config:
    title_format: str
    lookback_days: int
    max_per_feed: int
    sections: list[Section]
    inbox_label: str | None
    inbox_section: str
    inbox_route: dict[str, str]
    classics_section: Section
    cover_subtitle: str = ""
    inbox_exclude: tuple[str, ...] = ()
    name: str = "My Mag"
    masthead: tuple[str, str] = ("MY", "MAG")
    reader: str = "the reader"
    bookclub_title_format: str = "{num} · {name} Book Club · {year}"
    bookclub_cover_subtitle: str = "Reading companions"
    journal_title_format: str = "{name} Monthly Journal - {MON} {year}"
    journal_cover_subtitle: str = "Questions to sit with"
    editions: dict = field(default_factory=lambda: {"weekly": True, "bookclub": "weekly", "journal": "monthly"})
    delivery: str = "kindle"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    imap_host: str = "imap.gmail.com"

    def edition_title(self, issue: str, edition: str = "magazine") -> str:
        """Library title for an issue of the given edition (magazine, bookclub or journal)."""
        fmt = {"bookclub": self.bookclub_title_format, "journal": self.journal_title_format}.get(edition, self.title_format)
        return issue_title(fmt.replace("{name}", self.name), issue)

    def edition_subtitle(self, edition: str = "magazine") -> str:
        return {"bookclub": self.bookclub_cover_subtitle, "journal": self.journal_cover_subtitle}.get(edition, self.cover_subtitle)

    def email_excluded(self, sender: str) -> bool:
        """True when a newsletter's sender matches a `newsletters.exclude` entry."""
        sender = sender.lower()
        return any(key in sender for key in self.inbox_exclude)

    def section(self, sid: str) -> Section:
        if sid == self.classics_section.id:
            return self.classics_section
        for s in self.sections:
            if s.id == sid:
                return s
        raise KeyError(f"unknown section {sid!r}")

    def email_section(self, sender: str) -> str:
        """Section for a newsletter: first `newsletters.route` key found in the sender, else the default."""
        sender = sender.lower()
        for key, section in self.inbox_route.items():
            if key in sender:
                return section
        return self.inbox_section

    @property
    def all_sections(self) -> list[Section]:
        return [*self.sections, self.classics_section]


def load(path: Path | None = None, profile_path: Path | None = None) -> Config:
    """Read sources.yaml and, if present, profile.yaml beside it."""
    src = path or ROOT / "sources.yaml"
    data = yaml.safe_load(src.read_text()) or {}
    prof_file = profile_path or src.parent / "profile.yaml"
    prof = (yaml.safe_load(prof_file.read_text()) or {}) if prof_file.exists() else {}

    sections = [
        Section(s["id"], s["title"], [Feed(f["name"], f["url"]) for f in s.get("feeds") or []])
        for s in data.get("sections") or []
    ]
    mail_in = data.get("newsletters") or data.get("gmail") or {}
    classics = data.get("classics") or {}
    titles = prof.get("titles") or {}
    subtitles = prof.get("cover_subtitles") or {}
    mail = prof.get("mail") or {}
    masthead = prof.get("masthead") or ["MY", "MAG"]
    if isinstance(masthead, str):  # "MY MAG" -> ("MY", "MAG"); one word -> (word, "")
        masthead = (masthead.split(maxsplit=1) + [""])[:2]
    return Config(
        title_format=titles.get("weekly", "{num} · {name} · {year}"),
        lookback_days=int(data.get("lookback_days", 8)),
        max_per_feed=int(data.get("max_per_feed", 4)),
        sections=sections,
        inbox_label=mail_in.get("label"),
        inbox_section=mail_in.get("section", sections[0].id if sections else "newsletters"),
        inbox_route={str(k).lower(): v for k, v in (mail_in.get("route") or {}).items()},
        inbox_exclude=tuple(str(k).lower() for k in (mail_in.get("exclude") or [])),
        classics_section=Section(classics.get("id", "classics"), classics.get("title", "From the Shelf")),
        name=str(prof.get("name") or "My Mag"),
        masthead=(str(masthead[0]).upper(), str(masthead[1]).upper() if len(masthead) > 1 else ""),
        reader=str(prof.get("reader") or "the reader"),
        cover_subtitle=str(subtitles.get("weekly", "Weekly picks")),
        bookclub_title_format=titles.get("bookclub", "{num} · {name} Book Club · {year}"),
        bookclub_cover_subtitle=str(subtitles.get("bookclub", "Reading companions")),
        journal_title_format=titles.get("journal", "{name} Monthly Journal - {MON} {year}"),
        journal_cover_subtitle=str(subtitles.get("journal", "Questions to sit with")),
        editions={"weekly": True, "bookclub": "weekly", "journal": "monthly", **(prof.get("editions") or {})},
        delivery=str((prof.get("delivery") or {}).get("method", "kindle")),
        smtp_host=str(mail.get("smtp_host", "smtp.gmail.com")),
        smtp_port=int(mail.get("smtp_port", 465)),
        imap_host=str(mail.get("imap_host", "imap.gmail.com")),
    )
