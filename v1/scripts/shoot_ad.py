"""Screenshot ad.html with headless Chrome. Chrome runs from this python3 script.

Usage: python3 scripts/shoot_ad.py <project_dir> [--chrome <path to Chrome binary>]
Layout in <project_dir> (the page loads ../render/0240.png and ../fonts/*.ttf):
  ad/ad.html       copy of scripts/ad.html
  render/0240.png  last rendered frame
  fonts/           CormorantGaramond.ttf, CormorantGaramond-Italic.ttf, Montserrat-ExtraBold.ttf
The Chrome path can also come from the CHROME environment variable.
Writes:
  out/ad.png                  still ad (last frame + all text)
  ad/overlay_kicker.png       transparent, kicker line only
  ad/overlay_headline.png     transparent, headline only
  ad/overlay_body.png         transparent, body line only
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"  # macOS default

ap = argparse.ArgumentParser()
ap.add_argument("project_dir")
ap.add_argument("--chrome", default=os.environ.get("CHROME", DEFAULT_CHROME))
opts = ap.parse_args()

CHROME = opts.chrome
root = Path(opts.project_dir).resolve()
page = (root / "ad" / "ad.html").as_uri()

shots = [
    ("still", root / "out" / "ad.png", False),
    ("kicker", root / "ad" / "overlay_kicker.png", True),
    ("headline", root / "ad" / "overlay_headline.png", True),
    ("body", root / "ad" / "overlay_body.png", True),
]

for mode, out, transparent in shots:
    out.parent.mkdir(parents=True, exist_ok=True)
    args = [
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=1920,1080",
        "--virtual-time-budget=3000",          # let the web fonts and image load
        f"--screenshot={out}",
    ]
    if transparent:
        args.append("--default-background-color=00000000")
    args.append(f"{page}?mode={mode}")
    res = subprocess.run(args, capture_output=True, text=True, timeout=120)
    ok = out.exists() and out.stat().st_size > 0
    print(f"{mode:9s} -> {out.relative_to(root)}  exit={res.returncode}  written={ok}")
    if not ok:
        print(res.stderr[-1500:])
        sys.exit(1)
