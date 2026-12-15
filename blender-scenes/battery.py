"""Battery isolation-cell scene: a fixed pedestal robot arm opens a damaged /
end-of-life EV battery pack inside a fire-isolated cell (fume extraction,
thermal monitoring, suppression nozzles), sorting cylindrical cells into
A/B/C grading bins, while the operator teleoperates from outside the cell.
Run: blender -b --python battery.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(15)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.5, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=8.0,
                      tint=(0.55, 0.56, 0.58), rough_scale=0.6)
wall_mat = C.pbr("WallConcrete", (0.52, 0.52, 0.50), roughness=0.92,
                 bump=0.25, noise_scale=3.0)
cell_mat = C.pbr("CellSteel", (0.36, 0.38, 0.40), metallic=0.45, roughness=0.55)
arm_orange = C.pbr("ArmOrange", (0.88, 0.42, 0.06), metallic=0.2, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.10, 0.10, 0.11), metallic=0.55, roughness=0.5)
steel = C.pbr("Steel", (0.45, 0.47, 0.50), metallic=0.8, roughness=0.35)
pack_mat = C.pbr("PackCase", (0.16, 0.18, 0.22), metallic=0.5, roughness=0.45)
pack_lid = C.pbr("PackLid", (0.30, 0.34, 0.40), metallic=0.6, roughness=0.4)
cell_blue = C.pbr("CellBlue", (0.10, 0.32, 0.72), metallic=0.3, roughness=0.4)
cell_top = C.pbr("CellTop", (0.75, 0.77, 0.80), metallic=0.85, roughness=0.3)
copper = C.pbr("CopperBus", (0.72, 0.36, 0.14), metallic=0.85, roughness=0.35)
orange_cable = C.pbr("HVCable", (0.95, 0.45, 0.05), roughness=0.55)
red_mat = C.pbr("WarnRed", (0.72, 0.08, 0.06), roughness=0.6)
yellow_mat = C.pbr("WarnYellow", (0.88, 0.68, 0.06), roughness=0.6)
green_mat = C.pbr("GradeGreen", (0.12, 0.55, 0.25), roughness=0.6)
glass = C.pbr("CellGlass", (0.35, 0.55, 0.62), metallic=0.1, roughness=0.12)
screen = C.pbr("Screen", (0.1, 0.5, 0.7), emission=(0.15, 0.55, 0.8),
               emission_strength=2.5)
thermal = C.pbr("ThermalScreen", (0.8, 0.3, 0.05), emission=(0.9, 0.35, 0.08),
                emission_strength=2.2)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.15, 0.05),
               emission_strength=5.0)
hot = C.pbr("HotCell", (0.9, 0.25, 0.05), emission=(1.0, 0.3, 0.05),
            emission_strength=3.5)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.10), roughness=0.8)
navy = C.pbr("Navy", (0.05, 0.07, 0.14), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
helmet_mat = C.pbr("Helmet", (0.90, 0.85, 0.80), roughness=0.35)
white = C.pbr("White", (0.9, 0.9, 0.9), roughness=0.6)
wood = C.pbr("CrateWood", (0.48, 0.36, 0.22), roughness=0.85)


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
for bx in (-6, 6):
    C.box("RoofBeam", (bx, 0, 5.15), (0.22, 12, 0.24), arm_dark)
for lx, ly in ((-5, 1.5), (0.5, 1.5), (5.5, 1.5), (2.5, -2.5)):
    C.cyl("LampRod", (lx, ly, 4.75), 0.025, 0.5, arm_dark, vertices=8)
    C.cone("LampShade", (lx, ly, 4.45), 0.32, 0.3, steel, vertices=18)
    C.sphere("LampBulb", (lx, ly, 4.32), 0.09,
             C.pbr("Bulb", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                   emission_strength=3.0), segments=10)
seg("Pipe", (-8, 4.9, 4.2), (8, 4.9, 4.2), 0.09, steel)
for vx in (-5.5, 5.5):
    C.box("Vent", (vx, 4.95, 3.4), (1.4, 0.12, 0.8), arm_dark)
    for i in range(4):
        C.box("VentSlat", (vx, 4.88, 3.18 + i * 0.16), (1.3, 0.04, 0.07), steel)
C.box("SignRed", (4.6, 4.95, 2.9), (1.7, 0.06, 0.55), red_mat)
C.box("SignWhite", (4.6, 4.91, 2.9), (1.5, 0.04, 0.16), white)

# ---------------------------------------------------------------- isolation cell partition
# operator room x < -1.6, battery cell x > -1.6; fire-rated wall + big window
BW = -1.6
C.box("CellWallA", (BW, -3.3, 2.4), (0.45, 5.4, 4.8), cell_mat)
C.box("CellWallB", (BW, 3.7, 2.4), (0.45, 3.0, 4.8), cell_mat)
C.box("CellWallC", (BW, 0.8, 0.75), (0.45, 2.8, 1.5), cell_mat)
C.box("CellWallD", (BW, 0.8, 3.85), (0.45, 2.8, 1.9), cell_mat)
C.box("CellWindow", (BW, 0.8, 2.2), (0.12, 2.7, 1.32), glass)
C.box("WindowFrameT", (BW, 0.8, 2.9), (0.52, 2.9, 0.14), arm_dark)
C.box("WindowFrameB", (BW, 0.8, 1.5), (0.52, 2.9, 0.14), arm_dark)
for i in range(10):
    C.box("HazardStripe", (BW + 0.28, -5.4 + i * 1.15, 0.16), (0.05, 0.58, 0.32),
          yellow_mat if i % 2 == 0 else arm_dark, rot=(0, 0, 0.5))
for bx, by in ((BW + 0.4, -1.2), (BW + 0.4, 2.8), (7.7, 4.6)):
    C.cyl("BeaconBase", (bx, by, 3.55), 0.09, 0.1, arm_dark, vertices=12)
    C.sphere("Beacon", (bx, by, 3.72), 0.11, beacon, segments=12)
for i in range(12):
    C.box("FloorStripe", (-0.9 + i * 0.78, -3.9, 0.015), (0.4, 0.16, 0.03),
          red_mat if i % 2 == 0 else white, rot=(0, 0, 0.6))
C.box("Walkway", (-5.2, -3.6, 0.012), (5.4, 0.14, 0.025), yellow_mat)

# fume extraction hood + duct over the pack table, suppression nozzles
C.box("FumeHood", (3.9, 1.1, 4.15), (3.6, 2.2, 0.35), steel, bevel_w=0.04)
C.box("FumeHoodLip", (3.9, 1.1, 3.92), (3.8, 2.4, 0.12), arm_dark)
seg("Duct", (3.9, 1.6, 4.3), (3.9, 4.9, 4.55), 0.34, steel, vertices=18)
for nx in (2.6, 3.9, 5.2):
    C.cone("Nozzle", (nx, 0.35, 3.78), 0.11, 0.22, red_mat, rot=(math.pi, 0, 0),
           vertices=14)
    seg("NozzlePipe", (nx, 0.35, 3.9), (nx, 0.35, 4.15), 0.04, steel, vertices=8)

# ---------------------------------------------------------------- EV battery pack on table (opened)
TX, TY = 3.9, 1.1
C.box("TableTop", (TX, TY, 0.92), (3.4, 1.9, 0.14), steel, bevel_w=0.03)
for dx, dy in ((-1.55, -0.8), (1.55, -0.8), (-1.55, 0.8), (1.55, 0.8)):
    C.box("TableLeg", (TX + dx, TY + dy, 0.45), (0.14, 0.14, 0.9), arm_dark)
# pack case, open top: base + side walls
C.box("PackBase", (TX, TY, 1.08), (2.9, 1.5, 0.18), pack_mat, bevel_w=0.03)
for dy in (-0.72, 0.72):
    C.box("PackWall", (TX, TY + dy, 1.32), (2.9, 0.08, 0.55), pack_mat)
for dx in (-1.42, 1.42):
    C.box("PackWallEnd", (TX + dx, TY, 1.32), (0.08, 1.5, 0.55), pack_mat)
# removed lid leaning against the table
C.box("PackLidLean", (TX + 0.4, TY - 1.35, 0.62), (2.7, 0.07, 1.25), pack_lid,
      rot=(0.35, 0, 0.06), bevel_w=0.03)
# cylindrical cells in a grid; a few damaged cells glow hot
for ix in range(11):
    for iy in range(5):
        cx = TX - 1.25 + ix * 0.25
        cy = TY - 0.5 + iy * 0.25
        is_hot = (ix, iy) in ((8, 3), (9, 3), (8, 4))
        mat = hot if is_hot else cell_blue
        C.cyl("Cell", (cx, cy, 1.38), 0.095, 0.42, mat, vertices=14)
        C.cyl("CellCap", (cx, cy, 1.60), 0.07, 0.03, cell_top, vertices=12)
# copper busbars over the cell rows + orange HV cable out of the pack
for iy in range(5):
    C.box("Busbar", (TX - 0.35, TY - 0.5 + iy * 0.25, 1.63), (1.9, 0.11, 0.025),
          copper)
seg("HVCable1", (TX + 1.45, TY + 0.4, 1.35), (TX + 2.1, TY + 0.9, 0.9),
    0.055, orange_cable, vertices=10)
seg("HVCable2", (TX + 2.1, TY + 0.9, 0.9), (TX + 2.5, TY + 1.6, 0.35),
    0.055, orange_cable, vertices=10)
# warning triangle plate on pack
C.box("PackWarn", (TX - 1.0, TY - 0.78, 1.35), (0.5, 0.04, 0.4), yellow_mat)

# grading bins A (green) / B (yellow) / C (red) with sorted cells
for i, (bx, bmat) in enumerate(((6.5, green_mat), (6.5, yellow_mat),
                                (6.5, red_mat))):
    by = -1.9 + i * 1.15
    C.box("GradeBin", (bx, by, 0.42), (1.5, 1.0, 0.84), bmat, bevel_w=0.04)
    C.box("GradeBinRim", (bx, by, 0.86), (1.56, 1.06, 0.08), arm_dark)
    for j in range(4):
        C.cyl("SortedCell", (bx - 0.45 + (j % 2) * 0.55,
                             by - 0.22 + (j // 2) * 0.44, 0.98),
              0.095, 0.4, cell_blue, vertices=12)
# quarantine drum for damaged / swollen cells
C.cyl("QuarantineDrum", (0.7, -2.6, 0.55), 0.52, 1.1, red_mat, vertices=20)
C.cyl("DrumLid", (0.7, -2.6, 1.13), 0.55, 0.08, arm_dark, vertices=20)
C.box("DrumWarn", (0.7, -3.14, 0.62), (0.55, 0.04, 0.4), yellow_mat)
# pallet of incoming packs (sealed) at back of cell
C.box("Pallet", (6.2, 3.8, 0.12), (2.4, 1.6, 0.16), wood)
C.box("SealedPack", (6.2, 3.8, 0.52), (2.2, 1.35, 0.62), pack_mat, bevel_w=0.04)
C.box("SealedPack2", (6.2, 3.8, 1.14), (2.2, 1.35, 0.62), pack_lid, bevel_w=0.04)
seg("SealedCable", (7.3, 3.8, 1.3), (7.75, 3.4, 0.8), 0.05, orange_cable,
    vertices=10)

# ---------------------------------------------------------------- fixed pedestal robot arm
PX, PY = 1.15, 1.1
C.cyl("Pedestal", (PX, PY, 0.55), 0.52, 1.1, arm_dark, vertices=24)
C.cyl("PedestalRing", (PX, PY, 1.12), 0.58, 0.12, arm_orange, vertices=24)
for i in range(8):
    a = i * math.pi / 4
    C.cyl("Bolt", (PX + 0.62 * math.cos(a), PY + 0.62 * math.sin(a), 0.07),
          0.05, 0.14, steel, vertices=8)
shoulder = (PX, PY, 1.95)
elbow = (2.15, 0.8, 3.05)
wrist = (3.35, 1.05, 2.35)
grip_pt = (3.75, 1.1, 1.95)
C.box("ArmTurret", (PX, PY, 1.55), (0.78, 0.78, 0.8), arm_orange, bevel_w=0.10)
seg("UpperArm", shoulder, elbow, 0.24, arm_orange, vertices=18)
seg("Forearm", elbow, wrist, 0.19, arm_orange, vertices=18)
joint("Shoulder", shoulder, 0.34)
joint("Elbow", elbow, 0.28)
joint("Wrist", wrist, 0.21)
seg("ArmCable1", (shoulder[0] - 0.1, shoulder[1] - 0.28, shoulder[2]),
    (elbow[0] - 0.05, elbow[1] - 0.26, elbow[2]), 0.055, arm_dark, vertices=8)
seg("ArmCable2", (elbow[0] - 0.05, elbow[1] - 0.26, elbow[2]),
    (wrist[0], wrist[1] - 0.22, wrist[2]), 0.05, arm_dark, vertices=8)
# tool changer + gripper holding one extracted cell over the pack
seg("ToolNeck", wrist, grip_pt, 0.09, arm_dark, vertices=12)
C.cyl("ToolChanger", (3.62, 1.1, 2.08), 0.13, 0.16, steel,
      rot=(0, 0.6, 0), vertices=14)
C.cyl("HeldCell", (3.9, 1.1, 1.82), 0.095, 0.42, cell_blue,
      rot=(0, 0.25, 0), vertices=14)
for s in (-1, 1):
    seg("GripperFinger", grip_pt, (3.88, 1.1 + 0.14 * s, 1.92), 0.04, steel,
        vertices=8)
# spare tools on a rack: driver, cutter, gripper (quick-changer)
C.box("ToolRack", (0.35, 3.3, 0.95), (1.5, 0.5, 0.1), arm_dark)
for dx, dy in ((-0.65, -0.18), (0.65, -0.18), (-0.65, 0.18), (0.65, 0.18)):
    C.cyl("RackLeg", (0.35 + dx, 3.3 + dy, 0.48), 0.04, 0.95, steel, vertices=8)
for i, tx in enumerate((-0.15, 0.35, 0.85)):
    C.cyl("SpareTool", (tx, 3.3, 1.18), 0.09, 0.34,
          (steel, copper, arm_orange)[i], vertices=12)
# thermal camera + CCTV watching the pack (operator's eyes)
C.box("ThermalCam", (6.9, -0.6, 3.1), (0.42, 0.24, 0.24), white, bevel_w=0.03)
seg("ThermalLens", (6.9, -0.6, 3.1), (6.55, -0.25, 2.85), 0.07, arm_dark,
    vertices=10)
C.sphere("ThermalLight", (6.9, -0.75, 3.18), 0.035, beacon, segments=8)
for cx, cy, cz, tx, ty in ((7.8, 4.7, 4.3, 3.5, 1.0), (-1.1, 4.7, 4.3, 3.0, 0.5)):
    C.box("CCTV", (cx, cy, cz), (0.34, 0.18, 0.18), white, bevel_w=0.03)
    d = Vector((tx - cx, ty - cy, 1.4 - cz)).normalized()
    lens = Vector((cx, cy, cz)) + d * 0.2
    seg("CCTVLens", (cx, cy, cz), tuple(lens), 0.055, arm_dark, vertices=10)

# ---------------------------------------------------------------- operator room
C.box("Desk", (-4.6, 0.8, 0.78), (1.1, 3.0, 0.09), arm_dark)
for dx, dy in ((-0.45, -1.35), (0.45, -1.35), (-0.45, 1.35), (0.45, 1.35)):
    C.cyl("DeskLeg", (-4.6 + dx, 0.8 + dy, 0.38), 0.04, 0.76, steel, vertices=8)
for i, my in enumerate((-0.15, 0.8, 1.75)):
    C.box("Monitor", (-4.95, my, 1.55), (0.07, 0.92, 0.58), arm_dark, bevel_w=0.02)
    C.box("MonitorScreen", (-4.90, my, 1.55), (0.03, 0.82, 0.48),
          thermal if i == 1 else screen)
    seg("MonitorArm", (-4.95, my, 1.25), (-4.8, my, 0.85), 0.035, steel, vertices=8)
C.box("Keyboard", (-4.35, 0.8, 0.86), (0.42, 1.1, 0.05), arm_dark)
C.cyl("EStopBase", (-4.3, 1.85, 0.88), 0.11, 0.07, yellow_mat, vertices=16)
C.cyl("EStop", (-4.3, 1.85, 0.97), 0.085, 0.09, red_mat, vertices=16)
C.box("JoystickBase", (-4.3, -0.25, 0.88), (0.3, 0.3, 0.1), arm_dark)
seg("Joystick", (-4.3, -0.25, 0.93), (-4.22, -0.25, 1.22), 0.035, arm_dark,
    vertices=8)
C.sphere("JoystickTop", (-4.22, -0.25, 1.25), 0.06, red_mat, segments=10)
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


worker(-3.6, -1.6, xr=True)
worker(-5.8, 3.4, xr=False)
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
C.point_light("HotLight", (5.1, 1.85, 2.0), color=(1.0, 0.35, 0.1),
              power=45, radius=0.25)
C.point_light("BeaconLight", (BW + 0.9, 0.8, 3.7), color=(1.0, 0.25, 0.12),
              power=120, radius=0.3)

C.set_camera((-0.6, -15.5, 8.2), (1.0, 0.7, 1.25), lens=36, fstop=6.0,
             focus_loc=(PX, PY, 2.0))

C.finish("battery", samples=96)
