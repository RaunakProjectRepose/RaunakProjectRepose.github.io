"""Environment study: a ruined colonnade hall. Late sun falls through a collapsed roof and high window slits into dusty air
(a homogeneous scattering volume), across fluted columns, a shallow reflecting pool, rubble, moss, vines and grass."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import ao, lin

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
sc.cycles.volume_bounces = 1; sc.cycles.diffuse_bounces = 3
R = random.Random(23)
HX, Y0, Y1, ZR = 4.5, -4.6, 19.5, 6.6          # half width, hall start/end, roof underside
HOLE = (-3.0, 3.0, 6.0, 14.0)                   # x0, x1, y0, y1 of the collapsed roof
SUN_FROM = Vector((15.0, 13.0, 17.0)); SUN_TO = Vector((0.0, 9.0, 0.0)); SUN_D = (SUN_TO - SUN_FROM).normalized()

# ================================================================ materials
def stone_mat(name, mode='plain', base=(0.62, 0.56, 0.47), block=(1.1, 0.42), moss_amt=1.0):
    m, nb, out = new_mat(name)
    geo = nb.n('NewGeometry'); sep = nb.n('SeparateXYZ'); nb.l(geo, 'Position', sep, 0)
    nsep = nb.n('SeparateXYZ'); nb.l(geo, 'Normal', nsep, 0)
    pos = (geo, 'Position')
    n1 = nb.noise(0.9, 6, 0.6, vec=pos); n2 = nb.noise(11.0, 8, 0.65, vec=pos); n3 = nb.noise(3.5, 6, 0.7, vec=pos)
    col = nb.mix(nb.maprange((n1, 'Fac'), 0.3, 0.7), lin(tuple(c * 0.74 for c in base)), lin(tuple(min(1, c * 1.08) for c in base)))
    col = nb.mix(nb.math('MULTIPLY', nb.maprange((n2, 'Fac'), 0.45, 0.7), 0.4), col, lin((0.42, 0.40, 0.36)))
    h = nb.math('ADD', (n2, 'Fac'), nb.math('MULTIPLY', (n3, 'Fac'), 0.6))
    mortar = None
    if mode != 'plain':
        a, b = {'wx': ('Y', 'Z'), 'wy': ('X', 'Z'), 'floor': ('X', 'Y')}[mode]
        v = nb.n('CombineXYZ'); nb.set(v, 'X', (sep, a)); nb.set(v, 'Y', (sep, b))
        br = nb.n('TexBrick', _offset=0.5, Scale=1.0, Mortar__Size=0.018, Mortar__Smooth=0.3, Brick__Width=block[0], Row__Height=block[1],
                  Color1=(1, 1, 1), Color2=(0.62, 0.62, 0.62), Mortar=(0, 0, 0), Bias=0.0)
        nb.l(v, 0, br, 'Vector')
        tint = nb.n('SeparateColor'); nb.l(br, 'Color', tint, 0)
        col = nb.mix(1.0, col, nb.maprange((tint, 'Red'), 0.6, 1.0, 0.78, 1.1), 'MULTIPLY')
        mortar = nb.math('GREATER_THAN', (br, 'Fac'), 0.5)
        col = nb.mix(nb.math('MULTIPLY', mortar, 0.7), col, lin((0.16, 0.15, 0.13)))
        h = nb.math('SUBTRACT', h, nb.math('MULTIPLY', mortar, 1.6))
    # damp band near the floor, moss on upward faces, in mortar and low down
    damp = nb.math('MULTIPLY', nb.maprange((sep, 'Z'), 0.9, 0.05), nb.maprange((n3, 'Fac'), 0.3, 0.6), True)
    col = nb.mix(nb.math('MULTIPLY', damp, 0.55), col, lin((0.10, 0.09, 0.07)), 'MULTIPLY')
    up = nb.maprange((nsep, 'Z'), 0.55, 0.9)
    moss = nb.math('MULTIPLY', nb.math('MAXIMUM', up, nb.math('MULTIPLY', damp, 0.8)), nb.maprange((n3, 'Fac'), 0.46, 0.62), True)
    if mortar is not None: moss = nb.math('MAXIMUM', moss, nb.math('MULTIPLY', mortar, nb.maprange((n1, 'Fac'), 0.45, 0.6)))
    moss = nb.math('MULTIPLY', moss, moss_amt, True)
    col = nb.mix(moss, col, nb.mix((n2, 'Fac'), lin((0.16, 0.24, 0.06)), lin((0.30, 0.38, 0.11))))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.25), True)
    col = nb.mix(nb.math('MULTIPLY', dirt, 0.85), col, lin((0.08, 0.07, 0.06)), 'MULTIPLY')
    principled(nb, out, Base__Color=col, Roughness=nb.mixf(moss, nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.8, 0.95), 0.98),
               Normal=nb.bump(h, 0.45, 0.03), Sheen__Weight=nb.math('MULTIPLY', moss, 0.5))
    return m

WALLX = stone_mat('WallX', 'wx'); WALLY = stone_mat('WallY', 'wy'); FLOOR = stone_mat('Floor', 'floor', (0.58, 0.53, 0.45), (1.3, 0.85))
STONE = stone_mat('Stone'); RIM = stone_mat('PoolRim', 'floor', (0.55, 0.51, 0.44), (0.9, 0.36))

def leaf_mat(name, a, b):
    m, nb, out = new_mat(name)
    geo = nb.n('NewGeometry'); ri = (geo, 'Random Per Island')
    c = nb.mix(ri, lin(a), lin(b))
    p = principled(nb, out, Base__Color=c, Roughness=0.55, Subsurface__Weight=0.0)
    tr = nb.n('BsdfTranslucent'); nb.set(tr, 'Color', nb.mix(0.5, c, lin((0.55, 0.75, 0.2))))
    mx = nb.n('MixShader', Fac=0.35); nb.l(p, 'BSDF', mx, 1); nb.l(tr, 0, mx, 2); nb.l(mx, 0, out, 'Surface')
    return m
LEAF = leaf_mat('Leaf', (0.13, 0.25, 0.05), (0.32, 0.42, 0.10)); GRASS = leaf_mat('Grass', (0.22, 0.32, 0.08), (0.48, 0.50, 0.18))
VINE = simple_mat('VineStem', lin((0.20, 0.16, 0.10)), 0.8)

m, nb, out = new_mat('Water')
n = nb.noise(2.4, 3, 0.5); n2 = nb.noise(9.0, 2, 0.5)
principled(nb, out, Base__Color=(1, 1, 1), Transmission__Weight=1.0, Roughness=0.015, IOR=1.333,
           Normal=nb.bump(nb.math('ADD', (n, 'Fac'), nb.math('MULTIPLY', (n2, 'Fac'), 0.3)), 0.05, 0.02))
ab = nb.n('VolumeAbsorption', Color=lin((0.42, 0.62, 0.50)), Density=2.2); nb.l(ab, 0, out, 'Volume')
WATER = m

# ================================================================ shell: floor, walls with window slits, back arch, roof with a hole
box('Floor', (2 * HX, Y1 - Y0 + 1, 0.4), loc=(0, (Y0 + Y1) / 2, -0.2), mat=FLOOR)
def cut(ob, cutter):
    cutter.hide_render = True; cutter.display_type = 'WIRE'
    b = ob.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = 'EXACT'; return cutter
for sx in (-1, 1):
    w = box(f'Wall{sx}', (0.7, Y1 - Y0, ZR + 0.6), loc=(sx * (HX + 0.35), (Y0 + Y1) / 2, (ZR + 0.6) / 2), mat=WALLX)
    if sx > 0:   # three tall slits in the sunlit wall
        for y in (2.2, 9.6, 16.4):
            cut(w, box('SlitCut', (2.0, 0.42, 2.6), loc=(HX + 0.35, y, 4.0)))
box('FrontWall', (2 * HX + 1.4, 0.7, ZR + 0.6), loc=(0, Y0 - 0.35, (ZR + 0.6) / 2), mat=WALLY)
back = box('BackWall', (2 * HX + 1.4, 0.7, ZR + 0.6), loc=(0, Y1 + 0.35, (ZR + 0.6) / 2), mat=WALLY)
cut(back, box('ArchCut', (3.2, 2.0, 3.6), loc=(0, Y1 + 0.35, 0.6 + 1.8)))
cut(back, cyl('ArchTop', 1.6, 2.0, loc=(0, Y1 + 0.35, 4.2), seg=64, rot=(90, 0, 0)))
for i in range(3):   # steps up to the arch
    box(f'Step{i}', (4.4 - i * 0.3, 0.62, 0.2), loc=(0, Y1 - 0.31 - (2 - i) * 0.62, 0.1 + i * 0.2), mat=STONE, bevel=0.02, seg=2)
x0, x1, y0, y1 = HOLE
for nm, (cx, cy, sx_, sy_) in {'RoofA': (0, (Y0 + y0) / 2, 2 * HX + 1.4, y0 - Y0), 'RoofB': (0, (y1 + Y1 + 0.7) / 2, 2 * HX + 1.4, Y1 + 0.7 - y1),
                                'RoofL': ((-HX - 0.7 + x0) / 2, (y0 + y1) / 2, x0 + HX + 0.7, y1 - y0), 'RoofR': ((x1 + HX + 0.7) / 2, (y0 + y1) / 2, HX + 0.7 - x1, y1 - y0)}.items():
    box(nm, (sx_, sy_, 0.5), loc=(cx, cy, ZR + 0.25), mat=STONE)
# jagged broken edges around the hole: hanging chunks
for k in range(46):
    side = k % 4; t = R.uniform(0.04, 0.96)
    x = x0 + (x1 - x0) * t if side < 2 else (x0 if side == 2 else x1)
    y = (y0 if side == 0 else y1) if side < 2 else y0 + (y1 - y0) * t
    s = R.uniform(0.15, 0.42)
    ob = box('RoofChunk', (s * R.uniform(0.8, 1.6), s, R.uniform(0.25, 0.5)), loc=(x + R.uniform(-0.12, 0.12), y + R.uniform(-0.12, 0.12), ZR + R.uniform(0.08, 0.3)),
             mat=STONE, rot=(R.uniform(-12, 12), R.uniform(-12, 12), R.uniform(0, 90)))
# surviving rafters over the hole: the gaps between them split the sun into separate shafts (one rafter has dropped at one end)
# (they run along the hall, so each sheet of light slants across the view instead of facing the camera)
for i in range(7):
    x = x0 + 0.35 + i * (x1 - x0 - 0.7) / 6
    if i == 4: continue                                   # this one is gone: a wider gap, a brighter shaft
    ob = box('Rafter', (0.46, y1 - y0 + 1.2, 0.46), loc=(x, (y0 + y1) / 2 + R.uniform(-0.1, 0.1), ZR + 0.12), mat=STONE, bevel=0.03, seg=2)
    if i == 1: ob.rotation_euler = (math.radians(13), 0, math.radians(3)); ob.location = (x, (y0 + y1) / 2, ZR - 0.8)

# ================================================================ columns
def column(name, x, y, h_shaft=5.0, broken=None, seed=0):
    Rr = random.Random(seed); parts = []
    parts.append(box(name + 'Plinth', (0.95, 0.95, 0.3), loc=(x, y, 0.15), mat=STONE, bevel=0.025, seg=2))
    parts.append(lathe(name + 'Torus', [(0.47, 0.3), (0.5, 0.34), (0.5, 0.4), (0.44, 0.45), (0.0, 0.45)], 64, STONE, cap_bottom=False))
    parts[-1].location = (x, y, 0)
    top = broken if broken else h_shaft
    nz, na, V, F = 22, 96, [], []
    for i in range(nz + 1):
        z = top * i / nz
        for j in range(na):
            th = 2 * math.pi * j / na
            r = 0.38 * (1 - 0.1 * z / 5.0) - 0.028 * (0.5 + 0.5 * math.cos(20 * th))
            p = Vector((math.cos(th), math.sin(th), z * 0.6 + seed))
            r += 0.012 * noise.noise(p * 2.0) - 0.05 * max(0.0, noise.noise(p * 0.9 + Vector((3, 1, 0))) - 0.35)   # weathering + chipped hollows
            zz = z
            if broken and i == nz: zz = z - Rr.uniform(0.0, 0.45) * (0.5 + 0.5 * math.sin(th * 3 + seed))
            V.append((x + r * math.cos(th), y + r * math.sin(th), 0.45 + zz))
    for i in range(nz):
        for j in range(na): F.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
    F.append(tuple(range(nz * na, nz * na + na)))
    parts.append(mesh_obj(name + 'Shaft', V, F, STONE, smooth=True))
    if not broken:
        z0 = 0.45 + h_shaft
        e = lathe(name + 'Echinus', [(0.33, z0), (0.36, z0 + 0.06), (0.47, z0 + 0.22), (0.52, z0 + 0.3), (0.0, z0 + 0.3)], 64, STONE, cap_bottom=False)
        e.location = (x, y, 0); parts.append(e)
        parts.append(box(name + 'Abacus', (1.05, 1.05, 0.25), loc=(x, y, z0 + 0.425), mat=STONE, bevel=0.02, seg=2))
    return parts

COLS = [-1.0, 3.5, 8.0, 12.5, 17.0]; ZC = 0.45 + 5.0 + 0.55   # top of the capitals
for sx in (-1, 1):
    for k, y in enumerate(COLS):
        brk = 2.3 if (sx, k) == (1, 2) else (3.6 if (sx, k) == (-1, 4) else None)
        column(f'Col{sx}{k}', sx * 2.6, y, 5.0, brk, seed=k * 3 + (sx > 0))
    # architrave between standing capitals, and the walls of the roof above it
    for a_, b_ in zip(COLS, COLS[1:]):
        if (sx, a_) in ((1, 3.5), (1, 8.0)): continue        # fell with the broken column
        box('Architrave', (0.82, b_ - a_ + 0.9, ZR - ZC), loc=(sx * 2.6, (a_ + b_) / 2, (ZR + ZC) / 2), mat=STONE, bevel=0.03, seg=2)
    box('ArchitraveEnd', (0.82, COLS[0] - Y0, ZR - ZC), loc=(sx * 2.6, (Y0 + COLS[0]) / 2, (ZR + ZC) / 2), mat=STONE)
    box('ArchitraveEnd', (0.82, Y1 - COLS[-1], ZR - ZC), loc=(sx * 2.6, (Y1 + COLS[-1]) / 2, (ZR + ZC) / 2), mat=STONE)
# fallen pieces of the broken right column: drums and an architrave block on the floor
for (x, y, z, rx, rz, r_, l_) in ((3.3, 9.6, 0.36, 90, 62, 0.36, 1.1), (1.95, 7.1, 0.34, 90, 15, 0.35, 0.8), (3.7, 11.0, 0.34, 90, 100, 0.35, 0.9)):
    cyl('Drum', r_, l_, loc=(x, y, z), seg=40, mat=STONE, rot=(rx, 0, rz), bevel=0.03)
box('FallenBlock', (0.82, 3.6, 0.6), loc=(3.55, 5.6, 0.3), mat=STONE, rot=(0, 7, 8), bevel=0.04, seg=2)

# ================================================================ reflecting pool
PX, PY0, PY1 = 1.5, 0.3, 15.2
for nm, sz, loc in (('RimL', (0.36, PY1 - PY0 + 0.72, 0.32), (-PX - 0.18, (PY0 + PY1) / 2, 0.16)), ('RimR', (0.36, PY1 - PY0 + 0.72, 0.32), (PX + 0.18, (PY0 + PY1) / 2, 0.16)),
                    ('RimN', (2 * PX, 0.36, 0.32), (0, PY0 - 0.18, 0.16)), ('RimF', (2 * PX, 0.36, 0.32), (0, PY1 + 0.18, 0.16))):
    box(nm, sz, loc=loc, mat=RIM, bevel=0.03, seg=2)
box('Water', (2 * PX - 0.002, PY1 - PY0 - 0.002, 0.24), loc=(0, (PY0 + PY1) / 2, 0.12), mat=WATER)

# ================================================================ rubble
TEX = bpy.data.textures.new('rub', 'CLOUDS'); TEX.noise_scale = 0.35; TEX.noise_depth = 3
def rock(loc, s, seed):
    Rr = random.Random(seed); bm = bmesh.new()
    for _ in range(20):
        v = Vector((Rr.gauss(0, 1), Rr.gauss(0, 1), Rr.gauss(0, 0.7))).normalized() * Rr.uniform(0.75, 1.0)
        bm.verts.new((v.x * s * Rr.uniform(0.8, 1.3), v.y * s, v.z * s * 0.7))
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    ob = bm_obj('Rubble', bm, STONE); ob.location = (loc[0], loc[1], s * 0.35); ob.rotation_euler = (0, 0, Rr.uniform(0, 6.28))
    b = ob.modifiers.new('sub', 'SUBSURF'); b.levels = b.render_levels = 2
    d = ob.modifiers.new('d', 'DISPLACE'); d.texture = TEX; d.strength = s * 0.35; d.texture_coords = 'GLOBAL'
    ob.data.shade_smooth()
for i in range(70):
    # clusters under the hole, at the wall feet and around the broken column
    cx, cy, sp = R.choice(((3.1, 8.6, 1.3), (-3.6, 12.0, 1.0), (0.2, 10.2, 2.6), (3.8, 14.5, 0.8), (-3.8, 2.0, 1.0), (-2.2, 6.0, 0.8)))
    x, y = cx + R.gauss(0, sp * 0.5), cy + R.gauss(0, sp * 0.5)
    if abs(x) < PX + 0.4 and PY0 - 0.4 < y < PY1 + 0.4: continue
    if not (-HX + 0.2 < x < HX - 0.2): continue
    rock((x, y), R.uniform(0.06, 0.32) * (1.6 if R.random() < 0.12 else 1.0), i)

# ================================================================ vines from the hole edges and architraves; grass in the cracks
bm = bmesh.new(); stems = bpy.data.curves.new('Vines', 'CURVE'); stems.dimensions = '3D'; stems.bevel_depth = 0.012; stems.bevel_resolution = 2
def leaf(bm, p, s):
    a = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.3, 0.6))).normalized(); up = Vector((0, 0, 1))
    t = a.cross(up).normalized() if abs(a.z) < 0.95 else Vector((1, 0, 0))
    vs = [bm.verts.new(p), bm.verts.new(p + a * s * 0.5 + t * s * 0.32), bm.verts.new(p + a * s), bm.verts.new(p + a * s * 0.5 - t * s * 0.32)]
    bm.faces.new(vs)
starts = [(R.uniform(x0, x1), y0 - 0.05, ZR - 0.05) for _ in range(9)] + [(R.uniform(x0, x1), y1 + 0.05, ZR - 0.05) for _ in range(7)] + \
         [(sx * 2.6 + sx * 0.42, R.uniform(-2, 18), ZR - 0.1) for sx in (-1, 1) for _ in range(6)] + [(x1 + 0.05, R.uniform(y0, y1), ZR - 0.05) for _ in range(4)]
for (sx_, sy_, sz_) in starts:
    L = R.uniform(0.8, 3.4); n = max(4, int(L / 0.15)); sp = stems.splines.new('POLY'); sp.points.add(n - 1)
    ph = R.uniform(0, 6.28)
    for i in range(n):
        t = i / (n - 1); p = Vector((sx_ + 0.12 * math.sin(ph + t * 4) * t, sy_ + 0.1 * math.cos(ph + t * 3) * t, sz_ - L * t))
        sp.points[i].co = (*p, 1)
        for _ in range(3 if i > 0 else 0):
            leaf(bm, p + Vector((R.uniform(-0.05, 0.05), R.uniform(-0.05, 0.05), R.uniform(-0.06, 0.06))), R.uniform(0.07, 0.13))
stems.materials.append(VINE); link(bpy.data.objects.new('Vines', stems))
bm_obj('VineLeaves', bm, LEAF, smooth=False)
bm = bmesh.new()
def tuft(x, y, s):
    for _ in range(R.randint(10, 22)):
        a = R.uniform(0, 6.28); lean = R.uniform(0.1, 0.5); h = s * R.uniform(0.5, 1.0); w = 0.012 * s / 0.25
        b0 = Vector((x + R.gauss(0, 0.03), y + R.gauss(0, 0.03), 0.0)); d = Vector((math.cos(a), math.sin(a), 0))
        tip = b0 + d * lean * h + Vector((0, 0, h)); side = Vector((-d.y, d.x, 0)) * w
        bm.faces.new((bm.verts.new(b0 - side), bm.verts.new(b0 + side), bm.verts.new(tip)))
for i in range(90):
    if R.random() < 0.5:   # along the pool rim and column feet
        x, y = R.choice((-1, 1)) * (PX + 0.4 + R.uniform(0, 0.15)), R.uniform(PY0, PY1)
    else:
        x, y = R.choice((-1, 1)) * R.uniform(2.0, 4.3), R.uniform(-3.0, 18.5)
    if abs(x) < PX + 0.37 and PY0 - 0.37 < y < PY1 + 0.37: continue
    tuft(x, y, R.uniform(0.12, 0.32))
bm_obj('Grass', bm, GRASS)

# ================================================================ outside the arch: sunny ground and trees
box('Outside', (60, 40, 0.2), loc=(0, Y1 + 20.7, 0.5), mat=simple_mat('Meadow', lin((0.30, 0.40, 0.14)), 0.9))
TREE = leaf_mat('Tree', (0.10, 0.20, 0.05), (0.22, 0.32, 0.08))
BARK = simple_mat('Bark', lin((0.22, 0.17, 0.12)), 0.9)
for x, y, r_, sz in ((-14, Y1 + 70, 22, 0.35), (16, Y1 + 80, 26, 0.3), (2, Y1 + 95, 30, 0.22)):   # distant hills
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r_)
    hl = bm_obj('Hill', bm, simple_mat('HillGrass', lin((0.42, 0.52, 0.36)), 0.95), smooth=True); hl.location = (x, y, -r_ * (1 - sz) + 0.6); hl.scale = (1.3, 1, 1)
for i in range(16):   # each tree: a trunk and a cluster of lumpy leaf masses
    y = R.uniform(Y1 + 5, Y1 + 34); h = R.uniform(3.5, 6.0)
    x = R.choice((-1, 1)) * R.uniform(0.07 * (y + 2.4) + 0.6, 14)          # keep the middle of the arch view open
    cyl('Trunk', 0.22, h, loc=(x, y, 0.6 + h / 2), seg=10, mat=BARK, r2=0.14)
    bm = bmesh.new()
    for k in range(R.randint(5, 8)):
        rr = R.uniform(1.0, 1.9); c = Vector((x + R.gauss(0, 1.0), y + R.gauss(0, 1.0), 0.6 + h + R.uniform(-0.6, 1.6)))
        bmesh.ops.translate(bm, vec=c, verts=bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rr)['verts'])
    t = bm_obj('TreeCrown', bm, TREE, smooth=True); jitter_verts(t, 0.35, i, 1.4)

# ================================================================ dust: the air in the hall, plus motes caught in the shafts
m, nb, out = new_mat('Dust')
pv = nb.n('VolumePrincipled', Density=0.075, Anisotropy=0.35, Color=lin((0.96, 0.93, 0.88))); nb.l(pv, 0, out, 'Volume')
dom = box('DustVolume', (2 * HX, Y1 - Y0, ZR), loc=(0, (Y0 + Y1) / 2, ZR / 2), mat=m)
bm = bmesh.new(); k = 0
while k < 650:
    p = Vector((R.uniform(-HX + 0.3, HX - 0.3), R.uniform(-1.0, 18.0), R.uniform(0.3, ZR - 0.3)))
    t = (ZR - p.z) / -SUN_D.z; q = p - SUN_D * t
    if not (x0 < q.x < x1 and y0 < q.y < y1): continue
    r = R.uniform(0.006, 0.016)
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.translate(bm, vec=p, verts=res['verts']); k += 1
m, nb, out = new_mat('Mote')
tr = nb.n('BsdfTranslucent', Color=lin((1.0, 0.95, 0.85))); nb.l(tr, 0, out, 'Surface')
bm_obj('Motes', bm, m)

# ================================================================ light: low sun, a warm-to-blue sky
nt, wout = world_nodes()
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sp.outputs['Z'], rp.inputs[0])
rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (*lin((1.0, 0.86, 0.68)), 1)
rp.color_ramp.elements[1].position = 0.5; rp.color_ramp.elements[1].color = (*lin((0.42, 0.6, 0.92)), 1)
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 2.2
nt.links.new(rp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wout.inputs[0])
# soft warm bounce from behind the camera (the sunlit floor further in would light the near end in reality)
fill = light('AREA', (0.0, Y0 + 0.4, 2.4), 120.0, (1.0, 0.82, 0.62), target=(0.0, 3.0, 0.2), size=5.0, name='Bounce'); fill.data.shape = 'RECTANGLE'; fill.data.size_y = 2.0
fill.visible_camera = False
NO_DUST = bpy.data.collections.new('BounceSkipsDust'); NO_DUST.objects.link(dom)   # light linking: everything but the dust receives it
fill.light_linking.receiver_collection = NO_DUST
NO_DUST.collection_objects[0].light_linking.link_state = 'EXCLUDE'
sun = light('SUN', tuple(SUN_FROM), 14.0, (1.0, 0.86, 0.66), target=tuple(SUN_TO), angle=1.2, name='Sun')

camera((0.3, -2.4, 1.25), (-0.2, 18.0, 3.6), lens=22)
render('ruins', dict(bloom=(0.82, 0.5), exposure=1.4, vignette=0.2, grade={'sat': 1.05, 'punch': 0.45}))
