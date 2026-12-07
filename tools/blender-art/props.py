"""Stylized props still life: barrel, treasure chest, lantern, potions, coins. Wear, dirt, scratches, smudges."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=10)
R = random.Random(5)
def lin(c): return tuple(x ** 2.2 for x in c)

# ================================================================ material helpers
def edge_mask(nb, radius=0.006, lo=0.75, hi=0.985):
    bev = nb.n('Bevel', Radius=radius, _samples=8); geo = nb.n('NewGeometry')
    d = nb.n('VectorMath', _operation='DOT_PRODUCT'); nb.l(bev, 'Normal', d, 0); nb.l(geo, 'Normal', d, 1)
    return nb.maprange((d, 'Value'), hi, lo)
def ao(nb, dist=0.06):
    a = nb.n('AmbientOcclusion', Distance=dist, _samples=8); return (a, 'AO')
def obj_rand(nb): return (nb.n('ObjectInfo'), 'Random')

def wood_mat(name, dark, light, grain_axis='X', scale=7.0, edge_r=0.006, worn=(0.62, 0.48, 0.33)):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord')
    st = {'X': (0.12, 1.4, 1.4), 'Y': (1.4, 0.12, 1.4), 'Z': (1.4, 1.4, 0.12)}[grain_axis]
    mp = nb.n('Mapping', Scale=st); nb.l(tc, 'Object', mp, 'Vector')
    off = nb.n('VectorMath', _operation='ADD'); nb.l(mp, 'Vector', off, 0); nb.set(off, 1, (0, 0, 0))
    rnd = obj_rand(nb); rv = nb.n('CombineXYZ'); nb.set(rv, 'X', nb.math('MULTIPLY', rnd, 37.0)); nb.set(rv, 'Y', nb.math('MULTIPLY', rnd, 11.0))
    nb.l(rv, 0, off, 1)
    dirn = {'X': 'Y', 'Y': 'X', 'Z': 'X'}[grain_axis]
    wave = nb.n('TexWave', _wave_type='BANDS', _bands_direction=dirn, Scale=scale, Distortion=7.0, Detail=4, Detail__Scale=1.6, Detail__Roughness=0.6)
    nb.l(off, 'Vector', wave, 'Vector')
    n1 = nb.noise(3.0, 6, 0.6, vec=(off, 'Vector'))
    n0 = nb.noise(0.9, 4, 0.5, vec=(off, 'Vector'))
    g = nb.mixf(0.5, (wave, 'Fac'), (n1, 'Fac'))
    mid = tuple((a + b) / 2 for a, b in zip(dark, light))
    fine = nb.ramp(g, [(0.0, lin(tuple(x * 0.62 for x in mid))), (0.45, lin(mid)), (1.0, lin(tuple(min(1, x * 1.25) for x in mid)))])
    base = nb.mix(nb.maprange((n0, 'Fac'), 0.25, 0.75), lin(dark), lin(light))
    base = nb.mix(0.6, base, fine, 'MULTIPLY') if False else nb.mix(0.6, base, fine)
    # per-object tint (each plank / stave slightly different)
    hsv = nb.n('HueSaturation', Hue=0.5, Saturation=1.0); nb.set(hsv, 'Color', base)
    nb.set(hsv, 'Value', nb.maprange(rnd, 0, 1, 0.82, 1.12)); nb.set(hsv, 'Hue', nb.maprange(rnd, 0, 1, 0.485, 0.515))
    col = (hsv, 'Color')
    # scratches: two families of thin streaks
    sc1 = nb.n('Mapping', Scale=(1.0, 38.0, 1.0), Rotation=(0, 0, 0.35)); nb.l(tc, 'Object', sc1, 'Vector')
    sn1 = nb.noise(9.0, 2, 0.5, vec=(sc1, 'Vector'))
    sc2 = nb.n('Mapping', Scale=(30.0, 1.0, 1.0), Rotation=(0, 0, -0.6)); nb.l(tc, 'Object', sc2, 'Vector')
    sn2 = nb.noise(7.0, 2, 0.5, vec=(sc2, 'Vector'))
    scr = nb.math('MAXIMUM', nb.maprange((sn1, 'Fac'), 0.68, 0.74), nb.maprange((sn2, 'Fac'), 0.69, 0.745))
    scr = nb.math('MULTIPLY', scr, nb.maprange((nb.noise(2.0, 2), 'Fac'), 0.45, 0.6))
    # edge wear + dirt
    em = edge_mask(nb, edge_r); wn = nb.noise(18.0, 8, 0.7)
    wear = nb.math('MULTIPLY', em, nb.maprange((wn, 'Fac'), 0.35, 0.6), True)
    col = nb.mix(wear, col, lin(worn))
    col = nb.mix(nb.math('MULTIPLY', scr, 0.55), col, lin(worn))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.05), True)
    col = nb.mix(nb.math('MULTIPLY', dirt, 0.85), col, lin((0.07, 0.05, 0.035)), 'MULTIPLY')
    rough = nb.maprange((n1, 'Fac'), 0.3, 0.7, 0.68, 0.86)
    rough = nb.mixf(scr, rough, 0.88); rough = nb.mixf(wear, rough, 0.45)
    bmp = nb.bump(nb.math('ADD', (wave, 'Fac'), nb.math('MULTIPLY', scr, -0.6)), 0.12, 0.004)
    principled(nb, out, Base__Color=col, Roughness=rough, Normal=bmp, Specular__IOR__Level=0.32)
    return m

def iron_mat(name='Iron'):
    m, nb, out = new_mat(name)
    n = nb.noise(9.0, 10, 0.68); n2 = nb.noise(55.0, 4, 0.6)
    rust = nb.math('ADD', nb.maprange((n, 'Fac'), 0.6, 0.74), nb.math('MULTIPLY', nb.math('SUBTRACT', 1.0, ao(nb, 0.02), True), 0.45), True)
    rust = nb.math('MULTIPLY', rust, nb.maprange((n2, 'Fac'), 0.4, 0.6), True)
    em = edge_mask(nb, 0.003); wear = nb.math('MULTIPLY', em, nb.maprange((n2, 'Fac'), 0.4, 0.6), True)
    base = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.2, 0.195, 0.19)), lin((0.3, 0.29, 0.28)))
    col = nb.mix(wear, base, lin((0.62, 0.6, 0.57)))
    col = nb.mix(rust, col, nb.mix((n2, 'Fac'), lin((0.36, 0.14, 0.05)), lin((0.52, 0.27, 0.1))))
    metal = nb.mixf(rust, 1.0, 0.0)
    rough = nb.mixf(rust, nb.mixf(wear, nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.42, 0.62), 0.28), 0.92)
    bmp = nb.bump(nb.math('ADD', nb.math('MULTIPLY', rust, 0.6), (n2, 'Fac')), 0.25, 0.002)
    principled(nb, out, Base__Color=col, Metallic=metal, Roughness=rough, Normal=bmp)
    return m

def gold_mat(name='Gold'):
    m, nb, out = new_mat(name)
    n = nb.noise(40.0, 6, 0.6); rnd = obj_rand(nb)
    tint = nb.mix(rnd, lin((1.0, 0.80, 0.42)), lin((0.95, 0.70, 0.30)))
    grime = nb.math('SUBTRACT', 1.0, ao(nb, 0.015), True)
    col = nb.mix(nb.math('MULTIPLY', grime, 0.7), tint, lin((0.25, 0.16, 0.06)))
    rough = nb.maprange((n, 'Fac'), 0.3, 0.75, 0.16, 0.42)
    bmp = nb.bump((n, 'Fac'), 0.08, 0.001)
    principled(nb, out, Base__Color=col, Metallic=1.0, Roughness=rough, Normal=bmp)
    return m

def glass_mat(name, tint=(0.94, 1.0, 0.97)):
    m, nb, out = new_mat(name)
    v = nb.n('TexVoronoi', Scale=22.0, Randomness=1.0); sm_ = nb.noise(14.0, 6, 0.65)
    smudge = nb.math('MULTIPLY', nb.maprange((v, 'Distance'), 0.05, 0.4, 1.0, 0.0), nb.maprange((sm_, 'Fac'), 0.45, 0.65), True)
    rough = nb.mixf(smudge, 0.02, 0.28)
    principled(nb, out, Base__Color=lin(tint), Transmission__Weight=1.0, Roughness=rough, IOR=1.48)
    return m

def liquid_mat(name, col, glow=0.0):
    m, nb, out = new_mat(name)
    p = principled(nb, out, Base__Color=lin(col), Transmission__Weight=1.0, Roughness=0.03, IOR=1.34)
    if glow:
        nb.set(p, 'Emission Color', lin(col)); nb.set(p, 'Emission Strength', glow)
    return m

def cork_mat():
    m, nb, out = new_mat('Cork')
    v = nb.n('TexVoronoi', Scale=180.0); n = nb.noise(30.0, 6)
    col = nb.mix(nb.maprange((v, 'Distance'), 0.0, 0.25, 1.0, 0.0), lin((0.62, 0.45, 0.28)), lin((0.30, 0.19, 0.10)))
    principled(nb, out, Base__Color=col, Roughness=0.92, Normal=nb.bump((v, 'Distance'), 0.4, 0.002))
    return m

WOOD_T = wood_mat('TableWood', (0.17, 0.105, 0.05), (0.36, 0.25, 0.13), 'X', 14.0, worn=(0.55, 0.44, 0.32))
WOOD_B = wood_mat('BarrelWood', (0.24, 0.13, 0.055), (0.46, 0.28, 0.12), 'Z', 18.0)
WOOD_C = wood_mat('ChestWood', (0.19, 0.08, 0.035), (0.38, 0.17, 0.07), 'X', 16.0, worn=(0.70, 0.48, 0.30))
GAP = simple_mat('Gap', lin((0.03, 0.02, 0.014)), 0.9)
IRON = iron_mat(); GOLD = gold_mat(); GLASS = glass_mat('Glass'); CORK = cork_mat()

# ================================================================ table
for k in range(8):
    w = 0.29 + R.uniform(-.02, .02)
    p = box(f'Plank{k}', (3.4, w, 0.07), (R.uniform(-.06, .06), -1.55 + k * 0.302, -0.035 + R.uniform(-.004, .004)), WOOD_T, bevel=0.01, rot=(R.uniform(-.4, .4), 0, R.uniform(-.5, .5)))

# ================================================================ barrel
BX, BY, HB, RB = -0.52, 0.32, 0.86, 0.31
def rb(z): return RB * (0.84 + 0.16 * math.sin(math.pi * z / HB))
NS, T = 18, 0.022
for i in range(NS):
    a0 = 2 * math.pi * i / NS + 0.004; a1 = 2 * math.pi * (i + 1) / NS - 0.004
    dr = R.uniform(-.004, .004); dz = R.uniform(-.006, .006)
    Vs, Fs = [], []; NA, NZ = 4, 14
    for zi in range(NZ + 1):
        z = HB * zi / NZ
        for ai in range(NA + 1):
            a = a0 + (a1 - a0) * ai / NA
            for r in (rb(z) + dr, rb(z) + dr - T):
                Vs.append((r * math.cos(a), r * math.sin(a), z + dz))
    def vid(zi, ai, s): return (zi * (NA + 1) + ai) * 2 + s
    for zi in range(NZ):
        for ai in range(NA):
            Fs.append((vid(zi, ai, 0), vid(zi, ai + 1, 0), vid(zi + 1, ai + 1, 0), vid(zi + 1, ai, 0)))
            Fs.append((vid(zi, ai, 1), vid(zi + 1, ai, 1), vid(zi + 1, ai + 1, 1), vid(zi, ai + 1, 1)))
    for zi in range(NZ):
        Fs.append((vid(zi, 0, 1), vid(zi, 0, 0), vid(zi + 1, 0, 0), vid(zi + 1, 0, 1)))
        Fs.append((vid(zi, NA, 0), vid(zi, NA, 1), vid(zi + 1, NA, 1), vid(zi + 1, NA, 0)))
    for ai in range(NA):
        Fs.append((vid(0, ai, 0), vid(0, ai, 1), vid(0, ai + 1, 1), vid(0, ai + 1, 0)))
        Fs.append((vid(NZ, ai, 1), vid(NZ, ai, 0), vid(NZ, ai + 1, 0), vid(NZ, ai + 1, 1)))
    ob = mesh_obj(f'Stave{i}', Vs, Fs, WOOD_B, smooth=True); ob.location = (BX, BY, 0)
    b = ob.modifiers.new('bev', 'BEVEL'); b.width = 0.003; b.segments = 2; b.limit_method = 'ANGLE'
lid = cyl('BarrelLid', rb(HB) - T + 0.002, 0.03, (BX, BY, HB - 0.05), 48, WOOD_B, bevel=0.004)
for zc in (0.1, 0.27, HB - 0.27, HB - 0.12):
    prof = [(rb(zc) + 0.002, zc), (rb(zc) + 0.009, zc + 0.002), (rb(zc + 0.05) + 0.009, zc + 0.048), (rb(zc + 0.05) + 0.002, zc + 0.05)]
    hp = lathe('Hoop', prof, 96, IRON, cap_bottom=False); hp.location = (BX, BY, 0)
    for k in range(10):
        a = 2 * math.pi * k / 10 + R.uniform(-.03, .03); r = rb(zc + 0.025) + 0.01
        rv = cyl('Rivet', 0.006, 0.006, (BX + r * math.cos(a), BY + r * math.sin(a), zc + 0.025), 12, IRON, rot=(0, 90, math.degrees(a)))

# ================================================================ chest
CX, CY, CW, CD, CH = 0.16, 0.02, 0.74, 0.46, 0.34
CROT = Euler((0, 0, math.radians(-14)))
chest_parts = []
def cpart(ob): chest_parts.append(ob); return ob
cpart(box('ChestBody', (CW, CD, CH), (0, 0, CH / 2), WOOD_C, bevel=0.012))
for k in (1, 2):  # plank grooves as slightly inset strips
    cpart(box('Groove', (CW + 0.002, CD + 0.002, 0.004), (0, 0, CH * k / 3), GAP))
for sx in (-1, 1):
    cpart(box('BandV', (0.05, CD + 0.012, CH + 0.006), (sx * 0.22, 0, CH / 2), IRON, bevel=0.002))
    for sy in (-1, 1):
        cpart(box('Corner', (0.06, 0.012, CH * 0.9), (sx * (CW / 2 - 0.022), sy * (CD / 2 + 0.004), CH / 2), IRON, bevel=0.002))
        cpart(box('CornerS', (0.012, 0.06, CH * 0.9), (sx * (CW / 2 + 0.004), sy * (CD / 2 - 0.022), CH / 2), IRON, bevel=0.002))
cpart(box('LockPlate', (0.1, 0.014, 0.12), (0, -CD / 2 - 0.006, CH - 0.07), IRON, bevel=0.003))
# lid: half tube along X, hinged at the back edge, opened ~105 degrees
def half_tube(name, Ro, Ri, L, mat, N=24):
    Vs, Fs = [], []
    for x in (-L / 2, L / 2):
        for k in range(N + 1):
            t = math.pi * k / N
            Vs += [(x, Ro * math.cos(t), Ro * math.sin(t)), (x, Ri * math.cos(t), Ri * math.sin(t))]
    def vi(e, k, s): return e * (N + 1) * 2 + k * 2 + s
    for k in range(N):
        Fs.append((vi(0, k, 0), vi(0, k + 1, 0), vi(1, k + 1, 0), vi(1, k, 0)))
        Fs.append((vi(0, k, 1), vi(1, k, 1), vi(1, k + 1, 1), vi(0, k + 1, 1)))
        Fs.append((vi(0, k, 0), vi(0, k, 1), vi(0, k + 1, 1), vi(0, k + 1, 0)))
        Fs.append((vi(1, k, 0), vi(1, k + 1, 0), vi(1, k + 1, 1), vi(1, k, 1)))
    for k in (0, N):
        Fs.append((vi(0, k, 0), vi(1, k, 0), vi(1, k, 1), vi(0, k, 1)))
    ob = mesh_obj(name, Vs, Fs, mat, smooth=True)
    b = ob.modifiers.new('bev', 'BEVEL'); b.width = 0.004; b.segments = 2; b.limit_method = 'ANGLE'
    return ob
hinge = bpy.data.objects.new('Hinge', None); link(hinge); hinge.location = (0, CD / 2, CH)
lid_parts = [half_tube('Lid', CD / 2, CD / 2 - 0.03, CW, WOOD_C)]
for sx in (-1, 1): lid_parts.append(half_tube('LidBand', CD / 2 + 0.006, CD / 2 - 0.004, 0.05, IRON)); lid_parts[-1].location.x = sx * 0.22
lid_parts.append(half_tube('LidEnd', CD / 2 + 0.005, CD / 2 - 0.02, 0.014, IRON)); lid_parts[-1].location.x = -CW / 2 + 0.007
lid_parts.append(half_tube('LidEnd', CD / 2 + 0.005, CD / 2 - 0.02, 0.014, IRON)); lid_parts[-1].location.x = CW / 2 - 0.007
for sx in (-1, 1): lid_parts.append(half_tube('LidBandIn', CD / 2 - 0.029, CD / 2 - 0.036, 0.045, IRON)); lid_parts[-1].location.x = sx * 0.22
SEAM = simple_mat('LidSeam', lin((0.03, 0.018, 0.01)), 0.9)
for k in range(1, 5):
    t = math.pi * k / 5; rr = CD / 2 - 0.0315
    o = box('LidSeam', (CW - 0.03, 0.004, 0.006), (0, rr * math.cos(t), rr * math.sin(t)), SEAM, rot=(math.degrees(t), 0, 0)); lid_parts.append(o)
for p in lid_parts:
    p.location.y -= CD / 2; p.parent = hinge
hinge.rotation_euler = (math.radians(-104), 0, 0)
cpart(hinge)
# gold pile inside
coin_me = None
def coin(loc, rot, mat=GOLD, name='Coin'):
    global coin_me
    if coin_me is None:
        c = cyl('CoinProto', 0.03, 0.0055, (0, 0, 0), 28, GOLD, bevel=0.0015); apply_mods(c); coin_me = c.data
        bpy.data.objects.remove(c)
    ob = bpy.data.objects.new(name, coin_me); link(ob); ob.location = loc; ob.rotation_euler = rot; return ob
gb = box('GoldBed', (CW - 0.03, CD - 0.03, 0.02), (0, 0, CH + 0.005), GOLD); cpart(gb)
def mound(x, y): return 0.05 * max(0, 1 - (x / (CW / 2)) ** 2) * max(0, 1 - (y / (CD / 2)) ** 2) + 0.012 * noise.noise(Vector((x * 9, y * 9, 1)))
for k in range(520):
    x = R.uniform(-CW / 2 + 0.03, CW / 2 - 0.03); y = R.uniform(-CD / 2 + 0.03, CD / 2 - 0.03)
    cpart(coin((x, y, CH + 0.012 + mound(x, y) + R.uniform(0, 0.012)), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3))))
for (gx, gy, gc) in ((-0.12, -0.05, (0.85, 0.04, 0.08)), (0.15, 0.06, (0.05, 0.35, 0.9))):
    gm, nb, out = new_mat('Gem'); principled(nb, out, Base__Color=lin(gc), Transmission__Weight=1.0, Roughness=0.02, IOR=1.76)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.028)
    g = bm_obj('Gem', bm, gm); g.location = (gx, gy, CH + 0.03 + mound(gx, gy)); g.scale = (1, 1, 0.7); cpart(g)
root = bpy.data.objects.new('Chest', None); link(root)
for p in chest_parts: p.parent = root
root.location = (CX, CY, 0); root.rotation_euler = CROT
light('POINT', (CX, CY - 0.02, CH + 0.22), 9.0, (1.0, 0.72, 0.32), size=0.12, name='GoldGlow')

# ================================================================ lantern
LX, LY = BX + 0.02, BY - 0.04
lan = []
lan.append(box('LBase', (0.17, 0.17, 0.022), (0, 0, 0.011), IRON, bevel=0.003))
lan.append(box('LTopPlate', (0.17, 0.17, 0.016), (0, 0, 0.27), IRON, bevel=0.003))
lan.append(cyl('LCap', 0.1, 0.07, (0, 0, 0.313), 4, IRON, r2=0.035, rot=(0, 0, 45), smooth=False))
lan.append(cyl('LChimney', 0.026, 0.035, (0, 0, 0.365), 16, IRON))
for sx in (-1, 1):
    for sy in (-1, 1):
        lan.append(box('LPost', (0.014, 0.014, 0.26), (sx * 0.078, sy * 0.078, 0.14), IRON, bevel=0.002))
for k, (px, py, rz) in enumerate(((0, -0.079, 0), (0, 0.079, 0), (-0.079, 0, 90), (0.079, 0, 90))):
    lan.append(box('LPane', (0.145, 0.004, 0.24), (px, py, 0.142), GLASS, rot=(0, 0, rz)))
def torus(name, Rr, rr, mat, s1=48, s2=12):
    Vs, Fs = [], []
    for i in range(s1):
        a = 2 * math.pi * i / s1
        for j in range(s2):
            b = 2 * math.pi * j / s2
            Vs.append(((Rr + rr * math.cos(b)) * math.cos(a), (Rr + rr * math.cos(b)) * math.sin(a), rr * math.sin(b)))
    for i in range(s1):
        for j in range(s2):
            Fs.append((i * s2 + j, ((i + 1) % s1) * s2 + j, ((i + 1) % s1) * s2 + (j + 1) % s2, i * s2 + (j + 1) % s2))
    return mesh_obj(name, Vs, Fs, mat, smooth=True)
tor = torus('LRing', 0.045, 0.005, IRON); tor.rotation_euler = (math.radians(90), 0, math.radians(8)); tor.location = (0, 0, 0.43); lan.append(tor)
wm, nb, out = new_mat('Wax')
principled(nb, out, Base__Color=lin((0.93, 0.86, 0.70)), Roughness=0.42, Subsurface__Weight=0.8, Subsurface__Scale=0.02, Subsurface__Radius=(1.0, 0.45, 0.2))
lan.append(cyl('Candle', 0.028, 0.085, (0, 0, 0.064), 24, wm, bevel=0.004))
drip = cyl('Drip', 0.006, 0.03, (0.026, 0.004, 0.085), 10, wm, r2=0.004); lan.append(drip)
fm, nb, out = new_mat('Flame')
lw = nb.n('LayerWeight', Blend=0.4)
e = nb.n('Emission', Strength=34.0); nb.set(e, 'Color', nb.mix((lw, 'Facing'), lin((1.0, 0.85, 0.55)), lin((1.0, 0.42, 0.08)))); nb.l(e, 0, out, 'Surface')
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.012)
for v in bm.verts:
    if v.co.z > 0: v.co.z *= 2.6; v.co.x *= 1 - v.co.z / 0.04; v.co.y *= 1 - v.co.z / 0.04
fl = bm_obj('Flame', bm, fm, smooth=True); fl.location = (0, 0, 0.124); lan.append(fl)
wick = cyl('Wick', 0.0016, 0.012, (0, 0, 0.112), 6, IRON); lan.append(wick)
lroot = bpy.data.objects.new('Lantern', None); link(lroot)
for p in lan: p.parent = lroot
LZ = HB - 0.05 + 0.015
lroot.location = (LX, LY, LZ); lroot.rotation_euler = (0, 0, math.radians(22))
light('POINT', (LX, LY, LZ + 0.15), 4.0, (1.0, 0.55, 0.2), size=0.02, name='Candle')

# ================================================================ potions
def potion(name, prof, fill, liq, loc, rot=0.0, cork_h=0.03):
    g = lathe(name, prof, 48, GLASS, cap_bottom=True, cap_top=False)
    so = g.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0035; so.offset = -1
    g.modifiers.new('sub', 'SUBSURF').levels = 1
    parts = [g]
    if fill:
        inner = [(r - 0.0042, z) for r, z in prof if z <= fill]
        rf = next((r for r, z in prof if z >= fill), prof[-1][0]) - 0.0042
        inner.append((rf, fill))
        l = lathe(name + 'Liquid', [(max(0.001, r), max(z, 0.0045)) for r, z in inner], 48, liq, cap_bottom=True, cap_top=True)
        l.modifiers.new('sub', 'SUBSURF').levels = 1; parts.append(l)
    rn, zn = prof[-1]
    c = cyl(name + 'Cork', rn * 0.92, cork_h, (0, 0, zn - 0.005 + cork_h / 2), 20, CORK, r2=rn * 1.08, bevel=0.002)
    root = bpy.data.objects.new(name, None); link(root)
    for p in parts + [c]: p.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot)
    return root
flask = [(0.005, 0.0), (0.05, 0.004), (0.078, 0.03), (0.09, 0.075), (0.082, 0.12), (0.055, 0.15), (0.026, 0.168), (0.022, 0.2), (0.022, 0.235), (0.027, 0.24), (0.027, 0.248)]
tall = [(0.005, 0.0), (0.045, 0.002), (0.05, 0.02), (0.05, 0.16), (0.042, 0.19), (0.02, 0.215), (0.017, 0.26), (0.021, 0.265), (0.021, 0.272)]
vial = [(0.004, 0.0), (0.028, 0.003), (0.032, 0.02), (0.032, 0.09), (0.018, 0.11), (0.014, 0.13), (0.017, 0.134), (0.017, 0.14)]
potion('Red', flask, 0.105, liquid_mat('RedLiq', (0.85, 0.06, 0.07)), (0.6, -0.36, 0.0))
potion('Blue', tall, 0.14, liquid_mat('BlueLiq', (0.18, 0.45, 0.98), glow=0.6), (0.76, -0.1, 0.0), 0.3)
GREEN = liquid_mat('GreenLiq', (0.25, 0.85, 0.2), glow=0.25)
vb = potion('Green', vial, None, GREEN, (0.36, -0.6, 0.0), 0.0)
vb.rotation_euler = (math.radians(90), 0, math.radians(-55)); vb.location.z = 0.0355   # knocked-over, empty vial
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=0.05)
for v in bm.verts:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.25 * math.sin(3 * a + 1) + 0.12 * math.sin(7 * a)
    v.co.x *= k * 1.5; v.co.y *= k
SPILL = bpy.data.materials.new('Spill'); m_, nb_, o_ = new_mat('SpillMat')
principled(nb_, o_, Base__Color=lin((0.05, 0.16, 0.035)), Roughness=0.03, Coat__Weight=1.0, Alpha=0.6)
pud = bm_obj('Spill', bm, m_); pud.location = (0.27, -0.67, 0.0008); pud.rotation_euler = (0, 0, math.radians(-55))
pud.modifiers.new('sol', 'SOLIDIFY').thickness = 0.0008

# ================================================================ loose coins on the table (uneven stack, strays)
for k in range(7):
    coin((-0.18 + R.uniform(-.004, .004), -0.52 + R.uniform(-.004, .004), 0.00275 + k * 0.0056), (R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(0, 6.3)))
for (x, y) in ((-0.02, -0.47), (0.06, -0.58), (-0.3, -0.44), (0.27, -0.5), (0.4, -0.29), (-0.08, -0.38)):
    coin((x, y, 0.00275), (R.uniform(-.02, .02), R.uniform(-.02, .02), R.uniform(0, 6.3)))
coin((0.1, -0.31, 0.03), (math.radians(68), 0, math.radians(-14)))   # leaning on the chest

# ================================================================ backdrop + lights
pm, nb, out = new_mat('Plaster')
n = nb.noise(2.2, 8, 0.65); n2 = nb.noise(28.0, 6)
col = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.09, 0.075, 0.065)), lin((0.16, 0.13, 0.11)))
principled(nb, out, Base__Color=col, Roughness=0.95, Normal=nb.bump((n2, 'Fac'), 0.35, 0.01))
wall = box('Wall', (6, 0.1, 4), (0, 1.25, 1.6), pm)

light('AREA', (-1.7, -1.6, 2.3), 140, (1.0, 0.86, 0.72), target=(0.0, 0.0, 0.3), size=1.1, name='Key')
rim = light('AREA', (1.4, 0.9, 1.6), 150, (0.8, 0.86, 1.0), target=(0.1, 0.1, 0.35), size=0.6, name='Rim'); rim.data.spread = math.radians(42)
light('AREA', (1.8, -2.2, 0.8), 18, (0.95, 0.9, 0.85), target=(0.0, 0.0, 0.3), size=1.5, name='Fill')
wnt, wout = world_nodes(); nb = NB(wnt)
bg = nb.n('Background', Color=lin((0.12, 0.14, 0.2)), Strength=0.08); nb.l(bg, 0, wout, 'Surface')

light('SPOT', (0.0, -0.4, 2.2), 120, (1.0, 0.78, 0.55), target=(0.0, 1.2, 0.85), spot=70, blend=1.0, size=0.3, name='WallPool')
camera((0.06, -2.75, 0.92), (0.03, 0.0, 0.5), lens=40, fstop=3.5, focus=2.7)
render('props', dict(bloom=(0.82, 0.55), exposure=-0.2, vignette=0.2, grade={'sat': 1.04, 'punch': 0.6}))
