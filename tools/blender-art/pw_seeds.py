"""Composes the three seed dioramas (wanderer_seed<n>.png + .json counts) into one 1920x1080 comparison image.
Usage: python pw_seeds.py out.png seed1 seed2 seed3"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
dst, seeds = sys.argv[1], [int(s) for s in sys.argv[2:5]]
F = '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'
def font(px, bold=False): return ImageFont.truetype(F % ('Bold' if bold else 'Regular'), px)
ims = [Image.open(os.path.join(OUT, 'wanderer_seed%d.png' % s)).convert('RGB') for s in seeds]
bgc = ims[0].getpixel((4, 4))
cv = Image.new('RGB', (1920, 1080), bgc); d = ImageDraw.Draw(cv)
d.text((60, 52), 'One world generator, three seeds', font=font(46, True), fill=(240, 240, 236))
sub = ('WorldGenerator.cs re-run with Unity\'s Random (Xorshift128). It tries 50 trees, 30 rocks, 15 iron veins and 40 bushes at random '
       'spots in a 100 × 100 m area,\nand keeps a spot only if it is at least 7 m from everything placed before, so each seed gives a different, evenly spread world.')
d.multiline_text((62, 118), sub, font=font(23), fill=(178, 184, 194), spacing=8)
P = 600; gap = (1920 - 3 * P) // 4
for i, (s, im) in enumerate(zip(seeds, ims)):
    x = gap + i * (P + gap); y = 210
    cv.paste(im.resize((P, P), Image.LANCZOS), (x, y))
    c = json.load(open(os.path.join(OUT, 'wanderer_seed%d.json' % s)))
    t = 'Seed %d' % s + ('   (scene default)' if s == 12345 else '')
    d.text((x + 8, y + P + 8), 'Seed %d' % s, font=font(34, True), fill=(240, 240, 236))
    if s == 12345:
        bb = d.textbbox((x + 8, y + P + 8), 'Seed %d' % s, font=font(34, True))
        d.text((bb[2] + 14, y + P + 19), 'scene default', font=font(21), fill=(150, 200, 120))
    n = sum(c.values())
    d.text((x + 8, y + P + 54), '%d placed  ·  %d trees  ·  %d rocks  ·  %d iron  ·  %d bushes' % (n, c['tree'], c['rock'], c['iron'], c['bush']),
           font=font(22), fill=(178, 184, 194))
lx, ly = gap + 8, 985
for label, col in (('Tree', (92, 160, 62)), ('Rock', (150, 150, 152)), ('Iron vein (orange ore)', (226, 128, 48)), ('Bush (red berries)', (52, 104, 44))):
    d.ellipse([lx, ly - 2, lx + 22, ly + 20], fill=col)
    d.text((lx + 32, ly - 3), label, font=font(22), fill=(200, 204, 210)); lx += 60 + d.textlength(label, font=font(22))
d.text((1920 - gap - 8 - d.textlength('Same camera and 10:00 light for all three', font=font(20)), ly - 1), 'Same camera and 10:00 light for all three',
       font=font(20), fill=(130, 136, 146))
cv.save(dst, quality=92); print('saved', dst)
