"""KR1 scene: Hanwha KR1 UGV with a mine-detection panel on a DMZ dirt track.
Run: blender -b --python kr1.py [-- --anim]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

random.seed(23)

scene = C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=1.0, rotation=0.0)

# ---------------------------------------------------------------- materials
dirt = C.tex_pbr("Dirt", "dry_ground_01", repeat=14, normal_strength=0.9)
track = C.tex_pbr("Track", "dry_ground_01", repeat=6,
                  tint=(0.72, 0.62, 0.5), normal_strength=0.7)
olive = C.tex_pbr("OliveDrab", "green_metal_rust", repeat=2, metallic=0.3,
                  normal_strength=0.7)
olive_dark = C.tex_pbr("OliveDark", "green_metal_rust", repeat=2, metallic=0.3,
                       tint=(0.55, 0.55, 0.5), normal_strength=0.6)
rubber = C.pbr("Rubber", (0.07, 0.07, 0.07), metallic=0.0, roughness=0.95,
               noise=0.3, noise_scale=10.0)
steel_grey = C.pbr("SteelGrey", (0.35, 0.36, 0.38), metallic=0.8, roughness=0.4,
                   noise=0.2, noise_scale=6.0)
panel_mat = C.pbr("DetectPanel", (0.18, 0.20, 0.22), metallic=0.6, roughness=0.45)
mine_mat = C.pbr("MineBody", (0.12, 0.12, 0.11), metallic=0.4, roughness=0.7)
red_mark = C.pbr("RedMark", (0.65, 0.08, 0.05), metallic=0.1, roughness=0.6,
                 emission=(0.5, 0.03, 0.02), emission_strength=0.6)
green_mark = C.pbr("GreenMark", (0.08, 0.55, 0.18), metallic=0.1, roughness=0.6,
                   emission=(0.05, 0.4, 0.1), emission_strength=0.8)
grass_dry = C.tex_pbr("GrassDry", "withered_grass", repeat=1,
                      normal_strength=0.5)
grass_green = C.pbr("GrassGreen", (0.22, 0.30, 0.12), metallic=0.0, roughness=1.0,
                    noise=0.5, noise_scale=8.0)
tree_mat = C.pbr("Treeline", (0.13, 0.19, 0.10), metallic=0.0, roughness=1.0,
                 noise=0.4, noise_scale=3.0)
hill_mat = C.pbr("Hills", (0.20, 0.24, 0.16), metallic=0.0, roughness=1.0,
                 noise=0.3, noise_scale=2.0)
lens_mat = C.pbr("Lens", (0.02, 0.03, 0.05), metallic=0.4, roughness=0.15)

# ---------------------------------------------------------------- ground
C.plane("Ground", (0, 0, 0), 60, dirt)
# dirt track running along X
C.box("Track", (0, 0, 0.03), (26, 2.4, 0.06), track)
# wheel ruts
C.box("RutL", (0, 0.75, 0.05), (26, 0.35, 0.03), dirt)
C.box("RutR", (0, -0.75, 0.05), (26, 0.35, 0.03), dirt)

# ---------------------------------------------------------------- grass tufts (dry, sparse)
for i in range(260):
    x = random.uniform(-13, 13)
    y = random.uniform(-9, 9)
    if abs(y) < 1.5 and abs(x) < 13:
        continue  # keep the track clear
    h = random.uniform(0.25, 0.55)
    mat = grass_dry if random.random() < 0.6 else grass_green
    C.cone("Grass%03d" % i, (x, y, h / 2), random.uniform(0.05, 0.11), h, mat,
           rot=(random.uniform(-0.25, 0.25), random.uniform(-0.25, 0.25), 0),
           vertices=6)

# ---------------------------------------------------------------- background: treeline + hills
for i in range(18):
    x = -20 + i * 2.3 + random.uniform(-0.8, 0.8)
    y = -15 - random.uniform(0, 3)
    r = random.uniform(1.6, 3.2)
    tree = C.sphere("Tree%02d" % i, (x, y, r * 0.7), r, tree_mat, segments=12)
    tree.scale = (1.0, 1.0, 0.75)
for i, (x, y, r) in enumerate([(-16, -24, 12), (0, -27, 15), (16, -23, 11)]):
    hill = C.sphere("Hill%d" % i, (x, y, -1.0), r, hill_mat, segments=16)
    hill.scale = (1.6, 1.0, 0.45)

# ---------------------------------------------------------------- mines + markers
mines = [(-4.5, 1.8), (-2.2, -1.6), (0.8, 1.9), (2.6, -1.4), (4.6, 1.6), (6.2, -1.8)]
for i, (x, y) in enumerate(mines):
    detected = (i == 3)
    C.sphere("Mine%02d" % i, (x, y, 0.06), 0.17, mine_mat, segments=16)
    ring_mat = green_mark if detected else red_mark
    C.torus("Ring%02d" % i, (x, y, 0.05), 0.38, 0.045, ring_mat,
            rot=(0, 0, 0))
    if detected:
        C.cyl("FlagPole", (x + 0.42, y, 0.45), 0.025, 0.85, steel_grey)
        C.box("Flag", (x + 0.42, y + 0.18, 0.78), (0.05, 0.42, 0.28), green_mark,
              bevel_w=0.01)

# ---------------------------------------------------------------- KR1 rover
rx, ry = 0.6, 0.1
C.box("RoverBody", (rx, ry, 0.62), (1.8, 1.05, 0.55), olive, bevel_w=0.06)
C.box("RoverDeck", (rx - 0.2, ry, 0.95), (1.1, 0.8, 0.14), olive_dark, bevel_w=0.03)
C.box("RoverSkid", (rx, ry, 0.28), (1.6, 0.9, 0.12), olive_dark, bevel_w=0.03)
# wheels
for wx, wy in [(-0.65, 0.58), (0.65, 0.58), (-0.65, -0.58), (0.65, -0.58)]:
    C.cyl("Wheel", (rx + wx, ry + wy, 0.34), 0.34, 0.22, rubber,
          rot=(math.pi / 2, 0, 0), bevel_w=0.03)
    C.cyl("Hub", (rx + wx, ry + wy, 0.34), 0.16, 0.24, steel_grey,
          rot=(math.pi / 2, 0, 0))
# sensor mast + camera head
C.cyl("Mast", (rx - 0.55, ry + 0.3, 1.35), 0.05, 0.8, olive_dark)
C.box("CamHead", (rx - 0.55, ry + 0.3, 1.8), (0.34, 0.22, 0.2), olive_dark,
      bevel_w=0.02)
C.cyl("Lens", (rx - 0.36, ry + 0.3, 1.8), 0.07, 0.1, lens_mat,
      rot=(0, math.pi / 2, 0))
# antenna
C.cyl("Antenna", (rx + 0.6, ry - 0.35, 1.35), 0.02, 0.9, steel_grey)
# manipulator arm holding the detection panel low in front
C.cyl("ArmBase", (rx + 0.75, ry, 1.0), 0.16, 0.3, olive_dark)
arm1 = C.box("ArmSeg1", (rx + 1.15, ry, 1.25), (0.16, 0.16, 0.85), olive,
             rot=(0, -0.5, 0), bevel_w=0.03)
C.cyl("ArmJoint", (rx + 1.45, ry, 1.55), 0.12, 0.22, olive_dark,
      rot=(math.pi / 2, 0, 0))
arm2 = C.box("ArmSeg2", (rx + 1.75, ry, 1.15), (0.13, 0.13, 0.9), olive,
             rot=(0, 0.9, 0), bevel_w=0.03)
# flat mine-detection panel, close to the ground
panel = C.box("DetectPanel", (rx + 2.05, ry, 0.32), (1.15, 0.68, 0.06),
              panel_mat, rot=(0, 0, 0.12), bevel_w=0.02)
C.box("PanelStripe", (rx + 2.05, ry, 0.36), (1.0, 0.1, 0.02), green_mark)

# ---------------------------------------------------------------- lighting
# Overcast HDRI is the main light now; keep a soft sun for shadows and a
# weak sky fill only.
C.sun_light("Sun", rot=(math.radians(58), 0, math.radians(140)),
            energy=2.2, color=(1.0, 0.96, 0.88), angle=6.0)
C.area_light("SkyFill", (0, 0, 9), rot=(0, 0, 0), size=12.0, power=150.0,
             color=(0.85, 0.9, 1.0))

# ---------------------------------------------------------------- camera
C.set_camera(loc=(5.4, -4.6, 2.1), target=(0.8, 0.2, 0.8), lens=50.0,
             fstop=4.0, focus_loc=(0.6, 0.1, 0.7))

C.finish("kr1", samples=96)
