#!/usr/bin/env python3
"""Kraft letterpress label for the cold brew bottle, drawn from nothing.

Writes, next to this file:
  label_color.png   sRGB colour, 40 px per mm (70 x 78 mm)
  label_height.png  16-bit height map, 0.5 = paper level, full range = 100 micrometres
  label_ink.png     8-bit ink coverage (used for a slightly different sheen on the ink)
  label_layout.json where every line sits, in millimetres
  preview.png and crop_*.png for looking at
No photo, no scan: paper, fibres, specks and ink are all computed here.

Any value in P can be changed for a trial run:  python3 make_label.py wander=0.6 fibre_light=0.05
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
MONT_BLACK = "Montserrat-Black.ttf"
MONT_XBOLD = "Montserrat-ExtraBold.ttf"
CORM_ITALIC = "CormorantGaramond-Italic.ttf"

PPM = 40                                  # pixels per millimetre
W_MM, H_MM = 70.0, 78.0
W, H = int(round(W_MM * PPM)), int(round(H_MM * PPM))
CORNER_MM = 2.0                           # die-cut corner radius
KEY_INSET_MM, KEY_W_MM, KEY_R_MM = 2.6, 0.28, 1.1
HEIGHT_RANGE_UM = 100.0                   # the 16-bit height map spans -50 .. +50 micrometres
RS = Image.Resampling

P = dict(
    seed=20261201,
    paper_r=182, paper_g=142, paper_b=98,          # kraft
    ink_r=38, ink_g=23, ink_b=14,                  # dark brown
    tone_far=0.022, tone_cloud=0.017, tone_mid=0.015, tone_fine=0.024, tone_grain=0.018,
    streak=0.013, streak_wide=0.018,               # faint streaks along the paper's grain (around the bottle)
    n_light=14000, n_dark=9000, n_reject=1100,     # fibres
    len_light=0.70, len_dark=0.62, len_reject=0.85,
    fibre_light=0.060, fibre_dark=0.12, fibre_reject=0.065,
    n_speck=46, n_dot=420, n_pale=34,
    wander=1.0, wander_slow=0.30, wander_mid=0.26, wander_fine=0.24,     # how far the printed edge strays, pixels
    soft=1.35, gain=1.27,                          # ink edge softness (px) and ink spread
    dens=0.925, rim=0.11, reject=0.42, pinhole=0.50, starve=0.09,
    press_um=27.0, lip_um=26.0,
)
for arg in sys.argv[1:]:
    k, v = arg.split("=")
    P[k] = float(v)
rng = np.random.default_rng(int(P["seed"]))
random.seed(int(P["seed"]))
PAPER = np.array([P["paper_r"], P["paper_g"], P["paper_b"]], np.float32) / 255.0
INK = np.array([P["ink_r"], P["ink_g"], P["ink_b"]], np.float32) / 255.0


# ----------------------------------------------------------------- helpers
def gauss(a, sigma):
    if sigma <= 0:
        return a.copy()
    r = int(math.ceil(3 * sigma))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-x * x / (2 * sigma * sigma))
    k /= k.sum()
    p = np.pad(a, ((0, 0), (r, r)), mode="edge")
    out = np.zeros_like(a)
    for i in range(2 * r + 1):
        out += k[i] * p[:, i:i + a.shape[1]]
    p = np.pad(out, ((r, r), (0, 0)), mode="edge")
    out2 = np.zeros_like(a)
    for i in range(2 * r + 1):
        out2 += k[i] * p[i:i + a.shape[0], :]
    return out2


def smooth_noise_xy(sx, sy):
    """Noise with features about sx by sy pixels, zero mean, unit spread."""
    h = int(math.ceil(H / sy)) + 4
    w = int(math.ceil(W / sx)) + 4
    small = rng.standard_normal((h, w)).astype(np.float32)
    big = Image.fromarray(small).resize((int(w * sx), int(h * sy)), RS.BICUBIC)
    a = np.asarray(big, dtype=np.float32)
    oy = int(rng.integers(0, a.shape[0] - H + 1))
    ox = int(rng.integers(0, a.shape[1] - W + 1))
    a = a[oy:oy + H, ox:ox + W]
    return (a - a.mean()) / (a.std() + 1e-9)


def smooth_noise(scale_px):
    if scale_px < 2.0:
        a = gauss(rng.standard_normal((H, W)).astype(np.float32), scale_px * 0.6)
        return (a - a.mean()) / (a.std() + 1e-9)
    return smooth_noise_xy(scale_px, scale_px)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
XM = (XX + 0.5) / PPM - W_MM / 2.0        # millimetres from the centre
YM = (YY + 0.5) / PPM - H_MM / 2.0


def sdf_rrect(a, b, r):
    """Signed distance in mm to a rounded rectangle with half sizes a, b (negative inside)."""
    qx = np.abs(XM) - (a - r)
    qy = np.abs(YM) - (b - r)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r


def warp(a, dx, dy):
    x = np.clip(XX + dx, 0, W - 1.001)
    y = np.clip(YY + dy, 0, H - 1.001)
    x0 = x.astype(np.int32)
    y0 = y.astype(np.int32)
    fx = x - x0
    fy = y - y0
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
            + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)


def load_font(name, px, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), px)
    if wght is not None:
        f.set_variation_by_axes([wght])
    return f


def cap_ratio(name, wght=None):
    return -load_font(name, 1000, wght).getbbox("H", anchor="ls")[1] / 1000.0


def x_ratio(name, wght=None):
    return -load_font(name, 1000, wght).getbbox("x", anchor="ls")[1] / 1000.0


def advance(f, s, track):
    return f.getlength(s) + track * (len(s) - 1)


def draw_line(d, f, s, cx, base, track):
    total = advance(f, s, track)
    x0 = cx - total / 2.0
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        x = x0 + (f.getlength(s[:i + 1]) - f.getlength(ch)) + track * i
        d.text((x, base), ch, font=f, fill=255, anchor="ls")
    return x0, x0 + total


# ----------------------------------------------------------------- layout (millimetres, y down from the top edge)
LINES = [
    dict(key="small", text="SMALL BATCH", file=MONT_XBOLD, wght=None, cap=2.9, track=0.26),
    dict(key="cold", text="COLD", file=MONT_BLACK, wght=None, cap=11.5, track=0.012),
    dict(key="brew", text="BREW", file=MONT_BLACK, wght=None, cap=11.5, track=0.012),
    dict(key="steep", text="18 HOUR STEEP", file=MONT_XBOLD, wght=None, cap=3.0, track=0.20),
    dict(key="ml", text="500 ml", file=MONT_XBOLD, wght=None, cap=2.7, track=0.07),
    dict(key="italic", text="slow steeped, never heated", file=CORM_ITALIC, wght=400, cap=2.15, track=0.012),
    dict(key="tiny", text="COFFEE, WATER AND TIME", file=MONT_XBOLD, wght=None, cap=1.0, track=0.30),
]
GAPS = [4.6, 3.4, 4.8, 3.3, 4.7, 2.3]      # previous baseline to next cap top
RULE_W_MM = 0.24


def build_ink_art():
    for ln in LINES:
        ratio = cap_ratio(ln["file"], ln["wght"])
        ln["px"] = ln["cap"] * PPM / ratio
        ln["font"] = load_font(ln["file"], ln["px"], ln["wght"])
        ln["track_px"] = ln["track"] * ln["px"]
        ln["width_mm"] = advance(ln["font"], ln["text"], ln["track_px"]) / PPM
    cold = next(l for l in LINES if l["key"] == "cold")
    brew = next(l for l in LINES if l["key"] == "brew")
    block = max(cold["width_mm"], brew["width_mm"])
    for ln in (cold, brew):                      # both words to the same measure
        n = len(ln["text"]) - 1
        ln["track_px"] += (block - ln["width_mm"]) * PPM / n
        ln["width_mm"] = block
    inner = H_MM - 2 * (KEY_INSET_MM + KEY_W_MM)
    total = sum(l["cap"] for l in LINES) + sum(GAPS)
    y = KEY_INSET_MM + KEY_W_MM + (inner - total) / 2.0 - 0.3      # a touch above centre: the descenders hang below
    for i, ln in enumerate(LINES):
        ln["cap_top"] = y
        ln["base"] = y + ln["cap"]
        y = ln["base"] + (GAPS[i] if i < len(GAPS) else 0.0)
    art = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(art)
    cx = W / 2.0
    for ln in LINES:
        x0, x1 = draw_line(d, ln["font"], ln["text"], cx, ln["base"] * PPM, ln["track_px"])
        ln["x0"], ln["x1"] = x0 / PPM, x1 / PPM
    a = np.asarray(art, np.float32) / 255.0
    # rules: one above COLD, one below BREW, short dashes beside 500 ml
    small = next(l for l in LINES if l["key"] == "small")
    steep = next(l for l in LINES if l["key"] == "steep")
    ml = next(l for l in LINES if l["key"] == "ml")
    rules = []
    rules.append((cold["x0"], cold["x1"], 0.5 * (small["base"] + cold["cap_top"]), RULE_W_MM))
    rules.append((brew["x0"], brew["x1"], 0.5 * (brew["base"] + steep["cap_top"]), RULE_W_MM))
    ymid = ml["cap_top"] + ml["cap"] * 0.5
    rules.append((ml["x0"] - 2.4 - 7.0, ml["x0"] - 2.4, ymid, 0.2))
    rules.append((ml["x1"] + 2.4, ml["x1"] + 2.4 + 7.0, ymid, 0.2))
    for rx0, rx1, ry, rw in rules:
        ax = np.clip(np.minimum((XX + 0.5) / PPM - rx0, rx1 - (XX + 0.5) / PPM) * PPM + 0.5, 0, 1)
        ay = np.clip((rw / 2.0 - np.abs((YY + 0.5) / PPM - ry)) * PPM + 0.5, 0, 1)
        a = np.maximum(a, ax * ay)
    # keyline
    c = KEY_INSET_MM + KEY_W_MM / 2.0
    s = sdf_rrect(W_MM / 2 - c, H_MM / 2 - c, KEY_R_MM)
    a = np.maximum(a, np.clip((KEY_W_MM / 2.0 - np.abs(s)) * PPM + 0.5, 0, 1))
    return a, rules


# ----------------------------------------------------------------- paper
def fibre_layer(n, median_mm, widths, lo, hi):
    """n fibres drawn at twice the size, then reduced: thin curved strokes."""
    s = 2
    im = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    for _ in range(int(n)):
        length = min(5.0, random.lognormvariate(math.log(median_mm), 0.55)) * PPM * s
        x = random.uniform(-0.03, 1.03) * W * s
        y = random.uniform(-0.03, 1.03) * H * s
        ang = random.gauss(0.0, 0.4) if random.random() < 0.35 else random.uniform(0, math.pi)
        bend = random.gauss(0, 0.2) * length
        dx, dy = math.cos(ang), math.sin(ang)
        p0 = (x - dx * length / 2, y - dy * length / 2)
        p2 = (x + dx * length / 2, y + dy * length / 2)
        p1 = (x - dy * bend, y + dx * bend)
        nseg = max(3, int(length / (5 * s)))
        pts = []
        for k in range(nseg + 1):
            t = k / nseg
            pts.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]))
        d.line(pts, fill=random.randint(lo, hi), width=random.choice(widths), joint="curve")
    im = im.resize((W, H), RS.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def speck_layer(n, median_mm, dots):
    s = 2
    im = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    for _ in range(int(n)):
        length = min(1.1, random.lognormvariate(math.log(median_mm), 0.5)) * PPM * s
        wid = length * random.uniform(0.2, 0.6)
        x = random.uniform(0, W * s)
        y = random.uniform(0, H * s)
        ang = random.uniform(0, math.pi)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for k in range(12):
            t = 2 * math.pi * k / 12
            r = random.uniform(0.7, 1.25)
            ex, ey = 0.5 * length * math.cos(t) * r, 0.5 * wid * math.sin(t) * r
            pts.append((x + ex * ca - ey * sa, y + ex * sa + ey * ca))
        d.polygon(pts, fill=random.randint(130, 255))
    for _ in range(int(dots)):
        x = random.uniform(0, W * s)
        y = random.uniform(0, H * s)
        r = random.uniform(1.0, 2.6)
        d.ellipse((x - r, y - r, x + r, y + r), fill=random.randint(90, 220))
    im = im.resize((W, H), RS.LANCZOS)
    return gauss(np.asarray(im, np.float32) / 255.0, 0.6)


def main():
    art, rules = build_ink_art()

    # ---- paper: an even tone with faint grain streaks, fine mottling, grain, fibres, specks
    n_far = smooth_noise(420)
    n_cloud = smooth_noise(130)
    n_mid = smooth_noise(42)
    n_fine = smooth_noise(11)
    grain = smooth_noise(1.4)
    streak = smooth_noise_xy(260, 7)
    streak_wide = smooth_noise_xy(900, 34)
    tone = (1.0 + P["tone_far"] * n_far + P["tone_cloud"] * n_cloud + P["tone_mid"] * n_mid
            + P["tone_fine"] * n_fine + P["tone_grain"] * grain + P["streak"] * streak + P["streak_wide"] * streak_wide)
    hue = smooth_noise(260)
    f_light = fibre_layer(P["n_light"], P["len_light"], [1, 2, 2, 2, 3, 4], 50, 230)
    f_dark = fibre_layer(P["n_dark"], P["len_dark"], [1, 2, 2, 3], 50, 230)
    f_reject = fibre_layer(P["n_reject"], P["len_reject"], [2, 2, 3, 3, 4], 120, 255)   # fibres that stand proud and take no ink
    specks = speck_layer(P["n_speck"], 0.30, P["n_dot"])
    pale = speck_layer(P["n_pale"], 0.26, 0)

    paper = np.empty((H, W, 3), np.float32)
    for c in range(3):
        paper[..., c] = PAPER[c] * tone
    paper[..., 0] *= 1.0 + 0.012 * hue
    paper[..., 2] *= 1.0 - 0.022 * hue
    light_tint = np.array([1.00, 0.95, 0.84], np.float32)
    for c in range(3):
        paper[..., c] += P["fibre_light"] * light_tint[c] * f_light + P["fibre_reject"] * light_tint[c] * f_reject
        paper[..., c] *= 1.0 - P["fibre_dark"] * f_dark
        paper[..., c] += 0.10 * pale * light_tint[c]
    speck_col = np.array([0.20, 0.125, 0.075], np.float32)
    sa = np.clip(specks * 0.9, 0, 1)
    for c in range(3):
        paper[..., c] = paper[..., c] * (1 - sa) + speck_col[c] * sa
    # the cut edge: fibres torn by the die read a little paler for a fraction of a millimetre
    edge = sdf_rrect(W_MM / 2, H_MM / 2, CORNER_MM)
    fray = np.clip(1.0 + edge / 0.16, 0, 1) * (0.6 + 0.4 * np.clip(smooth_noise(3), -1, 1))
    for c in range(3):
        paper[..., c] *= 1.0 + 0.07 * fray

    # ---- ink, like letterpress: the plate's edges wander a little, the ink squashes out, fibres reject it
    wd = P["wander"]
    dxw = wd * (P["wander_slow"] * smooth_noise(24) + P["wander_mid"] * smooth_noise(9) + P["wander_fine"] * smooth_noise(3.4))
    dyw = wd * (P["wander_slow"] * smooth_noise(24) + P["wander_mid"] * smooth_noise(9) + P["wander_fine"] * smooth_noise(3.4))
    plate = warp(art, dxw, dyw)
    soft = gauss(plate, P["soft"])
    cover = smoothstep(0.30, 0.90, soft * P["gain"] + 0.035 * smooth_noise(1.6))
    rim = np.clip(cover - gauss(cover, 2.6), 0, 1)
    rim = rim / (rim.max() + 1e-6)
    density = P["dens"] + 0.050 * smooth_noise(150) + 0.030 * smooth_noise(16) + 0.022 * smooth_noise(3.0)
    density += P["rim"] * rim                                         # the darker halo of squashed ink
    salt = smooth_noise(1.3)
    pinhole = smoothstep(2.45, 3.0, salt)                             # tiny spots the ink never reached
    thin = smoothstep(1.2, 2.4, smooth_noise(5.0))                    # slightly starved patches
    reject = np.clip(f_reject * 1.2 + f_light * 0.30, 0, 1)
    density *= (1.0 - P["reject"] * reject) * (1.0 - P["pinhole"] * pinhole) * (1.0 - P["starve"] * thin)
    ink = np.clip(cover * density, 0, 1)

    lum = paper.mean(axis=2) / PAPER.mean()
    out = np.empty_like(paper)
    for c in range(3):
        out[..., c] = paper[..., c] * (1 - ink) + INK[c] * (0.86 + 0.14 * lum) * ink
    out = np.clip(out, 0, 1)

    # ---- height in micrometres: fibres up, ink pressed in with a small raised lip
    press = gauss(cover, 1.6)
    h = 3.5 * n_mid + 3.0 * n_fine + 1.8 * grain + 2.0 * streak
    h += (13.0 * f_light + 18.0 * f_reject + 7.0 * f_dark) * (1.0 - 0.55 * press)
    h += 11.0 * np.clip(specks, 0, 1) + 6.0 * pale
    h -= P["press_um"] * press
    lip = np.clip(gauss(cover, 3.2) - press, 0, 1)
    h += P["lip_um"] * lip
    h16 = np.clip(0.5 + h / HEIGHT_RANGE_UM, 0, 1)

    Image.fromarray((out * 255.0 + 0.5).astype(np.uint8)).save(os.path.join(HERE, "label_color.png"))
    Image.fromarray((h16 * 65535.0 + 0.5).astype(np.uint16)).save(os.path.join(HERE, "label_height.png"))
    Image.fromarray((ink * 255.0 + 0.5).astype(np.uint8)).save(os.path.join(HERE, "label_ink.png"))

    # ---- things to look at
    rgb8 = (out * 255.0 + 0.5).astype(np.uint8)
    Image.fromarray(rgb8).resize((W // 4, H // 4), RS.LANCZOS).save(os.path.join(HERE, "preview.png"))

    def crop(name, cx_mm, cy_mm, w_mm, h_mm, src=rgb8):
        x0 = int((cx_mm - w_mm / 2) * PPM)
        y0 = int((cy_mm - h_mm / 2) * PPM)
        Image.fromarray(src[y0:y0 + int(h_mm * PPM), x0:x0 + int(w_mm * PPM)]).save(os.path.join(HERE, name))

    L = {l["key"]: l for l in LINES}
    crop("crop_big.png", L["cold"]["x0"] + 9.0, L["cold"]["cap_top"] + 6.0, 22, 16)
    crop("crop_small.png", 35.0, 0.5 * (L["ml"]["cap_top"] + L["tiny"]["base"]), 26, 14)
    crop("crop_corner.png", 6.0, 6.0, 12, 12)
    hv = np.clip((h + 45.0) / 80.0, 0, 1)
    h8 = np.repeat((hv * 255.0 + 0.5).astype(np.uint8)[..., None], 3, axis=2)
    crop("crop_height.png", L["cold"]["x0"] + 9.0, L["cold"]["cap_top"] + 6.0, 22, 16, h8)

    # ---- measurements
    print("image %d x %d px = %.0f x %.0f mm at %d px/mm" % (W, H, W_MM, H_MM, PPM))
    layout = {"ppm": PPM, "w_mm": W_MM, "h_mm": H_MM, "corner_mm": CORNER_MM, "lines": []}
    for ln in LINES:
        up = 0.25 if ln["key"] == "italic" else 0.06               # the italic's ascenders rise above its capitals
        y0 = int((ln["cap_top"] - up * ln["cap"]) * PPM)
        y1 = int((ln["base"] + 0.02 * ln["cap"]) * PPM)
        band = cover[y0:y1, :] > 0.5
        rows = np.where(band[:, int(ln["x0"] * PPM):int(ln["x1"] * PPM) + 1].any(axis=1))[0]
        cols = np.where(band.any(axis=0))[0]
        cols = cols[(cols > ln["x0"] * PPM - 20) & (cols < ln["x1"] * PPM + 20)]
        meas_top = (y0 + rows.min()) / PPM
        if ln["wght"] is None:
            font_name = "%s %s" % ImageFont.truetype(os.path.join(FONTS, ln["file"]), 10).getname()
        else:
            font_name = "Cormorant Garamond Italic"
        print("  %-27s %-26s cap height %5.2f mm (ink top to baseline %5.2f) | width %5.1f mm = %5.1f deg of the bottle | cap top %5.2f, baseline %5.2f mm from the top edge, x %5.2f..%5.2f"
              % (ln["text"], font_name, ln["cap"], ln["base"] - meas_top, (cols.max() - cols.min() + 1) / PPM,
                 math.degrees((cols.max() - cols.min() + 1) / PPM / 35.0), ln["cap_top"], ln["base"], cols.min() / PPM, (cols.max() + 1) / PPM))
        layout["lines"].append({"key": ln["key"], "text": ln["text"], "cap_mm": ln["cap"], "cap_top_mm": ln["cap_top"],
                                "base_mm": ln["base"], "x0_mm": cols.min() / PPM, "x1_mm": (cols.max() + 1) / PPM})
    it = L["italic"]
    print("  italic x-height %.2f mm | keyline %.2f mm wide, %.1f mm in from the edge | rules %.2f mm"
          % (it["cap"] * x_ratio(CORM_ITALIC, 400) / cap_ratio(CORM_ITALIC, 400), KEY_W_MM, KEY_INSET_MM, RULE_W_MM))
    # ink edge: left side of the L of COLD, a straight vertical stem
    cold = L["cold"]
    f = cold["font"]
    s = cold["text"]
    ya = int((cold["cap_top"] + 0.25 * cold["cap"]) * PPM)
    yb = int((cold["cap_top"] + 0.60 * cold["cap"]) * PPM)
    total = advance(f, s, cold["track_px"])
    x_l = W / 2.0 - total / 2.0 + (f.getlength(s[:3]) - f.getlength("L")) + cold["track_px"] * 2
    xs = int(x_l) - 10
    row_clean = art[ya, xs:xs + 120]
    e0 = xs + int(np.argmax(row_clean > 0.5))
    widths, pos = [], []
    for y in range(ya, yb):
        seg = ink[y, e0 - 12:e0 + 14]
        top = np.median(ink[y, e0 + 14:e0 + 40])
        if top < 0.3:
            continue
        v = {}
        for k in range(len(seg) - 1):
            for frac in (0.1, 0.5, 0.9):
                thr = frac * top
                if frac not in v and seg[k] < thr <= seg[k + 1]:
                    v[frac] = k + (thr - seg[k]) / (seg[k + 1] - seg[k] + 1e-9)
        if len(v) == 3:
            widths.append(v[0.9] - v[0.1])
            pos.append(v[0.5])
    um = 1000.0 / PPM
    print("ink edge (left side of the L, %d rows): 10-90%% rise over %.0f um on average (%.1f px); the edge wanders by %.0f um (std), %.0f um peak to peak"
          % (len(widths), np.mean(widths) * um, np.mean(widths), np.std(pos) * um, (max(pos) - min(pos)) * um))
    deep = gauss(art, 4.0) > 0.985
    dv = ink[deep]
    print("ink density inside solid letters: mean %.2f, spread (std) %.3f, 1st..99th percentile %.2f..%.2f, share below 0.70: %.1f%%"
          % (dv.mean(), dv.std(), np.percentile(dv, 1), np.percentile(dv, 99), 100.0 * (dv < 0.70).mean()))
    bare = gauss(art, 6.0) < 0.002
    pl = paper.mean(axis=2)
    blocks = pl[:H // 80 * 80, :W // 80 * 80].reshape(H // 80, 80, W // 80, 80).mean(axis=(1, 3))
    print("paper: %d pale fibres, %d dark fibres, %d ink-rejecting fibres, %d dark specks, %d fine dots, %d pale flecks | brightness %.3f, pixel spread %.3f, 2 mm block spread %.3f (mottling)"
          % (P["n_light"], P["n_dark"], P["n_reject"], P["n_speck"], P["n_dot"], P["n_pale"], pl[bare].mean(), pl[bare].std(), blocks.std()))
    print("paper colour (sRGB 0-255) mean %s | ink in solids %s"
          % (tuple(int(v) for v in (out[bare].mean(axis=0) * 255)), tuple(int(v) for v in (out[deep].mean(axis=0) * 255))))
    print("height: bare paper %.1f um mean, fibres up to +%.0f um; solid ink %.1f um mean -> pressed in %.1f um; range written %.0f..%.0f um"
          % (h[bare].mean(), np.percentile(h[bare], 99.9), h[deep].mean(), h[bare].mean() - h[deep].mean(), h.min(), h.max()))
    layout["rules"] = [{"x0_mm": r[0], "x1_mm": r[1], "y_mm": r[2], "w_mm": r[3]} for r in rules]
    with open(os.path.join(HERE, "label_layout.json"), "w") as fh:
        json.dump(layout, fh, indent=1)


if __name__ == "__main__":
    main()
