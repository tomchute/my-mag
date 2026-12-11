import datetime as dt
import email
import json
import shutil
import subprocess
import zipfile
from email import policy
from email.message import EmailMessage
from pathlib import Path

import pytest
import yaml

from mag import config, fetch
from mag import __main__ as cli
from mag.epub import build
from mag.gather import is_post, merge, parse_feed
from mag.inbox import find_post_url, parse_newsletter
from mag.sanitize import clean_html, slice_blocks, text_to_html
from mag.util import clean_url, issue_id, issue_monday, issue_title, parse_issue, url_key

FIX = Path(__file__).parent / "fixtures"
NOW = dt.datetime(2026, 11, 14, tzinfo=dt.timezone.utc)


def load_email():
    return email.message_from_bytes((FIX / "newsletter.eml").read_bytes(), policy=policy.default)


# --- util --------------------------------------------------------------------

def test_issue_ids():
    assert issue_id(dt.date(2026, 11, 14)) == "2026-W46"
    assert issue_monday("2026-W46") == dt.date(2026, 11, 9)
    assert issue_title("My Mag · {year} · Wk {week:02d}", "2027-W03") == "My Mag · 2027 · Wk 03"
    assert issue_id(dt.date(2026, 11, 14), 2) == "2026-W46-2"
    assert issue_monday("2026-W46-2") == dt.date(2026, 11, 9)
    assert issue_title("My Mag · {year} · Wk {week:02d}", "2026-W46-2") == "My Mag · 2026 · Wk 46 (2)"
    with pytest.raises(ValueError):
        parse_issue("2026-46")


def test_urls():
    assert clean_url("https://www.Example.com/p/x/?utm_source=rss&id=3&r=abc#c") == "https://www.Example.com/p/x/?id=3"
    assert url_key("https://www.Example.com/p/x/?id=3") == url_key("https://example.com/p/x") == "example.com/p/x"


# --- sanitize ----------------------------------------------------------------

def test_clean_html_layout_and_chrome():
    out = clean_html(
        "<table><tr><td><h1>T</h1><div>one</div><div>two <b>b</b></div></td></tr></table>"
        "<div class='subscribe-widget'>Subscribe</div><img src=x><script>x</script><p></p>"
        "<p><a href='javascript:x'>j</a> <a href='https://ok' onclick='1'>ok</a></p>"
    )
    assert out == "<h2>T</h2>\n<p>one</p>\n<p>two <b>b</b></p>\n<p><a>j</a> <a href=\"https://ok\">ok</a></p>"


def test_clean_html_wraps_loose_text_keeping_spaces():
    assert clean_html("Loose <em>inline</em> text<p>para</p>") == "<p>Loose <em>inline</em> text</p>\n<p>para</p>"


def test_clean_html_lifts_blocks_out_of_paragraphs_and_links():
    out = clean_html('<p>Intro <span><h3>Head</h3></span> more</p><p><a href="https://x"><h3>Linked</h3></a></p>')
    assert out == "<p>Intro </p>\n<h3>Head</h3>\n<p> more</p>\n<h3>Linked</h3>"


def test_slice_blocks():
    frag = clean_html("<p>Intro</p><p>Chapter I begins</p><p>middle</p><p>THE END</p><p>Licence</p>")
    assert slice_blocks(frag, "chapter i", "the end") == "<p>Chapter I begins</p>\n<p>middle</p>\n<p>THE END</p>"
    with pytest.raises(ValueError):
        slice_blocks(frag, "nope", None)


def test_text_to_html_escapes():
    assert text_to_html("a < b\nstill a\n\nnext") == "<p>a &lt; b still a</p>\n<p>next</p>"


# --- gather ------------------------------------------------------------------

def test_parse_feed_filters_old_and_normalizes():
    items = parse_feed((FIX / "feed.xml").read_bytes(), "newsletters", "Example Stack", NOW - dt.timedelta(days=8), 10)
    assert [i["title"] for i in items] == ["The Gut Renews Itself", "Paid: Sleep and Memory"]
    assert items[0]["url"] == "https://example.substack.com/p/the-gut-renews-itself"  # utm_source stripped
    assert items[0]["author"] == "Jane Writer"
    assert items[0]["words"] > 400 and items[1]["words"] < 50


def test_parse_newsletter_email():
    item = parse_newsletter(load_email())
    assert item["title"] == "Paid: Sleep and Memory"
    assert item["source"] == "Example Stack"
    assert item["url"] == "https://example.substack.com/p/sleep-and-memory"
    assert item["message_id"] == "<abc123@substack.com>"
    assert item["words"] > 400


def test_newsletter_summary_skips_preview_padding_and_header():
    pad = "\u034f \u00ad" * 150
    html = (
        '<div style="display:none;max-height:0;overflow:hidden">'
        f"Harbour Lights, Serialized Fiction, Winter{pad}</div>"
        '<h1><a href="https://x.substack.com/p/the-long-way-home">13. The Long Way Home</a></h1>'
        "<p>Harbour Lights, Serialized Fiction</p><p>Jane Writer</p><p>Nov 2</p>"
        '<p><a href="https://x.substack.com/app-link">READ IN APP</a></p>'
        "<p>The morning after the wedding, Ada counted the envelopes twice and still came up short.</p>"
        "<p>Her mother said nothing about it at breakfast.</p>"
    )
    msg = EmailMessage()
    msg["From"] = "Jane Writer <janewriter@substack.com>"
    msg["Subject"] = "13. The Long Way Home"
    msg.set_content(html, subtype="html")
    item = parse_newsletter(msg)
    assert item["summary"].startswith("The morning after the wedding, Ada counted")
    assert "\u034f" not in item["summary"] and "\u00ad" not in item["summary"]
    assert "Descent of Frost" not in item["summary"]
    assert len(item["summary"].split()) <= 61
    assert item["words"] < 60  # padding no longer counted as words


def test_newsletter_summary_falls_back_without_paragraphs():
    msg = EmailMessage()
    msg["From"] = "A <a@substack.com>"
    msg["Subject"] = "Short"
    msg.set_content("<div>Just a short note with no paragraph tags at all here.</div>", subtype="html")
    assert parse_newsletter(msg)["summary"] == "Just a short note with no paragraph tags at all here."


def test_find_post_url_skips_comment_and_redirect_links():
    html = '<a href="https://x.com/p/slug/comments">c</a><a href="https://x.com/p/slug?r=1">t</a>'
    assert find_post_url(html) == "https://x.com/p/slug"


def test_merge_matches_email_to_rss_by_title_when_urls_differ():
    rss = parse_feed((FIX / "feed.xml").read_bytes(), "newsletters", "Example Stack", NOW - dt.timedelta(days=8), 10)
    mail = {**parse_newsletter(load_email()), "section": "newsletters", "url": "https://open.substack.com/pub/example/p/sleep-and-memory"}
    out = merge(rss, [mail], set())
    assert sorted((c["title"], c["origin"]) for c in out) == [("Paid: Sleep and Memory", "email"), ("The Gut Renews Itself", "rss")]


def test_merge_prefers_email_and_drops_sent():
    rss = parse_feed((FIX / "feed.xml").read_bytes(), "newsletters", "Example Stack", NOW - dt.timedelta(days=8), 10)
    sci = [{**rss[0], "section": "science", "url": "https://q.org/a", "title": "Sci", "published": "2026-11-12T00:00:00+00:00"}]
    mail = {**parse_newsletter(load_email()), "section": "newsletters"}
    out = merge(rss + sci, [mail], sent_urls={"https://example.substack.com/p/the-gut-renews-itself"})
    assert [(c["id"], c["title"], c["origin"]) for c in out] == [
        ("c01", "Paid: Sleep and Memory", "email"),
        ("c02", "Sci", "rss"),
    ]
    assert out[0]["author"] == "Jane Writer"  # kept from the RSS copy


# --- picks -------------------------------------------------------------------

def test_resolve_picks_rejects_unknown_ids():
    cands = [{"id": "c01"}]
    jobs = cli.resolve_picks({"picks": [{"id": "c01", "note": "n"}, {"title": "T", "url": "https://u"}]}, cands)
    assert [j["kind"] for j in jobs] == ["candidate", "classic"]
    with pytest.raises(SystemExit):
        cli.resolve_picks({"picks": [{"id": "c99"}]}, cands)


def test_auto_picks_takes_n_per_section():
    cands = [{"id": f"c{i}", "section": s} for i, s in enumerate("aaabbc")]
    assert [p["id"] for p in cli.auto_picks(cands, 2)["picks"]] == ["c0", "c1", "c3", "c4", "c5"]


# --- fetch + build (offline) ------------------------------------------------------

@pytest.fixture
def offline(monkeypatch):
    feed = (FIX / "feed.xml").read_bytes()
    gutenberg = (
        "Header junk\n*** START OF THE PROJECT GUTENBERG EBOOK X ***\n\nTHE TALE\n\n"
        + "\n\n".join(f"Paragraph {i} of the tale, with several words in it." for i in range(40))
        + "\n\nTHE END\n\n*** END OF THE PROJECT GUTENBERG EBOOK X ***\nLicence"
    ).encode()

    def fake_get(url, **_):
        if url.endswith(".txt"):
            return gutenberg, "text/plain; charset=utf-8"
        if "feed" in url:
            return feed, "application/rss+xml"
        raise RuntimeError("offline")

    class FakeInbox:
        def by_message_id(self, mid):
            return load_email()

    monkeypatch.setattr(fetch, "http_get", fake_get)
    monkeypatch.setattr(fetch.Fetcher, "_inbox_conn", lambda self: FakeInbox())


def make_cfg():
    cfg = config.load()
    cfg.sections[0].feeds = [config.Feed("Example Stack", "https://example.substack.com/feed")]
    return cfg


def test_fetch_and_build_valid_epub(offline, tmp_path):
    cfg = make_cfg()
    rss = parse_feed((FIX / "feed.xml").read_bytes(), "newsletters", "Example Stack", NOW - dt.timedelta(days=8), 10)
    mail = {**parse_newsletter(load_email()), "section": "newsletters"}
    f = fetch.Fetcher(cfg, log=lambda *_: None)

    gut = f.candidate(rss[0], "Builds on the microbiome thread.")
    assert gut.words > 400
    assert "<h2>The Gut Renews Itself</h2>" not in gut.body  # duplicate title removed
    assert "Subscribe" not in gut.body and "<img" not in gut.body

    with pytest.raises(RuntimeError):  # teaser only, web fetch offline
        f.candidate(rss[1], None)

    sleep = f.candidate(mail, None)
    assert "consolidating memories" in sleep.body
    assert "Unsubscribe" not in sleep.body

    tale = f.classic({"title": "The Tale", "author": "A. Author", "url": "https://gutenberg.org/x.txt", "start": "THE TALE", "end": "THE END"})
    assert tale.body.startswith("<p>THE TALE</p>") and tale.body.endswith("<p>THE END</p>")

    out = build(cfg, "2026-W46", [tale, gut, sleep], tmp_path / "mag.epub", note="Morning.\n\nThree pieces this week.")
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        assert z.read("mimetype") == b"application/epub+zip"
        contents = z.read("EPUB/contents.xhtml").decode()
    assert "EPUB/cover.png" in names
    assert "EPUB/fonts/MontaguSlab-Medium.ttf" in names  # headings font travels with the book
    # sections follow config order: newsletters before classics
    assert contents.index("The Gut Renews Itself") < contents.index("The Tale")
    assert "Morning." in contents

    if shutil.which("java"):
        res = subprocess.run(["python", "-m", "epubcheck", str(out)], capture_output=True, text=True)
        assert res.returncode == 0, res.stdout + res.stderr


def test_cli_build_and_dry_send(offline, tmp_path, monkeypatch):
    issues = tmp_path / "issues"
    folder = issues / "2026-W46"
    folder.mkdir(parents=True)
    rss = parse_feed((FIX / "feed.xml").read_bytes(), "newsletters", "Example Stack", NOW - dt.timedelta(days=8), 10)
    (folder / "candidates.json").write_text(json.dumps({"candidates": merge(rss, [], set())}))
    (folder / "picks.yaml").write_text("note: Hello.\npicks:\n  - id: c02\n    note: why\n  - id: c01\n")
    monkeypatch.setattr(cli, "ISSUES", issues)
    cfg = make_cfg()
    monkeypatch.setattr(cli.config, "load", lambda path=None: cfg)
    cli.main(["build", "--issue", "2026-W46", "--out", str(tmp_path / "out")])
    report = json.loads((tmp_path / "out" / "build-report.json").read_text())
    assert [a["title"] for a in report["articles"]] == ["The Gut Renews Itself"]
    assert [f["title"] for f in report["failures"]] == ["Paid: Sleep and Memory"]
    cli.main(["send", "--issue", "2026-W46", "--epub", report["epub"], "--dry-run"])


def test_gather_picks_bonus_issue_and_guards_picks(tmp_path, monkeypatch):
    issues = tmp_path / "issues"
    monkeypatch.setattr(cli, "ISSUES", issues)
    today = dt.date(2026, 11, 14)
    assert cli.next_issue(today) == "2026-W46"
    (issues / "2026-W46").mkdir(parents=True)
    (issues / "2026-W46" / "sent.json").write_text("{}")
    assert cli.next_issue(today) == "2026-W46-2"

    # A week that already has picks is not re-gathered (ids would shift under the picks)
    (issues / "2026-W46" / "picks.yaml").write_text("picks: []\n")
    called = []
    monkeypatch.setattr("mag.gather.gather", lambda *a, **k: called.append(1) or ([], []))
    monkeypatch.setattr(cli.config, "load", lambda path=None: None)
    cli.main(["gather", "--issue", "2026-W46"])
    assert not called and not (issues / "2026-W46" / "candidates.json").exists()
    cli.main(["gather", "--issue", "2026-W46", "--force"])
    assert called and (issues / "2026-W46" / "candidates.json").exists()


def test_email_section_routing():
    cfg = config.load()
    cfg.inbox_route = {"sciencewriter": "science"}
    assert cfg.email_section("A Science Writer <sciencewriter@substack.com>") == "science"
    assert cfg.email_section("Example Stack <examplestack@substack.com>") == cfg.inbox_section
    assert parse_newsletter(load_email())["sender"] == "Example Stack <examplestack@substack.com>"


def test_non_post_emails_are_skipped():
    from email.message import EmailMessage

    welcome = EmailMessage()
    welcome["From"] = "Some Stack <somestack@substack.com>"
    welcome["Subject"] = "You're in. Now the uncomfortable part."
    welcome.add_alternative('<p>Thanks for subscribing! <a href="https://somestack.substack.com/subscribe">Manage</a></p>', subtype="html")
    assert not is_post(parse_newsletter(welcome))
    assert is_post(parse_newsletter(load_email()))


def test_cover_title_cut_ends_with_ellipsis():
    from PIL import Image, ImageDraw

    from mag.epub import _clamp, _font

    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    long = "The Athlete Is the Creator. The University Is Becoming the Network of Everything Now"
    lines = _clamp(d, long, _font(66, bold=True), 1340, 2)
    assert len(lines) == 2 and lines[-1].endswith("…")
    assert _clamp(d, "Short title", _font(66, bold=True), 1340, 2) == ["Short title"]


def test_cover_renders_subtitle_and_overflow():
    import io

    from PIL import Image

    from mag.epub import make_cover

    png = make_cover("46 · My Mag · 2026", "Week of 9 November 2026", [f"Headline number {i}" for i in range(16)], "Weekly picks")
    assert Image.open(io.BytesIO(png)).size == (1600, 2560)
    assert config.load().cover_subtitle == "Weekly picks"


PREVIEW_HTML = (
    '<p><a href="https://examplecoach.substack.com/p/real-intimacy">View this post on the web</a></p>'
    "<p>Everyone wants connection, but no one wants the part where their needs go unmet.</p>"
    "<p>Our culture has done a really good job of convincing us that real love means ease and nothing else...</p>"
    "<p>Unsubscribe</p>"
)


def _preview_email():
    msg = EmailMessage()
    msg["From"] = "Example Coach <examplecoach@substack.com>"
    msg["Subject"] = "Real Intimacy"
    msg["Message-ID"] = "<prev@substack.com>"
    msg.set_content(PREVIEW_HTML, subtype="html")
    return msg


def test_preview_email_is_flagged_at_gather():
    from mag.inbox import is_preview

    assert parse_newsletter(_preview_email())["preview"] is True
    assert is_preview("<p>A whole post that ends properly, as posts usually do at the end.</p>") is False


def test_preview_email_is_replaced_by_the_public_post(monkeypatch):
    paras = "".join(f"<p>Paragraph {i}: the relationship lives in the gap, the misattunements and the repairs between two people.</p>" for i in range(60))
    full = f"<html><body><article><h1>Real Intimacy</h1>{paras}</article></body></html>"
    calls = []

    def fake_get(url, **kw):
        calls.append(url)
        return full.encode(), "text/html"

    class FakeInbox:
        def by_message_id(self, mid):
            return _preview_email()

    monkeypatch.setattr(fetch, "http_get", fake_get)
    f = fetch.Fetcher(config.load(), log=lambda *a: None)
    f._inbox = FakeInbox()
    cand = {"origin": "email", "message_id": "<prev@substack.com>", "url": "https://open.substack.com/pub/examplecoach/p/real-intimacy"}
    body = f.from_email(cand)
    assert calls[0] == "https://examplecoach.substack.com/p/real-intimacy"
    assert body.count("misattunements") > 30


def test_preview_email_kept_when_site_refuses(monkeypatch):
    calls = []

    def refuse(url, **kw):
        calls.append(url)
        raise RuntimeError(f"GET {url} failed: HTTP Error 403: Forbidden")

    class FakeInbox:
        def by_message_id(self, mid):
            return _preview_email()

    monkeypatch.setattr(fetch, "http_get", refuse)
    f = fetch.Fetcher(config.load(), log=lambda *a: None)
    f._inbox = FakeInbox()
    body = f.from_email({"origin": "email", "message_id": "x", "url": "https://examplecoach.substack.com/p/real-intimacy"})
    assert "Everyone wants connection" in body
    assert len(calls) == 1  # a 403 is final: no second attempt via the API


def test_paid_preview_with_footer_is_flagged():
    from mag.inbox import is_preview

    html = (
        '<div class="body markup"><p>We tend to think we need to feel good in order to experience pleasure at all.</p>'
        "<p>And our ability to move between them has a lot to do with how we understand ourselves...</p></div>"
        '<div class="paywall paywall-white-background" data-testid="paywall"><h2>Continue reading this post for free in the Substack app</h2></div>'
        "<p>© 2026 Example Coach, 1 Example Street, Anytown Unsubscribe</p>"
    )
    assert is_preview(html)
    assert is_preview(html.replace('data-testid="paywall"', "").replace("paywall paywall-white-background", "x"))


def test_excluded_senders_are_matched_case_insensitively():
    cfg = config.load()
    cfg.inbox_exclude = ("janewriter",)
    assert cfg.email_excluded("Jane Writer <JaneWriter@substack.com>")
    assert not cfg.email_excluded("Example Stack <examplestack@substack.com>")


def test_free_post_with_upgrade_footer_is_not_a_preview():
    from mag.inbox import is_preview

    paras = "".join(f"<p>Paragraph {i} of a whole free post that ends where the writer meant it to end.</p>" for i in range(30))
    html = f'<div class="body markup">{paras}</div><p>You are a free subscriber. <a href="#">Upgrade to paid</a> to support this newsletter.</p>'
    assert not is_preview(html)


def test_written_piece_is_built_from_a_repo_file(tmp_path, monkeypatch):
    from mag import config as cfgmod

    cfg = config.load()
    (tmp_path / "issues" / "X").mkdir(parents=True)
    (tmp_path / "issues" / "X" / "bookclub.html").write_text(
        "<h2>Commentary</h2><p>The second part returns to weight and lightness.</p><script>bad()</script>"
    )
    monkeypatch.setattr(cfgmod, "ROOT", tmp_path)
    jobs = cli.resolve_picks({"picks": [{"title": "Book Club", "file": "issues/X/bookclub.html", "section": "bookclub"}]}, [])
    assert jobs[0]["kind"] == "written"
    art = fetch.Fetcher(cfg, log=lambda *a: None).written(jobs[0]["pick"])
    assert art.section == "bookclub" and "weight and lightness" in art.body and "bad()" not in art.body


def test_written_piece_must_stay_inside_the_repo(tmp_path, monkeypatch):
    from mag import config as cfgmod

    cfg = config.load()
    monkeypatch.setattr(cfgmod, "ROOT", tmp_path)
    with pytest.raises(RuntimeError):
        fetch.Fetcher(cfg, log=lambda *a: None).written({"title": "x", "file": "../../etc/passwd"})


def test_bookclub_edition_has_its_own_title_and_cover():
    import io

    from PIL import Image

    from mag.epub import make_cover

    cfg = config.load()
    assert cfg.edition_title("2026-W50-3", "bookclub") == "50.2 · My Mag Book Club · 2026"
    assert cfg.edition_title("2026-W50-3") == "50.2 · My Mag · 2026"
    weekly = Image.open(io.BytesIO(make_cover("t", "d", ["A"], "s")))
    club = Image.open(io.BytesIO(make_cover("t", "d", ["A"], "s", style="bookclub")))
    assert weekly.getpixel((40, 1300)) != club.getpixel((40, 1300))  # different paper colour (left margin)


def test_build_report_carries_the_bookclub_title(tmp_path, monkeypatch):
    from mag import config as cfgmod

    cfg = config.load()
    (tmp_path / "issues" / "2026-W50-3").mkdir(parents=True)
    (tmp_path / "issues" / "2026-W50-3" / "club.html").write_text("<p>" + "The reader forgets themselves in the work. " * 30 + "</p>")
    (tmp_path / "issues" / "2026-W50-3" / "picks.yaml").write_text(
        "edition: bookclub\npicks:\n  - title: Book Club\n    file: issues/2026-W50-3/club.html\n    section: bookclub\n"
    )
    monkeypatch.setattr(cfgmod, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "ISSUES", tmp_path / "issues")
    monkeypatch.setattr(config, "load", lambda *a, **k: cfg)
    cli.main(["build", "--issue", "2026-W50-3", "--out", str(tmp_path / "out")])
    report = json.loads((tmp_path / "out" / "build-report.json").read_text())
    assert report["title"] == "50.2 · My Mag Book Club · 2026" and report["edition"] == "bookclub"


def test_issue_numbers_and_titles():
    from mag.util import issue_date_line, issue_number

    cfg = config.load()
    assert issue_number("2026-W50") == "50" and issue_number("2027-W03") == "03"
    assert issue_number("2026-W50-2") == "50.1" and issue_number("2026-W50-4") == "50.3"
    assert cfg.edition_title("2026-W50") == "50 · My Mag · 2026"
    assert cfg.edition_title("2026-W51-2", "bookclub") == "51.1 · My Mag Book Club · 2026"
    assert issue_number("2026-M12") == "DEC 2026"
    assert cfg.edition_title("2026-M12", "journal") == "My Mag Monthly Journal - DEC 2026"
    assert issue_date_line("2026-M12") == "December 2026"
    assert issue_date_line("2026-W50") == "Week of 7 December 2026"


def test_journal_cover_renders():
    import io

    from PIL import Image

    from mag.epub import make_cover

    png = make_cover("My Mag Monthly Journal - DEC 2026", "December 2026", ["Ten questions"], "Questions to sit with", style="journal", number="DEC 2026")
    assert Image.open(io.BytesIO(png)).size == (1600, 2560)


def test_profile_sets_name_masthead_and_titles(tmp_path):
    (tmp_path / "sources.yaml").write_text("sections:\n  - id: mind\n    title: Mind\n    feeds: []\n")
    (tmp_path / "profile.yaml").write_text("name: Sunday Reader\nmasthead: SUNDAY READER\ndelivery: {method: email}\n")
    cfg = config.load(tmp_path / "sources.yaml")
    assert cfg.masthead == ("SUNDAY", "READER") and cfg.delivery == "email"
    assert cfg.edition_title("2026-W50") == "50 · Sunday Reader · 2026"
    assert cfg.edition_title("2026-W50-2", "bookclub") == "50.1 · Sunday Reader Book Club · 2026"


def test_init_writes_starting_files(tmp_path):
    import shutil

    from mag import setup

    shutil.copytree(config.ROOT / "starter", tmp_path / "starter")
    answers = iter([
        "Sunday Reader", "", "Sam", "",            # name, masthead, reader, time zone
        "adhoc", "off", "email", "gmail",           # bookclub, journal, delivery, mail
        "1,3", "none",                              # packs, newsletter label
        "Stoicism; sleep", "How to rest better", "", "hype", "Middlemarch, chapter 3",
    ])
    lines = []
    setup.run(force=True, ask=lambda _: next(answers), out=lines.append, root=tmp_path)
    profile = yaml.safe_load((tmp_path / "profile.yaml").read_text())
    assert profile["name"] == "Sunday Reader" and profile["reader"] == "Sam"
    assert profile["editions"] == {"weekly": True, "bookclub": "adhoc", "journal": "off"}
    sources = yaml.safe_load((tmp_path / "sources.yaml").read_text())
    assert [s["id"] for s in sources["sections"]][0] == "newsletters" and len(sources["sections"]) == 5
    assert "- Stoicism" in (tmp_path / "interests.md").read_text()
    assert "Middlemarch, chapter 3" in (tmp_path / "reading.md").read_text()
    cfg = config.load(tmp_path / "sources.yaml")
    assert cfg.name == "Sunday Reader" and cfg.inbox_label is None


def test_cover_shows_the_illustration_not_a_contents_list():
    import io

    from PIL import Image

    from mag.epub import ART_DIR, make_cover

    assert {p.name for p in ART_DIR.glob("frog-*.png")} == {"frog-magazine.png", "frog-bookclub.png", "frog-journal.png"}
    with_art = Image.open(io.BytesIO(make_cover("t", "d", ["A headline"], "s", style="bookclub", number="50.1")))
    # The sun circle sits in the lower half, where headlines used to be: expect its gold there.
    gold = sum(1 for x in range(200, 1400, 20) for y in range(1300, 2200, 20) if with_art.getpixel((x, y))[:3] == (214, 172, 80))
    assert gold > 50


def test_message_id_is_quoted_for_imap_search():
    from mag.inbox import Inbox

    class FakeImap:
        def search(self, charset, *criteria):
            self.criteria = criteria
            return "OK", [b""]

    box = Inbox("u", "p", "label")
    box._imap = FakeImap()
    assert box.by_message_id('<abc "x"@mail.example.com>\r\n') is None
    assert box._imap.criteria == ("HEADER", "Message-ID", '"<abc x@mail.example.com>"')


def test_pick_writes_picks_for_the_waiting_issue(tmp_path, monkeypatch, capsys):
    import mag.__main__ as cli

    issues = tmp_path / "issues"
    for issue, sent in (("2026-W49", True), ("2026-W50", False), ("2026-W50-2", True)):
        (issues / issue).mkdir(parents=True)
        cands = [{"id": f"c{n:02d}", "title": f"Piece {n}", "section": "s"} for n in range(1, 13)]
        (issues / issue / "candidates.json").write_text(json.dumps({"candidates": cands}))
        if sent:
            (issues / issue / "sent.json").write_text("{}")
    monkeypatch.setattr(cli, "ISSUES", issues)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)

    cli.main(["pick", "--ids", "c03, 12 7", "--note", "Short week."])
    assert capsys.readouterr().out.strip() == "2026-W50"
    doc = yaml.safe_load((issues / "2026-W50" / "picks.yaml").read_text())
    assert doc == {"note": "Short week.", "picks": [{"id": "c03"}, {"id": "c12"}, {"id": "c07"}]}

    with pytest.raises(SystemExit, match="unknown candidate id"):
        cli.main(["pick", "--ids", "c03 c99"])
    with pytest.raises(SystemExit, match="already sent"):
        cli.main(["pick", "--issue", "2026-W49", "--ids", "c01"])
