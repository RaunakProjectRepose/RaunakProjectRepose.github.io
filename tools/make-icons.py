"""Draws the site icons (favicon.ico 16/32/48 px, apple-touch-icon.png 180 px) to match favicon.svg.

Pure Pillow, no SVG renderer needed: the "R" path of favicon.svg (M9 22V10h7a4 4 0 010 8h-3l5 4, stroke 3, round
caps) is drawn at 16x and scaled down. Colours follow the level-editor theme in css/style.css.
Run from the site root:  python3 tools/make-icons.py
"""
from PIL import Image, ImageDraw

BG, ORANGE, TEAL, GRID = (17, 19, 23), (255, 138, 61), (46, 230, 197), (34, 37, 44)


def icon(px, grid=False, round_corners=True):
    s = 16 * px / 32  # supersampled pixels per SVG unit
    size = int(32 * s)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if round_corners:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(7 * s), fill=BG)
    else:  # iOS rounds the corners itself and wants an opaque square
        d.rectangle([0, 0, size - 1, size - 1], fill=BG)
    if grid:  # the editor's viewport grid, faint
        for k in range(4, 32, 4):
            d.line([(k * s, 0), (k * s, size)], fill=GRID, width=max(1, int(.12 * s)))
            d.line([(0, k * s), (size, k * s)], fill=GRID, width=max(1, int(.12 * s)))
    w = 3 * s
    P = lambda x, y: (x * s, y * s)
    dot = lambda x, y, r, c: d.ellipse([x * s - r * s, y * s - r * s, x * s + r * s, y * s + r * s], fill=c)
    d.line([P(9, 22), P(9, 10), P(16, 10)], fill=ORANGE, width=int(w), joint="curve")
    d.arc([10.5 * s, 8.5 * s, 21.5 * s, 19.5 * s], start=-90, end=90, fill=ORANGE, width=int(w))  # a4 4 0 010 8: centre (16,14), radius 4; Pillow draws the width inside the box, so the box is 4 + 1.5 out
    d.line([P(16, 18), P(13, 18), P(18, 22)], fill=ORANGE, width=int(w), joint="curve")
    for x, y in [(9, 22), (9, 10), (16, 10), (16, 18), (13, 18), (18, 22)]:
        dot(x, y, 1.5, ORANGE)  # round caps and joins
    dot(25, 25, 2, TEAL)  # a wire pin
    return im.resize((px, px), Image.LANCZOS)


if __name__ == "__main__":
    icon(180, grid=True, round_corners=False).convert("RGB").save("apple-touch-icon.png", optimize=True)
    icon(48).save("favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("wrote apple-touch-icon.png and favicon.ico")
