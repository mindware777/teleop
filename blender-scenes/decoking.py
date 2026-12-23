"""Delayed coker coke-drum remote decoking scene: a fixed derrick over
the drum lowers a rotating drill stem whose AutoShift cutting tool
slices the solid coke bed with high-pressure water jets (cutaway drum
so the bed, tool and jets are visible), while the operator runs the
whole cut from a ground-level remote shelter. Nobody stands on the
cutting deck: high-pressure water, hot-spot steam eruptions and H2S
stay up on the structure.
Run: blender -b --python decoking.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(23)
C.new_scene()
C.set_hdri("kloofendal_overcast_2k.exr", strength=0.55, rotation=35)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=12.0,
                      tint=(0.42, 0.42, 0.43), rough_scale=0.7)
steel = C.pbr("Steel", (0.56, 0.59, 0.62), metallic=0.35, roughness=0.45)
steel_dark = C.pbr("SteelDark", (0.27, 0.29, 0.32), metallic=0.35, roughness=0.55)
drum_mat = C.pbr("DrumShell", (0.40, 0.36, 0.32), metallic=0.3, roughness=0.6,
                 bump=0.2, noise_scale=6.0)
drum_band = C.pbr("DrumBand", (0.36, 0.33, 0.30), metallic=0.3, roughness=0.6)
cut_edge = C.pbr("CutEdge", (0.85, 0.45, 0.10), roughness=0.55)
coke_mat = C.pbr("CokeBed", (0.07, 0.065, 0.06), roughness=1.0, bump=0.6,
                 noise_scale=16.0)
coke_face = C.pbr("CokeFace", (0.045, 0.04, 0.035), roughness=1.0, bump=0.5,
                  noise_scale=11.0)
coke_hot = C.pbr("CokeHotSpot", (0.55, 0.16, 0.03), roughness=0.9,
                 emission=(1.0, 0.28, 0.04), emission_strength=1.6)
derrick_mat = C.pbr("DerrickBlue", (0.03, 0.16, 0.42), metallic=0.3,
                    roughness=0.45)
tool_mat = C.pbr("ToolSteel", (0.72, 0.74, 0.76), metallic=0.5, roughness=0.32)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
white_mat = C.pbr("ShelterWhite", (0.82, 0.84, 0.86), metallic=0.15,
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
jet_mat = C.pbr("WaterJet", (0.65, 0.82, 0.95), roughness=0.25,
                emission=(0.35, 0.55, 0.8), emission_strength=0.55)
steam_mat = C.pbr("Steam", (0.88, 0.90, 0.92), roughness=1.0)
water_mat = C.pbr("PitWater", (0.10, 0.22, 0.30), metallic=0.1, roughness=0.18)
pipe_mat = C.pbr("PipeInsul", (0.62, 0.64, 0.66), metallic=0.25, roughness=0.5)
rust_mat = C.pbr("RustPipe", (0.42, 0.28, 0.18), metallic=0.2, roughness=0.8,
                 bump=0.3, noise_scale=8.0)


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
    """Curved wall built from tangent panels between angles a0..a1 (rad,
    measured from +X; the camera looks from -Y, so the open cutaway
    faces angles near -pi/2)."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        w = 2 * math.pi * radius / n * ((a1 - a0) / (2 * math.pi)) * 1.06
        C.box(name, (cx + radius * math.cos(a), cy + radius * math.sin(a),
                     (z0 + z1) / 2), (thick, w, z1 - z0), mat,
              rot=(0, 0, a))


# ---------------------------------------------------------------- ground / pit
C.box("Ground", (0, 2.0, -0.08), (46.0, 30.0, 0.16), floor_mat)
for i in range(20):   # warning stripes around the coke pit / structure
    C.box("FloorStripe", (-8.6 + i * 0.9, -4.6, 0.03), (0.5, 0.32, 0.04),
          yellow_mat if i % 2 == 0 else dark)
# coke pit: walled basin in front of the drums, black coke + quench water
C.box("PitFloor", (-2.2, -2.9, 0.06), (7.6, 3.4, 0.12), steel_dark)
C.box("PitWater", (-2.2, -2.9, 0.16), (7.2, 3.0, 0.06), water_mat)
for px, py, dx, dy in ((-2.2, -4.65, 7.8, 0.25), (-2.2, -1.15, 7.8, 0.25),
                       (-6.05, -2.9, 0.25, 3.7), (1.65, -2.9, 0.25, 3.7)):
    C.box("PitWall", (px, py, 0.45), (dx, dy, 0.9), drum_band, bevel_w=0.03)
for gx, gy, gs in ((-4.3, -2.8, 1.5), (-2.2, -3.1, 1.9), (-0.2, -2.7, 1.3),
                   (0.9, -3.3, 0.85)):
    pile = C.cone("CokePile", (gx, gy, gs * 0.3), gs, gs * 0.62, coke_mat,
                  vertices=20)
    pile.scale = (1.0, 0.8, 1.0)
for i in range(60):   # loose coke lumps in and around the pit
    lx = random.uniform(-5.6, 1.2)
    ly = random.uniform(-4.3, -1.5)
    s = random.uniform(0.09, 0.24)
    lump = C.sphere("CokeLump", (lx, ly, 0.2 + s * 0.4), s, coke_mat,
                    segments=7)
    lump.scale = (1.0, 0.85, 0.7)

# ---------------------------------------------------------------- main drum (cutaway)
DX, DY, DR = -2.2, 0.6, 2.3          # drum centre / radius (scaled down)
# support skirt + legs down to the structure deck
C.cyl("DrumSkirt", (DX, DY, 2.35), DR * 0.92, 1.1, drum_band, vertices=28)
for sx in (-1, 1):
    for sy in (-1, 1):
        beam("DrumLeg", (DX + sx * 1.7, DY + sy * 1.7, 0.0),
             (DX + sx * 1.55, DY + sy * 1.55, 2.0), 0.3, 0.3, steel_dark)
# bottom cone (back half) narrowing to the discharge chute over the pit
arc_panels("DrumCone", DX, DY, DR * 0.86, 2.75, 3.75, drum_mat,
           -0.35, math.pi + 0.35, n=18, thick=0.18)
seg("DischargeChute", (DX, DY, 2.9), (DX, DY - 2.6, 1.15), 0.78, drum_band,
    vertices=20)
C.cyl("BottomValve", (DX, DY - 1.15, 2.28), 0.95, 0.42, derrick_mat,
      rot=(0.62, 0, 0), vertices=20)
# shell: back ~235 degrees only, front cut away to show the coke bed
arc_panels("DrumShell", DX, DY, DR, 3.7, 10.9, drum_mat,
           -0.62, math.pi + 0.62, n=26, thick=0.18)
for bz in (5.1, 7.3, 9.5):           # stiffening / weld bands
    arc_panels("DrumBand", DX, DY, DR + 0.07, bz, bz + 0.34, drum_band,
               -0.62, math.pi + 0.62, n=26, thick=0.12)
for a in (-0.62, math.pi + 0.62):     # orange cut edges of the shell
    C.box("CutEdge", (DX + DR * math.cos(a), DY + DR * math.sin(a), 7.3),
          (0.2, 0.2, 7.2), cut_edge, rot=(0, 0, a))
# top head ring + top unheading valve the stem passes through
arc_panels("DrumTop", DX, DY, DR * 0.97, 10.9, 11.45, drum_mat,
           -0.62, math.pi + 0.62, n=26, thick=0.18)
C.cyl("TopDeck", (DX, DY, 11.5), DR + 0.35, 0.16, steel_dark, vertices=28)
C.cyl("TopValve", (DX, DY, 11.85), 0.62, 0.55, derrick_mat, vertices=20)
C.cyl("ToolEnclosure", (DX, DY, 12.55), 0.5, 0.95, yellow_mat, vertices=20)
# coke bed inside: back-half mass + flat cut face with strata
arc_panels("CokeBedWall", DX, DY, DR - 0.22, 3.8, 8.9, coke_mat,
           -0.62, math.pi + 0.62, n=24, thick=0.3)
C.box("CokeFace", (DX, DY + 0.55, 6.35), (3.9, 0.22, 5.1), coke_face)
for i in range(9):                    # strata lines on the cut face
    C.box("CokeStrata", (DX + random.uniform(-0.15, 0.15), DY + 0.42,
                         4.15 + i * 0.55), (3.7, 0.06, 0.1), coke_mat)
C.box("CokeTop", (DX, DY + 0.9, 8.95), (3.9, 2.4, 0.18), coke_face)
# glowing hot spot buried in the bed (the steam-eruption source)
hot = C.sphere("HotSpot", (DX + 1.25, DY + 0.35, 7.6), 0.42, coke_hot,
               segments=12)
hot.scale = (1.0, 0.45, 1.15)
for i in range(26):                   # coke chunks raining to the chute
    t = random.random()
    C.sphere("FallingCoke",
             (DX + random.uniform(-1.5, 1.5) * (1 - t * 0.55),
              DY - 0.25 - t * 1.5, 6.4 - t * 4.6),
             random.uniform(0.08, 0.2), coke_mat, segments=7)

# ---------------------------------------------------------------- derrick + drill stem + tool
# fixed tower over the drum: 4 legs, cross bracing, top beam, winch
TX, TY = DX, DY
leg_top = []
for sx in (-1, 1):
    for sy in (-1, 1):
        base = (TX + sx * 2.9, TY + sy * 2.9, 10.9)
        top = (TX + sx * 1.35, TY + sy * 1.35, 16.3)
        leg_top.append(top)
        beam("DerrickLeg", base, top, 0.3, 0.3, derrick_mat)
        C.box("DerrickFoot", (base[0], base[1], 10.75), (0.7, 0.7, 0.3),
              steel_dark)
for lvl, (lz, spread) in enumerate(((12.6, 2.42), (14.4, 1.9), (16.3, 1.35))):
    pts = [(TX + sx * spread, TY + sy * spread, lz)
           for sx in (-1, 1) for sy in (-1, 1)]
    for p, q in ((pts[0], pts[1]), (pts[2], pts[3]), (pts[0], pts[2]),
                 (pts[1], pts[3])):
        beam("DerrickBrace", p, q, 0.16, 0.16, derrick_mat)
    if lvl < 2:                       # X braces on the front face
        z2, s2 = (14.4, 1.9) if lvl == 0 else (16.3, 1.35)
        beam("DerrickX", (TX - spread, TY - spread, lz),
             (TX + s2, TY - s2, z2), 0.1, 0.1, steel_dark)
        beam("DerrickX", (TX + spread, TY - spread, lz),
             (TX - s2, TY - s2, z2), 0.1, 0.1, steel_dark)
C.box("DerrickTop", (TX, TY, 16.55), (3.1, 3.1, 0.35), steel_dark, bevel_w=0.04)
C.cyl("WinchDrum", (TX + 0.85, TY + 0.7, 16.15), 0.42, 1.15, dark,
      rot=(0, math.pi / 2, 0), vertices=18)
C.box("WinchMotor", (TX + 1.65, TY + 0.7, 16.15), (0.55, 0.7, 0.7), yellow_mat,
      bevel_w=0.04)
# cutting deck around the drum top — empty, railed, nobody on it
C.box("CuttingDeck", (DX, DY, 11.28), (7.6, 7.6, 0.14), steel_dark)
for ex, ey, dx, dy in ((DX, DY - 3.75, 7.6, 0.07), (DX, DY + 3.75, 7.6, 0.07),
                       (DX - 3.75, DY, 0.07, 7.6), (DX + 3.75, DY, 0.07, 7.6)):
    C.box("DeckRail", (ex, ey, 12.25), (dx, dy, 0.07), yellow_mat)
    C.box("DeckRailMid", (ex, ey, 11.85), (dx, dy, 0.05), yellow_mat)
for i in range(9):
    for px, py in ((DX - 3.7 + i * 0.925, DY - 3.75),
                   (DX - 3.7 + i * 0.925, DY + 3.75)):
        C.box("RailPost", (px, py, 11.85), (0.06, 0.06, 1.0), yellow_mat)
# crosshead + rotary joint riding the derrick, stem down into the drum
CHZ = 14.55
C.box("Crosshead", (TX, TY, CHZ), (1.15, 1.15, 0.6), steel_dark, bevel_w=0.04)
C.cyl("RotaryJoint", (TX, TY, CHZ - 0.55), 0.4, 0.62, tool_mat, vertices=18)
C.box("RotaryMotor", (TX + 0.68, TY, CHZ - 0.5), (0.5, 0.55, 0.55), yellow_mat,
      bevel_w=0.04)
seg("WireRope", (TX + 0.85, TY + 0.7, 16.1), (TX + 0.3, TY + 0.3, CHZ + 0.3),
    0.035, dark, vertices=8)
seg("WireRope2", (TX - 0.3, TY - 0.3, CHZ + 0.3), (TX - 1.2, TY - 1.2, 16.35),
    0.035, dark, vertices=8)
# drill stem: from rotary joint through the top valve to the cutting tool
TOOL = Vector((DX, DY - 0.15, 7.35))
seg("DrillStem", (TX, TY, CHZ - 0.85), tuple(TOOL + Vector((0, 0, 0.55))),
    0.17, tool_mat, vertices=16)
for jz in (9.6, 11.0, 12.4):          # stem section couplings
    C.cyl("StemCoupling", (TX, TY, jz), 0.23, 0.3, steel_dark, vertices=14)
# AutoShift combination cutting tool: body, boring + cutting nozzles
C.cyl("CuttingTool", tuple(TOOL), 0.34, 1.05, derrick_mat, vertices=18)
C.cone("ToolTip", tuple(TOOL + Vector((0, 0, -0.72))), 0.3, 0.45, tool_mat,
       rot=(math.pi, 0, 0), vertices=16)
C.cyl("ToolCollar", tuple(TOOL + Vector((0, 0, 0.62))), 0.42, 0.28, yellow_mat,
      vertices=18)
# high-pressure water jets: two cutting jets sideways into the bed,
# one boring jet down; cones + droplet spray + mist at impact
for ang, length in ((0.25, 2.5), (math.pi - 0.25, 2.5), (-0.5, 2.3),
                    (math.pi + 0.5, 2.3)):
    d = Vector((math.cos(ang), -0.32, -0.16)).normalized()
    start = TOOL + d * 0.3 + Vector((0, 0, -0.1))
    end = start + d * length
    cone = C.cone("WaterJetCone", tuple(start + d * length * 0.5), 0.34,
                  length, jet_mat, vertices=16)
    cone.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    for i in range(34):
        t = random.random() ** 0.75
        spread = 0.03 + t * 0.3
        p = start + d * (length * t) + Vector((
            random.uniform(-spread, spread), random.uniform(-spread, spread),
            random.uniform(-spread, spread)))
        C.sphere("JetDrop", tuple(p), random.uniform(0.03, 0.07), jet_mat,
                 segments=6)
    for i in range(6):                # mist where the jet bites the coke
        C.sphere("JetMist", tuple(end + Vector((
            random.uniform(-0.45, 0.45), random.uniform(-0.4, 0.2),
            random.uniform(-0.45, 0.65)))), random.uniform(0.06, 0.13),
            steam_mat, segments=8)
d = Vector((0.12, -0.25, -1)).normalized()
start = TOOL + Vector((0, 0, -0.85))
cone = C.cone("BoringJet", tuple(start + d * 1.15), 0.26, 2.3, jet_mat,
              vertices=14)
cone.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
# steam plume escaping the open drum top / tool enclosure
for i in range(14):
    t = i / 14.0
    C.sphere("SteamPlume",
             (DX + 0.55 + t * 1.7 + random.uniform(-0.25, 0.25),
              DY - 0.4 + random.uniform(-0.3, 0.3),
              12.3 + t * 3.2), 0.22 + t * 0.5, steam_mat, segments=10)
# high-pressure hose: jet pump skid up the derrick to the rotary joint
seg("HPHose1", (-7.6, -3.4, 1.15), (-6.4, -2.2, 0.35), 0.14, dark, vertices=10)
seg("HPHose2", (-6.4, -2.2, 0.35), (DX - 3.15, DY - 3.0, 0.35), 0.14, dark,
    vertices=10)
seg("HPHose3", (DX - 3.15, DY - 3.0, 0.35), (DX - 3.0, DY - 2.85, 11.2), 0.14,
    dark, vertices=10)
seg("HPHose4", (DX - 3.0, DY - 2.85, 11.2), (TX - 0.55, TY - 0.35, CHZ - 0.35),
    0.14, dark, vertices=10)
for hz in (3.5, 6.5, 9.5):           # hose clamps on the structure leg
    C.torus("HoseClamp", (DX - 3.05, DY - 2.92, hz), 0.19, 0.045, yellow_mat)

# ---------------------------------------------------------------- second drum + fractionator
EX = 3.9
C.cyl("Drum2Skirt", (EX, DY, 2.35), DR * 0.92, 1.1, drum_band, vertices=28)
for sx in (-1, 1):
    for sy in (-1, 1):
        beam("Drum2Leg", (EX + sx * 1.7, DY + sy * 1.7, 0.0),
             (EX + sx * 1.55, DY + sy * 1.55, 2.0), 0.3, 0.3, steel_dark)
C.cyl("Drum2Shell", (EX, DY, 7.3), DR, 7.2, drum_mat, vertices=32)
for bz in (5.1, 7.3, 9.5):
    C.cyl("Drum2Band", (EX, DY, bz + 0.17), DR + 0.07, 0.34, drum_band,
          vertices=32)
C.cyl("Drum2Top", (EX, DY, 11.15), DR * 0.97, 0.55, drum_mat, vertices=32)
C.cyl("Drum2Deck", (EX, DY, 11.5), DR + 0.35, 0.16, steel_dark, vertices=28)
C.cyl("Drum2Valve", (EX, DY, 11.85), 0.62, 0.55, derrick_mat, vertices=20)
seg("Drum2Chute", (EX, DY, 2.9), (EX, DY - 2.6, 1.15), 0.78, drum_band,
    vertices=20)
C.cyl("Drum2BottomValve", (EX, DY - 1.15, 2.28), 0.95, 0.42, derrick_mat,
      rot=(0.62, 0, 0), vertices=20)
# overhead vapour line joining both drums to the fractionator
seg("VapourLine", (DX + 1.4, DY + 1.6, 11.2), (EX - 1.4, DY + 1.6, 11.2), 0.34,
    pipe_mat, vertices=16)
seg("VapourLine2", (DX + 1.4, DY + 1.6, 11.2), (-8.6, 4.6, 12.6), 0.34,
    pipe_mat, vertices=16)
# fractionator tower in the back-left, platforms and trays hinted by rings
FX, FY = -9.3, 5.2
C.cyl("Fractionator", (FX, FY, 7.6), 1.55, 15.2, steel, vertices=26)
for fz in (3.2, 6.4, 9.6, 12.8):
    C.cyl("FracPlatform", (FX, FY, fz), 2.05, 0.14, steel_dark, vertices=26)
    C.torus("FracRail", (FX, FY, fz + 0.95), 2.0, 0.035, yellow_mat)
C.sphere("FracTop", (FX, FY, 15.2), 1.55, steel, segments=20).scale = (1, 1, 0.55)
seg("FracPipe", (FX + 1.2, FY - 0.8, 13.8), (FX + 3.4, FY - 2.6, 10.5), 0.3,
    pipe_mat, vertices=14)
seg("FracPipe2", (FX + 1.4, FY, 4.2), (-4.5, 3.4, 2.2), 0.36, rust_mat,
    vertices=14)
# background pipe rack + small vessels on the right
for px in (7.6, 9.4, 11.2):
    beam("RackPost", (px, 4.6, 0), (px, 4.6, 5.6), 0.28, 0.28, steel_dark)
beam("RackBeam", (7.2, 4.6, 5.6), (11.6, 4.6, 5.6), 0.3, 0.3, steel_dark)
for i, (py, pz, pr, pm) in enumerate(((4.25, 6.05, 0.3, pipe_mat),
                                      (4.95, 6.05, 0.24, rust_mat),
                                      (4.6, 6.55, 0.2, pipe_mat))):
    seg("RackPipe", (7.2, py, pz), (11.6, py, pz), pr, pm, vertices=14)
C.cyl("Vessel", (9.6, 1.6, 2.6), 1.05, 5.2, steel, vertices=22)
C.sphere("VesselTop", (9.6, 1.6, 5.2), 1.05, steel, segments=18).scale = (1, 1, 0.5)
seg("VesselPipe", (9.6, 1.6, 5.6), (9.4, 4.6, 6.05), 0.22, pipe_mat, vertices=12)
# access stair tower between the drums (nobody on it during the cut)
for i in range(11):
    C.box("StairStep", (0.85, DY - 3.3 + i * 0.001, 0.55 + i * 1.02),
          (1.15, 0.34, 0.09), steel_dark)
beam("StairRail", (0.32, DY - 3.45, 1.4), (0.32, DY - 3.45, 11.9), 0.06, 0.06,
     yellow_mat)
beam("StairRail2", (1.38, DY - 3.45, 1.4), (1.38, DY - 3.45, 11.9), 0.06, 0.06,
     yellow_mat)

# ---------------------------------------------------------------- jet pump skid
JX, JY = -8.3, -3.4
C.box("PumpSkid", (JX, JY, 0.28), (3.6, 1.9, 0.32), steel_dark, bevel_w=0.04)
C.cyl("JetPump", (JX - 0.7, JY, 1.05), 0.62, 2.1, derrick_mat,
      rot=(0, math.pi / 2, 0), vertices=20)
C.box("PumpMotor", (JX + 1.05, JY, 1.0), (1.25, 1.15, 1.25), yellow_mat,
      bevel_w=0.05)
C.cyl("PumpSuction", (JX - 1.95, JY, 1.05), 0.34, 0.7, steel,
      rot=(0, math.pi / 2, 0), vertices=14)
seg("PumpDischarge", (JX - 0.7, JY - 0.55, 1.55), (-7.6, -3.4, 1.15), 0.16,
    steel, vertices=12)
C.box("PumpPanel", (JX + 0.2, JY - 1.15, 1.15), (1.1, 0.22, 1.5), white_mat,
      bevel_w=0.03)
C.box("PumpPanelScreen", (JX + 0.2, JY - 1.28, 1.45), (0.8, 0.04, 0.55), screen2)
# vibration monitors bolted around the drum wall (clean-drum detection)
for ang in (0.5, 1.5, 2.6):
    vx = DX + (DR + 0.22) * math.cos(ang)
    vy = DY + (DR + 0.22) * math.sin(ang)
    C.box("VibSensor", (vx, vy, 6.6), (0.34, 0.2, 0.5), yellow_mat,
          rot=(0, 0, ang), bevel_w=0.03)
    seg("VibCable", (vx, vy, 6.35), (vx, vy - 0.6, 4.4), 0.03, dark,
        vertices=6)

# ---------------------------------------------------------------- remote operator shelter
# ground-level blast-resistant shelter, front-right: the operator runs
# the cut from here on screens, far below and away from the deck
SX, SY = 6.4, -4.1
C.box("ShelterFloor", (SX, SY, 0.22), (4.4, 2.7, 0.3), steel_dark)
C.box("ShelterBack", (SX, SY + 1.28, 1.85), (4.4, 0.16, 3.0), white_mat,
      bevel_w=0.04)
C.box("ShelterRoof", (SX, SY, 3.42), (4.6, 2.9, 0.18), steel_dark)
for sx in (-1, 1):
    C.box("ShelterSide", (SX + sx * 2.14, SY, 1.85), (0.16, 2.7, 3.0),
          white_mat, bevel_w=0.04)
C.box("ShelterFrontLow", (SX, SY - 1.28, 0.95), (4.4, 0.16, 1.15), white_mat,
      bevel_w=0.04)
C.box("ShelterStripe", (SX, SY - 1.38, 0.62), (4.42, 0.05, 0.34), derrick_mat)
glass = C.pbr("ShelterGlass", (0.10, 0.28, 0.42), metallic=0.1, roughness=0.12,
              emission=(0.08, 0.2, 0.32), emission_strength=0.45)
_bsdf = glass.node_tree.nodes["Principled BSDF"]
_bsdf.inputs["Alpha"].default_value = 0.22
try:
    glass.surface_render_method = "BLENDED"
except Exception:
    pass
C.box("ShelterGlass", (SX, SY - 1.3, 2.45), (4.15, 0.06, 1.75), glass)
for mx in (-2.05, -0.7, 0.7, 2.05):
    C.box("ShelterMullion", (SX + mx, SY - 1.32, 2.45), (0.1, 0.08, 1.8),
          steel_dark)
C.box("ShelterAC", (SX + 1.45, SY + 0.6, 3.78), (1.1, 0.9, 0.55), steel,
      bevel_w=0.04)
C.cyl("ShelterBeaconBase", (SX - 1.8, SY - 0.9, 3.6), 0.09, 0.14, dark,
      vertices=10)
C.sphere("ShelterBeacon", (SX - 1.8, SY - 0.9, 3.82), 0.13, beacon, segments=12)
# console wall: drum cleanliness / tool position / deck video screens
for i, (ox, om) in enumerate(((-1.35, screen), (0.0, screen2), (1.35, screen))):
    C.box("ConsoleScreen", (SX + ox, SY + 1.05, 2.35), (1.2, 0.08, 0.85), om,
          rot=(0.1, 0, 0))
C.box("ConsoleDesk", (SX, SY + 0.55, 1.05), (3.6, 0.75, 0.12), dark)
C.box("ConsoleBody", (SX, SY + 0.75, 0.62), (3.6, 0.45, 0.85), steel_dark)
# operator seated at the console, facing the screens (away from camera)
OX, OY = SX - 0.55, SY - 0.05
C.box("OpSeat", (OX, OY - 0.42, 0.85), (0.58, 0.16, 1.05), navy, bevel_w=0.06)
C.box("OpSeatBase", (OX, OY - 0.1, 0.62), (0.55, 0.55, 0.16), navy, bevel_w=0.04)
C.box("OpTorso", (OX, OY, 1.42), (0.52, 0.34, 0.78), hivis, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.04, 2.08), 0.16, skin)
hat = C.sphere("HardHat", (OX, OY + 0.04, 2.17), 0.185, yellow_mat)
hat.scale = (1.0, 1.0, 0.72)
for sx in (-0.3, 0.3):
    seg("OpArm", (OX + sx, OY + 0.05, 1.66), (OX + sx * 0.85, OY + 0.52, 1.18),
        0.07, hivis, vertices=10)
    C.sphere("OpHand", (OX + sx * 0.85, OY + 0.55, 1.17), 0.065, skin,
             segments=10)
for sx in (-0.26, 0.26):             # winch / rotary joysticks on the desk
    C.cyl("Joystick", (OX + sx, OY + 0.55, 1.2), 0.028, 0.17, red_mat,
          vertices=8)
# second chair empty + hard-hat hooks: the deck crew is down here now
C.box("SpareChair", (SX + 1.15, SY - 0.15, 0.85), (0.58, 0.16, 1.05), navy,
      bevel_w=0.06)
C.box("SpareChairBase", (SX + 1.15, SY + 0.18, 0.62), (0.55, 0.55, 0.16), navy,
      bevel_w=0.04)
# cable tray from the shelter back to the structure (the teleop link)
seg("CableTray", (SX - 2.2, SY + 0.9, 0.32), (1.8, -1.2, 0.32), 0.09, dark,
    vertices=8)
seg("CableTray2", (1.8, -1.2, 0.32), (DX + 3.2, DY - 3.0, 0.32), 0.09, dark,
    vertices=8)
# deck floodlights + shelter light
for lx, ly in ((DX - 3.5, DY - 3.5), (DX + 3.5, DY - 3.5)):
    C.box("DeckFlood", (lx, ly, 12.5), (0.42, 0.18, 0.3), lamp_mat,
          rot=(-0.7, 0, 0.4 if lx < DX else -0.4))

# ---------------------------------------------------------------- lights/camera
C.sun_light("Sun", (math.radians(52), 0, math.radians(-38)), energy=2.6,
            color=(1.0, 0.96, 0.9), angle=4.0)
C.point_light("DeckLight", (DX - 3.5, DY - 4.5, 13.2), color=(1.0, 0.92, 0.78),
              power=700, radius=0.6)
C.point_light("JetLight", tuple(TOOL + Vector((-1.2, -3.2, 1.4))),
              color=(0.85, 0.92, 1.0), power=520, radius=0.5)
C.point_light("ShelterLight", (SX - 1.0, SY - 3.0, 3.2),
              color=(0.9, 0.93, 1.0), power=260, radius=0.4)
C.point_light("PitLight", (-2.2, -6.5, 4.5), color=(0.92, 0.94, 1.0),
              power=380, radius=0.7)

C.set_camera((1.4, -32.0, 12.5), (0.2, 0.8, 7.0), lens=34, fstop=6.0,
             focus_loc=(DX, DY - 0.5, 7.4))

C.finish("decoking", samples=96)
