"""Draws the FindIt logo with Pillow (supersampled for smooth edges) and writes an SVG twin."""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

PRIMARY = (15, 118, 110)        # #0F766E
PRIMARY_DARK = (11, 94, 88)     # #0B5E58
PRIMARY_DEEP = (7, 68, 64)
ACCENT = (245, 158, 11)         # amber dot
WHITE = (255, 255, 255)
TEXT = (22, 32, 42)             # #16202A
MUTED = (102, 114, 127)

S = 4                            # supersample factor
SIZE = 1024


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient_square(size, radius):
    """Rounded square with a diagonal teal gradient."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGB", (size, size))
    px = grad.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * size)
            px[x, y] = lerp(PRIMARY, PRIMARY_DEEP, t)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    img.paste(grad, (0, 0), mask)
    # soft highlight in the top-left corner
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-size * 0.35, -size * 0.35, size * 0.55, size * 0.55], fill=(255, 255, 255, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.12))
    glow.putalpha(Image.composite(glow.split()[3], Image.new("L", (size, size), 0), mask))
    img = Image.alpha_composite(img, glow)
    return img


def draw_mark(size, background=True):
    big = size * S
    canvas = gradient_square(big, int(big * 0.22)) if background else Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    fg = WHITE if background else PRIMARY

    # Magnifying glass geometry (in fractions of the canvas)
    cx, cy = big * 0.445, big * 0.445
    r = big * 0.235
    ring = big * 0.062

    # drop shadow under the glass
    shadow = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    off = big * 0.018
    sd.ellipse([cx - r - ring / 2 + off, cy - r - ring / 2 + off * 1.6,
                cx + r + ring / 2 + off, cy + r + ring / 2 + off * 1.6],
               outline=(0, 0, 0, 70), width=int(ring))
    shadow = shadow.filter(ImageFilter.GaussianBlur(big * 0.02))
    if background:
        canvas = Image.alpha_composite(canvas, shadow)
        d = ImageDraw.Draw(canvas)

    # lens: subtle translucent fill, blended on its own layer
    if background:
        lens = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        ImageDraw.Draw(lens).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 34))
        canvas = Image.alpha_composite(canvas, lens)
        d = ImageDraw.Draw(canvas)
    # ring
    d.ellipse([cx - r - ring / 2, cy - r - ring / 2, cx + r + ring / 2, cy + r + ring / 2],
              outline=fg, width=int(ring))

    # handle: thick rounded line at 45 degrees
    hx0 = cx + (r + ring * 0.45) * math.cos(math.radians(45))
    hy0 = cy + (r + ring * 0.45) * math.sin(math.radians(45))
    hx1, hy1 = big * 0.80, big * 0.80
    hw = ring * 1.25
    d.line([(hx0, hy0), (hx1, hy1)], fill=fg, width=int(hw))
    d.ellipse([hx1 - hw / 2, hy1 - hw / 2, hx1 + hw / 2, hy1 + hw / 2], fill=fg)
    d.ellipse([hx0 - hw / 2, hy0 - hw / 2, hx0 + hw / 2, hy0 + hw / 2], fill=fg)

    # location pin inside the lens
    pr = r * 0.40                      # pin head radius
    px, py = cx, cy - r * 0.16         # pin head centre
    tip = (cx, cy + r * 0.62)
    # teardrop = circle + triangle to tip
    ang = math.asin(pr / math.dist((px, py), tip))
    base = math.atan2(tip[1] - py, tip[0] - px)
    left = (px + pr * math.cos(base + math.pi / 2 - ang + math.pi / 2 - math.pi / 2),
            py + pr * math.sin(base + math.pi / 2 - ang + math.pi / 2 - math.pi / 2))
    a1 = base - (math.pi / 2 - ang)
    a2 = base + (math.pi / 2 - ang)
    p1 = (px + pr * math.cos(a1), py + pr * math.sin(a1))
    p2 = (px + pr * math.cos(a2), py + pr * math.sin(a2))
    d.polygon([p1, tip, p2], fill=fg)
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=fg)
    # amber dot in the pin
    dr = pr * 0.46
    d.ellipse([px - dr, py - dr, px + dr, py + dr], fill=ACCENT)

    return canvas.resize((size, size), Image.LANCZOS)


def font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def wordmark(height=400):
    mark = draw_mark(height)
    f1 = font(int(height * 0.46))
    f2 = font(int(height * 0.14), bold=False)
    name_w = f1.getlength("FindIt")
    tag = "Smart Lost & Found"
    tag_w = f2.getlength(tag)
    gap = int(height * 0.14)
    w = height + gap + int(max(name_w, tag_w)) + int(height * 0.1)
    img = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    img.paste(mark, (0, 0), mark)
    d = ImageDraw.Draw(img)
    x = height + gap
    d.text((x, height * 0.20), "Find", font=f1, fill=TEXT)
    d.text((x + f1.getlength("Find"), height * 0.20), "It", font=f1, fill=PRIMARY)
    d.text((x, height * 0.70), tag, font=f2, fill=MUTED)
    return img


for px in (1024, 512, 256, 192, 128, 64, 32):
    draw_mark(px).save(OUT / f"findit-logo-{px}.png")
draw_mark(1024, background=False).save(OUT / "findit-mark-teal.png")
wm = wordmark(400)
wm.save(OUT / "findit-wordmark.png")
white_bg = Image.new("RGBA", wm.size, (255, 255, 255, 255))
white_bg.alpha_composite(wm)
white_bg.convert("RGB").save(OUT / "findit-wordmark-white.png")

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0F766E"/>
      <stop offset="1" stop-color="#074440"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.1" cy="0.1" r="0.6">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="160%">
      <feDropShadow dx="0" dy="18" stdDeviation="20" flood-color="#000" flood-opacity="0.28"/>
    </filter>
  </defs>
  <rect width="1024" height="1024" rx="225" fill="url(#bg)"/>
  <rect width="1024" height="1024" rx="225" fill="url(#glow)"/>
  <g filter="url(#shadow)" fill="none" stroke="#ffffff" stroke-width="63" stroke-linecap="round">
    <circle cx="456" cy="456" r="241" fill="rgba(255,255,255,0.11)"/>
    <line x1="648" y1="648" x2="819" y2="819" stroke-width="79"/>
  </g>
  <g fill="#ffffff">
    <circle cx="456" cy="417" r="96"/>
    <path d="M 373 465 L 456 605 L 539 465 Z"/>
  </g>
  <circle cx="456" cy="417" r="44" fill="#F59E0B"/>
</svg>
"""
(OUT / "findit-logo.svg").write_text(SVG, encoding="utf-8")
print("written to", OUT)
