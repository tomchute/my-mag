"""Render docs/images/header.jpg (README, wide) and docs/images/social.jpg (3:4, for social posts):
the three edition covers as books on leather, with the title.

    PYTHONPATH=. python docs/make_header.py
"""

from __future__ import annotations

import io
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from mag import config
from mag.epub import _font, _heading, make_cover
from mag.util import issue_date_line, issue_number

W, H = 1800, 760
# All caps, like the cover mastheads: Montagu Slab's lowercase "a" has a slab foot that
# crowds the "g" at headline size.
TITLE = "MY MAG"
OUT = "docs/images/header.jpg"
SOCIAL_W, SOCIAL_H = 1080, 1440  # 3:4 portrait
SOCIAL_OUT = "docs/images/social.jpg"


def table(W: int = W, H: int = H) -> Image.Image:
    """Lightly textured tan leather: soft mottling, fine pebble grain, darker towards the edges."""
    rnd = random.Random(7)
    base = (222, 172, 114)
    # broad mottling: low-resolution noise scaled up smoothly
    small = Image.new("L", (W // 60, H // 60))
    small.putdata([rnd.randint(88, 168) for _ in range(small.width * small.height)])
    mottle = small.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(22))
    # fine pebble grain: blurred speckle, embossed so it catches light
    speck = Image.new("L", (W, H))
    speck.putdata([rnd.randint(0, 255) for _ in range(W * H)])
    pebble = speck.filter(ImageFilter.GaussianBlur(1.8)).filter(ImageFilter.EMBOSS).filter(ImageFilter.GaussianBlur(0.6))
    pebble = pebble.point(lambda v: max(0, min(255, int(128 + (v - 128) * 1.6))))
    # combine: tone from the mottle, texture from the pebble
    tone = ImageChops.add(mottle, pebble, scale=2.0, offset=-64)
    dark = Image.new("RGB", (W, H), tuple(int(c * 0.80) for c in base))
    light = Image.new("RGB", (W, H), tuple(min(255, int(c * 1.14)) for c in base))
    img = Image.composite(light, dark, tone)
    # vignette: the edges fall away into deeper brown
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([W * 0.02, -H * 0.12, W * 0.98, H * 1.12], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(150))
    return Image.composite(img, Image.new("RGB", (W, H), (128, 82, 44)), v)


def book(cover: Image.Image, w: int) -> Image.Image:
    """Turn a flat cover into a book seen from above: spine shading and a page block."""
    h = round(cover.height * w / cover.width)
    c = cover.convert("RGB").resize((w, h), Image.LANCZOS)
    # spine: a soft darkening down the left edge, and a crease line
    shade = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(shade)
    for x in range(26):
        sd.line([(x, 0), (x, h)], fill=int(90 * (1 - x / 26)))
    sd.line([(30, 0), (30, h)], fill=60, width=2)
    c = Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), c, shade)
    # page block peeking out on the right and bottom
    pages = 9
    b = Image.new("RGBA", (w + pages, h + pages), (0, 0, 0, 0))
    pd = ImageDraw.Draw(b)
    pd.rectangle([pages, pages, w + pages - 1, h + pages - 1], fill=(236, 230, 214, 255))
    for i in range(0, pages, 2):
        pd.line([(w + i, pages + 2), (w + i, h + pages - 3)], fill=(214, 206, 188, 255))
        pd.line([(pages + 2, h + i), (w + pages - 3, h + i)], fill=(214, 206, 188, 255))
    b.paste(c, (0, 0))
    return b


def place(base: Image.Image, obj: Image.Image, cx: int, cy: int, angle: float) -> None:
    """Rotate obj, cast a soft shadow down-right, and paste it centred on (cx, cy)."""
    rot = obj.rotate(angle, resample=Image.BICUBIC, expand=True)
    alpha = rot.getchannel("A")
    shadow = Image.new("RGBA", rot.size, (40, 24, 10, 0))
    shadow.putalpha(alpha.point(lambda v: int(v * 0.65)))
    pad = 60
    canvas = Image.new("RGBA", (rot.width + pad * 2, rot.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(shadow, (pad + 18, pad + 24), shadow)
    canvas = canvas.filter(ImageFilter.GaussianBlur(16))
    # a tighter contact shadow right under the book
    contact = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    c2 = Image.new("RGBA", rot.size, (30, 18, 8, 0))
    c2.putalpha(alpha.point(lambda v: int(v * 0.45)))
    contact.paste(c2, (pad + 4, pad + 6), c2)
    canvas = Image.alpha_composite(canvas, contact.filter(ImageFilter.GaussianBlur(4)))
    canvas.paste(rot, (pad, pad), rot)
    base.alpha_composite(canvas, (cx - canvas.width // 2, cy - canvas.height // 2))


def covers() -> list[Image.Image]:
    """The bookclub, journal and weekly covers, in that order."""
    cfg = config.load()
    out = []
    for iss, ed in (("2026-W51-2", "bookclub"), ("2026-M12", "journal"), ("2026-W51", "magazine")):
        png = make_cover(cfg.edition_title(iss, ed), issue_date_line(iss), [], cfg.edition_subtitle(ed),
                         style=ed, number=issue_number(iss), masthead=cfg.masthead, name=cfg.name)
        out.append(Image.open(io.BytesIO(png)))
    return out


def social() -> None:
    """3:4 portrait: the title block centred at the top, the books fanned below it."""
    w, h = SOCIAL_W, SOCIAL_H
    base = table(w, h).convert("RGBA")
    d = ImageDraw.Draw(base)
    ink, accent = (28, 26, 23), (150, 52, 30)
    cx = w // 2
    d.text((cx, 300), TITLE, font=_heading(150), fill=ink, anchor="ms")
    tag = _font(40)
    d.text((cx, 384), "A personal weekly magazine,", font=tag, fill=ink, anchor="ms")
    d.text((cx, 436), "edited by an AI agent and you.", font=tag, fill=ink, anchor="ms")
    d.line([(cx - 200, 476), (cx + 200, 476)], fill=accent, width=5)
    d.text((cx, 528), "Weekly  ·  Book Club  ·  Monthly journal", font=_font(30), fill=ink, anchor="ms")
    # books, fanned: back two first, the weekly on top, overlapping only at their edges
    bc, jn, wk = covers()
    place(base, book(bc, 300), 252, 950, 6)
    place(base, book(jn, 300), 828, 958, -5)
    place(base, book(wk, 330), 540, 984, 1.5)
    base.convert("RGB").save(SOCIAL_OUT, quality=88, optimize=True, progressive=True)


def main() -> None:
    books = covers()
    base = table().convert("RGBA")
    # title block, left
    d = ImageDraw.Draw(base)
    ink, accent = (28, 26, 23), (150, 52, 30)
    # Lay the block out from measured text heights (the heading font's descenders run deep),
    # centred vertically on the table.
    title_font, tag_font, row_font = _heading(150), _font(44), _font(32)
    title_box = d.textbbox((0, 0), TITLE, font=title_font, anchor="ls")  # relative to the baseline
    block = -title_box[1] + title_box[3] + 36 + 56 + 44 + 40 + 26 + 32
    y = (base.height - block) // 2 - title_box[1]  # baseline of the title
    d.text((110, y), TITLE, font=title_font, fill=ink, anchor="ls")
    y += title_box[3] + 36
    d.text((116, y), "A personal weekly magazine,", font=tag_font, fill=ink)
    d.text((116, y + 56), "edited by an AI agent and you.", font=tag_font, fill=ink)
    y += 56 + 44 + 40
    d.line([(118, y), (520, y)], fill=accent, width=5)
    d.text((118, y + 26), "Weekly  ·  Book Club  ·  Monthly journal", font=row_font, fill=ink)

    # books, fanned: back two first, the weekly on top
    place(base, book(books[0], 268), 1010, 372, 8)
    place(base, book(books[1], 268), 1612, 380, -6)
    place(base, book(books[2], 300), 1310, 392, 1.5)
    base.convert("RGB").save(OUT, quality=88, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
    social()
