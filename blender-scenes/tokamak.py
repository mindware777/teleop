"""Tokamak in-vessel remote handling scene: a port-fixed articulated boom
(JET Articulated Boom / KSTAR articulated arm class) enters the vacuum
vessel through an equatorial port from its cask, carrying a dual-arm
force-reflecting master-slave manipulator (JET MASCOT class) that is
removing a plasma-facing tile. Nobody has entered the vessel for decades;
the operator works the master arms from a console outside the barrier.
Run: blender -b --python tokamak.py [-- --export]"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Vector

random.seed(20)
C.new_scene()
C.set_hdri("empty_warehouse_01_1k.exr", strength=0.38, rotation=15)

# ---------------------------------------------------------------- materials
floor_mat = C.tex_pbr("FloorConcrete", "concrete_floor_02", repeat=9.0,
                      tint=(0.42, 0.44, 0.47), rough_scale=0.55)
wall_mat = C.pbr("HallWall", (0.30, 0.33, 0.37), roughness=0.92, bump=0.25,
                 noise_scale=5.0)
steel = C.pbr("Steel", (0.58, 0.61, 0.64), metallic=0.35, roughness=0.42)
steel_dark = C.pbr("SteelDark", (0.32, 0.35, 0.39), metallic=0.35, roughness=0.52)
vessel_mat = C.pbr("VesselSteel", (0.43, 0.48, 0.55), metallic=0.3, roughness=0.5)
coil_mat = C.pbr("CoilCopper", (0.55, 0.30, 0.14), metallic=0.75, roughness=0.38)
coil_case = C.pbr("CoilCase", (0.22, 0.36, 0.52), metallic=0.25, roughness=0.5)
tile_mat = C.pbr("TileTungsten", (0.34, 0.36, 0.40), metallic=0.65, roughness=0.5)
tile_alt = C.pbr("TileBeryllium", (0.52, 0.54, 0.52), metallic=0.55, roughness=0.55)
tile_hot = C.pbr("TileRemoved", (0.88, 0.34, 0.03), metallic=0.2, roughness=0.5,
                 emission=(0.92, 0.30, 0.02), emission_strength=1.1)
boom_mat = C.pbr("BoomYellow", (0.95, 0.66, 0.04), metallic=0.35, roughness=0.42)
arm_mat = C.pbr("MascotWhite", (0.80, 0.81, 0.82), metallic=0.3, roughness=0.4)
arm_blue = C.pbr("MascotBlue", (0.10, 0.30, 0.62), metallic=0.35, roughness=0.42)
dark = C.pbr("DarkMetal", (0.12, 0.12, 0.13), metallic=0.55, roughness=0.55)
yellow_mat = C.pbr("WarnYellow", (0.92, 0.72, 0.05), roughness=0.6)
red_mat = C.pbr("WarnRed", (0.75, 0.08, 0.06), roughness=0.6)
navy = C.pbr("Navy", (0.06, 0.08, 0.15), roughness=0.85)
skin = C.pbr("Skin", (0.72, 0.52, 0.40), roughness=0.7)
shirt = C.pbr("Shirt", (0.16, 0.32, 0.52), roughness=0.85)
screen = C.pbr("Screen", (0.08, 0.40, 0.62), emission=(0.12, 0.45, 0.8),
               emission_strength=2.6)
screen2 = C.pbr("ScreenAmber", (0.62, 0.38, 0.08), emission=(0.85, 0.45, 0.08),
                emission_strength=2.0)
beacon = C.pbr("BeaconMat", (1, 0.2, 0.08), emission=(1, 0.12, 0.04),
               emission_strength=5.0)
lamp_mat = C.pbr("LampPanel", (1, 0.95, 0.85), emission=(1, 0.93, 0.8),
                 emission_strength=2.2)
dust_mat = C.pbr("DustMote", (0.62, 0.60, 0.55), roughness=1.0)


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



def rbox(name, loc, dims, mat, rot_y=0.0):
    """Box rotated about Y; dimensions applied before rotation so the
    world-bbox dimensions setter cannot flip normals on rotated cubes."""
    import bpy as _bpy
    _bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = _bpy.context.active_object
    obj.name = name
    obj.dimensions = dims
    _bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = (0, rot_y, 0)
    obj.data.materials.append(mat)
    return obj

# ---------------------------------------------------------------- hall
C.box("Floor", (0, 0.5, -0.06), (19.0, 13.0, 0.12), floor_mat)
C.box("BackWall", (0, 6.2, 4.6), (19.0, 0.5, 9.2), wall_mat)
for sx in (-1, 1):
    C.box("SideWall", (sx * 9.2, 0.5, 4.6), (0.5, 12.0, 9.2), wall_mat)
for cx in (-7.5, -3.8, 3.8, 7.5):
    C.box("Column", (cx, 5.8, 4.4), (0.55, 0.55, 8.8), steel_dark)
C.box("CraneBeam", (0, 2.2, 8.55), (17.5, 0.5, 0.55), yellow_mat)
C.box("CraneTrolley", (-3.4, 2.2, 8.1), (1.1, 0.8, 0.5), dark)
seg("CraneCable", (-3.4, 2.2, 7.85), (-3.4, 2.2, 6.7), 0.03, dark, vertices=8)
C.box("CraneHook", (-3.4, 2.2, 6.55), (0.34, 0.22, 0.34), dark)
for lx in (-6.0, -2.0, 2.0, 6.0):
    C.box("HallLight", (lx, 0.4, 8.7), (2.4, 0.7, 0.12), lamp_mat)

# ---------------------------------------------------------------- tokamak vessel (donut facing camera)
# Ring centre, major radius, vessel channel half-depth in Y.
CX, CZ, R = -1.7, 3.55, 2.85
VY = 2.6                      # vessel centre plane (depth)
# outer shell: cutaway torus tube (front half removed) + flat annulus rim
def annulus(name, cx, cz, r_in, r_out, y0, y1, mat, n=48):
    import bpy as _bpy
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        ca, sa = math.cos(a), math.sin(a)
        verts += [(cx + r_in * ca, y0, cz + r_in * sa),
                  (cx + r_out * ca, y0, cz + r_out * sa),
                  (cx + r_in * ca, y1, cz + r_in * sa),
                  (cx + r_out * ca, y1, cz + r_out * sa)]
    for i in range(n):
        j = (i + 1) % n
        a, b = 4 * i, 4 * j
        faces += [(a, b, b + 1, a + 1),          # front
                  (a + 2, a + 3, b + 3, b + 2),  # back
                  (a, a + 2, b + 2, b),          # inner wall
                  (a + 1, b + 1, b + 3, a + 3)]  # outer wall
    mesh = _bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = _bpy.data.objects.new(name, mesh)
    _bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


shell = C.torus("VesselShell", (CX, VY + 0.55, CZ), R, 0.82, vessel_mat,
                rot=(math.pi / 2, 0, 0))
import bmesh as _bm
_bpy = __import__("bpy")
_bpy.context.view_layer.objects.active = shell
_bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
_b = _bm.new()
_b.from_mesh(shell.data)
_b.verts.ensure_lookup_table()
_doomed = [v for v in _b.verts if v.co.y < -0.72]
_bm.ops.delete(_b, geom=_doomed, context='VERTS')
_b.to_mesh(shell.data)
_b.free()
annulus("VesselRim", CX, CZ, R - 0.52, R + 0.86, VY - 0.30, VY - 0.08, vessel_mat)
annulus("VesselBackPlate", CX, CZ, R - 0.88, R + 0.86, VY + 1.18, VY + 1.38,
        vessel_mat)
# plasma-facing tiles lining the inner circumference (two depth rows)
for row, ty in enumerate((VY + 0.02, VY + 0.58)):
    for i in range(36):
        a = 2 * math.pi * (i + 0.5 * row) / 36
        rr = R - 1.04
        x, z = CX + rr * math.cos(a), CZ + rr * math.sin(a)
        # leave a gap where the highlighted tile is being removed (upper right)
        if row == 0 and abs(a - 0.85) < 0.10:
            continue
        mat = tile_alt if (i + row) % 3 == 0 else tile_mat
        rbox("WallTile", (x, ty, z), (0.34, 0.58, 0.14), mat, rot_y=-a - math.pi / 2)
# divertor cassette row at the bottom of the channel
for i in range(7):
    a = -math.pi / 2 + (i - 3) * 0.16
    rr = R - 0.72
    rbox("DivertorTile", (CX + rr * math.cos(a), VY + 0.28, CZ + rr * math.sin(a)),
         (0.42, 1.15, 0.3), steel_dark, rot_y=-a - math.pi / 2)
# central solenoid column behind the donut hole + support legs
C.cyl("CentreColumn", (CX, VY + 1.25, CZ), 0.60, 5.6, coil_case, vertices=28)
for i in range(6):
    C.torus("ColumnBand", (CX, VY + 1.25, CZ - 2.3 + i * 0.92), 0.62, 0.06,
            coil_mat)
for sx in (-1, 1):
    C.box("VesselLeg", (CX + sx * 2.5, VY + 0.3, 0.55), (0.6, 1.6, 1.1),
          steel_dark, bevel_w=0.04)
    C.box("LegFoot", (CX + sx * 2.5, VY + 0.3, 0.09), (1.2, 2.1, 0.18), dark)
# poloidal field rings framing the vessel (front and back)
for ry in (VY - 0.42, VY + 1.35):
    C.torus("PFRing", (CX, ry, CZ), R + 0.52, 0.12, coil_mat, rot=(math.pi / 2, 0, 0))
    C.torus("PFRingCase", (CX, ry, CZ), R + 0.68, 0.06, coil_case, rot=(math.pi / 2, 0, 0))
# equatorial port on the right, flange + short duct to the cask
port_y, port_z = VY + 0.25, CZ
C.cyl("PortDuct", (CX + R + 0.85, port_y, port_z), 0.52, 1.9, vessel_mat,
      rot=(0, 0, math.pi / 2), vertices=24)
C.cyl("PortFlange", (CX + R + 1.72, port_y, port_z), 0.66, 0.18, steel,
      rot=(0, 0, math.pi / 2), vertices=24)
for i in range(10):
    a = 2 * math.pi * i / 10
    C.cyl("FlangeBolt", (CX + R + 1.83, port_y + 0.56 * math.cos(a),
                         port_z + 0.56 * math.sin(a)),
          0.045, 0.1, dark, rot=(0, 0, math.pi / 2), vertices=8)
# warning beacons on the vessel
for bx, bz in ((CX - R - 0.4, CZ + 1.6), (CX + R + 0.5, CZ + 2.2)):
    C.cyl("BeaconBase", (bx, VY - 0.5, bz), 0.1, 0.12, dark, vertices=12)
    C.sphere("Beacon", (bx, VY - 0.5, bz + 0.17), 0.13, beacon, segments=12)

# ---------------------------------------------------------------- cask + articulated boom
# Transfer cask on rails, sealed against the port; boom stored inside it.
KX = CX + R + 3.05
C.box("Cask", (KX, port_y, port_z - 0.15), (2.5, 2.1, 2.5), steel_dark,
      bevel_w=0.07)
C.box("CaskDoor", (KX - 1.28, port_y, port_z), (0.14, 1.5, 1.5), steel)
C.box("CaskStripe", (KX, port_y - 1.07, port_z + 0.75), (2.52, 0.05, 0.3),
      yellow_mat)
C.box("CaskWindow", (KX + 0.5, port_y - 1.07, port_z + 0.1), (0.9, 0.05, 0.6),
      screen)
for ry in (port_y - 0.75, port_y + 0.75):
    C.box("Rail", (KX - 0.4, ry, 0.07), (5.6, 0.16, 0.14), steel)
for wx in (-0.85, 0.85):
    for wy in (-0.75, 0.75):
        C.cyl("CaskWheel", (KX + wx, port_y + wy, 0.42), 0.42, 0.24, dark,
              rot=(math.pi / 2, 0, 0), vertices=20)
C.box("CaskFrame", (KX, port_y, 1.05), (2.2, 1.9, 0.5), dark)
# boom: fixed at the port, curving up-left inside the vessel channel
boom_pts = [
    Vector((KX - 1.2, port_y, port_z)),
    Vector((CX + R + 0.45, port_y - 0.25, port_z + 0.05)),
    Vector((CX + R - 1.05, VY - 0.02, port_z + 0.35)),
    Vector((CX + 1.45, VY - 0.10, CZ + 1.25)),
    Vector((CX + 0.62, VY - 0.16, CZ + 1.85)),
]
for i in range(len(boom_pts) - 1):
    r = 0.36 - 0.04 * i
    beam("BoomSeg", tuple(boom_pts[i]), tuple(boom_pts[i + 1]),
         r * 1.7, r * 1.7, boom_mat)
    # cable tray along the top of each segment
    off = Vector((0, 0, r + 0.09))
    seg("BoomCable", tuple(boom_pts[i] + off), tuple(boom_pts[i + 1] + off),
        0.045, dark, vertices=8)
for i, p in enumerate(boom_pts[1:-1], start=1):
    C.cyl("BoomJoint", tuple(p), 0.34 - 0.03 * i, 0.62, steel_dark,
          rot=(math.pi / 2, 0, 0), vertices=20)
    C.cyl("BoomJointCap", tuple(p + Vector((0, -0.34, 0))), 0.17, 0.08, steel,
          rot=(math.pi / 2, 0, 0), vertices=14)
# camera arm + work light on the boom (operator's eyes inside the vessel)
tip = boom_pts[-1]
seg("CamArm", tuple(boom_pts[-2] + Vector((0, -0.25, 0.3))),
    tuple(tip + Vector((-0.55, -0.55, 0.55))), 0.06, steel_dark, vertices=10)
C.box("BoomCam", tuple(tip + Vector((-0.62, -0.62, 0.6))), (0.3, 0.2, 0.2),
      dark, rot=(-0.4, 0, 0.6), bevel_w=0.03)
C.cyl("BoomCamLens", tuple(tip + Vector((-0.72, -0.74, 0.56))), 0.06, 0.08,
      screen, rot=(math.pi / 2.4, 0, 0.6), vertices=12)
C.box("BoomLamp", tuple(tip + Vector((0.15, -0.45, 0.42))), (0.34, 0.1, 0.2),
      lamp_mat, rot=(-0.5, 0, 0))

# ---------------------------------------------------------------- MASCOT dual arms holding the removed tile
shoulder_bar = tip + Vector((-0.18, -0.05, 0.12))
beam("MascotTorso", tuple(tip), tuple(shoulder_bar), 0.5, 0.42, arm_blue)
C.box("MascotChest", tuple(shoulder_bar + Vector((-0.12, 0, 0.05))),
      (0.42, 0.72, 0.62), arm_mat, rot=(0, 0, 0.35), bevel_w=0.05)
C.sphere("MascotHeadCam", tuple(shoulder_bar + Vector((-0.28, 0, 0.48))),
         0.14, dark, segments=14)
C.cyl("MascotEye", tuple(shoulder_bar + Vector((-0.38, -0.08, 0.46))),
      0.05, 0.07, screen, rot=(0, 0, math.pi / 2), vertices=12)
# the tile being pulled off the wall (gap left in the tile row at a=0.85)
tile_a = 0.85
tile_home = Vector((CX + (R - 1.04) * math.cos(tile_a), VY + 0.02,
                    CZ + (R - 1.04) * math.sin(tile_a)))
tile_pos = tile_home + Vector((-0.48, -0.38, -0.34))
tile_obj = C.box("RemovedTile", tuple(tile_pos), (0.72, 0.18, 0.95), tile_hot,
                 rot=(0, 0, 0.45), bevel_w=0.02)
for bx, bz in ((-0.12, 0.16), (0.12, 0.16), (-0.12, -0.16), (0.12, -0.16)):
    C.cyl("TileBolt", tuple(tile_pos + Vector((bx, -0.33, bz))), 0.035, 0.07,
          dark, rot=(math.pi / 2, 0, 0), vertices=8)
# two 7-DoF slave arms reaching to the tile edges
for side, sy in enumerate((-0.34, 0.34)):
    sh = shoulder_bar + Vector((-0.22, sy, 0.22))
    el = sh + Vector((-0.42, sy * 0.55, -0.30))
    wr = tile_pos + Vector((0.22, sy * 0.95, 0.05))
    C.sphere("MascotShoulder", tuple(sh), 0.13, arm_blue, segments=14)
    seg("MascotUpper", tuple(sh), tuple(el), 0.11, arm_mat, vertices=12)
    C.sphere("MascotElbow", tuple(el), 0.105, arm_blue, segments=14)
    seg("MascotFore", tuple(el), tuple(wr), 0.09, arm_mat, vertices=12)
    C.sphere("MascotWrist", tuple(wr), 0.085, steel_dark, segments=12)
    for f in (-1, 1):
        seg("MascotFinger", tuple(wr),
            tuple(tile_pos + Vector((0.05, sy * 0.95 + f * 0.05, f * 0.14))),
            0.028, steel, vertices=8)
# activated dust motes drifting in the channel
for i in range(34):
    a = random.uniform(0, 2 * math.pi)
    rr = random.uniform(R - 1.55, R - 0.95)
    C.sphere("Dust", (CX + rr * math.cos(a), VY + random.uniform(-0.25, 0.8),
                      CZ + rr * math.sin(a)),
             random.uniform(0.02, 0.045), dust_mat, segments=8)

# ---------------------------------------------------------------- barrier + operator console (outside, safe side)
for i in range(22):
    C.box("FloorStripe", (-7.4 + i * 0.7, -1.55, 0.015), (0.38, 0.2, 0.03),
          yellow_mat if i % 2 == 0 else dark)
for bx in (-6.8, -3.4, 0.0, 3.4, 6.8):
    C.cyl("BarrierPost", (bx, -1.55, 0.55), 0.05, 1.1, yellow_mat, vertices=8)
C.box("BarrierRail", (0, -1.55, 1.08), (14.0, 0.05, 0.07), red_mat)
for bx in (-5.1, 1.7):
    C.box("RadSign", (bx, -1.62, 0.78), (0.8, 0.04, 0.55), yellow_mat)
    C.cyl("RadDisc", (bx, -1.66, 0.82), 0.13, 0.03, dark,
          rot=(math.pi / 2, 0, 0), vertices=18)
# console desk with three monitors and the master dual arms
DX, DY = -4.55, -3.55
C.box("Desk", (DX, DY, 0.78), (2.7, 0.95, 0.1), steel_dark, bevel_w=0.03)
for lx in (-1.2, 1.2):
    C.box("DeskLeg", (DX + lx, DY, 0.38), (0.12, 0.8, 0.76), dark)
for i, mx in enumerate((-0.88, 0.0, 0.88)):
    C.box("Monitor", (DX + mx, DY + 0.32, 1.52), (0.82, 0.07, 0.56), dark,
          rot=(-0.14, 0, 0), bevel_w=0.02)
    C.box("MonitorScreen", (DX + mx, DY + 0.27, 1.52), (0.74, 0.04, 0.48),
          screen2 if i == 1 else screen, rot=(-0.14, 0, 0))
    seg("MonitorStand", (DX + mx, DY + 0.34, 0.83), (DX + mx, DY + 0.34, 1.26),
        0.04, dark, vertices=8)
C.box("Keyboard", (DX, DY - 0.18, 0.86), (0.95, 0.34, 0.045), dark,
      rot=(0.1, 0, 0))
C.cyl("DeskEStop", (DX + 1.12, DY - 0.25, 0.9), 0.07, 0.07, red_mat, vertices=14)
# master arms on the desk, mirroring the slave arms in the vessel
for sy in (-0.42, 0.42):
    base = Vector((DX + sy, DY - 0.05, 0.86))
    C.cyl("MasterBase", tuple(base + Vector((0, 0, 0.07))), 0.13, 0.14,
          arm_blue, vertices=16)
    el = base + Vector((sy * 0.35, 0.3, 0.42))
    hd = el + Vector((-sy * 0.3, 0.34, -0.12))
    seg("MasterUpper", tuple(base + Vector((0, 0, 0.14))), tuple(el), 0.05,
        arm_mat, vertices=10)
    C.sphere("MasterElbow", tuple(el), 0.065, arm_blue, segments=12)
    seg("MasterFore", tuple(el), tuple(hd), 0.042, arm_mat, vertices=10)
    C.sphere("MasterGrip", tuple(hd), 0.06, dark, segments=12)
# operator standing at the console, hands on the master grips
OX, OY = DX, DY - 0.95
for lx in (-0.16, 0.16):
    seg("OpLeg", (OX + lx, OY, 0.92), (OX + lx, OY + 0.04, 0.06), 0.09, navy,
        vertices=10)
    C.box("OpBoot", (OX + lx, OY + 0.1, 0.06), (0.16, 0.34, 0.12), dark)
C.box("OpTorso", (OX, OY, 1.34), (0.56, 0.34, 0.8), shirt, bevel_w=0.08)
C.sphere("OpHead", (OX, OY + 0.02, 1.97), 0.165, skin)
hair = C.sphere("OpHair", (OX, OY - 0.03, 2.04), 0.17, dark)
hair.scale = (1.0, 1.0, 0.78)
for sx in (-0.34, 0.34):
    seg("OpArm", (OX + sx, OY + 0.05, 1.6),
        (DX + sx * 1.25, DY + 0.55, 1.18), 0.075, shirt, vertices=10)
    C.sphere("OpHand", (DX + sx * 1.25, DY + 0.57, 1.17), 0.07, skin,
             segments=10)
# second console / training rig hint on the right foreground
C.box("SideCabinet", (5.9, -3.4, 0.95), (1.5, 0.8, 1.9), steel_dark, bevel_w=0.04)
C.box("CabinetScreen", (5.9, -3.83, 1.35), (1.15, 0.04, 0.7), screen)
for i in range(4):
    C.sphere("CabinetLamp", (5.45 + i * 0.3, -3.83, 0.72), 0.045,
             beacon if i == 0 else screen, segments=10)

# ---------------------------------------------------------------- lights/camera
C.point_light("HallLight1", (-4.0, -2.5, 7.6), color=(0.92, 0.94, 1.0),
              power=800, radius=0.9)
C.point_light("HallLight2", (4.5, -2.0, 7.4), color=(0.92, 0.94, 1.0),
              power=650, radius=0.9)
C.point_light("VesselLight", (CX + 0.4, VY - 1.6, CZ + 1.4),
              color=(1.0, 0.9, 0.74), power=900, radius=0.6)
C.point_light("TileLight", tuple(tile_pos + Vector((-0.7, -1.1, 0.5))),
              color=(1.0, 0.72, 0.42), power=180, radius=0.35)
C.point_light("ConsoleLight", (DX, DY - 1.4, 3.1), color=(0.85, 0.9, 1.0),
              power=170, radius=0.4)
C.point_light("BeaconLight", (CX + R + 0.5, VY - 1.2, CZ + 2.4),
              color=(1.0, 0.25, 0.1), power=120, radius=0.3)

C.set_camera((0.3, -15.6, 6.3), (0.1, 1.0, 2.85), lens=36, fstop=6.0,
             focus_loc=(CX + 0.6, VY, CZ + 0.6))

C.finish("tokamak", samples=96)
