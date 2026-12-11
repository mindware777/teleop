# Blender scenes — Mindware teleop idea journal

Photorealistic (Cycles) renders for each idea on the site. Every scene is a
Python script using Blender's `bpy` API, so a render is reproducible and
editable.

## Scenes

- `foundry.py` — melting-furnace slag-removal robot (foundry idea)
- `kr1.py` — KR1 mine-detection UGV in a DMZ field (DMZ idea)
- `nuclear.py` — manipulator robot in a radiation hall + shielded control
  booth (nuclear idea)
- `common.py` — shared helpers: PBR/procedural materials, lights, camera,
  render setup

## How to render a still

```bash
blender -b --python foundry.py
```

Blender 4.2.3 LTS was used (portable tarball; the `apt` package was not
installed on the build machine). Any Blender 4.2+ should work. One note:
Blender 4.2 removed `render.tile_x/y`; tiles are set via
`cycles.tile_size` (already handled in `common.py`).

Stills render at 1280x720, 96 samples, Cycles + OpenImageDenoise, and are
written to `../renders/<scene>.png` (relative to this folder's parent,
i.e. the site root's `renders/` directory).

## Animation (orbit clip)

Each scene script also supports an animation mode that renders a frame
sequence, then assembles it with ffmpeg:

```bash
blender -b --python foundry.py -- --anim
ffmpeg -framerate 24 -i /tmp/frames_foundry/frame_%04d.png -c:v libx264 -pix_fmt yuv420p foundry.mp4
```

Note: on a CPU-only machine without a real GPU this is very slow
(Eevee on software GL ran at ~1 min/frame in testing). Render clips on a
machine with a real GPU, or keep them short and low-resolution.

## Outputs on the site

Rendered PNGs live in the site's `renders/` folder and are referenced from
`ideas.json` (`render` field per idea). The site deploys them automatically
via the GitHub Actions workflow on every push.
