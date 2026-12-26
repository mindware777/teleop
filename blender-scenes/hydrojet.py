"""Refinery turnaround wash bay: a heat-exchanger tube bundle pulled out
on saddles, its tube sheet facing the camera. A radial positioner arm
fixed to the tube sheet carries a hose tractor that feeds a flexible
lance into one tube at a time; the ultra-high-pressure pump skid sits
to the side and the operator runs the whole cell by remote from behind
the blast barrier, watching the tube-map screen. Nobody hand-lances
in front of a 40,000 psi jet.
Run: blender -b --python hydrojet.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(26)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.85, rotation=30)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.43), rough_scale=0.55)
steel = C.pbr("Steel", (0.58, 0.61, 0.64), metallic=0.5, roughness=0.38)
steel_dark = C.pbr("SteelDark", (0.26, 0.28, 0.31), metallic=0.45, roughness=0.55)
sheet_mat = C.pbr("TubeSheet", (0.42, 0.44, 0.47), metallic=0.55, roughness=0.42,
                  bump=0.2, noise_scale=9.0)
tube_mat = C.pbr("TubeSteel", (0.66, 0.68, 0.70), metallic=0.6, roughness=0.35)
hole_clean = C.pbr("TubeClean", (0.10, 0.13, 0.16), metallic=0.3, roughness=0.5)
hole_fouled = C.pbr("TubeFouled", (0.30, 0.20, 0.11), roughness=1.0, bump=0.5,
                    noise_scale=14.0)
foul_mat = C.pbr("Fouling", (0.24, 0.16, 0.09), roughness=1.0, bump=0.6,
                 noise_scale=12.0)
shell_mat = C.pbr("ShellPaint", (0.30, 0.38, 0.42), metallic=0.35, roughness=0.55,
                  bump=0.15, noise_scale=7.0)
rust_mat = C.pbr("Rust", (0.38, 0.22, 0.12), roughness=0.95, bump=0.5,
                 noise_scale=10.0)
arm_mat = C.pbr("ArmOrange", (0.80, 0.32, 0.03), metallic=0.3, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
hose_mat = C.pbr("HoseBlack", (0.07, 0.07, 0.08), roughness=0.7)
hose_red = C.pbr("HoseRed", (0.62, 0.08, 0.06), roughness=0.6)
pump_mat = C.pbr("PumpBlue", (0.05, 0.20, 0.45), metallic=0.3, roughness=0.45)
pump_accent = C.pbr("PumpAccent", (0.85, 0.62, 0.05), metallic=0.25, roughness=0.5)
water_mat = C.pbr("WaterPuddle", (0.16, 0.28, 0.38), metallic=0.1, roughness=0.08)
mist_mat = C.pbr("SprayMist", (0.82, 0.88, 0.92), roughness=1.0)
jet_mat = C.pbr("JetWater", (0.75, 0.85, 0.92), roughness=0.25,
                emission=(0.5, 0.65, 0.8), emission_strength=0.6)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
white_mat = C.pbr("ConsoleWhite", (0.82, 0.84, 0.86), metallic=0.15, roughness=0.5)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.5, roughness=0.55)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.08), roughness=0.8)
screen = C.pbr("Screen", (0.08, 0.40, 0.62), emission=(0.12, 0.45, 0.8),
               emission_strength=2.2)
screen_ok = C.pbr("ScreenGreen", (0.10, 0.55, 0.25),
                  emission=(0.15, 0.8, 0.35), emission_strength=1.8)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
pipe_mat = C.pbr("PipeInsul", (0.55, 0.57, 0.59), metallic=0.35, roughness=0.45)
tower_mat = C.pbr("TowerSteel", (0.48, 0.52, 0.56), metallic=0.45, roughness=0.5)


def seg(name, a, b, radius, mat, vertices=12):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def beam(name, a, b, w, h, mat):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.box(name, tuple(mid), (w, h, (b - a).length), mat, bevel_w=0.025)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


# ---------------------------------------------------------------- wash bay ground
C.box("Ground", (0, 4.0, -0.08), (64.0, 42.0, 0.16), floor_mat)
# bund curb + drain channel under the bundle
for bx in (-5.6, 1.6):
    C.box("BundCurb", (bx, 1.2, 0.16), (0.22, 7.6, 0.32), steel_dark)
C.box("BundCurbBack", (-2.0, 4.95, 0.16), (7.4, 0.22, 0.32), steel_dark)
C.box("DrainChannel", (-2.0, -2.35, 0.035), (7.2, 0.5, 0.07), dark)
for i in range(12):
    C.box("DrainGrate", (-5.3 + i * 0.6, -2.35, 0.08), (0.42, 0.44, 0.04), steel_dark)
# wet concrete + puddles + fouling runoff
for (px, py, pr) in ((-2.0, -1.2, 2.6), (-3.6, 0.6, 1.5), (0.2, -0.6, 1.3),
                     (3.4, -1.8, 1.1), (-1.2, 2.6, 1.8)):
    pud = C.cyl("Puddle", (px, py, 0.025), pr, 0.05, water_mat, vertices=24)
    pud.scale = (1.25, 0.8, 1.0)
for i in range(26):
    lump = C.sphere("RunoffFouling", (-2.0 + random.uniform(-2.4, 2.4),
                                      -1.5 + random.uniform(-0.7, 1.1), 0.06),
                    random.uniform(0.07, 0.2), foul_mat, segments=8)
    lump.scale = (1.3, 0.9, 0.3)
# hazard stripes along the blast-zone line
for i in range(20):
    C.box("FloorStripe", (-7.1 + i * 0.75, -3.05, 0.03), (0.42, 0.3, 0.04),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- tube bundle
BX, BZ = -2.0, 2.75                   # bundle axis (x, z), axis runs along y
BR = 1.95                             # bundle radius
FACE_Y = -0.55                        # tube-sheet front face
BACK_Y = 4.3
# saddles / support stools
for sy in (0.4, 3.4):
    C.box("SaddleBase", (BX, sy, 0.28), (3.4, 0.7, 0.56), steel_dark, bevel_w=0.04)
    for sx in (-1.35, 1.35):
        beam("SaddleLeg", (BX + sx, sy, 0.5), (BX + sx * 0.62, sy, BZ - 1.35),
             0.24, 0.3, steel_dark)
    C.box("SaddleCradle", (BX, sy, BZ - BR + 0.28), (2.5, 0.55, 0.35), steel_dark,
          bevel_w=0.05)
# longitudinal tubes (outer rings visible from the side) + baffle plates
tube_pts = []
pitch = 0.34
row = 0
z = BZ - BR + 0.32
while z < BZ + BR - 0.2:
    xoff = (row % 2) * pitch * 0.5
    x = BX - BR + 0.32 + xoff
    while x < BX + BR - 0.2:
        if math.hypot(x - BX, z - BZ) < BR - 0.24:
            tube_pts.append((x, z))
        x += pitch
    z += pitch * 0.87
    row += 1
for (tx, tz) in tube_pts:
    if math.hypot(tx - BX, tz - BZ) > BR - 0.62:
        seg("BundleTube", (tx, FACE_Y + 0.12, tz), (tx, BACK_Y, tz), 0.085,
            tube_mat, vertices=10)
for by in (1.5, 2.9):
    disc = C.cyl("Baffle", (BX, by, BZ), BR - 0.08, 0.09, steel_dark,
                 rot=(math.pi / 2, 0, 0), vertices=36)
    disc.scale = (1.0, 1.0, 0.82)
# rear tube sheet + tie rods
C.cyl("RearSheet", (BX, BACK_Y + 0.1, BZ), BR, 0.22, sheet_mat,
      rot=(math.pi / 2, 0, 0), vertices=40)
for ang in range(0, 360, 45):
    a = math.radians(ang)
    seg("TieRod", (BX + (BR - 0.18) * math.cos(a), FACE_Y + 0.1,
                   BZ + (BR - 0.18) * math.sin(a)),
        (BX + (BR - 0.18) * math.cos(a), BACK_Y, BZ + (BR - 0.18) * math.sin(a)),
        0.045, steel_dark, vertices=8)
# front tube sheet with tube holes: cleaned (dark) vs still fouled (brown)
C.cyl("TubeSheet", (BX, FACE_Y + 0.11, BZ), BR + 0.12, 0.24, sheet_mat,
      rot=(math.pi / 2, 0, 0), vertices=44)
C.torus("SheetFlange", (BX, FACE_Y - 0.02, BZ), BR + 0.1, 0.09, steel_dark,
        rot=(0, 0, 0))
for i in range(28):                   # flange bolt holes ring
    a = 2 * math.pi * i / 28
    C.cyl("FlangeBolt", (BX + (BR - 0.02) * math.cos(a), FACE_Y - 0.03,
                         BZ + (BR - 0.02) * math.sin(a)), 0.05, 0.1, dark,
          rot=(math.pi / 2, 0, 0), vertices=8)
for (tx, tz) in tube_pts:
    # cleaning frontier: left/below the arm line is done, upper right fouled
    cleaned = (tx - BX) * 0.8 + (tz - BZ) < 0.55
    C.cyl("TubeHole", (tx, FACE_Y - 0.02, tz), 0.105, 0.09,
          hole_clean if cleaned else hole_fouled,
          rot=(math.pi / 2, 0, 0), vertices=12)
    C.torus("TubeLip", (tx, FACE_Y - 0.05, tz), 0.105, 0.022, tube_mat)
# fouling smears on the sheet face
for i in range(16):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(0.4, BR - 0.35)
    lump = C.sphere("SheetFouling", (BX + r * math.cos(a), FACE_Y - 0.06,
                                     BZ + r * math.sin(a)),
                    random.uniform(0.08, 0.2), foul_mat, segments=8)
    lump.scale = (1.2, 0.25, 0.9)

# ---------------------------------------------------------------- radial positioner arm + tractor
HUB = Vector((BX, FACE_Y - 0.42, BZ))
C.cyl("HubBase", tuple(HUB + Vector((0, 0.18, 0))), 0.34, 0.4, arm_dark,
      rot=(math.pi / 2, 0, 0), vertices=20)
C.cyl("HubMotor", tuple(HUB), 0.27, 0.42, arm_mat, rot=(math.pi / 2, 0, 0),
      vertices=20)
C.torus("HubRing", (HUB.x, HUB.y - 0.2, HUB.z), 0.28, 0.045, yellow_mat)
# arm reaching up-right to the tube being cleaned
TGT = Vector((BX + 1.02, FACE_Y - 0.42, BZ + 0.88))
beam("PositionerArm", tuple(HUB), tuple(TGT), 0.3, 0.24, arm_mat)
beam("ArmRail", tuple(HUB + Vector((0, -0.2, 0))), tuple(TGT + Vector((0, -0.2, 0))),
     0.16, 0.1, arm_dark)
# counterweight stub opposite the arm
CW = HUB + (HUB - TGT).normalized() * 0.85
beam("CounterArm", tuple(HUB), tuple(CW), 0.26, 0.22, arm_mat)
C.box("Counterweight", tuple(CW), (0.55, 0.45, 0.55), arm_dark, bevel_w=0.05)
# hose tractor riding the arm at the target tube
TR = TGT + Vector((0, -0.42, 0))
C.box("Tractor", tuple(TR), (0.62, 0.85, 0.52), arm_mat, bevel_w=0.06)
C.box("TractorTop", tuple(TR + Vector((0, 0, 0.36))), (0.5, 0.7, 0.2), arm_dark,
      bevel_w=0.04)
for sx in (-0.34, 0.34):
    C.cyl("TractorRoller", tuple(TR + Vector((sx, -0.1, 0.05))), 0.16, 0.12,
          dark, rot=(0, math.pi / 2, 0), vertices=16)
C.box("TractorStripe", tuple(TR + Vector((0, -0.44, 0.12))), (0.5, 0.04, 0.16),
      yellow_mat)
# guide tube + flexible lance entering the target tube
seg("GuideTube", tuple(TR + Vector((0, 0.35, 0))),
    (TGT.x, FACE_Y - 0.02, TGT.z), 0.075, steel, vertices=12)
seg("LanceInTube", (TGT.x, FACE_Y, TGT.z), (TGT.x, FACE_Y + 1.5, TGT.z), 0.035,
    hose_red, vertices=8)
# back-out preventer collar where the lance exits
C.cyl("BackoutCollar", (TGT.x, FACE_Y - 0.32, TGT.z), 0.13, 0.3, yellow_mat,
      rot=(math.pi / 2, 0, 0), vertices=14)
# spray fan + mist blowing back out of the tube being cleaned
for i in range(7):
    a = random.uniform(0, 2 * math.pi)
    spread = random.uniform(0.05, 0.3)
    seg("SprayJet", (TGT.x, FACE_Y - 0.12, TGT.z),
        (TGT.x + spread * math.cos(a), FACE_Y - random.uniform(0.7, 1.25),
         TGT.z + spread * math.sin(a) - 0.25), 0.016, jet_mat, vertices=6)
for i in range(10):
    mist = C.sphere("SprayMist", (TGT.x + random.uniform(-0.45, 0.45),
                                  FACE_Y - random.uniform(0.7, 1.6),
                                  TGT.z + random.uniform(-0.95, -0.15)),
                    random.uniform(0.07, 0.16), mist_mat, segments=8)
    mist.scale = (1.3, 0.9, 0.75)
# dirty water sheet running down the tube sheet to the drain
C.box("RunoffSheet", (BX + 0.55, FACE_Y - 0.14, BZ - 1.62), (0.85, 0.04, 1.35),
      water_mat)
# sensor head watching the sheet (indexing camera)
SENS = Vector((BX - 1.55, FACE_Y - 0.95, BZ + 1.5))
beam("SensorMast", (BX - 1.85, FACE_Y - 0.7, 0.1), tuple(SENS), 0.11, 0.11,
     steel_dark)
C.box("SensorHead", tuple(SENS), (0.34, 0.42, 0.3), dark, rot=(0.5, 0, -0.35),
      bevel_w=0.03)
C.cyl("SensorLens", tuple(SENS + Vector((0.12, -0.2, -0.08))), 0.08, 0.14,
      screen, rot=(1.1, 0, -0.35), vertices=12)
C.box("SensorLight", tuple(SENS + Vector((-0.3, -0.05, 0.18))), (0.26, 0.12, 0.14),
      white_mat, rot=(0.5, 0, -0.35))

# ---------------------------------------------------------------- HP pump skid (right)
PX, PY = 3.55, 2.05
C.box("PumpSkid", (PX, PY, 0.22), (3.6, 1.9, 0.3), steel_dark, bevel_w=0.04)
C.box("PumpBody", (PX - 0.5, PY, 1.15), (2.3, 1.5, 1.55), pump_mat, bevel_w=0.07)
C.box("PumpRoof", (PX - 0.5, PY, 2.02), (2.45, 1.65, 0.16), pump_accent,
      bevel_w=0.04)
for i in range(5):                    # cooling vents
    C.box("PumpVent", (PX - 1.25 + i * 0.38, PY - 0.77, 1.25), (0.22, 0.05, 0.95),
          dark)
C.box("PumpPanel", (PX + 0.72, PY - 0.72, 1.35), (0.62, 0.08, 0.8), white_mat)
C.box("PumpGaugeScreen", (PX + 0.72, PY - 0.78, 1.52), (0.44, 0.04, 0.34), screen)
for i in range(3):
    C.cyl("PumpGauge", (PX + 0.52 + i * 0.2, PY - 0.78, 1.14), 0.065, 0.05,
          white_mat, rot=(math.pi / 2, 0, 0), vertices=12)
seg("PumpStack", (PX - 1.35, PY + 0.45, 2.05), (PX - 1.35, PY + 0.45, 2.85),
    0.11, steel_dark, vertices=12)
# hose reel beside the pump
REEL = Vector((PX + 1.55, PY - 0.15, 1.05))
for sx in (-0.34, 0.34):
    C.cyl("ReelFlange", tuple(REEL + Vector((sx, 0, 0))), 0.78, 0.09, pump_accent,
          rot=(0, math.pi / 2, 0), vertices=28)
for i in range(4):
    C.torus("ReelHose", tuple(REEL + Vector((-0.2 + i * 0.14, 0, 0))),
            0.6 - i * 0.015, 0.075, hose_mat, rot=(0, math.pi / 2, 0))
beam("ReelStand", (REEL.x - 0.45, REEL.y, 0.35), tuple(REEL + Vector((-0.45, 0, 0))),
     0.14, 0.14, steel_dark)
beam("ReelStand2", (REEL.x + 0.45, REEL.y, 0.35), tuple(REEL + Vector((0.45, 0, 0))),
     0.14, 0.14, steel_dark)
# high-pressure hose: reel -> across the bay -> up to the tractor
hose_path = [tuple(REEL + Vector((-0.2, -0.55, -0.45))),
             (4.9, -0.6, 0.16), (3.2, -1.85, 0.13), (1.35, -1.7, 0.13),
             (0.15, -1.95, 0.35), (-0.55, -1.75, 1.6),
             tuple(TR + Vector((0.25, -0.35, -0.25)))]
for a, b in zip(hose_path, hose_path[1:]):
    seg("HPHose", a, b, 0.065, hose_mat, vertices=10)
# whip-check cables at the couplings
for cp in (hose_path[1], hose_path[4]):
    C.torus("WhipCheck", (cp[0], cp[1], cp[2] + 0.05), 0.13, 0.025, steel,
            rot=(0.4, 0.3, 0))
# water supply tank behind the pump
C.cyl("WaterTank", (7.3, 3.6, 1.45), 1.25, 2.9, pipe_mat, vertices=28)
C.cyl("WaterTankLid", (7.3, 3.6, 2.98), 1.32, 0.16, steel_dark, vertices=28)
seg("SupplyHose", (6.6, 2.9, 0.5), (PX + 0.9, PY + 0.7, 0.55), 0.09, hose_red,
    vertices=10)

# ---------------------------------------------------------------- blast barrier + operator console (front right)
for i in range(9):
    C.box("BarrierPost", (-6.9 + i * 1.72, -3.35, 0.72), (0.09, 0.09, 1.44),
          yellow_mat)
C.box("BarrierRailTop", (-0.05, -3.35, 1.42), (13.9, 0.06, 0.09), yellow_mat)
C.box("BarrierRailMid", (-0.05, -3.35, 0.82), (13.9, 0.05, 0.07), yellow_mat)
for sx in (-5.2, -0.6, 3.4):
    C.box("WarnSign", (sx, -3.44, 1.08), (0.9, 0.05, 0.64), white_mat)
    C.box("WarnSignStripe", (sx, -3.48, 1.27), (0.9, 0.04, 0.25), red_mat)
    C.box("WarnSignStripe2", (sx, -3.48, 0.9), (0.62, 0.04, 0.13), dark)
for cx in (-6.2, -3.4, 2.2, 5.6):     # traffic cones along the line
    C.cone("Cone", (cx, -2.85, 0.34), 0.26, 0.68, arm_mat, vertices=14)
    C.cyl("ConeBand", (cx, -2.85, 0.4), 0.155, 0.16, white_mat, vertices=14)
    C.box("ConeBase", (cx, -2.85, 0.035), (0.52, 0.52, 0.07), arm_mat)
CX, CY = 5.15, -4.85
C.box("ConsoleBack", (CX, CY + 0.95, 1.8), (3.7, 0.14, 3.0), white_mat,
      bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.04, 0.72), (3.72, 0.05, 0.4), arm_mat)
C.box("ConsoleRoof", (CX, CY + 0.25, 3.42), (3.9, 2.2, 0.14), steel_dark)
for sx in (-1.8, 1.8):
    C.box("CanopyPost", (CX + sx, CY - 0.75, 1.7), (0.13, 0.13, 3.3), steel_dark)
# tube-map screen: grid of dots, cleaned green / fouled amber
C.box("TubeMapScreen", (CX - 0.9, CY + 0.84, 2.5), (1.5, 0.07, 1.05), dark,
      rot=(0.06, 0, 0))
for gy in range(6):
    for gx in range(9):
        done = gx * 0.8 + (5 - gy) < 5.2
        C.cyl("MapDot", (CX - 1.5 + gx * 0.15, CY + 0.79, 2.16 + gy * 0.14),
              0.045, 0.03, screen_ok if done else pump_accent,
              rot=(math.pi / 2, 0, 0), vertices=8)
for i, ox in enumerate((0.5, 1.38)):
    C.box("TrendScreen", (CX + ox, CY + 0.84, 2.5), (0.76, 0.07, 1.05), screen,
          rot=(0.06, 0, 0))
C.box("ConsoleDesk", (CX, CY + 0.3, 1.05), (3.1, 0.75, 0.12), dark)
C.box("ConsoleBody", (CX, CY + 0.55, 0.6), (3.1, 0.45, 0.85), steel_dark)
C.sphere("ConsoleBeacon", (CX - 1.75, CY - 0.7, 3.68), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.75, CY - 0.7, 3.54), 0.09, 0.14, dark, vertices=10)
# dead-man dump pedal + E-stop on the desk
C.box("DumpPedal", (CX - 0.85, CY - 0.55, 0.14), (0.42, 0.6, 0.16), red_mat,
      rot=(0.25, 0, 0), bevel_w=0.03)
C.cyl("EStop", (CX + 0.95, CY + 0.42, 1.2), 0.09, 0.12, red_mat, vertices=14)
# operator seated behind the barrier, facing the screens
OX, OY = CX - 0.25, CY - 0.35
C.box("OpSeat", (OX, OY - 0.42, 0.85), (0.58, 0.16, 1.05), navy, bevel_w=0.06)
C.box("OpSeatBase", (OX, OY - 0.1, 0.62), (0.55, 0.55, 0.16), navy, bevel_w=0.04)
C.box("OpTorso", (OX, OY, 1.42), (0.52, 0.34, 0.78), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.04, 2.08), 0.16, skin)
hat = C.sphere("HardHat", (OX, OY + 0.04, 2.17), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.3, 0.3):
    seg("OpArm", (OX + sx, OY + 0.05, 1.66), (OX + sx * 0.85, OY + 0.5, 1.18),
        0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.85, OY + 0.53, 1.17), 0.065, skin,
             segments=10)
for sx in (-0.26, 0.26):
    C.cyl("Joystick", (OX + sx, OY + 0.53, 1.2), 0.028, 0.17, red_mat,
          vertices=8)
# hand lance racked unused by the barrier: nobody hand-lances any more
seg("HandLance", (1.35, -3.18, 0.12), (1.72, -3.3, 1.9), 0.035, steel,
    vertices=8)
C.box("HandLanceGrip", (1.42, -3.2, 0.55), (0.09, 0.09, 0.5), hose_red,
      rot=(0.2, 0, -0.2))

# ---------------------------------------------------------------- background refinery
for i, (tx, ty, tr, th) in enumerate(((-9.5, 7.5, 1.5, 11.0), (-5.8, 8.6, 1.1, 8.5),
                                      (7.8, 8.2, 1.35, 10.0), (11.0, 6.8, 0.95, 7.5))):
    C.cyl("Tower", (tx, ty, th / 2), tr, th, tower_mat, vertices=24)
    for fz in (0.35, 0.55, 0.75, 0.92):
        C.cyl("TowerPlatform", (tx, ty, th * fz), tr + 0.42, 0.09, steel_dark,
              vertices=24)
    seg("TowerPipe", (tx + tr + 0.25, ty, 0.2), (tx + tr + 0.25, ty, th * 0.9),
        0.14, pipe_mat, vertices=10)
# pipe rack across the back
for rx in (-10.5, -6.5, -2.5, 1.5, 5.5, 9.5):
    beam("RackPost", (rx, 5.9, 0), (rx, 5.9, 4.6), 0.22, 0.22, steel_dark)
beam("RackBeam", (-11.2, 5.9, 4.6), (10.2, 5.9, 4.6), 0.24, 0.3, steel_dark)
for i, (rz, rr, rm) in enumerate(((4.95, 0.2, pipe_mat), (4.9, 0.15, yellow_mat),
                                  (5.3, 0.17, pipe_mat))):
    seg("RackPipe", (-11.2, 5.65 + i * 0.32, rz), (10.2, 5.65 + i * 0.32, rz),
        rr, rm, vertices=12)
# spare exchanger shells waiting their turn (left)
for i, (sx, sy) in enumerate(((-8.6, 1.8), (-8.6, -0.6))):
    C.cyl("SpareShell", (sx, sy, 1.25), 1.05, 5.6, shell_mat,
          rot=(0, math.pi / 2, 0), vertices=28)
    C.cyl("SpareShellCap", (sx - 2.9, sy, 1.25), 1.12, 0.3, steel_dark,
          rot=(0, math.pi / 2, 0), vertices=28)
    for lx in (-1.9, 1.9):
        C.box("ShellSaddle", (sx + lx, sy, 0.35), (0.5, 1.5, 0.7), steel_dark)
    seg("ShellNozzle", (sx + 1.4, sy, 2.25), (sx + 1.4, sy, 2.95), 0.24,
        shell_mat, vertices=14)
    C.cyl("ShellNozzleFlange", (sx + 1.4, sy, 3.0), 0.36, 0.12, steel_dark,
          vertices=16)
# bundle puller / crane hook block parked at the back of the bay
beam("GantryLeg", (-5.9, 4.6, 0), (-5.9, 4.6, 5.6), 0.2, 0.2, steel_dark)
beam("GantryLeg2", (1.9, 4.6, 0), (1.9, 4.6, 5.6), 0.2, 0.2, steel_dark)
beam("GantryBeam", (-6.1, 4.6, 5.6), (2.1, 4.6, 5.6), 0.24, 0.32, pump_accent)
C.box("HookBlock", (-4.6, 4.6, 4.35), (0.42, 0.3, 0.62), arm_dark, bevel_w=0.04)
seg("HookCable", (-4.6, 4.6, 5.55), (-4.6, 4.6, 4.7), 0.03, dark, vertices=6)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(48), 0, math.radians(-32)), energy=1.5,
            color=(1.0, 0.96, 0.9), angle=4.0)
C.point_light("SheetLight", (BX + 0.5, FACE_Y - 5.2, 5.2),
              color=(0.94, 0.96, 1.0), power=520, radius=0.6)
C.point_light("PumpLight", (PX - 0.5, PY - 4.2, 4.2), color=(0.92, 0.95, 1.0),
              power=380, radius=0.5)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.0, 3.6),
              color=(0.9, 0.93, 1.0), power=300, radius=0.4)

C.set_camera((2.4, -18.6, 7.6), (-0.7, 0.6, 2.4), lens=33, fstop=6.0,
             focus_loc=(BX + 0.4, FACE_Y, BZ))

C.finish("hydrojet", samples=96)
