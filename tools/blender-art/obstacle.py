"""Obstacle Assault key art: prototype-grid obstacle course built from the game's MovingPlatform mechanics
(ping-pong movement over MoveDistance, constant RotationVelocity), with a runner mid-jump. Motion blur from
the platform velocities."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
R = random.Random(4)
def lin(c): return tuple(x ** 2.2 for x in c)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.frame_start, sc.frame_end = 1, 3; sc.frame_set(2)
FPS = 24

def grid_mat(name, col, line=(0.92, 0.92, 0.95), rough=0.5):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); geo = nb.n('NewGeometry')
    nrm = nb.n('VectorTransform', _vector_type='NORMAL', _convert_from='WORLD', _convert_to='OBJECT'); nb.l(geo, 'Normal', nrm, 0)
    ns = nb.n('SeparateXYZ'); nb.l(nrm, 0, ns, 0)
    ps = nb.n('SeparateXYZ'); nb.l(tc, 'Object', ps, 0)
    major = None; minor = None
    for ax in ('X', 'Y', 'Z'):
        inface = nb.math('SUBTRACT', 1.0, nb.math('ABSOLUTE', (ns, ax)), True)
        for step, w, acc in ((1.0, 0.025, 'major'), (0.25, 0.012, 'minor')):
            f = nb.math('FRACT', nb.math('DIVIDE', nb.math('ADD', (ps, ax), step * 0.5), step))
            d = nb.math('ABSOLUTE', nb.math('SUBTRACT', f, 0.5))
            l = nb.math('MULTIPLY', nb.maprange(d, 0.5 - w / step, 0.5, 0.0, 1.0), inface, True)
            if acc == 'major': major = l if major is None else nb.math('MAXIMUM', major, l)
            else: minor = l if minor is None else nb.math('MAXIMUM', minor, l)
    c = nb.mix(nb.math('MULTIPLY', minor, 0.35), lin(col), lin(line))
    c = nb.mix(nb.math('MULTIPLY', major, 0.85), c, lin(line))
    principled(nb, out, Base__Color=c, Roughness=nb.mixf(major, rough, 0.35))
    return m

GREY = grid_mat('Grid', (0.42, 0.43, 0.46))
DARK = grid_mat('GridDark', (0.2, 0.21, 0.24))
BLUE = grid_mat('GridBlue', (0.18, 0.5, 0.92))
ORNG = grid_mat('GridOrange', (0.98, 0.52, 0.15))
PINK = grid_mat('GridPink', (0.95, 0.35, 0.55))
TEAL = grid_mat('GridTeal', (0.15, 0.75, 0.68))

def plat(name, size, loc, mat, rot=0.0):
    return box(name, size, loc, mat, bevel=0.04, rot=(0, 0, rot))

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

# ================================================================ course
plat('Start', (7, 7, 1.0), (0, 0, -0.5), GREY)
plat('StartTrim', (7.1, 0.3, 1.02), (0, 3.4, -0.5), DARK)
m1 = plat('Mover1', (3.2, 3.2, 0.5), (1.8, 8.6, 0.0), BLUE); move_anim(m1, (420, 0, 0))
r1 = plat('Spinner', (9.0, 1.7, 0.5), (0.0, 15.0, 0.6), ORNG, rot=35); rot_anim(r1, 90)
cyl('SpinnerHub', 0.6, 0.7, (0, 15.0, 0.55), 32, DARK)
steps = [((-2.4, 21.5, 1.4), PINK, (0, 0, 220)), ((0.4, 24.6, 2.4), TEAL, None), ((3.0, 27.4, 3.4), PINK, (0, 0, -260)), ((0.8, 30.8, 4.2), BLUE, (380, 0, 0))]
for i, (p, mt, v) in enumerate(steps):
    o = plat(f'Step{i}', (2.4, 2.4, 0.45), p, mt)
    if v: move_anim(o, v)
plat('Mid', (6, 5, 0.8), (0, 36.5, 4.2), GREY)
sw = bpy.data.objects.new('Sweeper', None); link(sw); sw.location = (0, 36.5, 4.6)
cyl('SweepPivot', 0.45, 2.2, (0, 0, 1.1), 24, DARK).parent = sw
arm = box('SweepArm', (6.4, 0.45, 0.45), (2.2, 0, 1.0), ORNG, bevel=0.03); arm.parent = sw
sw.rotation_euler = (0, 0, math.radians(-30)); rot_anim(sw, -140)
for i, (p, mt) in enumerate((((-2.8, 42.2, 5.6), TEAL), ((0.2, 45.6, 6.6), PINK))):
    o = plat(f'Hop{i}', (2.2, 2.2, 0.45), p, mt); rot_anim(o, 120 if i else -120)
plat('Goal', (5.5, 5.5, 1.0), (1.2, 51.5, 7.2), GREY)
fl = simple_mat('Flag', lin((0.25, 0.85, 0.35)), 0.6)
cyl('FlagPole', 0.07, 3.6, (2.6, 52.6, 9.5), 12, simple_mat('Pole', lin((0.9, 0.9, 0.92)), 0.3, 1.0))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=12, y_segments=6, size=0.6)
for v in bm.verts: v.co.z = 0.12 * math.sin(v.co.x * 5.0); v.co.x = (v.co.x + 0.6) * 1.1
fo = bm_obj('Flag', bm, fl, smooth=True); fo.rotation_euler = (math.radians(90), 0, math.radians(200)); fo.location = (2.6, 52.6, 10.6)
glow, nb, out = new_mat('GoalGlow')
geo = nb.n('NewGeometry'); sep = nb.n('SeparateXYZ'); nb.l(geo, 'Position', sep, 0)
fade = nb.maprange((sep, 'Z'), 7.7, 10.2, 1.0, 0.0)
e = nb.n('Emission', Color=lin((0.35, 1.0, 0.55)), Strength=4.0); tr = nb.n('BsdfTransparent')
mx = nb.n('MixShader'); nb.set(mx, 'Fac', fade); nb.l(tr, 0, mx, 1); nb.l(e, 0, mx, 2); nb.l(mx, 0, out, 'Surface')
cyl('GoalBeam', 1.4, 2.6, (1.2, 51.5, 9.0), 48, glow, smooth=True)

# floating rocks / far islands for depth
rk = simple_mat('Rock', lin((0.45, 0.42, 0.4)), 0.85)
gr = simple_mat('Grass', lin((0.35, 0.62, 0.28)), 0.8)
for k in range(7):
    x = R.choice((-1, 1)) * R.uniform(45, 110); y = R.uniform(70, 200); z = R.uniform(-12, 6); s_ = R.uniform(2.5, 8)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=s_, radius2=0.2, depth=s_ * 1.6)
    for v in bm.verts: v.co += Vector((R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(-.3, .3))) * s_ * 0.25
    o = bm_obj('Island', bm, rk); o.location = (x, y, z - s_ * 0.8); o.rotation_euler = (math.pi, 0, R.uniform(0, 6))
    cyl('IslandTop', s_, 0.5, (x, y, z), 7, gr, rot=(0, 0, R.uniform(0, 60)), smooth=False)

# ================================================================ runner (metaball mannequin, mid-jump)
mb = bpy.data.metaballs.new('Runner'); mb.resolution = 0.03; mb.render_resolution = 0.012; mb.threshold = 0.6
runner = bpy.data.objects.new('Runner', mb); link(runner)
J = {
 'pelvis': (0, 0, 1.0), 'chest': (0, 0.08, 1.42), 'neck': (0, 0.12, 1.6), 'head': (0, 0.16, 1.78),
 'hipL': (-0.12, 0, 0.98), 'kneeL': (-0.14, 0.34, 0.72), 'ankleL': (-0.15, 0.22, 0.34), 'toeL': (-0.15, 0.36, 0.28),
 'hipR': (0.12, 0, 0.98), 'kneeR': (0.13, -0.16, 0.6), 'ankleR': (0.13, -0.5, 0.42), 'toeR': (0.13, -0.6, 0.32),
 'shL': (-0.22, 0.08, 1.52), 'elL': (-0.3, -0.2, 1.36), 'haL': (-0.3, -0.36, 1.5),
 'shR': (0.22, 0.08, 1.52), 'elR': (0.32, 0.3, 1.36), 'haR': (0.3, 0.46, 1.52),
}
J = {k: Vector(v) for k, v in J.items()}
def capsule(a, b, r):
    e = mb.elements.new(); e.type = 'CAPSULE'; a, b = J[a], J[b]; d = b - a
    e.co = (a + b) / 2; e.radius = r; e.size_x = d.length / 2
    e.rotation = d.to_track_quat('X', 'Z')
def ball(a, r, t='BALL', size=None):
    e = mb.elements.new(); e.type = t; e.co = J[a]; e.radius = r
    if size: e.size_x, e.size_y, e.size_z = size
capsule('pelvis', 'chest', 0.17); capsule('chest', 'neck', 0.12); ball('head', 0.16, 'ELLIPSOID', (0.8, 0.9, 1.05))
ball('chest', 0.2, 'ELLIPSOID', (1.15, 0.75, 1.0)); ball('pelvis', 0.17, 'ELLIPSOID', (1.1, 0.8, 0.8))
for s in 'LR':
    capsule('hip' + s, 'knee' + s, 0.085); capsule('knee' + s, 'ankle' + s, 0.068); capsule('ankle' + s, 'toe' + s, 0.055)
    capsule('sh' + s, 'el' + s, 0.065); capsule('el' + s, 'ha' + s, 0.055); ball('ha' + s, 0.065)
um, nb, out = new_mat('Mannequin')
lw = nb.n('LayerWeight', Blend=0.25)
principled(nb, out, Base__Color=nb.mix((lw, 'Facing'), lin((0.98, 0.42, 0.36)), lin((0.86, 0.3, 0.3))), Roughness=0.35, Coat__Weight=0.5)
mb.materials.append(um)
runner.location = (0.7, 5.2, 0.85); runner.rotation_euler = (math.radians(-14), 0, math.radians(-20))

for o in list(bpy.data.objects):
    linear_keys(o)

# ================================================================ sky, sun, water, camera
sun_dir = Vector((0.55, -0.35, 0.68)).normalized()
light('SUN', (0, 0, 50), 4.5, (1.0, 0.95, 0.86), target=tuple(-sun_dir * 10), angle=1.2)
wnt, wout = world_nodes(); nb = NB(wnt)
tc = nb.n('TexCoord'); nrm = nb.n('VectorMath', _operation='NORMALIZE'); nb.l(tc, 'Generated', nrm, 0)
sep = nb.n('SeparateXYZ'); nb.l(nrm, 'Vector', sep, 0)
grad = nb.ramp(nb.maprange((sep, 'Z'), -0.3, 0.7), [(0.0, lin((0.55, 0.7, 0.85))), (0.3, lin((0.82, 0.9, 0.98))), (0.5, lin((0.55, 0.75, 0.97))), (1.0, lin((0.22, 0.45, 0.88)))])
bg = nb.n('Background', Strength=1.0); nb.set(bg, 'Color', grad); nb.l(bg, 0, wout, 'Surface')
wm, nb, out = new_mat('Water')
n = nb.noise(0.6, 4, 0.5)
principled(nb, out, Base__Color=lin((0.12, 0.42, 0.55)), Roughness=0.08, Normal=nb.bump((n, 'Fac'), 0.2, 0.3))
box('Water', (600, 600, 0.1), (0, 120, -18), wm)
# clouds
cm = simple_mat('Cloud', lin((0.98, 0.98, 1.0)), 0.9)
for k in range(12):
    bx, by, bz = R.uniform(-140, 140), R.uniform(120, 320), R.uniform(10, 60)
    for _ in range(R.randint(4, 7)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R.uniform(5, 11))
        o = bm_obj('Cloud', bm, cm, smooth=True); o.location = (bx + R.uniform(-14, 14), by + R.uniform(-5, 5), bz + R.uniform(-2, 3)); o.scale = (1.5, 1, 0.6)
camera((3.0, -3.8, 4.6), (0.0, 17.0, -1.0), lens=26)
render('obstacle', dict(fog=((0.75, 0.85, 0.95), 0, 1, 40, 650, 1), bloom=(0.9, 0.35), exposure=-0.1, vignette=0.12, grade={'sat': 1.08, 'punch': 0.4}), grain=0.0, ca=0.6)
