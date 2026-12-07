"""Shooter Sam key art: over-the-shoulder third-person firefight in an industrial yard at dusk.
Original figures (metaball body + hard-surface armour); green player vs dark enemy, as in the project's Blueprints."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import edge_mask, ao, lin

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
R = random.Random(3)

# ================================================================ materials
def armor_mat(name, paint, worn=(0.55, 0.55, 0.52)):
    m, nb, out = new_mat(name)
    n = nb.noise(30.0, 6, 0.6); n2 = nb.noise(4.0, 6, 0.6)
    em = edge_mask(nb, 0.006); chip = nb.math('MULTIPLY', em, nb.maprange((n, 'Fac'), 0.42, 0.6), True)
    tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(1, 40, 1), Rotation=(0, 0, 0.6)); nb.l(tc, 'Object', mp, 'Vector')
    scr = nb.maprange((nb.noise(12.0, 2, 0.5, vec=(mp, 'Vector')), 'Fac'), 0.7, 0.75)
    base = nb.mix(nb.maprange((n2, 'Fac'), 0.3, 0.7), lin(tuple(c * 0.85 for c in paint)), lin(paint))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.04), True)
    base = nb.mix(nb.math('MULTIPLY', dirt, 0.7), base, lin((0.08, 0.07, 0.05)), 'MULTIPLY')
    col = nb.mix(nb.math('MAXIMUM', chip, nb.math('MULTIPLY', scr, 0.6)), base, lin(worn))
    metal = nb.math('MAXIMUM', chip, nb.math('MULTIPLY', scr, 0.6))
    principled(nb, out, Base__Color=col, Metallic=metal, Roughness=nb.mixf(metal, nb.maprange((n, 'Fac'), 0.3, 0.7, 0.45, 0.62), 0.3),
               Normal=nb.bump(nb.math('SUBTRACT', 1.0, scr), 0.15, 0.001))
    return m
def fabric_mat(name, col):
    m, nb, out = new_mat(name); tc = nb.n('TexCoord')
    w = nb.n('TexWave', _wave_type='BANDS', _bands_direction='DIAGONAL', Scale=260.0); nb.l(tc, 'Object', w, 'Vector')
    n = nb.noise(8.0, 6)
    principled(nb, out, Base__Color=nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(c * 0.8 for c in col)), lin(col)), Roughness=0.85, Sheen__Weight=0.4,
               Normal=nb.bump((w, 'Fac'), 0.1, 0.001))
    return m
def emit(name, col, s):
    m, nb, out = new_mat(name); e = nb.n('Emission', Color=lin(col), Strength=s); nb.l(e, 0, out, 'Surface'); return m
GUNM = armor_mat('Gunmetal', (0.11, 0.115, 0.12), (0.5, 0.5, 0.5))
POLY = armor_mat('Polymer', (0.06, 0.06, 0.065), (0.2, 0.2, 0.2))

# ================================================================ figure builder (metaball body + armour)
def figure(name, J, suit, armor, visor_col):
    J = {k: Vector(v) for k, v in J.items()}
    root = bpy.data.objects.new(name, None); link(root)
    mb = bpy.data.metaballs.new(name + 'Body'); mb.resolution = 0.03; mb.render_resolution = 0.012; mb.threshold = 0.6
    body = bpy.data.objects.new(name + 'Body', mb); link(body); body.parent = root; mb.materials.append(suit)
    def capsule(a, b, r):
        e = mb.elements.new(); e.type = 'CAPSULE'; pa, pb = J[a], J[b]; d = pb - pa
        e.co = (pa + pb) / 2; e.radius = r; e.size_x = d.length / 2; e.rotation = d.to_track_quat('X', 'Z')
    def ball(a, r, size=None):
        e = mb.elements.new(); e.type = 'ELLIPSOID' if size else 'BALL'; e.co = J[a]; e.radius = r
        if size: e.size_x, e.size_y, e.size_z = size
    capsule('pelvis', 'chest', 0.17); capsule('chest', 'neck', 0.11)
    ball('chest', 0.21, (1.2, 0.8, 1.0)); ball('pelvis', 0.18, (1.15, 0.85, 0.8))
    for s in 'LR':
        capsule('hip' + s, 'knee' + s, 0.095); capsule('knee' + s, 'ankle' + s, 0.075)
        capsule('sh' + s, 'el' + s, 0.072); capsule('el' + s, 'ha' + s, 0.06); ball('ha' + s, 0.06)
    parts = []
    def bx(nm, size, at, mat, look=None, up=(0, 0, 1), bev=0.012, off=(0, 0, 0)):
        o = box(nm, size, (0, 0, 0), mat, bevel=bev)
        if look is not None:
            d = (J[look[1]] - J[look[0]]).normalized(); q = d.to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.location = (J[at] if isinstance(at, str) else Vector(at)) + Vector(off); o.parent = root; parts.append(o); return o
    # torso armour
    bx('ChestPlate', (0.44, 0.16, 0.34), 'chest', armor, off=(0, 0.12, -0.02))
    bx('BackPlate', (0.42, 0.12, 0.36), 'chest', armor, off=(0, -0.14, 0.0))
    bx('Pack', (0.27, 0.11, 0.25), 'chest', POLY, off=(0, -0.23, -0.02))
    for k in range(3): bx('Pouch', (0.09, 0.07, 0.11), 'pelvis', POLY, off=(-0.12 + k * 0.12, 0.14, 0.06), bev=0.01)
    bx('Belt', (0.42, 0.3, 0.06), 'pelvis', POLY, off=(0, 0, 0.08), bev=0.01)
    for s, sx in (('L', -1), ('R', 1)):
        o = bx('Pauldron', (0.2, 0.24, 0.1), 'sh' + s, armor, off=(sx * 0.04, 0, 0.06)); o.rotation_euler = (0, math.radians(sx * 28), 0)
        bx('Thigh', (0.16, 0.08, 0.26), 'hip' + s, armor, look=('hip' + s, 'knee' + s), off=tuple((J['knee' + s] - J['hip' + s]) * 0.5 + Vector((0, 0.07, 0))))
        bx('Knee', (0.13, 0.08, 0.12), 'knee' + s, armor, off=(0, 0.08, 0))
        bx('Shin', (0.13, 0.08, 0.26), 'knee' + s, armor, look=('knee' + s, 'ankle' + s), off=tuple((J['ankle' + s] - J['knee' + s]) * 0.5 + Vector((0, 0.06, 0))))
        bx('Boot', (0.14, 0.3, 0.12), 'ankle' + s, POLY, off=(0, 0.07, -0.04), bev=0.02)
        bx('Glove', (0.09, 0.1, 0.1), 'ha' + s, POLY, bev=0.02)
        bx('Forearm', (0.1, 0.1, 0.2), 'el' + s, armor, look=('el' + s, 'ha' + s), off=tuple((J['ha' + s] - J['el' + s]) * 0.45))
    # helmet + visor
    bmx = bmesh.new(); bmesh.ops.create_uvsphere(bmx, u_segments=32, v_segments=20, radius=0.15)
    for v in bmx.verts:
        v.co.z *= 1.05; v.co.y *= 1.12
        if v.co.z < -0.05: v.co.z = -0.05 + (v.co.z + 0.05) * 0.4
    h = bm_obj('Helmet', bmx, armor, smooth=True); h.location = J['head']; h.parent = root; parts.append(h)
    vm = emit(name + 'Visor', visor_col, 6.0)
    v = box('Visor', (0.2, 0.05, 0.055), J['head'] + Vector((0, 0.15, 0.005)), vm, bevel=0.015); v.parent = root
    return root, J

# ================================================================ rifle
def rifle(name, stock, muzzle, up=(0, 0, 1)):
    d = (Vector(muzzle) - Vector(stock)); L = d.length
    root = bpy.data.objects.new(name, None); link(root)
    q = d.normalized().to_track_quat('Y', 'Z'); root.rotation_mode = 'QUATERNION'; root.rotation_quaternion = q; root.location = stock
    def p(nm, size, y, z=0.0, mat=GUNM, bev=0.006):
        o = box(nm, size, (0, y, z), mat, bevel=bev); o.parent = root; return o
    p('Stock', (0.04, 0.2, 0.09), 0.1, -0.01, POLY, 0.012)
    p('Receiver', (0.05, 0.32, 0.075), 0.36, 0.0)
    p('Rail', (0.03, 0.28, 0.012), 0.38, 0.044)
    p('Mag', (0.035, 0.06, 0.16), 0.42, -0.1, POLY)
    p('Grip', (0.035, 0.045, 0.11), 0.27, -0.08, POLY)
    p('Handguard', (0.055, 0.3, 0.06), 0.66, 0.0, POLY, 0.01)
    p('Optic', (0.04, 0.1, 0.05), 0.4, 0.075)
    b = cyl('Barrel', 0.011, 0.22, (0, 0.91, 0.0), 16, GUNM, rot=(90, 0, 0)); b.parent = root
    fh = cyl('FlashHider', 0.016, 0.05, (0, 1.03, 0.0), 12, GUNM, rot=(90, 0, 0)); fh.parent = root
    return root, root.matrix_basis

# ================================================================ player (green) aiming, enemy (dark) behind cover
JP = {'pelvis': (0, 0, 1.0), 'chest': (0.0, 0.06, 1.38), 'neck': (0.0, 0.08, 1.56), 'head': (0.02, 0.12, 1.7),
      'hipL': (-0.12, 0, 0.97), 'kneeL': (-0.17, 0.22, 0.55), 'ankleL': (-0.19, 0.16, 0.1),
      'hipR': (0.12, 0, 0.97), 'kneeR': (0.18, -0.12, 0.52), 'ankleR': (0.22, -0.32, 0.1),
      'shL': (-0.2, 0.08, 1.48), 'elL': (-0.16, 0.36, 1.27), 'haL': (0.0, 0.58, 1.4),
      'shR': (0.2, 0.04, 1.48), 'elR': (0.34, 0.12, 1.26), 'haR': (0.12, 0.27, 1.36)}
SUIT_P = fabric_mat('SuitGreen', (0.12, 0.14, 0.1)); ARM_P = armor_mat('ArmorOD', (0.3, 0.34, 0.2))
player, _ = figure('Player', JP, SUIT_P, ARM_P, (0.4, 0.95, 1.0))
rP, _ = rifle('RifleP', (0.14, 0.0, 1.47), (0.06, 1.1, 1.43))
pl_root = bpy.data.objects.new('PlayerRoot', None); link(pl_root)
for o in (player, rP): o.parent = pl_root
pl_root.rotation_euler = (0, 0, math.radians(8))

JE = {k: (v[0], v[1], v[2]) for k, v in JP.items()}
SUIT_E = fabric_mat('SuitDark', (0.05, 0.05, 0.06)); ARM_E = armor_mat('ArmorLunar', (0.16, 0.17, 0.19), (0.6, 0.6, 0.62))
enemy, _ = figure('Enemy', JE, SUIT_E, ARM_E, (1.0, 0.15, 0.1))
rE, _ = rifle('RifleE', (0.14, 0.0, 1.47), (0.06, 1.1, 1.43))
en_root = bpy.data.objects.new('EnemyRoot', None); link(en_root)
for o in (enemy, rE): o.parent = en_root
EPOS = Vector((-1.3, 15.5, 0.0))
en_root.location = EPOS; en_root.rotation_euler = (0, 0, math.radians(180 + 6))

# ================================================================ yard: concrete, barriers, containers, lamps
cm, nb, out = new_mat('Concrete')
geo = nb.n('NewGeometry'); sep = nb.n('SeparateXYZ'); nb.l(geo, 'Position', sep, 0)
n1 = nb.noise(0.35, 8, 0.65); n2 = nb.noise(6.0, 8, 0.6)
vr = nb.n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Scale=0.6, Randomness=1.0)
crack = nb.math('MULTIPLY', nb.maprange((vr, 'Distance'), 0.0, 0.006, 1.0, 0.0), nb.maprange((n2, 'Fac'), 0.45, 0.6), True)
base = nb.mix(nb.maprange((n1, 'Fac'), 0.3, 0.7), lin((0.27, 0.26, 0.25)), lin((0.42, 0.41, 0.39)))
stain = nb.maprange((nb.noise(0.9, 6, 0.7), 'Fac'), 0.55, 0.7)
base = nb.mix(nb.math('MULTIPLY', stain, 0.6), base, lin((0.12, 0.11, 0.1)))
stripe = nb.math('MULTIPLY', nb.maprange(nb.math('ABSOLUTE', nb.math('SUBTRACT', (sep, 'X'), 3.4)), 0.07, 0.09, 1.0, 0.0), nb.maprange((n2, 'Fac'), 0.32, 0.45), True)
base = nb.mix(stripe, base, lin((0.85, 0.62, 0.1)))
base = nb.mix(crack, base, lin((0.05, 0.05, 0.05)))
wet = nb.maprange((nb.noise(0.5, 4, 0.5), 'Fac'), 0.5, 0.6)
principled(nb, out, Base__Color=base, Roughness=nb.mixf(wet, nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.7, 0.9), 0.18), Normal=nb.bump(nb.math('SUBTRACT', (n2, 'Fac'), crack), 0.25, 0.01))
box('Ground', (200, 200, 0.2), (0, 40, -0.1), cm)
def barrier(loc, rz=0.0, L=3.0):
    prof = [(-0.3, 0), (0.3, 0), (0.3, 0.08), (0.12, 0.3), (0.1, 0.95), (-0.1, 0.95), (-0.12, 0.3), (-0.3, 0.08)]
    V = [(x_ * 1.0, -L / 2, z) for x_, z in prof] + [(x_, L / 2, z) for x_, z in prof]; n = len(prof)
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj('Barrier', V, F, cm); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz))
    b = o.modifiers.new('bev', 'BEVEL'); b.width = 0.02; b.segments = 2; b.limit_method = 'ANGLE'
    return o
barrier((-1.2, 14.6, 0), 92, 3.2); barrier((-4.2, 6.0, 0), 75, 3.0); barrier((3.4, 9.8, 0), 100, 3.0); barrier((6.0, 21, 0), 80, 3.0)
def container(loc, rz, col, h=2.6):
    m_, nb, out = new_mat('Container'); tc = nb.n('TexCoord')
    w = nb.n('TexWave', _wave_type='BANDS', _bands_direction='X', Scale=3.2, _wave_profile='TRI'); nb.l(tc, 'Object', w, 'Vector')
    n = nb.noise(3.0, 8, 0.65); rust = nb.maprange((n, 'Fac'), 0.55, 0.7)
    em = edge_mask(nb, 0.03)
    c = nb.mix(nb.math('MAXIMUM', rust, nb.math('MULTIPLY', em, 0.8)), lin(col), lin((0.3, 0.13, 0.05)))
    principled(nb, out, Base__Color=c, Roughness=0.65, Metallic=0.3, Normal=nb.bump((w, 'Fac'), 0.6, 0.04))
    box('Container', (6.0, 2.4, h), (loc[0], loc[1], loc[2] + h / 2), m_, bevel=0.04, rot=(0, 0, rz))
container((-8.5, 13, 0), 68, (0.45, 0.12, 0.08)); container((-8.8, 13.4, 2.6), 64, (0.12, 0.28, 0.45))
container((8.5, 18, 0), -72, (0.2, 0.35, 0.22)); container((-6, 28, 0), 10, (0.6, 0.42, 0.12)); container((4, 32, 0), -8, (0.45, 0.12, 0.08)); container((4.4, 32.2, 2.6), -12, (0.4, 0.4, 0.42))
wm, nb, out = new_mat('Warehouse'); n = nb.noise(2.0, 6)
principled(nb, out, Base__Color=nb.mix((n, 'Fac'), lin((0.12, 0.13, 0.15)), lin((0.2, 0.2, 0.22))), Roughness=0.7, Metallic=0.4)
box('Warehouse', (70, 8, 18), (0, 62, 9), wm)
win = emit('WinGlow', (1.0, 0.75, 0.45), 3.0)
for k in range(11): box('HighWin', (3.2, 0.1, 1.0), (-30 + k * 6, 57.95, 14.5), win)
box('Door', (9, 0.1, 8), (4, 57.95, 4.0), emit('DoorGlow', (1.0, 0.6, 0.3), 1.4))
# sodium lamps
pole = armor_mat('Pole', (0.2, 0.2, 0.2))
lampg = emit('LampGlow', (1.0, 0.62, 0.3), 25.0)
for (x, y) in ((-5.5, 9), (6.5, 14), (-3.5, 24), (9, 30)):
    cyl('LampPole', 0.08, 7, (x, y, 3.5), 12, pole)
    box('LampHead', (0.6, 0.3, 0.12), (x + 0.3 * (1 if x < 0 else -1), y, 7.0), lampg)
    light('SPOT', (x + 0.3 * (1 if x < 0 else -1), y, 6.9), 900, (1.0, 0.62, 0.32), rot=(0, 0, 0), spot=110, blend=0.8, size=0.3)

# ================================================================ action: muzzle flash, tracers, sparks
bpy.context.view_layer.update()
mz = rP.matrix_world @ Vector((0, 1.08, 0.0))
fwd = (rP.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
flash = emit('Flash', (1.0, 0.7, 0.3), 60.0)
for k in range(5):
    a = k * math.pi / 5
    bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=True, segments=6, radius1=0.035, radius2=0.0, depth=0.32 if k == 0 else 0.18)
    o = bm_obj('FlashCone', bmx, flash); o.location = mz + fwd * (0.15 if k == 0 else 0.05)
    dd = fwd if k == 0 else (fwd * 0.5 + Vector((math.cos(a * 2), 0, math.sin(a * 2))) * 0.8).normalized()
    o.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
light('POINT', mz + fwd * 0.12, 120, (1.0, 0.65, 0.3), size=0.05, name='MuzzleLight')
tr = emit('Tracer', (1.0, 0.85, 0.5), 30.0); trE = emit('TracerE', (1.0, 0.2, 0.12), 30.0)
def tracer(a, b, mat, r=0.012):
    d = b - a; o = cyl('Tracer', r, d.length, (a + b) / 2, 8, mat, r2=r * 0.4); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
hit = EPOS + Vector((0.25, -0.75, 0.82))
tracer(mz + fwd * 2.5, mz + fwd * 2.5 + (hit - mz).normalized() * 3.2, tr)
tracer(mz + fwd * 8.5, mz + fwd * 8.5 + (hit - mz).normalized() * 2.4, tr)
src = EPOS + Vector((0.05, -1.1, 1.43))
tracer(src + (Vector((1.6, -0.5, 1.6)) - src).normalized() * 4.0, src + (Vector((1.6, -0.5, 1.6)) - src).normalized() * 7.0, trE)
sp = emit('Spark', (1.0, 0.75, 0.35), 40.0)
for k in range(22):
    d = Vector((R.uniform(-1, 1), R.uniform(-1, -0.1), R.uniform(-0.1, 1))).normalized(); L = R.uniform(0.08, 0.35)
    a = hit + d * R.uniform(0.0, 0.25); tracer(a, a + d * L, sp, r=0.004)
light('POINT', hit + Vector((0, -0.2, 0.1)), 40, (1.0, 0.65, 0.3), size=0.1, name='HitLight')

# ================================================================ sky, fog, camera
light('SUN', (0, 0, 50), 1.6, (1.0, 0.55, 0.35), rot=(82, 0, 160), angle=2)
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); nrm = nb.n('VectorMath', _operation='NORMALIZE'); nb.l(tc, 'Generated', nrm, 0)
sep = nb.n('SeparateXYZ'); nb.l(nrm, 'Vector', sep, 0)
grad = nb.ramp(nb.maprange((sep, 'Z'), -0.05, 0.6), [(0.0, lin((0.95, 0.5, 0.28))), (0.12, lin((0.72, 0.38, 0.4))), (0.4, lin((0.25, 0.22, 0.42))), (1.0, lin((0.06, 0.08, 0.2)))])
bg = nb.n('Background', Strength=0.9); nb.set(bg, 'Color', grad); nb.l(bg, 0, wout, 'Surface')
light('AREA', (2.6, -3.2, 3.2), 260, (0.62, 0.75, 1.0), target=(0.1, 0.1, 1.35), size=1.2, name='PlayerKey')
light('AREA', (-2.4, -1.0, 2.2), 90, (1.0, 0.7, 0.5), target=(0.0, 0.2, 1.3), size=0.8, name='PlayerRim')
camera((1.12, -2.15, 1.86), (-0.9, 15.0, 1.15), lens=32)
render('shooter', dict(fog=((0.55, 0.42, 0.42), 0, 1, 10, 260, 1), bloom=(0.75, 0.6), exposure=0.1, vignette=0.2, grade={'sat': 1.05, 'punch': 0.6}), grain=0.012, ca=0.8)
