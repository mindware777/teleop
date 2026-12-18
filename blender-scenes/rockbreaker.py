"""Underground crusher chamber scene: a fixed pedestal rock-breaker boom
striking a bridged oversize boulder over the grizzly / gyratory crusher
mouth, while the operator works from a protected control cabin niche
outside the chamber. Nobody stands in the chamber while it runs.
Run: blender -b --python rockbreaker.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(18)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.22, rotation=10)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=9.0,
                      tint=(0.40, 0.40, 0.42), rough_scale=0.6)
rock_wall = C.tex_pbr("RockWall", "dry_ground_01", repeat=9.0,
                      tint=(0.30, 0.27, 0.24), rough_scale=0.9)
steel = C.pbr("Steel", (0.50, 0.53, 0.56), metallic=0.8, roughness=0.38)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
boom_yellow = C.pbr("BoomYellow", (0.72, 0.42, 0.02), metallic=0.25, roughness=0.42)
boom_orange = C.pbr("BoomOrange", (0.62, 0.20, 0.02), metallic=0.25, roughness=0.45)
crusher_blue = C.pbr("CrusherBlue", (0.10, 0.22, 0.38), metallic=0.35, roughness=0.5)
ore = C.pbr("OreRock", (0.26, 0.22, 0.18), roughness=0.96, bump=0.4, noise_scale=7.0)
ore_dark = C.pbr("OreDark", (0.20, 0.17, 0.14), roughness=0.97, bump=0.4, noise_scale=9.0)
ore_light = C.pbr("OreLight", (0.36, 0.31, 0.25), roughness=0.95, bump=0.35, noise_scale=6.0)
glass = C.pbr("CabinGlass", (0.45, 0.62, 0.68), metallic=0.1, roughness=0.12)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
screen = C.pbr("Screen", (0.1, 0.45, 0.65), emission=(0.15, 0.5, 0.8),
               emission_strength=2.4)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.15, 0.05),
               emission_strength=5.0)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
dust_mat = C.pbr("DustPuff", (0.48, 0.43, 0.37), roughness=1.0)
belt_mat = C.pbr("Belt", (0.07, 0.07, 0.08), roughness=0.9)
mist_mat = C.pbr("Mist", (0.65, 0.78, 0.85), roughness=0.3)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def beam(name, a, b, w, h, mat):
    """Box beam between two points (boom sections)."""
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.box(name, tuple(mid), (w, h, (b - a).length), mat, bevel_w=0.04)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def boulder(name, loc, r, mat=ore):
    obj = C.sphere(name, loc, r, mat, segments=14)
    obj.scale = (random.uniform(0.85, 1.25), random.uniform(0.8, 1.1),
                 random.uniform(0.65, 0.95))
    obj.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3),
                          random.uniform(0, 3))
    return obj


# ---------------------------------------------------------------- chamber (cutaway)
C.box("Floor", (0, -1.0, -0.06), (17, 15, 0.12), floor_mat)
C.box("BackWall", (0, 5.2, 3.2), (17, 0.8, 6.4), rock_wall)
C.box("LeftWall", (-8.0, 0, 3.2), (0.8, 12, 6.4), rock_wall)
C.box("RightWall", (8.0, 0, 3.2), (0.8, 12, 6.4), rock_wall)
# shotcrete arch ribs + rock bolts on the back wall
for rx in (-6.0, -2.0, 2.0, 6.0):
    C.box("ArchRib", (rx, 4.72, 3.0), (0.35, 0.25, 6.0), dark)
C.box("ArchBeam", (0, 4.72, 5.95), (16.0, 0.25, 0.4), dark)
for i in range(26):
    bx = random.uniform(-7.4, 7.4)
    bz = random.uniform(0.6, 5.6)
    C.cyl("RockBolt", (bx, 4.76, bz), 0.045, 0.08, steel,
          rot=(math.pi / 2, 0, 0), vertices=8)
# ventilation duct along the ceiling + cable tray
seg("VentDuct", (-7.6, 3.9, 5.55), (7.6, 3.9, 5.55), 0.42, steel, vertices=20)
for vx in (-5.0, 0.0, 5.0):
    C.torus("VentBand", (vx, 3.9, 5.55), 0.44, 0.045, dark,
            rot=(0, math.pi / 2, 0))
C.box("CableTray", (0, 4.45, 4.85), (15.5, 0.28, 0.1), dark)
for lx in (-5.5, -1.5, 2.5, 6.0):
    C.box("CeilLight", (lx, 2.2, 5.75), (1.7, 0.55, 0.08),
          C.pbr("CeilPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                emission_strength=1.9))
    seg("LightDrop", (lx, 2.2, 5.8), (lx, 3.6, 6.3), 0.03, dark, vertices=6)
# ore pass chute dropping ore in from the back-left, above the crusher
beam("OrePass", (-6.4, 4.4, 5.6), (-3.4, 2.2, 3.6), 1.15, 1.15, crusher_blue)
C.box("OrePassMouth", (-3.25, 2.05, 3.35), (1.35, 1.35, 0.5), dark,
      rot=(0.5, 0, -0.45), bevel_w=0.04)

# ---------------------------------------------------------------- crusher + grizzly (centre-left)
GX, GY = -2.1, 0.9
# concrete foundation block with a pit mouth
C.box("CrusherFoundation", (GX, GY, 0.55), (4.6, 3.8, 1.1), floor_mat, bevel_w=0.04)
C.box("PitMouth", (GX, GY, 1.13), (3.7, 2.9, 0.1), dark)
# gyratory crusher body: shell, mantle cone, spider arms
C.cyl("CrusherShell", (GX, GY, 1.75), 1.72, 1.25, crusher_blue, vertices=32)
C.torus("CrusherRim", (GX, GY, 2.38), 1.72, 0.1, steel)
C.cone("Mantle", (GX, GY, 2.55), 0.78, 1.15, steel, vertices=28)
C.cyl("MantleCap", (GX, GY, 3.18), 0.3, 0.22, dark, vertices=18)
for i in range(3):
    a = math.radians(30 + i * 120)
    seg("SpiderArm", (GX, GY, 3.1),
        (GX + 1.7 * math.cos(a), GY + 1.7 * math.sin(a), 2.55), 0.13, dark,
        vertices=10)
# grizzly bars over the feed opening beside the mantle
for i in range(7):
    C.box("GrizzlyBar", (GX - 1.45 + i * 0.48, GY - 1.55, 2.42),
          (0.17, 1.15, 0.16), steel)
C.box("GrizzlyFrame", (GX, GY - 2.08, 2.36), (3.7, 0.2, 0.24), dark)
# bridged oversize boulders jammed over the mouth — the hammer's target
boulder("BridgeBoulder", (GX + 0.55, GY + 0.25, 3.05), 0.95, ore_light)
boulder("Boulder2", (GX - 0.95, GY - 0.55, 2.8), 0.72, ore)
boulder("Boulder3", (GX + 1.25, GY - 0.85, 2.62), 0.58, ore_dark)
boulder("Boulder4", (GX - 1.35, GY + 0.75, 2.66), 0.55, ore)
boulder("Boulder5", (GX + 0.1, GY - 1.35, 2.55), 0.5, ore_light)
# crack lines + fresh fragments where the chisel strikes
for i, rz in enumerate((0.4, 1.15, 2.2)):
    C.box("Crack", (GX + 0.55, GY + 0.25, 3.72), (0.95, 0.05, 0.05), dark,
          rot=(0.25, 0, rz))
for i in range(14):
    boulder("Fragment", (GX + random.uniform(-1.7, 1.8),
                         GY + random.uniform(-1.7, 1.3), 2.5),
            random.uniform(0.1, 0.26), ore_dark if i % 2 else ore)
# dust puffs around the strike point + suppression spray cones
for i in range(4):
    d = C.sphere("Dust", (GX + 0.55 + random.uniform(-0.9, 0.9),
                          GY + 0.25 + random.uniform(-0.8, 0.8),
                          3.75 + random.uniform(0, 0.55)),
                 random.uniform(0.13, 0.26), dust_mat, segments=10)
    d.scale = (1.25, 1.1, 0.55)
for sx, sy in ((GX - 2.15, GY - 1.9), (GX + 2.15, GY + 1.9)):
    seg("SprayPipe", (sx, sy, 3.6), (sx, sy, 2.4), 0.05, steel, vertices=8)
    C.cyl("SprayNozzle", (sx, sy, 3.55), 0.09, 0.16, dark, vertices=10)
# discharge conveyor carrying crushed ore out to the front-left
beam("ConveyorFrame", (GX - 0.4, GY - 1.2, 0.75), (-6.9, -4.3, 0.55),
     1.05, 0.28, dark)
belt_a, belt_b = Vector((GX - 0.4, GY - 1.2, 0.95)), Vector((-6.9, -4.3, 0.75))
beam("ConveyorBelt", tuple(belt_a), tuple(belt_b), 0.9, 0.09, belt_mat)
for t in (0.12, 0.38, 0.64, 0.9):
    p = belt_a + (belt_b - belt_a) * t
    boulder("BeltOre", (p.x + random.uniform(-0.2, 0.2),
                        p.y + random.uniform(-0.2, 0.2), p.z + 0.13),
            random.uniform(0.14, 0.24), ore)
    seg("ConveyorLeg", (p.x, p.y, p.z - 0.15), (p.x, p.y, 0.02), 0.06, steel,
        vertices=8)
# safety fence + gate around the crusher (nobody inside while running)
for fx in (-4.9, -3.4, -1.9, -0.4, 1.1):
    C.cyl("FencePost", (fx, -2.15, 0.65), 0.05, 1.3, yellow_mat, vertices=8)
C.box("FenceRailT", (-1.9, -2.15, 1.28), (6.4, 0.06, 0.08), yellow_mat)
C.box("FenceRailM", (-1.9, -2.15, 0.75), (6.4, 0.05, 0.06), yellow_mat)
for i in range(13):
    C.box("FloorStripe", (-4.8 + i * 0.62, -2.55, 0.015), (0.34, 0.17, 0.03),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- fixed pedestal boom (centre-right)
PX, PY = 2.35, 1.55
C.box("Plinth", (PX, PY, 0.42), (1.9, 1.9, 0.84), floor_mat, bevel_w=0.04)
C.cyl("PedestalBase", (PX, PY, 1.12), 0.72, 0.58, dark, vertices=28)
C.cyl("SlewRing", (PX, PY, 1.52), 0.62, 0.24, steel, vertices=28)
C.box("BoomFoot", (PX, PY, 2.05), (1.05, 1.0, 0.85), boom_yellow, bevel_w=0.06)
for bx in (-0.68, 0.68):
    for by in (-0.68, 0.68):
        C.cyl("AnchorBolt", (PX + bx, PY + by, 0.92), 0.06, 0.18, steel, vertices=8)
# two-section boom reaching left over the crusher mouth
shoulder = Vector((PX - 0.25, PY, 2.45))
elbow = Vector((0.55, 1.35, 5.0))
wrist = Vector((-1.35, 1.15, 4.95))
beam("BoomMain", tuple(shoulder), tuple(elbow), 0.62, 0.78, boom_yellow)
beam("BoomStick", tuple(elbow), tuple(wrist), 0.46, 0.56, boom_orange)
for name, p, r in (("ShoulderPin", shoulder, 0.4), ("ElbowPin", elbow, 0.34),
                   ("WristPin", wrist, 0.28)):
    C.cyl(name, tuple(p), r, 0.85, dark, rot=(math.pi / 2, 0, 0), vertices=20)
# hydraulic lift + stick cylinders with chrome rods
seg("LiftCylinder", (PX + 0.35, PY - 0.45, 1.55), (1.55, 1.05, 3.35),
    0.16, dark, vertices=14)
seg("LiftRod", (1.55, 1.05, 3.35), (1.12, 1.22, 3.95), 0.09, steel, vertices=12)
seg("StickCylinder", (1.15, 1.5, 5.3), (-0.55, 1.28, 5.22), 0.13, dark,
    vertices=14)
seg("StickRod", (-0.55, 1.28, 5.22), (-1.15, 1.18, 5.05), 0.07, steel, vertices=12)
# hydraulic hammer hanging vertical from the wrist, chisel on the boulder
HX, HY = GX + 0.55, GY + 0.25
C.box("HammerBody", (HX, HY - 0.55, 4.62), (0.6, 0.6, 1.0), dark, bevel_w=0.05)
C.box("HammerBand", (HX, HY - 0.55, 4.98), (0.68, 0.68, 0.2), boom_orange)
seg("HammerLink", tuple(wrist), (HX, HY - 0.55, 5.15), 0.11, steel, vertices=10)
C.cone("Chisel", (HX, HY - 0.55, 3.82), 0.12, 0.72, steel,
       rot=(math.pi, 0, 0), vertices=14)
# hoses along the boom + down to the power pack
for dz in (0.42, 0.55):
    seg("BoomHose", tuple(shoulder + Vector((0, -0.42, dz * 0.4))),
        tuple(elbow + Vector((0, -0.42, 0.1))), 0.045, dark, vertices=8)
    seg("StickHose", tuple(elbow + Vector((0, -0.36, 0.1))),
        (HX + 0.1, HY - 0.45, 5.05), 0.04, dark, vertices=8)
# hydraulic power unit behind the pedestal
C.box("HPU", (4.35, 3.35, 0.78), (2.0, 1.05, 1.56), boom_yellow, bevel_w=0.05)
C.box("HPUVent", (4.35, 2.8, 1.05), (1.6, 0.06, 0.75), dark)
C.cyl("HPUMotor", (5.05, 3.35, 1.8), 0.3, 0.75, steel,
      rot=(0, math.pi / 2, 0), vertices=18)
for i, dz in enumerate((0.0, 0.16, -0.16)):
    seg("Hose", (3.5, 3.15, 0.95 + dz), (PX + 0.45, PY + 0.55, 1.35 + dz),
        0.045, dark, vertices=8)
# beacons + CCTV cameras watching the mouth (the operator's eyes)
for bx, by, bz in ((PX, PY, 2.72), (4.35, 3.35, 1.82)):
    C.cyl("BeaconBase", (bx, by, bz), 0.09, 0.1, dark, vertices=12)
    C.sphere("Beacon", (bx, by, bz + 0.17), 0.11, beacon, segments=12)
for cx, cy, cz in ((-5.3, -1.6, 3.4), (1.9, -2.3, 3.1)):
    seg("CamPole", (cx, cy, 0), (cx, cy, cz), 0.055, steel, vertices=8)
    C.box("CCTV", (cx, cy, cz + 0.12), (0.34, 0.2, 0.2), dark,
          rot=(0.35, 0, 0.5 if cx < 0 else -0.6), bevel_w=0.03)
    C.cyl("CCTVLens", (cx + (0.14 if cx < 0 else -0.14), cy + 0.1, cz + 0.08),
          0.055, 0.08, screen, rot=(math.pi / 2.4, 0, 0), vertices=12)
# spilled ore + broken rock piles on the chamber floor
for i in range(20):
    boulder("Spill", (random.uniform(-5.2, 0.6), random.uniform(-1.9, 3.4), 0.14),
            random.uniform(0.12, 0.34), ore_dark if i % 3 else ore)
for i in range(8):
    boulder("PileRock", (5.9 + random.uniform(-0.8, 0.8),
                         0.6 + random.uniform(-0.7, 0.7), 0.3),
            random.uniform(0.25, 0.5), ore)

# ---------------------------------------------------------------- operator cabin niche (front-right)
CX, CY = 6.15, -3.55
C.box("CabinBase", (CX, CY, 0.18), (2.7, 2.0, 0.36), dark)
C.box("CabinBody", (CX, CY, 1.48), (2.6, 1.9, 2.25), steel, bevel_w=0.04)
C.box("CabinRoof", (CX, CY, 2.7), (2.8, 2.1, 0.18), boom_yellow)
C.box("CabinWindow", (CX - 0.5, CY + 0.97, 1.8), (1.8, 0.08, 1.2), glass)
C.box("CabinWinFrameT", (CX - 0.5, CY + 0.99, 2.46), (1.95, 0.1, 0.14), dark)
C.box("CabinWinFrameB", (CX - 0.5, CY + 0.99, 1.14), (1.95, 0.1, 0.14), dark)
C.box("CabinSideWindow", (CX - 1.32, CY, 1.8), (0.08, 1.15, 1.1), glass)
C.box("CabinDoor", (CX + 1.0, CY + 0.97, 1.32), (0.78, 0.07, 1.98), dark)
C.box("CabinFrontWindow", (CX - 0.5, CY - 0.97, 1.8), (1.8, 0.08, 1.2), glass)
C.box("CabinFrontFrameT", (CX - 0.5, CY - 0.99, 2.46), (1.95, 0.1, 0.14), dark)
C.box("CabinFrontFrameB", (CX - 0.5, CY - 0.99, 1.14), (1.95, 0.1, 0.14), dark)
# operator at the console: CCTV screens, joysticks, E-stop
OX, OY = CX - 0.5, CY + 0.28
C.box("Console", (OX, OY + 0.55, 1.05), (1.6, 0.44, 0.16), dark)
for sx in (-0.42, 0.0, 0.42):
    C.box("ConsoleScreen", (OX + sx, OY + 0.72, 1.48), (0.38, 0.05, 0.5), screen)
C.box("OpTorso", (OX, OY, 1.32), (0.54, 0.32, 0.74), navy, bevel_w=0.08)
C.sphere("OpHead", (OX, OY, 1.92), 0.16, skin)
helmet = C.sphere("OpHelmet", (OX, OY - 0.02, 2.02), 0.185, yellow_mat)
helmet.scale = (1.0, 1.0, 0.72)
for sx in (-0.34, 0.34):
    seg("OpArm", (OX + sx, OY + 0.05, 1.58), (OX + sx * 1.3, OY + 0.52, 1.17),
        0.075, navy, vertices=10)
    C.sphere("OpHand", (OX + sx * 1.3, OY + 0.54, 1.15), 0.07, skin, segments=10)
    seg("Joystick", (OX + sx * 1.3, OY + 0.54, 1.13),
        (OX + sx * 1.3, OY + 0.5, 1.28), 0.025, dark, vertices=8)
C.cyl("EStopBase", (OX + 0.68, OY + 0.54, 1.16), 0.09, 0.05, yellow_mat, vertices=14)
C.cyl("EStop", (OX + 0.68, OY + 0.54, 1.23), 0.065, 0.07, red_mat, vertices=14)

# ---------------------------------------------------------------- lights/camera
C.point_light("ChamberLight", (-1.5, -3.0, 5.2), color=(0.92, 0.94, 1.0),
              power=520, radius=0.6)
C.point_light("CrusherLight", (-2.1, -1.2, 4.6), color=(1.0, 0.9, 0.75),
              power=340, radius=0.5)
C.point_light("BoomLight", (2.6, -2.2, 4.4), color=(0.9, 0.93, 1.0),
              power=260, radius=0.5)
C.point_light("CabinLight", (4.9, -2.6, 2.4), color=(0.85, 0.92, 1.0),
              power=90, radius=0.3)
C.point_light("BeaconLight", (2.35, 0.9, 3.4), color=(1.0, 0.3, 0.12),
              power=100, radius=0.3)

C.set_camera((-1.2, -17.5, 7.0), (0.4, 0.5, 1.5), lens=34, fstop=6.0,
             focus_loc=(-0.6, 0.9, 2.2))

C.finish("rockbreaker", samples=96)
