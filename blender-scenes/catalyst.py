"""Inert-atmosphere catalyst unloading scene: a cutaway fixed-bed
reactor kept under a nitrogen blanket (pyrophoric spent catalyst,
oxygen near zero inside), with a CatSpider-style fixed suction arm
braced by stabilization outriggers vacuuming the catalyst bed while
the operator runs it from a console outside the nitrogen zone.
Nobody enters the vessel: breathing the atmosphere inside kills.
Run: blender -b --python catalyst.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(24)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.55, rotation=35)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.43), rough_scale=0.7)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.35, roughness=0.45)
steel_dark = C.pbr("SteelDark", (0.27, 0.29, 0.32), metallic=0.35, roughness=0.55)
vessel_mat = C.pbr("VesselShell", (0.46, 0.48, 0.50), metallic=0.3,
                   roughness=0.55, bump=0.15, noise_scale=6.0)
vessel_band = C.pbr("VesselBand", (0.36, 0.38, 0.40), metallic=0.3, roughness=0.6)
cut_edge = C.pbr("CutEdge", (0.85, 0.45, 0.10), roughness=0.55)
bed_mat = C.pbr("CatalystBed", (0.16, 0.12, 0.08), roughness=1.0, bump=0.6,
                noise_scale=18.0)
pellet_mat = C.pbr("CatalystPellet", (0.30, 0.22, 0.14), roughness=0.95)
pellet_dark = C.pbr("CatalystPelletDark", (0.16, 0.13, 0.10), roughness=1.0)
spider_mat = C.pbr("SpiderOrange", (0.72, 0.22, 0.01), metallic=0.25,
                   roughness=0.45)
tool_mat = C.pbr("ToolSteel", (0.72, 0.74, 0.76), metallic=0.5, roughness=0.32)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
hose_mat = C.pbr("VacuumHose", (0.08, 0.08, 0.09), roughness=0.85)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
white_mat = C.pbr("ConsoleWhite", (0.82, 0.84, 0.86), metallic=0.15,
                  roughness=0.5)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.08), roughness=0.8)
screen = C.pbr("Screen", (0.08, 0.40, 0.62), emission=(0.12, 0.45, 0.8),
               emission_strength=2.4)
screen2 = C.pbr("ScreenAmber", (0.55, 0.32, 0.06), emission=(0.9, 0.5, 0.1),
                emission_strength=1.8)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
lamp_mat = C.pbr("LampPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                 emission_strength=2.0)
pipe_mat = C.pbr("PipeInsul", (0.62, 0.64, 0.66), metallic=0.25, roughness=0.5)
rust_mat = C.pbr("RustPipe", (0.42, 0.28, 0.18), metallic=0.2, roughness=0.8,
                 bump=0.3, noise_scale=8.0)
n2_mat = C.pbr("NitrogenBlue", (0.05, 0.30, 0.62), metallic=0.25, roughness=0.45)
dust_mat = C.pbr("CatalystDust", (0.55, 0.47, 0.36), roughness=1.0)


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


def arc_panels(name, cx, cy, radius, z0, z1, mat, a0, a1, n=22, thick=0.16):
    """Curved wall from tangent panels between angles a0..a1 (rad from
    +X; camera looks from -Y, so the open cutaway faces near -pi/2)."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        w = 2 * math.pi * radius / n * ((a1 - a0) / (2 * math.pi)) * 1.06
        C.box(name, (cx + radius * math.cos(a), cy + radius * math.sin(a),
                     (z0 + z1) / 2), (thick, w, z1 - z0), mat,
              rot=(0, 0, a))


# ---------------------------------------------------------------- ground
C.box("Ground", (0, 2.0, -0.08), (46.0, 30.0, 0.16), floor_mat)
for i in range(22):   # nitrogen-zone barrier stripes in front
    C.box("FloorStripe", (-9.0 + i * 0.9, -5.4, 0.03), (0.5, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- reactor (cutaway)
DX, DY, DR = -2.4, 0.8, 2.6          # vessel centre / radius (scaled)
# skirt + support legs
C.cyl("VesselSkirt", (DX, DY, 1.05), DR * 0.9, 2.1, vessel_band, vertices=28)
C.cyl("SkirtOpening", (DX, DY - DR * 0.9, 0.85), 0.55, 0.25, dark,
      rot=(math.pi / 2, 0, 0), vertices=18)
# shell: back ~235 degrees, front cut away to show bed + robot
arc_panels("VesselShell", DX, DY, DR, 2.1, 10.6, vessel_mat,
           -0.62, math.pi + 0.62, n=28, thick=0.18)
for bz in (4.4, 6.9, 9.4):
    arc_panels("VesselBand", DX, DY, DR + 0.07, bz, bz + 0.32, vessel_band,
               -0.62, math.pi + 0.62, n=28, thick=0.12)
for a in (-0.62, math.pi + 0.62):
    C.box("CutEdge", (DX + DR * math.cos(a), DY + DR * math.sin(a), 6.35),
          (0.2, 0.2, 8.5), cut_edge, rot=(0, 0, a))
# top head (back half) + open 600mm manway the robot went through
arc_panels("VesselTop", DX, DY, DR * 0.96, 10.6, 11.25, vessel_mat,
           -0.62, math.pi + 0.62, n=28, thick=0.18)
C.cyl("TopDeck", (DX, DY, 11.32), DR + 0.4, 0.16, steel_dark, vertices=28)
C.cyl("ManwayNeck", (DX, DY, 11.75), 0.62, 0.75, steel, vertices=20)
C.torus("ManwayFlange", (DX, DY, 12.12), 0.62, 0.09, steel_dark)
# manway cover swung open on its davit arm, nitrogen venting past it
C.cyl("ManwayCover", (DX - 1.55, DY - 0.4, 12.35), 0.68, 0.16, vessel_band,
      rot=(0.5, 0.35, 0), vertices=20)
beam("DavitArm", (DX - 2.2, DY + 0.5, 11.4), (DX - 1.55, DY - 0.4, 12.55),
     0.12, 0.12, yellow_mat)
for i in range(10):                   # pale nitrogen haze escaping the manway
    t = i / 10.0
    C.sphere("N2Haze", (DX + 0.3 + t * 1.3 + random.uniform(-0.2, 0.2),
                        DY - 0.3 + random.uniform(-0.25, 0.25),
                        12.35 + t * 1.9), 0.16 + t * 0.38, dust_mat,
             segments=9)
# side nozzles + inlet elbow removed and blinded
seg("InletNozzle", (DX + DR, DY + 0.8, 9.8), (DX + DR + 0.9, DY + 0.8, 9.8),
    0.42, steel, vertices=16)
C.cyl("BlindFlange", (DX + DR + 0.98, DY + 0.8, 9.8), 0.55, 0.14, red_mat,
      rot=(0, math.pi / 2, 0), vertices=16)
seg("OutletNozzle", (DX - DR, DY + 0.6, 3.1), (DX - DR - 0.9, DY + 0.6, 3.1),
    0.38, steel, vertices=16)
C.cyl("BlindFlange2", (DX - DR - 0.98, DY + 0.6, 3.1), 0.5, 0.14, red_mat,
      rot=(0, math.pi / 2, 0), vertices=16)
# catalyst bed: back-half mass, cut face, pellet texture on top
arc_panels("BedWall", DX, DY, DR - 0.24, 2.2, 5.6, bed_mat,
           -0.62, math.pi + 0.62, n=24, thick=0.34)
C.box("BedFace", (DX, DY + 0.62, 3.9), (4.45, 0.24, 3.4), bed_mat)
# suction crater where the arm is working + crust slabs leaning on wall
crater = C.cone("SuctionCrater", (DX + 0.95, DY - 0.35, 5.75), 1.05, 0.75,
                pellet_dark, rot=(math.pi, 0, 0), vertices=20)
crater.scale = (1.0, 0.85, 1.0)
for i in range(260):                  # pellets scattered on the bed top
    ang = random.uniform(-0.5, math.pi + 0.5)
    rr = random.uniform(0.3, DR - 0.45)
    px, py = DX + rr * math.cos(ang), DY + rr * math.sin(ang)
    if (px - (DX + 0.95)) ** 2 + (py - (DY - 0.35)) ** 2 < 0.85:
        continue
    s = random.uniform(0.05, 0.1)
    C.sphere("Pellet", (px, py, 5.62 + random.uniform(0, 0.09)), s,
             pellet_mat if i % 3 else pellet_dark, segments=6)
for cx, cz, tilt in ((-1.7, 6.15, 0.5), (-0.9, 5.95, -0.35), (1.85, 6.3, 0.7)):
    C.box("CrustSlab", (DX + cx, DY + 1.15, cz), (0.95, 0.22, 1.15),
          pellet_dark, rot=(tilt, 0.12, 0.2), bevel_w=0.05)
# support grid under the bed hinted at the cut face
for i in range(7):
    C.box("SupportGrid", (DX - 1.9 + i * 0.64, DY + 0.45, 2.35),
          (0.1, 0.1, 0.5), steel_dark)

# ---------------------------------------------------------------- CatSpider inside
# central hub braced by 4 stabilization outriggers against the wall,
# knuckle vacuum arm reaching down to the bed (fixed, not driving)
HX, HY, HZ = DX, DY + 0.25, 7.55
C.cyl("SpiderHub", (HX, HY, HZ), 0.52, 0.95, spider_mat, vertices=18)
C.cyl("SpiderHubTop", (HX, HY, HZ + 0.62), 0.36, 0.32, steel_dark, vertices=16)
C.torus("HubRing", (HX, HY, HZ - 0.42), 0.52, 0.07, yellow_mat)
for ang in (0.45, 1.75, 2.9, 4.15, 5.45):
    ex = DX + (DR - 0.35) * math.cos(ang)
    ey = DY + (DR - 0.35) * math.sin(ang)
    ez = HZ + (0.55 if ang < 3 else -0.75)
    seg("Outrigger", (HX, HY, HZ), (ex, ey, ez), 0.11, spider_mat, vertices=10)
    seg("OutriggerInner", (HX + (ex - HX) * 0.55, HY + (ey - HY) * 0.55,
                           HZ + (ez - HZ) * 0.55), (ex, ey, ez), 0.075,
        tool_mat, vertices=8)
    C.box("OutriggerFoot", (ex, ey, ez), (0.34, 0.34, 0.42), steel_dark,
          rot=(0, 0, ang), bevel_w=0.03)
# knuckle + extendable suction arm down to the crater
KX, KY, KZ = HX + 0.45, HY - 0.3, HZ - 0.75
C.sphere("Knuckle", (KX, KY, KZ), 0.34, steel_dark, segments=14)
seg("SuctionArmUpper", (HX, HY, HZ - 0.4), (KX, KY, KZ), 0.21, spider_mat,
    vertices=14)
TIP = Vector((DX + 0.95, DY - 0.35, 5.95))
seg("SuctionArm", (KX, KY, KZ), tuple(TIP + Vector((0, 0, 0.35))), 0.19,
    spider_mat, vertices=14)
seg("SuctionArmInner", tuple(TIP + Vector((-0.28, 0.16, 0.95))),
    tuple(TIP + Vector((0, 0, 0.3))), 0.145, tool_mat, vertices=12)
C.cone("SuctionHead", tuple(TIP), 0.34, 0.5, steel_dark,
       rot=(math.pi, 0, 0), vertices=16)
for i in range(46):                   # pellets streaming into the head
    t = random.random()
    p = TIP + Vector((random.uniform(-0.5, 0.5) * (1 - t),
                      random.uniform(-0.42, 0.42) * (1 - t),
                      -0.45 + t * 0.55))
    C.sphere("StreamingPellet", tuple(p), random.uniform(0.035, 0.07),
             pellet_mat, segments=6)
for i in range(9):                    # dust puffs around the crater
    C.sphere("BedDust", (TIP.x + random.uniform(-0.85, 0.85),
                         TIP.y + random.uniform(-0.6, 0.45),
                         5.85 + random.uniform(0, 0.55)),
             random.uniform(0.09, 0.18), dust_mat, segments=8)
# Ex-rated cameras + lights on the hub (five-camera guidance)
for ang in (-0.7, 0.15, 0.95, 2.4, 3.6):
    cx = HX + 0.58 * math.cos(ang)
    cy = HY + 0.58 * math.sin(ang)
    C.box("SpiderCamera", (cx, cy, HZ + 0.28), (0.17, 0.17, 0.22), dark,
          rot=(0.5, 0, ang), bevel_w=0.02)
    C.sphere("SpiderLamp", (cx, cy - 0.05, HZ + 0.02), 0.07, lamp_mat,
             segments=8)
# hydraulic lines + vacuum hose up through the manway
seg("HydLine1", (HX - 0.3, HY + 0.35, HZ + 0.5), (DX - 0.28, DY + 0.3, 11.6),
    0.055, dark, vertices=8)
seg("HydLine2", (HX + 0.05, HY + 0.45, HZ + 0.55), (DX + 0.02, DY + 0.38, 11.6),
    0.055, yellow_mat, vertices=8)
seg("VacHoseIn", (HX + 0.38, HY - 0.1, HZ + 0.45), (DX + 0.34, DY - 0.05, 11.9),
    0.21, hose_mat, vertices=14)
# hoist cable from the top deck crane beam that lowered it in
beam("HoistBeam", (DX - 3.4, DY + 1.9, 12.9), (DX + 0.4, DY + 0.4, 12.9),
     0.2, 0.26, yellow_mat)
beam("HoistPost", (DX - 3.4, DY + 1.9, 11.4), (DX - 3.4, DY + 1.9, 12.9),
     0.2, 0.2, steel_dark)
seg("HoistCable", (DX - 0.15, DY + 0.25, 12.85), (HX, HY, HZ + 0.85), 0.03,
    dark, vertices=6)

# ---------------------------------------------------------------- top platform + stairs
C.box("TopPlatform", (DX + 3.15, DY - 0.6, 11.28), (2.3, 3.4, 0.14), steel_dark)
for ex, ey, dx, dy in ((DX + 4.25, DY - 0.6, 0.07, 3.4),
                       (DX + 3.15, DY - 2.25, 2.3, 0.07)):
    C.box("PlatRail", (ex, ey, 12.25), (dx, dy, 0.07), yellow_mat)
    C.box("PlatRailMid", (ex, ey, 11.85), (dx, dy, 0.05), yellow_mat)
for i in range(12):                   # stair tower down the right side
    C.box("StairStep", (DX + 4.55, DY - 1.9, 0.6 + i * 0.94),
          (1.05, 0.32, 0.09), steel_dark)
beam("StairRail", (DX + 5.05, DY - 2.05, 1.5), (DX + 5.05, DY - 2.05, 12.1),
     0.06, 0.06, yellow_mat)
beam("StairRail2", (DX + 4.05, DY - 2.05, 1.5), (DX + 4.05, DY - 2.05, 12.1),
     0.06, 0.06, yellow_mat)

# ---------------------------------------------------------------- vacuum unit + hopper (outside, right)
VX, VY = 3.1, -3.55
C.box("VacSkid", (VX, VY, 0.3), (4.6, 2.2, 0.36), steel_dark, bevel_w=0.04)
C.cyl("VacBlower", (VX - 1.25, VY + 0.25, 1.25), 0.78, 2.3, n2_mat,
      rot=(0, math.pi / 2, 0), vertices=20)
C.box("VacMotor", (VX + 0.65, VY + 0.25, 1.2), (1.5, 1.35, 1.5), yellow_mat,
      bevel_w=0.05)
C.cyl("Cyclone", (VX + 1.95, VY - 0.15, 2.5), 0.72, 2.5, steel, vertices=20)
C.cone("CycloneCone", (VX + 1.95, VY - 0.15, 0.95), 0.72, 1.0, steel_dark,
       rot=(math.pi, 0, 0), vertices=20)
C.cyl("CycloneTop", (VX + 1.95, VY - 0.15, 3.95), 0.4, 0.45, steel_dark,
      vertices=16)
# spent-catalyst drum under the cyclone + filled drums beside it
for i, (ox, oy) in enumerate(((1.95, -0.15), (3.05, -0.95), (3.05, 0.15),
                              (3.95, -0.45))):
    C.cyl("CatalystDrum", (VX + ox, VY + oy, 0.62), 0.42, 1.24,
          n2_mat if i == 0 else steel_dark, vertices=18)
    C.torus("DrumRim", (VX + ox, VY + oy, 1.18), 0.42, 0.035, dark)
    if i > 0:
        C.cyl("DrumLid", (VX + ox, VY + oy, 1.27), 0.43, 0.07, yellow_mat,
              vertices=18)
# big vacuum hose: manway -> down the vessel -> vacuum unit
seg("VacHose1", (DX + 0.34, DY - 0.05, 11.9), (DX + 2.9, DY - 1.7, 11.35),
    0.21, hose_mat, vertices=14)
seg("VacHose2", (DX + 2.9, DY - 1.7, 11.35), (DX + 3.35, DY - 2.1, 6.2),
    0.21, hose_mat, vertices=14)
seg("VacHose3", (DX + 3.35, DY - 2.1, 6.2), (VX - 2.1, VY - 0.5, 1.7),
    0.21, hose_mat, vertices=14)
seg("VacHose4", (VX - 2.1, VY - 0.5, 1.7), (VX + 1.55, VY - 0.15, 3.35),
    0.19, hose_mat, vertices=14)
for hz in (4.2, 6.8, 9.4):
    C.torus("HoseClamp", (DX + 3.28, DY - 2.02, hz), 0.25, 0.045, yellow_mat)

# ---------------------------------------------------------------- nitrogen supply
NX, NY = -7.9, -2.6
C.box("N2Skid", (NX, NY, 0.26), (3.2, 1.8, 0.32), steel_dark, bevel_w=0.04)
for i in range(4):
    C.cyl("N2Bottle", (NX - 1.05 + i * 0.7, NY, 1.35), 0.29, 2.15, n2_mat,
          vertices=16)
    C.sphere("N2BottleTop", (NX - 1.05 + i * 0.7, NY, 2.42), 0.29, n2_mat,
             segments=12).scale = (1, 1, 0.6)
    C.cyl("N2Valve", (NX - 1.05 + i * 0.7, NY, 2.68), 0.09, 0.22, tool_mat,
          vertices=10)
seg("N2Header", (NX - 1.05, NY, 2.78), (NX + 1.05, NY, 2.78), 0.07, tool_mat,
    vertices=8)
seg("N2Line1", (NX + 1.05, NY, 2.78), (DX - 3.3, DY - 2.3, 0.45), 0.08, n2_mat,
    vertices=8)
seg("N2Line2", (DX - 3.3, DY - 2.3, 0.45), (DX - 3.05, DY - 1.6, 9.9), 0.08,
    n2_mat, vertices=8)
seg("N2Line3", (DX - 3.05, DY - 1.6, 9.9), (DX - DR - 0.2, DY - 0.5, 10.15),
    0.08, n2_mat, vertices=8)
# closed-loop nitrogen recirculation cooler beside the vacuum unit
C.box("N2Cooler", (VX - 0.4, VY - 1.85, 1.0), (2.2, 0.9, 1.7), white_mat,
      bevel_w=0.04)
for i in range(5):
    C.box("CoolerFin", (VX - 1.25 + i * 0.43, VY - 2.32, 1.0),
          (0.16, 0.05, 1.45), steel_dark)

# ---------------------------------------------------------------- operator console (outside N2 zone)
SX, SY = 6.9, -5.15
C.box("ConsoleCanopyRoof", (SX, SY, 3.35), (4.3, 2.5, 0.16), steel_dark)
for sx in (-1, 1):
    for sy in (-1, 1):
        C.box("CanopyPost", (SX + sx * 2.0, SY + sy * 1.1, 1.68),
              (0.13, 0.13, 3.2), steel_dark)
C.box("ConsoleBack", (SX, SY + 1.16, 1.75), (4.3, 0.14, 3.1), white_mat,
      bevel_w=0.04)
C.box("ConsoleStripe", (SX, SY + 1.25, 0.72), (4.32, 0.05, 0.4), spider_mat)
# five camera screens + oxygen readout wall
for i, (ox, om) in enumerate(((-1.55, screen), (-0.78, screen2), (0.0, screen),
                              (0.78, screen), (1.55, screen2))):
    C.box("CamScreen", (SX + ox, SY + 1.02, 2.42), (0.68, 0.07, 0.62), om,
          rot=(0.08, 0, 0))
C.box("O2Panel", (SX - 1.55, SY + 1.02, 1.62), (0.85, 0.07, 0.5), red_mat)
C.box("O2Screen", (SX - 1.55, SY + 0.97, 1.62), (0.68, 0.04, 0.34), screen2)
C.box("ConsoleDesk", (SX + 0.25, SY + 0.5, 1.05), (3.3, 0.75, 0.12), dark)
C.box("ConsoleBody", (SX + 0.25, SY + 0.72, 0.6), (3.3, 0.45, 0.85), steel_dark)
C.sphere("ConsoleBeacon", (SX - 1.9, SY - 0.95, 3.62), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (SX - 1.9, SY - 0.95, 3.48), 0.09, 0.14, dark, vertices=10)
# operator seated, facing the screens (away from camera)
OX, OY = SX + 0.1, SY - 0.15
C.box("OpSeat", (OX, OY - 0.42, 0.85), (0.58, 0.16, 1.05), navy, bevel_w=0.06)
C.box("OpSeatBase", (OX, OY - 0.1, 0.62), (0.55, 0.55, 0.16), navy, bevel_w=0.04)
C.box("OpTorso", (OX, OY, 1.42), (0.52, 0.34, 0.78), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.04, 2.08), 0.16, skin)
hat = C.sphere("HardHat", (OX, OY + 0.04, 2.17), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.3, 0.3):
    seg("OpArm", (OX + sx, OY + 0.05, 1.66), (OX + sx * 0.85, OY + 0.5, 1.18),
        0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.85, OY + 0.53, 1.17), 0.065, skin,
             segments=10)
for sx in (-0.26, 0.26):
    C.cyl("Joystick", (OX + sx, OY + 0.53, 1.2), 0.028, 0.17, red_mat,
          vertices=8)
# breathing-air helmets racked unused beside the console: nobody goes in
for i in range(2):
    hx = SX - 1.72 + i * 0.62
    C.box("HelmetShelf", (hx, SY + 0.62, 0.92), (0.52, 0.5, 0.08), steel_dark)
    helm = C.sphere("AirHelmet", (hx, SY + 0.62, 1.22), 0.21, yellow_mat,
                    segments=14)
    helm.scale = (1.0, 1.0, 1.12)
    C.box("HelmetVisor", (hx, SY + 0.44, 1.22), (0.26, 0.06, 0.2), dark)
# barrier fence + warning signs between console and vessel
for i in range(9):
    C.box("BarrierPost", (-4.6 + i * 1.55, -4.55, 0.62), (0.08, 0.08, 1.24),
          yellow_mat)
C.box("BarrierRailTop", (1.6, -4.55, 1.22), (12.6, 0.06, 0.08), yellow_mat)
C.box("BarrierRailMid", (1.6, -4.55, 0.68), (12.6, 0.05, 0.06), yellow_mat)
for sx in (-2.6, 1.8, 5.9):
    C.box("WarnSign", (sx, -4.62, 1.0), (0.85, 0.05, 0.62), white_mat)
    C.box("WarnSignStripe", (sx, -4.66, 1.18), (0.85, 0.04, 0.24), red_mat)
    C.box("WarnSignStripe2", (sx, -4.66, 0.82), (0.6, 0.04, 0.12), dark)
# cable tray console -> vessel (the teleop link)
seg("CableTray", (SX - 2.1, SY + 0.7, 0.3), (DX + 3.6, DY - 2.6, 0.3), 0.09,
    dark, vertices=8)
seg("CableTray2", (DX + 3.6, DY - 2.6, 0.3), (DX + 3.3, DY - 2.05, 9.6), 0.05,
    dark, vertices=6)

# ---------------------------------------------------------------- background plant
EX = 3.4
C.cyl("Vessel2Skirt", (EX, 3.4, 1.05), DR * 0.82, 2.1, vessel_band, vertices=24)
C.cyl("Vessel2Shell", (EX, 3.4, 6.2), DR * 0.92, 8.3, vessel_mat, vertices=28)
for bz in (4.2, 6.6, 9.0):
    C.cyl("Vessel2Band", (EX, 3.4, bz), DR * 0.92 + 0.07, 0.32, vessel_band,
          vertices=28)
C.sphere("Vessel2Top", (EX, 3.4, 10.35), DR * 0.92, vessel_mat,
         segments=20).scale = (1, 1, 0.45)
seg("Vessel2Pipe", (EX - 1.4, 3.4, 10.6), (DX + 1.8, DY + 1.7, 11.1), 0.3,
    pipe_mat, vertices=14)
# fractionator tower back-left
FX, FY = -9.6, 4.8
C.cyl("Fractionator", (FX, FY, 7.4), 1.45, 14.8, steel, vertices=24)
for fz in (3.2, 6.4, 9.6, 12.8):
    C.cyl("FracPlatform", (FX, FY, fz), 1.95, 0.14, steel_dark, vertices=24)
    C.torus("FracRail", (FX, FY, fz + 0.95), 1.9, 0.035, yellow_mat)
C.sphere("FracTop", (FX, FY, 14.8), 1.45, steel, segments=18).scale = (1, 1, 0.55)
seg("FracPipe", (FX + 1.3, FY - 0.6, 4.4), (-5.2, 3.2, 2.4), 0.34, rust_mat,
    vertices=14)
# pipe rack right-back
for px in (8.2, 10.0, 11.8):
    beam("RackPost", (px, 4.4, 0), (px, 4.4, 5.4), 0.28, 0.28, steel_dark)
beam("RackBeam", (7.8, 4.4, 5.4), (12.2, 4.4, 5.4), 0.3, 0.3, steel_dark)
for py, pz, pr, pm in ((4.05, 5.85, 0.3, pipe_mat), (4.75, 5.85, 0.24, rust_mat),
                       (4.4, 6.35, 0.2, pipe_mat)):
    seg("RackPipe", (7.8, py, pz), (12.2, py, pz), pr, pm, vertices=14)
# floodlight poles
for lx, ly in ((-6.4, -4.2), (8.6, -3.4)):
    C.cyl("FloodPole", (lx, ly, 3.1), 0.09, 6.2, steel_dark, vertices=10)
    C.box("FloodHead", (lx, ly, 6.35), (0.75, 0.2, 0.34), lamp_mat,
          rot=(-0.55, 0, 0))

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(52), 0, math.radians(-38)), energy=2.6,
            color=(1.0, 0.96, 0.9), angle=4.0)
C.point_light("VesselLight", (DX - 1.0, DY - 5.2, 8.6), color=(0.92, 0.95, 1.0),
              power=650, radius=0.6)
C.point_light("BedLight", (HX - 0.8, HY - 2.6, HZ + 1.2),
              color=(1.0, 0.93, 0.8), power=420, radius=0.45)
C.point_light("ConsoleLight", (SX - 0.8, SY - 3.0, 3.4),
              color=(0.9, 0.93, 1.0), power=260, radius=0.4)
C.point_light("VacLight", (VX - 0.6, VY - 4.2, 4.6), color=(0.92, 0.94, 1.0),
              power=340, radius=0.6)

C.set_camera((0.9, -27.5, 10.9), (0.0, 0.2, 6.0), lens=34, fstop=6.0,
             focus_loc=(DX + 0.4, DY - 0.4, 6.6))

C.finish("catalyst", samples=96)
