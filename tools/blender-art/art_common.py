"""Shared helpers for the 3D-art renders: scene setup, node building, mesh builders, post."""
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    W = int(a[0]) if len(a) > 0 else 360; H = int(a[1]) if len(a) > 1 else 450; S = int(a[2]) if len(a) > 2 else 16
    return W, H, S

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def setup(W, H, samples, bounces=8):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = bounces; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8; sc.cycles.volume_bounces = 1; sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.film_transparent = False
    sc.view_layers[0].use_pass_z = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    return sc

def world_nodes():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    return nt, out

def camera(loc, target, lens=50, fstop=None, focus=None, sensor=36):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.sensor_width = sensor; cd.sensor_fit = 'AUTO'
    cd.clip_start = 0.02; cd.clip_end = 2000
    cam = bpy.data.objects.new('Cam', cd); bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else d.length
    bpy.context.scene.camera = cam
    return cam

def light(kind, loc, energy, color=(1, 1, 1), rot=None, target=None, size=None, angle=None, spot=None, blend=0.15, name=None):
    ld = bpy.data.lights.new(name or kind, kind); ld.energy = energy; ld.color = color
    if size is not None:
        if kind == 'AREA': ld.size = size
        else: ld.shadow_soft_size = size
    if angle is not None: ld.angle = math.radians(angle)
    if spot is not None: ld.spot_size = math.radians(spot); ld.spot_blend = blend
    ob = bpy.data.objects.new(ld.name, ld); bpy.context.scene.collection.objects.link(ob); ob.location = loc
    if target is not None:
        d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    elif rot is not None: ob.rotation_euler = [math.radians(r) for r in rot]
    return ob

def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob

# ---------------------------------------------------------------- nodes
class NB:
    """Tiny node-graph builder. n('TexNoise', Scale=4) ; l(a, 'Fac', b, 'Base Color')"""
    def __init__(s, nt): s.nt = nt; s.x = 0
    def n(s, typ, *, label=None, **kw):
        t = typ if typ.startswith(('ShaderNode', 'NodeReroute')) else 'ShaderNode' + typ
        nd = s.nt.nodes.new(t); nd.location = (s.x, 0); s.x += 40
        props = {k[1:]: v for k, v in kw.items() if k.startswith('_')}
        for k, v in props.items(): setattr(nd, k, v)
        for k, v in kw.items():
            if k.startswith('_'): continue
            s.set(nd, k.replace('__', ' '), v)
        return nd
    @staticmethod
    def sock(socks, key):
        if isinstance(key, int): return socks[key]
        for sk in socks:
            if sk.identifier == key and sk.enabled: return sk
        for sk in socks:
            if sk.name == key and sk.enabled: return sk
        for sk in socks:
            if sk.identifier == key or sk.name == key: return sk
        raise KeyError(f'{key} not in {[x.identifier for x in socks]}')
    def set(s, nd, key, v):
        sk = s.sock(nd.inputs, key)
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sk)
        elif isinstance(v, tuple) and len(v) == 2 and isinstance(v[0], bpy.types.Node): s.nt.links.new(s.sock(v[0].outputs, v[1]), sk)
        else:
            if hasattr(sk, 'default_value'):
                dv = sk.default_value
                if hasattr(dv, '__len__') and not isinstance(v, (list, tuple)): v = [v] * len(dv)
                if hasattr(dv, '__len__') and len(v) == 3 and len(dv) == 4: v = list(v) + [1]
                sk.default_value = v
    def o(s, nd, key=0): return s.sock(nd.outputs, key)
    def l(s, a, ak, b, bk): s.nt.links.new(s.sock(a.outputs, ak), s.sock(b.inputs, bk))
    # convenience
    def mix(s, fac, a, b, blend='MIX'):
        m = s.n('Mix', _data_type='RGBA', _blend_type=blend)
        s.set(m, 'Factor_Float', fac); s.set(m, 'A_Color', a); s.set(m, 'B_Color', b)
        return s.o(m, 'Result_Color')
    def mixf(s, fac, a, b):
        m = s.n('Mix', _data_type='FLOAT'); s.set(m, 'Factor_Float', fac); s.set(m, 'A_Float', a); s.set(m, 'B_Float', b)
        return s.o(m, 'Result_Float')
    def ramp(s, fac, stops, interp='LINEAR'):
        r = s.n('ValToRGB'); s.set(r, 'Fac', fac); cr = r.color_ramp; cr.interpolation = interp
        while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
        cr.elements[0].position = stops[0][0]; cr.elements[0].color = list(stops[0][1]) + ([1] if len(stops[0][1]) == 3 else [])
        for p, c in stops[1:]:
            e = cr.elements.new(p); e.color = list(c) + ([1] if len(c) == 3 else [])
        return s.o(r, 'Color')
    def math(s, op, a, b=0.0, clamp=False):
        m = s.n('Math', _operation=op, _use_clamp=clamp)
        s.set(m, 0, a); s.set(m, 1, b); return s.o(m, 0)
    def maprange(s, v, a, b, c=0.0, d=1.0):
        m = s.n('MapRange'); s.set(m, 'Value', v); s.set(m, 'From Min', a); s.set(m, 'From Max', b); s.set(m, 'To Min', c); s.set(m, 'To Max', d)
        return s.o(m, 'Result')
    def noise(s, scale, detail=6, rough=0.55, vec=None, dims='3D', distortion=0.0):
        nd = s.n('TexNoise', _noise_dimensions=dims, Scale=scale, Detail=detail, Roughness=rough, Distortion=distortion)
        if vec is not None: s.set(nd, 'Vector', vec)
        return nd
    def bump(s, h, strength=0.3, dist=0.01, normal=None):
        b = s.n('Bump', Strength=strength, Distance=dist, Height=h)
        if normal is not None: s.set(b, 'Normal', normal)
        return s.o(b, 'Normal')

def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, NB(nt), out

def principled(nb, out, **kw):
    p = nb.n('BsdfPrincipled', **kw); nb.l(p, 'BSDF', out, 'Surface'); return p

def simple_mat(name, color, rough=0.5, metal=0.0, **kw):
    m, nb, out = new_mat(name)
    principled(nb, out, Base__Color=color, Roughness=rough, Metallic=metal, **kw); return m

# ---------------------------------------------------------------- mesh
def mesh_obj(name, verts, faces, mat=None, smooth=False, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    ob = bpy.data.objects.new(name, me); link(ob, coll)
    if mat: me.materials.append(mat)
    if smooth: me.shade_smooth()
    return ob

def bm_obj(name, bm, mat=None, smooth=False, coll=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.update()
    ob = bpy.data.objects.new(name, me); link(ob, coll)
    if mat:
        if isinstance(mat, (list, tuple)):
            for m in mat: me.materials.append(m)
        else: me.materials.append(mat)
    if smooth: me.shade_smooth()
    return ob

def lathe(name, prof, seg=48, mat=None, smooth=True, cap_bottom=True, cap_top=False, coll=None):
    """prof: [(r, z)] bottom->top. Builds a closed-ish surface of revolution."""
    V, F = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            F.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    if cap_bottom and prof[0][0] > 1e-5:
        c = len(V); V.append((0, 0, prof[0][1]))
        for i in range(seg): F.append((c, ((i + 1) % seg) * n, i * n))
    if cap_top and prof[-1][0] > 1e-5:
        c = len(V); V.append((0, 0, prof[-1][1]))
        for i in range(seg): F.append((c, i * n + n - 1, ((i + 1) % seg) * n + n - 1))
    return mesh_obj(name, V, F, mat, smooth, coll)

def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, seg=3, rot=(0, 0, 0), coll=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = bm_obj(name, bm, mat, coll=coll); ob.location = loc; ob.rotation_euler = [math.radians(r) for r in rot]
    if bevel > 0:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
        b.harden_normals = False
        ob.data.shade_smooth()
        try: ob.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
        except Exception: pass
    return ob

def cyl(name, r, h, loc=(0, 0, 0), seg=32, mat=None, rot=(0, 0, 0), bevel=0.0, r2=None, coll=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = bm_obj(name, bm, mat, coll=coll); ob.location = loc; ob.rotation_euler = [math.radians(x) for x in rot]
    if bevel > 0:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth:
        ob.data.shade_smooth()
        try: ob.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
        except Exception: pass
    return ob

def jitter_verts(ob, amt, seed=0, scale=1.0):
    R = random.Random(seed)
    for v in ob.data.vertices:
        p = v.co * scale
        v.co += Vector((noise.noise(p + Vector((seed, 0, 0))), noise.noise(p + Vector((0, seed + 7, 0))), noise.noise(p + Vector((0, 0, seed + 13))))) * amt

def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); old = ob.data; ob.modifiers.clear(); ob.data = me
    bpy.data.meshes.remove(old)

# ---------------------------------------------------------------- render + post
def render(name, post=None, grain=0.016, ca=1.2):
    sc = bpy.context.scene; raw = os.path.join(OUT, name + '_raw.exr')
    s = sc.render.image_settings
    s.media_type = 'MULTI_LAYER_IMAGE'; s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '32'
    sc.render.filepath = raw; bpy.ops.render.render(write_still=True)
    finish(raw, os.path.join(OUT, name + '.png'), post or {}, grain, ca)

def finish(raw, png, post, grain=0.025, ca=1.2):
    import postfx
    from PIL import Image
    post = dict(post); post.setdefault('tonemap', 'agx')
    postfx.process(raw, png, **post)
    im = np.asarray(Image.open(png)).astype(np.float32) / 255.0
    h, w = im.shape[:2]
    if ca:  # lateral chromatic aberration: scale R out, B in, radially
        from scipy.ndimage import map_coordinates
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cy, cx = (h - 1) / 2, (w - 1) / 2
        rmax = math.hypot(cx, cy)
        for ch, k in ((0, ca), (2, -ca)):
            sc_ = 1 + k / rmax
            im[..., ch] = map_coordinates(im[..., ch], [cy + (yy - cy) / sc_, cx + (xx - cx) / sc_], order=1, mode='nearest')
    if grain:
        rng = np.random.default_rng(3)
        g = rng.normal(0, 1, (h, w)).astype(np.float32)
        from scipy.ndimage import gaussian_filter
        g = gaussian_filter(g, 0.6); g /= g.std() + 1e-6
        lum = im.mean(-1, keepdims=True)
        im = im + g[..., None] * grain * (0.35 + 0.65 * (1 - np.abs(lum - 0.45) * 1.6).clip(0.15, 1))
    Image.fromarray((im.clip(0, 1) * 255 + 0.5).astype(np.uint8)).save(png)
    print('saved', png)
