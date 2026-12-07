"""Character study: a stone golem in a foggy clearing. Chipped rock, moss, lichen, glowing cracks around an amber core."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
R = random.Random(11)
def lin(c): return tuple(x ** 2.2 for x in c)
CORE = Vector((0.0, -0.42, 1.66))

# ================================================================ materials
def rock_mat(name, glow=True):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); geo = nb.n('NewGeometry')
    n1 = nb.noise(3.5, 8, 0.62, vec=(tc, 'Object')); n2 = nb.noise(22.0, 6, 0.6, vec=(tc, 'Object'))
    base = nb.mix(nb.maprange((n1, 'Fac'), 0.35, 0.68), lin((0.24, 0.225, 0.21)), lin((0.42, 0.40, 0.37)))
    base = nb.mix(nb.math('MULTIPLY', nb.maprange((n2, 'Fac'), 0.4, 0.7), 0.35), base, lin((0.30, 0.26, 0.22)))
    # chipped / worn edges: lighter fresh stone where pointiness is high
    pt = nb.maprange((geo, 'Pointiness'), 0.5, 0.56)
    base = nb.mix(nb.math('MULTIPLY', pt, 0.55), base, lin((0.58, 0.56, 0.52)))
    # lichen spots
    vl = nb.n('TexVoronoi', Scale=9.0, Randomness=1.0); nb.l(tc, 'Object', vl, 'Vector')
    spot = nb.math('MULTIPLY', nb.maprange((vl, 'Distance'), 0.0, 0.16, 1.0, 0.0), nb.maprange((vl, 'Color'), 0.0, 1.0), True)
    spot = nb.math('GREATER_THAN', nb.math('MULTIPLY', spot, nb.maprange((n2, 'Fac'), 0.3, 0.6)), 0.38)
    base = nb.mix(nb.math('MULTIPLY', spot, 0.85), base, lin((0.66, 0.64, 0.46)))
    # moss on upward faces
    sep = nb.n('SeparateXYZ'); nb.l(geo, 'Normal', sep, 0)
    n3 = nb.noise(6.0, 8, 0.7)
    moss = nb.math('MULTIPLY', nb.maprange((sep, 'Z'), 0.45, 0.85), nb.maprange((n3, 'Fac'), 0.42, 0.6), True)
    mcol = nb.mix((n2, 'Fac'), lin((0.17, 0.30, 0.07)), lin((0.36, 0.46, 0.14)))
    base = nb.mix(moss, base, mcol)
    # dirt in crevices
    ao = nb.n('AmbientOcclusion', Distance=0.12, _samples=8)
    base = nb.mix(nb.math('MULTIPLY', nb.math('SUBTRACT', 1.0, (ao, 'AO'), True), 0.9), base, lin((0.06, 0.05, 0.04)), 'MULTIPLY')
    rough = nb.mixf(moss, nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.72, 0.92), 0.97)
    h = nb.math('ADD', (n2, 'Fac'), nb.math('MULTIPLY', (n1, 'Fac'), 0.5))
    p = principled(nb, out, Base__Color=base, Roughness=rough, Sheen__Weight=nb.math('MULTIPLY', moss, 0.6))
    if glow:
        cr = nb.n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Scale=3.2, Randomness=0.9); nb.l(tc, 'Object', cr, 'Vector')
        line = nb.maprange((cr, 'Distance'), 0.0, 0.022, 1.0, 0.0)
        pos = nb.n('VectorMath', _operation='DISTANCE'); nb.l(geo, 'Position', pos, 0); nb.set(pos, 1, tuple(CORE))
        near = nb.maprange((pos, 'Value'), 0.12, 0.85, 1.0, 0.0)
        brk = nb.maprange((nb.noise(2.5, 4, 0.5, vec=(tc, 'Object')), 'Fac'), 0.47, 0.58)
        glowm = nb.math('MULTIPLY', nb.math('MULTIPLY', line, near, True), brk, True)
        nb.set(p, 'Emission Color', lin((1.0, 0.42, 0.08)))
        nb.set(p, 'Emission Strength', nb.math('MULTIPLY', glowm, 9.0))
        h = nb.math('SUBTRACT', h, nb.math('MULTIPLY', line, nb.math('MULTIPLY', brk, 0.8)))
    nb.set(p, 'Normal', nb.bump(h, 0.35, 0.02))
    return m

ROCK_G = rock_mat('GolemRock', True)
ROCK = rock_mat('Rock', False)

TEX1 = bpy.data.textures.new('rockA', 'CLOUDS'); TEX1.noise_scale = 0.45; TEX1.noise_depth = 3
TEX2 = bpy.data.textures.new('rockB', 'CLOUDS'); TEX2.noise_scale = 0.07; TEX2.noise_depth = 2
TEX3 = bpy.data.textures.new('rockC', 'VORONOI'); TEX3.noise_scale = 0.3; TEX3.distance_metric = 'DISTANCE'

def rock(name, size, loc, rot=(0, 0, 0), seed=0, mat=None, npts=26, voxel=None, disp=1.0):
    Rr = random.Random(seed)
    bm = bmesh.new()
    for _ in range(npts):
        v = Vector((Rr.gauss(0, 1), Rr.gauss(0, 1), Rr.gauss(0, 1))).normalized() * Rr.uniform(0.82, 1.0)
        bm.verts.new((v.x * size[0], v.y * size[1], v.z * size[2]))
    res = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.delete(bm, geom=list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    ob = bm_obj(name, bm, mat or ROCK_G)
    ob.location = loc; ob.rotation_euler = [math.radians(a) for a in rot]
    ms = min(size)
    bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.09 * ms; bv.segments = 3; bv.limit_method = 'NONE'
    rm = ob.modifiers.new('rem', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel or max(0.008, ms / 22)
    for tex, st in ((TEX1, 0.07), (TEX3, -0.035), (TEX2, 0.012)):
        d = ob.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = st * ms / 0.4 * disp; d.texture_coords = 'GLOBAL'; d.mid_level = 0.5
    ob.data.shade_smooth()
    return ob

# ================================================================ golem (local frame: faces -Y)
parts = []
def P(*a, **k): ob = rock(*a, **k); parts.append(ob); return ob
P('Pelvis', (0.5, 0.38, 0.34), (0, 0.05, 0.98), (8, 0, 0), 1)
P('Torso', (0.92, 0.62, 0.78), (0, 0.06, 1.68), (-16, 0, 3), 2)
P('Back', (0.62, 0.42, 0.5), (0.05, 0.38, 2.05), (-30, 6, 0), 3)
P('Head', (0.3, 0.29, 0.27), (0.02, -0.42, 2.22), (10, 0, -6), 4)
P('Brow', (0.34, 0.14, 0.1), (0.02, -0.6, 2.33), (12, 0, -4), 5)
P('Jaw', (0.26, 0.2, 0.12), (0.02, -0.5, 2.05), (-5, 0, 3), 6)
for sx, sd, sc_ in ((-1, 10, 1.0), (1, 20, 1.12)):   # asymmetric shoulders
    P('Shoulder', (0.46 * sc_, 0.42 * sc_, 0.42 * sc_), (sx * 0.86, 0.02, 2.0), (0, sx * 12, 0), sd)
    P('UpperArm', (0.3, 0.3, 0.46), (sx * 1.08, -0.1, 1.48), (12, sx * -10, 0), sd + 1)
    P('Forearm', (0.33, 0.32, 0.5), (sx * 1.16, -0.32 - (0.1 if sx > 0 else 0), 0.86), (18, sx * -4, 0), sd + 2)
    P('Fist', (0.42, 0.42, 0.36), (sx * 1.2, -0.48 - (0.12 if sx > 0 else 0), 0.3), (0, 0, sx * 10), sd + 3)
    P('Thigh', (0.34, 0.34, 0.44), (sx * 0.38, 0.06, 0.6), (0, sx * 6, 0), sd + 4)
    P('Foot', (0.38, 0.5, 0.24), (sx * 0.44, -0.12, 0.16), (0, 0, sx * -8), sd + 5)
# core + eyes
cm, nb, out = new_mat('Core')
lw = nb.n('LayerWeight', Blend=0.5)
e = nb.n('Emission', Strength=26.0); nb.set(e, 'Color', nb.mix((lw, 'Facing'), lin((1.0, 0.82, 0.45)), lin((1.0, 0.38, 0.05)))); nb.l(e, 0, out, 'Surface')
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.14)
for v in bm.verts: v.co += v.co.normalized() * R.uniform(-0.02, 0.02)
core = bm_obj('Core', bm, cm); core.location = CORE; core.scale = (1, 0.8, 1.25); parts.append(core)
em, nb, out = new_mat('Eye'); e = nb.n('Emission', Color=lin((1.0, 0.62, 0.2)), Strength=40.0); nb.l(e, 0, out, 'Surface')
for sx in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.035)
    ey = bm_obj('Eye', bm, em, smooth=True); ey.location = (0.02 + sx * 0.1, -0.66, 2.23); ey.scale = (1.4, 0.6, 0.7); parts.append(ey)
# amber crystal shards growing from the back/shoulders
xm, nb, out = new_mat('Crystal')
lw = nb.n('LayerWeight', Blend=0.3)
p = principled(nb, out, Base__Color=lin((1.0, 0.55, 0.2)), Transmission__Weight=0.7, Roughness=0.12, IOR=1.6)
nb.set(p, 'Emission Color', lin((1.0, 0.45, 0.1))); nb.set(p, 'Emission Strength', nb.maprange((lw, 'Facing'), 0, 1, 4.0, 0.6))
def shard(loc, rot, h, r):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.9, depth=h)
    top = [v for v in bm.verts if v.co.z > 0]
    tip = bm.verts.new((0, 0, h / 2 + r * 1.6))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z > 0 for v in f.verts)], context='FACES')
    bm.verts.ensure_lookup_table()
    ring = sorted(top, key=lambda v: math.atan2(v.co.y, v.co.x))
    for i in range(len(ring)): bm.faces.new((ring[i], ring[(i + 1) % len(ring)], tip))
    ob = bm_obj('Shard', bm, xm); ob.location = loc; ob.rotation_euler = [math.radians(a) for a in rot]; parts.append(ob)
for loc, rot, h, r in (((0.25, 0.48, 2.35), (-38, 18, 0), 0.5, 0.07), ((0.0, 0.55, 2.3), (-30, -5, 20), 0.62, 0.085), ((-0.22, 0.45, 2.28), (-34, -22, 0), 0.42, 0.06),
                       ((0.98, 0.18, 2.32), (-15, 30, 0), 0.36, 0.055), ((-0.84, 0.15, 2.3), (-20, -28, 0), 0.28, 0.045), ((0.1, 0.62, 2.0), (-62, 0, 0), 0.3, 0.05)):
    shard(loc, rot, h, r)
golem = bpy.data.objects.new('Golem', None); link(golem)
for p in parts: p.parent = golem
golem.rotation_euler = (0, 0, math.radians(-16))
bpy.context.view_layer.update()
light('POINT', golem.matrix_world @ (CORE + Vector((0, -0.25, 0))), 70, (1.0, 0.5, 0.15), size=0.12, name='CoreLight')
bpy.context.view_layer.update()
light('POINT', golem.matrix_world @ Vector((0.02, -0.82, 2.23)), 4, (1.0, 0.6, 0.2), size=0.05, name='EyeLight')

# ================================================================ ground, grass, pebbles, forest
gm, nb, out = new_mat('Ground')
tc = nb.n('TexCoord'); n1 = nb.noise(0.6, 6, 0.6, vec=(tc, 'Object')); n2 = nb.noise(7.0, 8, 0.65, vec=(tc, 'Object'))
col = nb.mix(nb.maprange((n1, 'Fac'), 0.38, 0.62), lin((0.13, 0.10, 0.07)), lin((0.15, 0.22, 0.07)))
lv = nb.n('TexVoronoi', Scale=40.0); nb.l(tc, 'Object', lv, 'Vector')
leaf = nb.math('MULTIPLY', nb.maprange((lv, 'Distance'), 0.0, 0.2, 1.0, 0.0), nb.math('GREATER_THAN', (lv, 'Color'), 0.86), True)
col = nb.mix(leaf, col, nb.mix((n2, 'Fac'), lin((0.48, 0.22, 0.07)), lin((0.62, 0.45, 0.16))))
principled(nb, out, Base__Color=col, Roughness=0.93, Normal=nb.bump((n2, 'Fac'), 0.5, 0.03))
def gz(x, y):
    return 0.25 * noise.fractal(Vector((x * 0.25, y * 0.25, 0.5)), 1.0, 2.0, 4) * min(1, math.hypot(x, y) / 3.5) + 0.05 * noise.noise(Vector((x * 1.5, y * 1.5, 2)))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=180, y_segments=180, size=20)
for v in bm.verts: v.co.z = gz(v.co.x, v.co.y + 6)
ground = bm_obj('Ground', bm, gm, smooth=True); ground.location = (0, 6, 0)
# grass (hair) around the golem
gpatch_bm = bmesh.new(); bmesh.ops.create_grid(gpatch_bm, x_segments=60, y_segments=60, size=4.5)
for v in gpatch_bm.verts: v.co.z = gz(v.co.x, v.co.y + 0.5) - 0.004
gp = bm_obj('GrassPatch', gpatch_bm, gm); gp.location = (0, 0.5, 0)
hm, nb, out = new_mat('Grass')
hi = nb.n('HairInfo')
col = nb.mix((hi, 'Random'), lin((0.30, 0.42, 0.12)), lin((0.58, 0.56, 0.22)))
col = nb.mix(nb.math('POWER', (hi, 'Intercept'), 0.5), lin((0.05, 0.07, 0.025)), col)
principled(nb, out, Base__Color=col, Roughness=0.6, Transmission__Weight=0.0)
gp.data.materials.append(hm)
ps_mod = gp.modifiers.new('grass', 'PARTICLE_SYSTEM'); ps = ps_mod.particle_system.settings
if os.environ.get('NOGRASS'): ps_mod.show_render = False; ps_mod.show_viewport = False
ps.type = 'HAIR'; ps.count = 9000; ps.hair_length = 0.15; ps.use_advanced_hair = False
ps.material = 2; ps.render_type = 'PATH'; ps.child_type = 'INTERPOLATED'; ps.child_percent = 6; ps.rendered_child_count = 6
ps.root_radius = 0.004; ps.tip_radius = 0.0; ps.radius_scale = 1.0
ps.child_length = 1.0; ps.child_length_threshold = 0.3; ps.clump_factor = 0.2; ps.roughness_2 = 0.03; ps.roughness_endpoint = 0.04
ps.hair_length = 0.15
print('hair', ps.hair_length, ps.normal_factor, ps.factor_random)
for k in range(140):   # pebbles
    a = R.uniform(0, 6.3); d = R.uniform(0.9, 4.5)
    x, y = math.cos(a) * d, math.sin(a) * d * 0.8 + 0.3
    z = gz(x, y)
    s_ = R.uniform(0.03, 0.14)
    rock('Pebble', (s_ * R.uniform(1, 1.6), s_, s_ * 0.6), (x, y, z), (0, 0, R.uniform(0, 360)), 100 + k, ROCK, npts=14, voxel=max(0.006, s_ / 8))
for (x, y, s_) in ((-2.2, 1.6, 0.55), (2.6, 2.4, 0.7), (-3.4, 4.5, 0.9), (1.8, -1.6, 0.32)):
    rock('Boulder', (s_ * 1.3, s_, s_ * 0.8), (x, y, s_ * 0.3), (0, 0, R.uniform(0, 360)), int(x * 10 + y), ROCK)
bark, nb, out = new_mat('Bark')
tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(6, 6, 0.6)); nb.l(tc, 'Object', mp, 'Vector')
n = nb.noise(4.0, 8, 0.7, vec=(mp, 'Vector'), distortion=1.5)
principled(nb, out, Base__Color=nb.mix((n, 'Fac'), lin((0.08, 0.065, 0.05)), lin((0.2, 0.17, 0.14))), Roughness=0.9, Normal=nb.bump((n, 'Fac'), 0.8, 0.05))
for k in range(46):
    x = R.uniform(-16, 16); y = R.uniform(6, 34)
    if abs(x) < 2.2 and y < 12: continue
    r = R.uniform(0.22, 0.55)
    t = cyl('Trunk', r, 18, (x, y, 8), 14, bark, r2=r * 0.7, rot=(R.uniform(-3, 3), R.uniform(-3, 3), 0))

# ================================================================ lights, world, camera
light('AREA', (-3.4, -4.2, 4.6), 520, (1.0, 0.9, 0.78), target=(0, 0, 1.3), size=2.2, name='Key')
light('AREA', (3.2, 3.6, 3.6), 900, (0.55, 0.7, 1.0), target=(0, 0, 1.5), size=1.6, name='Rim')
light('AREA', (-3.6, 3.0, 2.4), 300, (0.5, 0.65, 1.0), target=(0, 0, 1.4), size=1.4, name='Rim2')
light('SUN', (0, 0, 10), 0.6, (0.7, 0.8, 1.0), rot=(30, 0, 160), angle=3)
wnt, wout = world_nodes(); nb = NB(wnt)
bg = nb.n('Background', Color=lin((0.30, 0.38, 0.45)), Strength=0.22); nb.l(bg, 0, wout, 'Surface')
camera((1.15, -5.9, 0.72), (0.05, 0.0, 1.32), lens=47, fstop=2.8, focus=5.85)
render('golem', dict(fog=((0.36, 0.44, 0.52), 0, 1, 4.0, 34.0, 0.7), bloom=(0.75, 0.6), exposure=0.1, vignette=0.22, grade={'sat': 1.02, 'punch': 0.6}))
