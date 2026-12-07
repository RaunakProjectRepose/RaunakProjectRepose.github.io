"""Scene render: a late-night game-dev desk. Lamp pool, laptop glow, city bokeh; coffee ring, worn keys, crumpled paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import *

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=10)
R = random.Random(8)
DZ = 0.75   # desk top height
SCREEN_IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'screenshots', 'battle-blaster', '2.jpg')

# ================================================================ desk with a coffee ring and a water mark
RING = (0.09, -0.19)
def stains(nb, col):
    geo = nb.n('NewGeometry')
    d = nb.n('VectorMath', _operation='DISTANCE'); nb.l(geo, 'Position', d, 0); nb.set(d, 1, (RING[0], RING[1], DZ))
    band = nb.math('MULTIPLY', nb.maprange((d, 'Value'), 0.036, 0.040, 0.0, 1.0), nb.maprange((d, 'Value'), 0.040, 0.046, 1.0, 0.0), True)
    inner = nb.maprange((d, 'Value'), 0.0, 0.04, 0.25, 0.08)
    brk = nb.maprange((nb.noise(60.0, 4, 0.5), 'Fac'), 0.3, 0.6)
    m = nb.math('MULTIPLY', nb.math('ADD', band, nb.math('MULTIPLY', inner, nb.math('LESS_THAN', (d, 'Value'), 0.04))), brk, True)
    return nb.mix(nb.math('MULTIPLY', m, 1.0), col, lin((0.09, 0.045, 0.02)), 'MULTIPLY')
DESK = wood_mat('DeskWood', (0.22, 0.13, 0.07), (0.42, 0.27, 0.15), 'X', 5.0, extra=stains, grain_mix=0.32, distortion=11.0, bump=0.04)
box('DeskTop', (1.7, 1.12, 0.04), (0, -0.17, DZ - 0.02), DESK, bevel=0.006)
box('DeskApron', (1.6, 0.03, 0.09), (0, 0.32, DZ - 0.085), DESK, bevel=0.003)

# ================================================================ room: wall with a window onto the city
pm, nb, out = new_mat('Wall')
n = nb.noise(1.6, 8, 0.6); n2 = nb.noise(30.0, 6)
principled(nb, out, Base__Color=nb.mix(nb.maprange((n, 'Fac'), 0.35, 0.65), lin((0.36, 0.33, 0.30)), lin((0.44, 0.41, 0.37))), Roughness=0.92, Normal=nb.bump((n2, 'Fac'), 0.2, 0.01))
WY = 0.48; WX0, WX1, WZ0, WZ1 = -0.62, 0.62, 0.98, 1.95
box('WallL', (2.0, 0.12, 3.0), (WX0 - 1.0, WY + 0.06, 1.5), pm)
box('WallR', (2.0, 0.12, 3.0), (WX1 + 1.0, WY + 0.06, 1.5), pm)
box('WallB', (WX1 - WX0, 0.12, WZ0), (0, WY + 0.06, WZ0 / 2), pm)
box('WallT', (WX1 - WX0, 0.12, 1.0), (0, WY + 0.06, WZ1 + 0.5), pm)
fm = simple_mat('Frame', lin((0.85, 0.84, 0.8)), 0.45)
for (sx, sz, x, z) in ((0.06, WZ1 - WZ0, WX0 + 0.03, (WZ0 + WZ1) / 2), (0.06, WZ1 - WZ0, WX1 - 0.03, (WZ0 + WZ1) / 2), (0.04, WZ1 - WZ0, 0, (WZ0 + WZ1) / 2),
                       (WX1 - WX0, 0.06, 0, WZ0 + 0.03), (WX1 - WX0, 0.06, 0, WZ1 - 0.03), (WX1 - WX0, 0.035, 0, (WZ0 + WZ1) / 2 + 0.12)):
    box('Mullion', (sx, 0.07, sz), (x, WY + 0.06, z), fm, bevel=0.004)
box('Sill', (WX1 - WX0 + 0.16, 0.2, 0.035), (0, WY - 0.03, WZ0 - 0.0175), fm, bevel=0.005)
# city outside: building silhouettes with lit windows + distant bokeh points
bm_, nb, out = new_mat('Building')
tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(0.55, 0.55, 0.5), Rotation=(math.pi / 2, 0, 0)); nb.l(tc, 'Object', mp, 'Vector')
br = nb.n('TexBrick', Mortar__Size=0.16, Scale=1.0, Brick__Width=0.5, Row__Height=0.4, _offset=0.0); nb.l(mp, 'Vector', br, 'Vector')
nb.set(br, 'Color1', (1, 1, 1)); nb.set(br, 'Color2', (0.6, 0.6, 0.6)); nb.set(br, 'Mortar', (0, 0, 0))
wv = nb.n('TexWhiteNoise', _noise_dimensions='3D'); dv = nb.n('VectorMath', _operation='DIVIDE'); nb.l(mp, 'Vector', dv, 0); nb.set(dv, 1, (0.5, 0.5, 0.4))
fl = nb.n('VectorMath', _operation='FLOOR'); nb.l(dv, 0, fl, 0); nb.l(fl, 0, wv, 'Vector')
lit = nb.math('MULTIPLY', nb.math('GREATER_THAN', (wv, 'Value'), 0.8), nb.math('GREATER_THAN', (br, 'Fac'), 0.5))
lit = nb.math('MULTIPLY', lit, nb.maprange((wv, 'Value'), 0.8, 1.0, 0.35, 1.0))
wcol = nb.mix((wv, 'Color'), lin((1.0, 0.72, 0.38)), lin((0.75, 0.85, 1.0)))
e = nb.n('Emission'); nb.set(e, 'Color', wcol); nb.set(e, 'Strength', nb.math('MULTIPLY', lit, 2.4))
dk = nb.n('BsdfDiffuse', Color=lin((0.05, 0.055, 0.07)))
ad = nb.n('AddShader'); nb.l(e, 0, ad, 0); nb.l(dk, 0, ad, 1); nb.l(ad, 0, out, 'Surface')
for k in range(26):
    x = R.uniform(-40, 40); y = R.uniform(30, 110); w = R.uniform(6, 16); h = R.uniform(10, 40)
    box('Bldg', (w, R.uniform(4, 9), h), (x, y, h / 2 - 6), bm_)
bk, nb, out = new_mat('Bokeh'); oi = nb.n('ObjectInfo')
e = nb.n('Emission', Strength=12.0); nb.set(e, 'Color', nb.mix((oi, 'Random'), lin((1.0, 0.55, 0.2)), lin((0.5, 0.7, 1.0)))); nb.l(e, 0, out, 'Surface')
for k in range(140):
    bmx = bmesh.new(); bmesh.ops.create_uvsphere(bmx, u_segments=8, v_segments=6, radius=R.uniform(0.05, 0.14))
    o = bm_obj('Light', bmx, bk); o.location = (R.uniform(-14, 14), R.uniform(8, 30), R.uniform(-3, 6))

# ================================================================ laptop (Battle Blaster on screen, shiny worn WASD keys)
LP = Vector((0.02, 0.06, DZ)); LR = math.radians(-8)
alu, nb, out = new_mat('Aluminium')
n = nb.noise(25.0, 6, 0.6); v = nb.n('TexVoronoi', Scale=45.0)
smudge = nb.math('MULTIPLY', nb.maprange((v, 'Distance'), 0.0, 0.35, 1.0, 0.0), nb.maprange((n, 'Fac'), 0.5, 0.62), True)
principled(nb, out, Base__Color=lin((0.22, 0.225, 0.235)), Metallic=1.0, Roughness=nb.mixf(smudge, 0.34, 0.12))
keym, nb, out = new_mat('Key'); oi = nb.n('ObjectInfo')
principled(nb, out, Base__Color=lin((0.035, 0.035, 0.04)), Roughness=nb.maprange((oi, 'Random'), 0.0, 1.0, 0.55, 0.62))
keyw, nb, out = new_mat('KeyWorn')
principled(nb, out, Base__Color=lin((0.05, 0.05, 0.055)), Roughness=0.18)
lap = []
lap.append(box('Base', (0.34, 0.235, 0.016), (0, 0, 0.008), alu, bevel=0.004))
kw, kh = 0.0205, 0.0195
rows = [14, 14, 13, 12, 9]
names = {(2, 1): 'W', (3, 1): 'A', (3, 2): 'S', (3, 3): 'D'}
for r_, n_ in enumerate(rows):
    for c in range(n_):
        w = kw * (1.0 if not (r_ == 4 and c == 4) else 5.0)
        x = -0.145 + c * (kw + 0.002) + (0.006 * r_ if r_ < 4 else 0.02)
        if r_ == 4 and c > 4: x += 4 * (kw + 0.002)
        if x + w / 2 > 0.155: continue
        worn = (r_ + 1, c) in names or (r_, c) in ((2, 1), (3, 1), (3, 2), (3, 3))
        lap.append(box('Key', (w, kh, 0.004), (x + w / 2 - kw / 2, 0.075 - r_ * (kh + 0.003), 0.0175), keyw if worn else keym, bevel=0.0012))
lap.append(box('Trackpad', (0.11, 0.07, 0.0006), (0, -0.075, 0.0162), keyw, bevel=0.002))
scr = []
scr.append(box('Lid', (0.34, 0.008, 0.225), (0, 0, 0.1125), alu, bevel=0.003))
sm, nb, out = new_mat('Screen')
img = bpy.data.images.load(SCREEN_IMG); tx = nb.n('TexImage'); tx.image = img; tx.extension = 'CLIP'
tc = nb.n('TexCoord'); nb.l(tc, 'UV', tx, 'Vector')
e = nb.n('Emission', Strength=3.4); nb.l(tx, 'Color', e, 'Color')
gl = nb.n('BsdfGlossy', Roughness=0.08, Color=(0.04, 0.04, 0.04))
ad = nb.n('AddShader'); nb.l(e, 0, ad, 0); nb.l(gl, 0, ad, 1); nb.l(ad, 0, out, 'Surface')
sw, sh = 0.31, 0.31 * 9 / 16
me = bpy.data.meshes.new('ScreenQuad'); me.from_pydata([(-sw / 2, -0.0056, 0.012), (sw / 2, -0.0056, 0.012), (sw / 2, -0.0056, 0.012 + sh), (-sw / 2, -0.0056, 0.012 + sh)], [], [(0, 1, 2, 3)])
uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
q = bpy.data.objects.new('Screen', me); link(q); me.materials.append(sm); scr.append(q)
bz = simple_mat('Bezel', lin((0.02, 0.02, 0.022)), 0.3)
scr.append(box('Bezel', (0.335, 0.002, 0.22), (0, -0.0042, 0.112), bz))
# sticky note on the lid corner (slightly peeled)
nm, nb, out = new_mat('Sticky'); n = nb.noise(80.0, 3)
principled(nb, out, Base__Color=lin((0.98, 0.86, 0.32)), Roughness=0.8, Normal=nb.bump((n, 'Fac'), 0.05, 0.001))
bmx = bmesh.new(); bmesh.ops.create_grid(bmx, x_segments=6, y_segments=6, size=0.0375)
for vv in bmx.verts:
    vv.co.z = 0.0 if vv.co.y > -0.02 else (vv.co.y + 0.02) ** 2 * -9.0
st_ = bm_obj('Sticky', bmx, nm); st_.rotation_euler = (math.radians(90), math.radians(7), 0); st_.location = (0.142, -0.006, 0.2); scr.append(st_)
hinge = bpy.data.objects.new('Hinge', None); link(hinge); hinge.location = (0, 0.112, 0.012)
for p in scr: p.parent = hinge
hinge.rotation_euler = (math.radians(-14), 0, 0)
lroot = bpy.data.objects.new('Laptop', None); link(lroot)
for p in lap + [hinge]: p.parent = lroot
lroot.location = LP; lroot.rotation_euler = (0, 0, LR)
bpy.context.view_layer.update()
light('AREA', lroot.matrix_world @ Vector((0, -0.12, 0.13)), 2.2, (0.75, 0.82, 1.0), target=tuple(lroot.matrix_world @ Vector((0, -0.5, 0.0))), size=0.3, name='ScreenSpill')

# ================================================================ desk lamp
lampm, nb, out = new_mat('LampPaint'); n = nb.noise(40.0, 4); em_ = edge_mask(nb, 0.003)
principled(nb, out, Base__Color=nb.mix(nb.math('MULTIPLY', em_, nb.maprange((n, 'Fac'), 0.4, 0.6)), lin((0.06, 0.18, 0.16)), lin((0.5, 0.5, 0.48))), Roughness=0.38, Metallic=nb.math('MULTIPLY', em_, 0.8))
inner, nb, out = new_mat('ShadeInner'); principled(nb, out, Base__Color=lin((0.95, 0.92, 0.85)), Roughness=0.3)
L0 = Vector((-0.56, 0.2, DZ))
cyl('LampBase', 0.085, 0.022, L0 + Vector((0, 0, 0.011)), 40, lampm, bevel=0.004)
def seg(a, b, r, mat):
    d = b - a; o = cyl('Arm', r, d.length, (a + b) / 2, 16, mat)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
J1 = L0 + Vector((0.0, 0.0, 0.03)); J2 = J1 + Vector((0.08, -0.06, 0.36)); J3 = J2 + Vector((0.2, -0.12, 0.08))
for a, b in ((J1, J2), (J2, J3)):
    for off in (-0.012, 0.012): seg(a + Vector((off, 0, 0)), b + Vector((off, 0, 0)), 0.0055, lampm)
for j in (J1, J2, J3):
    bmx = bmesh.new(); bmesh.ops.create_uvsphere(bmx, u_segments=16, v_segments=10, radius=0.016); o = bm_obj('Joint', bmx, lampm, smooth=True); o.location = j
shade_dir = Vector((0.45, -0.25, -1.0)).normalized()
bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=False, segments=40, radius1=0.085, radius2=0.03, depth=0.14)
sh_ = bm_obj('Shade', bmx, [lampm, inner], smooth=True)
so = sh_.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.002; so.material_offset = 1
sh_.location = J3 + shade_dir * 0.07; sh_.rotation_euler = (-shade_dir).to_track_quat('Z', 'Y').to_euler()
bulbm, nb, out = new_mat('Bulb'); e = nb.n('Emission', Color=lin((1.0, 0.8, 0.55)), Strength=30.0); nb.l(e, 0, out, 'Surface')
bmx = bmesh.new(); bmesh.ops.create_uvsphere(bmx, u_segments=16, v_segments=10, radius=0.026)
bb = bm_obj('Bulb', bmx, bulbm, smooth=True); bb.location = J3 + shade_dir * 0.1
lamp = light('SPOT', J3 + shade_dir * 0.09, 26, (1.0, 0.72, 0.42), target=tuple(J3 + shade_dir), spot=105, blend=0.6, size=0.02, name='LampSpot')

# ================================================================ notebook + pencil, mug, books, plant, paper balls
paper, nb, out = new_mat('Paper')
tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(1, 1, 1)); nb.l(tc, 'Object', mp, 'Vector')
wv = nb.n('TexWave', _wave_type='BANDS', _bands_direction='Y', Scale=110.0, _wave_profile='SAW'); nb.l(mp, 'Vector', wv, 'Vector')
lines = nb.maprange((wv, 'Fac'), 0.0, 0.04, 1.0, 0.0)
scrib = nb.n('Mapping', Scale=(3.0, 26.0, 1.0)); nb.l(tc, 'Object', scrib, 'Vector')
sn = nb.noise(9.0, 3, 0.5, vec=(scrib, 'Vector'), distortion=0.6)
ink = nb.math('MULTIPLY', nb.maprange((sn, 'Fac'), 0.63, 0.66, 1, 0) and nb.maprange((sn, 'Fac'), 0.6, 0.63), nb.maprange((sn, 'Fac'), 0.66, 0.69, 1, 0))
col = nb.mix(nb.math('MULTIPLY', lines, 0.5), lin((0.93, 0.91, 0.86)), lin((0.45, 0.6, 0.85)))
col = nb.mix(nb.math('MULTIPLY', ink, 0.9), col, lin((0.12, 0.14, 0.3)))
principled(nb, out, Base__Color=col, Roughness=0.85)
NB_ = Vector((-0.28, -0.16, DZ)); nbr = math.radians(14)
for side in (-1, 1):
    bmx = bmesh.new(); bmesh.ops.create_grid(bmx, x_segments=16, y_segments=4, size=0.5)
    for vv in bmx.verts:
        u = (vv.co.x + 0.5) * 0.15; vv.co.x = side * u; vv.co.y *= 0.21; vv.co.z = 0.012 * math.sin(min(1, u / 0.05) * math.pi / 2) + 0.004
    pg = bm_obj('Page', bmx, paper, smooth=True); pg.location = NB_; pg.rotation_euler = (0, 0, nbr)
cov = simple_mat('Cover', lin((0.08, 0.1, 0.14)), 0.6)
box('NotebookCover', (0.31, 0.215, 0.004), NB_ + Vector((0, 0, 0.002)), cov, bevel=0.002, rot=(0, 0, 14))
pen = simple_mat('PencilPaint', lin((0.95, 0.72, 0.12)), 0.4)
pc = cyl('Pencil', 0.0045, 0.16, NB_ + Vector((0.05, 0.02, 0.0215)), 6, pen, rot=(0, 90, 30), smooth=False)
tip = cyl('PencilTip', 0.0045, 0.02, (0, 0, 0), 6, simple_mat('Wood', lin((0.85, 0.7, 0.5)), 0.7), r2=0.0008, smooth=False)
bpy.context.view_layer.update()
tip.matrix_world = pc.matrix_world @ Matrix.Translation((0, 0, 0.09))
# mug (chipped rim, coffee drip)
mugm, nb, out = new_mat('Mug'); tc = nb.n('TexCoord')
dr = nb.n('Mapping', Scale=(14, 14, 1.2), Location=(0.0, 0.0, 0.0)); nb.l(tc, 'Object', dr, 'Vector')
dn = nb.noise(1.0, 2, 0.5, vec=(dr, 'Vector'))
sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0)
ang = nb.math('ARCTAN2', (sep, 'Y'), (sep, 'X'))
drip = nb.math('MULTIPLY', nb.maprange(ang, 1.0, 1.08, 0, 1), nb.maprange(ang, 1.08, 1.16, 1, 0), True)
drip = nb.math('MULTIPLY', drip, nb.maprange((sep, 'Z'), 0.04, 0.09), True)
col = nb.mix(nb.math('MULTIPLY', drip, 0.85), lin((0.22, 0.42, 0.44)), lin((0.18, 0.09, 0.04)))
principled(nb, out, Base__Color=col, Roughness=0.12, Coat__Weight=0.3)
MUG = Vector((0.4, -0.5, DZ))
prof = [(0.0, 0.0), (0.036, 0.0), (0.04, 0.004), (0.041, 0.095), (0.0405, 0.098), (0.036, 0.098), (0.035, 0.094), (0.034, 0.01), (0.0, 0.008)]
mug = lathe('Mug', prof, 64, mugm, cap_bottom=False); mug.location = MUG
for vv in mug.data.vertices:   # chip in the rim
    if vv.co.z > 0.09 and math.hypot(vv.co.x + 0.03, vv.co.y + 0.025) < 0.014: vv.co.z -= 0.004
hd = cyl('Handle', 0.0001, 0.0001, (0, 0, 0), 4, mugm)
bmx = bmesh.new()
for i in range(25):
    a = -math.pi / 2 + math.pi * i / 24
    for j in range(10):
        b = 2 * math.pi * j / 10; r1 = 0.026; r2 = 0.0065
        bmx.verts.new((0.04 + (r1 + r2 * math.cos(b)) * math.cos(a), r2 * math.sin(b), 0.05 + (r1 + r2 * math.cos(b)) * math.sin(a)))
bmx.verts.ensure_lookup_table()
for i in range(24):
    for j in range(10): bmx.faces.new((bmx.verts[i * 10 + j], bmx.verts[i * 10 + (j + 1) % 10], bmx.verts[(i + 1) * 10 + (j + 1) % 10], bmx.verts[(i + 1) * 10 + j]))
hh = bm_obj('MugHandle', bmx, mugm, smooth=True); hh.location = MUG; hh.rotation_euler = (0, 0, math.radians(-30))
bpy.data.objects.remove(hd)
cof, nb, out = new_mat('Coffee'); principled(nb, out, Base__Color=lin((0.09, 0.045, 0.02)), Roughness=0.05)
cyl('Coffee', 0.034, 0.002, MUG + Vector((0, 0, 0.078)), 48, cof)
# books (misaligned stack) + plant on top
bookcols = [(0.55, 0.12, 0.1), (0.12, 0.25, 0.4), (0.75, 0.6, 0.35)]
BK = Vector((0.47, 0.25, DZ)); z = 0
pages = simple_mat('Pages', lin((0.9, 0.86, 0.76)), 0.85)
for k, (w, d_, h, c) in enumerate(((0.26, 0.19, 0.045, bookcols[0]), (0.23, 0.17, 0.035, bookcols[1]), (0.21, 0.15, 0.03, bookcols[2]))):
    rz = R.uniform(-9, 9); off = Vector((R.uniform(-.015, .015), R.uniform(-.015, .015), 0))
    cm = simple_mat(f'BookCover{k}', lin(c), 0.55)
    box('Book', (w, d_, h), BK + off + Vector((0, 0, z + h / 2)), cm, bevel=0.003, rot=(0, 0, rz))
    box('BookPages', (w - 0.012, d_ - 0.006, h - 0.006), BK + off + Vector((0.006, 0, z + h / 2)), pages, rot=(0, 0, rz))
    z += h
terra, nb, out = new_mat('Terracotta'); geo = nb.n('NewGeometry'); n = nb.noise(12.0, 6)
sep = nb.n('SeparateXYZ'); nb.l(geo, 'Position', sep, 0)
mineral = nb.math('MULTIPLY', nb.maprange((sep, 'Z'), DZ + z + 0.045, DZ + z + 0.07), nb.maprange((n, 'Fac'), 0.42, 0.6), True)
principled(nb, out, Base__Color=nb.mix(mineral, lin((0.62, 0.3, 0.18)), lin((0.86, 0.84, 0.78))), Roughness=0.85)
POT = BK + Vector((0.01, 0.0, z))
lathe('Pot', [(0.0, 0.0), (0.038, 0.0), (0.048, 0.06), (0.054, 0.062), (0.054, 0.075), (0.047, 0.075), (0.046, 0.068), (0.0, 0.065)], 48, terra).location = POT
leaf, nb, out = new_mat('Leaf'); oi = nb.n('ObjectInfo'); geo = nb.n('NewGeometry')
principled(nb, out, Base__Color=nb.mix((oi, 'Random'), lin((0.25, 0.45, 0.3)), lin((0.4, 0.58, 0.38))), Roughness=0.35, Subsurface__Weight=0.3, Subsurface__Scale=0.005)
cyl('Soil', 0.045, 0.004, POT + Vector((0, 0, 0.066)), 32, simple_mat('Soil', lin((0.08, 0.05, 0.03)), 0.95))
for ring, (n_, tilt, ln) in enumerate(((9, 62, 0.05), (7, 40, 0.042), (5, 18, 0.03))):
    for i in range(n_):
        a = 2 * math.pi * i / n_ + ring * 0.5 + R.uniform(-.1, .1)
        bmx = bmesh.new(); bmesh.ops.create_uvsphere(bmx, u_segments=12, v_segments=8, radius=1.0)
        for vv in bmx.verts: vv.co = Vector((vv.co.x * 0.012, vv.co.y * 0.006, (vv.co.z + 1) * ln / 2 * (1 - 0.3 * max(0, vv.co.z))))
        lf = bm_obj('Leaf', bmx, leaf, smooth=True); lf.location = POT + Vector((0, 0, 0.07))
        lf.rotation_euler = Euler((math.radians(tilt + R.uniform(-6, 6)), 0, a - math.pi / 2), 'XYZ')
        lf.rotation_euler = (Euler((0, 0, a)).to_matrix() @ Euler((0, math.radians(tilt), 0)).to_matrix()).to_euler()
# crumpled paper balls
crum = simple_mat('Crumpled', lin((0.9, 0.89, 0.85)), 0.8)
for k, (x, y, r) in enumerate(((-0.08, -0.29, 0.032), (-0.22, -0.47, 0.028), (-0.5, -0.27, 0.03))):
    bmx = bmesh.new(); bmesh.ops.create_icosphere(bmx, subdivisions=3, radius=r)
    for vv in bmx.verts:
        nn = noise.noise(vv.co * 90 + Vector((k * 3, 0, 0))); vv.co *= 1 + 0.35 * nn
    o = bm_obj('PaperBall', bmx, crum); o.location = (x, y, DZ + r * 0.85)

# ================================================================ lights, world, camera
light('AREA', (0.0, 1.6, 1.5), 60, (0.45, 0.6, 1.0), target=(0.0, 0.0, 0.85), size=1.4, name='Moon')
light('AREA', (1.2, -1.4, 1.6), 3.5, (0.6, 0.7, 1.0), target=(0, 0, 0.8), size=1.5, name='Fill')
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Generated', sep, 0)
c = nb.ramp((sep, 'Z'), [(0.0, lin((0.3, 0.17, 0.2))), (0.08, lin((0.14, 0.11, 0.2))), (0.3, lin((0.04, 0.05, 0.1))), (1.0, lin((0.01, 0.012, 0.03)))])
bg = nb.n('Background', Strength=0.8); nb.set(bg, 'Color', c); nb.l(bg, 0, wout, 'Surface')
camera((0.52, -0.86, 1.0), (-0.02, 0.14, 0.9), lens=30, fstop=2.0, focus=1.02)
render('desk', dict(bloom=(0.7, 0.7), exposure=0.4, vignette=0.22, grade={'sat': 1.05, 'punch': 0.5}))
