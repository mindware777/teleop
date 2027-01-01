"""Surface-mine blast bench: a collaborative robotic arm on the Prime unit
retrieves a pre-assembled wireless primer from its magazine and lowers it
into a blasthole on a tethered gripper, while the Measure unit dips the next
hole with a winch sensor. Nobody stands on the bench: the operator sits at a
console outside the cone-and-tape exclusion line, confirming each hole on
screen. Manual dipping tape and a primer box sit racked and unused beside
the console. Stepped highwall behind, drill rig parked at the back.
Run: blender -b --python blastbench.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(101)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.62, rotation=35)

# ---------------------------------------------------------------- materials
ground_mat = C.tex_pbr("BenchGround", "dry_ground_01", repeat=22.0,
                       tint=(0.68, 0.57, 0.44), rough_scale=0.9)
rock_mat = C.pbr("HighwallRock", (0.33, 0.26, 0.19), roughness=1.0,
                 bump=0.55, noise_scale=7.0)
strata_mat = C.pbr("Strata", (0.24, 0.19, 0.14), roughness=1.0)
berm_mat = C.pbr("BermMat", (0.44, 0.37, 0.29), roughness=1.0, bump=0.4, noise_scale=12.0)
floor_mat = C.tex_pbr("BenchFloorTex", "dry_ground_01", repeat=9.0,
                      tint=(0.80, 0.70, 0.57), rough_scale=0.95)
gravel_mat = C.pbr("Cuttings", (0.55, 0.48, 0.39), roughness=1.0,
                   bump=0.4, noise_scale=16.0)
hole_mat = C.pbr("HoleDark", (0.05, 0.045, 0.04), roughness=1.0)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.5, roughness=0.55)
white_mat = C.pbr("UnitWhite", (0.85, 0.86, 0.87), metallic=0.15, roughness=0.45)
orange_mat = C.pbr("UnitOrange", (0.88, 0.42, 0.06), metallic=0.25, roughness=0.45)
arm_mat = C.pbr("CobotWhite", (0.80, 0.81, 0.82), metallic=0.3, roughness=0.38)
arm_joint = C.pbr("CobotJoint", (0.16, 0.17, 0.19), metallic=0.45, roughness=0.5)
primer_red = C.pbr("PrimerRed", (0.78, 0.10, 0.07), roughness=0.55)
primer_white = C.pbr("PrimerWhite", (0.88, 0.87, 0.84), roughness=0.6)
cone_orange = C.pbr("ConeOrange", (0.92, 0.38, 0.05), roughness=0.7)
tape_mat = C.pbr("BarrierTape", (0.90, 0.72, 0.06), roughness=0.7)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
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
flag_mat = C.pbr("HoleFlag", (0.95, 0.45, 0.05), roughness=0.8)
stem_mat = C.pbr("Stemming", (0.48, 0.42, 0.35), roughness=1.0,
                 bump=0.4, noise_scale=14.0)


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


def joint(name, loc, radius, mat=arm_joint):
    return C.sphere(name, loc, radius, mat, segments=20)


# ---------------------------------------------------------------- bench + highwall
C.box("Ground", (0, 4.0, -0.09), (80.0, 56.0, 0.18), ground_mat)
C.box("BenchFloor", (0, 1.2, 0.015), (26.0, 13.0, 0.05), floor_mat)

# stepped highwall benches rising behind the blast pattern
for i, (yy, zz, hh) in enumerate([(9.5, 1.6, 3.2), (13.0, 4.4, 3.2),
                                  (16.5, 7.2, 3.2), (20.5, 10.2, 3.6)]):
    C.box("Highwall%d" % i, (0, yy, zz), (64.0, 4.6, hh), rock_mat, bevel_w=0.12)
    for sz in (-0.9, 0.15, 1.1):
        C.box("Strata%d" % i, (0, yy - 2.32, zz + sz), (64.0, 0.06, 0.16), strata_mat)
for i in range(60):                    # rockfall blocks on bench crests/floor
    x = random.uniform(-20, 20)
    y = random.choice([random.uniform(6.2, 7.6), random.uniform(9.8, 11.2),
                       random.uniform(-6.5, -4.5)])
    if abs(x) < 11 and y < 0:
        continue
    lump = C.sphere("Rock", (x, y, 0.12), random.uniform(0.15, 0.5),
                    rock_mat, segments=8)
    lump.scale = (1.3, 1.0, 0.6)
    lump.rotation_euler = (0, 0, random.uniform(0, 3.1))

# safety berm along the crest edge behind the pattern
for i in range(15):
    x = -14.0 + i * 2.0 + random.uniform(-0.25, 0.25)
    berm = C.sphere("Berm", (x, 6.9 + random.uniform(-0.2, 0.2), 0.24),
                    random.uniform(0.85, 1.15), berm_mat, segments=12)
    berm.scale = (1.25, 0.9, 0.48)

# ---------------------------------------------------------------- blasthole pattern
HOLES = []
for row, yy in enumerate([2.3, 4.6]):
    for col in range(6):
        xx = -7.5 + col * 3.0 + (1.5 if row else 0.0)
        HOLES.append((xx, yy))
for idx, (hx, hy) in enumerate(HOLES):
    C.cyl("Hole", (hx, hy, 0.03), 0.15, 0.07, hole_mat, vertices=20)
    ring = C.torus("CuttingsRing", (hx, hy, 0.05), 0.34, 0.13, gravel_mat)
    ring.scale = (1.0, 1.0, 0.45)
    if idx % 3 == 2:                   # already primed: cap + marker flag
        C.cyl("PrimerCap", (hx, hy, 0.10), 0.09, 0.12, primer_red, vertices=16)
        seg("FlagPole", (hx + 0.45, hy, 0.0), (hx + 0.45, hy, 0.75), 0.015, steel)
        C.box("Flag", (hx + 0.58, hy, 0.68), (0.26, 0.02, 0.16), flag_mat)
    if idx in (1, 8):                  # stemmed holes: gravel plug mound
        plug = C.sphere("StemPlug", (hx, hy, 0.10), 0.42, stem_mat, segments=12)
        plug.scale = (1.0, 1.0, 0.42)

# ---------------------------------------------------------------- Prime unit + cobot arm
PX, PY = -1.7, 0.1                     # unit centre; target hole at (0.0, 2.3)? grid col2 row0 = -1.5? see below
# target hole: row0 col3 -> x=1.5? cols: -7.5,-4.5,-1.5,1.5,4.5,7.5. Use (-1.5, 2.3).
TX, TY = -1.5, 2.3
for sx in (-0.85, 0.85):               # tracks
    C.box("PrimeTrack", (PX + sx, PY, 0.28), (0.55, 2.5, 0.56), dark, bevel_w=0.08)
    for wy in (-0.85, 0.0, 0.85):
        C.cyl("PrimeWheel", (PX + sx, PY + wy, 0.28), 0.24, 0.58, steel_dark,
              rot=(0, math.radians(90), 0), vertices=20)
C.box("PrimeBody", (PX, PY, 0.85), (2.1, 2.4, 0.62), white_mat, bevel_w=0.06)
C.box("PrimeStripe", (PX, PY - 1.21, 0.85), (2.12, 0.04, 0.30), orange_mat)
C.box("PrimeDeck", (PX, PY, 1.22), (2.2, 2.5, 0.12), steel_dark, bevel_w=0.03)
# primer magazine rack on the left of the deck: pre-assembled units upright
C.box("Magazine", (PX - 0.72, PY - 0.55, 1.42), (0.62, 1.15, 0.28), orange_mat,
      bevel_w=0.04)
for i in range(6):
    mx = PX - 0.88 + (i % 2) * 0.32
    my = PY - 0.92 + (i // 2) * 0.38
    C.cyl("MagPrimer", (mx, my, 1.78), 0.085, 0.5, primer_red, vertices=16)
    C.cyl("MagPrimerCap", (mx, my, 2.06), 0.09, 0.08, primer_white, vertices=16)
# camera mast + beacon + antenna
seg("PrimeMast", (PX + 0.85, PY - 0.95, 1.28), (PX + 0.85, PY - 0.95, 2.9), 0.045, steel_dark)
C.box("PrimeCamera", (PX + 0.85, PY - 0.82, 2.78), (0.34, 0.42, 0.26), white_mat, bevel_w=0.04)
C.cyl("PrimeLens", (PX + 0.85, PY - 0.58, 2.78), 0.09, 0.08, lens_mat,
      rot=(math.radians(90), 0, 0), vertices=20)
C.sphere("PrimeBeacon", (PX + 0.85, PY - 0.95, 3.02), 0.09, beacon, segments=14)
seg("PrimeAntenna", (PX - 0.95, PY - 1.05, 1.28), (PX - 0.95, PY - 1.05, 2.5), 0.018, dark)

# collaborative arm: pedestal -> shoulder -> elbow -> wrist over the hole
BASE = (PX + 0.35, PY + 0.55, 1.28)
C.cyl("ArmPedestal", (BASE[0], BASE[1], BASE[2] + 0.22), 0.34, 0.44, arm_joint, vertices=24)
SHOULDER = (BASE[0], BASE[1], BASE[2] + 0.62)
ELBOW = (PX - 1.05, PY + 1.35, 3.15)
WRIST = (TX + 0.12, TY - 0.55, 2.75)
joint("Shoulder", SHOULDER, 0.30)
beam("UpperArm", SHOULDER, ELBOW, 0.34, 0.40, arm_mat)
joint("Elbow", ELBOW, 0.27)
beam("Forearm", ELBOW, WRIST, 0.27, 0.32, arm_mat)
joint("Wrist", WRIST, 0.21)
# orange joint rings (cobot styling)
for name, loc, r in [("RingS", SHOULDER, 0.32), ("RingE", ELBOW, 0.29),
                     ("RingW", WRIST, 0.23)]:
    ring = C.torus(name, loc, r, 0.045, orange_mat, rot=(0, math.radians(90), 0))
# gripper + tethered primer being lowered into the hole
GRIP = (TX, TY, 1.55)
beam("GripperStem", WRIST, (TX, TY, 2.18), 0.16, 0.16, arm_joint)
C.box("Gripper", (TX, TY, 2.06), (0.34, 0.34, 0.22), steel_dark, bevel_w=0.04)
for sx in (-0.16, 0.16):
    C.box("GripperFinger", (TX + sx, TY, 1.78), (0.07, 0.20, 0.42), steel, bevel_w=0.02)
C.cyl("PrimerHeld", (TX, TY, 1.62), 0.10, 0.62, primer_red, vertices=18)
C.cyl("PrimerHeldCap", (TX, TY, 1.96), 0.105, 0.09, primer_white, vertices=18)
seg("Tether", (TX, TY, 1.32), (TX, TY, 0.06), 0.022, dark)   # tether into hole
# encoding reader pad beside the magazine
C.box("EncoderPad", (PX - 0.05, PY - 0.75, 1.34), (0.55, 0.55, 0.10), steel_dark, bevel_w=0.03)
C.box("EncoderGlow", (PX - 0.05, PY - 0.75, 1.40), (0.42, 0.42, 0.02), screen_ok)

# ---------------------------------------------------------------- Measure unit (dipping next hole)
MX, MY = 4.5, 0.15
HX2, HY2 = 4.5, 2.3
for sx in (-0.62, 0.62):
    C.box("MeasureTrack", (MX + sx, MY, 0.24), (0.44, 1.9, 0.48), dark, bevel_w=0.07)
C.box("MeasureBody", (MX, MY, 0.72), (1.6, 1.9, 0.55), white_mat, bevel_w=0.06)
C.box("MeasureStripe", (MX, MY - 0.96, 0.72), (1.62, 0.04, 0.26), orange_mat)
C.box("MeasureDeck", (MX, MY, 1.05), (1.7, 2.0, 0.10), steel_dark, bevel_w=0.03)
# winch drum + boom over the hole, dipping sensor on cable
C.cyl("WinchDrum", (MX - 0.35, MY + 0.35, 1.38), 0.26, 0.55, orange_mat,
      rot=(0, math.radians(90), 0), vertices=24)
seg("MeasureMast", (MX + 0.55, MY + 0.55, 1.10), (MX + 0.55, MY + 0.55, 2.35), 0.05, steel_dark)
beam("MeasureBoom", (MX + 0.55, MY + 0.55, 2.30), (HX2, HY2, 2.05), 0.14, 0.14, steel)
seg("DipCable", (HX2, HY2, 2.05), (HX2, HY2, 1.05), 0.016, dark)
C.cyl("DipSensor", (HX2, HY2, 0.88), 0.07, 0.36, yellow_mat, vertices=16)
C.box("MeasureCamera", (MX - 0.55, MY - 0.65, 1.45), (0.30, 0.36, 0.24), white_mat, bevel_w=0.04)
C.cyl("MeasureLens", (MX - 0.55, MY - 0.44, 1.45), 0.08, 0.07, lens_mat,
      rot=(math.radians(90), 0, 0), vertices=20)
C.sphere("MeasureBeacon", (MX + 0.55, MY + 0.55, 2.48), 0.08, beacon, segments=14)

# ---------------------------------------------------------------- exclusion line
cone_xs = [x * 2.25 for x in range(-4, 5)]
for cx in cone_xs:
    C.cone("Cone", (cx, -2.7, 0.34), 0.24, 0.68, cone_orange, vertices=20)
    C.cyl("ConeStripe", (cx, -2.7, 0.40), 0.155, 0.14, primer_white, vertices=20)
    C.box("ConeBase", (cx, -2.7, 0.03), (0.52, 0.52, 0.06), cone_orange)
for i in range(len(cone_xs) - 1):
    a = (cone_xs[i], -2.7, 0.62)
    b = (cone_xs[i + 1], -2.7, 0.62)
    mid = ((a[0] + b[0]) / 2, -2.7, 0.52)
    seg("TapeA", a, mid, 0.028, tape_mat, vertices=8)
    seg("TapeB", mid, b, 0.028, tape_mat, vertices=8)
# warning sign at the line
seg("SignPost", (-5.6, -3.1, 0), (-5.6, -3.1, 1.5), 0.04, steel_dark)
C.box("SignBoard", (-5.6, -3.1, 1.72), (1.15, 0.06, 0.72), yellow_mat, bevel_w=0.02)
C.box("SignStripe", (-5.6, -3.14, 1.88), (1.17, 0.03, 0.20), primer_red)
C.box("SignStripe2", (-5.6, -3.14, 1.55), (0.85, 0.03, 0.13), dark)

# ---------------------------------------------------------------- operator console outside the line
CX, CY = 5.4, -5.1
C.box("ConsoleDesk", (CX, CY, 0.78), (2.5, 0.95, 0.10), steel_dark, bevel_w=0.03)
for sx in (-1.1, 1.1):
    C.box("ConsoleLeg", (CX + sx, CY, 0.38), (0.12, 0.8, 0.76), dark)
C.box("ConsoleBase", (CX, CY - 0.1, 0.04), (3.1, 1.7, 0.08), gravel_mat)
# twin screens facing the camera (operator's back to camera, bench beyond)
for i, sx in enumerate((-0.62, 0.62)):
    scr = C.box("ConsoleScreen", (CX + sx, CY + 0.28, 1.42), (1.12, 0.07, 0.72),
                dark, bevel_w=0.02)
    scr.rotation_euler = (math.radians(-8), 0, 0)
    face = C.box("ScreenFace", (CX + sx, CY + 0.235, 1.42), (1.0, 0.03, 0.60),
                 screen if i == 0 else screen_ok)
    face.rotation_euler = (math.radians(-8), 0, 0)
    seg("ScreenStand", (CX + sx, CY + 0.28, 0.83), (CX + sx, CY + 0.28, 1.10),
        0.035, dark)
# hole-grid dots on the left screen
for r in range(2):
    for cix in range(6):
        dot = C.box("GridDot", (CX - 0.62 - 0.38 + cix * 0.155,
                                CY + 0.205, 1.30 + r * 0.24),
                    (0.085, 0.02, 0.085),
                    screen_ok if (cix + r) % 3 else screen_warn)
        dot.rotation_euler = (math.radians(-8), 0, 0)
# operator seated, hivis vest, hands toward joystick/keyboard
C.box("ChairSeat", (CX, CY - 0.95, 0.55), (0.62, 0.58, 0.10), dark, bevel_w=0.03)
C.box("ChairBack", (CX, CY - 1.28, 1.02), (0.62, 0.10, 0.85), dark, bevel_w=0.03)
seg("ChairPost", (CX, CY - 0.95, 0.08), (CX, CY - 0.95, 0.52), 0.05, steel_dark)
C.box("OpTorso", (CX, CY - 0.98, 1.08), (0.52, 0.34, 0.72), hivis, bevel_w=0.08)
C.sphere("OpHead", (CX, CY - 0.95, 1.68), 0.17, skin, segments=18)
C.cyl("OpHardhat", (CX, CY - 0.95, 1.80), 0.20, 0.10, primer_white, vertices=20)
for sx in (-0.36, 0.36):
    seg("OpArm", (CX + sx, CY - 0.95, 1.30), (CX + sx * 0.8, CY - 0.30, 0.88),
        0.085, hivis)
    seg("OpLeg", (CX + sx * 0.55, CY - 0.85, 0.58), (CX + sx * 0.55, CY - 0.35, 0.14),
        0.10, navy)
C.box("Keyboard", (CX - 0.3, CY - 0.18, 0.86), (0.85, 0.34, 0.05), dark, bevel_w=0.02)
seg("Joystick", (CX + 0.72, CY - 0.15, 0.83), (CX + 0.78, CY - 0.10, 1.06), 0.03, dark)
C.sphere("JoystickTop", (CX + 0.78, CY - 0.10, 1.09), 0.055, primer_red, segments=12)
# manual tools racked unused beside the console
C.torus("DipTapeReel", (CX - 1.85, CY - 0.55, 0.34), 0.30, 0.09, yellow_mat,
        rot=(math.radians(90), 0, 0))
C.box("PrimerBox", (CX - 1.85, CY + 0.35, 0.24), (0.85, 0.55, 0.48), primer_red,
      bevel_w=0.03)
C.box("PrimerBoxLid", (CX - 1.85, CY + 0.35, 0.51), (0.90, 0.60, 0.08), steel_dark)

# ---------------------------------------------------------------- drill rig parked at back-left
DX, DY = -9.4, 5.0
for sx in (-0.9, 0.9):
    C.box("DrillTrack", (DX + sx, DY, 0.42), (0.7, 3.4, 0.84), dark, bevel_w=0.1)
C.box("DrillBody", (DX, DY - 0.4, 1.55), (2.6, 3.2, 1.5), orange_mat, bevel_w=0.08)
C.box("DrillCab", (DX - 0.75, DY - 1.55, 2.15), (1.15, 1.0, 1.35), white_mat, bevel_w=0.06)
C.box("DrillCabGlass", (DX - 0.75, DY - 2.06, 2.35), (0.95, 0.04, 0.8), lens_mat)
beam("DrillMast", (DX + 0.55, DY + 1.35, 1.2), (DX + 0.55, DY + 1.05, 6.6), 0.30, 0.30, steel_dark)
seg("DrillString", (DX + 0.55, DY + 1.28, 6.4), (DX + 0.55, DY + 1.42, 0.1), 0.07, steel)
C.box("DrillHead", (DX + 0.55, DY + 1.22, 4.6), (0.65, 0.65, 0.9), steel_dark, bevel_w=0.05)

# pickup truck far right background (scale cue)
UX, UY = 9.9, 4.2
C.box("TruckBody", (UX, UY, 0.85), (1.9, 4.6, 0.85), white_mat, bevel_w=0.08)
C.box("TruckCab", (UX, UY - 0.7, 1.55), (1.8, 1.7, 0.75), white_mat, bevel_w=0.08)
C.box("TruckGlass", (UX, UY - 1.52, 1.58), (1.6, 0.05, 0.55), lens_mat)
C.box("TruckStripe", (UX, UY + 0.2, 0.72), (1.94, 4.64, 0.22), orange_mat)
for wx in (-0.85, 0.85):
    for wy in (-1.55, 1.55):
        C.cyl("TruckWheel", (UX + wx, UY + wy, 0.42), 0.42, 0.3, dark,
              rot=(0, math.radians(90), 0), vertices=20)
seg("TruckFlag", (UX + 0.8, UY + 2.1, 1.2), (UX + 0.8, UY + 2.1, 3.1), 0.02, dark)
C.box("TruckFlagCloth", (UX + 0.98, UY + 2.1, 2.95), (0.38, 0.02, 0.26), flag_mat)

# ---------------------------------------------------------------- light + camera
C.sun_light("Sun", (math.radians(52), 0, math.radians(-35)), energy=2.6,
            color=(1.0, 0.96, 0.9), angle=4.0)
C.point_light("FillLight", (0, -9.0, 8.0), color=(0.94, 0.96, 1.0), power=500.0)
C.set_camera((6.8, -19.5, 8.6), (-0.5, 1.3, 1.2), lens=34, fstop=6.0,
             focus_loc=(TX, TY, 1.4))
C.finish("blastbench", samples=8 if os.environ.get("PREVIEW") else 96)
