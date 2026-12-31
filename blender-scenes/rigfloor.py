"""Land drilling rig floor (Permian style): three fixed six-axis robot arms
work the red zone while nobody stands on the drill floor. L1 (left, on a
floor track) tails and stabs the ~900 kg drill-pipe stand hanging from the
top drive, L2 (right) holds the mud bucket and dope brush at the connection,
and U1 up on the monkey board handles stands in the fingerboard rack like a
derrickhand. The iron roughneck waits beside the rotary table. The driller
supervises from a cabin outside the red-zone gate, screens showing the pipe
and arm states; manual tongs hang racked and unused by the gate. Desert pad,
catwalk with horizontal pipe, mud tanks and a pumpjack behind.
Run: blender -b --python rigfloor.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(31)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.62, rotation=35)

# ---------------------------------------------------------------- materials
ground_mat = C.tex_pbr("GroundDry", "dry_ground_01", repeat=14.0,
                       tint=(0.74, 0.63, 0.48), rough_scale=0.9)
plate_mat = C.tex_pbr("FloorPlate", "metal_plate", repeat=6.0, metallic=0.35,
                      tint=(0.46, 0.48, 0.51), rough_scale=0.6)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
pipe_mat = C.pbr("PipeSteel", (0.42, 0.44, 0.46), metallic=0.55, roughness=0.42)
pipe_rust = C.pbr("PipeRust", (0.45, 0.32, 0.22), metallic=0.3, roughness=0.7,
                  bump=0.3, noise_scale=10.0)
mast_mat = C.pbr("MastSteel", (0.62, 0.64, 0.66), metallic=0.4, roughness=0.5)
arm_mat = C.pbr("ArmRed", (0.78, 0.17, 0.08), metallic=0.3, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
white_mat = C.pbr("CabinWhite", (0.82, 0.84, 0.86), metallic=0.15, roughness=0.5)
frame_mat = C.pbr("RigBlue", (0.16, 0.30, 0.48), metallic=0.4, roughness=0.5)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
redzone_mat = C.pbr("RedZone", (0.62, 0.10, 0.08), roughness=0.85)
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
mud_mat = C.pbr("Mud", (0.30, 0.24, 0.18), roughness=0.35)
tank_mat = C.pbr("TankSteel", (0.55, 0.58, 0.55), metallic=0.35, roughness=0.55)
rock_mat = C.pbr("DesertRock", (0.55, 0.46, 0.36), roughness=1.0, bump=0.4,
                 noise_scale=9.0)
shrub_mat = C.pbr("Shrub", (0.32, 0.36, 0.20), roughness=1.0)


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


# ---------------------------------------------------------------- desert pad
C.box("Ground", (0, 6.0, -0.08), (90.0, 64.0, 0.16), ground_mat)
C.box("GravelPad", (0, 0.5, 0.02), (30.0, 19.0, 0.06),
      C.pbr("Gravel", (0.27, 0.24, 0.20), roughness=1.0, bump=0.35, noise_scale=18.0))
for i in range(46):                    # scattered desert rocks / shrubs
    x = random.uniform(-26, 26)
    y = random.uniform(-11, 22)
    if abs(x) < 13 and -8 < y < 9:
        continue
    if i % 3 == 0:
        lump = C.sphere("Shrub", (x, y, 0.22), random.uniform(0.3, 0.55),
                        shrub_mat, segments=8)
        lump.scale = (1.3, 1.1, 0.55)
    else:
        lump = C.sphere("Rock", (x, y, 0.1), random.uniform(0.14, 0.4),
                        rock_mat, segments=8)
        lump.scale = (1.25, 1.0, 0.55)

FLOOR_Z = 1.7                          # drill floor deck height
# substructure + deck
C.box("Substructure", (0, 1.4, FLOOR_Z - 0.85), (13.5, 8.6, 1.7), steel_dark,
      bevel_w=0.05)
C.box("DrillFloor", (0, 1.4, FLOOR_Z + 0.06), (14.2, 9.2, 0.14), plate_mat)
for sx in (-6.4, 6.4):                 # access stairs both sides
    for i in range(6):
        C.box("Stair", (sx + (0.55 if sx > 0 else -0.55) * (i / 5.0) * 2.2,
                        -3.6 - i * 0.0, 0.3 + i * 0.28),
              (1.1, 0.5, 0.09), steel_dark)
# red zone painted on the deck around well centre
C.box("RedZonePaint", (0, 0.9, FLOOR_Z + 0.145), (8.6, 5.6, 0.03), redzone_mat)
C.box("RedZoneInner", (0, 0.9, FLOOR_Z + 0.16), (7.9, 4.9, 0.03), plate_mat)
for i in range(16):                    # hazard stripe at the gate line
    C.box("GateStripe", (-6.8 + i * 0.9, -3.05, FLOOR_Z + 0.15),
          (0.5, 0.34, 0.035), yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- mast / derrick
MAST_Y = 3.4
leg_base = [(-4.6, 1.2), (4.6, 1.2), (-4.6, 5.6), (4.6, 5.6)]
leg_top = [(-1.7, 2.3), (1.7, 2.3), (-1.7, 4.5), (1.7, 4.5)]
for (bx, by), (tx, ty) in zip(leg_base, leg_top):
    beam("MastLeg", (bx, by, FLOOR_Z), (tx, ty, 14.6), 0.34, 0.34, mast_mat)
for lvl in range(6):                   # lattice rings + diagonals, front face
    t0, t1 = lvl / 6.0, (lvl + 1) / 6.0
    z0 = FLOOR_Z + t0 * 12.9
    z1 = FLOOR_Z + t1 * 12.9
    x0 = 4.6 + t0 * (1.7 - 4.6)
    x1 = 4.6 + t1 * (1.7 - 4.6)
    y0 = 1.2 + t0 * (2.3 - 1.2)
    y1 = 1.2 + t1 * (2.3 - 1.2)
    seg("MastRing", (-x0, y0, z0), (x0, y0, z0), 0.09, mast_mat, vertices=8)
    seg("MastDiag", (-x0, y0, z0), (x1, y1, z1), 0.06, steel_dark, vertices=6)
    seg("MastDiag", (x0, y0, z0), (-x1, y1, z1), 0.06, steel_dark, vertices=6)
    seg("MastSide", (-x0, y0, z0), (-x0, 5.6 + t0 * (4.5 - 5.6), z0), 0.07,
        mast_mat, vertices=6)
    seg("MastSide", (x0, y0, z0), (x0, 5.6 + t0 * (4.5 - 5.6), z0), 0.07,
        mast_mat, vertices=6)
C.box("CrownBlock", (0, MAST_Y, 14.85), (3.4, 2.4, 0.55), steel_dark, bevel_w=0.05)
C.box("MastSign", (0, 1.55, 12.6), (3.2, 0.08, 0.85), frame_mat)
C.box("MastSignStripe", (0, 1.5, 12.6), (2.5, 0.05, 0.3), white_mat)

# top drive + travelling block hanging over well centre
WELL = Vector((0.0, 1.1, FLOOR_Z))
for sx in (-0.55, 0.55):
    seg("DrillLine", (sx, MAST_Y - 0.6, 14.6), (sx, 1.5, 10.6), 0.045, dark,
        vertices=6)
C.box("TravellingBlock", (0, 1.35, 10.35), (1.15, 0.85, 1.15), yellow_mat,
      bevel_w=0.06)
C.box("TopDrive", (0, 1.15, 9.35), (1.35, 1.05, 1.5), frame_mat, bevel_w=0.07)
C.cyl("TopDriveMotor", (0.85, 1.15, 9.6), 0.34, 0.95, steel_dark,
      rot=(0, 0, math.pi / 2), vertices=14)
for sx in (-0.95, 0.95):               # elevator bails
    seg("Bail", (sx, 1.15, 9.9), (sx * 0.42, 1.1, 7.55), 0.07, steel_dark,
        vertices=8)
C.torus("Elevator", (0, 1.1, 7.45), 0.34, 0.13, steel_dark)

# the stand being connected: vertical pipe from rotary table to elevator
seg("StandPipe", (0, 1.1, FLOOR_Z + 0.1), (0, 1.1, 8.65), 0.20, pipe_mat,
    vertices=16)
for z in (3.1, 5.6):                   # tool joints
    C.cyl("ToolJoint", (0, 1.1, z), 0.23, 0.5, pipe_rust, vertices=14)
C.cyl("RotaryTable", (0, 1.1, FLOOR_Z + 0.22), 0.85, 0.3, steel_dark,
      vertices=20)
C.cyl("KellyBushing", (0, 1.1, FLOOR_Z + 0.42), 0.42, 0.22, yellow_mat,
      vertices=12)
# stump below the connection, mud on the deck
seg("StumpPipe", (0, 1.1, FLOOR_Z), (0, 1.1, FLOOR_Z + 0.75), 0.19, pipe_rust,
    vertices=14)
for i in range(10):
    lump = C.sphere("MudSplatter", (random.uniform(-2.4, 2.4),
                                    random.uniform(-0.6, 2.6), FLOOR_Z + 0.18),
                    random.uniform(0.12, 0.3), mud_mat, segments=8)
    lump.scale = (1.3, 1.0, 0.28)

# fingerboard rack of stands, left inside the mast
for i in range(5):
    px = -5.6 + i * 0.62
    seg("RackedStand", (px, 3.1, FLOOR_Z + 0.1), (px, 3.1, 10.4), 0.155,
        pipe_mat if i % 2 == 0 else pipe_rust, vertices=12)
    C.cyl("RackedJoint", (px, 3.1, 5.9), 0.21, 0.45, pipe_rust, vertices=12)
for z in (4.2, 8.6):
    C.box("Fingerboard", (-4.35, 3.1, z), (3.4, 0.5, 0.14), steel_dark)
    for i in range(6):
        C.box("Finger", (-5.85 + i * 0.62, 2.78, z), (0.09, 0.55, 0.12),
              steel_dark)
# monkey board platform where U1 stands
C.box("MonkeyBoard", (-5.9, 1.9, 7.55), (2.3, 2.0, 0.14), plate_mat)
for lx, ly in ((-6.9, 1.1), (-4.9, 1.1), (-6.9, 2.7), (-4.9, 2.7)):
    beam("MonkeyLeg", (lx, ly, FLOOR_Z), (lx, ly, 7.5), 0.14, 0.14, steel_dark)
for i in range(6):
    C.box("MonkeyRail", (-6.95 + i * 0.42, 0.98, 8.15), (0.05, 0.05, 1.1),
          yellow_mat)
C.box("MonkeyRailTop", (-5.9, 0.98, 8.68), (2.3, 0.06, 0.08), yellow_mat)

# drawworks drum, back right of the floor
C.box("Drawworks", (4.9, 4.3, FLOOR_Z + 0.75), (2.9, 1.9, 1.5), frame_mat,
      bevel_w=0.07)
C.cyl("DrawworksDrum", (4.9, 3.35, FLOOR_Z + 0.95), 0.62, 2.2, steel_dark,
      rot=(0, 0, math.pi / 2), vertices=18)
for i in range(7):
    C.torus("DrumWrap", (4.05 + i * 0.28, 3.35, FLOOR_Z + 0.95), 0.63, 0.045,
            dark, rot=(0, math.pi / 2, 0))

# iron roughneck beside the rotary table
C.box("RoughneckBase", (2.15, 2.5, FLOOR_Z + 0.45), (1.15, 1.0, 0.9), yellow_mat,
      bevel_w=0.05)
beam("RoughneckArm", (1.85, 2.3, FLOOR_Z + 0.95), (0.45, 1.35, FLOOR_Z + 1.05),
     0.34, 0.4, steel_dark)
C.torus("RoughneckJaw", (0, 1.1, FLOOR_Z + 1.05), 0.3, 0.12, steel_dark)
C.box("RoughneckMotor", (2.15, 2.5, FLOOR_Z + 1.15), (0.7, 0.7, 0.55), dark,
      bevel_w=0.04)


# ---------------------------------------------------------------- robot arms
def robot_arm(name, base, elbow, wrist, grip, tool="gripper"):
    """Fixed six-axis style arm: pedestal, shoulder, upper arm, elbow,
    forearm, wrist and an end effector at the grip point."""
    base, elbow, wrist, grip = Vector(base), Vector(elbow), Vector(wrist), Vector(grip)
    C.box(name + "Track", (base.x, base.y, base.z + 0.09), (2.6, 0.85, 0.18),
          steel_dark)
    for i in range(7):
        C.box(name + "TrackTie", (base.x - 1.15 + i * 0.38, base.y, base.z + 0.2),
              (0.2, 0.95, 0.06), dark)
    C.cyl(name + "Pedestal", (base.x, base.y, base.z + 0.62), 0.52, 0.95,
          steel_dark, vertices=18)
    C.cyl(name + "Base", (base.x, base.y, base.z + 1.32), 0.46, 0.55, arm_mat,
          vertices=18)
    shoulder = base + Vector((0, 0, 1.78))
    C.sphere(name + "Shoulder", tuple(shoulder), 0.42, arm_dark, segments=16)
    beam(name + "UpperArm", tuple(shoulder), tuple(elbow), 0.46, 0.42, arm_mat)
    stripe_a = shoulder.lerp(elbow, 0.18)
    stripe_b = shoulder.lerp(elbow, 0.42)
    seg(name + "Stripe", tuple(stripe_a + Vector((0, -0.24, 0))),
        tuple(stripe_b + Vector((0, -0.24, 0))), 0.1, white_mat, vertices=8)
    C.sphere(name + "Elbow", tuple(elbow), 0.37, arm_dark, segments=16)
    beam(name + "Forearm", tuple(elbow), tuple(wrist), 0.36, 0.33, arm_mat)
    C.sphere(name + "Wrist", tuple(wrist), 0.27, arm_dark, segments=14)
    beam(name + "ToolArm", tuple(wrist), tuple(grip), 0.26, 0.3, arm_dark)
    if tool == "gripper":
        C.torus(name + "Clamp", tuple(grip), 0.29, 0.11, arm_dark)
        for sx in (-0.3, 0.3):
            C.box(name + "Jaw", tuple(grip + Vector((sx, -0.05, 0))),
                  (0.16, 0.3, 0.5), steel_dark, bevel_w=0.03)
    elif tool == "bucket":
        # mud bucket cupped around the connection + dope brush
        C.cyl(name + "MudBucket", tuple(grip), 0.42, 0.62, yellow_mat,
              vertices=16)
        C.cyl(name + "MudTop", tuple(grip + Vector((0, 0, 0.33))), 0.36, 0.06,
              mud_mat, vertices=16)
        seg(name + "DopeBrush", tuple(grip + Vector((0.45, -0.3, 0.55))),
            tuple(grip + Vector((0.12, -0.12, 0.18))), 0.055, pipe_rust,
            vertices=8)
        C.sphere(name + "DopeBlob", tuple(grip + Vector((0.1, -0.1, 0.15))),
                 0.11, mud_mat, segments=10)
    C.sphere(name + "Beacon", (base.x + 0.55, base.y - 0.4, base.z + 1.55),
             0.1, beacon, segments=12)
    cable = [(base.x + 0.42, base.y - 0.42, base.z + 0.7),
             tuple(shoulder + Vector((0.3, -0.34, 0.15))),
             tuple(elbow + Vector((0.3, -0.3, 0.2))),
             tuple(wrist + Vector((0.22, -0.26, 0.16)))]
    for a, b in zip(cable, cable[1:]):
        seg(name + "Cable", a, b, 0.06, dark, vertices=8)


# L1: tails and stabs the stand at well centre
robot_arm("L1", (-3.4, -0.7, FLOOR_Z + 0.13), (-2.7, 0.35, 5.6),
          (-1.15, 0.85, 4.55), (-0.05, 1.1, 4.15), tool="gripper")
# L2: mud bucket + dope at the connection
robot_arm("L2", (3.5, -0.6, FLOOR_Z + 0.13), (2.9, 0.3, 4.9),
          (1.35, 0.8, 3.6), (0.12, 1.08, 3.05), tool="bucket")
# U1: derrickhand arm on the monkey board, gripping a racked stand
robot_arm("U1", (-5.9, 1.85, 7.62), (-5.35, 2.45, 10.15),
          (-4.35, 2.95, 9.35), (-3.72, 3.1, 8.95), tool="gripper")

# ---------------------------------------------------------------- red-zone gate
for i in range(15):
    C.box("GatePost", (-7.0 + i * 1.0, -3.35, FLOOR_Z + 0.95),
          (0.08, 0.08, 1.9), yellow_mat)
C.box("GateRailTop", (0, -3.35, FLOOR_Z + 1.88), (14.2, 0.06, 0.09), yellow_mat)
C.box("GateRailMid", (0, -3.35, FLOOR_Z + 1.0), (14.2, 0.05, 0.07), yellow_mat)
for i in range(44):
    C.box("GateBar", (-6.9 + i * 0.32, -3.35, FLOOR_Z + 0.95),
          (0.026, 0.026, 1.8), steel_dark)
for sx in (-4.6, 0.2, 4.9):
    C.box("WarnSign", (sx, -3.46, FLOOR_Z + 1.35), (1.15, 0.05, 0.8), white_mat)
    C.box("WarnSignStripe", (sx, -3.5, FLOOR_Z + 1.58), (1.15, 0.04, 0.3), red_mat)
    C.box("WarnSignStripe2", (sx, -3.5, FLOOR_Z + 1.14), (0.75, 0.04, 0.16), dark)
C.box("GateDoor", (2.6, -3.33, FLOOR_Z + 0.95), (1.5, 0.07, 1.9), frame_mat)
C.box("GateDoorPanel", (2.6, -3.37, FLOOR_Z + 0.95), (1.3, 0.04, 1.7), steel_dark)
C.box("Interlock", (3.55, -3.5, FLOOR_Z + 1.3), (0.3, 0.18, 0.5), yellow_mat,
      bevel_w=0.03)
C.sphere("InterlockLight", (3.55, -3.61, FLOOR_Z + 1.47), 0.055, screen_ok,
         segments=8)
# manual tongs racked unused outside the gate
for i, tx in enumerate((-2.35, -1.85)):
    seg("ManualTong", (tx, -4.05, 0.15), (tx + 0.32, -4.15, 2.75), 0.065,
        steel_dark, vertices=10)
    C.torus("TongHead", (tx + 0.36, -4.16, 2.9), 0.24, 0.06, steel_dark,
            rot=(0.2, 0, 0))
    C.box("TongHandle", (tx + 0.1, -4.1, 1.35), (0.09, 0.09, 0.65), red_mat,
          rot=(0.1, 0, -0.12))
C.box("TongRack", (-2.05, -4.0, 0.55), (1.25, 0.5, 0.14), steel_dark)

# ---------------------------------------------------------------- catwalk + pipe rack
beam("Catwalk", (-9.6, -5.6, 0.55), (-6.9, -2.2, FLOOR_Z + 0.1), 1.5, 0.16,
     steel_dark)
for i in range(4):
    px = -11.6 + (i % 2) * 0.55
    pz = 0.42 + (i // 2) * 0.5
    seg("RackPipe", (px, -8.6, pz), (px, -2.6, pz), 0.21,
        pipe_mat if i % 2 == 0 else pipe_rust, vertices=12)
for ry in (-8.2, -5.6, -3.0):
    C.box("PipeRackBeam", (-11.35, ry, 0.16), (1.7, 0.22, 0.3), steel_dark)

# ---------------------------------------------------------------- driller cabin
CX, CY = 6.6, -6.4
C.box("CabinBack", (CX, CY + 1.15, 1.95), (4.1, 0.16, 3.3), white_mat, bevel_w=0.04)
C.box("CabinStripe", (CX, CY + 1.25, 0.85), (4.12, 0.05, 0.45), arm_mat)
C.box("CabinRoof", (CX, CY + 0.35, 3.72), (4.35, 2.5, 0.16), steel_dark)
for sx in (-2.0, 2.0):
    C.box("CabinSide", (CX + sx, CY + 0.35, 1.95), (0.14, 1.8, 3.3), white_mat,
          bevel_w=0.03)
    C.box("CabinPost", (CX + sx, CY - 0.85, 1.85), (0.14, 0.14, 3.6), steel_dark)
C.box("CabinSkid", (CX, CY + 0.2, 0.18), (4.5, 2.7, 0.3), steel_dark)
# screens: centre pipe/arm view with green connection ring, side trends
C.box("MainScreen", (CX - 0.35, CY + 1.02, 2.75), (2.15, 0.07, 1.55), dark)
C.box("ScreenPipe", (CX - 0.35, CY + 0.97, 2.75), (0.16, 0.03, 1.35), screen)
for i in range(4):
    C.box("ScreenArmBar", (CX - 1.2 + i * 0.55, CY + 0.97, 2.18 + (i % 2) * 0.22),
          (0.42, 0.03, 0.14), screen_ok if i < 3 else screen_warn)
C.torus("ScreenRing", (CX - 0.35, CY + 0.96, 2.9), 0.3, 0.035, screen_ok,
        rot=(math.pi / 2, 0, 0))
for i, ox in enumerate((1.35, -1.85)):
    C.box("SideScreen", (CX + ox, CY + 1.02, 2.75), (0.85, 0.07, 1.55), screen)
    for gy in range(4):
        C.box("SideBar", (CX + ox - 0.2 + (gy % 2) * 0.4, CY + 0.97,
                          2.3 + gy * 0.32), (0.32, 0.03, 0.16),
              screen_warn if gy == 3 else screen_ok)
C.box("CabinDesk", (CX, CY + 0.4, 1.18), (3.5, 0.85, 0.12), dark)
C.box("CabinDeskBody", (CX, CY + 0.68, 0.66), (3.5, 0.45, 0.92), steel_dark)
C.sphere("CabinBeacon", (CX - 1.95, CY - 0.8, 3.98), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.95, CY - 0.8, 3.84), 0.09, 0.14, dark, vertices=10)
C.cyl("EStop", (CX + 1.15, CY + 0.5, 1.34), 0.09, 0.12, red_mat, vertices=14)
C.box("TouchPanel", (CX - 0.7, CY + 0.35, 1.38), (0.66, 0.08, 0.5), dark,
      rot=(0.5, 0, 0), bevel_w=0.03)
C.box("TouchScreen", (CX - 0.7, CY + 0.29, 1.42), (0.56, 0.04, 0.4), screen_ok,
      rot=(0.5, 0, 0))
OX, OY = CX - 0.35, CY - 0.35
C.box("OpSeat", (OX, OY - 0.48, 0.98), (0.62, 0.16, 1.15), navy, bevel_w=0.06)
C.box("OpSeatBase", (OX, OY - 0.1, 0.72), (0.58, 0.58, 0.16), navy, bevel_w=0.04)
C.box("OpTorso", (OX, OY, 1.56), (0.55, 0.36, 0.82), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.04, 2.25), 0.16, skin)
hat = C.sphere("HardHat", (OX, OY + 0.04, 2.34), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.32, 0.32):
    seg("OpArm", (OX + sx, OY + 0.05, 1.82), (OX + sx * 0.8, OY + 0.58, 1.32),
        0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.8, OY + 0.61, 1.31), 0.065, skin, segments=10)

# ---------------------------------------------------------------- background
for tx in (10.5, 13.6):                # mud / water tanks
    C.cyl("Tank", (tx, 5.2, 1.9), 1.45, 3.8, tank_mat, vertices=20)
    C.torus("TankRim", (tx, 5.2, 3.82), 1.45, 0.07, steel_dark)
    C.box("TankStripe", (tx, 3.72, 2.5), (2.2, 0.06, 0.4), frame_mat)
seg("MudLine", (7.2, 4.6, 0.35), (10.2, 5.0, 0.35), 0.14, pipe_mat, vertices=10)
# pumpjack silhouette far left
PJ = Vector((-15.5, 9.5, 0))
beam("PumpLeg", tuple(PJ + Vector((-1.6, 0, 0))), tuple(PJ + Vector((0, 0, 3.4))),
     0.22, 0.22, steel_dark)
beam("PumpLeg", tuple(PJ + Vector((1.6, 0, 0))), tuple(PJ + Vector((0, 0, 3.4))),
     0.22, 0.22, steel_dark)
beam("PumpBeam", tuple(PJ + Vector((-3.1, 0, 4.15))), tuple(PJ + Vector((2.7, 0, 3.35))),
     0.3, 0.42, frame_mat)
C.box("PumpHead", tuple(PJ + Vector((-3.35, 0, 3.7))), (0.55, 0.7, 1.25), frame_mat,
      bevel_w=0.06)
C.cyl("PumpCrank", tuple(PJ + Vector((2.5, 0, 1.15))), 0.85, 0.24, steel_dark,
      rot=(math.pi / 2, 0, 0), vertices=16)
seg("PumpRod", tuple(PJ + Vector((-3.35, 0, 3.1))), tuple(PJ + Vector((-3.35, 0, 0.2))),
    0.05, steel, vertices=6)
# light towers
for lx, ly in ((-9.5, 4.5), (9.8, -2.5)):
    beam("LightTower", (lx, ly, 0), (lx, ly, 6.4), 0.16, 0.16, steel_dark)
    C.box("LightHead", (lx, ly - 0.15, 6.55), (1.05, 0.22, 0.42), dark, bevel_w=0.03)
    for i in range(3):
        C.box("LightLamp", (lx - 0.34 + i * 0.34, ly - 0.28, 6.55),
              (0.26, 0.04, 0.3), screen_warn)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(52), 0, math.radians(-35)), energy=2.6,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("FloorLight", (0, -7.5, 9.5), color=(0.94, 0.96, 1.0),
              power=900, radius=0.8)
C.point_light("CabinLight", (CX - 0.8, CY - 3.4, 4.2), color=(0.9, 0.93, 1.0),
              power=320, radius=0.4)

C.set_camera((2.4, -26.5, 10.8), (-0.6, 0.9, 4.5), lens=34, fstop=6.0,
             focus_loc=(0, 1.1, 4.2))

C.finish("rigfloor", samples=8 if os.environ.get("PREVIEW") else 96)
