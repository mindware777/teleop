"""Foundry scene: Hyundai-style 6-axis robot scooping slag between two
melting furnaces. Run: blender -b --python foundry.py [-- --anim]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

random.seed(11)

scene = C.new_scene()
C.set_world(color=(0.03, 0.02, 0.015), strength=1.0)

# ---------------------------------------------------------------- materials
concrete = C.pbr("Concrete", (0.14, 0.14, 0.14), metallic=0.0, roughness=0.95,
                 noise=0.45, noise_scale=3.0, bump=0.35)
wall_mat = C.pbr("WallDark", (0.09, 0.085, 0.08), metallic=0.1, roughness=0.9,
                 noise=0.3, noise_scale=6.0)
steel = C.pbr("FurnaceSteel", (0.16, 0.15, 0.14), metallic=0.85, roughness=0.45,
              noise=0.35, noise_scale=4.0, bump=0.15)
steel_rust = C.pbr("FurnaceRust", (0.28, 0.16, 0.09), metallic=0.55, roughness=0.7,
                   noise=0.5, noise_scale=3.0, bump=0.3)
molten = C.pbr("Molten", (0.35, 0.08, 0.01), metallic=0.0, roughness=0.25,
               emission=(1.0, 0.28, 0.02), emission_strength=9.0)
robot_blue = C.pbr("HyundaiBlue", (0.10, 0.24, 0.44), metallic=0.45,
                   roughness=0.32, noise=0.12, noise_scale=8.0)
robot_dark = C.pbr("RobotDark", (0.12, 0.13, 0.16), metallic=0.7, roughness=0.4)
slag_mat = C.pbr("Slag", (0.30, 0.30, 0.30), metallic=0.25, roughness=0.9,
                 noise=0.4, noise_scale=8.0)
pipe_mat = C.pbr("Pipe", (0.20, 0.18, 0.15), metallic=0.8, roughness=0.5,
                 noise=0.3, noise_scale=5.0)
hazard = C.pbr("HazardYellow", (0.75, 0.55, 0.05), metallic=0.2, roughness=0.6)

# ---------------------------------------------------------------- room
C.plane("Floor", (0, 0, 0), 34, concrete)
C.box("BackWall", (0, -9, 3.5), (34, 0.4, 7), wall_mat)
C.box("LeftWall", (-11, 0, 3.5), (0.4, 18, 7), wall_mat)
C.box("RightWall", (11, 0, 3.5), (0.4, 18, 7), wall_mat)
# steel columns
for x in (-8, -4, 0, 4, 8):
    C.box("Column", (x, -8.6, 3.0), (0.6, 0.6, 6.0), steel_rust)
# overhead pipes along the back wall
for z, r in ((5.6, 0.22), (5.1, 0.16)):
    C.cyl("Pipe", (0, -8.4, z), r, 30, pipe_mat, rot=(0, math.pi / 2, 0))
# floor hazard border around the robot cell
C.box("HazardLine", (0, 4.6, 0.02), (9.0, 0.25, 0.04), hazard)
C.box("HazardLine2", (-4.5, 0.5, 0.02), (0.25, 8.4, 0.04), hazard)
C.box("HazardLine3", (4.5, 0.5, 0.02), (0.25, 8.4, 0.04), hazard)

# ---------------------------------------------------------------- furnaces
def furnace(name, x, y):
    g = []
    body = C.cyl(name + "_Body", (x, y, 1.45), 1.45, 2.9, steel, bevel_w=0.04)
    g.append(body)
    # rust band near the base
    band = C.cyl(name + "_Band", (x, y, 0.55), 1.48, 0.9, steel_rust)
    g.append(band)
    # rim
    rim = C.torus(name + "_Rim", (x, y, 2.92), 1.32, 0.12, steel_rust)
    g.append(rim)
    # glowing molten top, slightly domed
    melt = C.cyl(name + "_Molten", (x, y, 2.86), 1.15, 0.12, molten)
    g.append(melt)
    # exhaust hood above
    hood = C.cone(name + "_Hood", (x, y, 4.6), 1.9, 1.6, steel_rust)
    g.append(hood)
    C.cyl(name + "_Stack", (x, y, 5.9), 0.55, 1.4, steel_rust)
    # control box at the side
    C.box(name + "_Panel", (x + 1.7, y + 0.6, 0.9), (0.5, 0.35, 1.8), robot_dark,
          bevel_w=0.03)
    return g

furnace("FurnaceA", -3.4, -2.0)
furnace("FurnaceB", 3.4, -2.0)

# ---------------------------------------------------------------- robot arm (Hyundai style, blue-grey)
# base + turret at (0, 1.6), reaching toward furnace A
C.cyl("RobotBase", (0, 1.6, 0.25), 0.62, 0.5, robot_dark, bevel_w=0.03)
C.cyl("RobotTurret", (0, 1.6, 0.75), 0.45, 0.55, robot_blue, bevel_w=0.04)
# shoulder joint
C.cyl("Shoulder", (0, 1.6, 1.25), 0.34, 0.5, robot_dark, rot=(math.pi / 2, 0, 0))
# upper arm: angled up toward furnace A
upper = C.box("UpperArm", (-0.85, 0.6, 1.9), (0.42, 0.42, 1.7), robot_blue,
              rot=(0.5, 0, -0.55), bevel_w=0.05)
# elbow joint
C.cyl("Elbow", (-1.55, -0.35, 2.55), 0.28, 0.45, robot_dark,
      rot=(math.pi / 2, 0, 0))
# forearm reaching down toward the furnace mouth
fore = C.box("Forearm", (-2.35, -1.25, 2.5), (0.34, 0.34, 1.5), robot_blue,
             rot=(-0.35, 0, -0.5), bevel_w=0.05)
# wrist + slag scoop dipping into furnace A
C.cyl("Wrist", (-2.95, -1.85, 2.35), 0.2, 0.35, robot_dark, rot=(0, math.pi / 2, 0))
scoop = C.box("Scoop", (-3.15, -1.95, 2.7), (0.75, 0.5, 0.1), steel,
              rot=(0, 0.35, 0.15), bevel_w=0.02)
# glowing slag clinging to the scoop
C.sphere("ScoopGlow", (-3.15, -1.95, 2.78), 0.16, molten, segments=16)

# ---------------------------------------------------------------- slag pile
for i in range(18):
    px = 2.1 + random.uniform(-0.7, 0.7)
    py = 3.1 + random.uniform(-0.5, 0.5)
    pz = 0.10 + random.uniform(0, 0.22)
    C.sphere("Slag%02d" % i, (px, py, pz), random.uniform(0.09, 0.24), slag_mat,
             segments=12)

# ---------------------------------------------------------------- lighting
C.point_light("FurnaceLightA", (-3.4, -2.0, 3.6), color=(1.0, 0.35, 0.08),
              power=500.0, radius=0.5)
C.point_light("FurnaceLightB", (3.4, -2.0, 3.6), color=(1.0, 0.35, 0.08),
              power=500.0, radius=0.5)
C.area_light("KeyLight", (2.5, 5.5, 6.5), rot=(0.5, 0.35, 0.0), size=5.0,
             power=700.0, color=(0.85, 0.9, 1.0))
C.area_light("FillLight", (-5.0, 4.0, 4.0), rot=(0.7, -0.6, 0.0), size=4.0,
             power=250.0, color=(1.0, 0.85, 0.7))
C.point_light("RobotLight", (0, 1.6, 4.0), color=(1.0, 0.6, 0.3), power=120.0)

# ---------------------------------------------------------------- camera
C.set_camera(loc=(5.6, 6.4, 3.4), target=(-0.6, -0.6, 1.6), lens=50.0,
             fstop=2.8, focus_loc=(-0.9, 0.4, 1.9))

C.finish("foundry", samples=96)
