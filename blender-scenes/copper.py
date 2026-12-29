"""Copper flash smelter slag tapping floor: four tapholes in the furnace
endwall, one open and pouring 1250-1330 C slag through a launder into
a ladle. A fixed KUKA-class robot arm in a heat-protective suit stands
inside a fenced cell and holds the 3 m oxygen lance straight into the
open taphole; mud gun, jack hammer and sampling tool wait on a tool
table. The operator runs the sequence from an HMI console outside the
fence. The hollow manual lance and clay plug bar once used by two
operators on the tapping floor stand racked and unused.
Run: blender -b --python copper.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(29)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.22, rotation=120)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.44), rough_scale=0.55)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
furnace_mat = C.pbr("FurnaceWall", (0.27, 0.25, 0.23), metallic=0.3, roughness=0.65,
                    bump=0.3, noise_scale=7.0)
furnace_dark = C.pbr("FurnaceDark", (0.18, 0.17, 0.16), metallic=0.4, roughness=0.7,
                     bump=0.35, noise_scale=9.0)
rust_mat = C.pbr("Rust", (0.36, 0.21, 0.12), roughness=0.95, bump=0.5,
                 noise_scale=10.0)
slag_mat = C.pbr("MoltenSlag", (0.45, 0.14, 0.01), roughness=0.35,
                 emission=(0.95, 0.30, 0.02), emission_strength=1.15)
slag_hot = C.pbr("SlagStream", (0.55, 0.20, 0.02), roughness=0.3,
                 emission=(1.0, 0.34, 0.03), emission_strength=1.3)
crust_mat = C.pbr("SlagCrust", (0.16, 0.13, 0.11), roughness=1.0, bump=0.6,
                  noise_scale=12.0, emission=(0.85, 0.3, 0.04),
                  emission_strength=0.35)
clay_mat = C.pbr("ClayPlug", (0.45, 0.32, 0.20), roughness=1.0, bump=0.4,
                 noise_scale=11.0)
ladle_mat = C.pbr("LadleSteel", (0.30, 0.28, 0.26), metallic=0.45, roughness=0.6,
                  bump=0.3, noise_scale=8.0)
arm_mat = C.pbr("ArmOrange", (0.85, 0.36, 0.04), metallic=0.3, roughness=0.42)
suit_mat = C.pbr("RoboSuit", (0.68, 0.66, 0.60), metallic=0.35, roughness=0.55,
                 bump=0.3, noise_scale=16.0)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
frame_mat = C.pbr("CellFrame", (0.22, 0.30, 0.42), metallic=0.4, roughness=0.5)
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
screen_warn = C.pbr("ScreenAmber", (0.85, 0.55, 0.08),
                    emission=(0.95, 0.6, 0.1), emission_strength=1.8)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
laser_mat = C.pbr("LaserRed", (0.9, 0.15, 0.1),
                  emission=(1.0, 0.12, 0.06), emission_strength=3.0)
fume_mat = C.pbr("Fume", (0.32, 0.30, 0.28), roughness=1.0)
spark_mat = C.pbr("Spark", (1.0, 0.6, 0.12), emission=(1.0, 0.55, 0.08),
                  emission_strength=4.0)
column_mat = C.pbr("ColumnSteel", (0.30, 0.36, 0.42), metallic=0.4, roughness=0.55)
pipe_mat = C.pbr("PipeSteel", (0.45, 0.48, 0.50), metallic=0.5, roughness=0.45)
o2_mat = C.pbr("OxygenBottle", (0.10, 0.35, 0.55), metallic=0.4, roughness=0.45)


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


# ---------------------------------------------------------------- tapping floor
C.box("Ground", (0, 3.0, -0.08), (66.0, 44.0, 0.16), floor_mat)
for i in range(22):
    C.box("FloorStripe", (-8.0 + i * 0.78, -3.05, 0.03), (0.44, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)
for i in range(20):                   # frozen slag spill on the floor
    lump = C.sphere("FloorSpill", (-4.5 + random.uniform(-3.0, 5.0),
                                   -0.6 + random.uniform(-0.9, 1.6), 0.06),
                    random.uniform(0.08, 0.28), crust_mat, segments=8)
    lump.scale = (1.35, 0.95, 0.3)
# ladle car rails running across the floor
for ry in (-0.55, 0.85):
    C.box("LadleRail", (-1.0, ry, 0.09), (17.0, 0.16, 0.18), steel_dark)
for i in range(20):
    C.box("RailTie", (-8.8 + i * 0.85, 0.15, 0.03), (0.34, 2.0, 0.06), furnace_dark)

# ---------------------------------------------------------------- flash furnace endwall (back)
C.box("FurnaceWall", (-1.5, 4.9, 5.4), (16.5, 2.4, 10.8), furnace_mat, bevel_w=0.05)
for i in range(14):                   # vertical cooling-panel ribs
    C.box("CoolingPanel", (-8.9 + i * 1.15, 3.62, 5.4), (0.55, 0.18, 10.4),
          furnace_dark)
for bz in (1.6, 6.2, 9.4):            # horizontal buckstays
    C.box("Buckstay", (-1.5, 3.55, bz), (16.5, 0.32, 0.45), steel_dark)
# uptake shaft + off-gas duct above
C.box("Uptake", (4.8, 4.9, 11.6), (3.4, 2.6, 2.4), furnace_dark, bevel_w=0.05)
seg("OffGasDuct", (4.8, 4.9, 12.6), (10.5, 5.5, 13.4), 0.95, pipe_mat, vertices=18)
seg("BurnerPipe", (-9.2, 3.3, 8.6), (6.2, 3.3, 8.6), 0.26, pipe_mat, vertices=14)
for i in range(5):
    seg("BurnerDrop", (-7.5 + i * 3.1, 3.3, 8.6), (-7.5 + i * 3.1, 3.6, 7.5),
        0.11, pipe_mat, vertices=8)

# ---------------------------------------------------------------- four slag tapholes
TAP_X = (-6.2, -3.4, -0.6, 2.2)
ACTIVE = 2                            # third taphole is open and flowing
for ti, tx in enumerate(TAP_X):
    # water-cooled faceplate + taphole block
    C.box("Faceplate", (tx, 3.58, 3.15), (1.35, 0.22, 1.7), steel_dark, bevel_w=0.04)
    C.cyl("TapholeBlock", (tx, 3.42, 3.15), 0.42, 0.35, furnace_dark,
          rot=(math.pi / 2, 0, 0), vertices=18)
    C.torus("TapholeRing", (tx, 3.28, 3.15), 0.34, 0.08, rust_mat,
            rot=(math.pi / 2, 0, 0))
    if ti == ACTIVE:
        C.cyl("TapholeGlow", (tx, 3.3, 3.15), 0.26, 0.1, slag_hot,
              rot=(math.pi / 2, 0, 0), vertices=16)
        # slag stream out of the hole, down the launder into the ladle
        seg("SlagStream", (tx, 3.25, 3.12), (tx, 2.15, 2.55), 0.17, slag_hot,
            vertices=10)
        beam("Launder", (tx, 2.35, 2.42), (tx, 0.35, 1.95), 0.85, 0.2, ladle_mat)
        for lx in (-0.48, 0.48):
            beam("LaunderLip", (tx + lx, 2.35, 2.6), (tx + lx, 0.35, 2.13),
                 0.12, 0.42, ladle_mat)
        beam("LaunderFlow", (tx, 2.3, 2.56), (tx, 0.4, 2.09), 0.58, 0.1, slag_hot)
        seg("LadlePour", (tx, 0.38, 2.02), (tx, 0.15, 1.55), 0.13, slag_hot,
            vertices=10)
        for i in range(22):
            C.sphere("SlagDrop", (tx + random.uniform(-0.45, 0.45),
                                  random.uniform(-0.1, 2.9),
                                  random.uniform(1.5, 3.1)),
                     random.uniform(0.03, 0.08), slag_hot, segments=6)
        for i in range(14):
            C.sphere("Spark", (tx + random.uniform(-0.8, 0.8),
                               random.uniform(0.2, 2.6),
                               random.uniform(1.8, 3.5)),
                     random.uniform(0.02, 0.045), spark_mat, segments=6)
        for i in range(6):
            puff = C.sphere("TapFume", (tx + random.uniform(-0.6, 0.6),
                                        2.4 + random.uniform(-0.4, 0.4),
                                        3.9 + i * 0.38), 0.22 + i * 0.06,
                            fume_mat, segments=10)
            puff.scale = (1.25, 1.0, 0.8)
    else:
        # plugged with clay, crust build-up around the mouth
        C.cyl("ClayPlugFace", (tx, 3.3, 3.15), 0.27, 0.12, clay_mat,
              rot=(math.pi / 2, 0, 0), vertices=14)
        for i in range(7):
            lump = C.sphere("MouthCrust", (tx + random.uniform(-0.45, 0.45),
                                           3.32, 3.15 + random.uniform(-0.5, 0.5)),
                            random.uniform(0.1, 0.22), crust_mat, segments=8)
            lump.scale = (1.1, 0.5, 0.9)
        # idle launder under each plugged hole
        beam("IdleLaunder", (tx, 2.5, 2.35), (tx, 1.15, 2.0), 0.8, 0.18, ladle_mat)
        for lx in (-0.45, 0.45):
            beam("IdleLaunderLip", (tx + lx, 2.5, 2.52), (tx + lx, 1.15, 2.17),
                 0.11, 0.38, ladle_mat)
    # fume hood over each taphole
    C.box("FumeHood", (tx, 2.75, 4.35), (1.8, 1.9, 0.14), furnace_dark,
          rot=(math.radians(32), 0, 0), bevel_w=0.03)
    seg("HoodDuct", (tx, 3.3, 4.8), (tx, 3.6, 6.1), 0.26, pipe_mat, vertices=12)
seg("FumeMain", (-7.2, 3.6, 6.1), (3.4, 3.6, 6.1), 0.38, pipe_mat, vertices=14)

# ---------------------------------------------------------------- slag ladle on car (under active hole)
LX = TAP_X[ACTIVE]
C.box("LadleCar", (LX, 0.15, 0.42), (3.4, 2.3, 0.5), steel_dark, bevel_w=0.04)
for wx in (-1.25, 1.25):
    for wy in (-0.7, 0.7):
        C.cyl("CarWheel", (LX + wx, 0.15 + wy, 0.32), 0.32, 0.18, dark,
              rot=(math.pi / 2, 0, 0), vertices=16)
C.cyl("Ladle", (LX, 0.15, 1.15), 1.32, 1.15, ladle_mat, vertices=24)
C.torus("LadleRim", (LX, 0.15, 1.74), 1.34, 0.1, steel_dark)
C.cyl("LadleSlag", (LX, 0.15, 1.66), 1.2, 0.1, slag_mat, vertices=24)
for i in range(10):
    lump = C.sphere("LadleCrust", (LX + random.uniform(-0.95, 0.95),
                                   0.15 + random.uniform(-0.8, 0.8), 1.72),
                    random.uniform(0.1, 0.24), crust_mat, segments=8)
    lump.scale = (1.2, 1.0, 0.35)
for sx in (-1.5, 1.5):                # trunnion pins
    C.cyl("Trunnion", (LX + sx, 0.15, 1.35), 0.2, 0.4, steel,
          rot=(0, 0, math.pi / 2), vertices=12)
# second empty ladle waiting down the rails
C.box("LadleCar2", (-6.2, 0.15, 0.42), (3.4, 2.3, 0.5), steel_dark, bevel_w=0.04)
C.cyl("Ladle2", (-6.2, 0.15, 1.15), 1.32, 1.15, ladle_mat, vertices=24)
C.torus("LadleRim2", (-6.2, 0.15, 1.74), 1.34, 0.1, steel_dark)
C.cyl("Ladle2Inner", (-6.2, 0.15, 1.6), 1.18, 0.08, furnace_dark, vertices=24)

# ---------------------------------------------------------------- fixed robot arm in fenced cell
RB = Vector((2.9, 0.9, 0.0))          # pedestal right of the active taphole
C.cyl("RobotPedestal", (RB.x, RB.y, 0.55), 0.72, 1.1, steel_dark, vertices=20)
C.box("PedestalFoot", (RB.x, RB.y, 0.1), (1.9, 1.9, 0.2), steel_dark)
C.cyl("RobotBase", (RB.x, RB.y, 1.45), 0.58, 0.72, arm_mat, vertices=20)
C.sphere("RobotShoulder", (RB.x, RB.y, 2.05), 0.5, arm_dark, segments=16)
ELBOW = Vector((2.15, 1.55, 3.85))
beam("UpperArm", (RB.x, RB.y, 2.05), tuple(ELBOW), 0.54, 0.48, arm_mat)
seg("SuitSleeve", tuple(Vector((RB.x, RB.y, 2.05)).lerp(ELBOW, 0.15)),
    tuple(Vector((RB.x, RB.y, 2.05)).lerp(ELBOW, 0.5)), 0.36, suit_mat,
    vertices=14)
C.sphere("RobotElbow", tuple(ELBOW), 0.43, arm_dark, segments=16)
WRIST = Vector((0.75, 2.15, 3.35))
beam("Forearm", tuple(ELBOW), tuple(WRIST), 0.4, 0.36, arm_mat)
seg("SuitSleeve2", tuple(ELBOW.lerp(WRIST, 0.12)), tuple(ELBOW.lerp(WRIST, 0.45)),
    0.28, suit_mat, vertices=14)
C.sphere("RobotWrist", tuple(WRIST), 0.3, arm_dark, segments=14)
# gripper + force sensor holding the 3 m oxygen lance into the taphole
C.box("Gripper", tuple(WRIST + Vector((-0.18, 0.12, -0.05))), (0.42, 0.4, 0.42),
      arm_dark, bevel_w=0.04)
C.cyl("ForceSensor", tuple(WRIST + Vector((-0.42, 0.22, -0.08))), 0.14, 0.22,
      steel, rot=(0, math.pi / 2.6, 0), vertices=12)
LANCE_TIP = Vector((TAP_X[ACTIVE] + 0.05, 3.28, 3.15))
LANCE_TAIL = Vector((1.35, 1.55, 3.02))
seg("OxygenLance", tuple(LANCE_TAIL), tuple(LANCE_TIP), 0.07, steel_dark, vertices=10)
seg("LanceGlow", tuple(LANCE_TIP.lerp(LANCE_TAIL, 0.22)), tuple(LANCE_TIP),
    0.06, slag_hot, vertices=10)
C.sphere("LanceFlame", tuple(LANCE_TIP + Vector((0, -0.12, 0.02))), 0.17,
         slag_hot, segments=12)
# oxygen hose from the lance tail down to the bottle rack
hose = [tuple(LANCE_TAIL), (2.2, 1.2, 2.2), (3.6, 0.2, 1.1), (4.9, -0.7, 0.7),
        (5.6, -1.3, 0.9)]
for a, b in zip(hose, hose[1:]):
    seg("OxygenHose", a, b, 0.05, o2_mat, vertices=8)
# on-arm camera + LiDAR head watching the launder build-up
C.box("ArmCamera", tuple(WRIST + Vector((0.1, -0.32, 0.34))), (0.26, 0.3, 0.26),
      dark, bevel_w=0.03)
C.cyl("CameraLens", tuple(WRIST + Vector((-0.08, -0.2, 0.34))), 0.07, 0.1,
      screen, rot=(0, math.pi / 2, 0), vertices=10)
LIDAR = ELBOW + Vector((-0.42, -0.3, 0.42))
C.cyl("LidarHead", tuple(LIDAR), 0.17, 0.24, dark, vertices=14)
C.cyl("LidarBand", tuple(LIDAR + Vector((0, 0, 0.02))), 0.175, 0.07, laser_mat,
      vertices=14)
for tx in TAP_X:
    seg("LaserLine", tuple(LIDAR), (tx, 2.6, 2.6), 0.01, laser_mat, vertices=5)
    C.sphere("LaserDot", (tx, 2.6, 2.6), 0.04, laser_mat, segments=8)
C.sphere("RobotBeacon", (RB.x + 0.66, RB.y - 0.4, 1.95), 0.12, beacon, segments=12)
# cable bundle pedestal -> elbow -> wrist
cable = [(RB.x + 0.5, RB.y - 0.45, 1.2), (RB.x + 0.35, RB.y - 0.3, 2.6),
         tuple(ELBOW + Vector((0.34, -0.3, 0.2))),
         tuple(WRIST + Vector((0.28, -0.28, 0.18)))]
for a, b in zip(cable, cable[1:]):
    seg("RobotCable", a, b, 0.07, dark, vertices=8)

# ---------------------------------------------------------------- tool table (mud gun / hammer / sampler)
TX, TY = 5.3, 2.3
C.box("ToolTable", (TX, TY, 0.95), (2.6, 1.1, 0.16), steel_dark, bevel_w=0.03)
for lx, ly in ((-1.15, -0.42), (1.15, -0.42), (-1.15, 0.42), (1.15, 0.42)):
    beam("TableLeg", (TX + lx, TY + ly, 0.05), (TX + lx, TY + ly, 0.9),
         0.14, 0.14, steel_dark)
# mud gun: hydraulic cylinder + clay nozzle
seg("MudGunBody", (TX - 1.0, TY + 0.28, 1.32), (TX + 0.15, TY + 0.28, 1.32),
    0.2, frame_mat, vertices=14)
seg("MudGunNozzle", (TX + 0.15, TY + 0.28, 1.32), (TX + 0.85, TY + 0.28, 1.32),
    0.1, steel, vertices=10)
C.sphere("ClayBall", (TX - 0.55, TY - 0.28, 1.22), 0.2, clay_mat, segments=12)
C.sphere("ClayBall2", (TX - 0.12, TY - 0.3, 1.2), 0.18, clay_mat, segments=12)
# jack hammer
seg("JackHammer", (TX + 0.35, TY - 0.28, 1.3), (TX + 1.05, TY - 0.28, 1.3),
    0.15, yellow_mat, vertices=12)
seg("HammerBit", (TX + 1.05, TY - 0.28, 1.3), (TX + 1.5, TY - 0.28, 1.3),
    0.045, steel, vertices=8)
# sampling bar with flat plate
seg("SampleBar", (TX - 1.15, TY - 0.02, 1.12), (TX + 0.55, TY - 0.02, 1.12),
    0.035, steel, vertices=8)
C.box("SamplePlate", (TX + 0.72, TY - 0.02, 1.12), (0.34, 0.3, 0.05), steel_dark)
# spare lances racked beside the table
for i in range(4):
    seg("SpareLance", (6.9 + i * 0.16, 1.35, 0.1), (6.75 + i * 0.16, 1.75, 2.5),
        0.035, steel, vertices=8)
# oxygen bottle rack
for i in range(3):
    bx = 5.45 + i * 0.52
    C.cyl("O2Bottle", (bx, -1.45, 0.85), 0.21, 1.7, o2_mat, vertices=14)
    C.sphere("O2Cap", (bx, -1.45, 1.74), 0.14, steel_dark, segments=10)
C.box("BottleRack", (5.97, -1.45, 0.55), (1.7, 0.55, 0.1), steel_dark)

# ---------------------------------------------------------------- safety fence + gate
for i in range(11):
    C.box("FencePost", (-8.2 + i * 1.55, -3.4, 1.0), (0.09, 0.09, 2.0), yellow_mat)
C.box("FenceRailTop", (-0.45, -3.4, 1.98), (15.9, 0.06, 0.09), yellow_mat)
C.box("FenceRailMid", (-0.45, -3.4, 1.05), (15.9, 0.05, 0.07), yellow_mat)
for i in range(52):
    C.box("FenceBar", (-8.1 + i * 0.3, -3.4, 1.0), (0.028, 0.028, 1.9), steel_dark)
for sx in (-5.6, -0.6, 4.4):
    C.box("WarnSign", (sx, -3.5, 1.45), (1.05, 0.05, 0.75), white_mat)
    C.box("WarnSignStripe", (sx, -3.54, 1.68), (1.05, 0.04, 0.28), red_mat)
    C.box("WarnSignStripe2", (sx, -3.54, 1.24), (0.7, 0.04, 0.15), dark)
C.box("GateFrame", (3.1, -3.38, 1.0), (1.5, 0.07, 2.0), frame_mat)
C.box("GatePanel", (3.1, -3.42, 1.0), (1.3, 0.04, 1.8), steel_dark)
C.box("Interlock", (3.95, -3.55, 1.35), (0.3, 0.18, 0.5), yellow_mat, bevel_w=0.03)
C.sphere("InterlockLight", (3.95, -3.66, 1.52), 0.055, screen_ok, segments=8)
# manual hollow lance + clay plug bar racked unused outside the fence
seg("ManualLance", (1.3, -3.85, 0.08), (1.78, -3.95, 2.6), 0.04, steel, vertices=8)
C.box("ManualGrip", (1.42, -3.88, 0.72), (0.1, 0.1, 0.6), red_mat,
      rot=(0.17, 0, -0.18))
seg("ClayBar", (1.0, -3.85, 0.08), (1.38, -3.95, 2.35), 0.045, steel_dark, vertices=8)
C.sphere("ClayBarPlug", (1.4, -3.95, 2.42), 0.13, clay_mat, segments=10)

# ---------------------------------------------------------------- operator HMI console outside the fence
CX, CY = 6.1, -5.8
C.box("ConsoleBack", (CX, CY + 1.0, 1.85), (3.9, 0.14, 3.1), white_mat, bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.09, 0.75), (3.92, 0.05, 0.42), arm_mat)
C.box("ConsoleRoof", (CX, CY + 0.3, 3.52), (4.1, 2.3, 0.14), steel_dark)
for sx in (-1.9, 1.9):
    C.box("CanopyPost", (CX + sx, CY - 0.8, 1.75), (0.13, 0.13, 3.4), steel_dark)
# taphole status screen: four columns, third one amber (flowing)
C.box("TapScreen", (CX - 0.95, CY + 0.9, 2.6), (1.55, 0.07, 1.6), dark,
      rot=(0.05, 0, 0))
tap_heights = (2, 2, 8, 2)
for col in range(4):
    for gy in range(9):
        if gy < tap_heights[col]:
            m = screen_warn if col == 2 else screen_ok
        else:
            m = dark
        C.cyl("TapDot", (CX - 1.5 + col * 0.37, CY + 0.85, 2.02 + gy * 0.145),
              0.075, 0.03, m, rot=(math.pi / 2, 0, 0), vertices=8)
for i, ox in enumerate((0.55, 1.45)):
    C.box("TrendScreen", (CX + ox, CY + 0.9, 2.6), (0.8, 0.07, 1.6), screen,
          rot=(0.05, 0, 0))
C.box("ConsoleDesk", (CX, CY + 0.35, 1.1), (3.3, 0.8, 0.12), dark)
C.box("ConsoleBody", (CX, CY + 0.6, 0.62), (3.3, 0.45, 0.88), steel_dark)
C.sphere("ConsoleBeacon", (CX - 1.85, CY - 0.75, 3.78), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.85, CY - 0.75, 3.64), 0.09, 0.14, dark, vertices=10)
C.cyl("EStop", (CX + 1.05, CY + 0.45, 1.26), 0.09, 0.12, red_mat, vertices=14)
C.box("TouchPanel", (CX - 0.55, CY + 0.3, 1.3), (0.62, 0.08, 0.48), dark,
      rot=(0.5, 0, 0), bevel_w=0.03)
C.box("TouchScreen", (CX - 0.55, CY + 0.24, 1.34), (0.52, 0.04, 0.38), screen_ok,
      rot=(0.5, 0, 0))
OX, OY = CX - 0.3, CY - 0.4
C.box("OpSeat", (OX, OY - 0.45, 0.9), (0.6, 0.16, 1.1), navy, bevel_w=0.06)
C.box("OpSeatBase", (OX, OY - 0.1, 0.65), (0.57, 0.57, 0.16), navy, bevel_w=0.04)
C.box("OpTorso", (OX, OY, 1.48), (0.54, 0.35, 0.8), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.04, 2.16), 0.16, skin)
hat = C.sphere("HardHat", (OX, OY + 0.04, 2.25), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.31, 0.31):
    seg("OpArm", (OX + sx, OY + 0.05, 1.73), (OX + sx * 0.8, OY + 0.55, 1.24),
        0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.8, OY + 0.58, 1.23), 0.065, skin, segments=10)

# ---------------------------------------------------------------- background / sides
for bx in (-11.5, 8.5, 12.0):
    C.box("BayColumn", (bx, 6.5, 5.5), (0.55, 0.55, 11.0), column_mat)
beam("CraneBeam", (-12.5, 7.5, 11.2), (12.5, 7.5, 11.2), 0.5, 0.7, yellow_mat)
# access platform + stairs on the left
C.box("DeckPlatform", (-8.9, 0.6, 3.3), (2.4, 4.6, 0.22), steel_dark, bevel_w=0.03)
for lx, ly in ((-1.0, -2.0), (1.0, -2.0), (-1.0, 2.0), (1.0, 2.0)):
    beam("DeckLeg", (-8.9 + lx, 0.6 + ly, 0.05), (-8.9 + lx, 0.6 + ly, 3.2),
         0.2, 0.2, column_mat)
for i in range(7):
    C.box("RailPost", (-10.05, -1.6 + i * 0.72, 3.95), (0.07, 0.07, 1.05), yellow_mat)
C.box("RailTop", (-10.05, 0.55, 4.48), (0.06, 4.6, 0.08), yellow_mat)
for i in range(8):
    C.box("StairStep", (-8.9, -2.4 - i * 0.02, 0.35 + i * 0.4),
          (1.1, 0.42, 0.09), steel_dark)
beam("StairRail", (-9.55, -2.4, 1.2), (-9.55, -2.55, 4.1), 0.06, 0.06, yellow_mat)
# clay / refractory drums front left
for px, py in ((-8.4, -2.6), (-7.1, -2.9)):
    C.box("Pallet", (px, py, 0.14), (1.35, 1.35, 0.16), rust_mat)
    for dx, dy in ((-0.32, -0.32), (0.32, -0.32), (-0.32, 0.32), (0.32, 0.32)):
        C.cyl("Drum", (px + dx, py + dy, 0.72), 0.29, 0.95, frame_mat, vertices=14)
        C.cyl("DrumBand", (px + dx, py + dy, 0.95), 0.3, 0.09, yellow_mat,
              vertices=14)
# big water pipe run on the right
seg("SidePipe", (7.9, 3.2, 0.5), (7.9, 3.2, 8.6), 0.34, pipe_mat, vertices=14)
seg("SidePipeTop", (7.9, 3.2, 8.6), (4.9, 3.4, 8.9), 0.34, pipe_mat, vertices=14)
C.cyl("SideValve", (7.9, 2.75, 2.2), 0.42, 0.14, red_mat,
      rot=(math.pi / 2, 0, 0), vertices=14)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(50), 0, math.radians(-30)), energy=0.65,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("TapGlowLight", (-0.6, -0.4, 3.8), color=(1.0, 0.45, 0.12),
              power=170, radius=1.0)
C.point_light("LadleGlow", (-0.6, -1.9, 2.6), color=(1.0, 0.55, 0.2),
              power=140, radius=0.8)
C.point_light("BayLight", (3.5, -6.5, 8.5), color=(0.92, 0.95, 1.0),
              power=1100, radius=0.8)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.2, 3.8),
              color=(0.9, 0.93, 1.0), power=340, radius=0.4)

C.set_camera((1.4, -21.5, 8.8), (-0.8, 0.8, 3.2), lens=34, fstop=6.0,
             focus_loc=(-0.6, 1.6, 3.1))

C.finish("copper", samples=8 if os.environ.get("PREVIEW") else 96)
