"""Cement preheater cyclone descaling scene: a Brokk Descaler-class
telescopic boom arm is installed through a hatch inside a preheater
cyclone / calciner vessel (cutaway) and chips overhead coating and
refractory off the wall with a hydraulic breaker. Nobody stands under
the coating: the single operator works a portable remote from the
platform outside the vessel.
Run: blender -b --python descaler.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(21)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.34, rotation=20)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=9.0,
                      tint=(0.40, 0.40, 0.42), rough_scale=0.6)
wall_mat = C.pbr("HallWall", (0.32, 0.34, 0.37), roughness=0.92, bump=0.25,
                 noise_scale=5.0)
steel = C.pbr("Steel", (0.58, 0.61, 0.64), metallic=0.35, roughness=0.42)
steel_dark = C.pbr("SteelDark", (0.30, 0.33, 0.37), metallic=0.35, roughness=0.52)
vessel_mat = C.pbr("VesselSteel", (0.46, 0.52, 0.58), metallic=0.3, roughness=0.5)
vessel_mat2 = C.pbr("VesselSteel2", (0.38, 0.43, 0.49), metallic=0.3, roughness=0.55)
refractory = C.pbr("Refractory", (0.40, 0.32, 0.24), roughness=0.95, bump=0.4,
                   noise_scale=7.0)
coating = C.pbr("Coating", (0.21, 0.17, 0.13), roughness=1.0, bump=0.6,
                noise_scale=9.0)
coating_hot = C.pbr("CoatingHot", (0.55, 0.26, 0.10), roughness=0.9,
                    emission=(0.9, 0.3, 0.03), emission_strength=1.6)
arm_mat = C.pbr("DescalerOrange", (0.95, 0.36, 0.03), metallic=0.3, roughness=0.45)
arm_grey = C.pbr("DescalerGrey", (0.72, 0.73, 0.74), metallic=0.3, roughness=0.45)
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
dust_mat = C.pbr("DustMote", (0.70, 0.66, 0.58), roughness=1.0)
spark_mat = C.pbr("Spark", (1, 0.62, 0.12), emission=(1, 0.5, 0.08),
                  emission_strength=6.0)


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


def arc_shell(name, cx, cy, r_bot, r_top, z_bot, z_top, mat, a0, a1, n=40,
              thick=0.14):
    """Open cylindrical/conical shell segment (cutaway vessel wall) with
    inner+outer faces and rim strips at both cut edges and top/bottom."""
    import bpy as _bpy
    verts, faces = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ca, sa = math.cos(a), math.sin(a)
        verts += [(cx + r_bot * ca, cy + r_bot * sa, z_bot),          # 0 outer bot
                  (cx + r_top * ca, cy + r_top * sa, z_top),          # 1 outer top
                  (cx + (r_bot - thick) * ca, cy + (r_bot - thick) * sa, z_bot),
                  (cx + (r_top - thick) * ca, cy + (r_top - thick) * sa, z_top)]
    for i in range(n):
        a, b = 4 * i, 4 * (i + 1)
        faces += [(a, b, b + 1, a + 1),          # outer
                  (a + 2, a + 3, b + 3, b + 2),  # inner
                  (a, a + 2, b + 2, b),          # bottom rim
                  (a + 1, b + 1, b + 3, a + 3)]  # top rim
    faces += [(0, 1, 3, 2)]                       # start cut edge
    e = 4 * n
    faces += [(e, e + 2, e + 3, e + 1)]           # end cut edge
    mesh = _bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = _bpy.data.objects.new(name, mesh)
    _bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------- hall / tower steel
C.box("Floor", (0, 0.5, -0.06), (20.0, 13.0, 0.12), floor_mat)
C.box("BackWall", (0, 6.4, 5.0), (20.0, 0.5, 10.0), wall_mat)
for sx in (-1, 1):
    C.box("SideWall", (sx * 9.6, 0.5, 5.0), (0.5, 12.0, 10.0), wall_mat)
# preheater tower columns + beams behind the vessel
for cx in (-6.4, -3.4, 3.4, 6.4):
    C.box("TowerColumn", (cx, 4.6, 4.6), (0.5, 0.5, 9.2), steel_dark)
for bz in (2.6, 5.4, 8.2):
    C.box("TowerBeam", (0, 4.6, bz), (13.4, 0.42, 0.5), steel_dark)
for lx in (-6.0, -2.0, 2.0, 6.0):
    C.box("HallLight", (lx, 0.2, 9.2), (2.4, 0.7, 0.12), lamp_mat)
# second cyclone silhouette behind, right side
C.cyl("Cyclone2Body", (6.1, 3.4, 5.6), 1.75, 3.6, vessel_mat2, vertices=28)
C.cone("Cyclone2Cone", (6.1, 3.4, 2.55), 1.75, 2.5, vessel_mat2,
       rot=(math.pi, 0, 0), vertices=28)
C.cyl("Cyclone2Duct", (6.1, 3.4, 8.3), 0.72, 2.0, vessel_mat2, vertices=20)
seg("RiserDuct", (2.4, 2.6, 7.9), (5.2, 3.3, 7.4), 0.62, vessel_mat2, vertices=20)

# ---------------------------------------------------------------- main cyclone (cutaway)
# Vessel centre; front sector (toward camera, -Y) is cut away.
VX, VY = -0.9, 1.55
R = 3.05
# angles: 0 = +X, pi/2 = +Y (back). Keep back+side walls, open the front.
A0, A1 = math.radians(-38), math.radians(218)
# cylindrical barrel z 3.1..7.6, conical bottom z 0.75..3.1 narrowing to outlet
arc_shell("CycloneBarrel", VX, VY, R, R, 3.05, 7.55, vessel_mat, A0, A1, thick=0.16)
arc_shell("CycloneCone", VX, VY, 0.78, R, 0.72, 3.05, vessel_mat, A0, A1, thick=0.16)
# refractory lining just inside the barrel/cone (visible inner skin)
arc_shell("RefractoryBarrel", VX, VY, R - 0.17, R - 0.17, 3.05, 7.5,
          refractory, A0, A1, thick=0.13)
arc_shell("RefractoryCone", VX, VY, 0.72, R - 0.17, 0.78, 3.05,
          refractory, A0, A1, thick=0.13)
# top lid ring + central dip tube going down inside
C.torus("TopRim", (VX, VY, 7.58), R - 0.05, 0.14, steel_dark)
C.cyl("DipTube", (VX, VY + 0.15, 7.5), 0.92, 1.15, vessel_mat2, vertices=28)
C.cyl("DipTubeInner", (VX, VY + 0.15, 6.95), 0.78, 0.14, dark, vertices=28)
C.cyl("OutletDuct", (VX, VY + 0.15, 8.55), 1.02, 1.1, vessel_mat2, vertices=28)
# tangential inlet duct on the right side (gooseneck hint)
seg("InletDuct", (VX + R - 0.2, VY + 0.7, 6.7), (VX + R + 2.3, VY + 1.15, 6.15),
    0.62, vessel_mat2, vertices=22)
C.torus("InletFlange", (VX + R + 2.32, VY + 1.16, 6.14), 0.82, 0.11, steel_dark,
        rot=(0, math.radians(78), 0))
# bottom meal outlet
C.cyl("MealOutlet", (VX, VY, 0.42), 0.72, 0.75, steel_dark, vertices=22)
C.box("MealChute", (VX, VY + 0.9, 0.35), (1.1, 2.6, 0.7), steel_dark)
# stiffening rings around the barrel (arc segments approximated by tori
# clipped visually by the cutaway: use thin arc shells instead)
for rz in (4.15, 5.55, 6.9):
    arc_shell("StiffRing", VX, VY, R + 0.1, R + 0.1, rz, rz + 0.22,
              steel_dark, A0, A1, thick=0.1)
# hatch opening on the right wall: frame + open door, where the robot went in
HX, HY, HZ = VX + R - 0.28, VY - 1.55, 4.35
C.box("HatchFrame", (HX, HY, HZ), (0.22, 1.35, 1.85), steel_dark, bevel_w=0.03)
C.box("HatchHole", (HX - 0.06, HY, HZ), (0.2, 1.12, 1.62), dark)
door = C.box("HatchDoor", (HX + 0.55, HY - 0.95, HZ), (0.12, 1.2, 1.75),
             vessel_mat2, rot=(0, 0, -0.7), bevel_w=0.03)
C.sphere("HatchWheel", (HX + 0.72, HY - 1.15, HZ), 0.2, red_mat, segments=14)
# warning beacons on the vessel
for bx, bz in ((VX - R - 0.25, 6.4), (VX + R + 0.35, 5.2)):
    C.cyl("BeaconBase", (bx, VY - 1.9, bz), 0.1, 0.12, dark, vertices=12)
    C.sphere("Beacon", (bx, VY - 1.9, bz + 0.17), 0.13, beacon, segments=12)

# coating build-up crusting the inner wall, thickest up high; the breaker
# is working the highlighted hot patch on the upper-left wall.
for i in range(52):
    a = random.uniform(math.radians(-25), math.radians(205))
    z = random.uniform(3.4, 7.25)
    rr = R - 0.34 - random.uniform(0, 0.12)
    s = random.uniform(0.2, 0.48)
    chunk = C.sphere("CoatingPatch",
                     (VX + rr * math.cos(a), VY + rr * math.sin(a), z),
                     s, coating, segments=10)
    # thin crust hugging the wall: radial axis (local X after Z-rotation)
    chunk.scale = (0.25, 1.35, random.uniform(0.8, 1.25))
    chunk.rotation_euler = (0, 0, a)
# refractory brick courses showing where coating is already stripped (lower left)
for row in range(4):
    for i in range(7):
        a = math.radians(-6 + i * 9)
        rr = R - 0.36
        b = C.box("BrickCourse",
                  (VX + rr * math.cos(a), VY + rr * math.sin(a), 3.55 + row * 0.42),
                  (0.62, 0.16, 0.36), refractory, rot=(0, 0, a + math.pi / 2))
# debris pile in the cone bottom + falling chunks under the work point
for i in range(26):
    a = random.uniform(0, 2 * math.pi)
    rr = random.uniform(0, 1.15)
    s = random.uniform(0.14, 0.4)
    ch = C.sphere("Debris", (VX + rr * math.cos(a), VY + rr * math.sin(a),
                             1.02 + random.uniform(0, 0.35) * (1 - rr / 1.3)),
                  s, coating if i % 3 else refractory, segments=8)
    ch.scale = (1, 1, 0.7)
work_a = math.radians(168)
work_pt = Vector((VX + (R - 0.55) * math.cos(work_a),
                  VY + (R - 0.55) * math.sin(work_a), 6.55))
hot = C.sphere("HotPatch", tuple(work_pt + Vector((0.1, -0.05, 0.12))), 0.4,
               coating_hot, segments=12)
hot.scale = (1.15, 0.8, 0.95)
for i in range(9):
    t = i / 9
    C.sphere("FallingChunk",
             (work_pt.x + random.uniform(-0.3, 0.3) + t * 0.9,
              work_pt.y - 0.25 - t * 0.5,
              work_pt.z - 0.4 - t * 4.6),
             random.uniform(0.09, 0.22), coating, segments=8)
for i in range(16):
    C.sphere("Spark", tuple(work_pt + Vector((random.uniform(-0.45, 0.45),
                                              random.uniform(-0.5, 0.1),
                                              random.uniform(-0.45, 0.45)))),
             random.uniform(0.025, 0.05), spark_mat, segments=6)
for i in range(30):
    a = random.uniform(0, 2 * math.pi)
    rr = random.uniform(0.4, 2.5)
    C.sphere("Dust", (VX + rr * math.cos(a), VY + rr * math.sin(a) - 0.4,
                      random.uniform(1.6, 7.2)),
             random.uniform(0.02, 0.05), dust_mat, segments=8)

# ---------------------------------------------------------------- descaler robot (fixed inside)
# Support frame standing in the cone, telescopic mast, slewing head,
# articulated boom reaching up to the hot coating patch.
BX, BY = VX + 0.55, VY - 0.55
C.box("BaseFrame", (BX, BY, 1.32), (1.5, 1.15, 0.5), arm_grey, bevel_w=0.06)
C.box("BaseStripe", (BX, BY - 0.59, 1.42), (1.52, 0.04, 0.22), yellow_mat)
C.cyl("SlewBase", (BX, BY, 1.78), 0.52, 0.42, steel_dark, vertices=22)
# splayed support legs with feet planted on the cone wall / debris
for lx, ly in ((-1.15, -0.75), (1.15, -0.75), (-1.05, 0.85), (1.05, 0.85)):
    foot = Vector((BX + lx, BY + ly, 1.02))
    seg("SupportLeg", (BX + lx * 0.35, BY + ly * 0.35, 1.45), tuple(foot),
        0.09, steel_dark, vertices=10)
    C.box("LegFoot", tuple(foot + Vector((0, 0, -0.05))), (0.42, 0.42, 0.1),
          dark)
# telescopic mast: two nested sections rising from the slew base
C.box("MastOuter", (BX, BY, 3.05), (0.62, 0.62, 2.15), arm_mat, bevel_w=0.05)
C.box("MastInner", (BX, BY, 4.72), (0.46, 0.46, 1.55), arm_grey, bevel_w=0.04)
C.box("MastCollar", (BX, BY, 4.12), (0.74, 0.74, 0.3), steel_dark)
for i in range(4):
    C.cyl("MastBolt", (BX - 0.28 + i * 0.19, BY - 0.39, 4.12), 0.035, 0.08,
          dark, rot=(math.pi / 2, 0, 0), vertices=8)
# hydraulic power pack + hoses at the base
C.box("PowerPack", (BX + 1.35, BY - 0.85, 1.05), (0.95, 0.75, 1.05), arm_grey,
      bevel_w=0.05)
C.box("PowerPackVent", (BX + 1.35, BY - 1.24, 1.2), (0.7, 0.04, 0.55), dark)
seg("Hose1", (BX + 0.95, BY - 0.7, 1.35), (BX + 0.3, BY - 0.3, 2.1), 0.055,
    dark, vertices=8)
seg("Hose2", (BX + 0.3, BY - 0.3, 2.1), (BX - 0.1, BY - 0.35, 4.3), 0.05,
    dark, vertices=8)
# articulated boom from mast head to the work point, breaker at the tip
head = Vector((BX, BY, 5.62))
C.sphere("BoomShoulder", tuple(head), 0.34, steel_dark, segments=16)
elbow = Vector((BX - 1.15, BY - 0.35, 6.6))
wrist = work_pt + Vector((0.85, -0.35, -0.55))
beam("BoomUpper", tuple(head), tuple(elbow), 0.52, 0.58, arm_mat)
C.cyl("BoomElbow", tuple(elbow), 0.3, 0.58, steel_dark, rot=(math.pi / 2, 0, 0),
      vertices=18)
beam("BoomFore", tuple(elbow), tuple(wrist), 0.44, 0.5, arm_mat)
C.sphere("BoomWrist", tuple(wrist), 0.24, steel_dark, segments=14)
# hydraulic cylinders along the boom
seg("BoomCyl1", tuple(head + Vector((0.25, -0.3, -0.55))),
    tuple(elbow + Vector((0.35, -0.3, -0.35))), 0.09, steel, vertices=10)
seg("BoomCyl2", tuple(elbow + Vector((-0.15, -0.32, 0.3))),
    tuple(wrist + Vector((0.3, -0.28, 0.25))), 0.075, steel, vertices=10)
# breaker body + long chisel biting into the hot patch
breaker_mid = wrist + (work_pt - wrist) * 0.45
beam("BreakerBody", tuple(wrist), tuple(breaker_mid), 0.34, 0.38, dark)
seg("Chisel", tuple(breaker_mid), tuple(work_pt + Vector((0.05, 0, 0.05))),
    0.055, steel, vertices=10)
# camera + work light on the mast head (operator's eyes inside)
C.box("BoomCam", tuple(head + Vector((0.42, -0.42, 0.35))), (0.3, 0.2, 0.2),
      dark, rot=(-0.4, 0, 0.7), bevel_w=0.03)
C.cyl("BoomCamLens", tuple(head + Vector((0.32, -0.55, 0.32))), 0.06, 0.08,
      screen, rot=(math.pi / 2.4, 0, 0.7), vertices=12)
C.box("BoomLamp", tuple(head + Vector((-0.4, -0.4, 0.42))), (0.36, 0.1, 0.2),
      lamp_mat, rot=(-0.5, 0, -0.4))

# ---------------------------------------------------------------- platform + operator (outside)
# Grating platform in front of the vessel at hatch level, railing, stairs hint
C.box("Platform", (4.35, -2.55, 3.02), (5.3, 2.3, 0.14), steel_dark)
for px in (2.0, 4.35, 6.7):
    C.box("PlatformLeg", (px, -2.55, 1.48), (0.24, 0.24, 2.95), steel_dark)
for i in range(11):
    C.box("GratingBar", (1.95 + i * 0.48, -2.55, 3.11), (0.1, 2.24, 0.04), dark)
for px in (1.85, 3.4, 4.95, 6.85):
    C.cyl("RailPost", (px, -3.62, 3.62), 0.04, 1.1, yellow_mat, vertices=8)
C.box("RailTop", (4.35, -3.62, 4.16), (5.3, 0.05, 0.06), yellow_mat)
C.box("RailMid", (4.35, -3.62, 3.68), (5.3, 0.04, 0.05), yellow_mat)
# exclusion stripes on the platform edge under the hatch
for i in range(9):
    C.box("FloorStripe", (2.0 + i * 0.55, -1.52, 3.11), (0.3, 0.22, 0.03),
          yellow_mat if i % 2 == 0 else dark)
# operator standing on the platform, portable remote in both hands,
# looking up at the work point through the cutaway / hatch
OX, OY, OZ = 3.55, -2.7, 3.09
for lx in (-0.16, 0.16):
    seg("OpLeg", (OX + lx, OY, OZ + 0.92), (OX + lx, OY + 0.03, OZ + 0.06),
        0.09, navy, vertices=10)
    C.box("OpBoot", (OX + lx, OY + 0.1, OZ + 0.06), (0.16, 0.34, 0.12), dark)
C.box("OpTorso", (OX, OY, OZ + 1.34), (0.56, 0.34, 0.8), hivis, bevel_w=0.08)
C.box("OpVestStripe", (OX, OY - 0.18, OZ + 1.3), (0.58, 0.03, 0.14), steel)
C.sphere("OpHead", (OX, OY + 0.02, OZ + 1.97), 0.165, skin)
hat = C.sphere("HardHat", (OX, OY + 0.02, OZ + 2.06), 0.19, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
C.cyl("HardHatBrim", (OX, OY + 0.02, OZ + 2.0), 0.24, 0.035, yellow_mat,
      vertices=20)
# remote control box held at waist height, both hands on it
C.box("RemoteBox", (OX - 0.05, OY + 0.42, OZ + 1.08), (0.62, 0.24, 0.3),
      dark, rot=(0.35, 0, 0), bevel_w=0.03)
C.box("RemoteScreen", (OX - 0.05, OY + 0.38, OZ + 1.2), (0.4, 0.05, 0.18),
      screen, rot=(0.35, 0, 0))
for sx in (-0.34, 0.34):
    seg("OpArm", (OX + sx, OY + 0.05, OZ + 1.58),
        (OX + sx * 0.72, OY + 0.4, OZ + 1.12), 0.075, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.72, OY + 0.42, OZ + 1.11), 0.07, skin,
             segments=10)
    C.cyl("Joystick", (OX + sx * 0.72, OY + 0.42, OZ + 1.22), 0.028, 0.14,
          red_mat, vertices=8)
# cable from remote toward the vessel hatch
seg("RemoteCable", (OX - 0.3, OY + 0.35, OZ + 0.95), (HX + 0.4, HY - 0.6, HZ - 0.7),
    0.03, dark, vertices=8)
# spare chisels + toolbox on the platform
C.box("Toolbox", (5.3, -2.9, OZ + 0.28), (0.95, 0.55, 0.55), red_mat, bevel_w=0.04)
for i in range(3):
    seg("SpareChisel", (4.55 + i * 0.16, -2.15, OZ + 0.08),
        (4.35 + i * 0.16, -1.75, OZ + 0.08), 0.04, steel, vertices=8)

# ---------------------------------------------------------------- lights/camera
C.point_light("HallLight1", (-4.5, -3.0, 8.4), color=(0.92, 0.94, 1.0),
              power=850, radius=0.9)
C.point_light("HallLight2", (5.0, -2.5, 8.2), color=(0.92, 0.94, 1.0),
              power=650, radius=0.9)
C.point_light("VesselLight", (VX + 0.4, VY - 3.4, 6.6), color=(1.0, 0.9, 0.74),
              power=460, radius=0.6)
C.point_light("WorkLight", tuple(work_pt + Vector((0.8, -1.3, 0.5))),
              color=(1.0, 0.68, 0.36), power=260, radius=0.35)
C.point_light("HeatGlow", (VX, VY - 0.6, 2.2), color=(1.0, 0.45, 0.15),
              power=130, radius=0.5)
C.point_light("PlatformLight", (3.6, -4.2, 6.4), color=(0.85, 0.9, 1.0),
              power=200, radius=0.4)

C.set_camera((0.4, -17.5, 7.6), (0.2, 1.2, 3.7), lens=36, fstop=6.0,
             focus_loc=(VX + 0.4, VY, 4.6))

C.finish("descaler", samples=96)
