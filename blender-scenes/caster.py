"""Continuous caster ladle area: a ladle full of ~1550 C liquid steel sits
on the turret above the tundish. A fixed 6-axis robot arm inside a fenced
cell grips the refractory ladle shroud and holds it tight against the
ladle slide-gate nozzle while steel streams through it into the tundish;
a stereo camera on a pole measures the ladle position (which wanders
+/-250 mm) and laser lines mark the targets. Probe lance, powder shovel
and spare shrouds wait on the tool rack. The operator starts sequences
from an HMI console outside the fence. The manual shroud manipulator arm
once pushed by an operator next to the liquid steel stands racked unused.
Run: blender -b --python caster.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(30)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.22, rotation=120)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.44), rough_scale=0.55)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
ladle_mat = C.pbr("LadleSteel", (0.34, 0.30, 0.27), metallic=0.45, roughness=0.6,
                  bump=0.3, noise_scale=8.0)
refractory = C.pbr("Refractory", (0.52, 0.46, 0.38), roughness=0.95, bump=0.4,
                   noise_scale=10.0)
shroud_mat = C.pbr("ShroudRefractory", (0.62, 0.55, 0.45), roughness=0.9,
                   bump=0.35, noise_scale=12.0)
molten = C.pbr("MoltenSteel", (0.55, 0.22, 0.02), roughness=0.3,
               emission=(1.0, 0.42, 0.05), emission_strength=1.35)
molten_hot = C.pbr("SteelStream", (0.65, 0.30, 0.03), roughness=0.25,
                   emission=(1.0, 0.5, 0.08), emission_strength=1.6)
crust_mat = C.pbr("PowderCrust", (0.30, 0.24, 0.18), roughness=1.0, bump=0.5,
                  noise_scale=12.0, emission=(0.9, 0.35, 0.05),
                  emission_strength=0.3)
powder_mat = C.pbr("TundishPowder", (0.72, 0.66, 0.55), roughness=1.0,
                   bump=0.4, noise_scale=14.0)
arm_mat = C.pbr("ArmOrange", (0.85, 0.36, 0.04), metallic=0.3, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
suit_mat = C.pbr("RoboSuit", (0.68, 0.66, 0.60), metallic=0.35, roughness=0.55,
                 bump=0.3, noise_scale=16.0)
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
turret_mat = C.pbr("TurretSteel", (0.28, 0.34, 0.40), metallic=0.45, roughness=0.5)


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


# ---------------------------------------------------------------- casting platform
C.box("Ground", (0, 3.0, -0.08), (66.0, 44.0, 0.16), floor_mat)
for i in range(22):
    C.box("FloorStripe", (-8.0 + i * 0.78, -3.05, 0.03), (0.44, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)
# tundish car rails
for ry in (0.55, 2.35):
    C.box("TundishRail", (-1.5, ry, 0.09), (15.0, 0.16, 0.18), steel_dark)
for i in range(18):
    C.box("RailTie", (-8.2 + i * 0.85, 1.45, 0.03), (0.34, 2.3, 0.06), steel_dark)
for i in range(14):                   # frozen steel splash on the deck
    lump = C.sphere("DeckSplash", (-4.0 + random.uniform(-3.5, 5.5),
                                   random.uniform(-1.2, 0.4), 0.06),
                    random.uniform(0.08, 0.24), crust_mat, segments=8)
    lump.scale = (1.35, 0.95, 0.3)

# ---------------------------------------------------------------- ladle turret (back)
# turret column + rotating arm carrying two ladles
C.cyl("TurretColumn", (2.6, 4.6, 2.6), 1.05, 5.2, turret_mat, vertices=20)
C.cyl("TurretSlew", (2.6, 4.6, 5.35), 1.35, 0.55, steel_dark, vertices=20)
beam("TurretArm", (-2.4, 3.4, 6.15), (6.4, 5.4, 6.15), 0.85, 0.7, turret_mat)
C.box("TurretCounterweight", (6.9, 5.55, 5.5), (1.3, 1.3, 2.0), steel_dark,
      bevel_w=0.05)


def ladle(cx, cy, cz, active):
    """Refractory-lined steel ladle hanging in the turret fork."""
    C.cyl("LadleShell", (cx, cy, cz), 1.85, 3.1, ladle_mat, vertices=26)
    C.torus("LadleRim", (cx, cy, cz + 1.56), 1.87, 0.13, steel_dark)
    C.cyl("LadleLining", (cx, cy, cz + 1.42), 1.68, 0.22, refractory, vertices=26)
    if active:
        C.cyl("LadleSteelTop", (cx, cy, cz + 1.34), 1.6, 0.12, molten, vertices=26)
        for i in range(9):
            lump = C.sphere("LadleSlagCrust",
                            (cx + random.uniform(-1.25, 1.25),
                             cy + random.uniform(-1.1, 1.1), cz + 1.42),
                            random.uniform(0.14, 0.3), crust_mat, segments=8)
            lump.scale = (1.2, 1.0, 0.35)
    else:
        C.cyl("LadleEmptyInner", (cx, cy, cz + 1.36), 1.6, 0.1, dark, vertices=26)
    for sx in (-2.05, 2.05):          # trunnion pins in the fork
        C.cyl("Trunnion", (cx + sx, cy, cz + 0.75), 0.26, 0.55, steel,
              rot=(0, 0, math.pi / 2), vertices=12)
    for i in range(6):                # vertical stiffener ribs
        ang = i * math.pi / 3
        C.box("LadleRib", (cx + 1.88 * math.cos(ang), cy + 1.88 * math.sin(ang),
                           cz - 0.2), (0.16, 0.16, 2.5), steel_dark,
              rot=(0, 0, ang))
    # slide gate + collector nozzle under the ladle
    C.box("SlideGate", (cx, cy, cz - 1.72), (0.95, 0.95, 0.34), steel_dark,
          bevel_w=0.04)
    C.cyl("CollectorNozzle", (cx, cy, cz - 2.05), 0.21, 0.42, refractory,
          vertices=14)
    # slide-gate hydraulic cylinder the robot inserts on the charging side
    seg("GateCylinder", (cx + 0.55, cy, cz - 1.72), (cx + 1.45, cy, cz - 1.72),
        0.17, frame_mat, vertices=12)
    # vision targets on the ladle shell
    for tx, tz in ((-1.2, 0.9), (1.2, 0.9), (0.0, -0.9)):
        C.box("VisionTarget", (cx + tx, cy - 1.86, cz + tz), (0.34, 0.05, 0.34),
              white_mat)
        C.cyl("TargetDot", (cx + tx, cy - 1.9, cz + tz), 0.09, 0.03, red_mat,
              rot=(math.pi / 2, 0, 0), vertices=10)


LX, LY, LZ = -1.6, 2.9, 6.6            # casting ladle over the tundish
ladle(LX, LY, LZ, active=True)
ladle(5.6, 4.9, 6.6, active=False)    # next ladle waiting on the turret
# turret fork arms under the casting ladle
for sx in (-2.05, 2.05):
    beam("TurretFork", (LX + sx, LY, LZ + 0.75), (LX + sx, LY + 1.6, 6.15),
         0.4, 0.45, turret_mat)

# ---------------------------------------------------------------- tundish below the ladle
TX, TY = -1.6, 1.45
C.box("TundishCar", (TX, TY, 0.55), (7.6, 2.5, 0.55), steel_dark, bevel_w=0.04)
for wx in (-3.2, 3.2):
    for wy in (-0.9, 0.9):
        C.cyl("CarWheel", (TX + wx, TY + wy, 0.38), 0.38, 0.2, dark,
              rot=(math.pi / 2, 0, 0), vertices=16)
C.box("TundishShell", (TX, TY, 1.75), (7.2, 2.1, 1.85), ladle_mat, bevel_w=0.06)
for rim_y in (-1.12, 1.12):
    C.box("TundishRim", (TX, TY + rim_y, 2.72), (7.45, 0.18, 0.16), steel_dark)
for rim_x in (-3.65, 3.65):
    C.box("TundishRimEnd", (TX + rim_x, TY, 2.72), (0.18, 2.35, 0.16), steel_dark)
C.box("TundishLining", (TX, TY, 2.56), (6.8, 1.75, 0.16), refractory)
C.box("TundishSteel", (TX, TY, 2.68), (6.55, 1.55, 0.12), molten)
C.box("TundishStripe", (TX, TY - 1.07, 1.95), (7.25, 0.05, 0.4), arm_mat)
for i in range(7):
    C.box("TundishRib", (TX - 3.0 + i * 1.0, TY - 1.06, 1.6), (0.18, 0.08, 1.5), steel_dark)
for i in range(16):                   # tundish powder cover, broken by the stream
    px = TX + random.uniform(-3.1, 3.1)
    if abs(px - LX) < 0.75:
        continue
    lump = C.sphere("PowderCover", (px, TY + random.uniform(-0.6, 0.6), 2.78),
                    random.uniform(0.16, 0.34), powder_mat, segments=8)
    lump.scale = (1.3, 1.0, 0.32)
for i in range(10):
    lump = C.sphere("TundishCrust", (TX + random.uniform(-3.0, 3.0),
                                     TY + random.uniform(-0.65, 0.65), 2.77),
                    random.uniform(0.1, 0.22), crust_mat, segments=8)
    lump.scale = (1.2, 1.0, 0.3)
# submerged entry nozzle + mold under the tundish centre, glowing slab below
C.cyl("SEN", (TX + 1.8, TY, 0.95), 0.17, 0.9, refractory, vertices=12)
C.box("Mold", (TX + 1.8, TY, 0.62), (1.7, 0.85, 0.5), frame_mat, bevel_w=0.04)
C.box("SlabGlow", (TX + 1.8, TY, 0.28), (1.45, 0.55, 0.3), molten_hot)
for i in range(6):
    puff = C.sphere("TundishFume", (LX + 0.85 + random.uniform(-0.4, 0.4),
                                    TY + 0.9 + random.uniform(-0.3, 0.3),
                                    3.6 + i * 0.4), 0.15 + i * 0.045,
                    fume_mat, segments=10)
    puff.scale = (1.25, 1.0, 0.8)

# ---------------------------------------------------------------- shroud + steel stream
# refractory shroud from the collector nozzle down into the tundish bath
SH_TOP = Vector((LX, LY, LZ - 2.28))
SH_BOT = Vector((LX, TY + 0.55, 2.45))
seg("LadleShroud", tuple(SH_BOT), tuple(SH_TOP), 0.23, shroud_mat, vertices=16)
C.torus("ShroudBayonet", tuple(SH_TOP + Vector((0, 0, -0.18))), 0.24, 0.07,
        steel_dark)
seg("ShroudGlow", tuple(SH_TOP + Vector((0, 0, -0.55))),
    tuple(SH_TOP + Vector((0, 0, -0.05))), 0.2, molten_hot, vertices=14)
# argon sealing hose to the shroud head
hose = [tuple(SH_TOP + Vector((0.28, -0.1, -0.2))), (0.4, 1.9, 4.4),
        (2.6, 1.2, 2.6), (4.6, 0.4, 1.2)]
for a, b in zip(hose, hose[1:]):
    seg("ArgonHose", a, b, 0.045, frame_mat, vertices=8)
for i in range(18):
    C.sphere("SteelDrop", (LX + random.uniform(-0.5, 0.5),
                           TY + random.uniform(-0.2, 1.0),
                           random.uniform(2.6, 4.2)),
             random.uniform(0.03, 0.07), molten_hot, segments=6)
for i in range(12):
    C.sphere("Spark", (LX + random.uniform(-0.9, 0.9),
                       TY + random.uniform(-0.3, 1.2),
                       random.uniform(2.8, 4.5)),
             random.uniform(0.02, 0.045), spark_mat, segments=6)

# ---------------------------------------------------------------- fixed robot arm in fenced cell
RB = Vector((2.35, 0.55, 0.0))         # pedestal right of the tundish
C.cyl("RobotPedestal", (RB.x, RB.y, 0.6), 0.75, 1.2, steel_dark, vertices=20)
C.box("PedestalFoot", (RB.x, RB.y, 0.1), (2.0, 2.0, 0.2), steel_dark)
C.cyl("RobotBase", (RB.x, RB.y, 1.55), 0.6, 0.75, arm_mat, vertices=20)
C.sphere("RobotShoulder", (RB.x, RB.y, 2.2), 0.52, arm_dark, segments=16)
ELBOW = Vector((1.35, 1.15, 4.35))
beam("UpperArm", (RB.x, RB.y, 2.2), tuple(ELBOW), 0.56, 0.5, arm_mat)
seg("SuitSleeve", tuple(Vector((RB.x, RB.y, 2.2)).lerp(ELBOW, 0.15)),
    tuple(Vector((RB.x, RB.y, 2.2)).lerp(ELBOW, 0.5)), 0.38, suit_mat,
    vertices=14)
C.sphere("RobotElbow", tuple(ELBOW), 0.45, arm_dark, segments=16)
WRIST = Vector((-0.55, 1.95, 3.95))
beam("Forearm", tuple(ELBOW), tuple(WRIST), 0.42, 0.38, arm_mat)
seg("SuitSleeve2", tuple(ELBOW.lerp(WRIST, 0.12)), tuple(ELBOW.lerp(WRIST, 0.45)),
    0.3, suit_mat, vertices=14)
C.sphere("RobotWrist", tuple(WRIST), 0.32, arm_dark, segments=14)
# tool changer + gripper clamped on the shroud, holding it tight (800 N class)
C.cyl("ToolChanger", tuple(WRIST + Vector((-0.3, 0.08, -0.02))), 0.2, 0.3,
      steel, rot=(0, math.pi / 2.4, 0), vertices=14)
GRIP = Vector((LX + 0.05, TY + 0.72, 3.72))
beam("GripperArm", tuple(WRIST), tuple(GRIP + Vector((0.35, -0.1, 0.1))),
     0.26, 0.3, arm_dark)
C.torus("ShroudClamp", tuple(GRIP), 0.27, 0.09, arm_dark)
C.box("ClampJaw", tuple(GRIP + Vector((0.32, -0.08, 0))), (0.34, 0.3, 0.42),
      arm_dark, bevel_w=0.04)
C.sphere("RobotBeacon", (RB.x + 0.7, RB.y - 0.45, 2.05), 0.12, beacon, segments=12)
cable = [(RB.x + 0.52, RB.y - 0.48, 1.3), (RB.x + 0.36, RB.y - 0.32, 2.8),
         tuple(ELBOW + Vector((0.36, -0.32, 0.22))),
         tuple(WRIST + Vector((0.3, -0.3, 0.2)))]
for a, b in zip(cable, cable[1:]):
    seg("RobotCable", a, b, 0.07, dark, vertices=8)

# stereo camera pole measuring the ladle position (+/-250 mm wander)
CAM = Vector((3.6, -0.9, 3.6))
beam("CameraPole", (3.6, -0.9, 0.05), tuple(CAM), 0.16, 0.16, steel_dark)
C.box("StereoHead", tuple(CAM), (0.95, 0.34, 0.34), dark, bevel_w=0.04)
for sx in (-0.3, 0.3):
    C.cyl("StereoLens", tuple(CAM + Vector((sx, 0.22, 0))), 0.1, 0.14, screen,
          rot=(math.pi / 2, 0, 0), vertices=12)
for tx, tz in ((-1.2, 0.9), (1.2, 0.9), (0.0, -0.9)):
    tgt = (LX + tx, LY - 1.92, LZ + tz)
    seg("LaserLine", tuple(CAM + Vector((0, 0.2, 0))), tgt, 0.01, laser_mat,
        vertices=5)
    C.sphere("LaserDot", tgt, 0.045, laser_mat, segments=8)

# ---------------------------------------------------------------- tool rack
RX, RY = 5.6, 1.9
C.box("ToolRack", (RX, RY, 1.0), (2.7, 1.15, 0.16), steel_dark, bevel_w=0.03)
for lx, ly in ((-1.2, -0.45), (1.2, -0.45), (-1.2, 0.45), (1.2, 0.45)):
    beam("RackLeg", (RX + lx, RY + ly, 0.05), (RX + lx, RY + ly, 0.95),
         0.14, 0.14, steel_dark)
# temperature / sampling probe lance with disposable cartridge
seg("ProbeLance", (RX - 1.2, RY + 0.32, 1.42), (RX + 0.75, RY + 0.32, 1.42),
    0.06, steel, vertices=10)
C.cyl("ProbeCartridge", (RX + 0.95, RY + 0.32, 1.42), 0.11, 0.42, refractory,
      rot=(0, 0, math.pi / 2), vertices=12)
C.box("ProbeHead", (RX - 1.28, RY + 0.32, 1.42), (0.3, 0.26, 0.26), arm_dark,
      bevel_w=0.03)
# oxygen lancing tool for a stuck slide gate
seg("O2Lance", (RX - 1.2, RY - 0.05, 1.3), (RX + 1.05, RY - 0.05, 1.3),
    0.045, steel_dark, vertices=8)
C.cyl("O2LanceTip", (RX + 1.18, RY - 0.05, 1.3), 0.07, 0.24, molten_hot,
      rot=(0, 0, math.pi / 2), vertices=10)
# tundish powder shovel + powder bags
beam("PowderShovel", (RX - 0.9, RY - 0.38, 1.24), (RX + 0.35, RY - 0.38, 1.24),
     0.1, 0.1, steel)
C.box("ShovelBlade", (RX + 0.72, RY - 0.38, 1.26), (0.62, 0.52, 0.1), steel_dark,
      bevel_w=0.03)
lump = C.sphere("ShovelPowder", (RX + 0.72, RY - 0.38, 1.36), 0.26, powder_mat,
                segments=10)
lump.scale = (1.15, 0.95, 0.45)
for px, py in ((6.9, 0.55), (6.15, 0.4)):
    C.box("PowderBag", (px, py, 0.42), (0.72, 0.5, 0.8), powder_mat, bevel_w=0.09)
    C.box("BagStripe", (px, py - 0.26, 0.58), (0.72, 0.03, 0.22), frame_mat)
# spare shrouds standing in a rack
for i in range(3):
    sx = 4.35 + i * 0.62
    seg("SpareShroud", (sx, 3.15, 0.12), (sx + 0.18, 3.4, 2.35), 0.16, shroud_mat,
        vertices=14)
    C.torus("SpareShroudRing", (sx + 0.17, 3.39, 2.2), 0.2, 0.055, steel_dark)
C.box("ShroudRackBar", (4.97, 3.32, 1.35), (1.85, 0.09, 0.09), steel_dark)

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
# manual shroud manipulator arm racked unused outside the fence
seg("ManualManipulator", (-2.6, -3.9, 0.1), (-2.05, -4.0, 2.9), 0.07, steel_dark,
    vertices=10)
C.box("ManualCounterweight", (-2.68, -3.88, 0.55), (0.42, 0.42, 0.7), steel_dark,
      bevel_w=0.04)
C.torus("ManualClamp", (-2.0, -4.02, 3.0), 0.24, 0.06, steel_dark)
C.box("ManualHandle", (-2.42, -3.98, 1.5), (0.09, 0.09, 0.7), red_mat,
      rot=(0.12, 0, -0.19))

# ---------------------------------------------------------------- operator HMI console outside the fence
CX, CY = 6.1, -5.8
C.box("ConsoleBack", (CX, CY + 1.0, 1.85), (3.9, 0.14, 3.1), white_mat, bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.09, 0.75), (3.92, 0.05, 0.42), arm_mat)
C.box("ConsoleRoof", (CX, CY + 0.3, 3.52), (4.1, 2.3, 0.14), steel_dark)
for sx in (-1.9, 1.9):
    C.box("CanopyPost", (CX + sx, CY - 0.8, 1.75), (0.13, 0.13, 3.4), steel_dark)
# alignment screen: crosshair target with the nozzle dot centred (green)
C.box("AlignScreen", (CX - 0.95, CY + 0.9, 2.6), (1.55, 0.07, 1.6), dark,
      rot=(0.05, 0, 0))
for i in range(5):
    C.box("AlignGridV", (CX - 1.55 + i * 0.3, CY + 0.85, 2.6), (0.025, 0.03, 1.35),
          screen)
    C.box("AlignGridH", (CX - 0.95, CY + 0.85, 1.98 + i * 0.31), (1.3, 0.03, 0.025),
          screen)
C.torus("AlignRing", (CX - 0.95, CY + 0.84, 2.6), 0.3, 0.035, screen_ok,
        rot=(math.pi / 2, 0, 0))
C.cyl("AlignDot", (CX - 0.95, CY + 0.84, 2.6), 0.09, 0.04, screen_ok,
      rot=(math.pi / 2, 0, 0), vertices=12)
for i, ox in enumerate((0.55, 1.45)):
    C.box("TrendScreen", (CX + ox, CY + 0.9, 2.6), (0.8, 0.07, 1.6), screen,
          rot=(0.05, 0, 0))
    for gy in range(4):
        C.box("TrendBar", (CX + ox - 0.22 + (gy % 2) * 0.44, CY + 0.85,
                           2.15 + gy * 0.32), (0.34, 0.03, 0.16),
              screen_warn if gy == 3 else screen_ok)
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
C.box("CraneHookBlock", (-4.5, 7.5, 9.6), (0.7, 0.7, 1.1), steel_dark)
seg("CraneCable", (-4.5, 7.5, 11.0), (-4.5, 7.5, 10.15), 0.035, dark, vertices=8)
# preheat station for the next tundish, left side
C.box("PreheatHood", (-8.6, 2.2, 3.1), (3.4, 2.2, 0.5), steel_dark, bevel_w=0.05)
for lx, ly in ((-1.5, -0.9), (1.5, -0.9), (-1.5, 0.9), (1.5, 0.9)):
    beam("PreheatLeg", (-8.6 + lx, 2.2 + ly, 0.05), (-8.6 + lx, 2.2 + ly, 2.9),
         0.18, 0.18, column_mat)
C.box("SpareTundish", (-8.6, 2.2, 1.55), (3.6, 1.7, 1.5), ladle_mat, bevel_w=0.05)
for i in range(4):
    seg("PreheatBurner", (-9.9 + i * 0.9, 2.2, 2.85), (-9.9 + i * 0.9, 2.2, 2.35),
        0.09, pipe_mat, vertices=10)
    C.sphere("BurnerFlame", (-9.9 + i * 0.9, 2.2, 2.28), 0.13, molten_hot,
             segments=10)
seg("GasPipe", (-10.6, 3.4, 0.5), (-10.6, 3.4, 3.4), 0.16, pipe_mat, vertices=12)
seg("GasPipeTop", (-10.6, 3.4, 3.4), (-8.6, 2.6, 3.4), 0.16, pipe_mat, vertices=12)
# sample / probe cartridge drums front left
for px, py in ((-8.4, -2.6), (-7.1, -2.9)):
    C.box("Pallet", (px, py, 0.14), (1.35, 1.35, 0.16), steel_dark)
    for dx, dy in ((-0.32, -0.32), (0.32, -0.32), (-0.32, 0.32), (0.32, 0.32)):
        C.cyl("Drum", (px + dx, py + dy, 0.72), 0.29, 0.95, frame_mat, vertices=14)
        C.cyl("DrumBand", (px + dx, py + dy, 0.95), 0.3, 0.09, yellow_mat,
              vertices=14)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(50), 0, math.radians(-30)), energy=0.65,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("TundishGlow", (-1.6, -0.6, 4.2), color=(1.0, 0.48, 0.12),
              power=200, radius=1.0)
C.point_light("LadleGlow", (-1.6, -0.2, 7.6), color=(1.0, 0.55, 0.2),
              power=150, radius=0.9)
C.point_light("BayLight", (3.5, -6.5, 8.5), color=(0.92, 0.95, 1.0),
              power=1100, radius=0.8)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.2, 3.8),
              color=(0.9, 0.93, 1.0), power=340, radius=0.4)

C.set_camera((1.4, -21.5, 8.8), (-0.8, 0.8, 3.4), lens=34, fstop=6.0,
             focus_loc=(-1.2, 1.8, 3.6))

C.finish("caster", samples=8 if os.environ.get("PREVIEW") else 96)
