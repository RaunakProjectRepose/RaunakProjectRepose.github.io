"""Cozy dusk study: a toadstool cottage on a grassy knoll at blue hour. Grass, flowers, little mushrooms and pebbles are
scattered by Geometry Nodes (Poisson distribution, density from a painted attribute that keeps the path and doorstep clear).
Warm windows and a lantern against a cool moonlit sky; fireflies; a wisp of chimney smoke."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import wood_mat, iron_mat, ao, lin

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=8)
sc.cycles.volume_bounces = 0
R = random.Random(5)
WARM = lin((1.0, 0.62, 0.28))

def hz(x, y):   # the knoll
    return 0.38 * math.exp(-(x * x + y * y) / 11.0) + 0.07 * noise.noise(Vector((x * 0.28, y * 0.28, 1.7))) - 0.002 * max(0.0, y - 6) ** 2
Z0 = hz(0, 0) - 0.12

# ================================================================ materials
def grass_mat(name, base, tip, transl=0.35):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0); oi = nb.n('ObjectInfo')
    c = nb.mix(nb.maprange((sep, 'Z'), 0.0, 0.32), lin(base), lin(tip))
    hsv = nb.n('HueSaturation', Saturation=1.0, Color=c)
    nb.set(hsv, 'Hue', nb.maprange((oi, 'Random'), 0, 1, 0.47, 0.53)); nb.set(hsv, 'Value', nb.maprange((oi, 'Random'), 0, 1, 0.78, 1.15))
    p = nb.n('BsdfPrincipled', Roughness=0.5); nb.set(p, 'Base Color', (hsv, 'Color'))
    tr = nb.n('BsdfTranslucent'); nb.set(tr, 'Color', (hsv, 'Color'))
    mx = nb.n('MixShader', Fac=transl); nb.l(p, 'BSDF', mx, 1); nb.l(tr, 0, mx, 2); nb.l(mx, 0, out, 'Surface')
    return m

def soft_mat(name, col, rough=0.6, sss=0.0, var=0.12, scale=6.0):
    m, nb, out = new_mat(name)
    n = nb.noise(scale, 5, 0.55); ri = (nb.n('NewGeometry'), 'Random Per Island')
    c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(x * (1 - var) for x in col)), lin(tuple(min(1, x * (1 + var)) for x in col)))
    c = nb.mix(nb.math('MULTIPLY', ri, 0.5), c, lin(tuple(x * 0.8 for x in col)))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.08), True)
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.7), c, lin((0.1, 0.08, 0.07)), 'MULTIPLY')
    principled(nb, out, Base__Color=c, Roughness=rough, Subsurface__Weight=sss, Subsurface__Radius=(0.3, 0.15, 0.08), Subsurface__Scale=0.05,
               Normal=nb.bump((n, 'Fac'), 0.12, 0.01))
    return m

def glow_mat(name, col, strength):
    m, nb, out = new_mat(name); e = nb.n('Emission', Color=col, Strength=strength); nb.l(e, 0, out, 'Surface'); return m

# stem: cream with fibrous vertical streaks, earthy at the foot
m, nb, out = new_mat('Stem')
tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0)
mp = nb.n('Mapping', Scale=(9.0, 9.0, 0.6)); nb.l(tc, 'Object', mp, 'Vector')
fib = nb.noise(6.0, 8, 0.6, vec=(mp, 'Vector')); n2 = nb.noise(3.0, 6, 0.6)
c = nb.mix(nb.maprange((fib, 'Fac'), 0.35, 0.65), lin((0.80, 0.73, 0.60)), lin((0.95, 0.90, 0.78)))
foot = nb.math('MULTIPLY', nb.maprange((sep, 'Z'), 0.75, -0.1), nb.maprange((n2, 'Fac'), 0.3, 0.6, 0.6, 1.2), True)
c = nb.mix(foot, c, lin((0.34, 0.26, 0.17)))
moss = nb.math('MULTIPLY', nb.maprange((sep, 'Z'), 0.35, 0.0), nb.maprange((n2, 'Fac'), 0.5, 0.62), True)
c = nb.mix(moss, c, lin((0.22, 0.32, 0.08)))
dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.12), True)
c = nb.mix(nb.math('MULTIPLY', dirt, 0.8), c, lin((0.18, 0.12, 0.08)), 'MULTIPLY')
principled(nb, out, Base__Color=c, Roughness=0.7, Subsurface__Weight=0.15, Subsurface__Radius=(0.4, 0.25, 0.12), Subsurface__Scale=0.08,
           Normal=nb.bump(nb.math('ADD', (fib, 'Fac'), nb.math('MULTIPLY', (n2, 'Fac'), 0.5)), 0.25, 0.02))
STEM = m
# cap: glossy red, a touch lighter and warmer towards the crown
m, nb, out = new_mat('Cap')
tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0); n = nb.noise(2.5, 6, 0.6); n2 = nb.noise(18.0, 4, 0.5)
c = nb.mix(nb.maprange((sep, 'Z'), Z0 + 2.6, Z0 + 4.1), lin((0.62, 0.07, 0.05)), lin((0.86, 0.22, 0.09)))
c = nb.mix(nb.math('MULTIPLY', nb.maprange((n, 'Fac'), 0.4, 0.7), 0.5), c, lin((0.45, 0.04, 0.04)))
principled(nb, out, Base__Color=c, Roughness=nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.28, 0.45), Coat__Weight=0.25, Coat__Roughness=0.2,
           Subsurface__Weight=0.1, Subsurface__Radius=(0.5, 0.1, 0.05), Subsurface__Scale=0.05, Normal=nb.bump((n2, 'Fac'), 0.06, 0.005))
CAP = m
SPOT = soft_mat('CapSpot', (0.96, 0.92, 0.82), 0.55, 0.2, 0.06, 14.0)
# gills: radial ridges
m, nb, out = new_mat('Gills')
tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0)
ang = nb.math('ARCTAN2', (sep, 'Y'), (sep, 'X')); rid = nb.math('SINE', nb.math('MULTIPLY', ang, 140.0))
c = nb.mix(nb.maprange(rid, -1, 1), lin((0.62, 0.52, 0.38)), lin((0.86, 0.78, 0.62)))
principled(nb, out, Base__Color=c, Roughness=0.8, Normal=nb.bump(rid, 0.5, 0.01))
GILLS = m
DOOR = wood_mat('DoorWood', (0.26, 0.14, 0.07), (0.50, 0.31, 0.15), grain_axis='Z', scale=5.0)
FRAMEW = wood_mat('FrameWood', (0.22, 0.13, 0.07), (0.42, 0.27, 0.14), grain_axis='Z', scale=6.0)
IRON = iron_mat('Iron')
STONE = soft_mat('Stone', (0.52, 0.53, 0.56), 0.85, 0.0, 0.18, 4.0)
PEBBLE = soft_mat('Pebble', (0.56, 0.55, 0.53), 0.8, 0.0, 0.25, 8.0)
WINDOW = glow_mat('WindowGlow', WARM, 9.0)
GRASS = grass_mat('Grass', (0.07, 0.16, 0.05), (0.42, 0.56, 0.18))
LEAFM = grass_mat('Bush', (0.06, 0.14, 0.05), (0.20, 0.34, 0.10), 0.3)

# ================================================================ ground: the knoll, with attributes that steer the scatter
def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); return (p - (a + ab * t)).length
PATH = [Vector((-0.15, -1.25)), Vector((0.45, -3.6)), Vector((1.4, -6.2)), Vector((2.2, -9.0))]
N, EXT = 150, 13.0
V, F, wgt, pth = [], [], [], []
for j in range(N + 1):
    for i in range(N + 1):
        x = -EXT + 2 * EXT * i / N; y = -EXT + 2 * EXT * j / N + 3.0
        V.append((x, y, hz(x, y)))
        p = Vector((x, y)); dp = min(seg_dist(p, a, b) for a, b in zip(PATH, PATH[1:]))
        path = max(0.0, min(1.0, (0.62 - dp) / 0.25)); house = max(0.0, min(1.0, (p.length - 1.2) / 0.45))
        nz = 0.5 + 0.5 * noise.noise(Vector((x * 0.6, y * 0.6, 4.2)))
        wgt.append(house * (1 - path) * (0.45 + 0.55 * nz)); pth.append(path)
for j in range(N):
    for i in range(N):
        a = j * (N + 1) + i; F.append((a, a + 1, a + N + 2, a + N + 1))
ground = mesh_obj('Ground', V, F, smooth=True)
me = ground.data
at = me.attributes.new('grass', 'FLOAT', 'POINT'); at.data.foreach_set('value', wgt)
at = me.attributes.new('path', 'FLOAT', 'POINT'); at.data.foreach_set('value', pth)
m, nb, out = new_mat('GroundMat')
att = nb.n('Attribute', _attribute_name='path'); n = nb.noise(3.0, 6, 0.6); n2 = nb.noise(25.0, 4, 0.6)
c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.08, 0.13, 0.04)), lin((0.16, 0.22, 0.07)))
dirtc = nb.mix(nb.maprange((n2, 'Fac'), 0.3, 0.7), lin((0.22, 0.16, 0.10)), lin((0.36, 0.28, 0.18)))
c = nb.mix(nb.maprange((att, 'Fac'), 0.2, 0.8), c, dirtc)
principled(nb, out, Base__Color=c, Roughness=0.9, Normal=nb.bump((n2, 'Fac'), 0.3, 0.01))
me.materials.append(m)

# ================================================================ scatter prototypes (each in its own collection, not in the scene)
def proto_coll(name): return bpy.data.collections.new(name)
def bm_add(bm, kind, mi, mat4, **kw):
    if kind == 'ico': res = bmesh.ops.create_icosphere(bm, subdivisions=kw.get('sub', 1), radius=kw.get('r', 1.0), matrix=mat4)
    else: res = bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get('seg', 8), radius1=kw['r1'], radius2=kw['r2'], depth=kw['d'], matrix=mat4)
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mi
def TRS(t, r=(0, 0, 0), s=(1, 1, 1)):
    return Matrix.Translation(Vector(t)) @ Euler(r).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))

GRASS_C = proto_coll('GrassProtos')
for k in range(5):
    Rr = random.Random(100 + k); bm = bmesh.new()
    for _ in range(Rr.randint(14, 24)):
        a = Rr.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        h = Rr.uniform(0.16, 0.34); lean = Rr.uniform(0.15, 0.55); w = Rr.uniform(0.008, 0.014); b0 = Vector((Rr.gauss(0, 0.025), Rr.gauss(0, 0.025), 0))
        ring = []
        for i in range(5):
            t = i / 4; p = b0 + d * lean * h * t * t + Vector((0, 0, h * t)); ww = w * (1 - t) + 0.0005
            ring.append((bm.verts.new(p - side * ww), bm.verts.new(p + side * ww)))
        for (a0, a1), (b0_, b1) in zip(ring, ring[1:]): bm.faces.new((a0, a1, b1, b0_))
    bm_obj(f'Tuft{k}', bm, GRASS, smooth=True, coll=GRASS_C)

FLOWER_C = proto_coll('FlowerProtos')
STALK = grass_mat('Stalk', (0.10, 0.22, 0.06), (0.22, 0.38, 0.10), 0.2)
for k, (petal, centre, n_p, cup) in enumerate((((0.97, 0.96, 0.92), (1.0, 0.72, 0.1), 8, False), (((1.0, 0.82, 0.12)), (0.9, 0.55, 0.05), 5, False),
                                                ((0.48, 0.42, 0.95), (0.95, 0.9, 0.6), 5, True), ((0.98, 0.62, 0.78), (1.0, 0.85, 0.3), 6, False))):
    Rr = random.Random(200 + k); bm = bmesh.new(); h = Rr.uniform(0.22, 0.34)
    bm_add(bm, 'cone', 0, TRS((0, 0, h / 2)), r1=0.004, r2=0.003, d=h, seg=5)
    top = Vector((0.02, 0, h))
    for i in range(n_p):
        a = 2 * math.pi * i / n_p
        if cup: bm_add(bm, 'ico', 1, TRS(top + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), -0.014)), (0.35 * math.sin(a), -0.35 * math.cos(a), a), (0.012, 0.007, 0.024)))
        else: bm_add(bm, 'ico', 1, TRS(top + Vector((0.022 * math.cos(a), 0.022 * math.sin(a), 0.002)), (0, -0.15, a), (0.024, 0.009, 0.003)))
    bm_add(bm, 'ico', 2, TRS(top + Vector((0, 0, 0.004 if not cup else -0.004))), r=0.009 if not cup else 0.006, sub=1)
    ob = bm_obj(f'Flower{k}', bm, [STALK, soft_mat(f'Petal{k}', petal, 0.5, 0.25, 0.05), soft_mat(f'Centre{k}', centre, 0.6, 0.0, 0.1)],
                smooth=True, coll=FLOWER_C)

SHROOM_C = proto_coll('ShroomProtos')
MCAPR = soft_mat('MiniCapRed', (0.80, 0.14, 0.08), 0.35, 0.1, 0.1); MCAPB = soft_mat('MiniCapBrown', (0.55, 0.36, 0.2), 0.5, 0.1, 0.12)
MSTEM = soft_mat('MiniStem', (0.92, 0.88, 0.78), 0.6, 0.2, 0.06)
for k in range(4):
    Rr = random.Random(300 + k); bm = bmesh.new(); h = Rr.uniform(0.05, 0.12); r = Rr.uniform(0.03, 0.06)
    bm_add(bm, 'cone', 0, TRS((0, 0, h / 2)), r1=r * 0.35, r2=r * 0.28, d=h, seg=10)
    bm_add(bm, 'ico', 1, TRS((0, 0, h), (Rr.uniform(-0.2, 0.2), 0, 0), (r, r, r * Rr.uniform(0.45, 0.7))), sub=2)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < h - r * 0.08 and (v.co.xy.length > r * 0.4)], context='VERTS')
    bm_obj(f'Shroom{k}', bm, [MSTEM, MCAPR if k % 2 == 0 else MCAPB], smooth=True, coll=SHROOM_C)

PEB_C = proto_coll('PebbleProtos')
for k in range(4):
    bm = bmesh.new(); bm_add(bm, 'ico', 0, TRS((0, 0, 0.005), (0, 0, 0), (0.05, 0.038, 0.022)), sub=2)
    ob = bm_obj(f'Pebble{k}', bm, PEBBLE, smooth=True, coll=PEB_C); jitter_verts(ob, 0.008, k, 25.0)

# ================================================================ Geometry Nodes: Poisson scatter driven by the 'grass' attribute
class GB(NB):
    def n(s, typ, *, label=None, **kw):
        nd = s.nt.nodes.new(typ); nd.location = (s.x, 0); s.x += 40
        for k, v in kw.items():
            if k.startswith('_'): setattr(nd, k[1:], v)
        for k, v in kw.items():
            if not k.startswith('_'): s.set(nd, k.replace('__', ' '), v)
        return nd

def scatter(name, coll, density, dmin, seed, smin, smax, tilt=0.12, attr='grass', power=1.0):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = GB(ng); gi = g.n('NodeGroupInput'); go = g.n('NodeGroupOutput')
    na = g.n('GeometryNodeInputNamedAttribute', _data_type='FLOAT'); na.inputs['Name'].default_value = attr
    fac = g.n('ShaderNodeMath', _operation='POWER'); g.l(na, 'Attribute', fac, 0); g.set(fac, 1, power)
    ds = g.n('GeometryNodeDistributePointsOnFaces', _distribute_method='POISSON', Distance__Min=dmin, Density__Max=density, Seed=seed)
    g.l(gi, 'Geometry', ds, 'Mesh'); g.l(fac, 0, ds, 'Density Factor')
    ci = g.n('GeometryNodeCollectionInfo', _transform_space='ORIGINAL'); ci.inputs['Collection'].default_value = coll
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ri = g.n('FunctionNodeRandomValue', _data_type='INT', Min=0, Max=len(coll.objects) - 1, Seed=seed + 1)
    rr = g.n('FunctionNodeRandomValue', _data_type='FLOAT_VECTOR', Min=(-tilt, -tilt, 0.0), Max=(tilt, tilt, 6.283), Seed=seed + 2)
    rs = g.n('FunctionNodeRandomValue', _data_type='FLOAT', Min=smin, Max=smax, Seed=seed + 3)
    io = g.n('GeometryNodeInstanceOnPoints', Pick__Instance=True)
    g.l(ds, 'Points', io, 'Points'); g.l(ci, 'Instances', io, 'Instance'); g.l(ri, 'Value', io, 'Instance Index')
    g.l(rr, 'Value', io, 'Rotation'); g.l(rs, 'Value', io, 'Scale')
    jg = g.n('GeometryNodeJoinGeometry'); g.l(gi, 'Geometry', jg, 'Geometry'); g.l(io, 'Instances', jg, 'Geometry'); g.l(jg, 'Geometry', go, 'Geometry')
    ground.modifiers.new(name, 'NODES').node_group = ng

scatter('ScatterGrass', GRASS_C, 70.0, 0.07, 1, 0.7, 1.35)
scatter('ScatterFlowers', FLOWER_C, 9.0, 0.18, 11, 0.9, 1.45, power=1.6)
scatter('ScatterShrooms', SHROOM_C, 0.5, 0.5, 21, 0.8, 1.6, tilt=0.15, power=1.5)
scatter('ScatterPebbles', PEB_C, 1.2, 0.3, 31, 0.6, 2.0, tilt=0.4)

# ================================================================ the toadstool cottage
STEM_P = [(1.24, -0.32), (1.2, 0.0), (1.08, 0.25), (1.0, 0.7), (0.98, 1.3), (1.02, 1.9), (0.98, 2.35), (0.9, 2.62), (0.86, 2.8)]
def stem_r(z):
    for (r0, z0), (r1, z1) in zip(STEM_P, STEM_P[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return STEM_P[-1][0]
stem = lathe('Stem', [(r, Z0 + z) for r, z in STEM_P], 128, STEM, cap_bottom=True, cap_top=True)
def nrm(th): return Vector((math.sin(th), -math.cos(th), 0.0))   # th from the front (-Y), positive towards +X
def cutter(ob):
    ob.hide_render = True; ob.display_type = 'WIRE'
    b = stem.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = ob; b.solver = 'EXACT'; return ob

# door: round-topped, recessed into the stem, with planks, iron straps and a stone surround
TD = math.radians(-10); DZ = Z0 + 0.04; DR = 0.92
def door_outline(w=0.4, h=0.9, n=24):
    return [(-w, 0.0), (w, 0.0)] + [(w * math.cos(math.pi * i / n), h + w * math.sin(math.pi * i / n)) for i in range(n + 1)]
def extrude(name, pts, depth, mat, y0=0.0):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm_obj(name, bm, mat)
def place(ob, th, r, z):
    p = nrm(th) * r; ob.location = (p.x, p.y, z); ob.rotation_euler = (0, 0, th); return ob
place(cutter(extrude('DoorCut', door_outline(0.43, 0.9), 0.6, None, -0.3)), TD, DR, DZ)
door = place(extrude('Door', door_outline(0.4, 0.9), 0.07, DOOR), TD, DR, DZ)
for x in (-0.24, -0.08, 0.08, 0.24):   # plank gaps
    h = 0.9 + math.sqrt(max(0.0, 0.16 - x * x)) - 0.03
    g = box('PlankGap', (0.01, 0.01, h), loc=(x, -0.003, h / 2 + 0.015), mat=simple_mat('Gap', lin((0.06, 0.035, 0.02)), 0.9)); g.parent = door
for z in (0.26, 0.92):
    s_ = box('Strap', (0.56, 0.012, 0.05), loc=(-0.1, -0.008, z), mat=IRON, bevel=0.004, seg=2); s_.parent = door
    for x in (-0.3, -0.12, 0.06): b = cyl('Rivet', 0.009, 0.012, loc=(x, -0.015, z), rot=(90, 0, 0), seg=8, mat=IRON); b.parent = door
k_ = lathe('Knocker', [(0.035 + 0.008 * math.cos(a), 0.008 * math.sin(a)) for a in (2 * math.pi * i / 10 for i in range(11))], 24, IRON, cap_bottom=False)
k_.parent = door; k_.location = (0.25, -0.03, 0.62); k_.rotation_euler = (math.radians(90), 0, 0)
bm = bmesh.new(); Rr = random.Random(9)
for i in range(9):   # voussoirs
    a = math.pi * i / 8; ps = Vector((0.51 * math.cos(a), -0.03, 0.9 + 0.51 * math.sin(a)))
    bm_add(bm, 'ico', 0, TRS(ps, (0, -(a + math.pi / 2) + Rr.uniform(-0.05, 0.05), 0), (0.1, 0.11, 0.085 * Rr.uniform(0.9, 1.1))), sub=1)
for sx in (-1, 1):
    for z in (0.14, 0.42, 0.7):
        bm_add(bm, 'ico', 0, TRS((sx * 0.51, -0.03, z + Rr.uniform(-0.02, 0.02)), (0, Rr.uniform(-0.1, 0.1), 0), (0.085, 0.11, 0.13)), sub=1)
fr = place(bm_obj('DoorStones', bm, STONE, smooth=False), TD, DR, DZ)
b = fr.modifiers.new('bev', 'BEVEL'); b.width = 0.012; b.segments = 2
step = cyl('Doorstep', 0.42, 0.08, loc=(*(nrm(TD) * 1.28).xy, hz(*(nrm(TD) * 1.28).xy) + 0.0), seg=10, mat=STONE, bevel=0.015)
step.scale = (1.25, 0.8, 1); step.rotation_euler = (0, 0, TD)

# round windows: recess, warm glass, wooden ring frame and cross bars; a soft spill light in each
def window(th, z, r):
    n = nrm(th); rs = stem_r(z - Z0); c = n * rs + Vector((0, 0, z)); q = n.to_track_quat('Z', 'Y').to_euler()
    ct = cyl('WinCut', r + 0.01, 0.5, loc=tuple(c), seg=48); ct.rotation_euler = q; cutter(ct)
    gl = cyl('WinGlass', r + 0.02, 0.01, loc=tuple(c - n * 0.09), seg=48, mat=WINDOW, smooth=False); gl.rotation_euler = q
    ring = lathe('WinFrame', [(r + 0.045 * math.cos(a), 0.045 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(15))], 64, FRAMEW, cap_bottom=False)
    ring.location = tuple(c - n * 0.01); ring.rotation_euler = q
    for rot in (0, 90):
        bar = box('WinBar', (2 * r, 0.03, 0.03), loc=(0, 0, 0), mat=FRAMEW); bar.parent = ring; bar.location = (0, 0, -0.04); bar.rotation_euler = (0, 0, math.radians(rot))
    sp = light('AREA', tuple(c + n * 0.03), 14.0 * (r / 0.3) ** 2, (1.0, 0.66, 0.35), target=tuple(c + n * 2), size=2 * r, name='WinSpill'); sp.data.shape = 'DISK'
    sp.visible_camera = False
window(math.radians(36), Z0 + 1.68, 0.3); window(math.radians(98), Z0 + 1.08, 0.24); window(math.radians(-58), Z0 + 2.08, 0.19)

# gills under the cap, the cap itself, and its spots
ZR, RC, HC = Z0 + 2.58, 2.35, 1.55
gl = lathe('Gills', [(0.84, ZR + 0.2), (1.6, ZR + 0.02), (2.24, ZR - 0.1)], 200, GILLS, cap_bottom=False)
prof = [(2.22, ZR - 0.13), (2.33, ZR - 0.05)] + [(RC * math.cos(p), ZR + 0.02 + HC * math.sin(p) ** 0.9) for p in (math.pi / 2 * i / 26 for i in range(0, 27))]
prof[-1] = (0.015, prof[-1][1])
cap = lathe('Cap', prof, 160, CAP, cap_bottom=False, cap_top=True)
CH_TH, CH_PH = math.radians(28), 0.95       # the chimney's spot on the cap (atan2 angle, elevation parameter)
spots = []; bm = bmesh.new()
for _ in range(600):
    if len(spots) >= 30: break
    ph = math.asin(R.uniform(math.sin(0.12), math.sin(1.32))); th = R.uniform(0, 2 * math.pi)
    pos = Vector((RC * math.cos(ph) * math.cos(th), RC * math.cos(ph) * math.sin(th), ZR + 0.02 + HC * math.sin(ph) ** 0.9))
    if any((pos - s).length < 0.62 for s in spots): continue
    if (pos - Vector((RC * math.cos(CH_PH) * math.cos(CH_TH), RC * math.cos(CH_PH) * math.sin(CH_TH), ZR + HC * math.sin(CH_PH) ** 0.9))).length < 0.5: continue
    nn = Vector((HC * math.cos(ph) * math.cos(th), HC * math.cos(ph) * math.sin(th), RC * math.sin(ph))).normalized()
    s = R.uniform(0.11, 0.26); spots.append(pos)
    bm_add(bm, 'ico', 0, Matrix.Translation(pos + nn * 0.005) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((s, s * R.uniform(0.8, 1.0), s * 0.3, 1)), sub=2)
sp_ob = bm_obj('CapSpots', bm, SPOT, smooth=True); jitter_verts(sp_ob, 0.02, 3, 6.0)

# chimney poking out of the cap, and a wisp of smoke
cp = Vector((RC * math.cos(CH_PH) * math.cos(CH_TH), RC * math.cos(CH_PH) * math.sin(CH_TH), ZR + HC * math.sin(CH_PH) ** 0.9))
BRICK = soft_mat('Chimney', (0.46, 0.40, 0.36), 0.85, 0.0, 0.2, 9.0)
CH_ROT = (4, -6, 0); ax = Euler([math.radians(a) for a in CH_ROT]).to_matrix() @ Vector((0, 0, 1)); base = cp + Vector((0, 0, 0.32))
cyl('Chimney', 0.17, 1.0, loc=tuple(base), seg=12, mat=BRICK, rot=CH_ROT, r2=0.15, bevel=0.01)
cyl('ChimneyTop', 0.2, 0.08, loc=tuple(base + ax * 0.52), seg=12, mat=BRICK, rot=CH_ROT, bevel=0.01)
cyl('Flue', 0.11, 0.02, loc=tuple(base + ax * 0.565), seg=12, mat=simple_mat('Soot', lin((0.03, 0.03, 0.03)), 0.9), rot=CH_ROT)
m, nb, out = new_mat('Smoke')
tc = nb.n('TexCoord'); ln = nb.n('VectorMath', _operation='LENGTH'); nb.l(tc, 'Object', ln, 0)
nz = nb.noise(2.2, 6, 0.6, vec=(tc, 'Object'), distortion=0.6)
dens = nb.math('MULTIPLY', nb.maprange((ln, 'Value'), 0.35, 1.0, 1.0, 0.0), nb.maprange((nz, 'Fac'), 0.45, 0.72))
pv = nb.n('VolumePrincipled', Color=lin((0.78, 0.8, 0.86)), Anisotropy=0.2); nb.set(pv, 'Density', nb.math('MULTIPLY', dens, 5.0)); nb.l(pv, 0, out, 'Volume')
SMOKE = m
top = base + ax * 0.6
for i in range(6):
    t = i / 5; c = top + Vector((-1.1 * t * t - 0.05 * t, 0.25 * t, 0.3 + 1.8 * t)); rr_ = 0.2 + 0.5 * t
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    ob = bm_obj('SmokePuff', bm, SMOKE, smooth=True); ob.location = c; ob.scale = (rr_ * 1.3, rr_, rr_ * 0.9); ob.rotation_euler = (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))

# ================================================================ yard: stepping stones, lantern post, fence, bushes
bm = bmesh.new()
for i in range(10):
    t = (i + 0.6) / 10.5; segs = list(zip(PATH, PATH[1:])); L = [(b - a).length for a, b in segs]; d = t * sum(L)
    for (a, b), l in zip(segs, L):
        if d <= l: p = a + (b - a) * (d / l); break
        d -= l
    p = p + Vector((R.uniform(-0.12, 0.12), R.uniform(-0.08, 0.08)))
    bm_add(bm, 'ico', 0, TRS((p.x, p.y, hz(p.x, p.y) + 0.005), (0, 0, R.uniform(0, 3)), (R.uniform(0.22, 0.32), R.uniform(0.18, 0.26), 0.05)), sub=2)
st = bm_obj('SteppingStones', bm, STONE, smooth=True); jitter_verts(st, 0.025, 7, 3.0)

LP = Vector((-1.28, -1.42)); lz = hz(LP.x, LP.y)
POST = wood_mat('PostWood', (0.20, 0.12, 0.06), (0.36, 0.23, 0.12), grain_axis='Z', scale=8.0)
box('LanternPost', (0.09, 0.09, 1.62), loc=(LP.x, LP.y, lz + 0.71), mat=POST, rot=(0, 2, 3), bevel=0.012, seg=2)
box('LanternArm', (0.42, 0.07, 0.07), loc=(LP.x + 0.2, LP.y, lz + 1.46), mat=POST, bevel=0.01, seg=2)
L0 = Vector((LP.x + 0.36, LP.y, lz + 1.17))
for dx, dy in ((-0.07, -0.07), (0.07, -0.07), (-0.07, 0.07), (0.07, 0.07)):
    box('LanternBar', (0.012, 0.012, 0.2), loc=(L0.x + dx, L0.y + dy, L0.z), mat=IRON)
cyl('LanternRoof', 0.12, 0.08, loc=(L0.x, L0.y, L0.z + 0.14), seg=4, r2=0.02, mat=IRON, rot=(0, 0, 45))
box('LanternBase', (0.17, 0.17, 0.025), loc=(L0.x, L0.y, L0.z - 0.11), mat=IRON, bevel=0.004, seg=1)
cyl('LanternHook', 0.006, 0.13, loc=(L0.x, L0.y, L0.z + 0.23), seg=6, mat=IRON)
box('LanternGlass', (0.13, 0.13, 0.18), loc=tuple(L0), mat=glow_mat('LanternGlow', lin((1.0, 0.7, 0.35)), 5.0))
light('POINT', tuple(L0), 32.0, (1.0, 0.66, 0.32), size=0.04, name='LanternLight').visible_camera = False

for i, t in enumerate((0.0, 0.33, 0.66, 1.0)):
    p = Vector((2.05, -2.2)).lerp(Vector((3.5, -3.9)), t); z = hz(p.x, p.y)
    cyl('FencePost', 0.05, 0.78, loc=(p.x, p.y, z + 0.32), seg=8, mat=POST, rot=(R.uniform(-5, 5), R.uniform(-5, 5), 0), r2=0.045)
for zz in (0.28, 0.55):
    a, b = Vector((2.05, -2.2, hz(2.05, -2.2) + zz)), Vector((3.5, -3.9, hz(3.5, -3.9) + zz)); d = b - a
    r_ = box('FenceRail', (d.length + 0.15, 0.045, 0.06), loc=tuple((a + b) / 2), mat=POST, bevel=0.008, seg=1)
    r_.rotation_euler = (R.uniform(-0.04, 0.04), 0, math.atan2(d.y, d.x))

for i in range(11):   # bushes hugging the stem and the knoll
    a = R.uniform(math.radians(60), math.radians(300)) if i < 7 else R.uniform(0, 6.28); r_ = R.uniform(1.15, 1.6) if i < 7 else R.uniform(3.5, 6.0)
    p = Vector((r_ * math.sin(a), -r_ * math.cos(a)))
    if i >= 7 and p.y < -1.5: p.y = -p.y + 2
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=R.uniform(0.32, 0.6))
    b = bm_obj('Bush', bm, LEAFM, smooth=True); b.location = (p.x, p.y, hz(p.x, p.y) + 0.12); b.scale = (1, 1, 0.72); jitter_verts(b, 0.12, i, 4.0)

# fireflies
bm = bmesh.new(); k = 0
while k < 48:
    p = Vector((R.uniform(-4.0, 4.2), R.uniform(-5.5, 2.5), 0)); p.z = hz(p.x, p.y) + R.uniform(0.25, 2.3)
    if p.xy.length < 1.5 or (p.xy.length < 2.5 and p.z > Z0 + 2.3): continue
    bmesh.ops.translate(bm, vec=p, verts=bmesh.ops.create_icosphere(bm, subdivisions=1, radius=R.uniform(0.009, 0.016))['verts']); k += 1
bm_obj('Fireflies', bm, glow_mat('Firefly', lin((1.0, 0.92, 0.45)), 40.0))

# forest edge behind the knoll
PINE = soft_mat('Pine', (0.08, 0.15, 0.12), 0.8, 0.0, 0.25, 3.0); TRUNK = soft_mat('Trunk', (0.18, 0.12, 0.08), 0.9)
box('FarGround', (220, 200, 0.2), loc=(0, 100, -0.35), mat=simple_mat('FarGrass', lin((0.07, 0.11, 0.05)), 0.95))
for i in range(110):
    x, y = R.uniform(-30, 30), R.uniform(8.5, 42)
    if abs(x) < 3 and y < 11: continue
    h = R.uniform(4.5, 10.0) * (1 + 0.012 * max(0, y - 15)); z = hz(x, min(y, 15.0)) - 0.2 if y < 15.5 else -0.3
    cyl('Trunk', 0.14 * h / 7, h * 0.3, loc=(x, y, z + h * 0.15), seg=8, mat=TRUNK)
    for t in range(3):
        cyl('PineTier', h * (0.26 - 0.06 * t), h * 0.42, loc=(x, y, z + h * (0.38 + 0.22 * t)), seg=10, mat=PINE, r2=0.0)

# ================================================================ sky (dusk gradient with a moon), moonlight, camera
cam = camera((2.45, -7.4, 1.22), (-0.15, 0.0, 2.05), lens=38, fstop=2.8, focus=(Vector((2.45, -7.4, 1.22)) - Vector((-0.1, -1.0, 1.0))).length)
md = (cam.rotation_euler.to_matrix() @ Vector((-0.26, 0.36, -1.0))).normalized()
nt, wout = world_nodes()
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sp.outputs['Z'], rp.inputs[0]); cr = rp.color_ramp
for i, (p, c) in enumerate(((0.0, (1.0, 0.66, 0.48)), (0.07, (0.66, 0.50, 0.74)), (0.25, (0.20, 0.22, 0.46)), (0.6, (0.07, 0.09, 0.22)))):
    e = cr.elements[i] if i < 2 else cr.elements.new(p); e.position = p; e.color = (*lin(c), 1)
dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; nt.links.new(tc.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = md
disk = nt.nodes.new('ShaderNodeMath'); disk.operation = 'GREATER_THAN'; nt.links.new(dt.outputs['Value'], disk.inputs[0]); disk.inputs[1].default_value = math.cos(math.radians(0.9))
halo = nt.nodes.new('ShaderNodeMath'); halo.operation = 'POWER'; mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'
nt.links.new(dt.outputs['Value'], mx0.inputs[0]); mx0.inputs[1].default_value = 0.0; nt.links.new(mx0.outputs[0], halo.inputs[0]); halo.inputs[1].default_value = 900.0
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; nt.links.new(disk.outputs[0], add.inputs[0]); add.inputs[1].default_value = 40.0
hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; nt.links.new(halo.outputs[0], hm.inputs[0]); hm.inputs[1].default_value = 0.5
nt.links.new(hm.outputs[0], add.inputs[2])
mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.blend_type = 'ADD'; mc.inputs['Factor'].default_value = 1.0
nt.links.new(rp.outputs[0], mc.inputs[6]); nt.links.new(add.outputs[0], mc.inputs[7])
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 0.7; nt.links.new(mc.outputs[2], bg.inputs[0]); nt.links.new(bg.outputs[0], wout.inputs[0])
moon = light('SUN', tuple(md * 50), 0.8, (0.62, 0.72, 1.0), target=(0, 0, 0), angle=0.6, name='Moonlight')

render('cottage', dict(fog=((0.34, 0.38, 0.56), 0, 1, 10.0, 48.0, 1), bloom=(0.62, 0.75), exposure=0.35, vignette=0.24, grade={'sat': 1.08, 'punch': 0.45}))
