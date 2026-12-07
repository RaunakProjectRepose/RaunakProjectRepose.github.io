"""Low-poly lake valley at golden hour. Flat-shaded faces, per-face colour, hand-made irregularities."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *

W, H_, S = args()
reset(); sc = setup(W, H_, S)
R = random.Random(21)
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def lin(c): return tuple((x ** 2.2) for x in c)

PEAKS = [(14, 128, 50, 24), (-30, 148, 42, 27), (48, 150, 36, 25), (-64, 118, 26, 20), (-2, 175, 34, 30)]
CABIN = (-15.5, -1.5)
def height(x, y):
    p = Vector((x * 0.035, y * 0.035, 0.3))
    h = 1.3 + noise.fractal(p, 1.0, 2.0, 4) * 2.2
    d = ((x - 2) / 36) ** 2 + ((y - 19) / 30) ** 2
    h -= 7.8 * sm((1 - d) * 1.6)
    h += sm((abs(x) - 20) / 38) * (9 + 7 * noise.noise(Vector((x * 0.03, y * 0.03, 3.1))))
    m = sm((y - 55) / 75)
    ridge = noise.ridged_multi_fractal(Vector((x * 0.016, y * 0.016, 1.7)), 0.9, 2.1, 5, 1.0, 2.0)
    h += m * (ridge * 9 + 4)
    for px, py, ph, pr in PEAKS:
        r2 = ((x - px) ** 2 + (y - py) ** 2) / pr ** 2
        h += ph * math.exp(-r2) * (0.85 + 0.15 * ridge)
    h += sm((-12 - y) / 12) * 2.6
    cd = math.hypot(x - CABIN[0], y - CABIN[1]); w = sm(1 - cd / 7.5)
    h = h * (1 - w) + 1.05 * w
    return h

YC = -42
# ---------------------------------------------------------------- terrain grid (spacing grows with distance)
ys = []; y = -36
while y < 260: ys.append(y); y += 0.75 + 0.06 * (y - YC)
NC = 46
V, F = [], []
grid = []
for j, y in enumerate(ys):
    half = 10 + 0.7 * (y - YC); dx = 2 * half / (NC - 1)
    dy = (ys[j + 1] - y) if j + 1 < len(ys) else (y - ys[j - 1])
    row = []
    for i in range(NC):
        x = -half + i * dx
        if 0 < i < NC - 1: x += R.uniform(-.38, .38) * dx
        yy = y + (R.uniform(-.38, .38) * dy if 0 < j < len(ys) - 1 else 0)
        row.append(len(V)); V.append((x, yy, height(x, yy)))
    grid.append(row)
for j in range(len(ys) - 1):
    for i in range(NC - 1):
        a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
        if R.random() < .5: F += [(a, b, c), (a, c, d)]
        else: F += [(a, b, d), (b, c, d)]
Vn = np.array(V)

def face_color(cx, cy, cz, nz):
    n1 = noise.noise(Vector((cx * 0.05, cy * 0.05, 9.0)))
    if cz < -0.15: c = (0.58, 0.52, 0.36)
    elif cz < 0.75 and nz > 0.6: c = (0.88, 0.78, 0.55)
    elif cz > 27 + 5 * n1 and nz > 0.45: c = (0.95, 0.96, 0.98)
    elif nz < 0.72: c = (0.47, 0.43, 0.40) if n1 > -0.1 else (0.38, 0.35, 0.34)
    elif cz > 18 + 4 * n1: c = (0.40, 0.45, 0.30)
    else:
        c = (0.47, 0.64, 0.26) if n1 > 0.15 else ((0.36, 0.55, 0.22) if n1 > -0.68 else (0.58, 0.62, 0.3))
    k = R.uniform(0.9, 1.07)
    return tuple(min(1, v * k) for v in c)

def colors_for(Vl, Fl):
    out = []
    for f in Fl:
        p = [Vector(Vl[i]) for i in f]
        n = (p[1] - p[0]).cross(p[2] - p[0]); n.normalize()
        c = sum(p, Vector()) / len(p)
        out.append(face_color(c.x, c.y, c.z, abs(n.z)))
    return out

mat_v, nb, out = new_mat('VCol')
attr = nb.n('Attribute', _attribute_name='Col', _attribute_type='GEOMETRY')
principled(nb, out, Base__Color=(attr, 'Color'), Roughness=0.88)

def finish_obj(name, Vl, Fl, cols, mat=mat_v):
    ob = mesh_obj(name, Vl, Fl, mat)
    ca = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'FACE')
    flat = []
    for c in cols: flat += [*lin(c), 1.0]
    ca.data.foreach_set('color', flat)
    return ob

finish_obj('Terrain', V, F, colors_for(V, F))

# ---------------------------------------------------------------- water (faceted ripples)
WV, WF = [], []
wys = [y for y in ys if y < 70]
wg = []
for j, y in enumerate(wys):
    half = 10 + 0.7 * (y - YC); n = 40; row = []
    for i in range(n):
        x = -half + i * 2 * half / (n - 1) + (R.uniform(-.3, .3) * 2 * half / (n - 1) if 0 < i < n - 1 else 0)
        row.append(len(WV)); WV.append((x, y + R.uniform(-.25, .25), R.uniform(-0.05, 0.05)))
    wg.append(row)
for j in range(len(wys) - 1):
    for i in range(39):
        a, b, c, d = wg[j][i], wg[j][i + 1], wg[j + 1][i + 1], wg[j + 1][i]
        WF += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
mw, nb, out = new_mat('Water')
lw = nb.n('LayerWeight', Blend=0.35)
col = nb.mix((lw, 'Facing'), lin((0.08, 0.32, 0.38)), lin((0.30, 0.52, 0.62)))
principled(nb, out, Base__Color=col, Roughness=0.06, Specular__IOR__Level=0.6, Coat__Weight=0.0)
mesh_obj('Water', WV, WF, mw)

# ---------------------------------------------------------------- props: pines, autumn trees, rocks, cabin, dock
PV, PF, PC = [], [], []
def add(verts, faces, col, M):
    o = len(PV)
    for v in verts: PV.append(tuple(M @ Vector(v)))
    for f in faces: PF.append(tuple(i + o for i in f)); PC.append(col if not callable(col) else col())

def cone(r, h, z0, seg, M, col, r2=0.0):
    vs = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z0) for i in range(seg)]
    if r2 > 0: vs += [(r2 * math.cos(2 * math.pi * i / seg), r2 * math.sin(2 * math.pi * i / seg), z0 + h) for i in range(seg)]
    else: vs.append((0, 0, z0 + h))
    fs = []
    for i in range(seg):
        j = (i + 1) % seg
        fs.append((i, j, seg + j, seg + i) if r2 > 0 else (i, j, seg))
    fs.append(tuple(range(seg))[::-1])
    add(vs, fs, col, M)

def ico(r, M, col, jit=0.18, sub=1, flat=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    vs = [(v.co.x * (1 + R.uniform(-jit, jit)), v.co.y * (1 + R.uniform(-jit, jit)), v.co.z * flat * (1 + R.uniform(-jit, jit))) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    add(vs, fs, col, M)

def jit_col(c, k=0.08): return lambda: tuple(min(1, x * R.uniform(1 - k, 1 + k)) for x in c)
PINES = [(0.12, 0.30, 0.17), (0.17, 0.36, 0.18), (0.10, 0.26, 0.17), (0.20, 0.40, 0.20)]
AUT = [(0.88, 0.45, 0.14), (0.93, 0.68, 0.20), (0.75, 0.30, 0.12)]
def pine(x, y, z, hgt, tilt=4):
    M = Matrix.Translation((x, y, z - 0.25)) @ Euler((math.radians(R.uniform(-tilt, tilt)), math.radians(R.uniform(-tilt, tilt)), R.uniform(0, 6.3))).to_matrix().to_4x4()
    cone(0.16 * hgt / 6, 0.22 * hgt, 0, 5, M, jit_col((0.36, 0.24, 0.15)), r2=0.12 * hgt / 6)
    g = R.choice(PINES); seg = R.choice((6, 7, 7, 8))
    for k, (rr, zz, hh) in enumerate(((0.36, 0.16, 0.42), (0.28, 0.38, 0.36), (0.19, 0.58, 0.38))):
        cone(rr * hgt * R.uniform(.92, 1.08), hh * hgt, zz * hgt, seg, M, jit_col(tuple(v * (1 + 0.08 * k) for v in g), 0.06))
def autumn(x, y, z, hgt):
    M = Matrix.Translation((x, y, z - 0.2)) @ Euler((0, 0, R.uniform(0, 6.3))).to_matrix().to_4x4()
    cone(0.12 * hgt / 5, 0.45 * hgt, 0, 5, M, jit_col((0.36, 0.24, 0.15)), r2=0.08 * hgt / 5)
    ico(0.32 * hgt, Matrix.Translation((x, y, z + 0.62 * hgt)) @ M.to_3x3().to_4x4(), jit_col(R.choice(AUT), 0.07), jit=0.22)

def normal_z(x, y, e=1.0):
    hx = height(x + e, y) - height(x - e, y); hy = height(x, y + e) - height(x, y - e)
    n = Vector((-hx, -hy, 2 * e)); n.normalize(); return n.z

# scatter
placed = 0; tries = 0
while placed < 900 and tries < 30000:
    tries += 1
    y = -30 + (R.random() ** 1.25) * 165
    half = 10 + 0.7 * (y - YC); x = R.uniform(-half, half)
    if abs(x) < 7 and y < 60: continue
    z = height(x, y)
    if z < 0.7 or z > 22: continue
    if normal_z(x, y) < 0.8: continue
    if math.hypot(x - CABIN[0], y - CABIN[1]) < 6.5: continue
    dn = noise.noise(Vector((x * 0.045, y * 0.045, 4.2)))
    if dn < -0.05 + (0.25 if abs(x) < 25 and y < 40 else 0): continue
    hgt = R.uniform(4.5, 8.5) * (1 + max(0, y) / 300)
    (autumn if R.random() < 0.12 else pine)(x, y, z, hgt); placed += 1
print('trees', placed)
# hand-placed foreground framing pines + autumn tree by the cabin
for x, y, hh in ((-8.6, -27.0, 7.2), (-11.2, -22.5, 6.0), (-6.4, -21.0, 3.6)): pine(x, y, height(x, y), hh, tilt=3)
autumn(-19.5, 2.5, height(-19.5, 2.5), 6.2)

# rocks: shoreline + foreground boulders
ROCK = (0.50, 0.47, 0.45)
def rock(x, y, r, flat=0.7):
    z = height(x, y)
    M = Matrix.Translation((x, y, z + r * 0.15)) @ Euler((R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(0, 6.3))).to_matrix().to_4x4()
    ico(r, M, jit_col(ROCK, 0.1), jit=0.28, flat=flat)
for x, y, r in ((-3.2, -31.5, 1.6), (-1.2, -30.2, 0.8), (4.8, -31.8, 1.2), (6.8, -29.8, 2.1), (2.6, -27.8, 0.6), (-12.5, -6.5, 1.1), (-9.4, -3.6, 0.7), (12.5, -8.5, 1.4), (18, 0, 1.8)):
    rock(x, y, r)
for _ in range(60):
    y = R.uniform(-15, 55); half = 10 + 0.7 * (y - YC); x = R.uniform(-half, half); z = height(x, y)
    if 0.1 < z < 1.2: rock(x, y, R.uniform(0.4, 1.2))

# cabin (slightly crooked chimney, uneven dock planks: deliberate imperfections)
cx, cy = CABIN; cz = height(cx, cy)
Mc = Matrix.Translation((cx, cy, cz)) @ Euler((0, 0, math.radians(18))).to_matrix().to_4x4()
def cbox(sx, sy, sz, ox, oy, oz, col, M=None, rz=0.0, rx=0.0):
    vs = [(ox + sx * a, oy + sy * b, oz + sz * c) for a in (-.5, .5) for b in (-.5, .5) for c in (0, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    add(vs, fs, col, (M or Mc) @ Euler((rx, 0, rz)).to_matrix().to_4x4())
WALL = (0.42, 0.25, 0.15)
cbox(4.2, 3.2, 2.6, 0, 0, 0, jit_col(WALL, 0.05))
for k in range(5):  # log courses
    cbox(4.4, 3.4, 0.12, 0, 0, 0.25 + k * 0.5, jit_col((0.30, 0.18, 0.11), 0.05))
roof = [(-2.5, -1.95, 2.55), (2.5, -1.95, 2.55), (2.5, 1.95, 2.55), (-2.5, 1.95, 2.55), (-2.5, 0, 4.15), (2.5, 0, 4.15)]
add(roof, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], jit_col((0.55, 0.18, 0.12), 0.06), Mc)
cbox(0.6, 0.6, 2.3, 1.3, 0.85, 2.6, jit_col((0.55, 0.53, 0.52), 0.08), rx=math.radians(-4))
cbox(1.0, 0.1, 1.9, -0.9, -1.62, 0.0, jit_col((0.25, 0.14, 0.08), 0.03))  # door
# dock
DOCK = (0.55, 0.38, 0.22)
Md = Matrix.Translation((cx + 2.2, cy - 2.6, 0.0)) @ Euler((0, 0, math.radians(18 - 90))).to_matrix().to_4x4()
for k in range(16):
    cbox(2.0 + R.uniform(-.15, .15), 0.34, 0.09, R.uniform(-.06, .06), k * 0.42, 0.55 + R.uniform(-.03, .03), jit_col(DOCK, 0.12), M=Md, rz=math.radians(R.uniform(-3.5, 3.5)))
for k in range(4):
    for s in (-0.95, 0.95): cbox(0.18, 0.18, 1.6, s, k * 2.1, -1.0, jit_col((0.32, 0.22, 0.14), 0.05), M=Md)
# chimney smoke puffs
for k in range(5):
    Mc_ = Mc @ Matrix.Translation((1.35 + k * 0.45 + R.uniform(-.1, .1), 0.9 + k * 0.25, 5.3 + k * 0.85))
    ico(0.32 + k * 0.13, Mc_, (0.90, 0.88, 0.88), jit=0.2)
# clouds
RC = random.Random(77)
for bx, by, bz in ((-120, 470, 105), (-45, 560, 150), (85, 500, 128), (160, 590, 92), (15, 640, 190), (-170, 620, 165)):
    for _ in range(RC.randint(4, 7)):
        ico(RC.uniform(10, 22), Matrix.Translation((bx + RC.uniform(-30, 30), by + RC.uniform(-12, 12), bz + RC.uniform(-4, 6))) @ Matrix.Diagonal((1.6, 1, 0.55, 1)),
            (0.98, 0.84, 0.78), jit=0.15)

# meadow detail: grass tufts, wildflowers, a fallen log
for _ in range(420):
    y = R.uniform(-33, -12); half = 10 + 0.7 * (y - YC); x = R.uniform(-half, half); z = height(x, y)
    if z < 0.8: continue
    M = Matrix.Translation((x, y, z - 0.05)) @ Euler((0, 0, R.uniform(0, 6.3))).to_matrix().to_4x4()
    if R.random() < 0.62:
        g = jit_col((0.34, 0.52, 0.18), 0.12)
        for k in range(3):
            Mk = M @ Euler((math.radians(R.uniform(-25, 25)), math.radians(R.uniform(-25, 25)), 0)).to_matrix().to_4x4()
            cone(0.07, R.uniform(0.35, 0.6), 0, 3, Mk, g)
    else:
        c = R.choice(((0.97, 0.95, 0.9), (0.98, 0.82, 0.25), (0.92, 0.55, 0.72), (0.62, 0.55, 0.92)))
        for k in range(R.randint(2, 5)):
            ico(0.07, M @ Matrix.Translation((R.uniform(-.25, .25), R.uniform(-.25, .25), R.uniform(0.15, 0.3))), c, jit=0.1, sub=1)
Ml = Matrix.Translation((3.6, -24.5, height(3.6, -24.5) + 0.25)) @ Euler((0, math.radians(90), math.radians(28))).to_matrix().to_4x4()
cone(0.32, 3.4, -1.7, 7, Ml, jit_col((0.42, 0.29, 0.18), 0.08), r2=0.27)
finish_obj('Props', PV, PF, PC)

# cabin window: warm emissive pane + small light spilling out
mwin, nb, out = new_mat('Window')
e = nb.n('Emission', Color=lin((1.0, 0.62, 0.28)), Strength=14); nb.l(e, 0, out, 'Surface')
for loc, rz in (((0.95, -1.62, 1.05), 0), ((2.12, 0.35, 1.05), 90)):
    w = box('Win', (0.75, 0.05, 0.62), mat=mwin)
    w.matrix_world = Mc @ Matrix.Translation(loc) @ Euler((0, 0, math.radians(rz))).to_matrix().to_4x4() @ Matrix.Translation((0, 0, 0.31))
light('POINT', Mc @ Vector((0, -2.4, 1.4)), 60, (1.0, 0.6, 0.3), size=0.4)

# ---------------------------------------------------------------- sky + sun
sun_dir = Vector((math.sin(math.radians(38)), math.cos(math.radians(38)), math.tan(math.radians(9)))).normalized()
light('SUN', (0, 0, 50), 4.2, (1.0, 0.66, 0.42), target=tuple(-sun_dir * 10), angle=2.0)
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); nrm = nb.n('VectorMath', _operation='NORMALIZE'); nb.l(tc, 'Generated', nrm, 0)
sep = nb.n('SeparateXYZ'); nb.l(nrm, 'Vector', sep, 0)
grad = nb.ramp(nb.maprange((sep, 'Z'), -0.02, 0.65), [
    (0.0, lin((1.0, 0.66, 0.44))), (0.06, lin((0.98, 0.62, 0.52))), (0.22, lin((0.66, 0.56, 0.74))), (0.55, lin((0.30, 0.38, 0.66))), (1.0, lin((0.15, 0.22, 0.48)))])
dot = nb.n('VectorMath', _operation='DOT_PRODUCT'); nb.l(nrm, 'Vector', dot, 0); nb.set(dot, 1, tuple(sun_dir))
glow = nb.math('POWER', nb.maprange((dot, 'Value'), 0.55, 1.0), 4.0)
disk = nb.maprange((dot, 'Value'), 0.99955, 0.9997)
c1 = nb.mix(nb.math('MULTIPLY', glow, 0.7), grad, lin((1.0, 0.74, 0.46)), 'ADD')
c2 = nb.mix(disk, c1, (30.0, 22.0, 12.0), 'ADD')
bg = nb.n('Background', Strength=1.0); nb.set(bg, 'Color', c2); nb.l(bg, 0, wout, 'Surface')

camera((0.5, YC, 8.5), (3.0, 60, 7.5), lens=27)
render('lowpoly', dict(fog=((1.0, 0.78, 0.62), 0, 1, 35, 950, 1), bloom=(0.9, 0.35), exposure=-0.15, vignette=0.12, grade={'sat': 1.06, 'punch': 0.5}))
