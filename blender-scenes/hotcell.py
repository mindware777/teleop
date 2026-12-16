"""Radiopharmacy hot-cell scene: a lead-shielded hot cell with fixed
master-slave manipulator arms handling F-18 / Lu-177 vials inside, while the
operator stands outside the shielding holding the master arms.
Front of the cell is a cutaway so the slave arms are visible.
Run: blender -b --python hotcell.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(16)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.5, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=8.0,
                      tint=(0.62, 0.65, 0.66), rough_scale=0.6)
wall_mat = C.pbr("WallClean", (0.78, 0.82, 0.83), roughness=0.9,
                 bump=0.15, noise_scale=3.0)
teal = C.pbr("CleanTeal", (0.10, 0.42, 0.46), metallic=0.15, roughness=0.5)
cell_steel = C.pbr("CellSteel", (0.62, 0.65, 0.68), metallic=0.65, roughness=0.35)
lead_mat = C.pbr("LeadShield", (0.30, 0.31, 0.34), metallic=0.35, roughness=0.6)
arm_blue = C.pbr("ArmBlue", (0.08, 0.30, 0.62), metallic=0.25, roughness=0.4)
arm_dark = C.pbr("ArmDark", (0.10, 0.10, 0.11), metallic=0.55, roughness=0.5)
steel = C.pbr("Steel", (0.55, 0.58, 0.61), metallic=0.8, roughness=0.32)
white = C.pbr("White", (0.92, 0.93, 0.94), roughness=0.55)
glass = C.pbr("LeadGlass", (0.55, 0.72, 0.75), metallic=0.1, roughness=0.12)
amber = C.pbr("VialAmber", (0.85, 0.45, 0.08), roughness=0.3,
              emission=(1.0, 0.45, 0.08), emission_strength=1.6)
vial_glass = C.pbr("VialGlass", (0.75, 0.85, 0.88), roughness=0.15)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
screen = C.pbr("Screen", (0.1, 0.5, 0.7), emission=(0.15, 0.55, 0.8),
               emission_strength=2.5)
dose_screen = C.pbr("DoseScreen", (0.1, 0.7, 0.35), emission=(0.15, 0.85, 0.4),
                    emission_strength=2.2)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.15, 0.05),
               emission_strength=5.0)
scrubs = C.pbr("Scrubs", (0.12, 0.45, 0.50), roughness=0.85)
navy = C.pbr("Navy", (0.05, 0.07, 0.14), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
cap_mat = C.pbr("CapMat", (0.35, 0.65, 0.75), roughness=0.8)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def joint(name, loc, radius, mat=arm_dark):
    return C.sphere(name, loc, radius, mat, segments=18)


# ---------------------------------------------------------------- cleanroom hall (cutaway: no front wall)
C.box("Floor", (0, 0, -0.06), (17, 12, 0.12), floor_mat)
C.box("BackWall", (0, 5.2, 2.6), (17, 0.4, 5.2), wall_mat)
C.box("LeftWall", (-8.2, 0, 2.6), (0.4, 12, 5.2), wall_mat)
C.box("RightWall", (8.2, 0, 2.6), (0.4, 12, 5.2), wall_mat)
C.box("WallBand", (0, 4.98, 1.1), (17, 0.06, 0.5), teal)
for lx, ly in ((-5, 1.5), (0.5, 1.5), (5.5, 1.5), (2.5, -2.5)):
    C.box("CeilLight", (lx, ly, 4.95), (1.8, 0.6, 0.08),
          C.pbr("CeilPanel", (1, 0.98, 0.92), emission=(1, 0.97, 0.9),
                emission_strength=2.0))
seg("Duct", (-8, 4.7, 4.45), (8, 4.7, 4.45), 0.28, steel, vertices=18)
for vx in (-5.5, 6.5):
    C.box("Vent", (vx, 4.95, 3.5), (1.4, 0.12, 0.8), arm_dark)
    for i in range(4):
        C.box("VentSlat", (vx, 4.88, 3.28 + i * 0.16), (1.3, 0.04, 0.07), steel)

# cyclotron vault door in the back-left background
C.box("VaultDoor", (-6.2, 4.9, 1.7), (2.4, 0.35, 3.4), lead_mat, bevel_w=0.05)
C.box("VaultFrame", (-6.2, 4.72, 3.55), (2.7, 0.2, 0.3), arm_dark)
C.cyl("VaultWheel", (-6.2, 4.62, 1.7), 0.42, 0.1, steel,
      rot=(math.pi / 2, 0, 0), vertices=24)
C.cyl("VaultHub", (-6.2, 4.55, 1.7), 0.12, 0.16, arm_dark,
      rot=(math.pi / 2, 0, 0), vertices=14)

# ---------------------------------------------------------------- hot cell (center-right)
# cell interior x 0.2..6.2, y 0.4..3.6, front wall at y=0.4 (cutaway opening)
CX0, CX1, CY0, CY1, CH = 0.2, 6.2, 0.4, 3.6, 3.6
# plinth + interior floor / bench
C.box("CellPlinth", (3.2, 2.0, 0.35), (6.6, 3.8, 0.7), lead_mat)
C.box("CellBench", (3.2, 2.0, 0.78), (6.0, 3.2, 0.16), cell_steel)
# back / side / top shielding walls (thick = lead)
C.box("CellBack", (3.2, CY1 + 0.2, 2.15), (6.6, 0.4, 2.9), cell_steel)
C.box("CellLeft", (CX0 - 0.2, 2.0, 2.15), (0.4, 3.6, 2.9), cell_steel)
C.box("CellRight", (CX1 + 0.2, 2.0, 2.15), (0.4, 3.6, 2.9), cell_steel)
C.box("CellTop", (3.2, 2.0, CH + 0.15), (6.6, 3.8, 0.3), cell_steel)
C.box("CellTopTrim", (3.2, 0.25, CH + 0.15), (6.6, 0.12, 0.34), teal)
# front wall: lower panel + pillars + header, big lead-glass window opening
C.box("CellFrontLow", (3.2, CY0, 1.05), (6.6, 0.35, 0.75), cell_steel)
C.box("CellFrontHeader", (3.2, CY0, 3.32), (6.6, 0.35, 0.55), cell_steel)
for px in (CX0 - 0.05, CX1 + 0.05):
    C.box("CellPillar", (px, CY0, 2.2), (0.5, 0.38, 1.75), cell_steel)
# lead glass pane shown slid to the right half, thick frame (cutaway on left)
C.box("LeadGlassPane", (4.85, CY0 - 0.02, 2.22), (2.3, 0.1, 1.62), glass)
C.box("GlassFrameT", (4.85, CY0 - 0.04, 3.06), (2.45, 0.16, 0.12), lead_mat)
C.box("GlassFrameB", (4.85, CY0 - 0.04, 1.38), (2.45, 0.16, 0.12), lead_mat)
C.box("GlassFrameL", (3.66, CY0 - 0.04, 2.22), (0.12, 0.16, 1.75), lead_mat)
C.box("GlassFrameR", (6.04, CY0 - 0.04, 2.22), (0.12, 0.16, 1.75), lead_mat)
# HEPA laminar-flow panel + exhaust duct on top
C.box("HepaPanel", (3.2, 2.0, CH - 0.08), (4.6, 2.2, 0.12), white)
for i in range(9):
    C.box("HepaSlat", (1.3 + i * 0.48, 2.0, CH - 0.16), (0.3, 2.0, 0.04), steel)
seg("CellDuct", (5.2, 3.2, CH + 0.3), (5.2, 4.9, 4.5), 0.3, steel, vertices=18)
# radiation trefoil sign on front header (yellow disc + black sectors)
C.cyl("TrefoilDisc", (1.1, CY0 - 0.22, 3.32), 0.3, 0.05, yellow_mat,
      rot=(math.pi / 2, 0, 0), vertices=28)
C.cyl("TrefoilCore", (1.1, CY0 - 0.26, 3.32), 0.07, 0.05, arm_dark,
      rot=(math.pi / 2, 0, 0), vertices=14)
for a in (math.pi / 2, math.pi / 2 + 2.09, math.pi / 2 + 4.19):
    C.box("TrefoilBlade", (1.1 + 0.17 * math.cos(a), CY0 - 0.26,
                           3.32 + 0.17 * math.sin(a)),
          (0.13, 0.05, 0.2), arm_dark, rot=(0, 0, a - math.pi / 2))
C.box("SignPlate", (2.6, CY0 - 0.2, 3.32), (1.6, 0.05, 0.34), yellow_mat)
C.box("SignStripe", (2.6, CY0 - 0.24, 3.32), (1.4, 0.03, 0.1), arm_dark)
for bx in (0.35, 6.05):
    C.cyl("BeaconBase", (bx, CY0 - 0.1, CH + 0.38), 0.09, 0.1, arm_dark,
          vertices=12)
    C.sphere("Beacon", (bx, CY0 - 0.1, CH + 0.55), 0.11, beacon, segments=12)
# hazard stripe along plinth front
for i in range(11):
    C.box("HazardStripe", (0.35 + i * 0.58, 0.06, 0.18), (0.3, 0.05, 0.3),
          yellow_mat if i % 2 == 0 else arm_dark, rot=(0, 0, 0.5))

# ---------------------------------------------------------------- inside the cell
# synthesis module (left), dispensing unit (right), dose calibrator
C.box("SynthModule", (1.15, 2.9, 1.45), (1.5, 1.0, 1.2), white, bevel_w=0.04)
C.box("SynthScreen", (1.15, 2.38, 1.75), (0.9, 0.04, 0.45), screen)
for i in range(4):
    C.cyl("SynthVial", (0.7 + i * 0.3, 2.55, 2.18), 0.09, 0.26, vial_glass,
          vertices=14)
    C.cyl("SynthVialCap", (0.7 + i * 0.3, 2.55, 2.34), 0.1, 0.07, teal,
          vertices=14)
seg("SynthTube1", (1.5, 2.7, 2.05), (2.3, 2.3, 1.5), 0.035, teal, vertices=8)
seg("SynthTube2", (1.0, 2.7, 2.05), (2.1, 2.5, 1.35), 0.035, amber, vertices=8)
C.box("DispenseUnit", (5.35, 2.9, 1.4), (1.3, 1.0, 1.1), white, bevel_w=0.04)
C.box("DispenseScreen", (5.35, 2.38, 1.65), (0.85, 0.04, 0.42), dose_screen)
for i in range(3):
    C.cyl("OutVial", (5.0 + i * 0.36, 2.35, 1.02), 0.11, 0.32, amber, vertices=14)
    C.cyl("OutVialCap", (5.0 + i * 0.36, 2.35, 1.22), 0.12, 0.08, lead_mat,
          vertices=14)
# dose calibrator well (lead cylinder) center-right
C.cyl("DoseCal", (4.35, 1.55, 1.25), 0.34, 0.85, lead_mat, vertices=24)
C.cyl("DoseCalTop", (4.35, 1.55, 1.7), 0.36, 0.08, steel, vertices=24)
C.cyl("DoseCalWell", (4.35, 1.55, 1.76), 0.16, 0.06, arm_dark, vertices=18)
# lead pigs (shielded vial containers) on the bench
for px, py in ((2.0, 1.25), (2.55, 1.15), (5.7, 1.3)):
    C.cyl("LeadPig", (px, py, 1.12), 0.24, 0.52, lead_mat, vertices=20)
    C.cyl("LeadPigLid", (px, py, 1.42), 0.26, 0.1, steel, vertices=20)
    C.torus("PigHandle", (px, py, 1.58), 0.14, 0.03, steel)
# vial rack with amber vials center bench
C.box("VialRack", (3.15, 2.75, 0.95), (1.3, 0.55, 0.18), arm_dark)
for i in range(4):
    for j in range(2):
        C.cyl("RackVial", (2.7 + i * 0.3, 2.62 + j * 0.26, 1.2), 0.1, 0.34,
              amber, vertices=14)
        C.cyl("RackVialCap", (2.7 + i * 0.3, 2.62 + j * 0.26, 1.41), 0.11,
              0.08, steel, vertices=14)
# syringe in a shielded holder
seg("SyringeBody", (3.55, 1.5, 1.05), (3.95, 1.5, 1.05), 0.07, vial_glass,
    vertices=12)
seg("SyringeShield", (3.62, 1.5, 1.05), (3.85, 1.5, 1.05), 0.1, lead_mat,
    vertices=12)
seg("SyringeNeedle", (3.95, 1.5, 1.05), (4.15, 1.5, 1.05), 0.015, steel,
    vertices=6)

# ---------------------------------------------------------------- slave manipulator arms (inside)
# wall-through tubes from front wall, arms reaching to the vial rack / calibrator
def slave_arm(base_x, elbow, wrist, grip):
    base = (base_x, CY0 + 0.25, 2.55)
    seg("WallTube", (base_x, CY0 - 0.25, 2.55), base, 0.13, lead_mat, vertices=16)
    joint("SlaveShoulder", base, 0.19, arm_blue)
    seg("SlaveUpper", base, elbow, 0.1, arm_blue, vertices=14)
    joint("SlaveElbow", elbow, 0.15)
    seg("SlaveFore", elbow, wrist, 0.085, arm_blue, vertices=14)
    joint("SlaveWrist", wrist, 0.12)
    seg("SlaveNeck", wrist, grip, 0.05, arm_dark, vertices=10)
    for s in (-1, 1):
        seg("SlaveFinger", grip, (grip[0] + 0.06, grip[1] + 0.11 * s,
                                  grip[2] - 0.16), 0.028, steel, vertices=8)


slave_arm(2.2, (2.45, 1.55, 2.95), (2.95, 2.25, 2.05), (3.05, 2.6, 1.62))
# left gripper holds an amber vial above the rack
C.cyl("HeldVial", (3.08, 2.62, 1.38), 0.1, 0.34, amber, vertices=14)
C.cyl("HeldVialCap", (3.08, 2.62, 1.59), 0.11, 0.08, steel, vertices=14)
slave_arm(4.3, (4.15, 1.5, 3.0), (4.3, 1.6, 2.25), (4.35, 1.55, 1.95))

# ---------------------------------------------------------------- master arms + operator (outside)
def master_arm(base_x, hand):
    base = (base_x, CY0 - 0.3, 2.55)
    elbow = (base_x + (0.25 if base_x < 3.2 else -0.25), -0.75, 2.15)
    joint("MasterShoulder", base, 0.17, arm_blue)
    seg("MasterUpper", base, elbow, 0.09, arm_blue, vertices=14)
    joint("MasterElbow", elbow, 0.14)
    seg("MasterFore", elbow, hand, 0.075, arm_blue, vertices=14)
    joint("MasterWrist", hand, 0.11)
    seg("MasterGrip", hand, (hand[0], hand[1] - 0.22, hand[2] - 0.05), 0.045,
        arm_dark, vertices=10)


master_arm(2.2, (2.55, -1.45, 1.62))
master_arm(4.3, (3.95, -1.45, 1.78))

# operator standing in front of the cell, hands on the master grips
OX, OY = 3.25, -2.05
for sx in (-0.15, 0.15):
    C.cyl("Leg", (OX + sx, OY, 0.45), 0.11, 0.9, navy, vertices=12)
    C.box("Shoe", (OX + sx, OY + 0.08, 0.06), (0.17, 0.34, 0.12), white)
C.box("Torso", (OX, OY, 1.3), (0.54, 0.32, 0.75), scrubs, bevel_w=0.08)
C.box("Badge", (OX - 0.16, OY + 0.18, 1.42), (0.12, 0.03, 0.16), yellow_mat)
C.sphere("Head", (OX, OY, 1.9), 0.16, skin)
cap = C.sphere("Cap", (OX, OY - 0.02, 2.0), 0.175, cap_mat)
cap.scale = (1.0, 1.0, 0.72)
C.box("Mask", (OX, OY + 0.14, 1.84), (0.24, 0.06, 0.14), white)
for sx, hand in ((-0.3, (2.55, -1.62, 1.6)), (0.3, (3.95, -1.62, 1.76))):
    shoulder = (OX + sx, OY + 0.05, 1.58)
    elbow = (OX + sx * 1.7, OY + 0.35, 1.25)
    seg("OpUpperArm", shoulder, elbow, 0.085, scrubs, vertices=10)
    seg("OpForearm", elbow, hand, 0.07, skin, vertices=10)
    C.sphere("Hand", hand, 0.075, skin, segments=10)

# control console with dose monitor beside the operator
C.box("Console", (0.9, -1.9, 0.55), (1.1, 0.7, 1.1), cell_steel, bevel_w=0.04)
C.box("ConsoleTop", (0.9, -1.85, 1.18), (1.15, 0.75, 0.08), arm_dark)
C.box("Monitor", (0.9, -2.15, 1.62), (0.95, 0.07, 0.6), arm_dark, bevel_w=0.02)
C.box("MonitorScreen", (0.9, -2.1, 1.62), (0.85, 0.03, 0.5), dose_screen)
seg("MonitorArm", (0.9, -2.05, 1.3), (0.9, -1.95, 1.15), 0.035, steel, vertices=8)
C.cyl("EStopBase", (1.32, -1.62, 1.26), 0.1, 0.06, yellow_mat, vertices=16)
C.cyl("EStop", (1.32, -1.62, 1.34), 0.075, 0.08, red_mat, vertices=16)
# shielded transport cart with lead pigs waiting at left
C.box("CartTop", (-2.6, -0.6, 0.95), (1.7, 0.95, 0.1), steel)
C.box("CartShelf", (-2.6, -0.6, 0.4), (1.6, 0.85, 0.07), steel)
for dx, dy in ((-0.75, -0.4), (0.75, -0.4), (-0.75, 0.4), (0.75, 0.4)):
    C.cyl("CartLeg", (-2.6 + dx, -0.6 + dy, 0.48), 0.04, 0.95, steel, vertices=8)
    C.sphere("CartWheel", (-2.6 + dx, -0.6 + dy, 0.09), 0.09, arm_dark, segments=10)
for px in (-3.05, -2.55, -2.05):
    C.cyl("CartPig", (px, -0.6, 1.28), 0.22, 0.56, lead_mat, vertices=20)
    C.cyl("CartPigLid", (px, -0.6, 1.6), 0.24, 0.1, yellow_mat, vertices=20)
# second smaller hot cell in the back-right background
C.box("Cell2Body", (6.9, 3.9, 1.55), (2.2, 1.6, 3.1), cell_steel, bevel_w=0.04)
C.box("Cell2Window", (6.9, 3.06, 2.1), (1.4, 0.08, 1.0), glass)
C.box("Cell2Trim", (6.9, 3.04, 3.05), (2.25, 0.1, 0.18), teal)
C.cyl("Cell2Sign", (6.25, 3.02, 2.85), 0.16, 0.04, yellow_mat,
      rot=(math.pi / 2, 0, 0), vertices=20)
# floor markings: controlled-area boundary in front of the cell
for i in range(12):
    C.box("FloorStripe", (-0.2 + i * 0.62, -3.15, 0.015), (0.34, 0.15, 0.03),
          yellow_mat if i % 2 == 0 else arm_dark, rot=(0, 0, 0.6))

# ---------------------------------------------------------------- lights/camera
C.point_light("CellLight", (3.2, 1.9, 3.3), color=(1.0, 0.97, 0.9),
              power=500, radius=0.5)
C.point_light("OperatorLight", (0.5, -3.5, 4.2), color=(0.92, 0.95, 1.0),
              power=550, radius=0.5)
C.point_light("VialLight", (3.1, 2.5, 1.9), color=(1.0, 0.55, 0.15),
              power=35, radius=0.25)
C.point_light("BeaconLight", (3.2, -0.6, 4.1), color=(1.0, 0.25, 0.12),
              power=90, radius=0.3)

C.set_camera((-0.6, -15.5, 8.2), (1.0, 0.7, 1.25), lens=36, fstop=6.0,
             focus_loc=(3.2, 1.2, 1.9))

C.finish("hotcell", samples=96)
