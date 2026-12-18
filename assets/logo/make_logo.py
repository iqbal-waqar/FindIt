"""Regenerates the FindIt logo files with Pillow.

    python assets/logo/make_logo.py

Writes, next to this script:
    findit-logo.png   square logo with the name (README, Google consent screen)
    findit-mark.png   icon only, transparent (sidebar, login hero, window icon)
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent

PRIMARY = (15, 118, 110)
PRIMARY_DEEP = (7, 68, 64)
ACCENT = (245, 158, 11)
WHITE = (255, 255, 255)
TEXT = (22, 32, 42)
MUTED = (102, 114, 127)
S = 4
SIZE = 1024


def _font(bold, size):
    for path in (
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else "/usr/share/fonts/truetype/ubuntu/Ubuntu-M.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _badge(size, radius):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGB", (size, size))
    px = grad.load()
    for y in range(size):
        for x in range(size):
            px[x, y] = _lerp(PRIMARY, PRIMARY_DEEP, (x + y) / (2 * size))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    img.paste(grad, (0, 0), mask)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-size * .35, -size * .35, size * .55, size * .55], fill=(255, 255, 255, 50))
    glow = glow.filter(ImageFilter.GaussianBlur(size * .12))
    glow.putalpha(Image.composite(glow.split()[3], Image.new("L", (size, size), 0), mask))
    return Image.alpha_composite(img, glow)


def mark(size):
    """Teal rounded badge with a magnifying glass and a location pin."""
    big = size * S
    canvas = _badge(big, int(big * .22))
    cx, cy, r, ring = big * .445, big * .445, big * .235, big * .062

    shadow = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    off = big * .02
    sd.ellipse([cx - r - ring / 2 + off, cy - r - ring / 2 + off * 1.6,
                cx + r + ring / 2 + off, cy + r + ring / 2 + off * 1.6], outline=(0, 0, 0, 80), width=int(ring))
    sd.line([(cx + r * .74 + off, cy + r * .74 + off * 1.6), (big * .80 + off, big * .80 + off * 1.6)],
            fill=(0, 0, 0, 80), width=int(ring * 1.25))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(big * .02)))

    lens = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(lens).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 34))
    canvas = Image.alpha_composite(canvas, lens)

    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - r - ring / 2, cy - r - ring / 2, cx + r + ring / 2, cy + r + ring / 2], outline=WHITE, width=int(ring))
    hx0 = cx + (r + ring * .45) * math.cos(math.radians(45))
    hy0 = cy + (r + ring * .45) * math.sin(math.radians(45))
    hx1 = hy1 = big * .80
    hw = ring * 1.25
    d.line([(hx0, hy0), (hx1, hy1)], fill=WHITE, width=int(hw))
    for x, y in ((hx0, hy0), (hx1, hy1)):
        d.ellipse([x - hw / 2, y - hw / 2, x + hw / 2, y + hw / 2], fill=WHITE)

    pr, px, py = r * .40, cx, cy - r * .16
    tip = (cx, cy + r * .62)
    ang = math.asin(pr / math.dist((px, py), tip))
    base = math.atan2(tip[1] - py, tip[0] - px)
    p1 = (px + pr * math.cos(base - (math.pi / 2 - ang)), py + pr * math.sin(base - (math.pi / 2 - ang)))
    p2 = (px + pr * math.cos(base + (math.pi / 2 - ang)), py + pr * math.sin(base + (math.pi / 2 - ang)))
    d.polygon([p1, tip, p2], fill=WHITE)
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=WHITE)
    dr = pr * .46
    d.ellipse([px - dr, py - dr, px + dr, py + dr], fill=ACCENT)
    return canvas.resize((size, size), Image.LANCZOS)


def logo(size=SIZE):
    """Square logo on white: mark on top, "FindIt" and the tagline below."""
    img = Image.new("RGBA", (size, size), WHITE)
    m = mark(int(size * .46))
    img.alpha_composite(m, ((size - m.width) // 2, int(size * .10)))
    d = ImageDraw.Draw(img)
    f1, f2 = _font(True, int(size * .19)), _font(False, int(size * .055))
    find_w, it_w = f1.getlength("Find"), f1.getlength("It")
    x, y = (size - find_w - it_w) // 2, int(size * .60)
    d.text((x, y), "Find", font=f1, fill=TEXT)
    d.text((x + find_w, y), "It", font=f1, fill=PRIMARY)
    tag, spacing = "SMART LOST & FOUND", int(size * .012)
    tx = (size - (sum(f2.getlength(c) for c in tag) + spacing * (len(tag) - 1))) // 2
    for c in tag:
        d.text((tx, int(size * .845)), c, font=f2, fill=MUTED)
        tx += f2.getlength(c) + spacing
    return img


if __name__ == "__main__":
    logo().convert("RGB").save(OUT / "findit-logo.png", quality=95)
    mark(512).save(OUT / "findit-mark.png")
    print("written to", OUT)
