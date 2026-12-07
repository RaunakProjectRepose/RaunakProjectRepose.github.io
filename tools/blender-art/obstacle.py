"""Obstacle Assault key art: a sky obstacle course styled after how this course project usually looks (bright sky,
floating grass islands with rock cliffs, glowing cubes sliding across a bridge, spinning disks, a goal island temple).
Platforms move like the project's MovingPlatform C++ class (velocity in cm/s, ping-pong, constant RotationVelocity),
shown with motion blur. All geometry and materials are original and procedural."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
R = random.Random(4)
def lin(c): return tuple(x ** 2.2 for x in c)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1.0
sc.frame_start, sc.frame_end = 1, 3; sc.frame_set(2)
FPS = 24
def move_anim(ob, vel):
    """MovingPlatform: location += PlatformVelocity * dt (cm/s -> m/s)."""
    v = Vector(vel) / 100.0; p = ob.location.copy()
    for f in (1, 2, 3):
        ob.location = p + v * (f - 2) / FPS; ob.keyframe_insert('location', frame=f)
    ob.location = p
def rot_anim(ob, deg_per_s, axis=2):
    r = list(ob.rotation_euler)
    for f in (1, 2, 3):
        rr = list(r); rr[axis] += math.radians(deg_per_s) * (f - 2) / FPS
        ob.rotation_euler = rr; ob.keyframe_insert('rotation_euler', frame=f)
    ob.rotation_euler = r
def linear_keys(ob):
    ad = ob.animation_data
    if not ad or not ad.action: return
    try:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    except AttributeError:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

from mats import edge_mask, ao

# ================================================================ materials
def grass_mat(name):
    m, nb, out = new_mat(name)
    n = nb.noise(0.45, 6, 0.6); n2 = nb.noise(6.0, 6, 0.65)
    c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.27, 0.62, 0.17)), lin((0.42, 0.78, 0.24)))
    c = nb.mix(nb.math('MULTIPLY', nb.maprange((n2, 'Fac'), 0.6, 0.75), 0.5), c, lin((0.5, 0.62, 0.25)))   # dry / worn patches
    principled(nb, out, Base__Color=c, Roughness=0.85, Normal=nb.bump((n2, 'Fac'), 0.15, 0.02))
    return m
GRASS = grass_mat('Grass')
def rock_mat(name, col=(0.46, 0.47, 0.5)):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(1.0, 1.0, 0.18)); nb.l(tc, 'Object', mp, 'Vector')
    st = nb.noise(1.6, 6, 0.6, vec=(mp, 'Vector')); n2 = nb.noise(9.0, 8, 0.65)
    c = nb.mix(nb.maprange((st, 'Fac'), 0.3, 0.7), lin(tuple(x * 0.78 for x in col)), lin(col))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.8), True)
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.8), c, lin((0.16, 0.16, 0.18)), 'MULTIPLY')
    c = nb.mix(nb.math('MULTIPLY', nb.maprange((n2, 'Fac'), 0.6, 0.7), 0.35), c, lin((0.3, 0.42, 0.22)))     # lichen
    principled(nb, out, Base__Color=c, Roughness=0.9, Normal=nb.bump((n2, 'Fac'), 0.25, 0.05))
    return m
ROCK = rock_mat('Rock')
def stone_mat(name, col, rough=0.45):
    m, nb, out = new_mat(name)
    n = nb.noise(1.5, 6, 0.6); n2 = nb.noise(22.0, 6, 0.65)
    em = edge_mask(nb, 0.03); chip = nb.math('MULTIPLY', em, nb.maprange((n2, 'Fac'), 0.45, 0.6), True)
    c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(x * 0.9 for x in col)), lin(col))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.3), True)
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.7), c, lin((0.35, 0.33, 0.3)), 'MULTIPLY')
    c = nb.mix(chip, c, lin((0.6, 0.58, 0.55)))
    principled(nb, out, Base__Color=c, Roughness=nb.mixf(chip, rough, 0.8), Normal=nb.bump((n2, 'Fac'), 0.08, 0.005))
    return m
WSTONE = stone_mat('WhiteStone', (0.88, 0.87, 0.84)); DSTONE = stone_mat('DarkStone', (0.32, 0.33, 0.36))
gm, nb, out = new_mat('Gold'); n = nb.noise(30.0, 4, 0.6)
principled(nb, out, Base__Color=lin((0.95, 0.74, 0.32)), Metallic=1.0, Roughness=nb.maprange((n, 'Fac'), 0.3, 0.7, 0.22, 0.45)); GOLD = gm
pm, nb, out = new_mat('Pool'); n = nb.noise(2.0, 4, 0.5)
principled(nb, out, Base__Color=lin((0.12, 0.46, 0.85)), Roughness=0.06, Coat__Weight=0.4, Normal=nb.bump((n, 'Fac'), 0.1, 0.05)); POOL = pm
def cube_mat(name):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); p = nb.n('SeparateXYZ'); nb.l(tc, 'Object', p, 0)
    ax = [nb.math('ABSOLUTE', (p, a)) for a in 'XYZ']
    d = nb.math('MINIMUM', nb.math('MINIMUM', nb.math('ABSOLUTE', nb.math('SUBTRACT', ax[0], ax[1])), nb.math('ABSOLUTE', nb.math('SUBTRACT', ax[0], ax[2]))),
                nb.math('ABSOLUTE', nb.math('SUBTRACT', ax[1], ax[2])))
    glow = nb.maprange(d, 0.035, 0.075, 1.0, 0.0)
    n = nb.noise(4.0, 6, 0.6); dust = nb.maprange((nb.noise(12.0, 6, 0.6), 'Fac'), 0.55, 0.7)
    c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.52, 0.36, 0.78)), lin((0.66, 0.5, 0.9)))
    c = nb.mix(nb.math('MULTIPLY', dust, 0.4), c, lin((0.75, 0.72, 0.8)))
    b = nb.n('BsdfPrincipled'); nb.set(b, 'Base Color', c); nb.set(b, 'Roughness', nb.mixf(dust, 0.3, 0.6)); nb.set(b, 'Coat Weight', 0.35)
    nb.set(b, 'Emission Color', lin((1.0, 0.78, 1.0))); nb.set(b, 'Emission Strength', nb.math('MULTIPLY', glow, 4.5))
    nb.l(b, 'BSDF', out, 'Surface')
    return m
CUBE = cube_mat('XCube')

# ================================================================ islands
def hull_obj(name, pts, mat, bevel=0.0, smooth=False):
    bmx = bmesh.new(); seen = set()
    for q in pts:
        k = tuple(round(c, 4) for c in q)
        if k not in seen: seen.add(k); bmx.verts.new(k)
    bmesh.ops.convex_hull(bmx, input=bmx.verts)
    o = bm_obj(name, bmx, mat, smooth=smooth)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o
def island(name, c, r, top, depth, seed, grass=True, n=11):
    RR = random.Random(seed); ring = []
    for i in range(n):
        a = 2 * math.pi * i / n + RR.uniform(-0.12, 0.12); ring.append((math.cos(a) * r * RR.uniform(0.86, 1.06), math.sin(a) * r * RR.uniform(0.86, 1.06)))
    cx, cy = c
    if grass:
        t = hull_obj(name + 'Top', [(cx + x, cy + y, top) for x, y in ring] + [(cx + x * 0.96, cy + y * 0.96, top - 0.45) for x, y in ring], GRASS, bevel=0.12, smooth=True)
    P = []
    for k, (f, zz) in enumerate(((0.97, -0.35), (0.86, -0.3 * depth), (0.62, -0.58 * depth), (0.3, -0.85 * depth))):
        for (x, y) in ring:
            j = RR.uniform(0.85, 1.12)
            P.append((cx + x * f * j, cy + y * f * j, top + zz + RR.uniform(-0.12, 0.12) * depth * (k > 0)))
    P.append((cx + RR.uniform(-0.1, 0.1) * r, cy + RR.uniform(-0.1, 0.1) * r, top - depth))
    rk = hull_obj(name + 'Cliff', P, ROCK, bevel=0.06)
    for k in range(int(r * 1.2)):  # rock spurs breaking the silhouette
        a = RR.uniform(0, 2 * math.pi); rr = r * RR.uniform(0.55, 0.85); zc = top - depth * RR.uniform(0.2, 0.55); s_ = r * RR.uniform(0.18, 0.32)
        q = [(cx + math.cos(a) * rr + RR.uniform(-s_, s_) * 0.6, cy + math.sin(a) * rr + RR.uniform(-s_, s_) * 0.6, zc + RR.uniform(-s_, s_) * 1.6) for _ in range(10)]
        hull_obj(name + 'Spur', q, ROCK, bevel=0.04)
    return ring

island('Start', (0, 0), 6.8, 0.0, 9.0, 11)
island('Landing', (0, 27.0), 3.4, 0.0, 4.5, 12)
island('Goal', (1.5, 64.0), 9.0, 3.4, 13.0, 13, n=13)
for k in range(40):  # low-poly grass tufts on the start island
    a = R.uniform(0, 2 * math.pi); rr = R.uniform(1.0, 6.0)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if abs(x) < 1.9 and y > 3.0: continue
    bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=False, segments=5, radius1=R.uniform(0.08, 0.16), radius2=0.0, depth=R.uniform(0.18, 0.4))
    o = bm_obj('Tuft', bmx, GRASS); o.location = (x, y, 0.08); o.rotation_euler = (R.uniform(-0.3, 0.3), R.uniform(-0.3, 0.3), 0)
for k in range(9):
    a = R.uniform(0, 2 * math.pi); rr = R.uniform(2.5, 6.0); s_ = R.uniform(0.12, 0.35)
    hull_obj('Pebble', [(math.cos(a) * rr + R.uniform(-s_, s_), math.sin(a) * rr + R.uniform(-s_, s_), R.uniform(0, s_ * 0.8)) for _ in range(9)], ROCK, bevel=0.02)

# ================================================================ bridge with sliding X-cubes
BY0, BY1 = 5.6, 24.4
y = BY0
while y < BY1 - 0.1:
    L = min(1.5, BY1 - y)
    box('BridgeSlab', (3.4, L - 0.03, 0.42), (R.uniform(-0.012, 0.012), y + L / 2, -0.21 + R.uniform(-0.015, 0.012)), WSTONE, bevel=0.03, rot=(R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4), R.uniform(-0.5, 0.5)))
    y += L
for sx in (-1, 1):
    box('BridgeTrim', (0.14, BY1 - BY0, 0.16), (sx * 1.76, (BY0 + BY1) / 2, 0.03), GOLD, bevel=0.02)
box('BridgeKeel', (2.6, BY1 - BY0 - 0.6, 0.7), (0, (BY0 + BY1) / 2, -0.7), DSTONE, bevel=0.06)
for i, (x, y, v) in enumerate(((-0.9, 9.4, 340), (1.0, 13.2, -300), (-1.15, 17.0, 360), (0.75, 20.8, -320))):
    c = box(f'XCube{i}', (1.9, 1.9, 1.9), (x, y, 0.96), CUBE, bevel=0.14, seg=4); move_anim(c, (v, 0, 0))
    light('POINT', (x, y - 1.2, 0.9), 40, (1.0, 0.75, 1.0), size=0.6, name='CubeGlow')

# ================================================================ spinning disks
def disk(name, c, top, Rr, dps):
    root = bpy.data.objects.new(name, None); link(root); root.location = (c[0], c[1], top)
    parts = [cyl('DiskBase', Rr, 0.7, (0, 0, -0.35), 64, WSTONE, bevel=0.04),
             cyl('DiskGold', Rr - 0.28, 0.03, (0, 0, 0.012), 64, GOLD),
             cyl('DiskInner', Rr - 0.55, 0.035, (0, 0, 0.02), 64, WSTONE),
             cyl('DiskPoolRim', Rr - 1.15, 0.05, (0, 0, 0.03), 64, GOLD),
             cyl('DiskPool', Rr - 1.3, 0.055, (0, 0, 0.034), 64, POOL),
             cyl('DiskHub', 0.55, 0.12, (0, 0, 0.06), 32, GOLD, bevel=0.02)]
    for k in range(8):
        a = k * math.pi / 4; rm = (Rr - 0.55 + Rr - 1.15) / 2
        parts.append(box('Spoke', (0.16, Rr - 1.75, 0.04), (math.cos(a) * rm * 0.0, 0, 0.04), GOLD, bevel=0.01))
        parts[-1].location = (math.cos(a) * (Rr - 0.85), math.sin(a) * (Rr - 0.85), 0.045); parts[-1].dimensions = (0.14, 0.5, 0.04); parts[-1].rotation_euler = (0, 0, a + math.pi / 2)
    for p in parts: p.parent = root
    rot_anim(root, dps)
    return root
disk('Disk1', (-2.6, 33.5), 0.55, 3.5, 34); disk('Disk2', (3.0, 41.5), 1.35, 4.1, -26); disk('Disk3', (-0.8, 50.0), 2.25, 3.4, 40)

# ================================================================ goal temple
TX, TY, TZ = 1.5, 66.2, 3.4
box('TempleBase', (8.0, 6.5, 0.5), (TX, TY, TZ + 0.25), WSTONE, bevel=0.05)
box('TempleStep', (5.0, 1.0, 0.25), (TX, TY - 3.6, TZ + 0.12), WSTONE, bevel=0.04)
box('TempleHall', (5.6, 4.4, 3.0), (TX, TY + 0.4, TZ + 2.0), WSTONE, bevel=0.05)
box('TempleDoor', (1.4, 0.1, 2.0), (TX, TY - 1.85, TZ + 1.5), simple_mat('Doorway', lin((0.06, 0.05, 0.05)), 0.8))
RF = stone_mat('RoofTile', (0.85, 0.42, 0.16), 0.6)
bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=True, segments=4, radius1=4.6, radius2=0.25, depth=2.2)
o = bm_obj('Roof', bmx, RF); o.location = (TX, TY + 0.4, TZ + 4.6); o.rotation_euler = (0, 0, math.radians(45)); o.scale = (1.0, 0.82, 1.0)
for sx in (-1, 1):
    for dy in (-2.0, 2.8):
        cyl('Column', 0.22, 3.0, (TX + sx * 3.4, TY + dy, TZ + 2.0), 16, WSTONE, bevel=0.02)
    box('GatePillar', (0.6, 0.6, 3.6), (TX + sx * 2.2, TY - 5.2, TZ + 1.8), WSTONE, bevel=0.05)
    box('GateGold', (0.66, 0.66, 0.18), (TX + sx * 2.2, TY - 5.2, TZ + 3.2), GOLD, bevel=0.02)
box('GateBeam', (5.4, 0.7, 0.55), (TX, TY - 5.2, TZ + 3.85), simple_mat('GateBlue', lin((0.16, 0.48, 0.9)), 0.35), bevel=0.05)
box('GateTrim', (5.5, 0.74, 0.1), (TX, TY - 5.2, TZ + 4.15), GOLD, bevel=0.02)
cyl('FlagPole', 0.07, 4.2, (TX + 4.2, TY - 2.0, TZ + 2.1), 12, GOLD)
bmx = bmesh.new(); bmesh.ops.create_grid(bmx, x_segments=14, y_segments=6, size=0.7)
for v in bmx.verts: v.co.z = 0.12 * math.sin(v.co.x * 4.5); v.co.x = (v.co.x + 0.7) * 1.2
fo = bm_obj('Flag', bmx, simple_mat('Flag', lin((0.1, 0.75, 0.7)), 0.6), smooth=True); fo.rotation_euler = (math.radians(90), 0, math.radians(200)); fo.location = (TX + 4.2, TY - 2.0, TZ + 3.7)

# ================================================================ floating rocks, distant islands
for k in range(12):
    sd = R.choice((-1, 1)); x = sd * R.uniform(24, 62); y = R.uniform(28, 125); z = R.uniform(-5, 13); s_ = R.uniform(1.0, 3.0)
    if R.random() < 0.45: island(f'Float{k}', (x, y), s_ * 1.3, z, s_ * 2.4, 100 + k, grass=True, n=8)
    else:
        q = [(x + R.uniform(-s_, s_), y + R.uniform(-s_, s_), z + R.uniform(-0.4, 0.4) * s_) for _ in range(9)] + [(x + R.uniform(-0.3, 0.3) * s_, y, z - s_ * 2.2)]
        hull_obj('FloatRock', q, ROCK, bevel=0.05)
for k, (x, y, z, r) in enumerate(((-70, 170, 2, 16), (85, 210, 6, 20), (-20, 260, 10, 24))):
    island(f'Far{k}', (x, y), r, z, r * 1.6, 200 + k, n=9)

# ================================================================ runner (stylised, mid-stride, seen from behind)
J = {
 'pelvis': (0, 0, 1.0), 'chest': (0, 0.06, 1.4), 'neck': (0, 0.1, 1.58), 'head': (0, 0.12, 1.74),
 'hipL': (-0.11, 0, 0.98), 'kneeL': (-0.13, 0.34, 0.74), 'ankleL': (-0.14, 0.2, 0.36), 'toeL': (-0.14, 0.36, 0.3),
 'hipR': (0.11, 0, 0.98), 'kneeR': (0.12, -0.14, 0.58), 'ankleR': (0.12, -0.5, 0.42), 'toeR': (0.12, -0.62, 0.34),
 'shL': (-0.22, 0.04, 1.48), 'elL': (-0.3, -0.24, 1.24), 'haL': (-0.25, -0.3, 1.04),
 'shR': (0.22, 0.06, 1.48), 'elR': (0.3, 0.26, 1.24), 'haR': (0.2, 0.42, 1.36),
}
J = {k: Vector(v) for k, v in J.items()}
def mball(name, mat):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.03; mb.render_resolution = 0.01; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); link(o); mb.materials.append(mat); return mb, o
def capsule(mb, a, b, r, t=1.0):
    e = mb.elements.new(); e.type = 'CAPSULE'; pa = J[a]; pb = J[a].lerp(J[b], t); d = pb - pa
    e.co = (pa + pb) / 2; e.radius = r; e.size_x = d.length / 2; e.rotation = d.to_track_quat('X', 'Z')
def ball(mb, at, r, size=None, off=(0, 0, 0)):
    e = mb.elements.new(); e.type = 'ELLIPSOID' if size else 'BALL'; e.co = J[at] + Vector(off); e.radius = r
    if size: e.size_x, e.size_y, e.size_z = size
def cloth(name, col, sheen=0.5):
    m, nb, out = new_mat(name); n = nb.noise(40.0, 4, 0.6); f = nb.n('LayerWeight', Blend=0.4)
    c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(x * 0.9 for x in col)), lin(col))
    principled(nb, out, Base__Color=c, Roughness=0.8, Sheen__Weight=sheen, Normal=nb.bump((n, 'Fac'), 0.1, 0.002)); return m
SKIN = simple_mat('Skin', lin((0.55, 0.36, 0.25)), 0.5)
mbS, oS = mball('Skin', SKIN)
ball(mbS, 'head', 0.17, (0.82, 0.92, 1.0)); capsule(mbS, 'neck', 'head', 0.09, 0.5)
for s in 'LR': capsule(mbS, 'el' + s, 'ha' + s, 0.075); ball(mbS, 'ha' + s, 0.075); capsule(mbS, 'sh' + s, 'el' + s, 0.08)
mbT, oT = mball('Shirt', cloth('Tee', (0.84, 0.86, 0.88)))
ball(mbT, 'chest', 0.25, (1.1, 0.74, 1.0)); capsule(mbT, 'pelvis', 'chest', 0.21); capsule(mbT, 'chest', 'neck', 0.12, 0.6)
for s in 'LR': capsule(mbT, 'sh' + s, 'el' + s, 0.105, 0.5)
mbP, oP = mball('Pants', cloth('Cargo', (0.86, 0.44, 0.14), 0.2))
ball(mbP, 'pelvis', 0.22, (1.1, 0.8, 0.72))
for s in 'LR': capsule(mbP, 'hip' + s, 'knee' + s, 0.13); capsule(mbP, 'knee' + s, 'ankle' + s, 0.105)
mbH, oH = mball('Hair', simple_mat('HairM', lin((0.06, 0.045, 0.04)), 0.6))
ball(mbH, 'head', 0.172, (0.84, 0.92, 0.62), off=(0, -0.015, 0.06))
SHOE = simple_mat('Sneaker', lin((0.92, 0.92, 0.9)), 0.5)
runner = bpy.data.objects.new('Runner', None); link(runner)
for o in (oS, oT, oP, oH): o.parent = runner
for s in 'LR':
    d = (J['toe' + s] - J['ankle' + s]); sh = box('Shoe', (0.11, 0.27, 0.1), (0, 0, 0), SHOE, bevel=0.04)
    sh.rotation_mode = 'QUATERNION'; sh.rotation_quaternion = d.normalized().to_track_quat('Y', 'Z'); sh.location = J['ankle' + s] + d * 0.5 + Vector((0, 0, -0.03)); sh.parent = runner
    so = box('Sole', (0.115, 0.28, 0.03), (0, 0, -0.05), simple_mat('Sole', lin((0.15, 0.15, 0.16)), 0.8), bevel=0.01); so.parent = sh
runner.location = (-0.45, 4.7, 0.05); runner.rotation_euler = (math.radians(-10), 0, math.radians(-6))

for o in list(bpy.data.objects): linear_keys(o)

# ================================================================ sky, clouds, sun, camera
sun_dir = Vector((-0.45, -0.62, 0.62)).normalized()   # sun behind-left of camera
light('SUN', (0, 0, 50), 4.2, (1.0, 0.96, 0.88), target=tuple(-sun_dir * 10), angle=1.5)
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); nrm = nb.n('VectorMath', _operation='NORMALIZE'); nb.l(tc, 'Generated', nrm, 0)
sep = nb.n('SeparateXYZ'); nb.l(nrm, 'Vector', sep, 0)
grad = nb.ramp(nb.maprange((sep, 'Z'), -0.2, 0.8), [(0.0, lin((0.74, 0.82, 0.92))), (0.2, lin((0.82, 0.89, 0.97))), (0.3, lin((0.5, 0.72, 0.96))), (1.0, lin((0.18, 0.42, 0.86)))])
bg = nb.n('Background', Strength=1.0); nb.set(bg, 'Color', grad); nb.l(bg, 0, wout, 'Surface')
cf, nb, out = new_mat('CloudFloor'); n2 = nb.noise(0.03, 5, 0.55)
c = nb.mix(nb.maprange((n2, 'Fac'), 0.35, 0.65), lin((0.72, 0.8, 0.93)), lin((0.88, 0.92, 0.98)))
e = nb.n('Emission', Strength=1.0); nb.set(e, 'Color', c); nb.l(e, 0, out, 'Surface')
fl = box('CloudFloor', (4000, 4000, 1), (0, 600, -70), cf); fl.visible_shadow = False
cl, nb, out = new_mat('Cloud'); b_ = nb.n('BsdfPrincipled', Base__Color=lin((0.97, 0.97, 1.0)), Roughness=1.0)
nb.set(b_, 'Emission Color', lin((0.7, 0.78, 0.93))); nb.set(b_, 'Emission Strength', 0.2); nb.l(b_, 'BSDF', out, 'Surface')
for k in range(16):
    bx, by, bz = R.uniform(-170, 170), R.uniform(110, 330), R.uniform(-22, 18)
    if abs(bx) < 30 and by < 160: bx += 60 * (1 if bx >= 0 else -1)
    for _ in range(R.randint(5, 9)):
        bmx = bmesh.new(); bmesh.ops.create_icosphere(bmx, subdivisions=3, radius=R.uniform(5, 12))
        o = bm_obj('Cloud', bmx, cl, smooth=True); o.location = (bx + R.uniform(-16, 16), by + R.uniform(-6, 6), bz + R.uniform(-2, 4)); o.scale = (1.6, 1.0, 0.62)
RC = random.Random(9)
for k in range(70):  # sea of clouds below the course
    bx, by, bz = RC.uniform(-180, 180), RC.uniform(-30, 320), RC.uniform(-30, -19)
    for _ in range(RC.randint(3, 6)):
        bmx = bmesh.new(); bmesh.ops.create_icosphere(bmx, subdivisions=3, radius=RC.uniform(6, 13))
        o = bm_obj('CloudSea', bmx, cl, smooth=True); o.location = (bx + RC.uniform(-14, 14), by + RC.uniform(-10, 10), bz + RC.uniform(-2, 3)); o.scale = (1.5, 1.2, 0.5)
camera((2.0, -6.2, 6.6), (0.2, 32.0, -1.9), lens=28)
render('obstacle', dict(fog=((0.8, 0.87, 0.95), 0, 1, 70, 1100, 1), bloom=(0.9, 0.3), exposure=-0.05, vignette=0.1, grade={'sat': 1.1, 'punch': 0.45}), grain=0.008, ca=0.6)
