"""Render docs/images/header.jpg: the three edition covers as books on a table, with the title.

    PYTHONPATH=. python docs/make_header.py
"""

from __future__ import annotations

import io
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from mag import config
from mag.epub import _font, make_cover
from mag.util import issue_date_line, issue_number

W, H = 1800, 760
OUT = "docs/images/header.jpg"


def table() -> Image.Image:
    """A light oak tabletop: planks with seams, long wavy grain, a gentle vignette."""
    rnd = random.Random(7)
    grain = Image.new("L", (W, H), 128)
    d = ImageDraw.Draw(grain)
    plank_h = 190
    for top in range(-40, H, plank_h):
        tone = rnd.randint(-18, 18)  # each plank a slightly different shade
        d.rectangle([0, top, W, top + plank_h], fill=128 + tone)
        y = top
        while y < top + plank_h:
            y += rnd.choice([2, 3, 4, 6, 9])
            amp, freq, phase = rnd.uniform(2, 7), rnd.uniform(0.002, 0.006), rnd.uniform(0, 6.3)
            pts = [(x, y + amp * math.sin(x * freq + phase)) for x in range(0, W + 20, 20)]
            d.line(pts, fill=128 + tone + rnd.choice([-38, -26, -14, 12, 20]), width=rnd.choice([1, 1, 2, 3]))
        d.line([(0, top), (W, top)], fill=40, width=3)  # plank seam
    grain = grain.filter(ImageFilter.GaussianBlur(1.1))
    dark = Image.new("RGB", (W, H), (128, 88, 52))
    light = Image.new("RGB", (W, H), (226, 190, 140))
    img = Image.composite(light, dark, grain)
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-W * 0.25, -H * 0.6, W * 1.25, H * 1.6], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(img, Image.new("RGB", (W, H), (96, 64, 36)), v)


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


def main() -> None:
    cfg = config.load()
    covers = []
    for iss, ed in (("2026-W51-2", "bookclub"), ("2026-M12", "journal"), ("2026-W51", "magazine")):
        png = make_cover(cfg.edition_title(iss, ed), issue_date_line(iss), [], cfg.edition_subtitle(ed),
                         style=ed, number=issue_number(iss), masthead=cfg.masthead, name=cfg.name)
        covers.append(Image.open(io.BytesIO(png)))

    base = table().convert("RGBA")
    # title block, left
    d = ImageDraw.Draw(base)
    ink, accent = (28, 26, 23), (150, 52, 30)
    d.text((110, 220), "My Mag", font=_font(150, bold=True), fill=ink)
    d.text((116, 400), "A personal weekly magazine,", font=_font(44), fill=ink)
    d.text((116, 456), "edited by an AI agent and you.", font=_font(44), fill=ink)
    d.line([(118, 540), (520, 540)], fill=accent, width=5)
    d.text((118, 566), "Weekly  ·  Book Club  ·  Monthly journal", font=_font(32), fill=(60, 48, 36))

    # books, fanned: back two first, the weekly on top
    place(base, book(covers[0], 268), 1010, 372, 8)
    place(base, book(covers[1], 268), 1612, 380, -6)
    place(base, book(covers[2], 300), 1310, 392, 1.5)
    base.convert("RGB").save(OUT, quality=88, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
