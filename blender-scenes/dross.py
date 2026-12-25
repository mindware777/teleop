"""Continuous galvanizing line zinc-pot dross skimming scene: a fixed
6-axis robot arm beside a 460C molten-zinc pot rakes oxide dross off
the bath surface while the steel strip rises through air knives.
A vision gantry watches the bath; the operator supervises from a
console behind the safety fence and intervenes remotely on
exceptions. Nobody stands at the pot edge with a hand skimmer.
Run: blender -b --python dross.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(25)
C.new_scene()
C.set_hdri("industrial_workshop_foundry_1k.exr", strength=0.27, rotation=25)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.43), rough_scale=0.7)
wall_mat = C.pbr("WallPanel", (0.15, 0.18, 0.22), metallic=0.25, roughness=0.7)
wall_dark = C.pbr("WallDark", (0.20, 0.23, 0.27), metallic=0.25, roughness=0.75)
steel = C.pbr("Steel", (0.58, 0.61, 0.64), metallic=0.45, roughness=0.4)
steel_dark = C.pbr("SteelDark", (0.27, 0.29, 0.32), metallic=0.4, roughness=0.55)
pot_mat = C.pbr("PotShell", (0.19, 0.13, 0.09), metallic=0.3, roughness=0.65,
                bump=0.25, noise_scale=7.0)
pot_band = C.pbr("PotBand", (0.24, 0.20, 0.17), metallic=0.35, roughness=0.6)
zinc_mat = C.pbr("MoltenZinc", (0.62, 0.34, 0.15), metallic=0.55, roughness=0.25,
                 emission=(1.0, 0.36, 0.05), emission_strength=1.35)
zinc_hot = C.pbr("ZincGlow", (0.95, 0.55, 0.16), metallic=0.3, roughness=0.35,
                 emission=(1.0, 0.38, 0.05), emission_strength=1.6)
dross_mat = C.pbr("DrossCrust", (0.32, 0.30, 0.28), roughness=1.0, bump=0.6,
                  noise_scale=16.0)
dross_light = C.pbr("DrossLight", (0.52, 0.50, 0.46), roughness=0.95, bump=0.5,
                    noise_scale=14.0)
strip_mat = C.pbr("GalvStrip", (0.72, 0.76, 0.80), metallic=0.75, roughness=0.28)
robot_mat = C.pbr("RobotBlue", (0.015, 0.14, 0.40), metallic=0.3, roughness=0.42)
robot_accent = C.pbr("RobotAccent", (0.72, 0.26, 0.015), metallic=0.25,
                     roughness=0.45)
tool_mat = C.pbr("ToolSteel", (0.68, 0.70, 0.72), metallic=0.55, roughness=0.35)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.5, roughness=0.55)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
white_mat = C.pbr("ConsoleWhite", (0.82, 0.84, 0.86), metallic=0.15, roughness=0.5)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
hivis = C.pbr("HiVis", (0.85, 0.75, 0.08), roughness=0.8)
screen = C.pbr("Screen", (0.08, 0.40, 0.62), emission=(0.12, 0.45, 0.8),
               emission_strength=2.2)
screen2 = C.pbr("ScreenAmber", (0.55, 0.32, 0.06), emission=(0.95, 0.5, 0.1),
                emission_strength=1.9)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
lamp_mat = C.pbr("LampPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                 emission_strength=2.0)
pipe_mat = C.pbr("PipeInsul", (0.32, 0.35, 0.38), metallic=0.3, roughness=0.5)
coil_mat = C.pbr("CoilSteel", (0.62, 0.66, 0.70), metallic=0.6, roughness=0.38)
fume_mat = C.pbr("ZincFume", (0.62, 0.60, 0.58), roughness=1.0)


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


# ---------------------------------------------------------------- hall
C.box("Ground", (0, 1.5, -0.08), (34.0, 22.0, 0.16), floor_mat)
C.box("BackWall", (0, 6.2, 4.6), (30.0, 0.3, 9.2), wall_mat)
for i in range(13):
    C.box("WallRib", (-13.2 + i * 2.2, 6.0, 4.6), (0.18, 0.18, 9.2), wall_dark)
for i in range(6):
    C.box("WallWindow", (-10.5 + i * 4.2, 6.02, 7.6), (3.2, 0.06, 1.5), screen)
for cx in (-9.5, -3.2, 3.2, 9.5):
    C.box("Column", (cx, 5.55, 4.4), (0.42, 0.42, 8.8), steel_dark)
beam("RoofBeam", (-11, 5.4, 8.9), (11, 5.4, 8.9), 0.3, 0.42, steel_dark)
for i in range(9):
    C.box("RoofLamp", (-9.6 + i * 2.4, 2.8, 8.55), (1.35, 0.32, 0.1), lamp_mat)
# hazard stripes around the pot cell
for i in range(18):
    C.box("FloorStripe", (-6.4 + i * 0.75, -2.75, 0.03), (0.42, 0.3, 0.04),
          yellow_mat if i % 2 == 0 else dark)

# ---------------------------------------------------------------- zinc pot
PX, PY = -0.9, 1.0                    # pot centre
PW, PD, PH = 6.6, 3.3, 1.85           # width / depth / wall height
C.box("PotPlinth", (PX, PY, 0.22), (PW + 0.7, PD + 0.7, 0.44), steel_dark,
      bevel_w=0.04)
C.box("PotShell", (PX, PY, 0.44 + PH / 2), (PW, PD, PH), pot_mat, bevel_w=0.05)
for bz in (0.95, 1.65):
    C.box("PotBand", (PX, PY, bz), (PW + 0.14, PD + 0.14, 0.2), pot_band)
# rim frame + molten surface just below the rim
TOP = 0.44 + PH                       # 2.29
C.box("PotRimF", (PX, PY - PD / 2 + 0.09, TOP + 0.04), (PW + 0.25, 0.2, 0.14),
      steel_dark)
C.box("PotRimB", (PX, PY + PD / 2 - 0.09, TOP + 0.04), (PW + 0.25, 0.2, 0.14),
      steel_dark)
C.box("PotRimL", (PX - PW / 2 + 0.09, PY, TOP + 0.04), (0.2, PD + 0.25, 0.14),
      steel_dark)
C.box("PotRimR", (PX + PW / 2 - 0.09, PY, TOP + 0.04), (0.2, PD + 0.25, 0.14),
      steel_dark)
SURF = TOP - 0.1
C.box("ZincSurface", (PX, PY, SURF - 0.05), (PW - 0.25, PD - 0.25, 0.1), zinc_mat)
# glowing meniscus where the strip leaves the bath
C.box("StripGlow", (PX, PY + 0.55, SURF + 0.015), (2.5, 0.34, 0.03), zinc_hot)
# dross crust islands drifting on the surface (denser near the front rake)
for i in range(95):
    dx = PX + random.uniform(-PW / 2 + 0.45, PW / 2 - 0.45)
    dy = PY + random.uniform(-PD / 2 + 0.35, PD / 2 - 0.35)
    if abs(dx - PX) < 1.35 and abs(dy - (PY + 0.55)) < 0.42:
        continue                      # keep the strip exit clear
    s = random.uniform(0.1, 0.34)
    lump = C.sphere("DrossLump", (dx, dy, SURF + 0.02), s,
                    dross_mat if i % 3 else dross_light, segments=8)
    lump.scale = (1.25, 0.9, 0.28)
for i in range(7):                    # faint fume wisps at the back of the bath
    t = random.random()
    wisp = C.sphere("ZincFume", (PX + random.uniform(-2.6, 2.6),
                                 PY + random.uniform(0.9, 1.35),
                                 SURF + 0.55 + t * 1.1),
                    0.13 + t * 0.16, fume_mat, segments=8)
    wisp.scale = (1.5, 0.8, 0.55)
# pot heating / services at the back
for i in range(4):
    seg("BurnerPipe", (PX - 2.4 + i * 1.6, PY + PD / 2 + 0.15, 1.15),
        (PX - 2.4 + i * 1.6, PY + PD / 2 + 0.95, 1.15), 0.11, pipe_mat,
        vertices=10)
seg("GasMain", (PX - 2.7, PY + PD / 2 + 0.95, 1.15),
    (PX + 2.7, PY + PD / 2 + 0.95, 1.15), 0.14, yellow_mat, vertices=12)
# exhaust hood behind / above the pot
C.box("FumeHood", (PX, PY + 1.95, 4.65), (PW + 0.6, 1.15, 0.22), steel_dark,
      rot=(0.42, 0, 0))
seg("ExhaustDuct", (PX + 2.2, PY + 2.3, 4.9), (PX + 2.2, PY + 2.6, 8.6), 0.42,
    pipe_mat, vertices=16)

# ---------------------------------------------------------------- strip + air knives + tower roll
SX = PX
C.box("Strip", (SX, PY + 0.55, SURF + 2.55), (2.3, 0.045, 5.2), strip_mat)
for side in (-1, 1):                  # air-knife beams either side of strip
    ky = PY + 0.55 + side * 0.42
    C.box("AirKnife", (SX, ky, SURF + 1.05), (2.9, 0.24, 0.34), steel_dark,
          bevel_w=0.03)
    C.box("AirKnifeSlot", (SX, ky - side * 0.14, SURF + 1.0), (2.5, 0.05, 0.09),
          dark)
    seg("AirPipe", (SX + 1.45, ky, SURF + 1.05), (SX + 2.6, ky + side * 0.5,
        SURF + 0.35), 0.13, pipe_mat, vertices=12)
    for lx in (-1.55, 1.55):
        beam("KnifeStand", (SX + lx, ky, SURF + 0.9), (SX + lx, ky, 0.45),
             0.12, 0.12, steel_dark)
# stabilizer rolls pressing the strip above the knives
for side in (-1, 1):
    C.cyl("StabilizerRoll", (SX, PY + 0.55 + side * 0.2, SURF + 2.15), 0.17, 2.5,
          steel, rot=(0, math.pi / 2, 0), vertices=18)
# top tower roll, strip bends away to the back
C.cyl("TowerRoll", (SX, PY + 0.75, SURF + 5.25), 0.52, 2.9, steel,
      rot=(0, math.pi / 2, 0), vertices=24)
for lx in (-1.75, 1.75):
    beam("TowerPost", (SX + lx, PY + 1.15, 0.4), (SX + lx, PY + 0.75,
         SURF + 5.25), 0.2, 0.2, steel_dark)
strip_back = C.box("StripBack", (SX, PY + 2.45, SURF + 5.62), (2.3, 3.6, 0.045),
                   strip_mat, rot=(0.1, 0, 0))

# ---------------------------------------------------------------- fixed robot arm (front-left)
RX, RY = -5.55, -1.55
C.cyl("RobotPedestal", (RX, RY, 0.55), 0.62, 1.1, steel_dark, vertices=20)
C.box("PedestalPlate", (RX, RY, 0.09), (1.65, 1.65, 0.18), dark, bevel_w=0.03)
for bx in (-0.65, 0.65):
    for by in (-0.65, 0.65):
        C.cyl("AnchorBolt", (RX + bx, RY + by, 0.24), 0.07, 0.14, tool_mat,
              vertices=8)
C.cyl("RobotBase", (RX, RY, 1.42), 0.52, 0.66, robot_mat, vertices=20)
C.torus("BaseRing", (RX, RY, 1.12), 0.55, 0.06, robot_accent)
SH = Vector((RX, RY, 2.05))           # shoulder
EL = Vector((RX + 1.15, RY + 0.55, 3.55))    # elbow up over the pot corner
WR = Vector((-3.15, -0.15, 3.15))     # wrist above the bath front edge
C.sphere("ShoulderJoint", tuple(SH), 0.44, robot_mat, segments=16)
beam("UpperArm", tuple(SH), tuple(EL), 0.52, 0.62, robot_mat)
C.sphere("ElbowJoint", tuple(EL), 0.4, robot_accent, segments=16)
beam("Forearm", tuple(EL), tuple(WR), 0.42, 0.5, robot_mat)
C.sphere("WristJoint", tuple(WR), 0.3, steel_dark, segments=14)
# heat cover sleeve on the forearm + cable along the arm
beam("HeatCover", tuple(EL.lerp(WR, 0.58)), tuple(EL.lerp(WR, 0.9)),
     0.5, 0.58, robot_accent)
seg("ArmCable", tuple(SH + Vector((-0.25, -0.3, 0.15))),
    tuple(EL + Vector((-0.2, -0.32, 0.1))), 0.055, dark, vertices=8)
seg("ArmCable2", tuple(EL + Vector((-0.2, -0.32, 0.1))),
    tuple(WR + Vector((-0.1, -0.28, 0.05))), 0.055, dark, vertices=8)
# rake / skimmer tool dipping to the bath surface, dross piled on it
TIP = Vector((-2.6, -0.12, SURF + 0.06))
seg("ToolShaft", tuple(WR), tuple(TIP + Vector((0, 0, 0.28))), 0.115, steel_dark,
    vertices=12)
C.box("SkimmerBlade", (TIP.x, TIP.y, SURF + 0.07), (1.45, 0.09, 0.38), steel_dark,
      rot=(0, 0, -0.35), bevel_w=0.02)
for i in range(9):                    # rake teeth under the blade
    tx = TIP.x - 0.5 + i * 0.125
    C.box("RakeTooth", (tx, TIP.y - 0.06, SURF - 0.02), (0.045, 0.2, 0.16),
          steel_dark, rot=(0, 0, -0.35))
for i in range(14):                   # dross heaped against the blade
    lump = C.sphere("RakedDross", (TIP.x + random.uniform(-0.55, 0.55),
                                   TIP.y - random.uniform(0.12, 0.4),
                                   SURF + random.uniform(0.03, 0.13)),
                    random.uniform(0.09, 0.2), dross_light, segments=8)
    lump.scale = (1.2, 0.9, 0.45)
# tool station with spare rakes/shovels beside the robot
TX, TY = -6.9, 0.75
C.box("ToolStation", (TX, TY, 0.55), (0.55, 1.9, 1.1), steel_dark, bevel_w=0.04)
for i in range(4):
    ty = TY - 0.68 + i * 0.45
    seg("SpareToolShaft", (TX, ty, 1.05), (TX - 0.12, ty, 2.25), 0.045,
        tool_mat, vertices=8)
    C.box("SpareToolHead", (TX - 0.14, ty, 2.38), (0.34, 0.3, 0.06), steel,
          rot=(0.25, 0, 0))
# dross bin the robot dumps into, half full of crust
BX, BY = -4.35, -2.35
C.box("DrossBin", (BX, BY, 0.52), (1.5, 1.05, 1.04), pot_band, bevel_w=0.04)
C.box("DrossBinRim", (BX, BY, 1.08), (1.62, 1.17, 0.1), steel_dark)
for i in range(20):
    lump = C.sphere("BinDross", (BX + random.uniform(-0.6, 0.6),
                                 BY + random.uniform(-0.38, 0.38),
                                 1.12 + random.uniform(0, 0.12)),
                    random.uniform(0.1, 0.22), dross_mat, segments=8)
    lump.scale = (1.2, 0.9, 0.5)
# zinc ingot stack waiting to feed the pot
for layer in range(3):
    for i in range(3):
        C.box("ZincIngot", (3.35 + (i % 2) * 0.08, -1.95 + i * 0.52,
                            0.28 + layer * 0.42), (1.55, 0.44, 0.36),
              coil_mat, rot=(0, 0, 0.04 * (layer - 1)), bevel_w=0.05)
C.box("IngotPallet", (3.4, -1.45, 0.07), (1.8, 1.9, 0.14), steel_dark)

# ---------------------------------------------------------------- vision gantry over the bath
GY = PY - 1.15
for gx in (PX - 3.15, PX + 3.15):
    beam("GantryPost", (gx, GY, 0.4), (gx, GY, 4.55), 0.18, 0.18, steel_dark)
beam("GantryBeam", (PX - 3.3, GY, 4.55), (PX + 3.3, GY, 4.55), 0.2, 0.26,
     steel_dark)
for i, gx in enumerate((PX - 2.1, PX, PX + 2.1)):
    C.box("VisionCamera", (gx, GY + 0.18, 4.28), (0.34, 0.42, 0.3), dark,
          rot=(0.65, 0, 0), bevel_w=0.03)
    C.cyl("CameraLens", (gx, GY + 0.34, 4.12), 0.09, 0.14, screen,
          rot=(1.05, 0, 0), vertices=12)
    C.box("VisionLight", (gx + 0.42, GY + 0.1, 4.42), (0.3, 0.12, 0.16), lamp_mat,
          rot=(0.5, 0, 0))
# laser scan line across the bath surface
C.box("LaserLine", (PX + 0.9, PY - 0.25, SURF + 0.035), (3.4, 0.035, 0.02),
      red_mat)

# ---------------------------------------------------------------- safety fence + console (right)
for i in range(11):
    C.box("FencePost", (-6.9 + i * 1.38, -3.35, 0.72), (0.08, 0.08, 1.44),
          yellow_mat)
C.box("FenceRailTop", (-0.0, -3.35, 1.42), (14.0, 0.06, 0.08), yellow_mat)
C.box("FenceRailMid", (-0.0, -3.35, 0.82), (14.0, 0.05, 0.06), yellow_mat)
for sx in (-4.9, 0.6, 5.2):
    C.box("WarnSign", (sx, -3.43, 1.08), (0.85, 0.05, 0.62), white_mat)
    C.box("WarnSignStripe", (sx, -3.47, 1.26), (0.85, 0.04, 0.24), red_mat)
    C.box("WarnSignStripe2", (sx, -3.47, 0.9), (0.6, 0.04, 0.12), dark)
CX, CY = 5.35, -4.55
C.box("ConsoleBack", (CX, CY + 0.95, 1.8), (3.9, 0.14, 3.0), white_mat,
      bevel_w=0.04)
C.box("ConsoleStripe", (CX, CY + 1.04, 0.72), (3.92, 0.05, 0.4), robot_mat)
C.box("ConsoleRoof", (CX, CY + 0.25, 3.42), (4.1, 2.2, 0.14), steel_dark)
for sx in (-1.9, 1.9):
    C.box("CanopyPost", (CX + sx, CY - 0.75, 1.7), (0.13, 0.13, 3.3), steel_dark)
# bath top-view screen (bright surface, dark dross blobs) + trend screens
C.box("BathScreen", (CX - 0.95, CY + 0.84, 2.5), (1.55, 0.07, 1.0), screen2,
      rot=(0.06, 0, 0))
for i in range(10):
    C.box("BathScreenDross", (CX - 0.95 + random.uniform(-0.62, 0.62),
                              CY + 0.79, 2.5 + random.uniform(-0.36, 0.36)),
          (random.uniform(0.1, 0.26), 0.03, random.uniform(0.06, 0.14)), dark)
for i, ox in enumerate((0.55, 1.45)):
    C.box("TrendScreen", (CX + ox, CY + 0.84, 2.5), (0.78, 0.07, 1.0), screen,
          rot=(0.06, 0, 0))
C.box("ConsoleDesk", (CX, CY + 0.3, 1.05), (3.2, 0.75, 0.12), dark)
C.box("ConsoleBody", (CX, CY + 0.55, 0.6), (3.2, 0.45, 0.85), steel_dark)
C.sphere("ConsoleBeacon", (CX - 1.85, CY - 0.7, 3.68), 0.13, beacon, segments=12)
C.cyl("BeaconBase", (CX - 1.85, CY - 0.7, 3.54), 0.09, 0.14, dark, vertices=10)
# operator seated behind the fence, facing the screens
OX, OY = CX - 0.2, CY - 0.35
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
# hand skimmer racked unused by the fence: nobody works the pot edge by hand
seg("HandSkimmerShaft", (1.95, -3.15, 0.15), (2.35, -3.28, 1.95), 0.04,
    tool_mat, vertices=8)
C.box("HandSkimmerBlade", (2.38, -3.3, 2.05), (0.55, 0.05, 0.28), steel,
      rot=(0.3, 0, -0.2))
# cable tray console -> robot controller cabinet
C.box("ControllerCabinet", (-6.85, -2.5, 1.05), (0.85, 0.6, 2.1), white_mat,
      bevel_w=0.04)
C.box("CabinetStripe", (-6.85, -2.83, 1.7), (0.7, 0.04, 0.3), robot_mat)
seg("CableTray", (CX - 2.0, CY + 0.6, 0.28), (-6.4, -2.6, 0.28), 0.08, dark,
    vertices=8)

# ---------------------------------------------------------------- background coils
for i, (cx, cy, cr) in enumerate(((-9.3, 3.4, 1.35), (-9.3, 0.6, 1.1),
                                  (8.9, 3.2, 1.45), (8.9, 0.3, 1.15))):
    C.cyl("SteelCoil", (cx, cy, cr), cr, 1.9, coil_mat, rot=(0, math.pi / 2, 0),
          vertices=28)
    C.cyl("CoilCore", (cx, cy, cr), cr * 0.34, 1.96, dark,
          rot=(0, math.pi / 2, 0), vertices=20)
    C.box("CoilSaddle", (cx, cy, 0.22), (2.2, 1.5, 0.44), steel_dark)

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(50), 0, math.radians(-35)), energy=1.15,
            color=(1.0, 0.95, 0.88), angle=4.0)
C.point_light("PotGlow", (PX - 0.6, PY - 1.6, 4.3), color=(1.0, 0.55, 0.22),
              power=620, radius=0.7)
C.point_light("RobotLight", (RX + 0.6, RY - 3.6, 4.6), color=(0.92, 0.95, 1.0),
              power=420, radius=0.5)
C.point_light("ConsoleLight", (CX - 0.8, CY - 3.0, 3.6),
              color=(0.9, 0.93, 1.0), power=300, radius=0.4)
C.point_light("StripLight", (SX + 2.8, PY - 3.4, 6.4), color=(0.92, 0.94, 1.0),
              power=380, radius=0.6)

C.set_camera((1.7, -19.8, 8.8), (-0.5, 0.4, 2.7), lens=33, fstop=6.0,
             focus_loc=(PX - 0.6, PY - 0.4, 2.4))

C.finish("dross", samples=96)
