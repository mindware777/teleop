"""Nuclear scene: ARMstrong-style dual-arm manipulator on a tracked mobile base
in a radiation hall, operated from a warm glass-walled control booth where a
seated operator watches monitor screens and works a joystick console.
Run: blender -b --python nuclear.py [-- --anim]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

random.seed(53)

scene = C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.5, rotation=90.0)

# ---------------------------------------------------------------- materials
concrete = C.tex_pbr("ColumnConcrete", "concrete_floor_02", repeat=2,
                     tint=(0.7, 0.7, 0.72), normal_strength=0.6)
concrete_floor = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=8,
                           tint=(0.92, 0.94, 1.0), normal_strength=0.7)
wall_mat = C.tex_pbr("WallConcrete", "concrete_floor_02", repeat=4,
                     tint=(0.6, 0.62, 0.66), normal_strength=0.6)
pipe_mat = C.tex_pbr("Pipe", "metal_plate", repeat=3, metallic=0.8,
                     tint=(0.85, 0.85, 0.85), normal_strength=0.6)
pipe_yellow = C.pbr("PipeYellow", (0.72, 0.55, 0.08), metallic=0.5,
                    roughness=0.5, noise=0.2, noise_scale=6.0)
arm_blue = C.tex_pbr("ArmBlue", "blue_metal_plate", repeat=2, metallic=0.45,
                     normal_strength=0.6)
arm_dark = C.pbr("ArmDark", (0.14, 0.16, 0.19), metallic=0.7, roughness=0.4)
track_mat = C.pbr("Track", (0.12, 0.12, 0.13), metallic=0.4, roughness=0.85,
                  noise=0.3, noise_scale=8.0)
steel = C.tex_pbr("Steel", "metal_plate", repeat=2, metallic=0.85,
                  normal_strength=0.6)
hazard_yellow = C.pbr("HazardYellow", (0.78, 0.6, 0.05), metallic=0.15,
                      roughness=0.55)
hazard_black = C.pbr("HazardBlack", (0.05, 0.05, 0.05), metallic=0.1,
                     roughness=0.7)
sign_yellow = C.pbr("SignYellow", (0.85, 0.68, 0.05), metallic=0.1,
                    roughness=0.5)
sign_black = C.pbr("SignBlack", (0.03, 0.03, 0.03), metallic=0.1,
                   roughness=0.6)
glass_mat = C.pbr("Glass", (0.9, 0.95, 1.0), metallic=0.0, roughness=0.05)
glass_mat.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.95
glass_mat.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.45
booth_frame = C.pbr("BoothFrame", (0.25, 0.28, 0.32), metallic=0.7,
                    roughness=0.4)
desk_mat = C.pbr("Desk", (0.2, 0.2, 0.22), metallic=0.3, roughness=0.5)
screen_mat = C.pbr("Screen", (0.04, 0.08, 0.14), metallic=0.2, roughness=0.3,
                   emission=(0.1, 0.35, 0.7), emission_strength=1.6)
screen2_mat = C.pbr("Screen2", (0.04, 0.1, 0.06), metallic=0.2, roughness=0.3,
                    emission=(0.1, 0.6, 0.25), emission_strength=1.4)
screen3_mat = C.pbr("Screen3", (0.1, 0.07, 0.03), metallic=0.2, roughness=0.3,
                    emission=(0.9, 0.45, 0.1), emission_strength=1.2)
skin = C.pbr("Skin", (0.72, 0.55, 0.42), metallic=0.0, roughness=0.6)
shirt = C.pbr("Shirt", (0.12, 0.18, 0.32), metallic=0.0, roughness=0.8)
pants = C.pbr("Pants", (0.16, 0.16, 0.18), metallic=0.0, roughness=0.85)
hair = C.pbr("Hair", (0.08, 0.06, 0.05), metallic=0.0, roughness=0.9)
chair_mat = C.pbr("Chair", (0.1, 0.1, 0.12), metallic=0.3, roughness=0.6)
sample_mat = C.pbr("Sample", (0.6, 0.62, 0.65), metallic=0.9, roughness=0.25,
                   emission=(1.0, 0.5, 0.1), emission_strength=0.5)
lamp_mat = C.pbr("LampCool", (0.9, 0.95, 1.0), metallic=0.0, roughness=0.4,
                 emission=(0.85, 0.92, 1.0), emission_strength=4.0)
lamp_warm = C.pbr("LampWarm", (1.0, 0.85, 0.6), metallic=0.0, roughness=0.4,
                  emission=(1.0, 0.75, 0.4), emission_strength=3.0)

# ---------------------------------------------------------------- hall shell
C.plane("Floor", (0, 0, 0), 36, concrete_floor)
C.box("BackWall", (0, -9, 3.5), (30, 0.4, 7), wall_mat)
C.box("LeftWall", (-11, 0, 3.5), (0.4, 18, 7), wall_mat)
C.box("RightWall", (11, 0, 3.5), (0.4, 18, 7), wall_mat)
C.box("Ceiling", (0, 0, 7.0), (30, 18, 0.3), wall_mat)
# columns
for x in (-8, -4, 0, 4, 8):
    C.box("Column", (x, -8.6, 3.2), (0.7, 0.7, 6.4), concrete)
# overhead crane beam (yellow)
C.box("CraneBeam", (0, -2, 6.4), (20, 0.5, 0.7), pipe_yellow, bevel_w=0.03)
C.box("CraneHoist", (-3.5, -2, 5.9), (0.9, 0.7, 0.6), hazard_black, bevel_w=0.03)
# wall pipes
for z, r, mat in ((5.4, 0.28, pipe_mat), (4.9, 0.2, pipe_yellow), (4.5, 0.14, pipe_mat)):
    C.cyl("WallPipe", (0, -8.5, z), r, 28, mat, rot=(0, math.pi / 2, 0))
# big sealed door on the back wall
C.box("Door", (6.5, -8.7, 2.0), (3.4, 0.25, 4.0), steel, bevel_w=0.04)
C.box("DoorStripe", (6.5, -8.55, 1.1), (3.4, 0.06, 0.5), hazard_yellow)

# ---------------------------------------------------------------- radiation zone marking on the floor
# yellow ring around the robot work zone
C.torus("ZoneRing", (-2.5, -0.5, 0.03), 3.4, 0.12, hazard_yellow, rot=(0, 0, 0))
# hazard stripes along the front edge of the zone
for i in range(7):
    mat = hazard_yellow if i % 2 == 0 else hazard_black
    C.box("Stripe%02d" % i, (-5.6 + i * 1.05, 2.6, 0.03), (0.95, 0.35, 0.05), mat)

# radiation trefoil sign on the back wall (yellow panel, black blades)
C.box("RadSign", (-6.0, -8.7, 3.4), (1.5, 0.1, 1.5), sign_yellow, bevel_w=0.03)
C.cyl("TrefoilCenter", (-6.0, -8.62, 3.4), 0.13, 0.08, sign_black,
      rot=(math.pi / 2, 0, 0))
for ang in (90, 210, 330):
    a = math.radians(ang)
    C.cyl("TrefoilBlade", (-6.0 + 0.3 * math.cos(a), -8.62, 3.4 + 0.3 * math.sin(a)),
          0.26, 0.08, sign_black, rot=(math.pi / 2, 0, 0))
C.box("RadSign2", (0.5, -8.7, 3.4), (1.5, 0.1, 1.5), sign_yellow, bevel_w=0.03)
C.cyl("Trefoil2Center", (0.5, -8.62, 3.4), 0.13, 0.08, sign_black,
      rot=(math.pi / 2, 0, 0))
for ang in (90, 210, 330):
    a = math.radians(ang)
    C.cyl("Trefoil2Blade", (0.5 + 0.3 * math.cos(a), -8.62, 3.4 + 0.3 * math.sin(a)),
          0.26, 0.08, sign_black, rot=(math.pi / 2, 0, 0))

# ---------------------------------------------------------------- ARMstrong-style robot (tracked base, dual arms)
rx, ry = -2.5, -0.5
# tracked base
C.box("BaseBody", (rx, ry, 0.55), (2.0, 1.3, 0.55), arm_dark, bevel_w=0.06)
for wy in (0.72, -0.72):
    C.box("Track", (rx, ry + wy, 0.32), (2.1, 0.35, 0.55), track_mat, bevel_w=0.05)
    for wx in (-0.8, 0.0, 0.8):
        C.cyl("TrackWheel", (rx + wx, ry + wy, 0.32), 0.2, 0.38, steel,
              rot=(math.pi / 2, 0, 0))
# torso column
C.box("Torso", (rx, ry, 1.35), (0.7, 0.7, 1.2), arm_blue, bevel_w=0.05)
C.box("TorsoPanel", (rx, ry + 0.38, 1.35), (0.5, 0.06, 0.8), arm_dark)
# sensor head with camera
C.box("Head", (rx, ry, 2.15), (0.5, 0.4, 0.35), arm_dark, bevel_w=0.03)
C.cyl("HeadLens", (rx + 0.28, ry, 2.15), 0.09, 0.1, C.pbr(
    "Lens", (0.02, 0.03, 0.05), metallic=0.4, roughness=0.15),
    rot=(0, math.pi / 2, 0))
# right arm (extended, holding a sample cylinder)
C.cyl("ShoulderR", (rx + 0.35, ry + 0.3, 1.85), 0.22, 0.35, arm_dark,
      rot=(math.pi / 2, 0, 0))
C.box("UpperArmR", (rx + 0.75, ry + 0.35, 2.25), (0.3, 0.3, 1.0), arm_blue,
      rot=(0.35, 0, -0.5), bevel_w=0.04)
C.cyl("ElbowR", (rx + 1.15, ry + 0.3, 2.6), 0.18, 0.32, arm_dark,
      rot=(math.pi / 2, 0, 0))
C.box("ForearmR", (rx + 1.5, ry + 0.15, 2.85), (0.24, 0.24, 0.9), arm_blue,
      rot=(-0.3, 0, -0.7), bevel_w=0.04)
C.box("GripperR", (rx + 1.85, ry - 0.05, 3.05), (0.28, 0.28, 0.25), arm_dark,
      bevel_w=0.03)
C.box("FingerR1", (rx + 2.0, ry + 0.08, 3.15), (0.08, 0.06, 0.3), steel)
C.box("FingerR2", (rx + 2.0, ry - 0.18, 3.15), (0.08, 0.06, 0.3), steel)
# small sample cylinder held in the gripper
C.cyl("Sample", (rx + 2.0, ry - 0.05, 3.2), 0.09, 0.35, sample_mat,
      rot=(0.3, 0, 0))
# left arm (folded at rest)
C.cyl("ShoulderL", (rx - 0.35, ry - 0.3, 1.85), 0.22, 0.35, arm_dark,
      rot=(math.pi / 2, 0, 0))
C.box("UpperArmL", (rx - 0.7, ry - 0.45, 1.5), (0.3, 0.3, 0.9), arm_blue,
      rot=(0.5, 0, 0.5), bevel_w=0.04)
C.cyl("ElbowL", (rx - 0.95, ry - 0.6, 1.1), 0.18, 0.32, arm_dark,
      rot=(math.pi / 2, 0, 0))
C.box("ForearmL", (rx - 0.9, ry - 0.55, 0.85), (0.24, 0.24, 0.7), arm_blue,
      rot=(-0.4, 0, 0.3), bevel_w=0.04)

# scattered debris / sample canisters near the robot
for i, (x, y) in enumerate([(-4.6, 1.6), (-4.9, 1.1), (-0.6, -2.6), (-0.2, -2.9)]):
    C.cyl("Canister%02d" % i, (x, y, 0.18), 0.12, 0.36, steel if i % 2 else arm_dark)

# ---------------------------------------------------------------- control booth (glass-walled, right foreground)
bx, by = 5.2, 4.2
# floor platform
C.box("BoothFloor", (bx, by, 0.06), (4.6, 3.6, 0.12), desk_mat)
# glass walls: front (facing the hall, y = by-1.8) and left side (x = bx-2.3)
C.box("GlassFront", (bx, by - 1.8, 1.5), (4.6, 0.06, 3.0), glass_mat)
C.box("GlassLeft", (bx - 2.3, by, 1.5), (0.06, 3.6, 3.0), glass_mat)
C.box("GlassRight", (bx + 2.3, by, 1.5), (0.06, 3.6, 3.0), glass_mat)
# frames
for fx in (bx - 2.3, bx, bx + 2.3):
    C.box("FrameV", (fx, by - 1.8, 1.5), (0.12, 0.12, 3.0), booth_frame)
C.box("FrameTop", (bx, by - 1.8, 3.0), (4.7, 0.14, 0.14), booth_frame)
C.box("FrameTopL", (bx - 2.3, by, 3.0), (0.14, 3.7, 0.14), booth_frame)
# desk
C.box("Desk", (bx + 0.3, by - 0.9, 0.78), (2.6, 0.9, 0.1), desk_mat, bevel_w=0.02)
for dx in (bx - 0.8, bx + 1.4):
    C.box("DeskLeg", (dx, by - 0.9, 0.38), (0.08, 0.8, 0.76), desk_mat)
# monitor screens on the desk (angled toward the operator)
C.box("Monitor1", (bx - 0.3, by - 1.15, 1.35), (0.95, 0.06, 0.6), desk_mat,
      rot=(0.35, 0, 0), bevel_w=0.02)
C.box("Screen1", (bx - 0.3, by - 1.18, 1.35), (0.85, 0.03, 0.5), screen_mat,
      rot=(0.35, 0, 0))
C.box("Monitor2", (bx + 0.7, by - 1.15, 1.35), (0.95, 0.06, 0.6), desk_mat,
      rot=(0.35, 0, -0.15), bevel_w=0.02)
C.box("Screen2", (bx + 0.7, by - 1.18, 1.35), (0.85, 0.03, 0.5), screen2_mat,
      rot=(0.35, 0, -0.15))
# small status screen on the side wall
C.box("Monitor3", (bx + 2.24, by + 0.6, 1.9), (0.06, 0.9, 0.6), desk_mat,
      rot=(0, 0, 0))
C.box("Screen3", (bx + 2.2, by + 0.6, 1.9), (0.03, 0.8, 0.5), screen3_mat)
# joystick console on the desk
C.box("Console", (bx + 0.3, by - 0.75, 0.88), (0.7, 0.35, 0.08), arm_dark,
      bevel_w=0.02)
C.cyl("Joystick", (bx + 0.15, by - 0.75, 1.0), 0.03, 0.22, steel,
      rot=(0.25, 0, 0))
C.sphere("JoyKnob", (bx + 0.12, by - 0.78, 1.12), 0.05, hazard_black, segments=12)
for i, col in enumerate((hazard_yellow, screen2_mat, screen_mat)):
    C.cyl("ConsoleBtn%02d" % i, (bx + 0.5 + i * 0.14, by - 0.75, 0.93), 0.035,
          0.04, col)
# big red emergency stop button
C.cyl("EStop", (bx - 0.15, by - 0.75, 0.93), 0.06, 0.06,
      C.pbr("RedBtn", (0.7, 0.05, 0.03), metallic=0.2, roughness=0.4,
            emission=(0.5, 0.02, 0.01), emission_strength=0.5))

# ---------------------------------------------------------------- operator (seated, facing the hall / monitors)
ox, oy = bx + 0.3, by + 0.35
# chair
C.cyl("ChairPost", (ox, oy, 0.3), 0.05, 0.55, steel)
C.box("ChairSeat", (ox, oy, 0.62), (0.55, 0.5, 0.1), chair_mat, bevel_w=0.03)
C.box("ChairBack", (ox, oy + 0.28, 1.05), (0.55, 0.1, 0.85), chair_mat,
      rot=(0.12, 0, 0), bevel_w=0.03)
# torso leaning slightly forward toward the screens
C.box("Torso", (ox, oy - 0.05, 1.15), (0.5, 0.32, 0.65), shirt,
      rot=(0.18, 0, 0), bevel_w=0.05)
# head
C.sphere("Head", (ox, oy - 0.14, 1.68), 0.16, skin, segments=20)
C.sphere("Hair", (ox, oy - 0.12, 1.72), 0.165, hair, segments=16)
# arms reaching to the joystick console
C.cyl("ArmR", (ox + 0.28, oy - 0.28, 1.25), 0.07, 0.55, shirt,
      rot=(0.9, 0, -0.25))
C.cyl("ArmL", (ox - 0.28, oy - 0.28, 1.25), 0.07, 0.55, shirt,
      rot=(0.9, 0, 0.25))
C.sphere("HandR", (ox + 0.18, oy - 0.62, 1.02), 0.06, skin, segments=12)
C.sphere("HandL", (ox - 0.18, oy - 0.62, 1.02), 0.06, skin, segments=12)
# legs: thighs forward, shins down
C.box("ThighR", (ox + 0.14, oy - 0.3, 0.68), (0.16, 0.5, 0.16), pants,
      rot=(1.35, 0, 0), bevel_w=0.03)
C.box("ThighL", (ox - 0.14, oy - 0.3, 0.68), (0.16, 0.5, 0.16), pants,
      rot=(1.35, 0, 0), bevel_w=0.03)
C.box("ShinR", (ox + 0.14, oy - 0.55, 0.32), (0.14, 0.14, 0.55), pants,
      bevel_w=0.03)
C.box("ShinL", (ox - 0.14, oy - 0.55, 0.32), (0.14, 0.14, 0.55), pants,
      bevel_w=0.03)

# ---------------------------------------------------------------- lighting (cool hall, warm booth)
C.area_light("HallKey", (-2.0, 2.0, 6.2), rot=(0.4, 0.2, 0.0), size=6.0,
             power=900.0, color=(0.82, 0.88, 1.0))
C.area_light("HallFill", (4.0, -5.0, 5.5), rot=(0.5, -0.4, 0.0), size=5.0,
             power=450.0, color=(0.75, 0.85, 1.0))
for i, x in enumerate((-6.0, 0.0, 6.0)):
    C.box("CeilLamp%02d" % i, (x, -2, 6.8), (1.6, 0.7, 0.1), lamp_mat)
C.point_light("BoothWarm", (bx, by, 2.6), color=(1.0, 0.72, 0.4),
              power=380.0, radius=0.4)
C.point_light("RobotRim", (-4.5, 2.5, 3.5), color=(0.6, 0.75, 1.0),
              power=180.0)

# ---------------------------------------------------------------- camera
# Wide 3/4 view: control booth right-foreground, robot hall center-left.
# Pulled back and widened vs v1 so the operator, desk and glowing screens
# inside the booth are actually visible in frame.
C.set_camera(loc=(7.6, -6.4, 3.6), target=(0.2, 1.4, 1.4), lens=32.0,
             fstop=4.0, focus_loc=(-2.5, -0.5, 1.8))

C.finish("nuclear", samples=96)
