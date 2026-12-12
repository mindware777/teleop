"""Firefighting scene: unmanned firefighting robot spraying a burning
factory building while the operator stands at a safe distance.
Run: blender -b --python firefighting.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import bpy

random.seed(12)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.32, rotation=40)

# ---------------------------------------------------------------- materials
ground_mat = C.tex_pbr("GroundConcrete", "concrete_floor_02", repeat=10.0,
                       tint=(0.32, 0.32, 0.35), rough_scale=0.55)
wall_mat = C.pbr("WallConcrete", (0.16, 0.145, 0.13), roughness=0.9, bump=0.4, noise_scale=3.0)
rust_mat = C.tex_pbr("RustMetal", "rusty_metal", repeat=2.0, metallic=0.4)
red = C.pbr("RobotRed", (0.62, 0.07, 0.04), metallic=0.25, roughness=0.38)
red_dark = C.pbr("RobotRedDark", (0.38, 0.05, 0.04), metallic=0.25, roughness=0.45)
dark_metal = C.pbr("DarkMetal", (0.09, 0.09, 0.10), metallic=0.6, roughness=0.5)
tire = C.pbr("Tire", (0.03, 0.03, 0.03), roughness=0.92)
hub = C.pbr("Hub", (0.45, 0.45, 0.47), metallic=0.8, roughness=0.35)
yellow = C.pbr("HoseYellow", (0.85, 0.62, 0.08), roughness=0.7)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.10), roughness=0.8)
navy = C.pbr("Navy", (0.05, 0.07, 0.14), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
helmet_mat = C.pbr("Helmet", (0.80, 0.65, 0.08), roughness=0.35)
window_fire = C.pbr("WindowFire", (0.55, 0.16, 0.02), emission=(1.0, 0.26, 0.02),
                    emission_strength=1.7)
window_dark = C.pbr("WindowDark", (0.04, 0.05, 0.07), metallic=0.4, roughness=0.25)
flame_mat = C.pbr("Flame", (0.85, 0.28, 0.02), emission=(1.0, 0.24, 0.015),
                  emission_strength=3.2)
flame_core = C.pbr("FlameCore", (0.95, 0.55, 0.08), emission=(1.0, 0.5, 0.06),
                   emission_strength=4.5)
screen = C.pbr("Screen", (0.1, 0.5, 0.7), emission=(0.15, 0.55, 0.8),
               emission_strength=2.5)
cone_mat = C.pbr("ConeOrange", (0.85, 0.32, 0.05), roughness=0.6)
white = C.pbr("White", (0.9, 0.9, 0.9), roughness=0.6)


def alpha_mat(name, color, alpha, emission=None, strength=0.0):
    mat = C.pbr(name, color, roughness=0.15,
                emission=emission, emission_strength=strength)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Alpha"].default_value = alpha
    try:
        mat.surface_render_method = 'BLENDED'
    except Exception:
        try:
            mat.blend_method = 'BLEND'
        except Exception:
            pass
    return mat


water_mat = alpha_mat("Water", (0.6, 0.8, 1.0), 0.55,
                      emission=(0.35, 0.55, 0.85), strength=0.9)
mist_mat = alpha_mat("Mist", (0.85, 0.9, 0.95), 0.07)
smoke_mat = alpha_mat("Smoke", (0.05, 0.05, 0.055), 0.32)

# ---------------------------------------------------------------- ground/building
C.plane("Ground", (0, 0, 0), 70, ground_mat)
# wet sheen strip in front of building
C.box("WetStrip", (0, 1.5, 0.01), (22, 9, 0.02),
      C.pbr("Wet", (0.07, 0.075, 0.085), roughness=0.38))

# factory building (front face at y=5)
C.box("Building", (0, 7.5, 4.0), (21, 5, 8), wall_mat, bevel_w=0.05)
C.box("RoofLip", (0, 7.5, 8.15), (21.6, 5.6, 0.35), rust_mat)
C.box("SideWing", (-12.5, 8.5, 2.6), (4.5, 7, 5.2), wall_mat, bevel_w=0.05)
# loading door, torn open and glowing
C.box("DoorGlow", (-3.2, 4.96, 1.9), (3.6, 0.1, 3.8), window_fire)
C.box("DoorPanelL", (-5.6, 4.7, 1.9), (1.2, 0.08, 3.8), rust_mat, rot=(0, 0, 0.5))
C.box("DoorPanelR", (-0.9, 4.75, 1.7), (1.1, 0.08, 3.4), rust_mat, rot=(0.15, 0, -0.35))
# windows: upper row, several burning
for i, x in enumerate(range(-9, 10, 3)):
    mat = window_fire if i in (1, 2, 4, 5) else window_dark
    C.box("Win%d" % i, (x, 4.97, 5.9), (2.0, 0.08, 1.7), mat)
    C.box("WinFrame%d" % i, (x, 5.0, 5.9), (2.15, 0.05, 1.85), dark_metal)
for i, x in enumerate((2.5, 5.5, 8.5)):
    mat = window_fire if i == 1 else window_dark
    C.box("WinLow%d" % i, (x, 4.97, 2.6), (2.0, 0.08, 1.7), mat)

# flames: layered cones at door and burning windows
def flames(cx, cy, cz, scale=1.0, n=7):
    for i in range(n):
        x = cx + random.uniform(-1.1, 1.1) * scale
        h = random.uniform(1.2, 2.6) * scale
        r = random.uniform(0.28, 0.55) * scale
        C.cone("Flame", (x, cy + random.uniform(-0.15, 0.15), cz + h / 2),
               r, h, flame_mat, rot=(random.uniform(-0.12, 0.12),
                                     random.uniform(-0.12, 0.12), 0), vertices=10)
        C.cone("FlameCore", (x, cy, cz + h * 0.32), r * 0.55, h * 0.65,
               flame_core, vertices=10)


flames(-3.2, 4.75, 0.1, scale=1.25, n=10)
flames(-6.0, 4.8, 5.1, scale=0.8, n=6)
flames(3.0, 4.8, 5.1, scale=0.9, n=7)
flames(5.5, 4.8, 1.8, scale=0.7, n=5)

# smoke plumes above roof
for i in range(14):
    t = i / 13.0
    C.sphere("Smoke", (-3 + t * 5.5 + random.uniform(-0.8, 0.8),
                       6.5 + random.uniform(-0.7, 0.7),
                       8.6 + t * 5.5),
             1.1 + t * 2.2, smoke_mat, segments=14)

# debris, barrels, cones
for i in range(16):
    C.box("Debris", (random.uniform(-9, 9), random.uniform(2.8, 4.4),
                     random.uniform(0.06, 0.2)),
          (random.uniform(0.3, 1.1), random.uniform(0.2, 0.6),
           random.uniform(0.1, 0.4)),
          rust_mat if i % 2 else wall_mat,
          rot=(0, 0, random.uniform(0, 3.14)))
for i, (x, y) in enumerate(((-8.5, 3.2), (-7.8, 2.6), (8.8, 3.4))):
    C.cyl("Barrel", (x, y, 0.45), 0.3, 0.9, rust_mat if i else red_dark)
for x, y in ((-6.5, -3.5), (6.8, -3.0), (7.6, 0.5)):
    C.cone("Cone", (x, y, 0.35), 0.22, 0.7, cone_mat, vertices=14)
    C.cyl("ConeBand", (x, y, 0.38), 0.155, 0.14, white, vertices=14)

# ---------------------------------------------------------------- robot (6x6)
RX, RY = 0.6, -0.6  # robot center, facing +y (toward building)
for sx in (-0.88, 0.88):
    for dy in (-0.95, 0.0, 0.95):
        C.cyl("Wheel", (RX + sx, RY + dy, 0.44), 0.44, 0.32, tire,
              rot=(0, math.pi / 2, 0), vertices=24)
        C.cyl("Hub", (RX + sx * 1.04, RY + dy, 0.44), 0.2, 0.34, hub,
              rot=(0, math.pi / 2, 0), vertices=16)
C.box("Chassis", (RX, RY, 0.78), (1.55, 2.7, 0.55), red, bevel_w=0.09)
C.box("Deck", (RX, RY - 0.25, 1.18), (1.35, 1.9, 0.28), red_dark, bevel_w=0.06)
C.box("NosePlate", (RX, RY + 1.38, 0.72), (1.5, 0.1, 0.6), dark_metal,
      rot=(0.35, 0, 0))
# sensor mast + camera head
C.cyl("Mast", (RX - 0.45, RY - 0.95, 1.75), 0.05, 0.95, dark_metal)
C.box("CamHead", (RX - 0.45, RY - 0.88, 2.28), (0.34, 0.3, 0.22), dark_metal,
      bevel_w=0.04)
C.cyl("CamLens", (RX - 0.45, RY - 0.71, 2.28), 0.07, 0.06, screen,
      rot=(math.pi / 2, 0, 0))
# antenna + beacon
C.cyl("Antenna", (RX + 0.55, RY - 1.05, 1.95), 0.02, 1.3, dark_metal)
C.sphere("Beacon", (RX + 0.5, RY - 0.6, 1.42), 0.09,
         C.pbr("BeaconMat", (1, 0.55, 0.05), emission=(1, 0.5, 0.05),
               emission_strength=5.0))
# water cannon on front deck, angled up toward the fire
C.cyl("CannonBase", (RX + 0.25, RY + 0.75, 1.32), 0.22, 0.3, dark_metal)
cannon_tip = (RX + 0.25, RY + 1.55, 1.95)
C.cyl("Cannon", (RX + 0.25, RY + 1.12, 1.62), 0.11, 1.15, hub,
      rot=(math.radians(52), 0, 0))
C.cone("Nozzle", cannon_tip, 0.14, 0.3, dark_metal,
       rot=(math.radians(128), 0, 0), vertices=16)
# hose reel at rear
C.cyl("Reel", (RX, RY - 1.32, 0.95), 0.42, 0.7, yellow, rot=(0, math.pi / 2, 0),
      vertices=24)
C.cyl("ReelSide", (RX - 0.38, RY - 1.32, 0.95), 0.5, 0.06, dark_metal,
      rot=(0, math.pi / 2, 0), vertices=24)
C.cyl("ReelSide", (RX + 0.38, RY - 1.32, 0.95), 0.5, 0.06, dark_metal,
      rot=(0, math.pi / 2, 0), vertices=24)
# self-spray mist shell (water curtain keeping the robot cool)
mist = C.sphere("MistShell", (RX, RY, 0.95), 1.75, mist_mat, segments=20)
mist.scale = (1.0, 1.25, 0.72)

# water stream: parabolic arc of droplets from nozzle to burning door
start = Vector3 = cannon_tip
end = (-2.6, 4.8, 2.6)
for i in range(46):
    t = i / 45.0
    x = start[0] + (end[0] - start[0]) * t
    y = start[1] + (end[1] - start[1]) * t
    z = start[2] + (end[2] - start[2]) * t + 2.1 * 4 * t * (1 - t) * 0.55
    r = 0.07 + 0.17 * t
    C.sphere("WaterDrop", (x + random.uniform(-0.05, 0.05) * t, y,
                           z + random.uniform(-0.05, 0.05) * t),
             r, water_mat, segments=10)
# splash at impact
for i in range(10):
    C.sphere("Splash", (end[0] + random.uniform(-0.7, 0.7), 4.7,
                        end[2] + random.uniform(-0.9, 0.7)),
             random.uniform(0.12, 0.3), mist_mat, segments=10)

# hose trailing from robot rear to the foreground right (supply line)
hose_pts = [(RX, RY - 1.6, 0.35), (1.6, -3.4, 0.12), (3.4, -4.6, 0.12),
            (5.8, -5.2, 0.12), (8.6, -5.0, 0.12), (11.5, -4.2, 0.12)]
for a, b in zip(hose_pts, hose_pts[1:]):
    mid = tuple((a[i] + b[i]) / 2 for i in range(3))
    length = math.dist(a, b)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    C.cyl("Hose", mid, 0.11, length, yellow,
          rot=(0, math.pi / 2, ang), vertices=12)

# ---------------------------------------------------------------- people
def firefighter(x, y, facing=0.0, controller=False):
    g = []
    for sx in (-0.14, 0.14):
        g.append(C.cyl("Leg", (x + sx, y, 0.45), 0.11, 0.9, navy, vertices=12))
        g.append(C.box("Boot", (x + sx, y + 0.06, 0.06), (0.16, 0.32, 0.12),
                       dark_metal))
    g.append(C.box("Torso", (x, y, 1.28), (0.52, 0.3, 0.72), hivis, bevel_w=0.07))
    g.append(C.box("Stripe", (x, y, 1.12), (0.54, 0.32, 0.09), white))
    g.append(C.sphere("Head", (x, y, 1.86), 0.16, skin))
    helm = C.sphere("Helmet", (x, y, 1.95), 0.2, helmet_mat)
    helm.scale = (1.0, 1.05, 0.75)
    C.cyl("HelmetBrim", (x, y, 1.9), 0.27, 0.04, helmet_mat, vertices=20)
    if controller:
        for sx in (-0.33, 0.33):
            C.cyl("Arm", (x + sx, y + 0.18, 1.28), 0.09, 0.62, hivis,
                  rot=(math.radians(55), 0, math.radians(12 if sx < 0 else -12)),
                  vertices=12)
        C.box("Controller", (x, y + 0.42, 1.18), (0.52, 0.1, 0.34), dark_metal,
              rot=(math.radians(-25), 0, 0), bevel_w=0.03)
        C.box("CtrlScreen", (x, y + 0.45, 1.24), (0.42, 0.04, 0.24), screen,
              rot=(math.radians(-25), 0, 0))
        C.cyl("CtrlAntenna", (x + 0.22, y + 0.4, 1.5), 0.015, 0.4, dark_metal)
    else:
        for sx in (-0.36, 0.36):
            C.cyl("Arm", (x + sx, y, 1.22), 0.09, 0.68, hivis,
                  rot=(0, 0, math.radians(8 if sx < 0 else -8)), vertices=12)


# operator well back from the fire, second firefighter by the hose
firefighter(4.6, -5.6, controller=True)
firefighter(6.3, -4.4)

# ---------------------------------------------------------------- lights/camera
C.sun_light("DuskSun", (math.radians(72), 0, math.radians(130)), energy=0.7,
            color=(0.75, 0.82, 1.0), angle=8)
C.point_light("FireGlowDoor", (-3.2, 3.6, 2.2), color=(1.0, 0.42, 0.1),
              power=1100, radius=1.2)
C.point_light("FireGlowWin", (3.0, 3.8, 5.6), color=(1.0, 0.45, 0.12),
              power=650, radius=1.0)
C.point_light("RobotLight", (RX, RY + 1.8, 1.6), color=(0.85, 0.92, 1.0),
              power=260, radius=0.3)
C.point_light("OperatorFill", (4.6, -7.5, 3.0), color=(0.8, 0.88, 1.0),
              power=180, radius=0.6)

C.set_camera((12.5, -17.5, 7.0), (-0.8, 1.4, 2.0), lens=40, fstop=5.6,
             focus_loc=(RX, RY, 1.0))

C.finish("firefighting", samples=96)
