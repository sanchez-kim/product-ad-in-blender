"""Generate the cold brew bottle label: kraft paper, dark brown ink, Montserrat.

Usage: python3 scripts/make_label.py <fonts_dir> <out_dir>
Example: python3 scripts/make_label.py fonts out
Needs: numpy, Pillow. Fonts needed: Montserrat-Black.ttf, Montserrat-ExtraBold.ttf.
Writes label_color.png (sRGB colour) and label_ink.png (ink mask, white = ink).
Label is 13 x 8 cm at 200 px/cm (2600 x 1600). Text stays inside the
central 7 cm so it faces the camera when wrapped round a 7 cm bottle.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PX_PER_CM = 200
W, H = 13 * PX_PER_CM, 8 * PX_PER_CM
SAFE_W = 7 * PX_PER_CM          # text must fit in this centred width
KRAFT = np.array([186, 147, 104], dtype=np.float32)   # sRGB kraft brown
INK = (46, 29, 19)                                     # dark brown ink

fonts_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
BLACK = str(fonts_dir / "Montserrat-Black.ttf")
XBOLD = str(fonts_dir / "Montserrat-ExtraBold.ttf")
rng = np.random.default_rng(18)


def smooth_noise(scale_px, amp):
    """Low-frequency mottling: upsampled random grid, blurred."""
    gw, gh = max(2, W // scale_px), max(2, H // scale_px)
    g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
    g = g.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale_px / 3))
    return (np.asarray(g, dtype=np.float32) / 255.0 - 0.5) * 2 * amp


# ---------- kraft paper ----------
paper = np.ones((H, W, 3), dtype=np.float32) * KRAFT
tone = smooth_noise(220, 9) + smooth_noise(60, 5) + rng.normal(0, 3.0, (H, W))
paper += tone[..., None]
# fibres: short, slightly darker or lighter strokes, mostly horizontal
fib = Image.new("L", (W, H), 128)
fd = ImageDraw.Draw(fib)
for _ in range(9000):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    length = rng.uniform(8, 45)
    ang = rng.normal(0, 0.5)
    v = int(128 + rng.choice([-1, 1]) * rng.uniform(10, 30))
    fd.line([(x, y), (x + length * np.cos(ang), y + length * np.sin(ang))], fill=v, width=int(rng.integers(1, 3)))
fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) - 128
paper += (fib * 0.45)[..., None]
# dark specks of bark/lignin
for _ in range(500):
    x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H))
    r = int(rng.integers(1, 4))
    paper[max(0, y - r):y + r, max(0, x - r):x + r] *= rng.uniform(0.55, 0.8)

# ---------- layout (ink mask) ----------
ink = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(ink)


def tracked_width(text, font, tracking):
    return sum(font.getlength(c) for c in text) + tracking * (len(text) - 1)


def draw_tracked(text, font_path, size, tracking_em, cy):
    font = ImageFont.truetype(font_path, size)
    tr = tracking_em * size
    w = tracked_width(text, font, tr)
    x = (W - w) / 2
    asc, desc = font.getmetrics()
    top = cy - (asc - desc) / 2 - desc * 0.15
    for c in text:
        d.text((x, top), c, font=font, fill=255)
        x += font.getlength(c) + tr
    return w


def fit_size(text, font_path, tracking_em, target_w, start=400):
    size = start
    while size > 10:
        f = ImageFont.truetype(font_path, size)
        if tracked_width(text, f, tracking_em * size) <= target_w:
            return size
        size -= 2
    return size


cx = W / 2
# headline: COLD BREW fills ~90% of the safe width
head_size = fit_size("COLD BREW", BLACK, 0.02, SAFE_W * 0.90)
head_w = draw_tracked("COLD BREW", BLACK, head_size, 0.02, H * 0.47)
# SMALL BATCH above, flanked by short rules
sb_size = int(head_size * 0.30)
sb_w = draw_tracked("SMALL BATCH", XBOLD, sb_size, 0.32, H * 0.25)
rule_y = H * 0.25
gap = sb_size * 0.8
for sgn in (-1, 1):
    x0 = cx + sgn * (sb_w / 2 + gap)
    x1 = cx + sgn * (head_w / 2)
    d.line([(min(x0, x1), rule_y), (max(x0, x1), rule_y)], fill=255, width=6)
# 18 HOUR STEEP under the headline
st_size = int(head_size * 0.27)
draw_tracked("18 HOUR STEEP", XBOLD, st_size, 0.30, H * 0.66)
# thin full-width rule, then 500 ml
d.line([(cx - head_w / 2, H * 0.76), (cx + head_w / 2, H * 0.76)], fill=255, width=4)
draw_tracked("500 ml", XBOLD, int(head_size * 0.24), 0.12, H * 0.85)
# fine border inside the label edge (top and bottom only: the sides wrap round the bottle)
for y in (H * 0.06, H * 0.94):
    d.line([(W * 0.02, y), (W * 0.98, y)], fill=255, width=5)

# ---------- print: ink sits in the paper, slightly uneven ----------
inkf = np.asarray(ink.filter(ImageFilter.GaussianBlur(0.7)), dtype=np.float32) / 255.0
coverage = np.clip(0.88 + smooth_noise(25, 0.10) / 1.0 + rng.normal(0, 0.05, (H, W)), 0.6, 1.0)
a = (inkf * coverage)[..., None]
out = paper * (1 - a) + np.array(INK, dtype=np.float32) * a
# paper fibres show faintly through the ink
out += (fib * 0.12 * inkf)[..., None]

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").save(out_dir / "label_color.png")
Image.fromarray(np.clip(inkf * 255, 0, 255).astype(np.uint8), "L").save(out_dir / "label_ink.png")
print("headline size", head_size, "px; headline width", round(head_w), "of safe", SAFE_W)
print("wrote", out_dir / "label_color.png", "and", out_dir / "label_ink.png", f"({W}x{H})")
