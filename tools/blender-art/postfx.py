"""Unity-URP-style post stack on a Blender multilayer EXR: distance fog, bloom, ACES tonemap, vignette."""
import numpy as np, OpenEXR, math
from PIL import Image
from scipy.ndimage import gaussian_filter

def srgb2lin(c): c = np.asarray(c, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def read(exr):
    f = OpenEXR.File(exr); ch = {}
    for part in f.parts: ch.update(part.channels)
    def get(*names):
        for n in names:
            for k in ch:
                if k.endswith(n): return np.asarray(ch[k].pixels, np.float32)
        return None
    rgb = None
    for k in ch:
        if k.endswith("Combined") or k.endswith("Combined.RGBA") or k == "RGBA":
            a = np.asarray(ch[k].pixels, np.float32); rgb = a[..., :3]; break
    if rgb is None:
        rgb = np.stack([get("Combined.R", ".R"), get("Combined.G", ".G"), get("Combined.B", ".B")], -1)
    z = get("Depth.Z", "Depth.V", "Depth")
    if z is not None and z.ndim == 3: z = z[..., 0]
    return rgb, z

def aces(x):  # Stephen Hill's fitted ACES (sRGB -> ACEScg -> RRT/ODT fit -> sRGB), linear in / linear out
    A = np.array([[0.59719, 0.35458, 0.04823], [0.07600, 0.90834, 0.01566], [0.02840, 0.13383, 0.83777]])
    B = np.array([[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]])
    v = x @ A.T
    v = (v * (v + 0.0245786) - 0.000090537) / (v * (0.983729 * v + 0.4329510) + 0.238081)
    return np.clip(v @ B.T, 0, 1)

def agx(x, punch=0.0):
    """AgX base (Sobotka) via the common polynomial fit; linear sRGB in -> linear sRGB out."""
    M = np.array([[0.842479062253094, 0.0423282422610123, 0.0423756549057051],
                  [0.0784335999999992, 0.878468636469772, 0.0784336],
                  [0.0792237451477643, 0.0791661274605434, 0.879142973793104]])
    Mi = np.array([[1.19687900512017, -0.0528968517574562, -0.0529716355144438],
                   [-0.0980208811401368, 1.15190312990417, -0.0980434501171241],
                   [-0.0990297440797205, -0.0989611768448433, 1.15107367264116]])
    lo, hi = -12.47393, 4.026069
    v = np.maximum(x, 1e-10) @ M
    v = (np.clip(np.log2(v), lo, hi) - lo) / (hi - lo)
    v2 = v * v; v4 = v2 * v2
    v = 15.5 * v4 * v2 - 40.14 * v4 * v + 31.96 * v4 - 6.868 * v2 * v + 0.4298 * v2 + 0.1191 * v - 0.00232
    if punch:  # AgX "punchy"-style look: a little more contrast and saturation
        l = (v * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
        v = np.clip(v, 0, None) ** (1 + 0.35 * punch); l = (v * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
        v = l + (v - l) * (1 + 0.4 * punch)
    v = np.clip(v, 0, None) @ Mi
    return np.clip(v, 0, 1) ** 2.2

def process(exr, out, cam=None, fog=None, bloom=None, tonemap="aces", vignette=0.0, exposure=0.0, sky=None, grade=None):
    rgb, z = read(exr)
    rgb = rgb * (2.0 ** exposure)
    if fog and z is not None:
        col, dens, mode = fog[:3]
        d = z.astype(np.float64)
        d = np.where(d > 1e9, 1e4, d)
        if mode == 1: f = np.clip((fog[4] - d) / (fog[4] - fog[3]), 0, 1) if len(fog) > 4 else np.exp(-dens * d)
        elif mode == 2: f = np.exp(-dens * d)
        else: f = np.exp(-(dens * d) ** 2)
        if len(fog) > 5 and fog[5]: f = np.where(z > 1e9, 1.0 - (1.0 - f) * fog[5] if fog[5] < 1 else 1.0, f)
        fc = srgb2lin(col)
        rgb = rgb * f[..., None] + fc[None, None, :] * (1 - f[..., None])
    if bloom:
        thr, inten = bloom[0], bloom[1]
        lum = rgb.max(-1, keepdims=True)
        thr_lin = srgb2lin(thr)
        knee = thr_lin * 0.5
        soft = np.clip(lum - thr_lin + knee, 0, 2 * knee); soft = soft * soft / (4 * knee + 1e-5)
        contrib = np.maximum(soft, lum - thr_lin) / np.maximum(lum, 1e-5)
        br = rgb * contrib
        h = rgb.shape[0]
        acc = np.zeros_like(rgb)
        for k, wgt in ((0.004, .35), (0.012, .3), (0.03, .2), (0.07, .15)):
            s = k * h
            acc += wgt * np.stack([gaussian_filter(br[..., i], s) for i in range(3)], -1)
        rgb = rgb + acc * inten
    if grade:
        rgb = rgb * np.asarray(grade.get("tint", (1, 1, 1)))[None, None, :]
        if "sat" in grade:
            l = (rgb * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True); rgb = l + (rgb - l) * grade["sat"]
    if tonemap == "agx": rgb = agx(rgb, (grade or {}).get("punch", 0.0))
    elif tonemap == "aces": rgb = aces(rgb)
    elif tonemap == "neutral":   # URP Neutral tonemapper (Hable curve, same constants as Unity)
        def nc(x, a=0.2, b=0.29, c=0.24, d=0.272, e=0.02, f=0.3): return ((x * (a * x + c * b) + d * e) / (x * (a * x + b) + d * f)) - e / f
        ws = 1.0 / nc(5.3); rgb = np.clip(nc(np.maximum(rgb, 0) * ws) * ws, 0, 1)
    if vignette:
        h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx / w - .5) * (w / h)) ** 2 + (yy / h - .5) ** 2) / 0.9
        rgb = rgb * (1 - vignette * np.clip(r, 0, 1) ** 2 * 2.2)[..., None]
    img = (lin2srgb(rgb) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(img).save(out)
