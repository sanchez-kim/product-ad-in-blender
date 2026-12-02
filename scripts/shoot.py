#!/usr/bin/env python3
"""Screenshot a local HTML page at 1920 x 1080 with headless Chrome.

  python3 shoot.py PAGE.html OUT.png              the page as it is
  python3 shoot.py PAGE.html OUT.png --overlay    the text only, on a transparent background (PAGE.html?overlay)
  python3 shoot.py PAGE.html --dump-dom           print the page after its scripts ran (font and layout report)

Chrome runs with a throw-away profile and with its background network services switched off.
The page must lay itself out in fixed pixels: headless Chrome reports a viewport less tall than its
window (993 for 1080), but it captures the whole 1920 x 1080 window, and the capture was checked
pixel for pixel against the frame behind the text.
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.parse

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WIDTH, HEIGHT = 1920, 1080


def chrome(url, extra, win_w=WIDTH, win_h=HEIGHT):
    profile = tempfile.mkdtemp(prefix="chrome-shot-")
    cmd = [
        CHROME,
        "--headless=new",
        "--user-data-dir=" + profile,
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-sync",
        "--disable-default-apps",
        "--no-pings",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--force-color-profile=srgb",
        "--allow-file-access-from-files",
        "--window-size=%d,%d" % (win_w, win_h),
        "--virtual-time-budget=6000",
    ] + extra + [url]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(26)
    return struct.unpack(">II", head[16:24]) + (head[25],)


def main(argv):
    flags = [a for a in argv if a.startswith("--")]
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    url = "file://" + urllib.parse.quote(os.path.abspath(args[0]))
    if "--overlay" in flags:
        url += "?overlay"
    if "--dump-dom" in flags:
        run = chrome(url, ["--dump-dom"])
        sys.stdout.write(run.stdout)
        return run.returncode
    out = os.path.abspath(args[1])
    extra = ["--screenshot=" + out]
    if "--overlay" in flags:
        extra.append("--default-background-color=00000000")
    if os.path.exists(out):
        os.remove(out)
    run = chrome(url, extra)
    ok = os.path.exists(out)
    print("chrome exit code %d | wrote %s: %s" % (run.returncode, out, ok))
    if not ok:
        print("\n".join([ln for ln in run.stderr.splitlines() if ln.strip()][-4:]))
        return 1
    w, h, ctype = png_size(out)
    print("png %d x %d, %s" % (w, h, "with alpha" if ctype in (4, 6) else "no alpha"))
    return 0 if (w, h) == (WIDTH, HEIGHT) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
