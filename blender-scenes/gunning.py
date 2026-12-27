"""Steelmaking bay: a basic oxygen furnace (BOF) shown as a cutaway,
its refractory lining still glowing near steelmaking temperature
after slag decanting. A fixed gunning manipulator arm reaches into
the vessel mouth and sprays refractory repair material onto the worn
slag-line band while a laser head scans the lining; the twin-tank
material skid feeds the lance and the single operator supervises by
wireless remote from behind the splash barrier, watching the 3D
wear-map screen. Nobody stands at the mouth with a hand lance.
Run: blender -b --python gunning.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
from mathutils import Vector

random.seed(27)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.38, rotation=140)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.40, 0.40, 0.42), rough_scale=0.55)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.5, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.24, 0.26, 0.29), metallic=0.45, roughness=0.55)
shell_mat = C.pbr("VesselShell", (0.34, 0.30, 0.27), metallic=0.4, roughness=0.6,
                  bump=0.25, noise_scale=8.0)
rust_mat = C.pbr("Rust", (0.36, 0.21, 0.12), roughness=0.95, bump=0.5,
                 noise_scale=10.0)
lining_mat = C.pbr("RefractoryHot", (0.30, 0.13, 0.07), roughness=0.95,
                   bump=0.45, noise_scale=11.0,
                   emission=(0.80, 0.24, 0.04), emission_strength=0.38)
lining_cool = C.pbr("RefractoryCool", (0.27, 0.20, 0.15), roughness=1.0,
                    bump=0.45, noise_scale=11.0,
                    emission=(0.50, 0.14, 0.03), emission_strength=0.18)
worn_mat = C.pbr("WornSlagLine", (0.20, 0.11, 0.07), roughness=1.0, bump=0.6,
                 noise_scale=14.0, emission=(1.0, 0.32, 0.04),
                 emission_strength=0.9)
fresh_mat = C.pbr("FreshGunning", (0.62, 0.55, 0.44), roughness=1.0, bump=0.5,
                  noise_scale=13.0, emission=(0.9, 0.4, 0.1),
                  emission_strength=0.35)
molten_mat = C.pbr("MoltenHeel", (0.70, 0.24, 0.03), roughness=0.25,
                   emission=(0.95, 0.36, 0.04), emission_strength=1.9)
slag_mat = C.pbr("SlagCrust", (0.16, 0.13, 0.11), roughness=1.0, bump=0.6,
                 noise_scale=12.0)
arm_mat = C.pbr("ArmOrange", (0.82, 0.34, 0.04), metallic=0.3, roughness=0.42)
arm_dark = C.pbr("ArmDark", (0.13, 0.13, 0.14), metallic=0.4, roughness=0.55)
tank_mat = C.pbr("TankBlue", (0.06, 0.24, 0.48), metallic=0.35, roughness=0.45)
tank_accent = C.pbr("TankAccent", (0.85, 0.62, 0.05), metallic=0.25, roughness=0.5)
hose_mat = C.pbr("HoseBlack", (0.07, 0.07, 0.08), roughness=0.7)
spray_mat = C.pbr("GunningSpray", (0.42, 0.30, 0.18), roughness=1.0,
                  emission=(0.80, 0.38, 0.10), emission_strength=0.25)
dust_mat = C.pbr("DustCloud", (0.66, 0.58, 0.48), roughness=1.0)
laser_mat = C.pbr("LaserGreen", (0.15, 0.9, 0.35),
                  emission=(0.1, 1.0, 0.35), emission_strength=3.0)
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
spark_mat = C.pbr("Spark", (1.0, 0.6, 0.12), emission=(1.0, 0.55, 0.08),
                  emission_strength=4.0)
column_mat = C.pbr("ColumnSteel", (0.30, 0.36, 0.42), metallic=0.4, roughness=0.55)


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


def lathe_cutaway(name, cx, cy, profile, mat, gap_half_deg=42.0, flip=False):
    """Surface of revolution with a wedge cut out facing the camera (-Y),
    so the vessel interior is visible. profile = [(radius, z), ...]."""
    steps = 56
    start = math.radians(-90.0 + gap_half_deg)
    span = math.radians(360.0 - 2 * gap_half_deg)
    verts, faces = [], []
    for i in range(steps + 1):
        th = start + span * i / steps
        for (r, z) in profile:
            verts.append((cx + r * math.cos(th), cy + r * math.sin(th), z))
    np_ = len(profile)
    for i in range(steps):
        for j in range(np_ - 1):
            a = i * np_ + j
            b = (i + 1) * np_ + j
            quad = (a, b, b + 1, a + 1)
            faces.append(tuple(reversed(quad)) if flip else quad)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


# ---------------------------------------------------------------- bay floor
C.box("Ground", (0, 3.0, -0.08), (66.0, 44.0, 0.16), floor_mat)
for i in range(22):                   # hazard stripes along the barrier line
    C.box("FloorStripe", (-8.0 + i * 0.78, -3.55, 0.03), (0.44, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)
# slag / skull spill frozen on the floor in front of the vessel
for i in range(22):
    lump = C.sphere("FloorSkull", (-2.4 + random.uniform(-2.8, 2.8),
                                   -1.6 + random.uniform(-0.8, 1.4), 0.07),
                    random.uniform(0.09, 0.3), slag_mat, segments=8)
    lump.scale = (1.35, 0.95, 0.32)

# ---------------------------------------------------------------- BOF vessel (cutaway)
VX, VY, VZ = -2.6, 1.6, 1.15          # vessel axis base centre
outer = [(2.05, VZ + 0.10), (2.85, VZ + 0.65), (3.22, VZ + 1.7),
         (3.25, VZ + 3.3), (2.95, VZ + 4.45), (2.05, VZ + 5.35),
         (1.58, VZ + 5.95)]
inner = [(r - 0.34, z + 0.30) for (r, z) in outer]
inner[0] = (1.55, VZ + 0.55)
lathe_cutaway("VesselShell", VX, VY, outer, shell_mat)
lathe_cutaway("VesselLining", VX, VY, inner, lining_mat, flip=True)
# cooler upper lining band + worn slag-line band (thin lathe strips inside)
lathe_cutaway("LiningUpper", VX, VY,
              [(2.56, VZ + 4.62), (1.74, VZ + 5.52), (1.27, VZ + 6.12)],
              lining_cool, flip=True)
lathe_cutaway("WornBand", VX, VY,
              [(2.885, VZ + 2.55), (2.90, VZ + 3.35)], worn_mat, flip=True)
# mouth rim + skull build-up lumps on the rim
C.torus("MouthRim", (VX, VY, VZ + 5.98), 1.56, 0.17, rust_mat)
for i in range(14):
    a = math.radians(-40 + i * 19 + random.uniform(-5, 5))
    if -135 < math.degrees(a) < -45:
        continue
    lump = C.sphere("MouthSkull", (VX + 1.56 * math.cos(a),
                                   VY + 1.56 * math.sin(a), VZ + 6.05),
                    random.uniform(0.13, 0.3), slag_mat, segments=8)
    lump.scale = (1.2, 1.2, 0.65)
# molten heel pool left in the bottom + slag crust islands
heel = C.cyl("MoltenHeel", (VX, VY, VZ + 0.72), 2.35, 0.3, molten_mat,
             vertices=36)
for i in range(9):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(0.4, 1.9)
    lump = C.sphere("HeelCrust", (VX + r * math.cos(a), VY + r * math.sin(a),
                                  VZ + 0.88), random.uniform(0.16, 0.42),
                    slag_mat, segments=8)
    lump.scale = (1.3, 1.0, 0.28)
# trunnion ring + support pedestals + tilt drive
C.torus("TrunnionRing", (VX, VY, VZ + 2.9), 3.42, 0.30, steel_dark)
for sx in (-1, 1):
    C.box("TrunnionPedestal", (VX + sx * 3.85, VY, 1.55), (0.95, 1.7, 3.1),
          column_mat, bevel_w=0.05)
    C.cyl("TrunnionBearing", (VX + sx * 3.62, VY, VZ + 2.9), 0.52, 0.75,
          steel_dark, rot=(0, math.pi / 2, 0), vertices=20)
C.box("TiltDrive", (VX - 4.75, VY, 2.3), (0.85, 1.5, 1.9), tank_mat, bevel_w=0.06)
C.cyl("TiltMotor", (VX - 4.75, VY - 0.95, 2.3), 0.42, 0.7, arm_dark,
      rot=(math.pi / 2, 0, 0), vertices=16)
# shell stiffening bands + tap hole boss on the back shoulder
for bz in (VZ + 1.55, VZ + 4.15):
    C.torus("ShellBand", (VX, VY, bz), 3.30 if bz < VZ + 3 else 3.02, 0.09,
            steel_dark)
seg("TapHoleBoss", (VX + 1.7, VY + 2.35, VZ + 4.9), (VX + 2.05, VY + 2.8, VZ + 5.35),
    0.34, rust_mat, vertices=14)
# fresh gunning patch already applied on the left inner wall
for i in range(12):
    a = math.radians(random.uniform(140, 215))
    zz = VZ + random.uniform(2.5, 3.6)
    patch = C.sphere("FreshPatch", (VX + 2.78 * math.cos(a),
                                    VY + 2.78 * math.sin(a), zz),
                     random.uniform(0.3, 0.55), fresh_mat, segments=10)
    patch.scale = (0.55, 0.55, 0.8)

# ---------------------------------------------------------------- gunning manipulator (fixed pedestal, right)
GX, GY = 3.1, 0.9
C.box("GunningPlatform", (GX + 0.6, GY + 0.4, 2.55), (4.6, 3.6, 0.28),
      steel_dark, bevel_w=0.04)
for lx, ly in ((-1.9, -1.4), (2.1, -1.4), (-1.9, 1.5), (2.1, 1.5)):
    beam("PlatformLeg", (GX + 0.6 + lx, GY + 0.4 + ly, 0.05),
         (GX + 0.6 + lx, GY + 0.4 + ly, 2.45), 0.22, 0.22, column_mat)
for i in range(6):                    # platform railing
    C.box("RailPost", (GX - 1.55 + i * 0.88, GY - 1.32, 3.2), (0.07, 0.07, 1.05),
          yellow_mat)
C.box("RailTop", (GX + 0.65, GY - 1.32, 3.72), (4.6, 0.06, 0.08), yellow_mat)
# rotating column + shoulder + long lance reaching into the mouth
C.cyl("ArmPedestal", (GX, GY, 3.35), 0.62, 1.35, arm_dark, vertices=20)
C.cyl("ArmTurntable", (GX, GY, 4.18), 0.72, 0.34, arm_mat, vertices=20)
SHOULDER = Vector((GX - 0.25, GY, 5.15))
beam("ArmColumn", (GX, GY, 4.3), tuple(SHOULDER), 0.62, 0.62, arm_mat)
C.sphere("ShoulderJoint", tuple(SHOULDER), 0.46, arm_dark, segments=16)
ELBOW = Vector((1.15, 1.25, 7.55))
beam("UpperArm", tuple(SHOULDER), tuple(ELBOW), 0.44, 0.4, arm_mat)
C.sphere("ElbowJoint", tuple(ELBOW), 0.38, arm_dark, segments=16)
NOZZLE = Vector((-1.75, 1.5, 5.95))  # lance tip inside the mouth
beam("LanceArm", tuple(ELBOW), tuple(NOZZLE + Vector((0.55, 0, 0.35))),
     0.3, 0.3, arm_mat)
seg("GunningLance", tuple(NOZZLE + Vector((0.75, 0, 0.48))), tuple(NOZZLE),
    0.14, steel, vertices=14)
C.cone("NozzleHead", tuple(NOZZLE + Vector((-0.12, 0, -0.08))), 0.2, 0.42,
       arm_dark, rot=(0, math.radians(125), 0), vertices=14)
# counterweight + hydraulic cylinders
beam("CounterArm", tuple(SHOULDER), (GX + 1.15, GY, 4.55), 0.4, 0.4, arm_mat)
C.box("Counterweight", (GX + 1.35, GY, 4.4), (0.7, 0.85, 0.95), arm_dark,
      bevel_w=0.06)
seg("HydCylinder", (GX + 0.35, GY - 0.42, 4.45), (1.9, 0.85, 6.7), 0.13,
    steel, vertices=12)
seg("HydRod", (1.9, 0.85, 6.7), (1.35, 1.05, 7.35), 0.075, steel_dark,
    vertices=10)
# spray cone from nozzle onto the worn right inner wall + impact dust/sparks
IMPACT = Vector((VX + 2.55, VY + 0.55, VZ + 3.0))
spray_dir = IMPACT - NOZZLE
spray = C.cone("SprayCone", tuple((NOZZLE + IMPACT) / 2), 1.05,
               spray_dir.length, spray_mat, vertices=20)
# cone tip is +Z: point the tip back at the nozzle, base on the wall
spray.rotation_euler = (-spray_dir).to_track_quat('Z', 'Y').to_euler()
for i in range(16):
    puff = C.sphere("ImpactDust", tuple(IMPACT + Vector((
        random.uniform(-0.55, 0.25), random.uniform(-0.6, 0.6),
        random.uniform(-0.75, 0.75)))), random.uniform(0.14, 0.34),
        dust_mat, segments=8)
    puff.scale = (0.7, 1.1, 0.9)
for i in range(26):
    C.sphere("Spark", tuple(IMPACT + Vector((random.uniform(-1.1, 0.1),
                                              random.uniform(-0.9, 0.9),
                                              random.uniform(-1.3, 0.9)))),
             random.uniform(0.025, 0.055), spark_mat, segments=6)
for i in range(8):                    # fresh material building up at impact
    patch = C.sphere("ImpactPatch", tuple(IMPACT + Vector((
        random.uniform(-0.15, 0.3), random.uniform(-0.7, 0.7),
        random.uniform(-0.7, 0.7)))), random.uniform(0.28, 0.5),
        fresh_mat, segments=10)
    patch.scale = (0.5, 0.8, 0.8)
# laser scanner head on a short arm off the elbow, fanning green lines
LASER = Vector((0.35, 0.55, 7.0))
beam("LaserArm", tuple(ELBOW), tuple(LASER), 0.16, 0.16, arm_dark)
C.box("LaserHead", tuple(LASER), (0.42, 0.42, 0.5), dark, rot=(0.4, 0, 0.5),
      bevel_w=0.04)
C.cyl("LaserLens", tuple(LASER + Vector((-0.22, -0.05, -0.28))), 0.11, 0.16,
      laser_mat, rot=(0.9, 0, 0.5), vertices=12)
for i in range(7):
    a = math.radians(-55 + i * 22)
    tgt = (VX + 2.82 * math.cos(a + 2.6), VY + 2.82 * math.sin(a + 2.6),
           VZ + random.uniform(2.2, 4.3))
    seg("LaserLine", tuple(LASER + Vector((-0.25, -0.05, -0.32))), tgt,
        0.012, laser_mat, vertices=5)
# beacon on the pedestal
C.sphere("ArmBeacon", (GX + 0.55, GY - 0.55, 4.62), 0.12, beacon, segments=12)
C.cyl("ArmBeaconBase", (GX + 0.55, GY - 0.55, 4.48), 0.08, 0.14, dark,
      vertices=10)

# ---------------------------------------------------------------- twin-tank material skid (back right)
TX, TY = 6.9, 3.4
C.box("SkidBase", (TX, TY, 0.22), (3.8, 2.1, 0.3), steel_dark, bevel_w=0.04)
for i, ox in enumerate((-0.95, 0.95)):
    C.cyl("PressureTank", (TX + ox, TY, 1.85), 0.82, 3.0, tank_mat, vertices=24)
    C.sphere("TankTop", (TX + ox, TY, 3.35), 0.82, tank_mat, segments=20)
    C.cyl("TankBand", (TX + ox, TY, 2.55), 0.86, 0.16, tank_accent, vertices=24)
    C.cyl("TankValve", (TX + ox, TY, 4.28), 0.13, 0.3, steel_dark, vertices=10)
C.box("SkidPanel", (TX, TY - 1.12, 1.5), (1.5, 0.1, 1.1), white_mat)
C.box("SkidScreen", (TX - 0.35, TY - 1.19, 1.72), (0.62, 0.05, 0.5), screen)
for i in range(3):
    C.cyl("SkidGauge", (TX + 0.32 + i * 0.26, TY - 1.19, 1.38), 0.085, 0.05,
          white_mat, rot=(math.pi / 2, 0, 0), vertices=12)
# material hopper / big-bag frame behind the tanks
C.cone("Hopper", (TX + 2.55, TY + 0.5, 2.1), 1.05, 1.9, tank_accent,
       rot=(math.pi, 0, 0), vertices=4)
C.box("BigBag", (TX + 2.55, TY + 0.5, 3.75), (1.45, 1.45, 1.35), white_mat,
      bevel_w=0.12)
for lx, ly in ((-0.85, -0.85), (0.85, -0.85), (-0.85, 0.85), (0.85, 0.85)):
    beam("HopperLeg", (TX + 2.55 + lx, TY + 0.5 + ly, 0.05),
         (TX + 2.55 + lx * 0.8, TY + 0.5 + ly * 0.8, 3.1), 0.13, 0.13,
         steel_dark)
# material hose: skid -> platform -> up the arm to the lance
hose_path = [(TX - 1.6, TY - 0.6, 1.1), (5.2, 1.6, 0.35), (4.3, -0.5, 0.3),
             (GX + 0.75, GY - 0.75, 2.75), (GX + 0.45, GY - 0.5, 4.5),
             (2.2, 0.75, 6.9), tuple(ELBOW + Vector((0.25, -0.3, 0.15))),
             tuple(NOZZLE + Vector((0.85, -0.1, 0.55)))]
for a, b in zip(hose_path, hose_path[1:]):
    seg("MaterialHose", a, b, 0.11, hose_mat, vertices=10)
seg("WaterLine", (TX - 1.2, TY - 1.0, 0.8), (GX + 0.9, GY - 1.0, 2.8), 0.055,
    tank_accent, vertices=8)

# ---------------------------------------------------------------- splash barrier + operator console (front right)
for i in range(10):
    C.box("BarrierPost", (-7.6 + i * 1.75, -3.9, 0.85), (0.1, 0.1, 1.7),
          yellow_mat)
C.box("BarrierRailTop", (0.28, -3.9, 1.68), (16.2, 0.07, 0.1), yellow_mat)
C.box("BarrierRailMid", (0.28, -3.9, 0.95), (16.2, 0.06, 0.08), yellow_mat)
for sx in (-5.6, -1.2, 3.2):
    C.box("WarnSign", (sx, -4.0, 1.28), (1.0, 0.05, 0.72), white_mat)
    C.box("WarnSignStripe", (sx, -4.04, 1.5), (1.0, 0.04, 0.28), red_mat)
    C.box("WarnSignStripe2", (sx, -4.04, 1.08), (0.68, 0.04, 0.15), dark)
# solid splash shield segment in front of the vessel mouth line
C.box("SplashShield", (-2.6, -3.85, 1.2), (4.6, 0.14, 2.4), steel_dark,
      bevel_w=0.03)
C.box("ShieldStripe", (-2.6, -3.94, 2.18), (4.6, 0.05, 0.42), yellow_mat)
for i in range(9):
    lump = C.sphere("ShieldSkull", (-4.6 + i * 0.5 + random.uniform(-0.15, 0.15),
                                    -3.99, random.uniform(0.5, 2.4)),
                    random.uniform(0.07, 0.18), slag_mat, segments=8)
    lump.scale = (1.1, 0.3, 0.9)
CX, CY = 5.6, -5.6
C.box("ConsoleBack", (CX, CY + 1.0, 1.85), (3.9, 0.14, 3.1), white_mat,
      bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.09, 0.75), (3.92, 0.05, 0.42), arm_mat)
C.box("ConsoleRoof", (CX, CY + 0.3, 3.52), (4.1, 2.3, 0.14), steel_dark)
for sx in (-1.9, 1.9):
    C.box("CanopyPost", (CX + sx, CY - 0.8, 1.75), (0.13, 0.13, 3.4), steel_dark)
# wear-map screen: vessel silhouette dots, slag line red/amber, rest green
C.box("WearMapScreen", (CX - 0.95, CY + 0.9, 2.6), (1.55, 0.07, 1.6), dark,
      rot=(0.05, 0, 0))
for gy in range(9):
    half = 3 if gy in (0, 8) else (4 if gy in (1, 7) else 5)
    for gx in range(-half, half + 1):
        if gy in (4, 5) and gx >= 2:
            m = screen_bad
        elif gy in (4, 5):
            m = screen_warn
        elif gy == 3 and gx >= 3:
            m = screen_warn
        else:
            m = screen_ok
        C.cyl("WearDot", (CX - 0.95 + gx * 0.145, CY + 0.85, 2.02 + gy * 0.145),
              0.05, 0.03, m, rot=(math.pi / 2, 0, 0), vertices=8)
for i, ox in enumerate((0.55, 1.45)):
    C.box("TrendScreen", (CX + ox, CY + 0.9, 2.6), (0.8, 0.07, 1.6), screen,
          rot=(0.05, 0, 0))
C.box("ConsoleDesk", (CX, CY + 0.35, 1.1), (3.3, 0.8, 0.12), dark)
C.box("ConsoleBody", (CX, CY + 0.6, 0.62), (3.3, 0.45, 0.88), steel_dark)
C.sphere("ConsoleBeacon", (CX - 1.85, CY - 0.75, 3.78), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.85, CY - 0.75, 3.64), 0.09, 0.14, dark, vertices=10)
C.cyl("EStop", (CX + 1.05, CY + 0.45, 1.26), 0.09, 0.12, red_mat, vertices=14)
# wireless remote pendant on the desk
C.box("RemotePendant", (CX - 0.55, CY + 0.28, 1.22), (0.34, 0.5, 0.09),
      yellow_mat, rot=(0.35, 0, 0.15), bevel_w=0.03)
C.cyl("PendantStick", (CX - 0.62, CY + 0.22, 1.36), 0.03, 0.16, dark,
      rot=(0.35, 0, 0), vertices=8)
# operator seated behind the barrier, facing the screens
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
for sx in (-0.27, 0.27):
    C.cyl("Joystick", (OX + sx, OY + 0.58, 1.27), 0.028, 0.17, red_mat,
          vertices=8)
# hand gunning lance racked unused by the barrier: nobody hand-guns any more
seg("HandLance", (1.15, -3.72, 0.1), (1.55, -3.85, 2.3), 0.045, steel,
    vertices=8)
C.box("HandLanceGrip", (1.24, -3.75, 0.65), (0.1, 0.1, 0.55), red_mat,
      rot=(0.18, 0, -0.18))
seg("HandLanceHose", (1.15, -3.72, 0.12), (0.4, -3.3, 0.1), 0.05, hose_mat,
    vertices=8)

# ---------------------------------------------------------------- background bay
for bx in (-11.5, -6.0, 0.5, 7.0, 12.0):
    C.box("BayColumn", (bx, 8.6, 5.5), (0.55, 0.55, 11.0), column_mat)
beam("CraneBeam", (-12.5, 9.6, 11.2), (12.5, 9.6, 11.2), 0.5, 0.7, tank_accent)
C.box("CraneTrolley", (-6.4, 9.6, 10.65), (1.3, 0.9, 0.8), arm_dark, bevel_w=0.05)
seg("CraneCable", (-6.4, 9.6, 10.25), (-6.4, 9.6, 7.4), 0.035, dark, vertices=6)
C.box("HookBlock", (-6.4, 9.6, 7.1), (0.5, 0.35, 0.65), arm_dark, bevel_w=0.04)
# oxygen lance parked vertical behind the vessel
seg("OxygenLance", (1.9, 6.4, 3.2), (1.9, 6.4, 10.6), 0.17, steel, vertices=14)
C.cyl("LanceCarriage", (1.9, 6.4, 8.6), 0.42, 1.1, arm_dark, vertices=14)
beam("LanceGuide", (1.9, 6.4, 10.6), (1.9, 8.6, 10.6), 0.25, 0.25, column_mat)
# steel ladle with glowing top, back left
C.cyl("Ladle", (-9.6, 4.6, 2.1), 1.85, 4.2, shell_mat, vertices=28)
C.cyl("LadleTop", (-9.6, 4.6, 4.22), 1.62, 0.1, molten_mat, vertices=28)
C.torus("LadleRim", (-9.6, 4.6, 4.25), 1.82, 0.13, steel_dark)
for sx in (-1, 1):
    C.box("LadleTrunnion", (-9.6 + sx * 2.0, 4.6, 3.4), (0.4, 0.5, 0.5), steel_dark)
# scrap bucket back right
C.cyl("ScrapBucket", (10.8, 5.2, 1.9), 1.7, 3.8, rust_mat, vertices=24)
for i in range(12):
    lump = C.box("ScrapPiece", (10.8 + random.uniform(-1.1, 1.1),
                                5.2 + random.uniform(-1.1, 1.1),
                                3.85 + random.uniform(0, 0.35)),
                 (random.uniform(0.4, 0.9), random.uniform(0.25, 0.6), 0.22),
                 steel_dark, rot=(random.uniform(0, 0.6), random.uniform(0, 0.6),
                                  random.uniform(0, 3.0)))
# charging-floor stairs up to the gunning platform
for i in range(7):
    C.box("StairStep", (GX + 3.3 - i * 0.42, GY - 1.75, 0.35 + i * 0.36),
          (0.5, 0.95, 0.09), steel_dark)
beam("StairRail", (GX + 3.55, GY - 2.2, 1.15), (GX + 0.9, GY - 2.2, 3.55),
     0.06, 0.06, yellow_mat)
# refractory material pallets front left
for px, py in ((-8.3, -2.2), (-6.7, -2.5)):
    C.box("Pallet", (px, py, 0.14), (1.35, 1.35, 0.16), rust_mat)
    for layer in range(3):
        C.box("MaterialBag", (px, py, 0.52 + layer * 0.52), (1.2, 1.2, 0.48),
              white_mat, rot=(0, 0, layer * 0.07), bevel_w=0.1)
    C.box("BagStripe", (px, py - 0.62, 1.05), (0.85, 0.04, 0.5), tank_mat)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(50), 0, math.radians(-30)), energy=1.1,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("VesselGlow", (VX, VY - 2.4, VZ + 3.8), color=(1.0, 0.45, 0.12),
              power=620, radius=1.2)
C.point_light("MouthGlow", (VX + 0.6, VY - 2.6, VZ + 5.6),
              color=(1.0, 0.55, 0.2), power=420, radius=0.8)
C.point_light("BayLight", (3.5, -6.5, 8.5), color=(0.92, 0.95, 1.0),
              power=1100, radius=0.8)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.2, 3.8),
              color=(0.9, 0.93, 1.0), power=340, radius=0.4)
C.point_light("LadleGlow", (-9.6, 2.6, 5.2), color=(1.0, 0.5, 0.15),
              power=320, radius=0.7)

C.set_camera((1.7, -21.5, 9.2), (-0.5, 0.9, 3.5), lens=34, fstop=6.0,
             focus_loc=(VX + 1.2, VY, VZ + 3.2))

C.finish("gunning", samples=14 if os.environ.get("PREVIEW") else 96)
