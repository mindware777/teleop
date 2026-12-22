"""Enclosed blast room scene: a gantry-mounted telescopic blast-cleaning
robot arm (Blastman B20CS class) strips a barge hull inside a sealed
blast room while the operator steers it by joystick from a separate
air-conditioned, dust- and sound-proof cabin on its own gantry.
Nobody stands in the grit stream: respirable dust, rebounding steel
grit and 90-115 dB noise stay inside the room.
Run: blender -b --python blastroom.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(22)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.34, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=10.0,
                      tint=(0.38, 0.38, 0.40), rough_scale=0.6)
wall_mat = C.pbr("RoomWall", (0.26, 0.29, 0.33), roughness=0.92, bump=0.25,
                 noise_scale=5.0)
wall_dark = C.pbr("RoomWallDark", (0.24, 0.26, 0.29), roughness=0.95)
steel = C.pbr("Steel", (0.58, 0.61, 0.64), metallic=0.35, roughness=0.42)
steel_dark = C.pbr("SteelDark", (0.28, 0.30, 0.34), metallic=0.35, roughness=0.52)
hull_mat = C.tex_pbr("HullRust", "metal_plate", repeat=5.0,
                     tint=(0.58, 0.44, 0.34), rough_scale=0.85)
hull_inner = C.pbr("HullInner", (0.20, 0.15, 0.11), roughness=0.95, bump=0.4,
                   noise_scale=8.0)
clean_mat = C.pbr("BlastedSteel", (0.42, 0.46, 0.50), metallic=0.45,
                  roughness=0.38)
arm_mat = C.pbr("BlastmanBlue", (0.015, 0.09, 0.32), metallic=0.3, roughness=0.45)
arm_light = C.pbr("ArmLight", (0.80, 0.82, 0.84), metallic=0.3, roughness=0.45)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.08), roughness=0.8)
screen = C.pbr("Screen", (0.08, 0.40, 0.62), emission=(0.12, 0.45, 0.8),
               emission_strength=2.4)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
lamp_mat = C.pbr("LampPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                 emission_strength=2.2)
grit_mat = C.pbr("SteelGrit", (0.16, 0.15, 0.13), roughness=1.0, bump=0.5,
                 noise_scale=14.0)
dust_mat = C.pbr("DustMote", (0.30, 0.28, 0.24), roughness=1.0)
spray_mat = C.pbr("GritSpray", (0.62, 0.54, 0.40), roughness=0.9,
                  emission=(0.4, 0.32, 0.18), emission_strength=0.3)
patch_mat = C.pbr("ScalePatchMat", (0.14, 0.10, 0.07), roughness=1.0)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def beam(name, a, b, w, h, mat):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.box(name, tuple(mid), (w, h, (b - a).length), mat, bevel_w=0.035)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


# ---------------------------------------------------------------- blast room shell
C.box("Floor", (0, 0, -0.06), (20.0, 12.5, 0.12), floor_mat)
C.box("BackWall", (0, 5.9, 4.75), (20.0, 0.5, 9.5), wall_mat)
for sx in (-1, 1):
    C.box("SideWall", (sx * 9.75, 0, 4.75), (0.5, 12.5, 9.5), wall_mat)
# wall panel ribs + horizontal stiffeners (blast rooms are steel-clad)
for i in range(13):
    C.box("WallRib", (-9.0 + i * 1.5, 5.6, 4.75), (0.18, 0.14, 9.5), wall_dark)
for wz in (2.4, 4.8, 7.2):
    C.box("WallStiffener", (0, 5.58, wz), (19.5, 0.16, 0.3), wall_dark)
for sx in (-1, 1):
    for i in range(7):
        C.box("SideRib", (sx * 9.45, -4.5 + i * 1.5, 4.75), (0.14, 0.18, 9.5),
              wall_dark)
# ceiling light panels + dust-extraction duct along the back wall
for lx in (-6.5, -2.2, 2.2, 6.5):
    C.box("CeilLight", (lx, -0.5, 9.35), (2.6, 0.8, 0.12), lamp_mat)
seg("ExtractDuct", (-9.2, 5.1, 8.3), (9.2, 5.1, 8.3), 0.55, steel_dark,
    vertices=20)
for lx in (-6.0, 0.0, 6.0):
    C.box("ExtractHood", (lx, 5.15, 7.45), (2.2, 0.7, 0.9), steel_dark,
          bevel_w=0.04)
# reclaim floor: grated strips where spent grit falls through
for i in range(16):
    C.box("ReclaimGrate", (-7.5 + i * 1.0, -3.1, 0.03), (0.82, 1.5, 0.06), dark)
    C.box("ReclaimGrate", (-7.5 + i * 1.0, 3.6, 0.03), (0.82, 1.3, 0.06), dark)
# warning stripes along the front edge of the work zone
for i in range(18):
    C.box("FloorStripe", (-8.5 + i * 1.0, -4.35, 0.025), (0.55, 0.3, 0.03),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- barge hull section
# Long steel hull on keel blocks; front side faces the camera/robot.
HY = 0.9            # hull centre depth
HW = 2.25           # half width
for kx in (-5.2, -3.1, -1.0, 1.1, 3.2, 5.3):
    C.box("KeelBlock", (kx, HY, 0.42), (0.7, 2.6, 0.84), steel_dark)
    C.box("KeelTimber", (kx, HY, 0.9), (0.8, 2.8, 0.14), hull_inner)
# bottom shell + raked bow/stern ends
C.box("HullBottom", (0, HY, 1.12), (11.6, HW * 2, 0.3), hull_mat, bevel_w=0.05)
for sx in (-1, 1):
    rake = C.box("HullRake", (sx * 6.0, HY, 2.3), (1.1, HW * 2, 2.5),
                 hull_mat, rot=(0, sx * 0.45, 0), bevel_w=0.05)
# side shells (front side is the work face) + deck rim / coaming
C.box("HullSideFront", (0, HY - HW, 2.75), (12.4, 0.22, 3.3), hull_mat)
C.box("HullSideBack", (0, HY + HW, 2.75), (12.4, 0.22, 3.3), hull_mat)
C.box("DeckRimFront", (0, HY - HW, 4.48), (12.6, 0.5, 0.22), steel_dark)
C.box("DeckRimBack", (0, HY + HW, 4.48), (12.6, 0.5, 0.22), steel_dark)
for sx in (-1, 1):
    C.box("DeckRimEnd", (sx * 6.25, HY, 4.48), (0.5, HW * 2, 0.22), steel_dark)
# vertical stiffener ribs on the front shell
for i in range(15):
    C.box("HullRib", (-5.6 + i * 0.8, HY - HW - 0.14, 2.75),
          (0.13, 0.07, 3.2), hull_inner)
# hold interior: transverse bulkheads + longitudinal girders seen from above
for bx in (-3.9, 0.0, 3.9):
    C.box("Bulkhead", (bx, HY, 2.6), (0.18, HW * 2 - 0.3, 3.0), hull_inner)
for gy in (-1.2, 0.0, 1.2):
    C.box("Girder", (0, HY + gy, 1.45), (11.4, 0.16, 0.45), hull_inner)
# already-blasted bright band on the front shell, left of the work point
C.box("CleanedBand", (-3.6, HY - HW - 0.13, 2.9), (4.6, 0.05, 2.2), clean_mat)
C.box("CleanedBand2", (-3.6, HY - HW - 0.13, 1.62), (4.6, 0.05, 0.35), clean_mat)
# rust streaks / scale patches still waiting on the right half
for i in range(16):
    px = random.uniform(0.6, 5.9)
    pz = random.uniform(1.5, 4.15)
    s = random.uniform(0.12, 0.28)
    p = C.sphere("ScalePatch", (px, HY - HW - 0.16, pz), s, patch_mat,
                 segments=8)
    p.scale = (1.4, 0.12, 0.85)

# ---------------------------------------------------------------- robot gantry + arm
# Longitudinal runway rails high on both side walls; the robot bridge
# spans the room depth, the cabin has its own separate bridge (B20CS).
for ry in (-4.6, 4.9):
    C.box("RunwayRail", (0, ry, 8.55), (18.6, 0.34, 0.42), steel_dark)
    for i in range(10):
        C.box("RailBracket", (-8.1 + i * 1.8, ry, 8.05), (0.22, 0.3, 0.7),
              steel_dark)
RX = -0.7           # robot bridge position along the room
C.box("RobotBridge", (RX, 0.15, 8.28), (0.85, 10.1, 0.62), arm_mat, bevel_w=0.05)
C.box("BridgeStripe", (RX, -4.72, 8.28), (0.87, 0.3, 0.4), yellow_mat)
for ry in (-4.6, 4.9):
    C.box("BridgeTruck", (RX, ry, 8.62), (1.5, 0.8, 0.5), steel_dark)
    for wx in (-0.45, 0.45):
        C.cyl("BridgeWheel", (RX + wx, ry, 8.42), 0.2, 0.14, dark,
              rot=(math.pi / 2, 0, 0), vertices=16)
# carriage + slewing telescope mast hanging from the bridge
CY = -2.55          # carriage depth: in front of the hull face
C.box("Carriage", (RX, CY, 7.78), (1.25, 1.25, 0.55), steel_dark, bevel_w=0.05)
C.cyl("SlewRing", (RX, CY, 7.38), 0.46, 0.3, dark, vertices=22)
C.box("MastOuter", (RX, CY, 6.35), (0.66, 0.66, 1.85), arm_mat, bevel_w=0.05)
C.box("MastInner", (RX, CY, 5.02), (0.5, 0.5, 1.15), arm_light, bevel_w=0.04)
C.box("MastCollar", (RX, CY, 5.55), (0.8, 0.8, 0.3), steel_dark)
# articulated boom: shoulder -> elbow -> wrist -> nozzle, aimed at hull face
work_pt = Vector((0.55, HY - HW - 0.18, 2.95))   # spot being blasted now
shoulder = Vector((RX, CY, 4.55))
elbow = Vector((RX + 0.55, CY + 0.25, 3.55))
wrist = Vector((0.05, CY + 0.55, 3.12))
C.sphere("Shoulder", tuple(shoulder), 0.36, steel_dark, segments=16)
beam("BoomUpper", tuple(shoulder), tuple(elbow), 0.54, 0.6, arm_mat)
C.cyl("Elbow", tuple(elbow), 0.31, 0.6, steel_dark, rot=(0, 0, math.pi / 2),
      vertices=18)
beam("BoomFore", tuple(elbow), tuple(wrist), 0.44, 0.5, arm_mat)
C.sphere("Wrist", tuple(wrist), 0.25, steel_dark, segments=14)
seg("BoomCyl", tuple(shoulder + Vector((-0.3, -0.32, -0.5))),
    tuple(elbow + Vector((-0.2, -0.32, 0.25))), 0.09, steel, vertices=10)
# nozzle head + blast hose back up the mast to the bridge
nozzle_tip = wrist + (work_pt - wrist).normalized() * 0.55
beam("NozzleHead", tuple(wrist), tuple(nozzle_tip), 0.3, 0.34, dark)
seg("Nozzle", tuple(nozzle_tip), tuple(nozzle_tip +
    (work_pt - wrist).normalized() * 0.3), 0.075, steel, vertices=12)
seg("BlastHose1", tuple(wrist + Vector((-0.15, -0.3, 0.15))),
    tuple(elbow + Vector((-0.3, -0.35, 0.3))), 0.085, dark, vertices=10)
seg("BlastHose2", tuple(elbow + Vector((-0.3, -0.35, 0.3))),
    (RX - 0.42, CY - 0.2, 5.6), 0.085, dark, vertices=10)
seg("BlastHose3", (RX - 0.42, CY - 0.2, 5.6), (RX - 0.42, CY + 1.6, 8.1),
    0.085, dark, vertices=10)
# camera + work light on the boom (operator's close-up eyes)
C.box("BoomCam", tuple(elbow + Vector((0.15, -0.45, 0.42))), (0.3, 0.2, 0.2),
      dark, rot=(-0.5, 0, 0.5), bevel_w=0.03)
C.box("BoomLamp", tuple(shoulder + Vector((0.5, -0.45, 0.3))), (0.38, 0.1, 0.2),
      lamp_mat, rot=(-0.6, 0, 0.4))
# grit stream: faint cone + dense particle spray + rebound fan
stream_dir = (work_pt - nozzle_tip)
stream_len = stream_dir.length
cone = C.cone("GritStream", tuple(nozzle_tip + stream_dir * 0.5), 0.55,
              stream_len, spray_mat, vertices=20)
cone.rotation_euler = (-stream_dir).to_track_quat('Z', 'Y').to_euler()
for i in range(90):
    t = random.random() ** 0.7
    spread = 0.05 + t * 0.4
    p = nozzle_tip + stream_dir * t + Vector((
        random.uniform(-spread, spread), random.uniform(-spread, spread) * 0.4,
        random.uniform(-spread, spread)))
    C.sphere("GritParticle", tuple(p), random.uniform(0.025, 0.055), spray_mat,
             segments=6)
for i in range(46):   # rebounding grit falling off the hull face
    t = random.random()
    p = work_pt + Vector((random.uniform(-0.8, 0.8) * (0.3 + t),
                          -0.15 - t * random.uniform(0.4, 1.6),
                          random.uniform(-0.5, 0.5) - t * t * 2.4))
    C.sphere("ReboundGrit", tuple(p), random.uniform(0.02, 0.05), grit_mat,
             segments=6)
# bright impact spot + dust cloud around the work point
spot = C.sphere("ImpactSpot", tuple(work_pt + Vector((0, -0.06, 0))), 0.26,
                spray_mat, segments=12)
spot.scale = (1.25, 0.3, 1.0)
for i in range(42):
    C.sphere("Dust", (work_pt.x + random.uniform(-2.6, 2.6),
                      work_pt.y - random.uniform(0.2, 2.4),
                      work_pt.z + random.uniform(-1.6, 2.2)),
             random.uniform(0.02, 0.055), dust_mat, segments=8)
for i in range(30):
    C.sphere("DustFar", (random.uniform(-7.5, 7.5), random.uniform(-3.5, 3.5),
                         random.uniform(1.0, 7.5)),
             random.uniform(0.02, 0.05), dust_mat, segments=8)

# ---------------------------------------------------------------- operator cabin (separate gantry)
KX = 3.6
C.box("CabinBridge", (KX, 0.15, 8.28), (0.7, 10.1, 0.55), steel_dark,
      bevel_w=0.05)
for ry in (-4.6, 4.9):
    C.box("CabinTruck", (KX, ry, 8.62), (1.3, 0.8, 0.5), steel_dark)
KY = -3.35
C.box("CabinCarriage", (KX, KY, 7.82), (1.1, 1.1, 0.5), steel_dark, bevel_w=0.05)
C.box("CabinMast", (KX, KY, 6.55), (0.5, 0.5, 2.1), arm_light, bevel_w=0.04)
C.box("CabinMastInner", (KX, KY, 5.62), (0.38, 0.38, 0.7), steel_dark)
# cabin body: white shell, big glass front facing the work point (-X side
# and front), roof AC unit, door on the back
CAB = Vector((KX, KY, 4.35))
# hollow cabin shell (panels, not a solid block) so the operator shows
C.box("CabinBack", tuple(CAB + Vector((0, 0.8, 0))), (1.9, 0.12, 2.15), arm_light, bevel_w=0.04)
C.box("CabinFloor", tuple(CAB + Vector((0, 0, -1.02))), (1.9, 1.7, 0.14), steel_dark)
C.box("CabinFrontLow", tuple(CAB + Vector((0, -0.8, -0.72))), (1.9, 0.12, 0.72), arm_light, bevel_w=0.04)
C.box("CabinSideR", tuple(CAB + Vector((0.9, 0, 0))), (0.12, 1.7, 2.15), arm_light, bevel_w=0.04)
C.box("CabinSideLLow", tuple(CAB + Vector((-0.9, 0, -0.72))), (0.12, 1.7, 0.72), arm_light, bevel_w=0.04)
for _px in (-0.9, 0.9):
    C.box("CabinPillar", tuple(CAB + Vector((_px, -0.8, 0.35))), (0.14, 0.14, 1.45), steel_dark)
C.box("CabinRoof", tuple(CAB + Vector((0, 0, 1.16))), (2.0, 1.8, 0.16),
      steel_dark)
C.box("CabinAC", tuple(CAB + Vector((0.45, 0.35, 1.48))), (0.85, 0.8, 0.5),
      steel, bevel_w=0.04)
glass = C.pbr("CabinGlass", (0.10, 0.28, 0.42), metallic=0.1, roughness=0.12,
              emission=(0.08, 0.2, 0.32), emission_strength=0.5)
_bsdf = glass.node_tree.nodes["Principled BSDF"]
_bsdf.inputs["Alpha"].default_value = 0.38
try:
    glass.surface_render_method = "BLENDED"
except Exception:
    pass
C.box("CabinGlassFront", tuple(CAB + Vector((-0.55, -0.87, 0.28))),
      (0.95, 0.06, 1.25), glass)
C.box("CabinGlassSide", tuple(CAB + Vector((-0.97, -0.2, 0.28))),
      (0.06, 1.15, 1.25), glass)
C.box("CabinStripe", tuple(CAB + Vector((0, -0.87, -0.78))), (1.92, 0.05, 0.3),
      arm_mat)
# operator seated inside, visible through the glass, hands on joysticks
OX, OY, OZ = KX - 0.35, KY - 0.25, CAB.z - 0.55
C.box("OpSeat", (OX + 0.25, OY + 0.3, OZ + 0.15), (0.55, 0.55, 0.85), navy,
      bevel_w=0.06)
C.box("OpTorso", (OX, OY, OZ + 0.62), (0.52, 0.34, 0.72), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX - 0.05, OY - 0.05, OZ + 1.22), 0.16, skin)
hat = C.sphere("HardHat", (OX - 0.05, OY - 0.05, OZ + 1.31), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.3, 0.3):
    seg("OpArm", (OX + sx, OY, OZ + 0.85), (OX + sx * 0.8 - 0.18, OY - 0.42,
                                            OZ + 0.42), 0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.8 - 0.18, OY - 0.44, OZ + 0.42), 0.065,
             skin, segments=10)
C.box("Console", (OX - 0.28, OY - 0.52, OZ + 0.32), (0.95, 0.3, 0.34), dark,
      bevel_w=0.03)
C.box("ConsoleScreen", (OX - 0.28, OY - 0.6, OZ + 0.62), (0.62, 0.05, 0.4),
      screen, rot=(-0.35, 0, 0))
for sx in (-0.24, 0.24):
    C.cyl("Joystick", (OX - 0.28 + sx, OY - 0.44, OZ + 0.55), 0.028, 0.16,
          red_mat, vertices=8)
# beacons on bridge + cabin
for bx, by, bz in ((RX, -4.6, 9.05), (KX, KY, CAB.z + 1.85)):
    C.cyl("BeaconBase", (bx, by, bz), 0.1, 0.12, dark, vertices=12)
    C.sphere("Beacon", (bx, by, bz + 0.17), 0.13, beacon, segments=12)

# ---------------------------------------------------------------- blast pot + grit piles
PX, PY = -6.9, -3.3
C.cyl("BlastPot", (PX, PY, 1.05), 0.72, 1.9, arm_mat, vertices=24)
C.cone("BlastPotCone", (PX, PY, 0.12), 0.72, 0.5, steel_dark,
       rot=(math.pi, 0, 0), vertices=24)
C.cyl("BlastPotLid", (PX, PY, 2.08), 0.5, 0.18, steel_dark, vertices=20)
for lx in (-0.55, 0.55):
    C.box("PotLeg", (PX + lx, PY, 0.3), (0.14, 0.14, 0.62), steel_dark)
seg("PotHose", (PX + 0.5, PY + 0.3, 1.7), (-4.6, -3.6, 0.25), 0.09, dark,
    vertices=10)
seg("PotHose2", (-4.6, -3.6, 0.25), (RX - 0.42, CY + 0.45, 0.25), 0.09, dark,
    vertices=10)
seg("PotHose3", (RX - 0.42, CY + 0.45, 0.25), (RX - 0.42, CY + 0.45, 5.6), 0.09,
    dark, vertices=10)
for gx, gy, gs in ((5.9, -3.4, 1.15), (7.3, -2.7, 0.8), (-5.4, 3.9, 0.95)):
    pile = C.cone("GritPile", (gx, gy, gs * 0.32), gs, gs * 0.64, grit_mat,
                  vertices=22)
# spare nozzle crate + barrel near the wall
C.box("Crate", (7.6, -4.2, 0.4), (1.1, 0.8, 0.8), hull_inner, bevel_w=0.03)
C.cyl("Barrel", (8.55, -3.6, 0.55), 0.36, 1.1, arm_mat, vertices=18)

# ---------------------------------------------------------------- lights/camera
C.point_light("HallLight1", (-5.0, -3.5, 8.6), color=(0.92, 0.94, 1.0),
              power=900, radius=0.9)
C.point_light("HallLight2", (5.5, -3.0, 8.6), color=(0.92, 0.94, 1.0),
              power=800, radius=0.9)
C.point_light("WorkLight", tuple(work_pt + Vector((-1.6, -2.6, 1.6))),
              color=(1.0, 0.9, 0.74), power=420, radius=0.5)
C.point_light("CabinLight", (KX - 1.5, KY - 2.2, 5.6), color=(0.85, 0.9, 1.0),
              power=220, radius=0.4)
C.point_light("HullLight", (0, -5.5, 5.5), color=(0.9, 0.92, 1.0),
              power=350, radius=0.7)

C.set_camera((0.6, -22.5, 8.8), (0.2, 0.6, 3.5), lens=35, fstop=6.0,
             focus_loc=(0.0, -1.4, 3.2))

C.finish("blastroom", samples=96)
