"""Shared procedural materials (wood, iron, gold, glass, cork) with wear, dirt and scratches."""
from art_common import *
def lin(c): return tuple(x ** 2.2 for x in c)

# ================================================================ material helpers
def edge_mask(nb, radius=0.006, lo=0.75, hi=0.985):
    bev = nb.n('Bevel', Radius=radius, _samples=8); geo = nb.n('NewGeometry')
    d = nb.n('VectorMath', _operation='DOT_PRODUCT'); nb.l(bev, 'Normal', d, 0); nb.l(geo, 'Normal', d, 1)
    return nb.maprange((d, 'Value'), hi, lo)
def ao(nb, dist=0.06):
    a = nb.n('AmbientOcclusion', Distance=dist, _samples=8); return (a, 'AO')
def obj_rand(nb): return (nb.n('ObjectInfo'), 'Random')

def wood_mat(name, dark, light, grain_axis='X', scale=7.0, edge_r=0.006, worn=(0.62, 0.48, 0.33), extra=None, grain_mix=0.6, distortion=7.0, bump=0.12):
    m, nb, out = new_mat(name)
    tc = nb.n('TexCoord')
    st = {'X': (0.12, 1.4, 1.4), 'Y': (1.4, 0.12, 1.4), 'Z': (1.4, 1.4, 0.12)}[grain_axis]
    mp = nb.n('Mapping', Scale=st); nb.l(tc, 'Object', mp, 'Vector')
    off = nb.n('VectorMath', _operation='ADD'); nb.l(mp, 'Vector', off, 0); nb.set(off, 1, (0, 0, 0))
    rnd = obj_rand(nb); rv = nb.n('CombineXYZ'); nb.set(rv, 'X', nb.math('MULTIPLY', rnd, 37.0)); nb.set(rv, 'Y', nb.math('MULTIPLY', rnd, 11.0))
    nb.l(rv, 0, off, 1)
    dirn = {'X': 'Y', 'Y': 'X', 'Z': 'X'}[grain_axis]
    wave = nb.n('TexWave', _wave_type='BANDS', _bands_direction=dirn, Scale=scale, Distortion=distortion, Detail=4, Detail__Scale=1.6, Detail__Roughness=0.6)
    nb.l(off, 'Vector', wave, 'Vector')
    n1 = nb.noise(3.0, 6, 0.6, vec=(off, 'Vector'))
    n0 = nb.noise(0.9, 4, 0.5, vec=(off, 'Vector'))
    g = nb.mixf(0.5, (wave, 'Fac'), (n1, 'Fac'))
    mid = tuple((a + b) / 2 for a, b in zip(dark, light))
    fine = nb.ramp(g, [(0.0, lin(tuple(x * 0.62 for x in mid))), (0.45, lin(mid)), (1.0, lin(tuple(min(1, x * 1.25) for x in mid)))])
    base = nb.mix(nb.maprange((n0, 'Fac'), 0.25, 0.75), lin(dark), lin(light))
    base = nb.mix(grain_mix, base, fine)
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
    if extra: col = extra(nb, col)
    rough = nb.maprange((n1, 'Fac'), 0.3, 0.7, 0.68, 0.86)
    rough = nb.mixf(scr, rough, 0.88); rough = nb.mixf(wear, rough, 0.45)
    bmp = nb.bump(nb.math('ADD', (wave, 'Fac'), nb.math('MULTIPLY', scr, -0.6)), bump, 0.004)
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

