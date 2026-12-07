"""Project Wanderer WorldGenerator.cs re-run in Python with UnityEngine.Random (Xorshift128)."""
import math
M32 = 0xFFFFFFFF
class URandom:
    def __init__(s, seed):
        s.x = seed & M32; s.y = (s.x * 1812433253 + 1) & M32; s.z = (s.y * 1812433253 + 1) & M32; s.w = (s.z * 1812433253 + 1) & M32
    def next(s):
        t = (s.x ^ (s.x << 11)) & M32; s.x, s.y, s.z = s.y, s.z, s.w
        s.w = (s.w ^ (s.w >> 19) ^ t ^ (t >> 8)) & M32; return s.w
    def value(s): return (s.next() & 0x7FFFFF) / 8388607.0
    def range(s, a, b): t = s.value(); return a * t + (1 - t) * b
COUNTS = (('tree', 50), ('rock', 30), ('iron', 15), ('bush', 40))
def generate(seed, radius=50, min_dist=7.0):
    """Returns [(kind, x_unity, z_unity, yaw_deg)] in spawn order."""
    r = URandom(seed); used = []; out = []
    for kind, n in COUNTS:
        for _ in range(n):
            x = r.range(-radius, radius); z = r.range(-radius, radius)
            if all(math.hypot(x - ux, z - uz) >= min_dist for ux, uz in used):
                yaw = r.range(0, 360); used.append((x, z)); out.append((kind, x, z, yaw))
    return out
if __name__ == '__main__':
    import sys
    for seed in (12345, 2024, 777):
        g = generate(seed); c = {k: sum(1 for o in g if o[0] == k) for k, _ in COUNTS}
        print(seed, len(g), c)
    g = generate(12345)
    px, pz = -0.3, -9.6
    near = sorted(g, key=lambda o: math.hypot(o[1] - px, o[2] - pz))[:22]
    for o in near:
        d = math.hypot(o[1] - px, o[2] - pz); a = math.degrees(math.atan2(o[1] - px, o[2] - pz))
        print(f'{o[0]:5s} x{o[1]:7.2f} z{o[2]:7.2f}  dist {d:5.1f} bearing {a:6.1f}')
