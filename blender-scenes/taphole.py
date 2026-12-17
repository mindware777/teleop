"""Blast-furnace casthouse scene: a pedestal-mounted slewing mud-gun arm
pressed against the taphole while >1500 C hot metal runs down the trough,
the taphole drill parked on the same pedestal, and the operator in a
protected cabin working the radio remote / console.
Run: blender -b --python taphole.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(17)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.28, rotation=15)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=9.0,
                      tint=(0.42, 0.42, 0.44), rough_scale=0.55)
shell_mat = C.pbr("FurnaceShell", (0.19, 0.15, 0.12), metallic=0.45, roughness=0.62, bump=0.25, noise_scale=4.0)
wall_mat = C.pbr("WallDark", (0.19, 0.20, 0.22), roughness=0.92,
                 bump=0.2, noise_scale=3.0)
steel = C.pbr("Steel", (0.52, 0.55, 0.58), metallic=0.8, roughness=0.35)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
arm_orange = C.pbr("ArmOrange", (0.52, 0.15, 0.015), metallic=0.25, roughness=0.42)
arm_yellow = C.pbr("ArmYellow", (0.62, 0.36, 0.02), metallic=0.25, roughness=0.45)
refractory = C.pbr("Refractory", (0.30, 0.23, 0.18), roughness=0.95,
                   bump=0.3, noise_scale=6.0)
molten = C.pbr("MoltenIron", (1.0, 0.42, 0.05), roughness=0.25,
               emission=(1.0, 0.30, 0.01), emission_strength=4.5)
molten_hot = C.pbr("MoltenHot", (1.0, 0.75, 0.25), roughness=0.2,
                   emission=(1.0, 0.62, 0.12), emission_strength=5.0)
slag = C.pbr("SlagCrust", (0.16, 0.13, 0.11), roughness=0.95,
             bump=0.35, noise_scale=8.0)
glass = C.pbr("CabinGlass", (0.45, 0.62, 0.68), metallic=0.1, roughness=0.12)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
screen = C.pbr("Screen", (0.1, 0.45, 0.65), emission=(0.15, 0.5, 0.8),
               emission_strength=2.4)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.15, 0.05),
               emission_strength=5.0)
suit = C.pbr("AluSuit", (0.75, 0.76, 0.78), metallic=0.4, roughness=0.5)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
clay_mat = C.pbr("TapholeClay", (0.35, 0.26, 0.18), roughness=0.95)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def joint(name, loc, radius, mat=dark):
    return C.sphere(name, loc, radius, mat, segments=18)


# ---------------------------------------------------------------- casthouse hall (cutaway)
C.box("Floor", (0, -2.0, -0.06), (17, 16, 0.12), floor_mat)
C.box("BackWall", (0, 5.4, 3.0), (17, 0.4, 6.0), wall_mat)
C.box("LeftWall", (-8.2, 0, 3.0), (0.4, 12, 6.0), wall_mat)
C.box("RightWall", (8.2, 0, 3.0), (0.4, 12, 6.0), wall_mat)
for cx in (-7.6, 7.6):
    for cy in (-3.5, 1.5):
        C.box("Column", (cx, cy, 3.0), (0.45, 0.45, 6.0), steel)
# roof trusses + overhead crane beam
for ty in (4.6,):
    C.box("Truss", (0, ty, 6.25), (16.4, 0.22, 0.3), dark)
C.box("CraneBeam", (0, 4.7, 5.6), (16.4, 0.5, 0.55), arm_yellow)
C.box("CraneTrolley", (-2.5, 4.7, 5.2), (0.9, 0.7, 0.5), dark)
seg("CraneCable", (-2.5, 4.7, 4.95), (-2.5, 4.7, 3.6), 0.025, dark, vertices=6)
C.box("CraneHook", (-2.5, 4.7, 3.45), (0.22, 0.16, 0.35), steel)
for lx, ly in ((-5, 2.5), (0.5, 2.5), (5.5, 2.5)):
    C.box("CeilLight", (lx, ly, 5.6), (1.8, 0.6, 0.08),
          C.pbr("CeilPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                emission_strength=1.8))

# ---------------------------------------------------------------- blast furnace (back-left)
FX, FY = -4.3, 3.6
C.cyl("FurnaceHearth", (FX, FY, 1.6), 3.1, 3.2, shell_mat, vertices=40)
C.cyl("FurnaceBosh", (FX, FY, 4.1), 2.75, 1.9, shell_mat, vertices=40)
C.cyl("FurnaceStack", (FX, FY, 5.6), 2.35, 1.4, shell_mat, vertices=40)
for bz, br in ((0.55, 3.18), (3.15, 3.0), (5.0, 2.55)):
    C.torus("ShellBand", (FX, FY, bz), br, 0.09, dark)
# tuyere platform ring + bustle pipe + tuyere stocks blowing hot blast in
C.cyl("TuyerePlatform", (FX, FY, 2.95), 3.75, 0.14, dark, vertices=40)
C.torus("BustlePipe", (FX, FY, 3.85), 3.45, 0.34, steel)
for i in range(9):
    a = math.radians(-115 + i * 24)
    outer = (FX + 3.45 * math.cos(a), FY + 3.45 * math.sin(a), 3.7)
    inner = (FX + 2.75 * math.cos(a), FY + 2.75 * math.sin(a), 3.25)
    seg("TuyereStock", outer, inner, 0.13, steel, vertices=12)
seg("HotBlastMain", (FX - 3.4, FY + 0.6, 4.6), (FX - 1.2, FY + 2.9, 4.3),
    0.42, shell_mat, vertices=20)
# taphole: refractory frame on the hearth front, glowing mouth
TH = (-1.75, 1.35, 1.05)          # taphole mouth, facing camera-right
C.box("TapholeFrame", (-2.05, 1.75, 1.05), (1.15, 0.9, 1.5), refractory,
      rot=(0, 0, -0.65), bevel_w=0.05)
C.cyl("TapholeMouth", TH, 0.21, 0.3, molten_hot,
      rot=(math.radians(62), 0, math.radians(-38)), vertices=18)
C.cyl("TapholeRing", (-1.82, 1.48, 1.05), 0.34, 0.22, dark,
      rot=(math.radians(62), 0, math.radians(-38)), vertices=18)
# slag / skull build-up around the taphole
for i in range(7):
    C.sphere("Skull", (-2.15 + random.uniform(-0.45, 0.55),
                       1.15 + random.uniform(-0.2, 0.35),
                       0.28 + random.uniform(0, 0.35)),
             random.uniform(0.14, 0.3), slag, segments=10)

# ---------------------------------------------------------------- hot-metal trough (runner)
# channel from taphole diagonally to the right foreground
A = Vector((-1.55, 1.15, 0.78))
B = Vector((4.9, -1.7, 0.62))
D = B - A
ang = math.atan2(D.y, D.x)
mid = (A + B) / 2
C.box("TroughBase", tuple(mid + Vector((0, 0, -0.32))), (D.length, 1.05, 0.55),
      refractory, rot=(0, 0, ang), bevel_w=0.04)
for s in (-1, 1):
    off = Vector((-math.sin(ang), math.cos(ang), 0)) * 0.48 * s
    C.box("TroughWall", tuple(mid + off + Vector((0, 0, 0.02))),
          (D.length, 0.16, 0.42), refractory, rot=(0, 0, ang))
C.box("MoltenStream", tuple(mid + Vector((0, 0, 0.14))), (D.length - 0.2, 0.62, 0.1),
      molten, rot=(0, 0, ang))
C.box("MoltenCore", tuple(mid + Vector((0, 0, 0.21))), (D.length - 0.5, 0.3, 0.05),
      molten_hot, rot=(0, 0, ang))
# falling stream from taphole into the trough + splash sparks
seg("FallingStream", (-1.68, 1.28, 1.0), (-1.35, 1.02, 0.78), 0.075,
    molten_hot, vertices=12)
for i in range(26):
    t = random.random()
    p = A + D * t
    C.sphere("Spark", (p.x + random.uniform(-0.35, 0.35),
                       p.y + random.uniform(-0.35, 0.35),
                       0.95 + random.uniform(0, 0.75)),
             random.uniform(0.02, 0.045), molten_hot, segments=6)
# trough covers (lifted) + dust hood above the runner
for t in (0.78,):
    p = A + D * t
    C.box("TroughCover", (p.x, p.y, 1.32), (1.7, 1.15, 0.12), dark,
          rot=(0, 0, ang), bevel_w=0.03)
    seg("CoverChain", (p.x, p.y, 1.4), (p.x, p.y + 0.9, 3.4), 0.02, dark, vertices=6)
C.box("DustHood", (2.1, 0.45, 4.25), (4.6, 1.35, 0.42), steel, rot=(0, 0, ang))
seg("DustDuct", (3.9, -0.1, 4.45), (6.8, 2.6, 5.1), 0.36, steel, vertices=18)
# torpedo ladle receiving the iron at the trough end (right edge)
C.cyl("TorpedoBody", (6.6, -2.6, 0.95), 0.95, 3.4, shell_mat,
      rot=(0, math.pi / 2, 0), vertices=28)
C.cyl("TorpedoMouth", (5.35, -2.15, 1.72), 0.34, 0.5, dark, vertices=18)
C.cyl("TorpedoMouthGlow", (5.35, -2.15, 1.95), 0.27, 0.08, molten, vertices=18)
for wx in (5.5, 7.7):
    C.box("TorpedoTruck", (wx, -2.6, 0.3), (0.9, 1.5, 0.35), dark)
    for wy in (-3.15, -2.05):
        C.cyl("TorpedoWheel", (wx, wy, 0.22), 0.22, 0.14, steel,
              rot=(math.pi / 2, 0, 0), vertices=16)
for ry in (-3.15, -2.05):
    C.box("Rail", (4.6, ry, 0.05), (7.5, 0.14, 0.1), steel)

# ---------------------------------------------------------------- pedestal slewing arms
PX, PY = 0.9, 1.55
C.cyl("PedestalBase", (PX, PY, 0.28), 0.85, 0.56, dark, vertices=28)
C.cyl("PedestalColumn", (PX, PY, 1.05), 0.52, 1.05, arm_orange, vertices=24)
C.torus("SlewRing", (PX, PY, 1.62), 0.56, 0.1, dark)
C.box("PedestalHead", (PX, PY, 1.95), (1.15, 1.0, 0.62), arm_orange, bevel_w=0.06)
for bx in (-0.55, 0.55):
    C.cyl("BaseBolt", (PX + bx, PY - 0.62, 0.6), 0.07, 0.14, steel, vertices=8)
# mud-gun arm: boom from pedestal head to the taphole, clay cylinder + nozzle
nozzle = Vector((-1.5, 1.22, 1.08))
gun_rear = Vector((0.55, 1.62, 1.72))
seg("MudGunBoom", (PX - 0.35, PY, 2.05), tuple(gun_rear), 0.21, arm_orange, vertices=16)
joint("MudGunPivot", (PX - 0.35, PY, 2.05), 0.3, dark)
seg("ClayCylinder", tuple(gun_rear), tuple(nozzle + Vector((0.55, 0.18, 0.12))),
    0.34, arm_yellow, vertices=22)
seg("ClayCylinderBand", tuple(gun_rear + Vector((-0.28, -0.05, -0.09))),
    tuple(gun_rear + Vector((-0.52, -0.1, -0.17))), 0.38, dark, vertices=22)
seg("MudNozzle", tuple(nozzle + Vector((0.55, 0.18, 0.12))), tuple(nozzle),
    0.15, steel, vertices=16)
seg("RamCylinder", tuple(gun_rear + Vector((0.15, 0.3, 0.42))),
    tuple(gun_rear + Vector((-0.75, 0.05, 0.2))), 0.13, steel, vertices=14)
# clay filling hopper on top of the cylinder
C.cyl("ClayHopper", (0.05, 1.72, 2.35), 0.34, 0.55, dark, vertices=18)
C.cyl("ClayFill", (0.05, 1.72, 2.66), 0.3, 0.1, clay_mat, vertices=18)
# hydraulic lift cylinder under the boom
seg("LiftCylinder", (PX - 0.1, PY - 0.42, 1.15), (-0.35, 1.45, 1.62),
    0.11, steel, vertices=14)
seg("LiftRod", (-0.35, 1.45, 1.62), (-0.72, 1.4, 1.78), 0.06, dark, vertices=10)
# taphole drill arm parked swung away to the right of the pedestal
drill_tip = Vector((3.15, 2.6, 1.5))
drill_rear = Vector((1.45, 1.95, 2.0))
seg("DrillBoom", (PX + 0.4, PY + 0.25, 2.05), tuple(drill_rear), 0.17,
    arm_orange, vertices=16)
joint("DrillPivot", (PX + 0.4, PY + 0.25, 2.05), 0.27, dark)
seg("DrillGuide", tuple(drill_rear), tuple(drill_tip), 0.09, steel, vertices=12)
seg("DrillRod", tuple(drill_tip), tuple(drill_tip + Vector((0.85, 0.33, -0.14))),
    0.035, dark, vertices=8)
C.box("DrillHammer", (2.35, 2.32, 1.86), (0.55, 0.42, 0.42), dark,
      rot=(0, 0, 0.37), bevel_w=0.04)
# hydraulic power unit + hoses to the pedestal
C.box("HPU", (3.1, 3.6, 0.75), (1.9, 1.0, 1.5), arm_yellow, bevel_w=0.05)
C.box("HPUVent", (3.1, 3.08, 1.0), (1.5, 0.06, 0.7), dark)
C.cyl("HPUMotor", (3.75, 3.6, 1.72), 0.3, 0.7, steel,
      rot=(0, math.pi / 2, 0), vertices=18)
for i, dz in enumerate((0.0, 0.16, -0.16)):
    seg("Hose", (2.35, 3.35, 0.9 + dz), (1.35, 2.15, 1.3 + dz), 0.045,
        dark, vertices=8)
    seg("Hose2", (1.35, 2.15, 1.3 + dz), (PX + 0.2, PY + 0.3, 1.75 + dz),
        0.045, dark, vertices=8)
# warning beacons on pedestal + HPU
for bx, by, bz in ((PX, PY, 2.5), (3.1, 3.6, 1.75)):
    C.cyl("BeaconBase", (bx, by, bz), 0.09, 0.1, dark, vertices=12)
    C.sphere("Beacon", (bx, by, bz + 0.17), 0.11, beacon, segments=12)
# exclusion-zone floor stripes around the trough / pedestal
for i in range(13):
    C.box("FloorStripe", (-2.6 + i * 0.66, -0.55 - i * 0.13, 0.015),
          (0.36, 0.16, 0.03), yellow_mat if i % 2 == 0 else dark, rot=(0, 0, -0.19))

# ---------------------------------------------------------------- operator cabin (front-right)
CX, CY = 6.55, -4.15
C.box("CabinBase", (CX, CY, 0.18), (2.6, 1.9, 0.36), dark)
C.box("CabinBody", (CX, CY, 1.45), (2.5, 1.8, 2.2), steel, bevel_w=0.04)
C.box("CabinRoof", (CX, CY, 2.66), (2.7, 2.0, 0.18), arm_orange)
# big blast window facing the taphole (front-left face), frame + glass
C.box("CabinWindow", (CX - 0.55, CY + 0.92, 1.75), (1.7, 0.08, 1.15), glass)
C.box("CabinWinFrameT", (CX - 0.55, CY + 0.94, 2.38), (1.85, 0.1, 0.14), dark)
C.box("CabinWinFrameB", (CX - 0.55, CY + 0.94, 1.12), (1.85, 0.1, 0.14), dark)
C.box("CabinSideWindow", (CX - 1.27, CY, 1.75), (0.08, 1.1, 1.05), glass)
C.box("CabinDoor", (CX + 0.95, CY + 0.92, 1.3), (0.75, 0.07, 1.95), dark)
# operator silhouette inside, hands on the console, screens glowing
OX, OY = CX - 0.55, CY + 0.25
C.box("Console", (OX, OY + 0.52, 1.02), (1.5, 0.42, 0.16), dark)
C.box("ConsoleScreen", (OX - 0.38, OY + 0.68, 1.42), (0.62, 0.05, 0.44), screen)
C.box("ConsoleScreen2", (OX + 0.38, OY + 0.68, 1.42), (0.62, 0.05, 0.44), screen)
C.box("OpTorso", (OX, OY, 1.28), (0.52, 0.3, 0.72), navy, bevel_w=0.08)
C.sphere("OpHead", (OX, OY, 1.86), 0.16, skin)
helmet = C.sphere("OpHelmet", (OX, OY - 0.02, 1.96), 0.185, yellow_mat)
helmet.scale = (1.0, 1.0, 0.72)
for sx in (-0.32, 0.32):
    seg("OpArm", (OX + sx, OY + 0.05, 1.52), (OX + sx * 1.25, OY + 0.48, 1.14),
        0.075, navy, vertices=10)
    C.sphere("OpHand", (OX + sx * 1.25, OY + 0.5, 1.12), 0.07, skin, segments=10)
    seg("Joystick", (OX + sx * 1.25, OY + 0.5, 1.1),
        (OX + sx * 1.25, OY + 0.46, 1.24), 0.025, dark, vertices=8)
C.cyl("EStopBase", (OX + 0.62, OY + 0.5, 1.13), 0.09, 0.05, yellow_mat, vertices=14)
C.cyl("EStop", (OX + 0.62, OY + 0.5, 1.2), 0.065, 0.07, red_mat, vertices=14)
# aluminized-suit worker far back at a safe station (scale reference)
WX, WY = -6.15, -0.9
for sx in (-0.15, 0.15):
    C.cyl("Leg", (WX + sx, WY, 0.45), 0.11, 0.9, suit, vertices=12)
    C.box("Boot", (WX + sx, WY + 0.08, 0.06), (0.18, 0.36, 0.12), dark)
C.box("SuitTorso", (WX, WY, 1.3), (0.56, 0.34, 0.78), suit, bevel_w=0.09)
C.sphere("SuitHead", (WX, WY, 1.92), 0.17, suit)
C.box("SuitVisor", (WX, WY + 0.14, 1.9), (0.26, 0.07, 0.2), dark)
for sx in (-0.34, 0.34):
    seg("SuitArm", (WX + sx, WY, 1.55), (WX + sx * 1.25, WY + 0.12, 0.95),
        0.085, suit, vertices=10)
# spare clay blocks + drill rods rack at the back-right
for i in range(4):
    C.box("ClayBlock", (6.4, 3.9 - i * 0.02, 0.32 + i * 0.42), (1.15, 0.85, 0.4),
          clay_mat, rot=(0, 0, 0.06 * (i % 2)), bevel_w=0.03)
for i in range(4):
    seg("SpareRod", (5.1, 4.35, 0.25 + i * 0.16), (7.3, 4.35, 0.25 + i * 0.16),
        0.04, steel, vertices=8)

# ---------------------------------------------------------------- lights/camera
C.point_light("TapholeLight", (-1.2, 0.7, 1.6), color=(1.0, 0.45, 0.1),
              power=430, radius=0.4)
C.point_light("StreamLight", (1.8, -0.3, 1.5), color=(1.0, 0.5, 0.14),
              power=260, radius=0.5)
C.point_light("HallLight", (0.5, -3.5, 5.0), color=(0.9, 0.93, 1.0),
              power=380, radius=0.6)
C.point_light("CabinLight", (5.0, -3.2, 2.2), color=(0.85, 0.92, 1.0),
              power=90, radius=0.3)
C.point_light("BeaconLight", (0.9, 1.2, 3.1), color=(1.0, 0.25, 0.12),
              power=110, radius=0.3)

C.set_camera((-1.4, -17.5, 6.8), (0.7, 0.6, 1.35), lens=34, fstop=6.0,
             focus_loc=(0.4, 0.8, 1.4))

C.finish("taphole", samples=96)
