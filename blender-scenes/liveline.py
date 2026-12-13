"""Live-line scene: vehicle-fixed dual-arm manipulator working on a
22.9 kV distribution pole while the operator teleoperates from the
ground with an XR headset. Run: blender -b --python liveline.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import bpy
from mathutils import Vector

random.seed(13)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.55, rotation=30)

# ---------------------------------------------------------------- materials
ground_mat = C.tex_pbr("GroundConcrete", "concrete_floor_02", repeat=12.0,
                       tint=(0.38, 0.38, 0.40), rough_scale=0.6)
grass_mat = C.tex_pbr("Grass", "withered_grass", repeat=8.0,
                      tint=(0.55, 0.62, 0.42))
pole_mat = C.tex_pbr("PoleConcrete", "concrete_floor_02", repeat=3.0,
                     tint=(0.62, 0.62, 0.64))
rust_mat = C.tex_pbr("RustMetal", "rusty_metal", repeat=2.0, metallic=0.4)
truck_white = C.pbr("TruckWhite", (0.82, 0.83, 0.85), metallic=0.15, roughness=0.4)
truck_blue = C.pbr("TruckBlue", (0.04, 0.22, 0.55), metallic=0.2, roughness=0.42)
boom_orange = C.pbr("BoomOrange", (0.85, 0.38, 0.04), metallic=0.15, roughness=0.45)
arm_white = C.pbr("ArmWhite", (0.78, 0.79, 0.80), metallic=0.35, roughness=0.38)
arm_blue = C.pbr("ArmBlue", (0.05, 0.28, 0.62), metallic=0.3, roughness=0.4)
dark_metal = C.pbr("DarkMetal", (0.09, 0.09, 0.10), metallic=0.6, roughness=0.5)
tire = C.pbr("Tire", (0.03, 0.03, 0.03), roughness=0.92)
hub = C.pbr("Hub", (0.45, 0.45, 0.47), metallic=0.8, roughness=0.35)
wire_mat = C.pbr("Wire", (0.12, 0.12, 0.13), metallic=0.7, roughness=0.45)
insul_orange = C.pbr("InsulCover", (0.92, 0.42, 0.03), roughness=0.55)
insul_grey = C.pbr("Insulator", (0.35, 0.42, 0.45), metallic=0.2, roughness=0.35)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.10), roughness=0.8)
navy = C.pbr("Navy", (0.05, 0.07, 0.14), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
helmet_mat = C.pbr("Helmet", (0.90, 0.85, 0.80), roughness=0.35)
screen = C.pbr("Screen", (0.1, 0.5, 0.7), emission=(0.15, 0.55, 0.8),
               emission_strength=2.5)
cone_mat = C.pbr("ConeOrange", (0.85, 0.32, 0.05), roughness=0.6)
white = C.pbr("White", (0.9, 0.9, 0.9), roughness=0.6)
tree_mat = C.pbr("Tree", (0.14, 0.30, 0.13), roughness=0.95)
trunk_mat = C.pbr("Trunk", (0.28, 0.19, 0.12), roughness=0.9)
house_mat = C.pbr("House", (0.55, 0.48, 0.40), roughness=0.9)
roof_mat = C.pbr("Roof", (0.25, 0.18, 0.15), roughness=0.9)
window_dark = C.pbr("WindowDark", (0.05, 0.08, 0.12), metallic=0.4, roughness=0.25)
spark_mat = C.pbr("ArcGlow", (0.7, 0.85, 1.0), emission=(0.55, 0.75, 1.0),
                  emission_strength=4.0)
beacon_mat = C.pbr("BeaconMat", (1, 0.55, 0.05), emission=(1, 0.5, 0.05),
                   emission_strength=5.0)


def seg(name, a, b, radius, mat, vertices=16):
    """Cylinder between two points."""
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    length = (b - a).length
    obj = C.cyl(name, tuple(mid), radius, length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def joint(name, loc, radius, mat=dark_metal):
    return C.sphere(name, loc, radius, mat, segments=18)


# ---------------------------------------------------------------- ground/road
C.plane("Ground", (0, 6, -0.02), 80, grass_mat)
C.box("Road", (0, -1.0, 0.0), (44, 7.5, 0.04), ground_mat)
C.box("RoadLine", (0, -1.0, 0.035), (44, 0.18, 0.02),
      C.pbr("RoadYellow", (0.85, 0.65, 0.08), roughness=0.7))
for x in range(-20, 21, 4):
    C.box("LaneDash", (x, -3.2, 0.035), (1.8, 0.14, 0.02), white)

# background houses + trees
for hx, hw in ((-13, 7), (-4.5, 6), (12, 8)):
    C.box("House", (hx, 13.5, 2.2), (hw, 5, 4.4), house_mat, bevel_w=0.04)
    roof = C.box("Roof", (hx, 13.5, 4.85), (hw + 0.6, 5.6, 0.25), roof_mat,
                 rot=(0.0, 0, 0))
    roof.scale = (1, 1, 1)
    for wx in (-hw / 4, hw / 4):
        C.box("HouseWin", (hx + wx, 10.95, 2.6), (1.3, 0.08, 1.4), window_dark)
for tx, ty, ts in ((-10, 8, 1.2), (9.5, 8.5, 1.4), (16, 6, 1.0), (-17, 5, 1.1)):
    C.cyl("Trunk", (tx, ty, 1.2 * ts), 0.16 * ts, 2.4 * ts, trunk_mat, vertices=10)
    C.sphere("TreeTop", (tx, ty, 3.4 * ts), 1.7 * ts, tree_mat, segments=14)
    C.sphere("TreeTop2", (tx + 0.9 * ts, ty, 2.7 * ts), 1.15 * ts, tree_mat, segments=12)

# ---------------------------------------------------------------- poles + wires
# main pole right of truck; wires run along x at z ~ 9.6-10.4
POLE = (4.2, 3.2)
C.cyl("Pole", (POLE[0], POLE[1], 5.4), 0.24, 10.8, pole_mat, vertices=20)
C.box("Crossarm", (POLE[0], POLE[1], 9.9), (3.4, 0.18, 0.22), dark_metal)
C.box("CrossarmLow", (POLE[0], POLE[1], 8.9), (2.4, 0.16, 0.2), dark_metal)
# pole-top pin + insulators
wire_z = []
for i, dx in enumerate((-1.45, 0.0, 1.45)):
    z = 10.35 if dx == 0 else 10.15
    wire_z.append((POLE[0] + dx, z))
    C.cyl("Insulator", (POLE[0] + dx, POLE[1], z - 0.16), 0.11, 0.3,
          insul_grey, vertices=14)
    C.cyl("InsulSkirt", (POLE[0] + dx, POLE[1], z - 0.24), 0.17, 0.07,
          insul_grey, vertices=14)
# transformer can on pole
C.cyl("Transformer", (POLE[0] + 0.85, POLE[1] + 0.15, 8.2), 0.55, 1.5,
      C.pbr("TransCan", (0.42, 0.46, 0.48), metallic=0.55, roughness=0.45), vertices=20)
C.cyl("TransLid", (POLE[0] + 0.85, POLE[1] + 0.15, 9.0), 0.58, 0.12,
      dark_metal, vertices=20)
for dx in (-0.3, 0.0, 0.3):
    C.cyl("Bushing", (POLE[0] + 0.85 + dx, POLE[1] + 0.15, 9.25), 0.06, 0.4,
          insul_grey, vertices=10)

# second pole far left for depth; wires sag between poles and off-frame
POLE2 = (-14.0, 3.2)
C.cyl("Pole2", (POLE2[0], POLE2[1], 5.4), 0.24, 10.8, pole_mat, vertices=16)
C.box("Crossarm2", (POLE2[0], POLE2[1], 9.9), (3.4, 0.18, 0.22), dark_metal)


def sag_wire(name, a, b, sag=0.55, radius=0.035, mat=wire_mat, n=18):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)
        pts.append((x, y, z))
    for p, q in zip(pts, pts[1:]):
        seg(name, p, q, radius, mat, vertices=8)


for dx, z in ((-1.45, 10.15), (0.0, 10.35), (1.45, 10.15)):
    sag_wire("Wire", (POLE2[0] + dx, POLE2[1], z), (POLE[0] + dx, POLE[1], z))
    sag_wire("WireR", (POLE[0] + dx, POLE[1], z), (22.0, POLE[1], z - 0.2))
# low-voltage lines on lower crossarm
for dx in (-0.95, 0.95):
    sag_wire("WireLow", (POLE2[0] + dx, POLE2[1], 9.05),
             (POLE[0] + dx, POLE[1], 9.05), sag=0.45, radius=0.028)
    sag_wire("WireLowR", (POLE[0] + dx, POLE[1], 9.05),
             (22.0, POLE[1], 8.9), sag=0.45, radius=0.028)

# orange insulating covers over the work-zone wires (the visual signature
# of live-line work) — sleeves on the two outer phases near the pole
for dx, z in ((-1.45, 10.15), (1.45, 10.15)):
    seg("InsulSleeve", (POLE[0] + dx - 1.7, POLE[1], z - 0.06),
        (POLE[0] + dx + 1.7, POLE[1], z - 0.06), 0.10, insul_orange, vertices=14)
seg("InsulSleeveMid", (POLE[0] - 1.2, POLE[1], 10.30),
    (POLE[0] + 1.2, POLE[1], 10.30), 0.10, insul_orange, vertices=14)
# insulating blanket draped on crossarm
C.box("InsulBlanket", (POLE[0] - 0.7, POLE[1] - 0.12, 9.72),
      (1.5, 0.06, 0.55), insul_orange, rot=(0.12, 0, 0))

# jumper wire the robot is holding: droops from middle phase toward arm gripper
jumper_top = (POLE[0], POLE[1], 10.35)
grip = (2.35, 2.35, 9.55)
sag_wire("Jumper", jumper_top, grip, sag=0.28, radius=0.04, n=12)

# ---------------------------------------------------------------- truck
TX, TY = -1.6, -0.4  # truck center, cab toward -x
for wx, wy in ((-3.6, -1.15), (-3.6, 0.35), (0.6, -1.15), (0.6, 0.35),
               (1.7, -1.15), (1.7, 0.35)):
    C.cyl("Wheel", (TX + wx + 1.6, TY + wy, 0.52), 0.52, 0.36, tire,
          rot=(math.pi / 2, 0, 0), vertices=24)
    C.cyl("Hub", (TX + wx + 1.6, TY + wy - 0.02, 0.52), 0.24, 0.38, hub,
          rot=(math.pi / 2, 0, 0), vertices=16)
# cab
C.box("Cab", (TX - 2.6, TY - 0.4, 1.55), (2.0, 2.2, 1.9), truck_white, bevel_w=0.10)
C.box("CabStripe", (TX - 2.6, TY - 0.4, 1.05), (2.04, 2.24, 0.4), truck_blue)
C.box("Windshield", (TX - 3.55, TY - 0.4, 1.95), (0.1, 1.9, 0.85), window_dark,
      rot=(0, 0.18, 0))
C.box("SideWindow", (TX - 2.9, TY - 1.52, 2.0), (1.2, 0.06, 0.7), window_dark)
C.box("Bumper", (TX - 3.7, TY - 0.4, 0.55), (0.25, 2.2, 0.5), dark_metal)
C.sphere("BeaconTruck", (TX - 2.6, TY - 0.4, 2.62), 0.11, beacon_mat)
# bed + equipment boxes
C.box("Bed", (TX + 0.9, TY - 0.4, 1.15), (4.6, 2.3, 0.35), dark_metal)
C.box("ToolBox", (TX + 2.2, TY - 1.15, 1.75), (1.9, 0.7, 0.9), truck_white, bevel_w=0.05)
C.box("ToolBox2", (TX - 0.4, TY - 1.2, 1.7), (1.4, 0.6, 0.8), truck_blue, bevel_w=0.05)
# outriggers with pads
for ox, oy in ((-0.6, -2.0), (-0.6, 1.2), (2.4, -2.0), (2.4, 1.2)):
    seg("Outrigger", (TX + ox, TY - 0.4, 0.95), (TX + ox, TY + oy, 0.35),
        0.09, boom_orange, vertices=10)
    C.cyl("OutPad", (TX + ox, TY + oy, 0.09), 0.34, 0.14, dark_metal, vertices=16)
    C.cyl("OutJack", (TX + ox, TY + oy, 0.28), 0.07, 0.4, hub, vertices=10)

# boom: pedestal on bed -> insulated boom up to work platform near wires
ped = (TX + 0.7, TY - 0.1, 1.35)
C.cyl("Pedestal", (ped[0], ped[1], 1.75), 0.5, 0.9, boom_orange, vertices=20)
boom_base = (ped[0], ped[1], 2.25)
boom_mid = (0.4, 0.9, 5.6)
plat = (1.55, 1.95, 8.55)  # platform / dual-arm base, below wires
seg("BoomLower", boom_base, boom_mid, 0.30, boom_orange, vertices=16)
seg("BoomUpper", boom_mid, plat, 0.24, truck_white, vertices=16)
joint("BoomJoint", boom_mid, 0.38, boom_orange)
# hydraulic cylinder alongside lower boom
seg("Hydraulic", (boom_base[0] + 0.55, boom_base[1] - 0.3, 1.6),
    (boom_mid[0] + 0.1, boom_mid[1] - 0.35, 4.9), 0.11, hub, vertices=12)

# work platform (bucket) the dual arms are fixed to
C.box("Platform", (plat[0], plat[1], plat[2] - 0.35), (1.5, 1.1, 0.18),
      boom_orange, bevel_w=0.04)
for px, py in ((-0.68, -0.48), (0.68, -0.48), (-0.68, 0.48), (0.68, 0.48)):
    C.cyl("RailPost", (plat[0] + px, plat[1] + py, plat[2] + 0.15), 0.035, 0.85,
          hub, vertices=8)
for py in (-0.48, 0.48):
    seg("Rail", (plat[0] - 0.68, plat[1] + py, plat[2] + 0.55),
        (plat[0] + 0.68, plat[1] + py, plat[2] + 0.55), 0.03, hub, vertices=8)

# ---------------------------------------------------------------- dual arms
# torso/base block between arms
C.box("ArmBase", (plat[0] + 0.15, plat[1] + 0.1, plat[2] + 0.28),
      (0.85, 0.6, 0.75), arm_blue, bevel_w=0.08)
C.box("SensorHead", (plat[0] + 0.15, plat[1] + 0.1, plat[2] + 0.85),
      (0.42, 0.34, 0.3), dark_metal, bevel_w=0.05)
C.cyl("CamLensL", (plat[0] + 0.02, plat[1] + 0.30, plat[2] + 0.88), 0.06, 0.06,
      screen, rot=(math.pi / 2, 0, 0))
C.cyl("CamLensR", (plat[0] + 0.28, plat[1] + 0.30, plat[2] + 0.88), 0.06, 0.06,
      screen, rot=(math.pi / 2, 0, 0))
C.sphere("ArmBeacon", (plat[0] + 0.15, plat[1] - 0.1, plat[2] + 1.08), 0.07,
         beacon_mat)


def robot_arm(shoulder, elbow, wrist, grip_pt, tool="gripper"):
    seg("UpperArm", shoulder, elbow, 0.16, arm_white, vertices=16)
    seg("Forearm", elbow, wrist, 0.13, arm_white, vertices=16)
    joint("Shoulder", shoulder, 0.23, arm_blue)
    joint("Elbow", elbow, 0.19, arm_blue)
    joint("Wrist", wrist, 0.15, dark_metal)
    # orange insulating sleeve on forearm (live-line signature)
    a = Vector(elbow).lerp(Vector(wrist), 0.18)
    b = Vector(elbow).lerp(Vector(wrist), 0.82)
    seg("ArmInsulSleeve", tuple(a), tuple(b), 0.165, insul_orange, vertices=16)
    if tool == "gripper":
        seg("ToolNeck", wrist, grip_pt, 0.07, dark_metal, vertices=10)
        for s in (-1, 1):
            tip = (grip_pt[0] + 0.16, grip_pt[1] + 0.10 * s, grip_pt[2] + 0.05)
            seg("GripperFinger", grip_pt, tip, 0.04, hub, vertices=8)
    else:  # cutter / compression tool
        seg("ToolNeck", wrist, grip_pt, 0.08, dark_metal, vertices=10)
        C.box("CutterHead", grip_pt, (0.34, 0.2, 0.3), boom_orange,
              rot=(0, 0.4, 0.3), bevel_w=0.03)
        C.cyl("CutterJaw", (grip_pt[0] + 0.12, grip_pt[1], grip_pt[2] + 0.14),
              0.09, 0.22, hub, rot=(math.pi / 2, 0, 0), vertices=12)


# right arm holds the jumper wire at grip point; left arm brings cutter
# toward the middle phase / insulating cover
robot_arm((plat[0] + 0.62, plat[1] + 0.15, plat[2] + 0.45),
          (2.85, 1.75, 9.15), (2.55, 2.15, 9.42), grip, tool="gripper")
robot_arm((plat[0] - 0.32, plat[1] + 0.15, plat[2] + 0.45),
          (1.35, 2.55, 9.35), (2.15, 2.85, 9.85), (2.75, 3.05, 10.05),
          tool="cutter")
# small arc glow where cutter nears the live conductor
C.sphere("ArcGlow", (2.92, 3.12, 10.12), 0.09, spark_mat, segments=10)

# fiber-optic tether from platform down the boom to the truck (comms link)
sag_wire("Fiber", (plat[0] - 0.3, plat[1] - 0.4, plat[2] - 0.3),
         (boom_mid[0] - 0.35, boom_mid[1] - 0.4, boom_mid[2]),
         sag=0.35, radius=0.025, mat=dark_metal, n=10)
sag_wire("Fiber2", (boom_mid[0] - 0.35, boom_mid[1] - 0.4, boom_mid[2]),
         (ped[0] - 0.4, ped[1] - 0.5, 2.0), sag=0.3, radius=0.025,
         mat=dark_metal, n=10)

# ---------------------------------------------------------------- operator
def worker(x, y, xr=False):
    for sx in (-0.14, 0.14):
        C.cyl("Leg", (x + sx, y, 0.45), 0.11, 0.9, navy, vertices=12)
        C.box("Boot", (x + sx, y + 0.06, 0.06), (0.16, 0.32, 0.12), dark_metal)
    C.box("Torso", (x, y, 1.28), (0.52, 0.3, 0.72), hivis, bevel_w=0.07)
    C.box("Stripe", (x, y, 1.12), (0.54, 0.32, 0.09), white)
    C.sphere("Head", (x, y, 1.86), 0.16, skin)
    helm = C.sphere("Helmet", (x, y, 1.97), 0.2, helmet_mat)
    helm.scale = (1.0, 1.05, 0.72)
    C.cyl("HelmetBrim", (x, y, 1.92), 0.27, 0.04, helmet_mat, vertices=20)
    if xr:
        # XR headset over eyes, facing +y toward the pole
        C.box("XRHeadset", (x, y + 0.13, 1.87), (0.34, 0.16, 0.17),
              dark_metal, bevel_w=0.04)
        C.box("XRGlow", (x, y + 0.215, 1.87), (0.26, 0.02, 0.06), screen)
        seg("XRStrap", (x - 0.17, y + 0.05, 1.92), (x + 0.17, y - 0.14, 1.95),
            0.035, dark_metal, vertices=8)
        # both hands raised holding XR controllers, mirroring the arms
        for sx, hz in ((-0.42, 1.55), (0.42, 1.72)):
            seg("Arm", (x + sx * 0.72, y, 1.5), (x + sx, y + 0.34, hz),
                0.09, hivis, vertices=10)
            C.box("XRController", (x + sx, y + 0.42, hz + 0.05),
                  (0.11, 0.2, 0.09), dark_metal, rot=(0.5, 0, 0), bevel_w=0.03)
            C.sphere("CtrlGlow", (x + sx, y + 0.50, hz + 0.10), 0.035, screen)
    else:
        for sx in (-0.36, 0.36):
            C.cyl("Arm", (x + sx, y, 1.22), 0.09, 0.68, hivis,
                  rot=(0, 0, math.radians(8 if sx < 0 else -8)), vertices=12)


# operator on the road, well clear of the pole, looking up at the arms
worker(3.4, -4.6, xr=True)
worker(5.1, -4.0, xr=False)
# control station table with monitor next to operator
C.box("CtrlTable", (2.2, -4.9, 0.55), (1.1, 0.55, 0.08), dark_metal)
for lx, ly in ((-0.48, -0.2), (0.48, -0.2), (-0.48, 0.2), (0.48, 0.2)):
    C.cyl("TableLeg", (2.2 + lx, -4.9 + ly, 0.26), 0.03, 0.52, hub, vertices=8)
C.box("Monitor", (2.2, -5.05, 1.05), (0.85, 0.06, 0.52), dark_metal,
      rot=(-0.15, 0, 0), bevel_w=0.02)
C.box("MonitorScreen", (2.2, -5.01, 1.06), (0.76, 0.02, 0.43), screen,
      rot=(-0.15, 0, 0))

# safety cones + barrier tape zone around truck/pole
for cx, cy in ((-5.6, -3.4), (-5.6, 1.6), (3.2, -3.6), (6.4, -2.2),
               (6.4, 2.2), (0.5, 3.9)):
    C.cone("Cone", (cx, cy, 0.35), 0.22, 0.7, cone_mat, vertices=14)
    C.cyl("ConeBand", (cx, cy, 0.38), 0.155, 0.14, white, vertices=14)
    C.box("ConeBase", (cx, cy, 0.03), (0.42, 0.42, 0.05), cone_mat)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(55), 0, math.radians(-125)), energy=2.2,
            color=(1.0, 0.96, 0.88), angle=4)
C.point_light("ArcLight", (2.92, 2.7, 10.12), color=(0.65, 0.8, 1.0),
              power=260, radius=0.25)
C.point_light("OperatorFill", (3.4, -7.5, 3.2), color=(0.85, 0.9, 1.0),
              power=160, radius=0.6)

C.set_camera((15.5, -20.5, 8.6), (0.4, 0.8, 4.3), lens=34, fstop=6.0,
             focus_loc=(plat[0], plat[1], plat[2]))

C.finish("liveline", samples=96)
