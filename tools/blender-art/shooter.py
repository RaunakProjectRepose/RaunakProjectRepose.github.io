"""Shooter Sam key art: over-the-shoulder third-person firefight inside a sci-fi station corridor.
Styled after how this course project ("Simple Shooter") usually looks: modular sci-fi station, glossy
deck, white wall panels, a circular bulkhead door, an armoured player aiming down the hall at red-visored AI.
All geometry and materials here are original and procedural."""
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

def hull_obj(name, pts, mat, bevel=0.01, seg=2):
    bmx = bmesh.new(); seen = set()
    for q in pts:
        k = tuple(round(c, 5) for c in q)
        if k not in seen: seen.add(k); bmx.verts.new(k)
    bmesh.ops.convex_hull(bmx, input=bmx.verts)
    o = bm_obj(name, bmx, mat)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    o.data.shade_smooth()
    try: o.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    except Exception: pass
    return o
def octo(z, x, yb, yf, k=0.72):
    return [(x, yb * k, z), (x, yf * k, z), (-x, yb * k, z), (-x, yf * k, z), (x * k, yb, z), (x * k, yf, z), (-x * k, yb, z), (-x * k, yf, z)]
def ell_pts(rx, ry, rz, nu=9, nv=5, zmin=-1.0):
    P = []
    for i in range(nv + 1):
        t = -math.pi / 2 + math.pi * i / nv; z = math.sin(t)
        if z < zmin: z = zmin
        for j in range(nu):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / nu
            P.append((rx * math.cos(t) * math.cos(a), ry * math.cos(t) * math.sin(a), rz * z))
    return P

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
    c0 = J['chest']
    cu = hull_obj('Cuirass', [Vector(q) + c0 for q in octo(0.17, 0.235, -0.16, 0.14) + octo(0.02, 0.225, -0.17, 0.16) + octo(-0.16, 0.18, -0.14, 0.13) + octo(-0.31, 0.15, -0.115, 0.11)], armor, 0.018, 3)
    cu.parent = root; parts.append(cu)
    pk = hull_obj('Pack', [Vector(q) + c0 for q in [(sx_ * w_, y_, z_) for sx_ in (-1, 1) for (w_, z_) in ((0.15, 0.14), (0.12, -0.17)) for y_ in (-0.16, -0.29 if z_ > 0 else -0.26)]], POLY, 0.02, 2)
    pk.parent = root; parts.append(pk)
    for k in range(2):
        rb = box('PackRib', (0.2, 0.02, 0.022), c0 + Vector((0, -0.278 + k * 0.01, 0.0 - k * 0.09)), armor, bevel=0.006); rb.parent = root
    for k in range(3): bx('Pouch', (0.09, 0.07, 0.11), 'pelvis', POLY, off=(-0.12 + k * 0.12, 0.14, 0.06), bev=0.01)
    bx('Belt', (0.42, 0.3, 0.06), 'pelvis', POLY, off=(0, 0, 0.08), bev=0.01)
    for s, sx in (('L', -1), ('R', 1)):
        o = hull_obj('Pauldron', ell_pts(0.12, 0.14, 0.085, 8, 4, -0.15), armor, 0.012, 2); o.parent = root
        o.location = J['sh' + s] + Vector((sx * 0.03, -0.01, 0.03)); o.rotation_euler = (0, math.radians(sx * 34), 0); parts.append(o)
        bx('Thigh', (0.16, 0.08, 0.26), 'hip' + s, armor, look=('hip' + s, 'knee' + s), off=tuple((J['knee' + s] - J['hip' + s]) * 0.5 + Vector((0, 0.07, 0))))
        bx('Knee', (0.13, 0.08, 0.12), 'knee' + s, armor, off=(0, 0.08, 0))
        bx('UpperArm', (0.12, 0.11, 0.2), 'sh' + s, armor, look=('sh' + s, 'el' + s), off=tuple((J['el' + s] - J['sh' + s]) * 0.5), bev=0.02)
        bx('Shin', (0.13, 0.08, 0.26), 'knee' + s, armor, look=('knee' + s, 'ankle' + s), off=tuple((J['ankle' + s] - J['knee' + s]) * 0.5 + Vector((0, 0.06, 0))))
        bx('Boot', (0.14, 0.3, 0.12), 'ankle' + s, POLY, off=(0, 0.07, -0.04), bev=0.02)
        bx('Glove', (0.09, 0.1, 0.1), 'ha' + s, POLY, bev=0.02)
        bx('Forearm', (0.1, 0.1, 0.2), 'el' + s, armor, look=('el' + s, 'ha' + s), off=tuple((J['ha' + s] - J['el' + s]) * 0.45))
    # helmet + visor
    hp = []
    for (x_, y_, z_) in ell_pts(0.13, 0.155, 0.15, 10, 6, -0.5):
        if y_ > 0.05: z_ -= (y_ - 0.05) * 0.5; x_ *= 0.88
        hp.append((x_, y_ - 0.01, z_))
    hp += [(sx_ * 0.075, 0.15, -0.1) for sx_ in (-1, 1)] + [(0, 0.17, -0.06)]
    h = hull_obj('Helmet', hp, armor, 0.01, 2); h.location = J['head'] + Vector((0, 0, -0.035)); h.parent = root; parts.append(h)
    vm = emit(name + 'Visor', visor_col, 6.0)
    v = box('Visor', (0.2, 0.05, 0.055), J['head'] + Vector((0, 0.15, 0.005)), vm, bevel=0.015); v.parent = root
    for sx in (-1, 1):
        c_ = cyl('Canister', 0.04, 0.26, J['chest'] + Vector((sx * 0.175, -0.23, -0.03)), 16, GUNM); c_.parent = root
    gl = box('PackGlow', (0.14, 0.012, 0.016), J['chest'] + Vector((0, -0.292, 0.115)), emit(name + 'PackGlow', visor_col, 5.0)); gl.parent = root
    for k in range(3):
        sp_ = box('SpineSeg', (0.15, 0.05, 0.06), J['chest'] + Vector((0, -0.12, -0.36 - k * 0.07)), armor, bevel=0.012); sp_.parent = root
    co_ = cyl('Collar', 0.085, 0.07, J['neck'] + Vector((0, 0, -0.02)), 24, POLY); co_.parent = root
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

# ================================================================ station materials
def panel_mat(name, col, rough=(0.3, 0.5), metal=0.0, wear=(0.42, 0.43, 0.45), streaks=0.5):
    m, nb, out = new_mat(name)
    n = nb.noise(2.5, 6, 0.6); n2 = nb.noise(38.0, 4, 0.6)
    em = edge_mask(nb, 0.012)
    chip = nb.math('MULTIPLY', em, nb.maprange((n2, 'Fac'), 0.42, 0.58), True)
    base = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(c * 0.88 for c in col)), lin(col))
    tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(9, 9, 0.35)); nb.l(tc, 'Object', mp, 'Vector')
    st = nb.maprange((nb.noise(3.0, 4, 0.6, vec=(mp, 'Vector')), 'Fac'), 0.5, 0.72)
    dirt = nb.math('MAXIMUM', nb.math('SUBTRACT', 1.0, ao(nb, 0.3), True), nb.math('MULTIPLY', st, streaks))
    base = nb.mix(nb.math('MULTIPLY', dirt, 0.7), base, lin((0.06, 0.055, 0.05)), 'MULTIPLY')
    col_ = nb.mix(chip, base, lin(wear))
    principled(nb, out, Base__Color=col_, Metallic=nb.mixf(chip, metal, 0.8),
               Roughness=nb.maprange((n2, 'Fac'), 0.3, 0.7, rough[0], rough[1]), Normal=nb.bump((n2, 'Fac'), 0.04, 0.002))
    return m
WHITE = panel_mat('PanelWhite', (0.7, 0.71, 0.72), (0.28, 0.45))
WHITE2 = panel_mat('PanelGrey', (0.5, 0.51, 0.53), (0.3, 0.5))
DARKM = panel_mat('DarkMetal', (0.07, 0.075, 0.08), (0.3, 0.5), 0.6, (0.32, 0.32, 0.33), 0.2)
CRATE = panel_mat('CratePoly', (0.09, 0.09, 0.095), (0.4, 0.6), 0.0, (0.3, 0.3, 0.3), 0.3)

# glossy deck with panel seams, smudges and scuffs
fm, nb, out = new_mat('Deck')
geo = nb.n('NewGeometry'); sep = nb.n('SeparateXYZ'); nb.l(geo, 'Position', sep, 0)
def seam(v, step, w):
    d = nb.math('ABSOLUTE', nb.math('SUBTRACT', nb.math('FRACT', nb.math('DIVIDE', v, step)), 0.5))
    return nb.maprange(d, 0.5 - w / step, 0.5)
s_ = nb.math('MAXIMUM', seam(nb.math('SUBTRACT', (sep, 'X'), 0.6), 1.9, 0.01), seam((sep, 'Y'), 2.0, 0.01))
smudge = nb.maprange((nb.noise(1.1, 8, 0.7), 'Fac'), 0.42, 0.78)
tc = nb.n('TexCoord'); mp = nb.n('Mapping', Scale=(2, 70, 1), Rotation=(0, 0, 0.3)); nb.l(tc, 'Object', mp, 'Vector')
scr = nb.maprange((nb.noise(10.0, 2, 0.5, vec=(mp, 'Vector')), 'Fac'), 0.66, 0.72)
base = nb.mix(nb.math('MULTIPLY', smudge, 0.6), lin((0.035, 0.038, 0.043)), lin((0.07, 0.07, 0.072)))
base = nb.mix(s_, base, lin((0.008, 0.008, 0.009)))
rough = nb.math('ADD', nb.math('ADD', 0.07, nb.math('MULTIPLY', smudge, 0.32)), nb.math('MULTIPLY', nb.math('MAXIMUM', scr, s_), 0.3))
principled(nb, out, Base__Color=base, Roughness=rough, Metallic=0.35, Normal=nb.bump(nb.math('SUBTRACT', 1.0, s_), 0.3, 0.004))

def marked_panel(name, col):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); g = nb.n('SeparateXYZ'); nb.l(tc, 'Generated', g, 0)
    gx, gy = (g, 'X'), (g, 'Y')
    d1 = nb.math('ABSOLUTE', nb.math('SUBTRACT', gx, gy)); d2 = nb.math('ABSOLUTE', nb.math('SUBTRACT', nb.math('ADD', gx, gy), 1.0))
    xl = nb.maprange(nb.math('MINIMUM', d1, d2), 0.012, 0.02, 1.0, 0.0)
    bd = nb.math('MINIMUM', nb.math('MINIMUM', gx, nb.math('SUBTRACT', 1.0, gx)), nb.math('MINIMUM', gy, nb.math('SUBTRACT', 1.0, gy)))
    bl = nb.maprange(nb.math('ABSOLUTE', nb.math('SUBTRACT', bd, 0.06)), 0.008, 0.012, 1.0, 0.0)
    ln = nb.math('MULTIPLY', nb.math('MAXIMUM', xl, bl), nb.maprange((nb.noise(14.0, 4, 0.6), 'Fac'), 0.3, 0.45), True)
    n = nb.noise(3.0, 6, 0.6); st = nb.maprange((nb.noise(1.4, 6, 0.7), 'Fac'), 0.55, 0.75)
    base = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin(tuple(c * 0.85 for c in col)), lin(col))
    base = nb.mix(nb.math('MULTIPLY', st, 0.65), base, lin((0.2, 0.17, 0.12)))
    base = nb.mix(ln, base, lin((0.1, 0.095, 0.09)))
    principled(nb, out, Base__Color=base, Roughness=nb.mixf(st, 0.32, 0.55), Normal=nb.bump(ln, 0.2, 0.002))
    return m
CREAM = marked_panel('CreamPanel', (0.74, 0.68, 0.54))
HAZ, nb, out = new_mat('Hazard')
tc = nb.n('TexCoord'); w_ = nb.n('TexWave', _wave_type='BANDS', _bands_direction='DIAGONAL', _wave_profile='SAW', Scale=6.0); nb.l(tc, 'Object', w_, 'Vector')
hz = nb.maprange((w_, 'Fac'), 0.48, 0.52); wr = nb.maprange((nb.noise(9.0, 6, 0.65), 'Fac'), 0.55, 0.68)
hc = nb.mix(hz, lin((0.85, 0.62, 0.08)), lin((0.03, 0.03, 0.03))); hc = nb.mix(wr, hc, lin((0.25, 0.24, 0.23)))
principled(nb, out, Base__Color=hc, Roughness=nb.mixf(wr, 0.4, 0.75))
LAMP = emit('LampCool', (0.86, 0.93, 1.0), 14.0)
STRIP = emit('StripCool', (0.7, 0.88, 1.0), 9.0)
DIM = emit('LampFlicker', (0.95, 0.85, 0.7), 1.6)
DEAD = emit('LampDead', (0.5, 0.55, 0.6), 0.05)

# ================================================================ corridor
CX, HW, Y0, Y1 = 0.6, 3.8, -6.0, 34.0
box('Deck', (2 * HW + 1, Y1 - Y0, 0.2), (CX, (Y0 + Y1) / 2, -0.1), fm)
for sd in (-1, 1):
    x = CX + sd * HW
    for k, y0 in enumerate(range(int(Y0), int(Y1), 2)):
        L = 2.0; yc = y0 + L / 2
        box('Kick', (0.42, L - 0.06, 0.8), (x - sd * 0.21, yc, 0.4), DARKM, bevel=0.02)
        box('KickStrip', (0.025, L - 0.3, 0.025), (x - sd * 0.43, yc, 0.78), STRIP)
        jx, jr = R.uniform(-0.01, 0.01), R.uniform(-0.3, 0.3)
        box('WallPanel', (0.1, L - 0.12, 1.86), (x - sd * 0.07 + jx, yc, 1.8), WHITE if (k + (sd > 0)) % 5 else WHITE2, bevel=0.025, rot=(0, 0, jr))
        gx_ = x - sd * 0.14
        if R.random() < 0.45:
            box('Greeble', (0.05, R.uniform(0.35, 0.7), R.uniform(0.2, 0.45)), (gx_, yc + R.uniform(-0.4, 0.4), R.uniform(1.2, 2.3)), DARKM, bevel=0.01)
        elif R.random() < 0.5:
            vz = R.uniform(1.3, 2.2)
            for v_ in range(5): box('Vent', (0.04, 0.6, 0.025), (gx_, yc, vz + v_ * 0.06), DARKM, bevel=0.004)
        box('UpperPanel', (0.1, L - 0.12, 1.6), (x - sd * (0.07 + 0.8 * math.sin(math.radians(35))), yc, 2.75 + 0.8 * math.cos(math.radians(35))),
            WHITE, bevel=0.025, rot=(0, -sd * 35, 0))
        box('Rib', (0.5, 0.26, 2.78), (x - sd * 0.25, y0, 1.39), DARKM, bevel=0.02)
        box('RibUp', (0.5, 0.26, 1.7), (x - sd * (0.25 + 0.8 * math.sin(math.radians(35))), y0, 2.78 + 0.8 * math.cos(math.radians(35))), DARKM, bevel=0.02, rot=(0, -sd * 35, 0))
        if k % 2 == 0: box('RibLight', (0.03, 0.06, 1.3), (x - sd * 0.51, y0, 1.7), STRIP)
CZ = 2.75 + 1.6 * math.cos(math.radians(35))
box('Ceiling', (2 * (HW - 0.95), Y1 - Y0, 0.2), (CX, (Y0 + Y1) / 2, CZ + 0.1), DARKM)
for k, y in enumerate(range(int(Y0) + 1, int(Y1), 2)):
    mat = DEAD if y == 9 else (DIM if y == 21 else LAMP)
    box('CeilLamp', (1.5, 0.55, 0.05), (CX, y, CZ - 0.02), mat, bevel=0.01)
    box('CeilFrame', (1.7, 0.75, 0.06), (CX, y, CZ + 0.005), DARKM, bevel=0.01)
    if mat is LAMP: light('AREA', (CX, y, CZ - 0.06), 70, (0.86, 0.92, 1.0), size=1.0, name='CeilA')
    elif mat is DIM: light('AREA', (CX, y, CZ - 0.06), 10, (1.0, 0.8, 0.6), size=1.0, name='CeilDim')
for sd in (-1, 1):  # ceiling pipes
    for j, r in enumerate((0.07, 0.05, 0.09)):
        cyl('Pipe', r, Y1 - Y0, (CX + sd * (HW - 1.15 - j * 0.22), (Y0 + Y1) / 2, CZ - 0.12 - j * 0.03), 16, DARKM if j != 1 else WHITE2, rot=(90, 0, 0))
# floor panels: cream X-marked plates along both sides + hazard band at the bulkhead
for y in range(-4, 32, 2):
    for sd in (-1, 1):
        if R.random() < 0.8:
            box('FloorPlate', (1.6, 1.8, 0.012), (CX + sd * (HW - 1.35) + R.uniform(-0.01, 0.01), y + 1, 0.006), CREAM, bevel=0.003, rot=(0, 0, R.uniform(-0.3, 0.3)))

# bulkhead with circular door ring
RY, RZ, RI, RO = 7.0, 1.55, 2.25, 2.62
bh = box('Bulkhead', (2 * HW + 0.4, 0.7, CZ + 0.3), (CX, RY, (CZ + 0.3) / 2), WHITE2)
cut = cyl('Cut', RI + 0.02, 1.6, (CX, RY, RZ), 72, None, rot=(90, 0, 0), smooth=False)
bo = bh.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
apply_mods(bh); bpy.data.objects.remove(cut)
rm, nb, out = new_mat('RingWhite')
tc = nb.n('TexCoord'); gr = nb.n('TexGradient', _gradient_type='RADIAL'); nb.l(tc, 'Object', gr, 'Vector')
seg_ = nb.maprange(nb.math('ABSOLUTE', nb.math('SUBTRACT', nb.math('FRACT', nb.math('MULTIPLY', (gr, 'Fac'), 14)), 0.5)), 0.47, 0.49)
nn = nb.noise(3.0, 6, 0.6); dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.25), True)
rc = nb.mix(nb.maprange((nn, 'Fac'), 0.3, 0.7), lin((0.62, 0.63, 0.64)), lin((0.78, 0.78, 0.79)))
rc = nb.mix(nb.math('MULTIPLY', dirt, 0.6), rc, lin((0.06, 0.05, 0.05)), 'MULTIPLY')
rc = nb.mix(seg_, rc, lin((0.05, 0.05, 0.055)))
principled(nb, out, Base__Color=rc, Roughness=nb.mixf(seg_, 0.28, 0.6), Metallic=0.15, Normal=nb.bump(nb.math('SUBTRACT', 1.0, seg_), 0.4, 0.01))
prof = [(RI, -0.55), (RO, -0.55), (RO + 0.08, -0.42), (RO + 0.08, 0.42), (RO, 0.55), (RI, 0.55), (RI - 0.06, 0.44), (RI - 0.06, -0.44), (RI, -0.55)]
ring = lathe('DoorRing', prof, 128, rm, smooth=True, cap_bottom=False); ring.location = (CX, RY, RZ); ring.rotation_euler = (math.radians(90), 0, 0)
for dz in (-0.3, 0.3):
    g = lathe('RingGlow', [(RI - 0.065, -0.02), (RI - 0.03, -0.02), (RI - 0.03, 0.02), (RI - 0.065, 0.02)], 128, STRIP, cap_bottom=False)
    g.location = (CX, RY + dz, RZ); g.rotation_euler = (math.radians(90), 0, 0)
box('HazardBand', (3.4, 0.5, 0.014), (CX, RY - 0.65, 0.007), HAZ.copy() if False else HAZ, bevel=0.003)
box('HazardBand2', (3.4, 0.5, 0.014), (CX, RY + 0.65, 0.007), HAZ, bevel=0.003)

# far wall with lit doorway and sign
ew = box('EndWall', (2 * HW + 0.4, 0.5, CZ + 0.3), (CX, Y1 - 3.0, (CZ + 0.3) / 2), WHITE2)
dc = box('DoorCut', (2.6, 1.4, 2.7), (CX - 0.4, Y1 - 3.0, 1.35))
bo = ew.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = dc; bo.solver = 'EXACT'
apply_mods(ew); bpy.data.objects.remove(dc)
box('DoorFrame', (2.9, 0.6, 0.18), (CX - 0.4, Y1 - 3.0, 2.78), DARKM, bevel=0.02)
box('BeyondGlow', (6, 0.1, 4), (CX, Y1 - 1.0, 2.0), emit('Beyond', (1.0, 0.62, 0.3), 2.2))
light('AREA', (CX - 0.4, Y1 - 2.2, 2.4), 450, (1.0, 0.6, 0.3), target=(CX - 0.4, Y1 - 12, 0.0), size=2.2, name='DoorWarm')
box('SignPlate', (1.3, 0.06, 0.6), (CX - 0.4, Y1 - 3.28, 3.35), DARKM, bevel=0.01)
def text(body, loc, size, mat, rot=(90, 0, 0), extrude=0.0):
    cu = bpy.data.curves.new('T', 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new('Text', cu); link(o); o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; cu.materials.append(mat); return o
text('C-12', (CX - 0.4, Y1 - 3.32, 3.35), 0.38, emit('SignGlow', (1.0, 0.72, 0.4), 6.0))

# props: crates (foreground left), cylinder lamp, wall lockers, enemy cover
LBL = simple_mat('Label', lin((0.72, 0.66, 0.5)), 0.6)
def crate(loc, size, rz, label=None):
    o = box('Crate', size, (loc[0], loc[1], loc[2] + size[2] / 2), CRATE, bevel=0.03, rot=(0, 0, rz))
    box('CrateBand', (size[0] + 0.02, 0.06, size[2] * 0.7), (0, size[1] * 0.3, 0), DARKM, bevel=0.01).parent = o
    box('CrateBand', (size[0] + 0.02, 0.06, size[2] * 0.7), (0, -size[1] * 0.3, 0), DARKM, bevel=0.01).parent = o
    if label:
        t = text(label, (size[0] / 2 + 0.006, 0, size[2] * 0.12), 0.16, LBL, rot=(90, 0, 90)); t.parent = o
        p = box('LabelPlate', (0.004, 0.32, 0.2), (size[0] / 2 + 0.003, 0, size[2] * 0.12), LBL); p.parent = o
        t.location.x += 0.002; p.data.materials[0] = CREAM
    return o
crate((-2.35, 0.9, 0), (1.15, 1.0, 0.95), 4, '07C'); crate((-2.4, 0.95, 0.95), (0.95, 0.8, 0.62), -7)
crate((-2.25, 2.4, 0), (0.9, 0.9, 0.7), 12, '12A')
crate((0.1, 12.4, 0), (1.5, 0.8, 0.95), 2, '31B'); crate((1.35, 12.6, 0), (0.8, 0.8, 0.7), -9)
cyl('LampCan', 0.2, 0.9, (-2.85, 3.6, 0.45), 32, WHITE2); cyl('LampCanGlow', 0.205, 0.5, (-2.85, 3.6, 0.5), 32, emit('CanGlow', (1.0, 0.92, 0.78), 5.0))
light('POINT', (-2.6, 3.6, 0.6), 25, (1.0, 0.9, 0.75), size=0.2, name='CanLight')
for y in (9.2, 10.4, 11.6, 15.2, 16.4):
    box('Locker', (0.45, 1.05, 1.9), (CX + HW - 0.5, y, 0.95), WHITE, bevel=0.03)
    box('LockerSeam', (0.47, 0.03, 1.7), (CX + HW - 0.5, y + 0.53, 0.95), DARKM)

JP = {'pelvis': (0, 0, 1.0), 'chest': (0.0, 0.06, 1.38), 'neck': (0.0, 0.08, 1.56), 'head': (0.02, 0.12, 1.7),
      'hipL': (-0.12, 0, 0.97), 'kneeL': (-0.17, 0.22, 0.55), 'ankleL': (-0.19, 0.16, 0.1),
      'hipR': (0.12, 0, 0.97), 'kneeR': (0.18, -0.12, 0.52), 'ankleR': (0.22, -0.32, 0.1),
      'shL': (-0.2, 0.08, 1.48), 'elL': (-0.16, 0.36, 1.27), 'haL': (0.0, 0.58, 1.4),
      'shR': (0.2, 0.04, 1.48), 'elR': (0.34, 0.12, 1.26), 'haR': (0.12, 0.27, 1.36)}
# ================================================================ characters: white-armoured player, dark AI with red visors
SUIT_P = fabric_mat('SuitDark', (0.06, 0.06, 0.07)); ARM_P = armor_mat('ArmorGunmetal', (0.13, 0.135, 0.14), (0.5, 0.5, 0.48))
player, _ = figure('Player', JP, SUIT_P, ARM_P, (0.35, 0.9, 1.0))
rP, _ = rifle('RifleP', (0.14, 0.0, 1.47), (0.06, 1.1, 1.43))
pl_root = bpy.data.objects.new('PlayerRoot', None); link(pl_root)
for o in (player, rP): o.parent = pl_root
pl_root.location = (-0.15, 0, 0); pl_root.rotation_euler = (0, 0, math.radians(-5.5))
SUIT_E = fabric_mat('SuitE', (0.04, 0.04, 0.045)); ARM_E = armor_mat('ArmorGraphite', (0.13, 0.13, 0.14), (0.5, 0.5, 0.5))
EPOS = [Vector((0.35, 13.3, 0.0)), Vector((2.5, 18.6, 0.0))]
for i, ep in enumerate(EPOS):
    en, _ = figure(f'Enemy{i}', JP, SUIT_E, ARM_E, (1.0, 0.12, 0.06))
    rE, _ = rifle(f'RifleE{i}', (0.14, 0.0, 1.47), (0.06, 1.1, 1.43))
    er = bpy.data.objects.new(f'EnemyRoot{i}', None); link(er)
    for o in (en, rE): o.parent = er
    er.location = ep; er.rotation_euler = (0, 0, math.radians(180 + (4 if i == 0 else 14)))
    if i == 0: er.location.z = -0.25  # crouched behind cover
    light('POINT', ep + Vector((0, -0.4, 1.72)), 1.5, (1.0, 0.15, 0.08), size=0.05, name='VisorSpill')

# ================================================================ action: muzzle flash, tracers, sparks
bpy.context.view_layer.update()
mz = rP.matrix_world @ Vector((0, 1.08, 0.0))
fwd = (rP.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
flash = emit('Flash', (1.0, 0.72, 0.35), 60.0)
for k in range(5):
    a = k * math.pi / 5
    bmx = bmesh.new(); bmesh.ops.create_cone(bmx, cap_ends=True, segments=6, radius1=0.035, radius2=0.0, depth=0.32 if k == 0 else 0.18)
    o = bm_obj('FlashCone', bmx, flash); o.location = mz + fwd * (0.15 if k == 0 else 0.05)
    dd = fwd if k == 0 else (fwd * 0.5 + Vector((math.cos(a * 2), 0, math.sin(a * 2))) * 0.8).normalized()
    o.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
light('POINT', mz + fwd * 0.12, 90, (1.0, 0.68, 0.32), size=0.05, name='MuzzleLight')
tr = emit('Tracer', (1.0, 0.85, 0.55), 30.0); trE = emit('TracerE', (1.0, 0.18, 0.1), 40.0)
def tracer(a, b, mat, r=0.012):
    d = b - a; o = cyl('Tracer', r, d.length, (a + b) / 2, 8, mat, r2=r * 0.4); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
hit = Vector((0.75, 12.0, 1.0))  # top edge of the cover crate
tracer(mz + fwd * 2.2, mz + fwd * 2.2 + (hit - mz).normalized() * 2.8, tr)
tracer(mz + fwd * 7.5, mz + fwd * 7.5 + (hit - mz).normalized() * 2.2, tr)
src = EPOS[1] + Vector((-0.05, -1.1, 1.43)); dst = Vector((-1.6, 0.5, 1.75))
dv = (dst - src).normalized(); tracer(src + dv * 5.0, src + dv * 8.5, trE, 0.016)
sp = emit('Spark', (1.0, 0.75, 0.4), 40.0)
for k in range(24):
    d = Vector((R.uniform(-1, 1), R.uniform(-1, -0.1), R.uniform(-0.05, 1))).normalized(); L = R.uniform(0.06, 0.3)
    a = hit + d * R.uniform(0.0, 0.2); tracer(a, a + d * L, sp, r=0.004)
light('POINT', hit + Vector((0, -0.25, 0.15)), 30, (1.0, 0.65, 0.3), size=0.1, name='HitLight')

# ================================================================ world, player lights, camera
wnt, wout = world_nodes(); nb = NB(wnt); bg = nb.n('Background', Color=(0.01, 0.012, 0.016), Strength=1.0); nb.l(bg, 0, wout, 'Surface')
light('AREA', (1.9, -1.2, 3.2), 12, (0.8, 0.9, 1.0), target=(-0.3, 0.2, 1.3), size=1.0, name='PlayerTop')
light('AREA', (-1.5, 2.2, 2.2), 260, (1.0, 0.82, 0.62), target=(-0.15, 0.1, 1.4), size=0.8, name='PlayerRim')
light('AREA', (1.4, 2.4, 2.3), 160, (0.7, 0.88, 1.0), target=(-0.15, 0.1, 1.4), size=0.8, name='PlayerRim2')
light('AREA', (1.2, 0.5, 0.5), 8, (0.7, 0.85, 1.0), target=(-0.3, 0.0, 1.0), size=1.0, name='PlayerFill')
camera((0.66, -2.08, 1.84), (-0.3, 14.0, 1.3), lens=30)
render('shooter', dict(fog=((0.26, 0.3, 0.36), 0, 1, 6, 70, 1), bloom=(0.8, 0.55), exposure=0.15, vignette=0.22, grade={'sat': 1.02, 'punch': 0.55}), grain=0.014, ca=0.9)
