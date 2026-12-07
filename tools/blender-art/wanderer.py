"""Project Wanderer key art. The trees, rocks, iron veins and bushes stand exactly where the project's
WorldGenerator.cs puts them for a seed (pw_gen.py re-runs it with Unity's Xorshift128 Random); the low-poly
models, terrain, camp and lighting are stylised. Sun angle comes from DayNightController.cs.
  MODE=hero  : 07:00 sunrise from the player start, chest + campfire placed at camp      -> wanderer_hero
  MODE=chest : the open chest close-up that the inventory/chest UI is laid over          -> wanderer_chest
  MODE=seed SEED=n : orthographic diorama of the generated world for one seed (10:00) -> wanderer_seed<n>
Usage: python wanderer.py W H SAMPLES   (with MODE / SEED in the environment)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import wood_mat, iron_mat, lin
from pw_gen import generate

CHEST_EL, CHEST_D, CHEST_AZ, CHEST_UP = (float(v) for v in os.environ.get('CHESTCAM', '42,5.2,-14,0.3').split(','))
MODE = os.environ.get('MODE', 'hero'); SEED = int(os.environ.get('SEED', '12345'))
W, H_, S = args()
reset(); sc = setup(W, H_, S)
R = random.Random(7)
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- sun (DayNightController: Euler(t/24*360 - 90, 170, 0))
HOUR = 10.0 if MODE == 'seed' else 7.0
pitch = math.radians(HOUR / 24 * 360 - 90); yaw = math.radians(170)
fwd_u = (math.sin(yaw) * math.cos(pitch), -math.sin(pitch), math.cos(yaw) * math.cos(pitch))   # Unity light forward
SUN = -Vector((fwd_u[0], fwd_u[2], fwd_u[1])).normalized()                                       # Blender, towards the sun
print('sun dir', SUN, 'elev', math.degrees(math.asin(SUN.z)))

# ---------------------------------------------------------------- terrain
CAMP = Vector((0.4, -9.2))
def ground(x, y):
    h = 0.32 * noise.noise(Vector((x * 0.045, y * 0.045, 1.3))) + 0.1 * noise.noise(Vector((x * 0.21, y * 0.21, 4.1)))
    if MODE == 'seed': return h
    r = max(abs(x), abs(y))
    h += sm((r - 56) / 70) * (6 + 8 * noise.noise(Vector((x * 0.013, y * 0.013, 2.2))))
    rid = noise.ridged_multi_fractal(Vector((x * 0.0045, y * 0.0045, 1.7)), 0.9, 2.1, 5, 1.0, 2.0)
    h += sm((r - 170) / 230) * (22 + 30 * rid)
    return h

def axis_positions(inner, step, outer, grow):
    xs = [0.0]; s = step; x = 0.0
    while x < outer:
        x += s
        if x > inner: s *= grow
        xs.append(x)
    return sorted(set([-v for v in xs] + xs))

def grass_col(x, y, z, nz):
    n1 = noise.noise(Vector((x * 0.04, y * 0.04, 9.0))); n2 = noise.noise(Vector((x * 0.15, y * 0.15, 3.0)))
    if nz < 0.7 and z > 3: c = (0.47, 0.45, 0.42) if n1 > -0.1 else (0.4, 0.38, 0.37)
    elif z > 34 + 6 * n1: c = (0.62, 0.6, 0.6)
    elif z > 18: c = (0.36, 0.44, 0.3)
    elif n1 > (0.45 if MODE == 'seed' else 0.32): c = (0.6, 0.66, 0.3) if MODE != 'seed' else (0.52, 0.66, 0.28)
    elif n2 > 0.25: c = (0.46, 0.62, 0.26)
    else: c = (0.4, 0.58, 0.24)
    if MODE != 'seed':
        d = (Vector((x, y)) - CAMP).length
        if d < 3.2: c = tuple(a * (1 - sm((3.2 - d) / 1.6)) + b * sm((3.2 - d) / 1.6) for a, b in zip(c, (0.42, 0.33, 0.22)))
    k = R.uniform(0.92, 1.06)
    return tuple(min(1, v * k) for v in c)

mat_v, nb, out = new_mat('VCol')
attr = nb.n('Attribute', _attribute_name='Col', _attribute_type='GEOMETRY')
vn = nb.noise(3.0, 6, 0.6); vcol = nb.mix(nb.maprange((vn, 'Fac'), 0.3, 0.7, 0.0, 1.0), (attr, 'Color'), nb.mix(0.25, (attr, 'Color'), lin((0.3, 0.25, 0.15)), 'MULTIPLY'))
principled(nb, out, Base__Color=vcol, Roughness=0.9, Normal=nb.bump((nb.noise(14.0, 4, 0.6), 'Fac'), 0.12, 0.02))

def finish_obj(name, Vl, Fl, cols, mat=mat_v):
    ob = mesh_obj(name, Vl, Fl, mat)
    ca = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'FACE')
    flat = []
    for c in cols: flat += [*lin(c), 1.0]
    ca.data.foreach_set('color', flat)
    return ob

if MODE == 'seed': xs = axis_positions(54, 2.0, 54, 1.0); xs = [max(-54, min(54, v)) for v in xs]; xs = sorted(set(xs))
else: xs = axis_positions(60, 1.5, 900, 1.13)
TV, TF, grid = [], [], []
N = len(xs)
for j, y in enumerate(xs):
    row = []
    for i, x in enumerate(xs):
        jx = jy = 0.0
        if 0 < i < N - 1 and 0 < j < N - 1:
            dx = (xs[i + 1] - xs[i - 1]) / 2; dy = (xs[j + 1] - xs[j - 1]) / 2
            jx, jy = R.uniform(-.3, .3) * dx, R.uniform(-.3, .3) * dy
        row.append(len(TV)); TV.append((x + jx, y + jy, ground(x + jx, y + jy)))
    grid.append(row)
for j in range(N - 1):
    for i in range(N - 1):
        a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
        TF += [(a, b, c), (a, c, d)] if R.random() < .5 else [(a, b, d), (b, c, d)]
def face_cols(Vl, Fl, fn):
    out = []
    for f in Fl:
        p = [Vector(Vl[i]) for i in f]; n = (p[1] - p[0]).cross(p[2] - p[0]); n.normalize()
        c = sum(p, Vector()) / len(p); out.append(fn(c.x, c.y, c.z, abs(n.z)))
    return out
finish_obj('Terrain', TV, TF, face_cols(TV, TF, grass_col))

if MODE == 'seed':   # diorama skirt: soil and stone layers under the tile
    SV, SF, SC = [], [], []
    E = 54.0; edge = [(x, -E) for x in xs] + [(E, y) for y in xs[1:]] + [(x, E) for x in reversed(xs[:-1])] + [(-E, y) for y in reversed(xs[1:-1])]
    layers = [(0, None), (-1.6, (0.42, 0.3, 0.2)), (-4.0, (0.33, 0.24, 0.17)), (-7.5, (0.36, 0.35, 0.34))]
    for k in range(len(edge)):
        (x0, y0), (x1, y1) = edge[k], edge[(k + 1) % len(edge)]
        top0, top1 = ground(x0, y0), ground(x1, y1)
        for (za, _), (zb, col) in zip(layers[:-1], layers[1:]):
            a0 = top0 if za == 0 else za; a1 = top1 if za == 0 else za
            o = len(SV); SV += [(x0, y0, a0), (x1, y1, a1), (x1, y1, zb), (x0, y0, zb)]
            SF.append((o, o + 3, o + 2, o + 1)); SC.append(tuple(min(1, c * R.uniform(0.9, 1.08)) for c in col))
    finish_obj('Skirt', SV, SF, SC)

# ---------------------------------------------------------------- low-poly builders (one mesh, per-face colour)
PV, PF, PC = [], [], []
def add(verts, faces, col, M):
    o = len(PV)
    vw = [tuple(M @ Vector(v)) for v in verts]; PV.extend(vw)
    for f in faces:
        PF.append(tuple(i + o for i in f))
        if callable(col):
            p = [Vector(vw[i]) for i in f]; n = (p[1] - p[0]).cross(p[2] - p[0])
            if n.length > 0: n.normalize()
            PC.append(col(n))
        else: PC.append(col)
def cone(rr, r, h, z0, seg, M, col, r2=0.0):
    ph = rr.uniform(0, 6.28)
    vs = [(r * math.cos(ph + 2 * math.pi * i / seg), r * math.sin(ph + 2 * math.pi * i / seg), z0) for i in range(seg)]
    if r2 > 0: vs += [(r2 * math.cos(ph + 2 * math.pi * i / seg), r2 * math.sin(ph + 2 * math.pi * i / seg), z0 + h) for i in range(seg)]
    else: vs.append((rr.uniform(-.05, .05) * r, rr.uniform(-.05, .05) * r, z0 + h))
    fs = [((i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) if r2 > 0 else (i, (i + 1) % seg, seg)) for i in range(seg)]
    fs.append(tuple(range(seg))[::-1])
    add(vs, fs, col, M)
def ico(rr, r, M, col, jit=0.18, sub=1, flat=1.0, off=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    vs = [(off[0] + v.co.x * (1 + rr.uniform(-jit, jit)), off[1] + v.co.y * (1 + rr.uniform(-jit, jit)), off[2] + v.co.z * flat * (1 + rr.uniform(-jit, jit))) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    add(vs, fs, col, M)
def shade(base, k=0.07, top=1.12, side=0.9, rr=None):
    rr = rr or R
    def f(n):
        t = top if n.z > 0.55 else (side if n.z > -0.2 else side * 0.85)
        m = t * rr.uniform(1 - k, 1 + k); return tuple(min(1, c * m) for c in base)
    return f

LEAF = [(0.24, 0.5, 0.18), (0.3, 0.56, 0.2), (0.38, 0.6, 0.2), (0.2, 0.44, 0.17)]
PINE = [(0.13, 0.34, 0.2), (0.16, 0.38, 0.21), (0.11, 0.3, 0.19)]
BARK = (0.33, 0.22, 0.14)
ORE_V, ORE_F, ORE_C = [], [], []
def tree(x, y, yawr, rr):
    z = ground(x, y) - 0.15; s = rr.uniform(0.85, 1.2)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yawr, 4, 'Z') @ Matrix.Scale(s, 4)
    if rr.random() < 0.68:
        cone(rr, 0.3, 3.4, -0.2, 6, M, shade(BARK, rr=rr), r2=0.17)
        for k in range(2): cone(rr, 0.09, 1.3, 0, 5, M @ Matrix.Translation((0, 0, 2.2 + k * 0.5)) @ Matrix.Rotation(0.9, 4, 'X' if k else 'Y'), shade(BARK, rr=rr), r2=0.05)
        g = rr.choice(LEAF)
        for k in range(rr.randint(3, 4)):
            a = rr.uniform(0, 6.28); d = rr.uniform(0.3, 0.9) if k else 0.0
            ico(rr, rr.uniform(1.5, 2.1) if k else 2.2, M, shade(tuple(c * rr.uniform(0.9, 1.1) for c in g), 0.08, 1.18, 0.88, rr), 0.2, 1, 0.82,
                (d * math.cos(a), d * math.sin(a), rr.uniform(3.9, 4.8) if k else 4.3))
    else:
        cone(rr, 0.24, 1.6, -0.2, 6, M, shade(BARK, rr=rr), r2=0.16)
        g = rr.choice(PINE)
        for k, (r, h) in enumerate(((2.2, 2.8), (1.75, 2.5), (1.3, 2.2), (0.85, 1.9))):
            cone(rr, r * rr.uniform(0.92, 1.06), h, 1.3 + k * 1.35, 7, M, shade(g, 0.08, 1.15, 0.9, rr))
def rock(x, y, yawr, rr, iron=False):
    z = ground(x, y) - 0.2; s = rr.uniform(0.9, 1.25) * (1.25 if MODE == 'seed' else 1.0)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yawr, 4, 'Z') @ Matrix.Scale(s, 4)
    base = (0.36, 0.34, 0.33) if iron else ((0.53, 0.52, 0.52) if MODE == 'seed' else (0.64, 0.58, 0.5))   # warmer stone against the blue skylight
    R0 = rr.uniform(1.0, 1.3)
    ico(rr, R0, M, shade(base, 0.08, 1.15, 0.86, rr), 0.24, 1, 0.66, (0, 0, 0.25))
    ico(rr, R0 * 0.55, M, shade(base, 0.08, 1.15, 0.86, rr), 0.25, 1, 0.7, (R0 * 0.85, R0 * 0.35, 0.1))
    if rr.random() < 0.6: ico(rr, R0 * 0.35, M, shade(base, 0.08, 1.1, 0.86, rr), 0.3, 0, 0.8, (-R0 * 0.8, -R0 * 0.5, 0.05))
    if iron:
        for k in range(rr.randint(7, 10)):
            a = rr.uniform(0, 6.28); el = rr.uniform(0.15, 1.2)
            p = Vector((math.cos(a) * math.cos(el) * R0 * 0.95, math.sin(a) * math.cos(el) * R0 * 0.95, 0.25 + math.sin(el) * R0 * 0.66))
            r = rr.uniform(0.14, 0.27)
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=0, radius=r)
            o = len(ORE_V)
            for v in bm.verts: ORE_V.append(tuple(M @ (p + Vector((v.co.x * rr.uniform(.7, 1.3), v.co.y * rr.uniform(.7, 1.3), v.co.z * rr.uniform(.7, 1.3))))))
            for f in bm.faces: ORE_F.append(tuple(o + v.index for v in f.verts))
            bm.free()
def bush(x, y, yawr, rr):
    z = ground(x, y) - 0.1
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yawr, 4, 'Z') @ Matrix.Scale(rr.uniform(0.9, 1.2) * (1.25 if MODE == 'seed' else 1.0), 4)
    g = (0.2, 0.4, 0.16)
    pts = []
    for k in range(rr.randint(3, 5)):
        a = rr.uniform(0, 6.28); d = rr.uniform(0.2, 0.7) if k else 0
        p = (d * math.cos(a), d * math.sin(a), rr.uniform(0.35, 0.6)); r = rr.uniform(0.55, 0.85); pts.append((p, r))
        ico(rr, r, M, shade(tuple(c * rr.uniform(0.9, 1.12) for c in g), 0.1, 1.2, 0.85, rr), 0.22, 1, 0.78, p)
    for k in range(rr.randint(8, 13)):
        p, r = rr.choice(pts); a = rr.uniform(0, 6.28); el = rr.uniform(0.0, 1.0)
        q = (p[0] + math.cos(a) * math.cos(el) * r * 0.95, p[1] + math.sin(a) * math.cos(el) * r * 0.95, p[2] + math.sin(el) * r * 0.74)
        ico(rr, 0.075, M, (0.72, 0.08, 0.1), 0.1, 0, 1.0, q)

GEN = generate(SEED)
for idx, (kind, ux, uz, uyaw) in enumerate(GEN):
    rr = random.Random(SEED * 1000 + idx); yr = math.radians(-uyaw)
    if kind == 'tree': tree(ux, uz, yr, rr)
    elif kind == 'rock': rock(ux, uz, yr, rr)
    elif kind == 'iron': rock(ux, uz, yr, rr, iron=True)
    else: bush(ux, uz, yr, rr)
counts = {k: sum(1 for g in GEN if g[0] == k) for k in ('tree', 'rock', 'iron', 'bush')}
print('generated', len(GEN), counts)

m_ore, nb, out = new_mat('Ore')
n = nb.noise(30.0, 4, 0.6)
pb = principled(nb, out, Base__Color=nb.mix((n, 'Fac'), lin((0.78, 0.4, 0.14)), lin((0.95, 0.58, 0.22))), Metallic=0.55, Roughness=0.38)
m_ore.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*lin((1.0, 0.5, 0.15)), 1); m_ore.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
if ORE_V: mesh_obj('IronOre', ORE_V, ORE_F, m_ore)

# ---------------------------------------------------------------- camp: chest + campfire (placed items, Chest / Campfire item data)
WOOD = wood_mat('ChestWood', (0.3, 0.17, 0.08), (0.52, 0.33, 0.17), 'X', 9.0, worn=(0.6, 0.46, 0.3), grain_mix=0.45, bump=0.08)
WOOD_D = wood_mat('ChestWoodIn', (0.2, 0.11, 0.05), (0.32, 0.2, 0.1), 'X', 9.0, grain_mix=0.4, bump=0.06)
IRON = iron_mat('ChestIron')
BRASS = simple_mat('Brass', lin((0.82, 0.62, 0.3)), 0.35, 1.0)
LOGM = wood_mat('Log', (0.24, 0.16, 0.1), (0.38, 0.27, 0.17), 'Z', 22.0, bump=0.2)
def parent(ob, par): ob.parent = par; return ob
def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; return e

def chest(loc, yaw_deg, lid_deg, contents=False):
    CW, CD, CH = 0.92, 0.56, 0.48
    root = empty('Chest', loc, (0, 0, yaw_deg))
    for k in range(3):   # planks, front/back/sides, slight gaps and offsets
        z = 0.03 + k * (CH - 0.03) / 3 + (CH - 0.03) / 6; hz = (CH - 0.03) / 3 - 0.012
        parent(box('Plank', (CW, 0.04, hz), (R.uniform(-.004, .004), -CD / 2 + 0.02, z), WOOD, 0.008), root)
        parent(box('Plank', (CW, 0.04, hz), (0, CD / 2 - 0.02, z), WOOD, 0.008), root)
        for sx in (-1, 1): parent(box('Plank', (0.04, CD - 0.08, hz), (sx * (CW / 2 - 0.02), 0, z), WOOD, 0.008), root)
    parent(box('Floor', (CW - 0.06, CD - 0.06, 0.04), (0, 0, 0.05), WOOD_D, 0.004), root)
    parent(box('Inner', (CW - 0.085, CD - 0.085, CH - 0.06), (0, 0, CH / 2 + 0.02), WOOD_D, 0.0), root).scale = (1, 1, 1)
    bpy.data.objects['Inner'].hide_render = True
    for sx in (-1, 1):
        for sy in (-1, 1):
            parent(box('Corner', (0.07, 0.07, CH + 0.01), (sx * (CW / 2 - 0.022), sy * (CD / 2 - 0.022), CH / 2), IRON, 0.006), root)
        parent(box('Band', (0.06, CD + 0.012, 0.035), (sx * CW * 0.27, 0, 0.02), IRON, 0.004), root)
        for sy in (-1, 1): parent(box('Band', (0.06, 0.012, CH), (sx * CW * 0.27, sy * (CD / 2 + 0.002), CH / 2), IRON, 0.003), root)
    for x in (-CW * 0.27, CW * 0.27):
        for z in (0.08, CH - 0.06):
            for sy in (-1, 1): parent(cyl('Rivet', 0.011, 0.01, (x, sy * (CD / 2 + 0.009), z), 10, IRON, rot=(90, 0, 0)), root)
    hinge = parent(empty('Hinge', (0, CD / 2 - 0.01, CH)), root); hinge.rotation_euler.x = math.radians(-lid_deg)
    LT = 0.13
    for k in range(4):   # lid boards
        parent(box('LidBoard', (CW + 0.01, (CD + 0.02) / 4 - 0.008, LT), (0, -CD / 2 + 0.01 - (k + 0.5) * (CD + 0.02) / 4 + CD / 2 - 0.01 + 0.0, LT / 2), WOOD, 0.012), hinge)
    for o in [c for c in hinge.children if c.name.startswith('LidBoard')]: o.location.y -= CD / 2 - 0.01 - (CD + 0.02) / 2 + 0.0
    for sx in (-1, 1):
        parent(box('LidBand', (0.065, CD + 0.03, LT + 0.012), (sx * CW * 0.27, -CD / 2 + 0.01, LT / 2), IRON, 0.005), hinge)
        parent(box('LidCorner', (0.075, CD + 0.03, 0.05), (sx * (CW / 2 - 0.02), -CD / 2 + 0.01, LT - 0.02), IRON, 0.005), hinge)
    parent(box('Hasp', (0.09, 0.02, 0.12), (0, -CD - 0.005, LT * 0.3), BRASS, 0.006), hinge)
    parent(box('LockPlate', (0.12, 0.02, 0.1), (0, -CD / 2 - 0.006, CH - 0.07), BRASS, 0.006), root)
    parent(cyl('Keyhole', 0.012, 0.01, (0, -CD / 2 - 0.017, CH - 0.07), 12, simple_mat('Hole', (0.01, 0.01, 0.01), 0.8), rot=(90, 0, 0)), root)
    if contents:
        rr = random.Random(5); RZ = 0.15
        parent(box('FalseFloor', (CW - 0.09, CD - 0.09, 0.02), (0, 0, RZ + 0.04), WOOD_D, 0.002), root)
        for k, (x, z, rz) in enumerate(((-0.2, 0.13, 4), (-0.18, 0.25, -6), (-0.05, 0.14, 2))):   # Wood
            parent(cyl('Wood', 0.065, 0.42, (x - 0.02, -0.03 + k * 0.08, z + RZ), 9, LOGM, rot=(0, 90, rz)), root)
        STONE = simple_mat('StoneItem', lin((0.55, 0.55, 0.56)), 0.85)
        for k in range(5):   # Stone
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.05, 0.075))
            for v in bm.verts: v.co *= rr.uniform(0.8, 1.2); v.co.z *= 0.75
            o = parent(bm_obj('Stone', bm, STONE), root); o.location = (0.12 + (k % 3) * 0.095 + rr.uniform(-.02, .02), -0.13 + (k // 3) * 0.12, 0.12 + (k // 3) * 0.03 + RZ)
        for k in range(3):   # Iron Ore
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.06)
            for v in bm.verts: v.co *= rr.uniform(0.75, 1.25)
            o = parent(bm_obj('IronOreItem', bm, m_ore), root); o.location = (0.18 + k * 0.08, 0.13 + rr.uniform(-.02, .02), 0.12 + RZ)
        FIB = simple_mat('Fiber', lin((0.62, 0.62, 0.32)), 0.75)
        for k in range(14):   # Fiber bundle
            a = rr.uniform(0, 6.28); d = rr.uniform(0, 0.04)
            parent(cyl('Fiber', 0.007, 0.34, (0.0 + d * math.cos(a), 0.15 + d * math.sin(a), 0.16 + RZ + d * math.sin(a) * 0.5), 5, FIB, rot=(0, 90 + rr.uniform(-6, 6), 12 + rr.uniform(-6, 6))), root)
        parent(cyl('Tie', 0.048, 0.025, (0.0, 0.15, 0.16 + RZ), 14, simple_mat('Twine', lin((0.45, 0.32, 0.18)), 0.8), rot=(0, 90, 12)), root)
    return root

def campfire(c):
    rr = random.Random(11); x0, y0 = c; z0 = ground(x0, y0)
    STN = simple_mat('FireStone', lin((0.5, 0.49, 0.48)), 0.85)
    for k in range(10):
        a = 2 * math.pi * k / 10 + rr.uniform(-.1, .1)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.15, 0.2))
        for v in bm.verts: v.co.x *= rr.uniform(0.8, 1.3); v.co.z *= 0.7
        o = bm_obj('FireStone', bm, STN); o.location = (x0 + 0.62 * math.cos(a), y0 + 0.62 * math.sin(a), z0 + 0.05); o.rotation_euler.z = a
    box('Ash', (0.9, 0.9, 0.02), (x0, y0, z0 + 0.0), simple_mat('Ash', lin((0.1, 0.09, 0.085)), 0.95), 0.0).rotation_euler.z = 0.4
    for k in range(5):   # teepee logs
        a = 2 * math.pi * k / 5 + 0.3
        o = cyl('FireLog', 0.055, 0.85, (x0 + 0.2 * math.cos(a), y0 + 0.2 * math.sin(a), z0 + 0.28), 8, LOGM)
        o.rotation_euler = (0, math.radians(-36), a); o.rotation_mode = 'ZYX'; o.rotation_euler = (0, math.radians(-36), a)
    fm, nb, out = new_mat('Flame')
    tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Generated', sep, 0)
    col = nb.ramp((sep, 'Z'), [(0.0, lin((1.0, 0.85, 0.45))), (0.55, lin((1.0, 0.45, 0.08))), (1.0, lin((0.8, 0.18, 0.03)))])
    e = nb.n('Emission', Strength=14.0); nb.set(e, 'Color', col)
    tr = nb.n('BsdfTransparent'); mx = nb.n('MixShader')
    nb.set(mx, 'Fac', nb.maprange((sep, 'Z'), 0.6, 1.0, 1.0, 0.25)); nb.l(tr, 0, mx, 1); nb.l(e, 0, mx, 2); nb.l(mx, 0, out, 'Surface')
    for k, (r, h, dx, dy) in enumerate(((0.2, 0.75, 0, 0), (0.13, 0.55, 0.1, 0.06), (0.12, 0.5, -0.09, -0.05), (0.09, 0.42, 0.02, -0.11))):
        o = cyl('Flame', r, h, (x0 + dx, y0 + dy, z0 + 0.12 + h / 2), 7, fm, r2=0.01, smooth=False)
        o.rotation_euler = (rr.uniform(-.12, .12), rr.uniform(-.12, .12), rr.uniform(0, 6))
        o.visible_shadow = False
    em = simple_mat('Ember', (0, 0, 0), 0.9); p = em.node_tree.nodes['Principled BSDF']
    p.inputs['Emission Color'].default_value = (*lin((1.0, 0.35, 0.05)), 1); p.inputs['Emission Strength'].default_value = 6.0
    for k in range(14):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=0, radius=0.03)
        o = bm_obj('Ember', bm, em); a = rr.uniform(0, 6.28); d = rr.uniform(0, 0.3); o.location = (x0 + d * math.cos(a), y0 + d * math.sin(a), z0 + 0.03)
    light('POINT', (x0, y0, z0 + 0.55), 220, (1.0, 0.55, 0.22), size=0.25, name='Campfire')
    # log seat
    o = cyl('LogSeat', 0.2, 1.4, (x0 + 1.7, y0 - 0.9, z0 + 0.17), 10, LOGM, rot=(0, 90, 25))

# ---------------------------------------------------------------- sky
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); nrm = nb.n('VectorMath', _operation='NORMALIZE'); nb.l(tc, 'Generated', nrm, 0)
sep = nb.n('SeparateXYZ'); nb.l(nrm, 'Vector', sep, 0)
dS = nb.n('VectorMath', _operation='DOT_PRODUCT'); nb.l(nrm, 'Vector', dS, 0); nb.set(dS, 1, tuple(SUN))
if MODE == 'seed':
    grad = nb.ramp(nb.maprange((sep, 'Z'), -0.2, 0.9), [(0.0, lin((0.62, 0.66, 0.7))), (0.2, lin((0.78, 0.86, 0.95))), (1.0, lin((0.36, 0.56, 0.86)))])
    halo = nb.math('POWER', nb.maprange((dS, 'Value'), 0.7, 1.0), 4.0)
    sky = nb.mix(nb.math('MULTIPLY', halo, 0.8), grad, lin((1.0, 0.95, 0.85)), 'ADD')
    bgl = nb.n('Background', Strength=1.0); nb.set(bgl, 'Color', sky)
    bgc = nb.n('Background', Strength=1.0); nb.set(bgc, 'Color', lin((0.075, 0.085, 0.11)))
    lp = nb.n('LightPath'); mx = nb.n('MixShader'); nb.l(lp, 'Is Camera Ray', mx, 'Fac'); nb.l(bgl, 0, mx, 1); nb.l(bgc, 0, mx, 2); nb.l(mx, 0, wout, 'Surface')
else:
    zz = (sep, 'Z')
    grad = nb.ramp(nb.maprange(zz, -0.15, 0.85), [(0.0, lin((0.55, 0.5, 0.48))), (0.15, lin((0.98, 0.74, 0.55))), (0.2, lin((0.96, 0.82, 0.7))),
                                                   (0.34, lin((0.6, 0.72, 0.88))), (0.6, lin((0.38, 0.56, 0.84))), (1.0, lin((0.22, 0.38, 0.72)))])
    near_h = nb.maprange(zz, 0.45, 0.0, 0.35, 1.0)
    halo = nb.math('MULTIPLY', nb.math('POWER', nb.maprange((dS, 'Value'), 0.55, 1.0), 3.0), near_h)
    sky = nb.mix(nb.math('MULTIPLY', halo, 1.4), grad, lin((1.0, 0.62, 0.32)), 'ADD')
    core = nb.math('POWER', nb.maprange((dS, 'Value'), 0.985, 1.0), 6.0)
    sky = nb.mix(nb.math('MULTIPLY', core, 6.0), sky, lin((1.0, 0.8, 0.55)), 'ADD')
    disc = nb.maprange((dS, 'Value'), 0.99984, 0.99992)
    sky = nb.mix(nb.math('MULTIPLY', disc, 60.0), sky, lin((1.0, 0.9, 0.72)), 'ADD')
    bg = nb.n('Background', Strength=1.0); nb.set(bg, 'Color', sky); nb.l(bg, 0, wout, 'Surface')

sun_col = (1.0, 0.93, 0.82) if MODE == 'seed' else (1.0, 0.74, 0.5)
light('SUN', tuple(SUN * 60), 4.2 if MODE == 'seed' else 3.6, sun_col, target=(0, 0, 0), angle=1.8)   # shines along -SUN

def clouds(n, rng, near_sun=True):
    cm, nb, out = new_mat('Cloud')
    b = nb.n('BsdfPrincipled', Base__Color=lin((1.0, 0.97, 0.95)), Roughness=1.0)
    nb.set(b, 'Emission Color', lin((0.95, 0.68, 0.58))); nb.set(b, 'Emission Strength', 0.28); nb.l(b, 'BSDF', out, 'Surface')
    for k in range(n):
        az = math.atan2(SUN.x, SUN.y) + rng.uniform(-1.1, 1.1); dist = rng.uniform(420, 900); el = rng.uniform(0.05, 0.2)
        cx, cy, cz = dist * math.sin(az), dist * math.cos(az), dist * math.tan(el)
        for _ in range(rng.randint(4, 8)):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(14, 30))
            for v in bm.verts: v.co *= rng.uniform(0.85, 1.15)
            o = bm_obj('Cloud', bm, cm); o.location = (cx + rng.uniform(-45, 45), cy + rng.uniform(-25, 25), cz + rng.uniform(-6, 8)); o.scale = (1.9, 1.3, 0.55)
            o.visible_shadow = False

def scatter_grass(cam_p, heading, spread, n, dmax, avoid=()):
    GV, GF, GC = [], [], []
    rg = random.Random(17)
    for k in range(n):
        d = 1.6 + dmax * rg.random() ** 1.3; a = math.radians(heading + rg.uniform(-spread, spread))
        x, y = cam_p.x + d * math.sin(a), cam_p.y + d * math.cos(a)
        if (Vector((x, y)) - CAMP).length < 2.4 or any((Vector((x, y)) - Vector(c)).length < r for c, r in avoid): continue
        z = ground(x, y); col = rg.choice([(0.46, 0.64, 0.24), (0.56, 0.7, 0.28), (0.66, 0.72, 0.32), (0.38, 0.58, 0.22)])
        for b in range(3):
            th = rg.uniform(0, 6.28); h = rg.uniform(0.1, 0.26) * (0.7 + 0.3 * min(1, d / 8)); w = 0.028; lean = rg.uniform(-0.12, 0.12)
            o = len(GV)
            GV += [(x - w * math.cos(th), y - w * math.sin(th), z - 0.02), (x + w * math.cos(th), y + w * math.sin(th), z - 0.02),
                   (x + lean * math.sin(th), y - lean * math.cos(th), z + h)]
            GF.append((o, o + 1, o + 2)); GC.append(tuple(min(1, c * rg.uniform(0.88, 1.1)) for c in col))
    for k in range(n // 22):
        d = 1.5 + dmax * 0.7 * rg.random() ** 1.4; a = math.radians(heading + rg.uniform(-spread, spread))
        x, y = cam_p.x + d * math.sin(a), cam_p.y + d * math.cos(a)
        if (Vector((x, y)) - CAMP).length < 2.4: continue
        z = ground(x, y) + rg.uniform(0.14, 0.3)
        col = rg.choice([(0.98, 0.95, 0.85), (0.98, 0.85, 0.3), (0.72, 0.55, 0.9)])
        o = len(GV); r = 0.045
        GV += [(x + r * math.cos(2 * math.pi * i / 5), y + r * math.sin(2 * math.pi * i / 5), z) for i in range(5)]; GF.append(tuple(range(o, o + 5))); GC.append(col)
    for k in range(140):   # pebbles and twigs on the camp's dirt patch
        a = rg.uniform(0, 6.28); d = 0.9 + 2.0 * rg.random() ** 0.7
        x, y = CAMP.x + d * math.cos(a), CAMP.y + d * math.sin(a); z = ground(x, y)
        o = len(GV); r = rg.uniform(0.015, 0.045); seg = 5
        GV += [(x + r * math.cos(2 * math.pi * i / seg + a), y + r * 0.8 * math.sin(2 * math.pi * i / seg + a), z + 0.004) for i in range(seg)] + [(x, y, z + r * 0.7)]
        GF += [(o + i, o + (i + 1) % seg, o + seg) for i in range(seg)]
        c = rg.choice([(0.5, 0.49, 0.47), (0.6, 0.58, 0.55), (0.42, 0.36, 0.3)]); GC += [c] * seg
    gm, nb, out = new_mat('Grass')
    at = nb.n('Attribute', _attribute_name='Col', _attribute_type='GEOMETRY')
    p = nb.n('BsdfPrincipled', Roughness=0.7); nb.set(p, 'Base Color', (at, 'Color'))
    t = nb.n('BsdfTranslucent'); nb.set(t, 'Color', (at, 'Color')); mx = nb.n('MixShader', Fac=0.35)
    nb.l(p, 'BSDF', mx, 1); nb.l(t, 0, mx, 2); nb.l(mx, 0, out, 'Surface')
    finish_obj('Grass', GV, GF, GC, gm)

# ---------------------------------------------------------------- shots
if MODE == 'hero':
    chest((-1.75, -8.4, ground(-1.75, -8.4) + 0.0), -14, 0)
    campfire((CAMP.x + 0.6, CAMP.y - 0.6))
    clouds(11, random.Random(3))
    scatter_grass(Vector((-0.4, -16.6)), 6, 42, 8000, 45)
    finish_obj('Generated', PV, PF, PC)
    camera((-0.4, -16.6, 2.25), (2.6, 14.0, 1.2), lens=24, fstop=5.6, focus=7.6)
    render('wanderer_hero', dict(fog=((0.95, 0.8, 0.68), 0, 1, 18, 1300, 1), bloom=(0.85, 0.55), exposure=0.2, vignette=0.16,
                                  grade={'sat': 1.06, 'punch': 0.45}), grain=0.01, ca=0.7)
elif MODE == 'chest':
    cpos = (-1.75, -8.4)
    chest((cpos[0], cpos[1], ground(*cpos)), -90, 108, contents=True)   # front faces -x, sun from the left
    campfire((CAMP.x + 0.6, CAMP.y - 0.6))
    clouds(9, random.Random(3))
    scatter_grass(Vector((cpos[0] - 3.4, cpos[1] - 0.6)), 80, 40, 6000, 26, avoid=((cpos, 0.75),))
    finish_obj('Generated', PV, PF, PC)
    c = Vector((cpos[0], cpos[1], ground(*cpos) + 0.3))
    el = math.radians(CHEST_EL); dist = CHEST_D; az = math.radians(CHEST_AZ)
    cp = c + Vector((-math.cos(el) * math.cos(az), -math.cos(el) * math.sin(az), math.sin(el))) * dist
    cam = camera(tuple(cp), tuple(c + Vector((0, 0, CHEST_UP))), lens=34, fstop=2.8)
    cam.data.dof.focus_distance = (Vector(cam.location) - c).length
    light('AREA', tuple(c + Vector((-1.6, -0.9, 2.2))), 70, (1.0, 0.9, 0.8), target=tuple(c), size=1.6, name='ChestFill')   # soft fill so the contents read
    render('wanderer_chest', dict(fog=((0.95, 0.8, 0.68), 0, 1, 10, 900, 1), bloom=(0.85, 0.5), exposure=0.1, vignette=0.2,
                                   grade={'sat': 1.05, 'punch': 0.4}), grain=0.01, ca=0.6)
else:
    finish_obj('Generated', PV, PF, PC)
    cd = bpy.data.cameras.new('Cam'); cd.type = 'ORTHO'; cd.ortho_scale = 146; cd.clip_end = 3000
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam)
    az, el = math.radians(-163), math.radians(58)
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    cam.location = d * 400 + Vector((0, 0, -4)); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    render('wanderer_seed%d' % SEED, dict(bloom=(0.9, 0.2), exposure=0.0, vignette=0.0, grade={'sat': 1.05, 'punch': 0.35}), grain=0.006, ca=0.0)
    import json; json.dump(counts, open(os.path.join(OUT, 'wanderer_seed%d.json' % SEED), 'w'))
