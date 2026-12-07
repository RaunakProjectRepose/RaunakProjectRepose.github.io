"""Lays Project Wanderer's inventory, chest and hotbar UI over the chest render, using the sizes and colours from the
project's UI prefabs (1920x1080 canvas): InventoryPanel (left, 800 wide), ChestPanel (right, 800 wide), both a GridLayoutGroup
of 145 px cells, 10 px spacing, 10 px padding, upper-left start; Hotbar Panel along the bottom (170 tall) with 9 HotbarSlots of
150 px, 30 px spacing, centred. Slot background RGBA(0.196,0.196,0.196,0.784); hotbar slots white; capacity text
"<count> / 20" in RGB(1,0.507,0.341) at 36 px; durability "<d>/<max>" green >50%, yellow >25%, else red (HotbarSlotUI.cs).
The project has no item icon sprites, so each filled slot shows the item name in its (blank) icon area.
Usage: python pw_ui.py in.png out.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
base = Image.open(src).convert('RGBA'); W, H = base.size; k = W / 1920.0
F = '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'
def font(px, bold=False): return ImageFont.truetype(F % ('Bold' if bold else 'Regular'), int(round(px * k)))
ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
def R(x, y, w, h): return [int(round(x * k)), int(round(y * k)), int(round((x + w) * k)) - 1, int(round((y + h) * k)) - 1]

TINT = {'Wood': (241, 230, 214), 'Stone': (230, 231, 233), 'Fiber': (233, 239, 219), 'Iron Ore': (243, 226, 210),
        'Chest': (241, 233, 222), 'Campfire': (244, 228, 214)}
def text_c(cx, cy, s, f, fill):
    bb = d.textbbox((0, 0), s, font=f); d.text((cx * k - (bb[2] + bb[0]) / 2, cy * k - (bb[3] + bb[1]) / 2), s, font=f, fill=fill)
def inv_slot(x, y, item=None, qty=0):
    d.rectangle(R(x, y, 145, 145), fill=(50, 50, 50, 200))
    if item:
        d.rounded_rectangle(R(x + 12, y + 12, 121, 121), radius=int(8 * k), fill=TINT.get(item, (240, 240, 240)) + (255,))
        lines = item.split(' ')
        for i, ln in enumerate(lines):
            text_c(x + 72.5, y + 62 + (i - (len(lines) - 1) / 2) * 26, ln, font(24, True), (56, 56, 56, 255))
        q = str(qty); f = font(27, True); bb = d.textbbox((0, 0), q, font=f)
        d.text(((x + 128) * k - bb[2], (y + 128) * k - bb[3]), q, font=f, fill=(56, 56, 56, 255))
def grid(x0, items):
    for i in range(20):
        c, r = i % 5, i // 5
        it = items[i] if i < len(items) else (None, 0)
        inv_slot(x0 + 10 + c * 155, 10 + r * 155, *it)

INVENTORY = [('Wood', 23), ('Stone', 14), ('Fiber', 9), ('Iron Ore', 4), ('Chest', 1), ('Campfire', 1)]
CHEST = [('Wood', 99), ('Wood', 61), ('Stone', 99), ('Stone', 37), ('Iron Ore', 26), ('Fiber', 48), ('Campfire', 2)]
grid(0, INVENTORY)
grid(1117.6, CHEST)
f = font(36); s = '%d / 20' % len(CHEST)
d.text((1127.6 * k, 640 * k), s, font=f, fill=(255, 129, 87, 255))

# hotbar
TOOLS = [('Hand', 25, 25), ('Stone Axe', 9, 25), ('Stone Pickaxe', 4, 25), ('Iron Axe', 46, 50), ('Iron Pickaxe', 31, 50)]
SEL = 3
x0 = (1920 - (9 * 150 + 8 * 30)) / 2; y0 = 910 + 10
for i in range(9):
    x = x0 + i * 180
    if i == SEL: d.rectangle(R(x - 7, y0 - 7, 164, 164), fill=(76, 76, 78, 255))
    d.rectangle(R(x, y0, 150, 150), fill=(255, 255, 255, 255))
    d.rectangle(R(x + 12.5, y0 + 12.5, 125, 125), fill=(235, 235, 237, 255))   # icon RGBA(.73,.73,.75,.35) over the white background
    d.text(((x + 10) * k, (y0 + 6) * k), str(i + 1), font=font(30, True), fill=(39, 44, 53, 255))
    if i < len(TOOLS):
        name, dur, mx = TOOLS[i]
        lines = name.split(' ')
        for j, ln in enumerate(lines):
            text_c(x + 75, y0 + 70 + (j - (len(lines) - 1) / 2) * 25, ln, font(23, True), (42, 42, 42, 255))
        p = dur / mx; col = (0, 200, 0) if p > 0.5 else ((235, 200, 0) if p > 0.25 else (225, 20, 20))
        text_c(x + 75, y0 + 128, '%d/%d' % (dur, mx), font(26, True), col + (255,))
out = Image.alpha_composite(base, ov).convert('RGB'); out.save(dst, quality=92)
print('saved', dst, out.size)
