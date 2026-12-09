#!/usr/bin/env python3
"""Make the small WebP copies the site shows in cards, the featured project and project modals.

Run from the repo root after adding or replacing an image (needs Pillow: pip install pillow):

    python3 tools/make-thumbs.py

- Every assets/screenshots/<game>/<name>.jpg|jpeg|png gets
  assets/screenshots/<game>/thumb/<name>-640.webp, -720.webp, -960.webp and -1280.webp
  (720 is what a one-column card needs on a 2x phone), plus -1920.webp when the source is at least 1920 px wide
  (the featured project's wide banner and the project window's top image on high-density screens).
  js/main.js finds them by that naming rule; if one is missing the page falls back to the original file.
- Every assets/art/<name>-card.jpg gets assets/art/<name>-card.webp at the same size, plus a 540 px wide
  assets/art/<name>-card-540.webp for the phone strip. ART's `image` stays the .jpg;
  the page shows the .webp copies next to it and falls back to the .jpg if they are missing.
- Originals are never changed: they stay the full-size files that the images link to.
- Outputs newer than their source are skipped, so re-running is cheap. Pass --force to rebuild everything.
"""
import glob
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDTHS = (640, 720, 960, 1280, 1920)   # js/main.js THUMB_W must list the same widths
LARGE_W = 1920   # written only from sources at least this wide (a smaller copy would just repeat the -1280 file)
PIXEL_ART = {"tilevania"}   # folders of pixel art: downscale by whole steps with NEAREST so pixels stay crisp
FORCE = "--force" in sys.argv


def fresh(src, out):
    return not FORCE and os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src)


def save_webp(im, out, quality):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, "WEBP", quality=quality, method=6)
    print(f"wrote {os.path.relpath(out, ROOT)} ({im.width}x{im.height}, {os.path.getsize(out) // 1024} KB)")


def screenshots():
    for src in sorted(glob.glob(os.path.join(ROOT, "assets/screenshots/*/*"))):
        base, ext = os.path.splitext(os.path.basename(src))
        if ext.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        folder = os.path.basename(os.path.dirname(src))
        im = None
        for w in WIDTHS:
            out = os.path.join(os.path.dirname(src), "thumb", f"{base}-{w}.webp")
            if fresh(src, out):
                continue
            im = im or Image.open(src).convert("RGB")
            if w >= LARGE_W and im.width < LARGE_W:
                continue
            tw = min(w, im.width)
            th = round(im.height * tw / im.width)
            pixel = folder in PIXEL_ART and im.width % tw == 0
            small = im.resize((tw, th), Image.NEAREST if pixel else Image.LANCZOS)
            save_webp(small, out, 85 if folder in PIXEL_ART else 78)


ART_PHONE_W = 540   # the phone strip's 72vw card on a 2x screen; js/main.js smallOf() looks for <name>-card-540.webp


def art_cards():
    for src in sorted(glob.glob(os.path.join(ROOT, "assets/art/*-card.jpg"))):
        out = src[:-4] + ".webp"
        if not fresh(src, out):
            save_webp(Image.open(src).convert("RGB"), out, 80)
        out = src[:-4] + f"-{ART_PHONE_W}.webp"
        if not fresh(src, out):
            im = Image.open(src).convert("RGB")
            save_webp(im.resize((ART_PHONE_W, round(im.height * ART_PHONE_W / im.width)), Image.LANCZOS), out, 80)


if __name__ == "__main__":
    screenshots()
    art_cards()
