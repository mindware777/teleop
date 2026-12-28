"""Kraft pulp mill recovery boiler smelt spout deck: three spouts pour
800-850 C molten smelt (mostly Na2CO3/Na2S) into the dissolving tank
below, steam shatter jets breaking the streams up. A fixed robotic
arm hangs from a steel support frame in front of the spouts and
cleans solidified build-up off the middle spout without contacting
it, laser sensors tracking the boiler's thermal movement. The work
area is locked behind a safety fence; the operator supervises from
a touch-panel console outside the fence, watching per-spout flow.
The long steel rod once used for manual cleaning stands racked and
unused by the fence.
Run: blender -b --python smeltspout.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(28)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.22, rotation=120)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.44), rough_scale=0.55)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
boiler_mat = C.pbr("BoilerWall", (0.38, 0.40, 0.43), metallic=0.35, roughness=0.6,
                   bump=0.2, noise_scale=7.0)
boiler_dark = C.pbr("BoilerDark", (0.20, 0.21, 0.23), metallic=0.4, roughness=0.65,
                    bump=0.3, noise_scale=9.0)
rust_mat = C.pbr("Rust", (0.36, 0.21, 0.12), roughness=0.95, bump=0.5,
                 noise_scale=10.0)
hood_mat = C.pbr("SpoutHood", (0.30, 0.28, 0.25), metallic=0.4, roughness=0.6,
                 bump=0.35, noise_scale=10.0)
smelt_mat = C.pbr("MoltenSmelt", (0.72, 0.26, 0.03), roughness=0.25,
                  emission=(0.98, 0.38, 0.04), emission_strength=2.4)
smelt_hot = C.pbr("SmeltStream", (0.85, 0.42, 0.06), roughness=0.2,
                  emission=(1.0, 0.42, 0.05), emission_strength=1.9)
buildup_mat = C.pbr("SolidSmelt", (0.30, 0.20, 0.12), roughness=1.0, bump=0.6,
                    noise_scale=13.0, emission=(0.85, 0.32, 0.05),
                    emission_strength=0.45)
crust_mat = C.pbr("SmeltCrust", (0.30, 0.24, 0.17), roughness=1.0, bump=0.6,
                  noise_scale=12.0)
liquor_mat = C.pbr("GreenLiquor", (0.05, 0.16, 0.09), roughness=0.35,
                   emission=(0.04, 0.16, 0.07), emission_strength=0.25)
tank_mat = C.pbr("TankSteel", (0.28, 0.34, 0.36), metallic=0.4, roughness=0.55,
                 bump=0.25, noise_scale=8.0)
arm_mat = C.pbr("ArmOrange", (0.85, 0.36, 0.04), metallic=0.3, roughness=0.42)
suit_mat = C.pbr("ProtectiveSuit", (0.62, 0.64, 0.66), metallic=0.15, roughness=0.7,
                 bump=0.3, noise_scale=16.0)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
frame_mat = C.pbr("SupportFrame", (0.22, 0.30, 0.42), metallic=0.4, roughness=0.5)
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
screen_bad = C.pbr("ScreenRed", (0.85, 0.15, 0.08),
                   emission=(1.0, 0.2, 0.08), emission_strength=2.0)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
laser_mat = C.pbr("LaserRed", (0.9, 0.15, 0.1),
                  emission=(1.0, 0.12, 0.06), emission_strength=3.0)
steam_mat = C.pbr("Steam", (0.55, 0.57, 0.60), roughness=1.0)
spark_mat = C.pbr("Spark", (1.0, 0.6, 0.12), emission=(1.0, 0.55, 0.08),
                  emission_strength=4.0)
column_mat = C.pbr("ColumnSteel", (0.30, 0.36, 0.42), metallic=0.4, roughness=0.55)
pipe_mat = C.pbr("PipeSteel", (0.45, 0.48, 0.50), metallic=0.5, roughness=0.45)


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


# ---------------------------------------------------------------- deck floor
C.box("Ground", (0, 3.0, -0.08), (66.0, 44.0, 0.16), floor_mat)
for i in range(22):                   # hazard stripes along the fence line
    C.box("FloorStripe", (-8.0 + i * 0.78, -3.05, 0.03), (0.44, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)
for i in range(18):                   # frozen smelt spill lumps on the deck
    lump = C.sphere("DeckSpill", (-4.5 + random.uniform(-2.6, 4.6),
                                  -1.4 + random.uniform(-0.7, 1.1), 0.06),
                    random.uniform(0.08, 0.26), crust_mat, segments=8)
    lump.scale = (1.35, 0.95, 0.3)

# ---------------------------------------------------------------- recovery boiler wall (back)
C.box("BoilerWall", (-1.5, 4.6, 5.6), (15.5, 2.2, 11.2), boiler_mat, bevel_w=0.05)
# vertical waterwall tube ribs on the face
for i in range(26):
    C.cyl("WallTube", (-8.6 + i * 0.58, 3.46, 5.6), 0.11, 11.0, boiler_dark,
          vertices=8)
for bz in (2.2, 6.4, 9.6):           # horizontal buckstays
    C.box("Buckstay", (-1.5, 3.38, bz), (15.5, 0.3, 0.42), steel_dark)
# black liquor / air port rows above the spouts
for i in range(6):
    px = -6.8 + i * 2.15
    C.cyl("AirPort", (px, 3.35, 7.6), 0.34, 0.5, arm_dark,
          rot=(math.pi / 2, 0, 0), vertices=14)
    C.torus("AirPortRing", (px, 3.12, 7.6), 0.36, 0.07, rust_mat,
            rot=(math.pi / 2, 0, 0))
seg("LiquorPipe", (-8.8, 3.1, 8.9), (5.8, 3.1, 8.9), 0.22, pipe_mat, vertices=14)
for i in range(6):
    seg("LiquorDrop", (-6.8 + i * 2.15, 3.1, 8.9), (-6.8 + i * 2.15, 3.3, 8.05),
        0.09, pipe_mat, vertices=8)
# glowing furnace glimpses between ribs low on the wall
for i in range(10):
    C.box("FurnaceGlow", (-7.5 + i * 1.35, 3.44, 1.15), (0.55, 0.06, 0.9),
          smelt_mat)

# ---------------------------------------------------------------- three smelt spouts
SPOUT_X = (-4.6, -1.5, 1.6)
for si, sx in enumerate(SPOUT_X):
    # opening in the wall + hood above
    C.box("SpoutOpening", (sx, 3.42, 4.35), (1.15, 0.18, 1.25), dark)
    C.box("SpoutGlow", (sx, 3.36, 4.3), (0.85, 0.08, 0.95), smelt_hot)
    hood = C.box("SpoutHood", (sx, 2.55, 5.35), (1.7, 2.1, 0.16), hood_mat,
                 rot=(math.radians(38), 0, 0), bevel_w=0.03)
    for hx in (-0.78, 0.78):
        C.box("HoodSide", (sx + hx, 2.6, 4.75), (0.1, 1.9, 1.25), hood_mat)
    seg("HoodVent", (sx, 3.15, 5.75), (sx, 3.5, 7.0), 0.3, pipe_mat, vertices=12)
    # water-cooled trough sloping down toward the tank
    beam("SpoutTrough", (sx, 3.35, 4.15), (sx, 1.05, 3.35), 0.72, 0.18, steel_dark)
    for tx in (-0.4, 0.4):
        beam("TroughLip", (sx + tx, 3.35, 4.32), (sx + tx, 1.05, 3.52),
             0.1, 0.34, steel_dark)
    # molten smelt flowing in the trough
    beam("SmeltFlow", (sx, 3.3, 4.28), (sx, 1.1, 3.48), 0.46, 0.1, smelt_hot)
    # solidified build-up lumps (heaviest on the middle spout being cleaned)
    n_lumps = 12 if si == 1 else 6
    for i in range(n_lumps):
        t = random.uniform(0.15, 0.95)
        lump = C.sphere("BuildUp", (sx + random.uniform(-0.32, 0.32),
                                    3.3 - t * 2.2, 4.42 - t * 0.8),
                        random.uniform(0.11, 0.26), buildup_mat, segments=8)
        lump.scale = (1.15, 1.3, 0.55)
    # falling stream + shatter-jet droplets + steam where it hits liquor
    seg("SmeltStream", (sx, 1.05, 3.42), (sx, 1.0, 1.55), 0.13, smelt_hot,
        vertices=10)
    seg("ShatterJet", (sx + 0.55, 1.55, 2.5), (sx + 0.05, 1.02, 2.35), 0.07,
        pipe_mat, vertices=8)
    for i in range(16):
        C.sphere("SmeltDrop", (sx + random.uniform(-0.3, 0.3),
                               1.0 + random.uniform(-0.25, 0.25),
                               random.uniform(1.5, 3.1)),
                 random.uniform(0.03, 0.075), smelt_hot, segments=6)
    for i in range(7):
        puff = C.sphere("TankSteam", (sx + random.uniform(-0.7, 0.7),
                                      1.0 + random.uniform(-0.5, 0.5),
                                      1.75 + random.uniform(0, 0.8)),
                        random.uniform(0.18, 0.34), steam_mat, segments=10)
        puff.scale = (1.25, 1.0, 0.75)
    for i in range(10):
        C.sphere("Spark", (sx + random.uniform(-0.6, 0.6),
                           1.0 + random.uniform(-0.5, 0.5),
                           random.uniform(1.6, 2.8)),
                 random.uniform(0.02, 0.045), spark_mat, segments=6)

# ---------------------------------------------------------------- dissolving tank (below spouts)
C.box("DissolvingTank", (-1.5, 1.0, 0.72), (10.6, 3.4, 1.45), tank_mat,
      bevel_w=0.06)
C.box("TankRimF", (-1.5, -0.82, 1.52), (10.9, 0.22, 0.18), steel_dark)
C.box("TankRimB", (-1.5, 2.82, 1.52), (10.9, 0.22, 0.18), steel_dark)
for _rx in (-6.85, 3.85):
    C.box("TankRimS", (_rx, 1.0, 1.52), (0.22, 3.7, 0.18), steel_dark)
C.box("GreenLiquor", (-1.5, 1.0, 1.42), (10.2, 3.0, 0.1), liquor_mat)
for i in range(9):                    # tank stiffeners
    C.box("TankRib", (-6.2 + i * 1.18, -0.78, 0.72), (0.16, 0.14, 1.45), steel_dark)
C.box("TankStripe", (-1.5, -0.76, 1.28), (10.6, 0.05, 0.3), yellow_mat)
# vent stack + liquor outlet pipe on the right end
C.cyl("VentStack", (3.35, 2.2, 3.1), 0.42, 3.4, pipe_mat, vertices=16)
C.torus("VentRim", (3.35, 2.2, 4.82), 0.44, 0.08, steel_dark)
for i in range(5):
    puff = C.sphere("VentSteam", (3.35 + random.uniform(-0.4, 0.4),
                                  2.2 + random.uniform(-0.3, 0.3),
                                  5.05 + i * 0.42), 0.26 + i * 0.09,
                    steam_mat, segments=10)
    puff.scale = (1.2, 1.0, 0.8)
seg("LiquorOutlet", (3.9, 0.2, 0.65), (6.6, 0.2, 0.65), 0.2, pipe_mat, vertices=12)
C.cyl("OutletValve", (5.3, 0.2, 0.95), 0.3, 0.12, red_mat, vertices=12)

# ---------------------------------------------------------------- robot support frame + hanging arm
# separate steel support construction in front of the spouts
for fx in (-5.6, 2.6):
    beam("FrameColumn", (fx, -0.9, 0.05), (fx, -0.9, 7.9), 0.34, 0.34, frame_mat)
    beam("FrameBrace", (fx, -0.9, 1.2), (fx, -2.2, 0.05), 0.16, 0.16, frame_mat)
    C.box("FrameFoot", (fx, -0.9, 0.14), (0.95, 0.95, 0.24), steel_dark)
beam("FrameBeam", (-5.9, -0.9, 7.9), (2.9, -0.9, 7.9), 0.4, 0.48, frame_mat)
beam("FrameBeam2", (-5.9, -0.35, 7.55), (2.9, -0.35, 7.55), 0.2, 0.2, frame_mat)
for i in range(9):
    beam("FrameCross", (-5.5 + i * 1.0, -0.9, 7.9), (-5.5 + i * 1.0, -0.35, 7.55),
         0.1, 0.1, frame_mat)
C.box("CableTray", (-1.5, -1.28, 8.12), (8.6, 0.3, 0.14), steel_dark)
# hanging robot: base under the beam, arm reaching to the middle spout
RB = Vector((-1.5, -0.75, 7.35))
C.cyl("RobotMount", (RB.x, RB.y, 7.72), 0.52, 0.45, arm_dark, vertices=18)
C.cyl("RobotBase", tuple(RB), 0.58, 0.62, arm_mat, vertices=18)
C.sphere("RobotShoulder", (RB.x, RB.y, 6.85), 0.5, arm_dark, segments=16)
ELBOW = Vector((-2.65, 0.15, 5.55))
beam("UpperArm", (RB.x, RB.y, 6.85), tuple(ELBOW), 0.52, 0.46, arm_mat)
# protective suit sleeve over the upper arm
seg("SuitSleeve", tuple(Vector((RB.x, RB.y, 6.85)).lerp(ELBOW, 0.18)),
    tuple(Vector((RB.x, RB.y, 6.85)).lerp(ELBOW, 0.62)), 0.34, suit_mat,
    vertices=14)
C.sphere("RobotElbow", tuple(ELBOW), 0.42, arm_dark, segments=16)
WRIST = Vector((-1.85, 1.35, 4.35))
beam("Forearm", tuple(ELBOW), tuple(WRIST), 0.38, 0.34, arm_mat)
seg("SuitSleeve2", tuple(ELBOW.lerp(WRIST, 0.15)), tuple(ELBOW.lerp(WRIST, 0.55)),
    0.26, suit_mat, vertices=14)
C.sphere("RobotWrist", tuple(WRIST), 0.3, arm_dark, segments=14)
# cleaning tool held just off the middle spout build-up (non-contact)
TOOL = Vector((-1.62, 1.95, 3.95))
seg("ToolShaft", tuple(WRIST), tuple(TOOL), 0.11, steel, vertices=12)
C.box("CleaningTool", tuple(TOOL + Vector((0, 0.18, -0.05))), (0.5, 0.42, 0.16),
      steel_dark, rot=(math.radians(-20), 0, 0), bevel_w=0.03)
for i in range(5):
    seg("ToolFinger", (TOOL.x - 0.2 + i * 0.1, TOOL.y + 0.3, TOOL.z - 0.1),
        (TOOL.x - 0.2 + i * 0.1, TOOL.y + 0.62, TOOL.z - 0.32), 0.028, steel,
        vertices=6)
# on-arm camera + laser positioning sensors fanning to the spouts
C.box("ArmCamera", tuple(WRIST + Vector((0.34, -0.1, 0.28))), (0.24, 0.3, 0.24),
      dark, bevel_w=0.03)
C.cyl("CameraLens", tuple(WRIST + Vector((0.34, 0.08, 0.28))), 0.07, 0.1,
      screen, rot=(math.pi / 2, 0, 0), vertices=10)
LASER = WRIST + Vector((-0.36, -0.05, 0.3))
C.box("LaserHead", tuple(LASER), (0.26, 0.26, 0.3), dark, bevel_w=0.03)
for sx in SPOUT_X:
    seg("LaserLine", tuple(LASER), (sx, 2.2, 3.85), 0.012, laser_mat, vertices=5)
    C.sphere("LaserDot", (sx, 2.2, 3.85), 0.045, laser_mat, segments=8)
C.sphere("RobotBeacon", (RB.x + 0.62, RB.y, 7.55), 0.12, beacon, segments=12)
# cable bundle from tray down to the robot
cable_path = [(1.8, -1.28, 8.12), (-0.4, -1.25, 8.05), (RB.x + 0.3, -1.15, 7.8),
              (RB.x + 0.45, RB.y - 0.2, 6.9), tuple(ELBOW + Vector((-0.3, -0.3, 0.25))),
              tuple(WRIST + Vector((-0.25, -0.25, 0.2)))]
for a, b in zip(cable_path, cable_path[1:]):
    seg("RobotCable", a, b, 0.07, dark, vertices=8)
# cleaning / tool station docked on the left frame column
C.box("ToolStation", (-5.6, -1.75, 1.15), (1.15, 0.8, 2.1), frame_mat, bevel_w=0.04)
C.box("ToolStationScreen", (-5.6, -2.18, 1.75), (0.7, 0.05, 0.55), screen)
C.cyl("StationBeacon", (-5.6, -1.75, 2.42), 0.1, 0.2, beacon, vertices=10)

# ---------------------------------------------------------------- safety fence + gate
for i in range(11):
    C.box("FencePost", (-8.2 + i * 1.55, -3.4, 1.0), (0.09, 0.09, 2.0), yellow_mat)
C.box("FenceRailTop", (-0.45, -3.4, 1.98), (15.9, 0.06, 0.09), yellow_mat)
C.box("FenceRailMid", (-0.45, -3.4, 1.05), (15.9, 0.05, 0.07), yellow_mat)
for i in range(52):                   # mesh infill bars
    C.box("FenceBar", (-8.1 + i * 0.3, -3.4, 1.0), (0.028, 0.028, 1.9), steel_dark)
for sx in (-5.6, -0.6, 4.4):
    C.box("WarnSign", (sx, -3.5, 1.45), (1.05, 0.05, 0.75), white_mat)
    C.box("WarnSignStripe", (sx, -3.54, 1.68), (1.05, 0.04, 0.28), red_mat)
    C.box("WarnSignStripe2", (sx, -3.54, 1.24), (0.7, 0.04, 0.15), dark)
# locked gate with interlock box, right of centre
C.box("GateFrame", (3.1, -3.38, 1.0), (1.5, 0.07, 2.0), frame_mat)
C.box("GatePanel", (3.1, -3.42, 1.0), (1.3, 0.04, 1.8), steel_dark)
C.box("Interlock", (3.95, -3.55, 1.35), (0.3, 0.18, 0.5), yellow_mat, bevel_w=0.03)
C.sphere("InterlockLight", (3.95, -3.66, 1.52), 0.055, screen_ok, segments=8)
# long steel cleaning rod racked unused outside the fence
seg("ManualRod", (1.35, -3.85, 0.08), (1.8, -3.95, 2.55), 0.04, steel, vertices=8)
C.box("RodGrip", (1.46, -3.88, 0.7), (0.1, 0.1, 0.6), red_mat,
      rot=(0.17, 0, -0.18))
seg("ManualRod2", (1.05, -3.85, 0.08), (1.42, -3.95, 2.3), 0.04, steel_dark,
    vertices=8)

# ---------------------------------------------------------------- operator console outside the fence
CX, CY = 5.9, -5.7
C.box("ConsoleBack", (CX, CY + 1.0, 1.85), (3.9, 0.14, 3.1), white_mat,
      bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.09, 0.75), (3.92, 0.05, 0.42), arm_mat)
C.box("ConsoleRoof", (CX, CY + 0.3, 3.52), (4.1, 2.3, 0.14), steel_dark)
for sx in (-1.9, 1.9):
    C.box("CanopyPost", (CX + sx, CY - 0.8, 1.75), (0.13, 0.13, 3.4), steel_dark)
# per-spout flow screen: three columns, middle one amber (being cleaned)
C.box("FlowScreen", (CX - 0.95, CY + 0.9, 2.6), (1.55, 0.07, 1.6), dark,
      rot=(0.05, 0, 0))
flow_heights = (7, 4, 8)
for col in range(3):
    for gy in range(9):
        if gy < flow_heights[col]:
            m = screen_warn if col == 1 else screen_ok
        else:
            m = dark
        C.cyl("FlowDot", (CX - 1.42 + col * 0.47, CY + 0.85, 2.02 + gy * 0.145),
              0.085, 0.03, m, rot=(math.pi / 2, 0, 0), vertices=8)
for i, ox in enumerate((0.55, 1.45)):
    C.box("TrendScreen", (CX + ox, CY + 0.9, 2.6), (0.8, 0.07, 1.6), screen,
          rot=(0.05, 0, 0))
C.box("ConsoleDesk", (CX, CY + 0.35, 1.1), (3.3, 0.8, 0.12), dark)
C.box("ConsoleBody", (CX, CY + 0.6, 0.62), (3.3, 0.45, 0.88), steel_dark)
C.sphere("ConsoleBeacon", (CX - 1.85, CY - 0.75, 3.78), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.85, CY - 0.75, 3.64), 0.09, 0.14, dark, vertices=10)
C.cyl("EStop", (CX + 1.05, CY + 0.45, 1.26), 0.09, 0.12, red_mat, vertices=14)
# touch panel on the desk (robot operated from outside the fence)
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
# access platform + stairs on the left, up to spout-deck level
C.box("DeckPlatform", (-8.6, 0.6, 3.3), (2.6, 4.6, 0.22), steel_dark, bevel_w=0.03)
for lx, ly in ((-1.1, -2.0), (1.1, -2.0), (-1.1, 2.0), (1.1, 2.0)):
    beam("DeckLeg", (-8.6 + lx, 0.6 + ly, 0.05), (-8.6 + lx, 0.6 + ly, 3.2),
         0.2, 0.2, column_mat)
for i in range(7):
    C.box("RailPost", (-9.85, -1.6 + i * 0.72, 3.95), (0.07, 0.07, 1.05), yellow_mat)
C.box("RailTop", (-9.85, 0.55, 4.48), (0.06, 4.6, 0.08), yellow_mat)
for i in range(8):
    C.box("StairStep", (-8.6, -2.4 - i * 0.02, 0.35 + i * 0.4),
          (1.1, 0.42, 0.09), steel_dark)
beam("StairRail", (-9.25, -2.4, 1.2), (-9.25, -2.55, 4.1), 0.06, 0.06, yellow_mat)
# chemical drums + pallet front left
for px, py in ((-8.4, -2.6), (-7.1, -2.9)):
    C.box("Pallet", (px, py, 0.14), (1.35, 1.35, 0.16), rust_mat)
    for dx, dy in ((-0.32, -0.32), (0.32, -0.32), (-0.32, 0.32), (0.32, 0.32)):
        C.cyl("Drum", (px + dx, py + dy, 0.72), 0.29, 0.95, frame_mat, vertices=14)
        C.cyl("DrumBand", (px + dx, py + dy, 0.95), 0.3, 0.09, yellow_mat,
              vertices=14)
# big liquor pipe run on the right
seg("SidePipe", (7.6, 3.2, 0.5), (7.6, 3.2, 8.6), 0.34, pipe_mat, vertices=14)
seg("SidePipeTop", (7.6, 3.2, 8.6), (4.6, 3.4, 8.9), 0.34, pipe_mat, vertices=14)
C.cyl("SideValve", (7.6, 2.75, 2.2), 0.42, 0.14, red_mat,
      rot=(math.pi / 2, 0, 0), vertices=14)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(50), 0, math.radians(-30)), energy=0.65,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("SpoutGlowLight", (-1.5, -0.6, 4.4), color=(1.0, 0.45, 0.12),
              power=950, radius=1.0)
C.point_light("TankGlow", (-1.5, -1.8, 2.6), color=(1.0, 0.55, 0.2),
              power=650, radius=0.8)
C.point_light("BayLight", (3.5, -6.5, 8.5), color=(0.92, 0.95, 1.0),
              power=1100, radius=0.8)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.2, 3.8),
              color=(0.9, 0.93, 1.0), power=340, radius=0.4)

C.set_camera((1.2, -21.5, 8.8), (-0.6, 0.8, 3.4), lens=34, fstop=6.0,
             focus_loc=(-1.5, 1.4, 3.9))

C.finish("smeltspout", samples=8 if os.environ.get("PREVIEW") else 96)
