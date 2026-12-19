"""Tunnel face shotcrete scene: a vehicle-mounted fixed spraying boom
(Normet Spraymec / Putzmeister SPM 500 class) spraying wet-mix shotcrete
onto the freshly excavated, still unsupported tunnel face and crown,
while the operator stands back in the already-supported zone with a
radio remote pendant. Nobody stands under unsupported ground.
Run: blender -b --python shotcrete.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(19)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.20, rotation=10)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=9.0,
                      tint=(0.36, 0.35, 0.34), rough_scale=0.55)
rock_wall = C.pbr("RockWall", (0.21, 0.18, 0.15), roughness=0.97, bump=0.5,
                  noise_scale=6.0)
shot_wall = C.pbr("ShotcreteWall", (0.48, 0.48, 0.46), roughness=0.9, bump=0.3,
                  noise_scale=8.0)
steel = C.pbr("Steel", (0.50, 0.53, 0.56), metallic=0.8, roughness=0.38)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
boom_red = C.pbr("BoomRed", (0.62, 0.10, 0.05), metallic=0.25, roughness=0.42)
body_white = C.pbr("BodyWhite", (0.78, 0.79, 0.80), metallic=0.2, roughness=0.45)
glass = C.pbr("CabGlass", (0.40, 0.58, 0.66), metallic=0.1, roughness=0.12)
fresh = C.pbr("FreshShotcrete", (0.40, 0.40, 0.38), roughness=0.85, bump=0.35,
              noise_scale=9.0)
rock = C.pbr("Rock", (0.27, 0.23, 0.19), roughness=0.97, bump=0.4, noise_scale=7.0)
rock_dark = C.pbr("RockDark", (0.19, 0.16, 0.13), roughness=0.97, bump=0.4,
                  noise_scale=9.0)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
hivis = C.pbr("HiVis", (0.85, 0.55, 0.04), roughness=0.8)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
screen = C.pbr("Screen", (0.1, 0.45, 0.65), emission=(0.15, 0.5, 0.8),
               emission_strength=2.4)
beacon = C.pbr("BeaconMat", (1, 0.55, 0.08), emission=(1, 0.45, 0.05),
               emission_strength=5.0)
dust_mat = C.pbr("DustPuff", (0.52, 0.50, 0.46), roughness=1.0)
spray_mat = C.pbr("SprayCone", (0.66, 0.66, 0.62), roughness=0.9, emission=(0.45, 0.45, 0.42), emission_strength=0.55)
duct_mat = C.pbr("VentDuct", (0.80, 0.62, 0.10), roughness=0.75)


def seg(name, a, b, radius, mat, vertices=14):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.cyl(name, tuple(mid), radius, (b - a).length, mat, vertices=vertices)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def beam(name, a, b, w, h, mat):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    obj = C.box(name, tuple(mid), (w, h, (b - a).length), mat, bevel_w=0.04)
    obj.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return obj


def boulder(name, loc, r, mat=rock):
    obj = C.sphere(name, loc, r, mat, segments=14)
    obj.scale = (random.uniform(0.85, 1.25), random.uniform(0.8, 1.1),
                 random.uniform(0.65, 0.95))
    obj.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3),
                          random.uniform(0, 3))
    return obj


# ---------------------------------------------------------------- tunnel shell
# Arch profile: vertical walls to z=2.8, semicircular crown radius 6.5
# centred at z=2.8 (crown at z=9.3). Supported (shotcreted) zone in front
# (y -4.5..0.6), freshly excavated unsupported zone toward the face.
R, SPRING = 6.5, 2.8
C.box("Floor", (0, 0.5, -0.06), (14.5, 12.5, 0.12), floor_mat)


def arch_band(y0, y1, mat, radius_off=0.0, name="Arch"):
    depth = y1 - y0
    yc = (y0 + y1) / 2
    # side walls
    for sx in (-1, 1):
        C.box(name + "Wall", (sx * (R + radius_off + 0.3), yc, SPRING / 2),
              (0.6, depth, SPRING), mat)
    # crown segments
    n = 15
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        rr = R + radius_off + 0.3
        x = rr * math.cos(am)
        z = SPRING + rr * math.sin(am)
        seg_len = rr * (a1 - a0) + 0.12
        C.box(name + "Crown", (x, yc, z), (seg_len, depth, 0.6), mat,
              rot=(0, math.pi / 2 - am, 0))


arch_band(-4.5, 0.6, shot_wall, radius_off=-0.12, name="Supported")
arch_band(0.6, 5.6, rock_wall, radius_off=0.0, name="Unsupported")
# excavation face (back wall) with drill/blast rock texture
C.box("Face", (0, 5.9, 4.4), (14.5, 0.7, 9.6), rock_wall)
for i in range(30):
    fr = boulder("FaceRock", (random.uniform(-6.2, 6.2), 5.62,
                              random.uniform(0.3, 8.6)),
                 random.uniform(0.16, 0.38), rock_dark if i % 2 else rock)
    fr.scale = (fr.scale[0], 0.4, fr.scale[2])
# fresh shotcrete patches already sprayed on the face / crown shoulder
for px, pz, pr in ((-2.4, 7.3, 1.15), (-4.3, 6.1, 0.8), (-0.6, 8.0, 0.75),
                   (1.6, 7.6, 0.62), (-3.6, 4.6, 0.72), (-3.3, 7.9, 0.7), (-1.5, 6.4, 0.65)):
    p = C.sphere("FreshPatch", (px, 5.62, pz), pr, fresh, segments=20)
    p.scale = (1.2, 0.22, 0.9)
# steel arch ribs + rock bolts in the supported zone
for ry in (-3.4, -1.7, 0.0):
    for sx in (-1, 1):
        C.box("RibLeg", (sx * (R - 0.28), ry, SPRING / 2), (0.22, 0.2, SPRING), dark)
    n = 13
    for i in range(n):
        am = math.pi * (i + 0.5) / n
        rr = R - 0.28
        C.box("RibCrown", (rr * math.cos(am), ry, SPRING + rr * math.sin(am)),
              (rr * math.pi / n + 0.05, 0.2, 0.22), dark,
              rot=(0, math.pi / 2 - am, 0))
for i in range(30):
    am = random.uniform(0.15, math.pi - 0.15)
    rr = R - 0.22
    C.cyl("RockBolt", (rr * math.cos(am), random.uniform(-4.2, 0.4),
                       SPRING + rr * math.sin(am)),
          0.05, 0.1, steel, rot=(0, math.pi / 2 - am, 0), vertices=8)
# ventilation duct along the left crown + hanging work lights
seg("VentDuct", (-5.1, -4.4, 6.9), (-5.1, 4.6, 6.9), 0.45, duct_mat, vertices=20)
for vy in (-3.0, -0.5, 2.0, 4.2):
    C.torus("VentBand", (-5.1, vy, 6.9), 0.47, 0.05, dark, rot=(math.pi / 2, 0, 0))
seg("VentDrop", (-5.1, 4.6, 6.9), (-5.1, 5.2, 5.6), 0.42, duct_mat, vertices=18)
for ly in (-3.6, -1.2, 1.2, 3.6):
    C.box("WorkLight", (5.9, ly, 5.4), (0.14, 0.8, 0.3),
          C.pbr("LampPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                emission_strength=2.0))
    seg("LightCable", (6.1, ly, 5.6), (6.3, ly, 6.6), 0.025, dark, vertices=6)
# muck pile + rebound pile under the spray target
for i in range(22):
    boulder("Muck", (random.uniform(-5.4, 4.6), random.uniform(3.4, 5.2), 0.22),
            random.uniform(0.16, 0.48), rock_dark if i % 3 else rock)
for i in range(12):
    boulder("Rebound", (-2.4 + random.uniform(-1.1, 1.1),
                        4.7 + random.uniform(-0.5, 0.5), 0.16),
            random.uniform(0.1, 0.26), fresh)
# no-entry barrier at the supported/unsupported boundary (sides only,
# the machine boom reaches past it)
for sx in (-1, 1):
    for bx in (3.4, 4.9, 6.2):
        C.cyl("BarrierPost", (sx * bx, 0.6, 0.55), 0.05, 1.1, yellow_mat, vertices=8)
    C.box("BarrierRail", (sx * 4.8, 0.6, 1.08), (3.0, 0.05, 0.07), red_mat)
    C.box("BarrierSign", (sx * 4.8, 0.55, 0.78), (0.85, 0.04, 0.5), red_mat)
for i in range(15):
    C.box("FloorStripe", (-4.6 + i * 0.66, 0.25, 0.015), (0.36, 0.17, 0.03),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- shotcrete machine
MX, MY = 0.9, -0.9   # chassis centre; face is +Y
C.box("Chassis", (MX, MY, 0.85), (2.4, 5.6, 0.55), dark, bevel_w=0.05)
for wx in (-1.05, 1.05):
    for wy in (-1.95, 1.95):
        C.cyl("Wheel", (MX + wx, MY + wy, 0.58), 0.58, 0.42, dark,
              rot=(0, math.pi / 2, 0), vertices=24)
        C.cyl("Hub", (MX + wx * 1.18, MY + wy, 0.58), 0.24, 0.1, steel,
              rot=(0, math.pi / 2, 0), vertices=16)
# pump body + accelerator tank + hopper at the rear
C.box("PumpBody", (MX, MY - 0.4, 1.75), (2.25, 3.1, 1.25), body_white, bevel_w=0.06)
C.box("BodyStripe", (MX, MY - 0.4, 1.95), (2.3, 3.14, 0.34), boom_red)
C.box("BodyVent", (MX - 1.14, MY - 0.4, 1.55), (0.05, 1.7, 0.6), dark)
C.cyl("AccelTank", (MX + 0.95, MY - 1.55, 2.62), 0.42, 1.5, steel,
      rot=(math.pi / 2, 0, 0), vertices=20)
C.box("Hopper", (MX, MY - 2.55, 1.85), (2.0, 1.15, 1.15), boom_red, bevel_w=0.05)
C.box("HopperMouth", (MX, MY - 2.55, 2.48), (1.7, 0.9, 0.14), fresh)
C.box("HopperGrate", (MX, MY - 2.55, 2.58), (1.7, 0.08, 0.05), dark)
# FOPS/ROPS cab (empty while spraying — operator is outside with the remote)
CX, CY = MX - 0.62, MY + 1.95
C.box("Cab", (CX, CY, 2.05), (1.15, 1.5, 1.9), body_white, bevel_w=0.05)
C.box("CabWindowF", (CX, CY + 0.77, 2.35), (0.95, 0.06, 1.0), glass)
C.box("CabWindowS", (CX - 0.59, CY, 2.35), (0.06, 1.2, 1.0), glass)
C.box("CabRoof", (CX, CY, 3.08), (1.3, 1.65, 0.16), dark)
for bx, by in ((MX - 0.62, MY + 1.95), (MX + 0.8, MY - 2.2)):
    C.cyl("BeaconBase", (bx, by, 3.22 if by > MY else 2.55), 0.09, 0.1, dark,
          vertices=12)
    C.sphere("Beacon", (bx, by, 3.38 if by > MY else 2.71), 0.11, beacon,
             segments=12)
# boom pedestal + slew ring at the front of the chassis
PX, PY = MX + 0.55, MY + 2.05
C.cyl("Pedestal", (PX, PY, 1.75), 0.52, 1.3, boom_red, vertices=24)
C.cyl("SlewRing", (PX, PY, 2.48), 0.46, 0.22, dark, vertices=24)
C.box("BoomFoot", (PX, PY, 2.9), (0.85, 0.8, 0.7), boom_red, bevel_w=0.05)
# three-section spraying boom reaching up-left toward the face crown
shoulder = Vector((PX, PY, 3.25))
elbow = Vector((-0.5, 1.9, 5.7))
wrist = Vector((-1.7, 2.85, 6.65))
beam("BoomMain", tuple(shoulder), tuple(elbow), 0.44, 0.54, boom_red)
beam("BoomStick", tuple(elbow), tuple(wrist), 0.34, 0.4, boom_red)
# telescopic inner section
tele_end = wrist + (wrist - elbow).normalized() * 0.55
beam("BoomTele", tuple(wrist), tuple(tele_end), 0.24, 0.28, steel)
for name, p, r in (("ShoulderPin", shoulder, 0.32), ("ElbowPin", elbow, 0.27),
                   ("WristPin", wrist, 0.21)):
    C.cyl(name, tuple(p), r, 0.68, dark, rot=(0, 0, math.pi / 2), vertices=18)
    C.cyl(name + "Cap", tuple(p + Vector((0.36, 0, 0))), r * 0.55, 0.08, steel,
          rot=(0, 0, math.pi / 2), vertices=14)
# hydraulic cylinders
seg("LiftCylinder", (PX + 0.3, PY - 0.5, 2.1), (0.55, 1.85, 4.35), 0.13, dark,
    vertices=14)
seg("LiftRod", (0.55, 1.85, 4.35), (0.18, 2.05, 4.95), 0.07, steel, vertices=12)
seg("StickCylinder", (-0.15, 1.7, 6.15), (-1.35, 2.6, 6.95), 0.1, dark,
    vertices=12)
seg("StickRod", (-1.35, 2.6, 6.95), (-1.68, 2.82, 6.85), 0.055, steel, vertices=10)
# nozzle head + concrete delivery hose along the boom
nozzle = tele_end + Vector((-0.15, 0.35, 0.1))
seg("NozzleArm", tuple(tele_end), tuple(nozzle), 0.09, dark, vertices=10)
C.cyl("NozzleHead", tuple(nozzle), 0.13, 0.42, steel,
      rot=(math.pi / 2.6, 0, 0.35), vertices=14)
target = Vector((-2.4, 5.45, 7.35))
for off in (Vector((0.3, -0.1, -0.3)),):
    seg("DeliveryHose1", tuple(Vector((MX, MY - 1.2, 2.3))),
        tuple(shoulder + off), 0.11, dark, vertices=12)
    seg("DeliveryHose2", tuple(shoulder + off), tuple(elbow + off), 0.1, dark,
        vertices=12)
    seg("DeliveryHose3", tuple(elbow + off), tuple(nozzle + Vector((0.1, -0.15, -0.1))),
        0.09, dark, vertices=12)
# spray cone from nozzle to the fresh patch + droplets + impact dust
cone_dir = nozzle - target
cone_obj = C.cone("SprayCone", tuple((nozzle + target) / 2), 1.05,
                  cone_dir.length, spray_mat, vertices=24)
cone_obj.rotation_euler = cone_dir.to_track_quat('Z', 'Y').to_euler()
for i in range(46):
    t = random.random() ** 0.7
    p = nozzle + (target - nozzle) * t
    spread = 0.08 + 0.8 * t
    C.sphere("Droplet", (p.x + random.gauss(0, spread * 0.45),
                         p.y + random.gauss(0, spread * 0.3),
                         p.z + random.gauss(0, spread * 0.45)),
             random.uniform(0.045, 0.1), fresh, segments=8)
for i in range(5):
    d = C.sphere("ImpactDust", (target.x + random.uniform(-0.9, 0.9),
                                target.y - random.uniform(0.25, 0.7),
                                target.z + random.uniform(-0.8, 0.8)),
                 random.uniform(0.16, 0.3), dust_mat, segments=10)
    d.scale = (1.25, 0.7, 1.1)
# CCTV / thickness scanner watching the face (operator's eyes)
for cx, cy, cz in ((-4.6, -1.8, 3.2), (4.4, -0.6, 3.4)):
    seg("CamPole", (cx, cy, 0), (cx, cy, cz), 0.055, steel, vertices=8)
    C.box("CCTV", (cx, cy, cz + 0.12), (0.34, 0.2, 0.2), dark,
          rot=(-0.3, 0, 0.4 if cx < 0 else -0.4), bevel_w=0.03)
    C.cyl("CCTVLens", (cx + (0.1 if cx < 0 else -0.1), cy + 0.12, cz + 0.1),
          0.055, 0.08, screen, rot=(math.pi / 2.4, 0, 0), vertices=12)

# ---------------------------------------------------------------- operator (supported zone, radio remote)
OX, OY = 4.35, -3.7
for lx in (-0.16, 0.16):
    seg("OpLeg", (OX + lx, OY, 0.92), (OX + lx, OY + 0.04, 0.06), 0.09, navy,
        vertices=10)
    C.box("OpBoot", (OX + lx, OY + 0.1, 0.06), (0.16, 0.34, 0.12), dark)
C.box("OpTorso", (OX, OY, 1.32), (0.56, 0.34, 0.78), hivis, bevel_w=0.08)
C.box("OpVestStripe", (OX, OY - 0.18, 1.32), (0.57, 0.03, 0.12), steel)
C.sphere("OpHead", (OX, OY + 0.02, 1.94), 0.165, skin)
helmet = C.sphere("OpHelmet", (OX, OY, 2.04), 0.19, yellow_mat)
helmet.scale = (1.0, 1.0, 0.72)
C.cyl("HelmetBrim", (OX, OY, 1.99), 0.22, 0.035, yellow_mat, vertices=20)
# arms forward holding the remote pendant, thumbs on the joysticks
for sx in (-0.34, 0.34):
    seg("OpArm", (OX + sx, OY + 0.05, 1.58), (OX + sx * 0.72, OY + 0.42, 1.18),
        0.078, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.72, OY + 0.45, 1.16), 0.072, skin, segments=10)
C.box("RemotePendant", (OX, OY + 0.47, 1.17), (0.62, 0.16, 0.3), dark, bevel_w=0.03)
C.box("PendantScreen", (OX, OY + 0.42, 1.26), (0.3, 0.05, 0.16), screen)
for sx in (-0.2, 0.2):
    seg("PendantStick", (OX + sx, OY + 0.47, 1.32), (OX + sx, OY + 0.5, 1.45),
        0.022, dark, vertices=8)
    C.sphere("PendantKnob", (OX + sx, OY + 0.5, 1.46), 0.04, red_mat, segments=10)
C.cyl("PendantEStop", (OX + 0.27, OY + 0.4, 1.24), 0.045, 0.05, red_mat,
      rot=(math.pi / 2, 0, 0), vertices=12)
seg("PendantStrap", (OX - 0.25, OY + 0.4, 1.3), (OX - 0.12, OY + 0.1, 1.66),
    0.02, dark, vertices=6)
seg("PendantStrap2", (OX + 0.25, OY + 0.4, 1.3), (OX + 0.12, OY + 0.1, 1.66),
    0.02, dark, vertices=6)
# second worker watching from behind the barrier line, tablet in hand
WX, WY = -4.5, -3.9
for lx in (-0.16, 0.16):
    seg("WLeg", (WX + lx, WY, 0.92), (WX + lx, WY + 0.04, 0.06), 0.09, navy,
        vertices=10)
    C.box("WBoot", (WX + lx, WY + 0.1, 0.06), (0.16, 0.34, 0.12), dark)
C.box("WTorso", (WX, WY, 1.32), (0.56, 0.34, 0.78), hivis, bevel_w=0.08)
C.sphere("WHead", (WX, WY + 0.02, 1.94), 0.165, skin)
whelmet = C.sphere("WHelmet", (WX, WY, 2.04), 0.19, body_white)
whelmet.scale = (1.0, 1.0, 0.72)
C.cyl("WHelmetBrim", (WX, WY, 1.99), 0.22, 0.035, body_white, vertices=20)
for sx in (-0.34, 0.34):
    seg("WArm", (WX + sx, WY + 0.05, 1.58), (WX + sx * 0.6, WY + 0.4, 1.22),
        0.078, hivis, vertices=10)
C.box("Tablet", (WX, WY + 0.44, 1.28), (0.42, 0.04, 0.3), dark,
      rot=(-0.5, 0, 0), bevel_w=0.02)
C.box("TabletScreen", (WX, WY + 0.42, 1.29), (0.36, 0.045, 0.24), screen,
      rot=(-0.5, 0, 0))

# ---------------------------------------------------------------- lights/camera
C.point_light("TunnelLight", (0, -3.5, 6.4), color=(0.92, 0.94, 1.0),
              power=650, radius=0.7)
C.point_light("FaceLight", (-1.5, 0.5, 6.8), color=(1.0, 0.92, 0.78),
              power=520, radius=0.6)
C.point_light("MachineLight", (3.2, -2.6, 4.6), color=(0.9, 0.93, 1.0),
              power=300, radius=0.5)
C.point_light("OperatorLight", (4.4, -4.6, 3.2), color=(0.88, 0.92, 1.0),
              power=140, radius=0.35)
C.point_light("BeaconLight", (0.3, 1.1, 4.0), color=(1.0, 0.55, 0.1),
              power=110, radius=0.3)

C.set_camera((-1.2, -20.5, 7.2), (0.0, 0.8, 3.3), lens=34, fstop=6.0,
             focus_loc=(0.0, 1.0, 3.4))

C.finish("shotcrete", samples=96)
