# Blender art scripts

Python scripts that build and render the 3D art and key art on the portfolio site.
Every scene is made from code: no downloaded models, textures or HDRIs.

| Script | Image on the site | Default size |
| --- | --- | --- |
| `lowpoly.py` | Low-Poly Valley | 1440 × 1800 |
| `props.py` | Treasure Props | 1440 × 1800 |
| `golem.py` | Stone Golem | 1440 × 1800 |
| `desk.py` | Late-Night Dev Desk (its laptop screen uses `assets/screenshots/battle-blaster/2.jpg`) | 1440 × 1800 |
| `obstacle.py` | Obstacle Assault key art: a sky course styled after typical builds of the course project, platforms moving like the project's MovingPlatform code | 1920 × 1080 |
| `shooter.py` | Shooter Sam key art: a sci-fi station corridor styled after typical builds of the course project | 1920 × 1080 |

Shared code:

- `art_common.py`: scene setup, a small shader-node builder, mesh helpers, rendering and the film finish (grain and chromatic aberration).
- `mats.py`: procedural wood, iron, gold, glass, liquid and cork materials, with edge wear, dirt and rust masks.
- `postfx.py`: post-processing of the raw EXR: depth fog, bloom, vignette, AgX tone mapping and grading.

## Running

The scripts use Blender as a Python module (`bpy` 5.3, which needs Python 3.13).

```bash
python3.13 -m venv venv
```

```bash
venv/bin/pip install bpy==5.3.0 numpy scipy pillow OpenEXR
```

Arguments are width, height and Cycles samples. A quick low-resolution preview:

```bash
venv/bin/python lowpoly.py 360 450 16
```

The final quality used on the site:

```bash
venv/bin/python lowpoly.py 1440 1800 160
```

The key art was rendered at `1920 1080 128`. Each run writes `out/<name>.png` (the finished image) and `out/<name>_raw.exr` (the raw render with a depth pass). The `out/` folder is not committed.

Renders use the CPU. On a 4-core machine a final render takes about 4–10 minutes.
