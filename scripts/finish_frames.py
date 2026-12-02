#!/usr/bin/env python3
"""Film finish for rendered frames: natural vignette, gentle contrast curve, fine grain.

  python3 finish_frames.py IN.png OUT.png            one frame
  python3 finish_frames.py IN_FOLDER OUT_FOLDER      every .png in the folder, same file names

Options (defaults in brackets):
  --stops 0.3333    how far the corners fall off, in stops [a third of a stop]
  --contrast 0.10   strength of the S-curve: slope 1 + c at mid grey, 1 - c at black and white [0.10]
  --grain 2.0       grain in levels of 255 (standard deviation) in the mid tones [2.0]
  --seed 1977       base seed; every frame adds its own frame number, so no two frames share a grain pattern

The input is what the renderer's compositor wrote (display-referred sRGB, 8 or 16 bit PNG).
The frame number is the last run of digits in the file name; without digits the position in the folder is used.
"""
import math
import os
import re
import struct
import sys
import zlib

import numpy as np
from PIL import Image


# ----------------------------------------------------------------- reading PNG at full depth
def read_png(path):
    """Return float32 RGB in 0..1. Pillow drops 16-bit colour to 8 bits, so 16-bit files are decoded here."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG: " + path)
    pos = 8
    idat = []
    head = None
    while pos < len(data):
        n, tag = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + n]
        if tag == b"IHDR":
            head = struct.unpack(">IIBBBBB", chunk)
        elif tag == b"IDAT":
            idat.append(chunk)
        pos += 12 + n
    w, h, depth, ctype, _, _, interlace = head
    if depth == 8 or interlace or ctype not in (2, 6):
        im = Image.open(path).convert("RGB")
        return np.asarray(im, dtype=np.float32) / 255.0
    channels = 3 if ctype == 2 else 4
    bpp = channels * 2
    raw = np.frombuffer(zlib.decompress(b"".join(idat)), dtype=np.uint8).reshape(h, 1 + w * bpp)
    ftype = raw[:, 0].astype(np.int16)
    filt = raw[:, 1:].reshape(h, w, bpp).astype(np.int16)
    rec = np.zeros((h + 1, w + 1, bpp), dtype=np.int16)        # one empty row above and one empty column to the left
    rows_all = np.arange(h)
    for d in range(w + h - 1):                                 # every pixel needs its left, upper and upper-left neighbour:
        y = rows_all[max(0, d - w + 1):min(h - 1, d) + 1]      # walk the image along its diagonals, a whole diagonal at once
        x = d - y
        a = rec[y + 1, x]
        b = rec[y, x + 1]
        c = rec[y, x]
        ft = ftype[y][:, None]
        p = a + b - c
        pa = np.abs(p - a)
        pb = np.abs(p - b)
        pc = np.abs(p - c)
        paeth = np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))
        pred = np.where(ft == 1, a, np.where(ft == 2, b, np.where(ft == 3, (a + b) >> 1, np.where(ft == 4, paeth, 0))))
        rec[y + 1, x + 1] = (filt[y, x] + pred) & 255
    px = rec[1:, 1:].astype(np.uint16)
    val = (px[..., 0::2] << 8) | px[..., 1::2]
    return val[..., :3].astype(np.float32) / 65535.0


# ----------------------------------------------------------------- the three steps
def srgb_to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(v):
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 0.0) ** (1 / 2.4) - 0.055)


def vignette_map(h, w, stops):
    """Cosine-fourth falloff, scaled so the extreme corner is `stops` below the centre."""
    cos_c = 2.0 ** (-stops / 4.0)
    tan_c = math.sqrt(1.0 / (cos_c * cos_c) - 1.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    r2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (cx * cx + cy * cy)
    return (1.0 / (1.0 + r2 * tan_c * tan_c) ** 2).astype(np.float32)


def s_curve(v, c):
    return v - (c / (2.0 * math.pi)) * np.sin(2.0 * math.pi * v)


def soft_noise(rng, h, w):
    """Unit-variance noise with a hint of clumping (each grain a little wider than one pixel)."""
    n = rng.standard_normal((h + 2, w + 2)).astype(np.float32)
    k = np.array([0.16, 0.68, 0.16], np.float32)
    n = k[0] * n[:, :-2] + k[1] * n[:, 1:-1] + k[2] * n[:, 2:]
    n = k[0] * n[:-2, :] + k[1] * n[1:-1, :] + k[2] * n[2:, :]
    return n / n.std()


def grain_weight(luma):
    """1 in the mid tones, falling to nothing at black and at white."""
    return np.clip(4.0 * luma * (1.0 - luma), 0.0, 1.0) ** 0.7


def finish(img, frame, stops, contrast, grain, seed):
    h, w, _ = img.shape
    vig = vignette_map(h, w, stops)
    out = linear_to_srgb(srgb_to_linear(img) * vig[..., None])          # light falls off in linear light, as in a lens
    out = np.clip(s_curve(out, contrast), 0.0, 1.0)
    clean = out.copy()
    rng = np.random.default_rng([int(seed), int(frame)])
    luma = 0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2]
    amp = (grain / 255.0) * grain_weight(luma)
    shared = soft_noise(rng, h, w)
    for ch in range(3):                                                 # mostly one pattern for all three layers, a little of its own in each
        own = soft_noise(rng, h, w)
        out[..., ch] += amp * (math.sqrt(0.75) * shared + math.sqrt(0.25) * own)
    out8 = np.clip(np.rint(out * 255.0), 0, 255).astype(np.uint8)
    return out8, clean, vig, luma


def report(name, src, out8, clean, vig, luma):
    h, w = luma.shape
    diff = out8.astype(np.float32) - clean * 255.0
    g = diff.mean(axis=2) * 0 + (0.2126 * diff[..., 0] + 0.7152 * diff[..., 1] + 0.0722 * diff[..., 2])
    per_ch = diff.std(axis=(0, 1))

    def band(lo, hi):
        m = (luma >= lo) & (luma < hi)
        return (diff[m].std() if m.sum() > 50 else float("nan")), 100.0 * m.mean()

    mid, pm = band(0.40, 0.60)
    sh, ps = band(0.0, 0.12)
    hl, ph = band(0.88, 1.01)
    corner = math.log2(float(vig[0, 0]))
    edge_lr = math.log2(float(vig[h // 2, 0]))
    edge_tb = math.log2(float(vig[0, w // 2]))
    l_in = 0.2126 * src[..., 0] + 0.7152 * src[..., 1] + 0.0722 * src[..., 2]
    q_in = np.percentile(l_in, [1, 50, 99])
    q_out = np.percentile(luma, [1, 50, 99])
    top = out8.max(axis=2)
    print("%s: %d x %d" % (name, w, h))
    print("  vignette: corners %.2f stops, left/right edge %.2f, top/bottom edge %.2f, centre 0.00" % (corner, edge_lr, edge_tb))
    print("  tone (luma 1%% / 50%% / 99%%): in %.3f / %.3f / %.3f -> out %.3f / %.3f / %.3f" % (q_in[0], q_in[1], q_in[2], q_out[0], q_out[1], q_out[2]))
    print("  grain, levels of 255 (std per channel): mid tones %.2f (%.0f%% of the frame), shadows %.2f (%.0f%%), highlights %.2f (%.0f%%) | luma grain overall %.2f | per channel overall %.2f %.2f %.2f"
          % (mid, pm, sh, ps, hl, ph, g.std(), per_ch[0], per_ch[1], per_ch[2]))
    print("  pixels at 255 in any channel: %d (%.3f%%), at 250 or more: %d (%.3f%%), at 2 or less in all channels: %d"
          % ((top == 255).sum(), 100.0 * (top == 255).mean(), (top >= 250).sum(), 100.0 * (top >= 250).mean(), (out8.max(axis=2) <= 2).sum()))


def frame_number(name, index):
    m = re.findall(r"\d+", os.path.splitext(name)[0])
    return int(m[-1]) if m else index


def main(argv):
    opts = {"stops": 1.0 / 3.0, "contrast": 0.10, "grain": 2.0, "seed": 1977}
    args = []
    i = 0
    while i < len(argv):
        if argv[i].startswith("--"):
            opts[argv[i][2:]] = float(argv[i + 1])
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 2:
        print(__doc__)
        return 1
    src, dst = args
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
        names = sorted(n for n in os.listdir(src) if n.lower().endswith(".png"))
        jobs = [(os.path.join(src, n), os.path.join(dst, n), frame_number(n, k)) for k, n in enumerate(names)]
    else:
        jobs = [(src, dst, frame_number(os.path.basename(src), 0))]
    for path_in, path_out, frame in jobs:
        img = read_png(path_in)
        out8, clean, vig, luma = finish(img, frame, opts["stops"], opts["contrast"], opts["grain"], opts["seed"])
        Image.fromarray(out8).save(path_out)
        report("%s -> %s (grain pattern for frame %d)" % (os.path.basename(path_in), path_out, frame), img, out8, clean, vig, luma)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
