# Blender art scripts

Python scripts that build and render the 3D art and key art on the portfolio site.
Every scene is made from code: no downloaded models, textures or HDRIs.

| Script | Image on the site | Default size |
| --- | --- | --- |
| `lowpoly.py` | Low-Poly Valley | 1440 × 1800 |
| `props.py` | Treasure Props | 1440 × 1800 |
| `golem.py` | Stone Golem | 1440 × 1800 |
| `desk.py` | Late-Night Dev Desk (its laptop screen uses `assets/screenshots/battle-blaster/2.jpg`) | 1440 × 1800 |
| `drone.py` | Scout Drone: a hard-surface study. The hull is lofted from five chamfered sections, with boolean side intakes, angle-limited bevels and weighted normals; the coloured rim lights are light-linked to the drone so they don't wash the floor | 1440 × 1800 |
| `ruins.py` | Sunlit Ruins: sun through a broken roof and wall slits into a homogeneous scattering volume; rafters split the light into separate beams; a bounce light, light-linked to skip the dust, lifts the dark foreground | 1440 × 1800 |
| `cottage.py` | Toadstool Cottage: grass, flowers, small mushrooms and pebbles scattered by Geometry Nodes (Poisson distribution, density read from a mesh attribute that keeps the path and doorstep clear) | 1440 × 1800 |
| `obstacle.py` | Obstacle Assault key art: a sky course styled after typical builds of the course project, platforms moving like the project's MovingPlatform code | 1920 × 1080 |
| `shooter.py` | Shooter Sam key art: a sci-fi station corridor styled after typical builds of the course project | 1920 × 1080 |
| `wanderer.py` | Project Wanderer images. `MODE=hero`: the world at 07:00 sunrise; `MODE=chest`: the open chest; `MODE=seed SEED=n`: one seed's world as a diorama. Trees, rocks, iron veins and bushes are placed by `pw_gen.py`, which re-runs the project's `WorldGenerator.cs` with Unity's `Random` (Xorshift128); the sun angle follows its `DayNightController` | 1920 × 1080 (seeds 1000 × 1000) |

Shared code:

- `art_common.py`: scene setup, a small shader-node builder, mesh helpers, rendering and the film finish (grain and chromatic aberration).
- `mats.py`: procedural wood, iron, gold, glass, liquid and cork materials, with edge wear, dirt and rust masks.
- `pw_ui.py`: draws Project Wanderer's inventory, chest and hotbar UI over the chest render, using the sizes and colours from the project's UI prefabs.
- `pw_seeds.py`: puts three seed renders side by side with their object counts.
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

The key art was rendered at `1920 1080 128`. The Project Wanderer images:

```bash
MODE=hero venv/bin/python wanderer.py 1920 1080 128
```

```bash
MODE=chest venv/bin/python wanderer.py 1920 1080 128 && venv/bin/python pw_ui.py out/wanderer_chest.png out/wanderer_chest_ui.jpg
```

```bash
for s in 12345 2024 777; do MODE=seed SEED=$s venv/bin/python wanderer.py 1000 1000 64; done; venv/bin/python pw_seeds.py out/wanderer_seeds.jpg 12345 2024 777
```

Each run writes `out/<name>.png` (the finished image) and `out/<name>_raw.exr` (the raw render with a depth pass). The `out/` folder is not committed.

Renders use the CPU. On a 4-core machine a final render takes about 4–10 minutes.
