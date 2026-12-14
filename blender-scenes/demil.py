"""Demilitarization scene: fixed pedestal robot arm inside a blast cell
loads an obsolete artillery shell into a lathe that cuts it open, while
the operator teleoperates / monitors from behind a thick blast wall.
Run: blender -b --python demil.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(14)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.5, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=8.0,
                      tint=(0.55, 0.56, 0.58), rough_scale=0.6)
wall_mat = C.pbr("WallConcrete", (0.52, 0.52, 0.50), roughness=0.92,
                 bump=0.25, noise_scale=3.0)
blast_mat = C.pbr("BlastConcrete", (0.42, 0.41, 0.39), roughness=0.95,
                  bump=0.3, noise_scale=2.5)
rust_mat = C.tex_pbr("RustMetal", "rusty_metal", repeat=2.0, metallic=0.4)
arm_yellow = C.pbr("ArmYellow", (0.85, 0.55, 0.05), metallic=0.2, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.10, 0.10, 0.11), metallic=0.55, roughness=0.5)
steel = C.pbr("Steel", (0.45, 0.47, 0.50), metallic=0.8, roughness=0.35)
lathe_blue = C.pbr("LatheBlue", (0.08, 0.28, 0.45), metallic=0.3, roughness=0.45)
olive = C.pbr("ShellOlive", (0.28, 0.32, 0.18), metallic=0.35, roughness=0.5)
shell_yellow = C.pbr("ShellBand", (0.85, 0.65, 0.08), roughness=0.55)
red_mat = C.pbr("WarnRed", (0.72, 0.08, 0.06), roughness=0.6)
yellow_mat = C.pbr("WarnYellow", (0.88, 0.68, 0.06), roughness=0.6)
wood = C.pbr("CrateWood", (0.48, 0.36, 0.22), roughness=0.85)
glass = C.pbr("BlastGlass", (0.35, 0.55, 0.62), metallic=0.1, roughness=0.12)
screen = C.pbr("Screen", (0.1, 0.5, 0.7), emission=(0.15, 0.55, 0.8),
               emission_strength=2.5)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.15, 0.05),
               emission_strength=5.0)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.10), roughness=0.8)
navy = C.pbr("Navy", (0.05, 0.07, 0.14), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
helmet_mat = C.pbr("Helmet", (0.90, 0.85, 0.80), roughness=0.35)
white = C.pbr("White", (0.9, 0.9, 0.9), roughness=0.6)
spark = C.pbr("CutGlow", (1.0, 0.6, 0.15), emission=(1.0, 0.5, 0.1),
              emission_strength=4.0)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def joint(name, loc, radius, mat=arm_dark):
    return C.sphere(name, loc, radius, mat, segments=18)


# ---------------------------------------------------------------- hall (cutaway: no front wall)
C.box("Floor", (0, 0, -0.06), (17, 12, 0.12), floor_mat)
C.box("BackWall", (0, 5.2, 2.6), (17, 0.4, 5.2), wall_mat)
C.box("LeftWall", (-8.2, 0, 2.6), (0.4, 12, 5.2), wall_mat)
C.box("RightWall", (8.2, 0, 2.6), (0.4, 12, 5.2), wall_mat)
# roof beams + hanging lamps
for bx in (-6, 6):
    C.box("RoofBeam", (bx, 0, 5.15), (0.22, 12, 0.24), arm_dark)
for lx, ly in ((-5, 1.5), (0.5, 1.5), (5.5, 1.5), (2.5, -2.5)):
    C.cyl("LampRod", (lx, ly, 4.75), 0.025, 0.5, arm_dark, vertices=8)
    C.cone("LampShade", (lx, ly, 4.45), 0.32, 0.3, steel, vertices=18)
    C.sphere("LampBulb", (lx, ly, 4.32), 0.09,
             C.pbr("Bulb", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                   emission_strength=3.0), segments=10)
# wall details: pipes, vents, warning sign plates
seg("Pipe", (-8, 4.9, 4.2), (8, 4.9, 4.2), 0.09, rust_mat)
seg("Pipe2", (-8, 4.9, 3.9), (8, 4.9, 3.9), 0.06, steel)
for vx in (-5.5, 5.5):
    C.box("Vent", (vx, 4.95, 3.4), (1.4, 0.12, 0.8), arm_dark)
    for i in range(4):
        C.box("VentSlat", (vx, 4.88, 3.18 + i * 0.16), (1.3, 0.04, 0.07), steel)
C.box("SignRed", (4.6, 4.95, 2.9), (1.7, 0.06, 0.55), red_mat)
C.box("SignWhite", (4.6, 4.91, 2.9), (1.5, 0.04, 0.16), white)

# ---------------------------------------------------------------- blast wall with window
# separates operator room (x < -1.6) from the cell (x > -1.6); window y in [-0.6, 2.2], z in [1.5, 2.9]
BW = -1.6
C.box("BlastWallA", (BW, -3.3, 2.4), (0.55, 5.4, 4.8), blast_mat)   # front segment
C.box("BlastWallB", (BW, 3.7, 2.4), (0.55, 3.0, 4.8), blast_mat)    # back segment
C.box("BlastWallC", (BW, 0.8, 0.75), (0.55, 2.8, 1.5), blast_mat)   # below window
C.box("BlastWallD", (BW, 0.8, 3.85), (0.55, 2.8, 1.9), blast_mat)   # above window
C.box("BlastWindow", (BW, 0.8, 2.2), (0.14, 2.7, 1.32), glass)
C.box("WindowFrameT", (BW, 0.8, 2.9), (0.62, 2.9, 0.14), arm_dark)
C.box("WindowFrameB", (BW, 0.8, 1.5), (0.62, 2.9, 0.14), arm_dark)
# hazard stripes along blast wall base (cell side)
for i in range(10):
    C.box("HazardStripe", (BW + 0.33, -5.4 + i * 1.15, 0.16), (0.05, 0.58, 0.32),
          yellow_mat if i % 2 == 0 else arm_dark, rot=(0, 0, 0.5))
# red beacons on blast wall + cell corners
for bx, by in ((BW + 0.45, -1.2), (BW + 0.45, 2.8), (7.7, 4.6)):
    C.cyl("BeaconBase", (bx, by, 3.55), 0.09, 0.1, arm_dark, vertices=12)
    C.sphere("Beacon", (bx, by, 3.72), 0.11, beacon, segments=12)

# floor markings: red exclusion zone in cell, yellow walkway in operator room
for i in range(12):
    C.box("FloorStripe", (-0.9 + i * 0.78, -3.9, 0.015), (0.4, 0.16, 0.03),
          red_mat if i % 2 == 0 else white, rot=(0, 0, 0.6))
C.box("Walkway", (-5.2, -3.6, 0.012), (5.4, 0.14, 0.025), yellow_mat)

# ---------------------------------------------------------------- shells
def shell(name, loc, rot=(0, 0, 0), scale=1.0):
    """Artillery shell: cylindrical body + ogive nose + yellow band + base."""
    grp = []
    body = C.cyl(name + "Body", loc, 0.16 * scale, 0.72 * scale, olive,
                 rot=rot, vertices=20)
    grp.append(body)
    # nose / band / base placed along local +Z before rotation: build via
    # offset along the rotated Z axis
    from mathutils import Euler
    zaxis = Vector((0, 0, 1))
    zaxis.rotate(Euler(rot))
    base = Vector(loc)
    nose_c = base + zaxis * 0.52 * scale
    nose = C.cone(name + "Nose", tuple(nose_c), 0.16 * scale, 0.34 * scale,
                  olive, rot=rot, vertices=20)
    band_c = base + zaxis * 0.30 * scale
    band = C.cyl(name + "Band", tuple(band_c), 0.165 * scale, 0.10 * scale,
                 shell_yellow, rot=rot, vertices=20)
    base_c = base - zaxis * 0.38 * scale
    rim = C.cyl(name + "Base", tuple(base_c), 0.17 * scale, 0.07 * scale,
                steel, rot=rot, vertices=20)
    fuze_c = base + zaxis * 0.72 * scale
    fuze = C.cyl(name + "Fuze", tuple(fuze_c), 0.05 * scale, 0.09 * scale,
                 steel, rot=rot, vertices=12)
    return grp


# crate of obsolete shells waiting (cell, front-left)
C.box("Crate", (0.6, -2.2, 0.42), (1.9, 1.3, 0.84), wood, bevel_w=0.03)
for i in range(4):
    C.box("CrateSlat", (0.6, -2.87, 0.18 + i * 0.22), (1.94, 0.04, 0.13), wood)
for i, sx in enumerate((-0.55, 0.0, 0.55)):
    shell("CrateShell%d" % i, (0.6 + sx, -2.35, 1.05), rot=(0.18, 0, 0))
    shell("CrateShellB%d" % i, (0.6 + sx, -2.0, 1.05), rot=(-0.15, 0, 0))
# pallet with shells lying down (back of cell)
C.box("Pallet", (6.3, 3.6, 0.12), (2.2, 1.5, 0.16), wood)
for i in range(3):
    shell("PalletShell%d" % i, (6.3, 3.15 + i * 0.45, 0.42),
          rot=(0, math.pi / 2, 0))
# cut-open halves bin (separated components)
C.box("PartsBin", (6.6, -2.4, 0.4), (1.7, 1.2, 0.8), lathe_blue, bevel_w=0.03)
for i in range(3):
    shell("CutShell%d" % i, (6.15 + i * 0.45, -2.4, 0.95),
          rot=(0.5, 0.3 * i, 0), scale=0.85)

# ---------------------------------------------------------------- lathe (CNC) the arm loads
LX, LY = 4.6, 1.1
C.box("LatheBase", (LX, LY, 0.55), (2.6, 1.25, 1.1), lathe_blue, bevel_w=0.05)
C.box("LatheBed", (LX, LY, 1.18), (2.4, 0.8, 0.18), steel)
C.box("LatheHead", (LX - 0.95, LY, 1.62), (0.65, 0.95, 0.95), lathe_blue, bevel_w=0.05)
C.cyl("LatheChuck", (LX - 0.55, LY, 1.62), 0.30, 0.28, arm_dark,
      rot=(0, math.pi / 2, 0), vertices=24)
C.box("LatheTail", (LX + 0.95, LY, 1.55), (0.5, 0.7, 0.8), lathe_blue, bevel_w=0.04)
C.cyl("LatheSpindle", (LX + 0.62, LY, 1.62), 0.09, 0.35, steel,
      rot=(0, math.pi / 2, 0), vertices=14)
# shell clamped horizontally in the lathe, cut glow at the tool point
shell("LatheShell", (LX + 0.05, LY, 1.62), rot=(0, math.pi / 2, 0))
C.box("ToolPost", (LX + 0.05, LY - 0.62, 1.35), (0.4, 0.35, 0.55), arm_dark)
seg("CutTool", (LX + 0.05, LY - 0.45, 1.55), (LX + 0.05, LY - 0.18, 1.62),
    0.035, steel, vertices=8)
C.sphere("CutGlow", (LX + 0.05, LY - 0.16, 1.64), 0.07, spark, segments=10)
# lathe control panel with screen
C.box("LathePanel", (LX - 1.15, LY - 0.85, 1.35), (0.55, 0.14, 0.75), arm_dark,
      rot=(-0.2, 0, 0.3), bevel_w=0.03)
C.box("LatheScreen", (LX - 1.13, LY - 0.93, 1.42), (0.44, 0.04, 0.5), screen,
      rot=(-0.2, 0, 0.3))
seg("PanelArm", (LX - 0.9, LY - 0.5, 0.9), (LX - 1.15, LY - 0.8, 1.1),
    0.04, steel, vertices=8)

# ---------------------------------------------------------------- fixed pedestal robot arm
PX, PY = 1.7, 1.15
C.cyl("Pedestal", (PX, PY, 0.55), 0.52, 1.1, arm_dark, vertices=24)
C.cyl("PedestalRing", (PX, PY, 1.12), 0.58, 0.12, arm_yellow, vertices=24)
for i in range(8):  # anchor bolts
    a = i * math.pi / 4
    C.cyl("Bolt", (PX + 0.62 * math.cos(a), PY + 0.62 * math.sin(a), 0.07),
          0.05, 0.14, steel, vertices=8)
shoulder = (PX, PY, 1.95)
elbow = (2.75, 0.85, 3.05)
wrist = (3.75, 1.05, 2.25)
grip_pt = (4.15, 1.1, 1.95)
C.box("ArmTurret", (PX, PY, 1.55), (0.78, 0.78, 0.8), arm_yellow, bevel_w=0.10)
seg("UpperArm", shoulder, elbow, 0.24, arm_yellow, vertices=18)
seg("Forearm", elbow, wrist, 0.19, arm_yellow, vertices=18)
joint("Shoulder", shoulder, 0.34)
joint("Elbow", elbow, 0.28)
joint("Wrist", wrist, 0.21)
# black cable loom along the arm
seg("ArmCable1", (shoulder[0] - 0.1, shoulder[1] - 0.28, shoulder[2]),
    (elbow[0] - 0.05, elbow[1] - 0.26, elbow[2]), 0.055, arm_dark, vertices=8)
seg("ArmCable2", (elbow[0] - 0.05, elbow[1] - 0.26, elbow[2]),
    (wrist[0], wrist[1] - 0.22, wrist[2]), 0.05, arm_dark, vertices=8)
# gripper holding the next shell, angled toward the lathe chuck
seg("ToolNeck", wrist, grip_pt, 0.09, arm_dark, vertices=12)
shell("HeldShell", (4.45, 1.1, 1.78), rot=(0, math.pi / 2 - 0.35, 0))
for s in (-1, 1):
    seg("GripperFinger", grip_pt, (4.42, 1.1 + 0.20 * s, 1.86), 0.045, steel,
        vertices=8)
    seg("GripperTip", (4.42, 1.1 + 0.20 * s, 1.86), (4.55, 1.1 + 0.17 * s, 1.70),
        0.04, steel, vertices=8)
# CCTV cameras watching the cell (operator's eyes)
for cx, cy, cz, tx, ty in ((7.8, -4.4, 4.3, 3.5, 1.0), (-1.1, 4.7, 4.3, 3.0, 0.5),
                           (7.8, 4.7, 4.3, 2.0, 0.0)):
    C.box("CCTV", (cx, cy, cz), (0.34, 0.18, 0.18), white, bevel_w=0.03)
    d = Vector((tx - cx, ty - cy, 1.4 - cz)).normalized()
    lens = Vector((cx, cy, cz)) + d * 0.2
    seg("CCTVLens", (cx, cy, cz), tuple(lens), 0.055, arm_dark, vertices=10)
    C.sphere("CCTVLight", (cx, cy - 0.12, cz + 0.08), 0.03, beacon, segments=8)

# conveyor stub feeding the cell through the back wall
C.box("Conveyor", (0.2, 4.35, 0.75), (2.6, 0.9, 0.18), arm_dark)
for i in range(6):
    C.cyl("Roller", (-0.9 + i * 0.44, 4.35, 0.87), 0.07, 0.8, steel,
          rot=(math.pi / 2, 0, 0), vertices=12)
shell("ConvShell", (0.7, 4.35, 1.12), rot=(0, math.pi / 2, 0))

# ---------------------------------------------------------------- operator room
# control desk with three monitors showing the cell cameras
C.box("Desk", (-4.6, 0.8, 0.78), (1.1, 3.0, 0.09), arm_dark)
for dx, dy in ((-0.45, -1.35), (0.45, -1.35), (-0.45, 1.35), (0.45, 1.35)):
    C.cyl("DeskLeg", (-4.6 + dx, 0.8 + dy, 0.38), 0.04, 0.76, steel, vertices=8)
for i, my in enumerate((-0.15, 0.8, 1.75)):
    C.box("Monitor", (-4.95, my, 1.55), (0.07, 0.92, 0.58), arm_dark, bevel_w=0.02)
    C.box("MonitorScreen", (-4.90, my, 1.55), (0.03, 0.82, 0.48), screen)
    seg("MonitorArm", (-4.95, my, 1.25), (-4.8, my, 0.85), 0.035, steel, vertices=8)
C.box("Keyboard", (-4.35, 0.8, 0.86), (0.42, 1.1, 0.05), arm_dark)
# big red E-STOP mushroom on the desk
C.cyl("EStopBase", (-4.3, 1.85, 0.88), 0.11, 0.07, yellow_mat, vertices=16)
C.cyl("EStop", (-4.3, 1.85, 0.97), 0.085, 0.09, red_mat, vertices=16)
# joystick / master controller
C.box("JoystickBase", (-4.3, -0.25, 0.88), (0.3, 0.3, 0.1), arm_dark)
seg("Joystick", (-4.3, -0.25, 0.93), (-4.22, -0.25, 1.22), 0.035, arm_dark,
    vertices=8)
C.sphere("JoystickTop", (-4.22, -0.25, 1.25), 0.06, red_mat, segments=10)
# office chair
C.box("ChairSeat", (-5.6, 0.8, 0.62), (0.62, 0.62, 0.1), navy, bevel_w=0.04)
C.box("ChairBack", (-5.95, 0.8, 1.15), (0.1, 0.6, 0.85), navy, bevel_w=0.04)
C.cyl("ChairPost", (-5.6, 0.8, 0.3), 0.05, 0.55, steel, vertices=10)
for i in range(5):
    a = i * 2 * math.pi / 5
    seg("ChairLeg", (-5.6, 0.8, 0.08),
        (-5.6 + 0.34 * math.cos(a), 0.8 + 0.34 * math.sin(a), 0.05),
        0.03, steel, vertices=8)


def worker(x, y, xr=False):
    for sx in (-0.14, 0.14):
        C.cyl("Leg", (x, y + sx, 0.45), 0.11, 0.9, navy, vertices=12)
        C.box("Boot", (x + 0.06, y + sx, 0.06), (0.32, 0.16, 0.12), arm_dark)
    C.box("Torso", (x, y, 1.28), (0.3, 0.52, 0.72), hivis, bevel_w=0.07)
    C.box("Stripe", (x, y, 1.12), (0.32, 0.54, 0.09), white)
    C.sphere("Head", (x, y, 1.86), 0.16, skin)
    helm = C.sphere("Helmet", (x, y, 1.97), 0.2, helmet_mat)
    helm.scale = (1.05, 1.0, 0.72)
    C.cyl("HelmetBrim", (x, y, 1.92), 0.27, 0.04, helmet_mat, vertices=20)
    if xr:
        C.box("XRHeadset", (x + 0.13, y, 1.87), (0.16, 0.34, 0.17),
              arm_dark, bevel_w=0.04)
        C.box("XRGlow", (x + 0.215, y, 1.87), (0.02, 0.26, 0.06), screen)
        for sy, hz in ((-0.42, 1.5), (0.42, 1.66)):
            seg("Arm", (x, y + sy * 0.72, 1.5), (x + 0.34, y + sy, hz),
                0.09, hivis, vertices=10)
            C.box("XRController", (x + 0.42, y + sy, hz + 0.05),
                  (0.2, 0.11, 0.09), arm_dark, rot=(0, -0.5, 0), bevel_w=0.03)
            C.sphere("CtrlGlow", (x + 0.50, y + sy, hz + 0.10), 0.035, screen)
    else:
        for sy in (-0.36, 0.36):
            C.cyl("Arm", (x, y + sy, 1.22), 0.09, 0.68, hivis,
                  rot=(math.radians(8 if sy < 0 else -8), 0, 0), vertices=12)


# operator behind the blast wall, XR headset, facing the cell (+x)
worker(-3.6, -1.6, xr=True)
worker(-5.8, 3.4, xr=False)
# fiber cable from desk through the blast wall to the arm controller cabinet
C.box("CtrlCabinet", (0.2, 3.1, 1.0), (0.9, 0.55, 2.0), steel, bevel_w=0.04)
C.box("CabinetScreen", (0.2, 2.80, 1.5), (0.55, 0.04, 0.4), screen)
for i in range(3):
    C.sphere("CabinetLight", (-0.05 + i * 0.25, 2.80, 1.05), 0.035,
             beacon if i == 0 else screen, segments=8)

# ---------------------------------------------------------------- lights/camera
C.point_light("CellLight", (3.5, 0.5, 4.4), color=(1.0, 0.96, 0.88),
              power=700, radius=0.5)
C.point_light("OperatorLight", (-5.0, 0.5, 4.2), color=(0.9, 0.94, 1.0),
              power=450, radius=0.5)
C.point_light("CutLight", (LX + 0.05, LY - 0.7, 1.9), color=(1.0, 0.6, 0.25),
              power=35, radius=0.2)
C.point_light("BeaconLight", (BW + 0.9, 0.8, 3.7), color=(1.0, 0.25, 0.12),
              power=140, radius=0.3)

C.set_camera((-0.6, -15.5, 8.2), (1.0, 0.7, 1.25), lens=36, fstop=6.0,
             focus_loc=(PX, PY, 2.0))

C.finish("demil", samples=96)
