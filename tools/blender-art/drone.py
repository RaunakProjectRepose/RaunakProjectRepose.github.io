"""Hard-surface study: a scout drone hovering in a studio. Lofted and beveled hull, boolean intakes, panel seams,
carbon arms, guarded rotors, a camera gimbal, painted metal with chipped edges, and emissive status lights."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_common import *
from mats import edge_mask, ao, lin

W, H_, S = args()
reset(); sc = setup(W, H_, S, bounces=10)
R = random.Random(7)
ORANGE = lin((1.0, 0.54, 0.24)); TEAL = lin((0.18, 0.90, 0.77))

# ================================================================ helpers
def hard(ob, w, seg=3, angle=30):
    """Angle-limited bevel + weighted normals: crisp hard-surface edges that still catch a highlight."""
    b = ob.modifiers.new('bev', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle)
    ob.data.shade_smooth()
    ob.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    return ob

def sharp(ob, deg=35):
    ob.data.shade_smooth()
    try: ob.data.set_sharp_from_angle(angle=math.radians(deg))
    except Exception: pass
    return ob

def rod(name, p0, p1, r, mat, seg=16):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    ob = cyl(name, r, d.length, loc=(p0 + p1) / 2, seg=seg, mat=mat)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return ob

def tbox(name, half, loc, mat, taper=None, rot=0.0):
    """Box from (x0..x1, ±y, ±z) half-extents; taper=(ky, kz) narrows the +x end."""
    (x0, x1), hy, hz = half
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        t = 1.0 if v.co.x > 0 else 0.0
        ky, kz = (1 + (taper[0] - 1) * t, 1 + (taper[1] - 1) * t) if taper else (1, 1)
        v.co = Vector((x0 if v.co.x < 0 else x1, v.co.y * 2 * hy * ky, v.co.z * 2 * hz * kz))
    ob = bm_obj(name, bm, mat); ob.location = loc; ob.rotation_euler = (0, 0, rot); return ob

# ================================================================ materials
def paint_mat(name, col, rough=0.34, coat=0.4, seams=(), wear_amt=1.0, metal_under=(0.66, 0.66, 0.64)):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord'); sep = nb.n('SeparateXYZ'); nb.l(tc, 'Object', sep, 0)
    n1 = nb.noise(90.0, 3, 0.5, vec=(tc, 'Object'))          # orange-peel
    n2 = nb.noise(5.0, 6, 0.6, vec=(tc, 'Object'))           # soft tone variation
    wn = nb.noise(30.0, 8, 0.72, vec=(tc, 'Object'))         # where the chips are
    em = edge_mask(nb, 0.0035)
    wear = nb.math('MULTIPLY', nb.math('MULTIPLY', em, nb.maprange((wn, 'Fac'), 0.44, 0.62), True), wear_amt, True)
    chip = nb.maprange(wear, 0.32, 0.46)
    base = nb.mix(nb.maprange((n2, 'Fac'), 0.3, 0.7), col, tuple(c * 0.86 for c in col))
    seam = None
    for ax, v in seams:   # panel gaps, in object space
        d = nb.math('ABSOLUTE', nb.math('SUBTRACT', (sep, ax), v))
        s_ = nb.maprange(d, 0.0011, 0.0026, 1.0, 0.0)
        seam = s_ if seam is None else nb.math('MAXIMUM', seam, s_)
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.03), True)
    if seam is not None: dirt = nb.math('MAXIMUM', dirt, nb.math('MULTIPLY', seam, 0.92))
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.8), base, lin((0.05, 0.045, 0.04)), 'MULTIPLY')
    c = nb.mix(chip, c, lin(metal_under))
    rr = nb.mixf(chip, nb.maprange((n1, 'Fac'), 0.3, 0.7, rough - 0.05, rough + 0.06), 0.3)
    h = nb.math('MULTIPLY', (n1, 'Fac'), 0.12)
    if seam is not None: h = nb.math('SUBTRACT', h, seam)
    h = nb.math('SUBTRACT', h, nb.math('MULTIPLY', chip, 0.35))
    principled(nb, out, Base__Color=c, Roughness=rr, Metallic=chip, Coat__Weight=nb.math('MULTIPLY', nb.math('SUBTRACT', 1.0, chip, True), coat),
               Coat__Roughness=0.1, Normal=nb.bump(h, 0.3, 0.0015))
    return m

def carbon_mat(name):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord')
    ck = nb.n('TexChecker', Scale=360.0, Color1=(1, 1, 1), Color2=(0, 0, 0)); nb.l(tc, 'Object', ck, 'Vector')   # a fine weave, read mostly through the roughness
    n = nb.noise(40.0, 4, 0.6, vec=(tc, 'Object'))
    c = nb.mix((ck, 'Fac'), lin((0.06, 0.062, 0.068)), lin((0.045, 0.047, 0.052)))
    em = edge_mask(nb, 0.003); wn = nb.noise(30.0, 6, 0.7)
    wear = nb.math('MULTIPLY', em, nb.maprange((wn, 'Fac'), 0.48, 0.64), True)
    c = nb.mix(nb.math('MULTIPLY', wear, 0.6), c, lin((0.2, 0.2, 0.21)))
    principled(nb, out, Base__Color=c, Roughness=nb.mixf((ck, 'Fac'), 0.24, 0.42), Coat__Weight=0.7, Coat__Roughness=0.06,
               Normal=nb.bump((n, 'Fac'), 0.05, 0.001))
    return m

def plastic_mat(name, col, rough=0.5):
    m, nb, out = new_mat(name)
    n = nb.noise(60.0, 4, 0.6); em = edge_mask(nb, 0.002)
    c = nb.mix(nb.math('MULTIPLY', em, 0.35), lin(col), lin(tuple(min(1, x * 2.2 + 0.05) for x in col)))
    dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.02), True)
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.6), c, lin((0.02, 0.02, 0.02)), 'MULTIPLY')
    principled(nb, out, Base__Color=c, Roughness=nb.maprange((n, 'Fac'), 0.3, 0.7, rough - 0.06, rough + 0.06), Normal=nb.bump((n, 'Fac'), 0.04, 0.001))
    return m

def alu_mat(name, col=(0.80, 0.80, 0.82), rough=0.28):
    m, nb, out = new_mat(name)
    n = nb.noise(140.0, 3, 0.5); dirt = nb.math('SUBTRACT', 1.0, ao(nb, 0.015), True)
    c = nb.mix(nb.math('MULTIPLY', dirt, 0.7), lin(col), lin((0.2, 0.19, 0.18)), 'MULTIPLY')
    principled(nb, out, Base__Color=c, Metallic=1.0, Roughness=nb.maprange((n, 'Fac'), 0.3, 0.7, rough - 0.05, rough + 0.05), Anisotropic=0.55)
    return m

def glow_mat(name, col, strength):
    m, nb, out = new_mat(name); e = nb.n('Emission', Color=col, Strength=strength); nb.l(e, 0, out, 'Surface'); return m

HULL_SEAMS = (('Y', -0.17), ('Y', 0.20), ('Y', 0.245), ('Z', -0.03), ('Z', 0.03))
HULL = paint_mat('HullPaint', lin((0.74, 0.74, 0.72)), seams=HULL_SEAMS)
GUARD = paint_mat('GuardPaint', lin((0.36, 0.37, 0.39)), rough=0.4, wear_amt=1.4)
ACCENT = paint_mat('AccentPaint', lin((0.86, 0.38, 0.13)), rough=0.3, seams=(('X', 0.0), ('Y', 0.035)), wear_amt=1.2)
CARBON = carbon_mat('Carbon')
DARK = plastic_mat('DarkPlastic', (0.045, 0.047, 0.05), 0.48)
RUBBER = plastic_mat('Rubber', (0.03, 0.03, 0.032), 0.7)
DOMEM = plastic_mat('DomePlastic', (0.72, 0.72, 0.70), 0.42)
ALU = alu_mat('Aluminium'); DALU = alu_mat('DarkAlu', (0.34, 0.34, 0.36), 0.34)
LED_T = glow_mat('LedTeal', TEAL, 28.0); LED_O = glow_mat('LedOrange', ORANGE, 30.0)
m, nb, out = new_mat('LensGlass')
principled(nb, out, Base__Color=lin((0.01, 0.012, 0.016)), Roughness=0.04, Coat__Weight=1.0, Coat__Roughness=0.02,
           Thin__Film__Thickness=360.0, Thin__Film__IOR=1.38)
LENS = m

before = set(bpy.data.objects)

# ================================================================ hull: five chamfered sections, lofted nose to tail
def prof(w, h, z0, c1, c2):
    return [(-w, z0 - h + c2), (-w + c2, z0 - h), (w - c2, z0 - h), (w, z0 - h + c2), (w, z0 + h - c1), (w - c1, z0 + h), (-w + c1, z0 + h), (-w, z0 + h - c1)]
SECT = [(-0.27, 0.07, 0.035, 0.000, 0.022, 0.014), (-0.17, 0.13, 0.070, 0.005, 0.040, 0.022), (0.02, 0.16, 0.070, 0.005, 0.042, 0.024),
        (0.20, 0.13, 0.060, 0.015, 0.040, 0.020), (0.28, 0.08, 0.036, 0.022, 0.022, 0.012)]
bm = bmesh.new(); rings = []
for y, w, h, z0, c1, c2 in SECT:
    rings.append([bm.verts.new((x, y, z)) for x, z in prof(w, h, z0, c1, c2)])
for a, b in zip(rings, rings[1:]):
    for k in range(8): bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
hull = bm_obj('Hull', bm, HULL)
# side intakes: boolean recesses (the cutter's dark material is transferred to the cut faces)
for sx in (-1, 1):
    ct = box(f'IntakeCutter{sx}', (0.07, 0.16, 0.037), loc=(sx * 0.17, 0.02, -0.0065), mat=DARK)
    ct.hide_render = True; ct.display_type = 'WIRE'
    bo = hull.modifiers.new(f'intake{sx}', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = ct; bo.solver = 'EXACT'
    try: bo.material_mode = 'TRANSFER'
    except Exception: pass
    for i in range(9):   # cooling fins in the recess
        box(f'Fin{sx}_{i}', (0.016, 0.0035, 0.03), loc=(sx * 0.143, -0.045 + i * 0.0162, -0.0065), mat=DALU, bevel=0.0008, seg=2)
    box(f'SideLED{sx}', (0.004, 0.05, 0.004), loc=(sx * 0.1605, 0.02, -0.036), mat=LED_T)
hard(hull, 0.006, 3, 28)

# top hatch: an orange plate, narrower at the nose, with bolts, a GPS dome and the airframe number
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    k = 0.74 if v.co.y < 0 else 1.0
    v.co = Vector((v.co.x * 0.15 * k, 0.01 + v.co.y * 0.26, 0.081 + v.co.z * 0.012))
hard(bm_obj('TopHatch', bm, ACCENT), 0.0035, 3, 30)
for x, y in ((-0.06, 0.12), (0.06, 0.12), (-0.044, -0.098), (0.044, -0.098)):
    cyl('Bolt', 0.0045, 0.003, loc=(x, y, 0.0875), seg=6, mat=ALU, bevel=0.0006)
dome = cyl('GPSDome', 0.032, 0.02, loc=(0, 0.168, 0.08), seg=48, mat=DOMEM)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=0.032)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
bpy.data.objects.remove(dome); dome = bm_obj('GPSDome', bm, DOMEM, smooth=True); dome.location = (0, 0.168, 0.075); dome.scale = (1, 1, 0.55)
cu = bpy.data.curves.new('Decal', 'FONT'); cu.body = 'SX-07'; cu.size = 0.034; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0002
cu.materials.append(plastic_mat('DecalInk', (0.03, 0.03, 0.035), 0.5))
txt = bpy.data.objects.new('Decal', cu); link(txt); txt.location = (0, 0.085, 0.0874)
# sensor visor on the sloped nose (follows the slope between the nose and front sections)
sl = math.atan2(0.075 - 0.035, 0.10)
hard(box('Visor', (0.096, 0.05, 0.006), loc=(0, -0.227, 0.0545), mat=LENS, rot=(math.degrees(sl), 0, 0)), 0.0028, 3)
# nose light bar
box('NoseLED', (0.07, 0.004, 0.006), loc=(0, -0.2715, 0.008), mat=LED_T)

# ================================================================ arms, motors, rotors, guards
def blade(name, ccw, r0=0.014, r1=0.150, n=16):
    V, F = [], []
    for i in range(n + 1):
        t = i / n; r = r0 + (r1 - r0) * t
        chord = (0.024 + 0.010 * math.sin(math.pi * min(1.0, t * 1.5))) * (1 - 0.65 * max(0.0, (t - 0.82) / 0.18) ** 2)
        p = math.radians(26 * (1 - t) + 9 * t) * ccw; th = 0.0034 * (1 - t) + 0.0013 * t
        for y, z in ((-chord * 0.5, 0), (-chord * 0.28, th * 0.9), (chord * 0.2, th * 0.6), (chord * 0.5, 0), (chord * 0.2, -th * 0.3), (-chord * 0.28, -th * 0.5)):
            V.append((r, y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)))
    for i in range(n):
        for k in range(6): F.append((i * 6 + k, i * 6 + (k + 1) % 6, (i + 1) * 6 + (k + 1) % 6, (i + 1) * 6 + k))
    F.append(tuple(range(6))[::-1]); F.append(tuple(range(n * 6, n * 6 + 6)))
    return mesh_obj(name, V, F, DARK, smooth=True)

for sx in (-1, 1):
    for sy in (-1, 1):
        M = Vector((sx * 0.40, sy * 0.31, 0.0)); root = Vector((sx * 0.10, sy * 0.08, 0.0)); d = M - root
        a = math.atan2(d.y, d.x); L = d.length
        hard(tbox('Arm', ((0.0, L), 0.022, 0.016), (root.x, root.y, 0.0), CARBON, taper=(0.74, 0.76), rot=a), 0.004, 2, 30)
        sl = L - 0.075
        hard(tbox('ArmBand', ((sl, sl + 0.022), 0.0192, 0.0142), (root.x, root.y, 0.0), ACCENT, rot=a), 0.0015, 2, 30)
        hard(cyl('MotorPod', 0.036, 0.05, loc=(M.x, M.y, 0.018), seg=48, mat=ALU), 0.003, 3, 30)
        for z in (0.004, 0.014, 0.024):
            cyl('PodGroove', 0.0366, 0.0022, loc=(M.x, M.y, z), seg=48, mat=DALU)
        hard(cyl('PodCap', 0.03, 0.01, loc=(M.x, M.y, 0.048), seg=48, mat=DARK), 0.002, 2, 30)
        cyl('Hub', 0.012, 0.012, loc=(M.x, M.y, 0.059), seg=24, mat=DALU, r2=0.006, bevel=0.0015)
        spin = R.uniform(0, 360); ccw = 1 if sx * sy > 0 else -1
        for k in range(2):
            b = blade('Blade', ccw); b.location = (M.x, M.y, 0.057); b.rotation_euler = (0, 0, math.radians(spin + 180 * k))
        led = cyl('PodLED', 0.012, 0.008, loc=(M.x, M.y, -0.009), seg=24, mat=LED_T if sy < 0 else LED_O)
        # rotor guard: a flat ring on three struts
        zc = 0.058
        ring = lathe('Guard', [(0.158, zc - 0.011), (0.168, zc - 0.011), (0.168, zc + 0.011), (0.158, zc + 0.011), (0.158, zc - 0.011)],
                     seg=128, mat=GUARD, cap_bottom=False)
        sharp(ring, 30); ring.location = (M.x, M.y, 0.0)
        for k in range(3):
            ang = a + math.radians(120 * k)
            hard(tbox('Strut', ((0.034, 0.16), 0.0042, 0.003), (M.x, M.y, 0.05), CARBON, rot=ang), 0.0012, 2, 30)

# ================================================================ camera gimbal under the nose
G = Vector((0, -0.16, -0.115))
cyl('GimbalMount', 0.028, 0.012, loc=(0, -0.16, -0.071), seg=40, mat=DALU, bevel=0.002)
hard(box('YokeTop', (0.11, 0.022, 0.008), loc=(0, -0.16, -0.081), mat=DARK), 0.002, 2)
for sx in (-1, 1):
    hard(box('YokeSide', (0.008, 0.03, 0.055), loc=(sx * 0.051, -0.16, -0.106), mat=DARK), 0.002, 2)
    rod('Pivot', (sx * 0.043, G.y, G.z), (sx * 0.058, G.y, G.z), 0.008, ALU, 24)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.042)
ball = bm_obj('GimbalBall', bm, DARK, smooth=True); ball.location = G
dv = Vector((0, -math.cos(math.radians(15)), -math.sin(math.radians(15))))
rod('LensBarrel', G + dv * 0.03, G + dv * 0.052, 0.024, DALU, 40)
rod('LensRing', G + dv * 0.0515, G + dv * 0.053, 0.0215, LED_T, 40)
rod('LensGlass', G + dv * 0.052, G + dv * 0.0545, 0.0178, LENS, 40)

# ================================================================ skids and antennas
for sx in (-1, 1):
    x = sx * 0.11
    pts = [(x, -0.215, -0.15), (x, -0.19, -0.176), (x, -0.15, -0.183), (x, 0.15, -0.183), (x, 0.20, -0.176), (x, 0.226, -0.156)]
    cu = bpy.data.curves.new('Skid', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.order_u = 3; sp.use_endpoint_u = True; cu.bevel_depth = 0.0065; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.resolution_u = 24
    cu.materials.append(RUBBER); link(bpy.data.objects.new('Skid', cu))
    for sy in (-1, 1):
        rod('SkidStrut', (sx * 0.075, sy * 0.10, -0.05), (x, sy * 0.125, -0.18), 0.0055, DARK)
    rod('Antenna', (sx * 0.05, 0.215, 0.06), (sx * 0.076, 0.272, 0.165), 0.0028, DARK, 12)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.0058)
    tip = bm_obj('AntennaTip', bm, LED_O if sx > 0 else DARK, smooth=True); tip.location = (sx * 0.076, 0.272, 0.165)

# all parts ride on one empty: hover height, nose-down pitch, a small bank and yaw toward the camera
drone = bpy.data.objects.new('Drone', None); link(drone)
drone.location = (0, 0, 0.62); drone.rotation_euler = (math.radians(6), math.radians(5), math.radians(12))
DRONE_PARTS = bpy.data.collections.new('DroneParts')   # light-linking target: the rim lights only light these
for ob in set(bpy.data.objects) - before:
    if ob is not drone: ob.parent = drone; DRONE_PARTS.objects.link(ob)

# ================================================================ studio: cyclorama, lights, camera
def cyclorama(width=12.0, y0=-6.0, y1=1.4, r=2.2, top=7.0, seg=24):
    prof_ = [(y0, 0.0), (y1, 0.0)] + [(y1 + r * math.sin(t), r - r * math.cos(t)) for t in (math.pi / 2 * i / seg for i in range(1, seg + 1))] + [(y1 + r, top)]
    V, F = [], []
    for y, z in prof_: V += [(-width / 2, y, z), (width / 2, y, z)]
    for i in range(len(prof_) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return V, F
m, nb, out = new_mat('Backdrop')
tc = nb.n('TexCoord'); n = nb.noise(1.2, 4, 0.5, vec=(tc, 'Object')); n2 = nb.noise(25.0, 4, 0.5, vec=(tc, 'Object'))
c = nb.mix(nb.maprange((n, 'Fac'), 0.3, 0.7), lin((0.15, 0.155, 0.17)), lin((0.18, 0.185, 0.2)))
principled(nb, out, Base__Color=c, Roughness=nb.maprange((n2, 'Fac'), 0.3, 0.7, 0.26, 0.42), Normal=nb.bump((n2, 'Fac'), 0.02, 0.001))
V, F = cyclorama(); mesh_obj('Cyclorama', V, F, m, smooth=True)

nt, wout = world_nodes(); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.004, 0.0045, 0.005, 1); bg.inputs[1].default_value = 1.0
nt.links.new(bg.outputs[0], wout.inputs[0])
def area(name, loc, target, energy, col, sx, sy):
    ob = light('AREA', loc, energy, col, target=target, size=sx, name=name); ob.data.shape = 'RECTANGLE'; ob.data.size_y = sy; return ob
area('Key', (-1.5, -1.3, 2.3), (0, 0, 0.6), 200, (1.0, 0.95, 0.9), 1.4, 0.9)
area('Top', (0.2, 0.3, 2.8), (0, 0, 0.6), 80, (0.95, 0.97, 1.0), 1.0, 1.0)
light('SPOT', (0.1, -0.1, 3.2), 700, (1.0, 0.96, 0.92), target=(0, 0, 0), size=0.25, spot=26, blend=0.6, name='FloorPool')
area('Fill', (2.2, -1.4, 0.9), (0, 0, 0.6), 55, (0.85, 0.92, 1.0), 1.2, 1.2)
# the coloured rim strips are light-linked to the drone, so they edge it without washing the floor
for nm, loc, e, col in (('RimOrange', (1.3, 1.6, 1.3), 220, (1.0, 0.52, 0.22)), ('RimTeal', (-1.5, 1.4, 1.2), 170, (0.25, 0.92, 0.82))):
    ob = area(nm, loc, (0, 0, 0.66), e, col, 0.5, 1.6); ob.light_linking.receiver_collection = DRONE_PARTS
light('SPOT', (0, 1.2, 0.12), 900, (1.0, 0.93, 0.85), target=(0, 3.6, 1.5), size=0.3, spot=75, blend=1.0, name='Halo')

az, el, dist = math.radians(36), math.radians(24), 2.95; tgt = Vector((0, 0, 0.5))
cl = tgt + Vector((dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
camera(tuple(cl), tuple(tgt), lens=60, fstop=4.0, focus=(cl - Vector((0.05, -0.22, 0.56))).length)

render('drone', dict(bloom=(0.8, 0.45), exposure=0.0, vignette=0.24, grade={'sat': 1.03, 'punch': 0.5}))
