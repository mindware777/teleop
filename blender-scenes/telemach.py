"""Subsea TBM cutterhead intervention: a fixed robotic arm behind the
cutterhead (Bouygues TELEMACH pattern) swaps a 220 kg disc cutter through
an access hatch in the pressurised excavation chamber, while the operator
sits at a console on the atmospheric side of the pressure bulkhead.
Nobody enters the hyperbaric chamber: the saturation chamber door stays
shut and the manual chain hoist hangs unused.
Run: blender -b --python telemach.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(2027)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.45, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=8.0,
                      tint=(0.42, 0.43, 0.45), rough_scale=0.9)
rock_mat = C.pbr("RockFace", (0.30, 0.26, 0.21), roughness=1.0,
                 bump=0.6, noise_scale=6.0)
mud_mat = C.pbr("SlurryMud", (0.26, 0.21, 0.15), roughness=0.35,
                bump=0.35, noise_scale=10.0)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.55, roughness=0.38)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.5, roughness=0.52)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.5, roughness=0.55)
head_mat = C.pbr("CutterheadPaint", (0.72, 0.30, 0.08), metallic=0.35, roughness=0.5)
head_dark = C.pbr("CutterheadDark", (0.30, 0.16, 0.08), metallic=0.4, roughness=0.6)
arm_mat = C.pbr("ArmYellow", (0.90, 0.62, 0.06), metallic=0.3, roughness=0.42)
arm_joint = C.pbr("ArmJoint", (0.16, 0.17, 0.19), metallic=0.5, roughness=0.48)
cutter_mat = C.pbr("DiscCutterSteel", (0.68, 0.70, 0.73), metallic=0.75, roughness=0.3)
cutter_worn = C.pbr("DiscCutterWorn", (0.42, 0.36, 0.30), metallic=0.6, roughness=0.55)
red_mat = C.pbr("SafetyRed", (0.78, 0.10, 0.07), roughness=0.55)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
white_mat = C.pbr("PaintWhite", (0.85, 0.86, 0.87), metallic=0.15, roughness=0.45)
bulk_mat = C.pbr("BulkheadPaint", (0.20, 0.34, 0.44), metallic=0.35, roughness=0.5)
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
lens_mat = C.pbr("CameraLens", (0.05, 0.08, 0.14), metallic=0.6, roughness=0.25)
gauge_mat = C.pbr("GaugeFace", (0.92, 0.92, 0.88), roughness=0.4)


def seg(name, a, b, radius, mat, vertices=12):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def beam(name, a, b, w, h, mat):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.box(name, tuple(mid), (w, h, (b - a).length), mat, bevel_w=0.03)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


# ---------------------------------------------------------------- tunnel shell
C.box("Floor", (0, 1.0, -0.09), (30.0, 24.0, 0.18), floor_mat)
# rock face behind / around the cutterhead (excavation face, cutaway)
C.box("RockFace", (0, 7.4, 4.2), (26.0, 1.6, 11.0), rock_mat, bevel_w=0.15)
for i in range(46):
    x = random.uniform(-11, 11)
    z = random.uniform(0.2, 9.2)
    if (x ** 2 + (z - 4.3) ** 2) < 24.0:
        continue
    lump = C.sphere("RockLump", (x, 6.55, z), random.uniform(0.25, 0.75),
                    rock_mat, segments=8)
    lump.scale = (1.25, 0.55, 0.9)
# segment lining rings (tunnel wall) as large tori, lower half below floor
for yy in (-0.6, 2.2):
    ring = C.torus("SegmentRing", (0, yy, 4.3), 6.55, 0.34, steel_dark,
                   rot=(math.radians(90), 0, 0))
for sx in (-6.55, 6.55):               # side walls hint
    C.box("TunnelWall", (sx, 2.6, 1.7), (0.35, 9.0, 3.6), steel_dark)
# slurry puddles + mud spill on the deck
for (px, py, pr) in [(-3.4, 1.8, 1.5), (2.6, 0.6, 1.15), (-0.6, 3.6, 1.7),
                     (4.6, 3.2, 0.9), (-5.0, -1.2, 1.0)]:
    pud = C.cyl("SlurryPuddle", (px, py, 0.025), pr, 0.05, mud_mat, vertices=28)
    pud.scale = (1.25, 0.8, 1.0)

# ---------------------------------------------------------------- cutterhead
HX, HY, HZ = -0.7, 4.55, 4.35          # cutterhead centre (axis along Y)
HR = 4.35
# main disc (thin cylinder facing camera) + rim
C.cyl("CutterheadDisc", (HX, HY, HZ), HR, 0.55, head_dark,
      rot=(math.radians(90), 0, 0), vertices=48)
rim = C.torus("CutterheadRim", (HX, HY - 0.30, HZ), HR - 0.05, 0.30, head_mat,
              rot=(math.radians(90), 0, 0))
# radial spokes
for i in range(8):
    ang = math.radians(i * 45 + 12)
    a = (HX + 0.55 * math.cos(ang), HY - 0.38, HZ + 0.55 * math.sin(ang))
    b = (HX + (HR - 0.35) * math.cos(ang), HY - 0.38, HZ + (HR - 0.35) * math.sin(ang))
    beam("Spoke", a, b, 0.52, 0.34, head_mat)
# centre hub + drive housing stub toward camera
C.cyl("Hub", (HX, HY - 0.55, HZ), 0.85, 0.85, steel_dark,
      rot=(math.radians(90), 0, 0), vertices=32)
C.cyl("HubCap", (HX, HY - 1.02, HZ), 0.52, 0.22, head_mat,
      rot=(math.radians(90), 0, 0), vertices=28)
for i in range(8):
    ang = math.radians(i * 45)
    C.cyl("HubBolt", (HX + 0.68 * math.cos(ang), HY - 1.0, HZ + 0.68 * math.sin(ang)),
          0.075, 0.16, steel, rot=(math.radians(90), 0, 0), vertices=12)


def disc_cutter(name, cx, cy, cz, radius, mat, tilt=0.0):
    """Disc cutter: steel ring disc in a holder block, axis along X-ish."""
    C.box(name + "Holder", (cx, cy + 0.16, cz), (radius * 1.15, 0.34, radius * 1.7),
          steel_dark, bevel_w=0.03)
    disc = C.cyl(name, (cx, cy - 0.10, cz), radius, 0.17, mat,
                 rot=(0, math.radians(90), tilt), vertices=36)
    C.cyl(name + "Axle", (cx, cy - 0.10, cz), radius * 0.30, 0.34, arm_joint,
          rot=(0, math.radians(90), 0), vertices=18)
    return disc


# installed cutters on three rings; leave one outer socket empty (target)
TARGET_ANG = math.radians(15)
for ring_r, count, cr in [(1.55, 8, 0.30), (2.65, 12, 0.34), (3.75, 16, 0.38)]:
    for i in range(count):
        ang = 2 * math.pi * i / count + ring_r
        cx = HX + ring_r * math.cos(ang)
        cz = HZ + ring_r * math.sin(ang)
        if ring_r > 3.5 and abs((ang - TARGET_ANG + math.pi) % (2 * math.pi) - math.pi) < 0.22:
            continue                    # empty socket the arm is servicing
        worn = (i % 5 == 3)
        disc_cutter("Cutter", cx, HY - 0.62, cz, cr,
                    cutter_worn if worn else cutter_mat)
# empty socket frame at the target position
TX = HX + 3.75 * math.cos(TARGET_ANG)
TZ = HZ + 3.75 * math.sin(TARGET_ANG)
C.box("EmptySocket", (TX, HY - 0.42, TZ), (0.55, 0.30, 0.95), dark, bevel_w=0.03)
C.box("SocketGlow", (TX, HY - 0.60, TZ), (0.40, 0.04, 0.72), screen_warn)
# mud splatter blobs on the head face
for i in range(26):
    ang = random.uniform(0, 2 * math.pi)
    rr = random.uniform(0.9, HR - 0.4)
    blob = C.sphere("MudBlob",
                    (HX + rr * math.cos(ang), HY - 0.68, HZ + rr * math.sin(ang)),
                    random.uniform(0.07, 0.19), mud_mat, segments=8)
    blob.scale = (1.35, 0.22, 1.0)

# ---------------------------------------------------------------- fixed arm (TELEMACH pattern)
# pedestal bolted to a frame at the 3-o'clock periphery, behind the head
BX, BY, BZ = 4.35, 1.95, 1.05
C.box("ArmFrame", (BX, BY + 0.55, 0.55), (1.7, 1.5, 1.1), steel_dark, bevel_w=0.05)
for sx in (-0.65, 0.65):
    for sy in (-0.45, 0.45):
        C.cyl("FrameBolt", (BX + sx, BY + 0.55 + sy, 1.14), 0.07, 0.10, steel,
              vertices=10)
C.cyl("ArmPedestal", (BX, BY, BZ + 0.35), 0.52, 0.85, arm_joint, vertices=28)
C.cyl("ArmSlewRing", (BX, BY, BZ + 0.82), 0.56, 0.18, red_mat, vertices=28)
SHOULDER = (BX, BY, BZ + 1.25)
ELBOW = (4.95, 1.15, 4.75)
WRIST = (TX + 0.95, HY - 1.75, TZ + 0.55)
C.sphere("Shoulder", SHOULDER, 0.46, arm_joint, segments=22)
beam("UpperArm", SHOULDER, ELBOW, 0.58, 0.68, arm_mat)
C.sphere("Elbow", ELBOW, 0.42, arm_joint, segments=22)
beam("Forearm", ELBOW, WRIST, 0.48, 0.56, arm_mat)
C.sphere("Wrist", WRIST, 0.33, arm_joint, segments=20)
for name, loc, r in [("RingS", SHOULDER, 0.49), ("RingE", ELBOW, 0.45),
                     ("RingW", WRIST, 0.36)]:
    C.torus(name, loc, r, 0.06, red_mat, rot=(0, math.radians(90), 0))
# hydraulic lines along the arm
seg("HydLine1", (SHOULDER[0] + 0.30, SHOULDER[1] - 0.25, SHOULDER[2] + 0.15),
    (ELBOW[0] + 0.28, ELBOW[1] - 0.25, ELBOW[2] + 0.10), 0.055, dark)
seg("HydLine2", (ELBOW[0] + 0.24, ELBOW[1] - 0.22, ELBOW[2] - 0.05),
    (WRIST[0] + 0.20, WRIST[1] - 0.18, WRIST[2] - 0.05), 0.05, dark)
# stereo camera pair + force-sensor collar at the wrist
C.box("StereoCamBar", (WRIST[0] + 0.15, WRIST[1] - 0.42, WRIST[2] + 0.38),
      (0.72, 0.20, 0.24), white_mat, bevel_w=0.03)
for sx in (-0.22, 0.22):
    C.cyl("StereoLens", (WRIST[0] + 0.15 + sx, WRIST[1] - 0.55, WRIST[2] + 0.38),
          0.085, 0.10, lens_mat, rot=(math.radians(90), 0, 0), vertices=18)
C.cyl("ForceCollar", (WRIST[0] - 0.18, WRIST[1] - 0.30, WRIST[2] - 0.18),
      0.24, 0.30, steel, rot=(math.radians(55), 0, math.radians(-35)), vertices=20)
# gripper holding the new 220 kg disc cutter, aligning it to the socket
GRIP = (TX + 0.42, HY - 1.28, TZ + 0.18)
beam("GripperStem", WRIST, GRIP, 0.26, 0.26, arm_joint)
C.box("GripperHead", GRIP, (0.52, 0.42, 0.60), steel_dark, bevel_w=0.04)
for sz in (-0.34, 0.34):
    C.box("GripperFinger", (GRIP[0] - 0.22, GRIP[1] - 0.18, GRIP[2] + sz),
          (0.16, 0.55, 0.14), steel, bevel_w=0.02)
disc_cutter("NewCutter", TX + 0.10, HY - 1.18, TZ, 0.40, cutter_mat)
# access hatch frame the arm reaches through (pressure bulkhead opening)
C.box("HatchFrameTop", (3.95, 2.95, 7.05), (2.6, 0.28, 0.35), bulk_mat, bevel_w=0.03)
C.box("HatchFrameSide", (5.18, 2.95, 5.35), (0.35, 0.28, 3.7), bulk_mat, bevel_w=0.03)
C.box("HatchDoorOpen", (5.55, 2.45, 5.35), (0.16, 1.15, 3.3), bulk_mat,
      rot=(0, 0, 0), bevel_w=0.03)
C.torus("HatchWheel", (5.42, 1.82, 5.35), 0.34, 0.05, red_mat,
        rot=(0, math.radians(90), 0))

# ---------------------------------------------------------------- pressure bulkhead + saturation chamber (left)
C.box("BulkheadWall", (-5.85, 0.9, 3.1), (0.35, 5.6, 6.2), bulk_mat, bevel_w=0.04)
# round manlock door, shut, with wheel and porthole
C.cyl("ManlockDoor", (-5.62, 0.9, 2.35), 0.95, 0.22, steel_dark,
      rot=(0, math.radians(90), 0), vertices=36)
C.torus("ManlockRim", (-5.48, 0.9, 2.35), 0.95, 0.09, red_mat,
        rot=(0, math.radians(90), 0))
C.torus("ManlockWheel", (-5.38, 0.9, 2.35), 0.40, 0.055, yellow_mat,
        rot=(0, math.radians(90), 0))
for i in range(3):
    ang = math.radians(i * 60)
    seg("WheelSpoke", (-5.38, 0.9 - 0.40 * math.cos(ang), 2.35 - 0.40 * math.sin(ang)),
        (-5.38, 0.9 + 0.40 * math.cos(ang), 2.35 + 0.40 * math.sin(ang)), 0.035, yellow_mat)
C.cyl("Porthole", (-5.50, 0.9, 3.85), 0.30, 0.14, lens_mat,
      rot=(0, math.radians(90), 0), vertices=24)
C.torus("PortholeRim", (-5.42, 0.9, 3.85), 0.30, 0.05, steel,
        rot=(0, math.radians(90), 0))
# big pressure gauge on the bulkhead, needle in the red
C.cyl("GaugeBody", (-5.60, -0.85, 4.65), 0.52, 0.18, steel_dark,
      rot=(0, math.radians(90), 0), vertices=32)
C.cyl("GaugeFace", (-5.48, -0.85, 4.65), 0.45, 0.06, gauge_mat,
      rot=(0, math.radians(90), 0), vertices=32)
seg("GaugeNeedle", (-5.43, -0.85, 4.65), (-5.43, -0.58, 4.92), 0.028, red_mat)
for i in range(7):
    ang = math.radians(210 - i * 40)
    C.box("GaugeTick", (-5.44, -0.85 + 0.36 * math.cos(ang), 4.65 + 0.36 * math.sin(ang)),
          (0.03, 0.05, 0.11), dark, rot=(ang, 0, 0))
C.box("GaugeRedArc", (-5.44, -0.52, 4.92), (0.03, 0.30, 0.09), red_mat,
      rot=(math.radians(-40), 0, 0))
# saturation chamber cylinder behind the bulkhead line, pipes on top
C.cyl("SatChamber", (-6.9, 3.6, 1.55), 1.45, 4.6, white_mat,
      rot=(math.radians(90), 0, 0), vertices=36)
C.cyl("SatChamberBand", (-6.9, 2.2, 1.55), 1.50, 0.28, red_mat,
      rot=(math.radians(90), 0, 0), vertices=36)
C.cyl("SatChamberBand2", (-6.9, 5.0, 1.55), 1.50, 0.28, bulk_mat,
      rot=(math.radians(90), 0, 0), vertices=36)
for px in (-7.5, -6.9, -6.3):
    seg("SatPipe", (px, 3.6, 3.0), (px, 3.6, 3.85), 0.09, steel)
seg("SatPipeRun", (-7.5, 3.6, 3.85), (-6.3, 3.6, 3.85), 0.09, steel)
C.sphere("SatBeacon", (-6.9, 3.6, 4.05), 0.11, beacon, segments=14)
# warning sign on bulkhead
C.box("SignBoard", (-5.62, -1.55, 2.9), (0.06, 1.25, 0.85), yellow_mat, bevel_w=0.02)
C.box("SignStripe", (-5.58, -1.55, 3.12), (0.03, 1.27, 0.22), red_mat)
C.box("SignStripe2", (-5.58, -1.55, 2.72), (0.03, 0.95, 0.14), dark)

# ---------------------------------------------------------------- spare / worn cutters + manual hoist (unused)
# rack of spare disc cutters, left foreground
RX, RY = -3.9, -2.35
C.box("RackBase", (RX, RY, 0.28), (2.5, 0.95, 0.16), steel_dark, bevel_w=0.03)
for sx in (-1.12, 1.12):
    C.box("RackPost", (RX + sx, RY, 0.85), (0.14, 0.85, 1.3), steel_dark)
C.box("RackRail", (RX, RY, 1.48), (2.5, 0.14, 0.14), steel)
for i in range(4):
    disc_cutter("SpareCutter", RX - 0.84 + i * 0.56, RY - 0.05, 0.78, 0.36,
                cutter_mat if i < 3 else cutter_worn)
# worn cutter on a pallet beside the rack
C.box("Pallet", (-1.55, -2.5, 0.14), (1.25, 1.1, 0.16), C.pbr("PalletWood", (0.55, 0.42, 0.28), roughness=0.9))
disc_cutter("WornCutterPallet", -1.55, -2.45, 0.62, 0.38, cutter_worn)
# manual chain hoist hanging from a beam, unused (the old way)
beam("HoistBeam", (-4.6, 0.4, 6.35), (0.6, 0.4, 6.35), 0.30, 0.36, steel_dark)
C.box("HoistBody", (-2.1, 0.4, 5.95), (0.55, 0.45, 0.70), yellow_mat, bevel_w=0.05)
seg("HoistChain", (-2.1, 0.4, 5.60), (-2.1, 0.4, 3.55), 0.035, dark)
C.torus("HoistHook", (-2.1, 0.4, 3.38), 0.17, 0.045, steel,
        rot=(math.radians(90), 0, 0))
seg("HoistPullChain", (-1.82, 0.4, 5.85), (-1.82, 0.4, 4.35), 0.022, steel_dark)
# slurry hoses snaking across the deck
hose_pts = [(-5.4, 4.9, 0.22), (-3.6, 3.4, 0.20), (-1.8, 3.9, 0.20),
            (0.4, 2.9, 0.20), (2.4, 3.5, 0.20), (4.3, 3.1, 0.22)]
for i in range(len(hose_pts) - 1):
    seg("SlurryHose", hose_pts[i], hose_pts[i + 1], 0.17, dark, vertices=14)
for p in hose_pts[1:-1]:
    C.sphere("HoseJoint", p, 0.20, steel_dark, segments=12)
# red pressure-boundary line painted on the deck
C.box("PressureLine", (0.4, -1.55, 0.035), (11.5, 0.22, 0.03), red_mat)
for i in range(9):
    C.box("PressureLineTick", (-4.9 + i * 1.35, -1.55, 0.05), (0.5, 0.24, 0.035),
          white_mat)

# ---------------------------------------------------------------- operator console (atmospheric side)
CX, CY = 2.75, -4.85
C.box("ConsoleBase", (CX, CY, 0.04), (3.6, 2.0, 0.08), steel_dark)
C.box("ConsoleDesk", (CX, CY, 0.80), (2.7, 1.0, 0.10), steel_dark, bevel_w=0.03)
for sx in (-1.2, 1.2):
    C.box("ConsoleLeg", (CX + sx, CY, 0.40), (0.12, 0.85, 0.80), dark)
for i, sx in enumerate((-0.68, 0.68)):
    scr = C.box("ConsoleScreen", (CX + sx, CY + 0.30, 1.48), (1.22, 0.07, 0.78),
                dark, bevel_w=0.02)
    scr.rotation_euler = (math.radians(-8), 0, 0)
    face = C.box("ScreenFace", (CX + sx, CY + 0.255, 1.48), (1.08, 0.03, 0.64),
                 screen if i == 0 else screen_ok)
    face.rotation_euler = (math.radians(-8), 0, 0)
    seg("ScreenStand", (CX + sx, CY + 0.30, 0.85), (CX + sx, CY + 0.30, 1.14),
        0.035, dark)
# cutter-map dots in a ring on the left screen
for i in range(16):
    ang = 2 * math.pi * i / 16
    dot = C.box("MapDot", (CX - 0.68 + 0.34 * math.cos(ang), CY + 0.225,
                           1.48 + 0.24 * math.sin(ang)),
                (0.075, 0.02, 0.075),
                screen_warn if i == 2 else screen_ok)
    dot.rotation_euler = (math.radians(-8), 0, 0)
# pressure bar graph on the right screen
for i in range(5):
    bar = C.box("PressBar", (CX + 0.68 - 0.36 + i * 0.18, CY + 0.225,
                             1.30 + i * 0.045),
                (0.11, 0.02, 0.16 + i * 0.09),
                screen_warn if i >= 3 else screen_ok)
    bar.rotation_euler = (math.radians(-8), 0, 0)
# operator seated at the console, hivis + hard hat
C.box("ChairSeat", (CX, CY - 1.02, 0.56), (0.64, 0.60, 0.10), dark, bevel_w=0.03)
C.box("ChairBack", (CX, CY - 1.36, 1.04), (0.64, 0.10, 0.88), dark, bevel_w=0.03)
seg("ChairPost", (CX, CY - 1.02, 0.08), (CX, CY - 1.02, 0.54), 0.05, steel_dark)
C.box("OpTorso", (CX, CY - 1.05, 1.10), (0.54, 0.35, 0.74), hivis, bevel_w=0.08)
C.sphere("OpHead", (CX, CY - 1.02, 1.72), 0.175, skin, segments=18)
C.cyl("OpHardhat", (CX, CY - 1.02, 1.84), 0.21, 0.11, white_mat, vertices=20)
for sx in (-0.37, 0.37):
    seg("OpArm", (CX + sx, CY - 1.02, 1.32), (CX + sx * 0.82, CY - 0.34, 0.90),
        0.085, hivis)
    seg("OpLeg", (CX + sx * 0.55, CY - 0.92, 0.58), (CX + sx * 0.55, CY - 0.40, 0.14),
        0.10, navy)
C.box("Keyboard", (CX - 0.32, CY - 0.20, 0.88), (0.88, 0.35, 0.05), dark, bevel_w=0.02)
seg("Joystick", (CX + 0.78, CY - 0.16, 0.85), (CX + 0.84, CY - 0.11, 1.09), 0.03, dark)
C.sphere("JoystickTop", (CX + 0.84, CY - 0.11, 1.12), 0.055, red_mat, segments=12)
C.cyl("EstopBase", (CX + 1.12, CY - 0.28, 0.88), 0.09, 0.07, yellow_mat, vertices=16)
C.cyl("EstopButton", (CX + 1.12, CY - 0.28, 0.95), 0.065, 0.06, red_mat, vertices=16)
# deadman pedal + cable from console toward the arm frame
C.box("DeadmanPedal", (CX + 0.45, CY - 0.75, 0.07), (0.42, 0.30, 0.07), yellow_mat,
      rot=(math.radians(-14), 0, 0), bevel_w=0.02)
cable_pts = [(CX + 1.25, CY + 0.35, 0.16), (5.15, -2.6, 0.14), (5.35, -0.6, 0.14),
             (5.05, 1.15, 0.16), (BX + 0.55, BY - 0.35, 0.35)]
for i in range(len(cable_pts) - 1):
    seg("ControlCable", cable_pts[i], cable_pts[i + 1], 0.045, dark, vertices=10)

# ---------------------------------------------------------------- lights + camera
C.point_light("KeyLight", (2.5, -7.5, 9.5), color=(1.0, 0.96, 0.90), power=1400.0)
C.point_light("HeadLight", (-4.5, -3.5, 7.5), color=(0.92, 0.95, 1.0), power=700.0)
C.point_light("ChamberGlow", (TX, HY - 3.2, TZ + 1.2), color=(1.0, 0.85, 0.65),
              power=260.0)
C.sun_light("Sun", (math.radians(48), 0, math.radians(-28)), energy=1.1,
            color=(1.0, 0.97, 0.92), angle=5.0)
C.set_camera((4.6, -17.8, 7.2), (-0.3, 1.5, 3.0), lens=33, fstop=6.0,
             focus_loc=(TX, HY - 1.2, TZ))
C.finish("telemach", samples=8 if os.environ.get("PREVIEW") else 72)
