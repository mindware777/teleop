"""Shared helpers for the Mindware teleop Blender scenes.

Each scene script does:
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    C.new_scene()
    ... build ...
    C.finish("foundry", samples=96)   # renders still; with --anim renders Eevee orbit frames

Run: blender -b --python scene.py [-- --anim]
"""
import math
import os
import sys

import bpy
from mathutils import Vector


# ------------------------------------------------------------------ scene setup
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    return scene


# ------------------------------------------------------------------ materials
ASSET_DIR = os.path.expanduser("~/workspace/blender-assets")


def _load_image(path, non_color=False):
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        img.colorspace_settings.name = 'Non-Color'
    return img


def tex_pbr(name, slug, repeat=4.0, metallic=0.0, normal_strength=1.0,
            tint=(1.0, 1.0, 1.0), rough_scale=1.0):
    """Principled PBR material from a Poly Haven texture set
    (diff / rough / nor_gl, 1k JPG). Generated coords, tiled `repeat` times.
    `tint` multiplies the diffuse color (use it to darken/recolor one use of
    a shared texture)."""
    base = os.path.join(ASSET_DIR, "textures", slug)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metallic
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (repeat, repeat, repeat)
    nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    diff = nt.nodes.new("ShaderNodeTexImage")
    diff.image = _load_image(os.path.join(base, "%s_diff_1k.jpg" % slug))
    nt.links.new(mapping.outputs["Vector"], diff.inputs["Vector"])
    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.0
        mix.inputs[1].default_value = (*tint, 1.0)
        nt.links.new(diff.outputs["Color"], mix.inputs[2])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeTexImage")
    rough.image = _load_image(os.path.join(base, "%s_rough_1k.jpg" % slug),
                              non_color=True)
    nt.links.new(mapping.outputs["Vector"], rough.inputs["Vector"])
    if rough_scale != 1.0:
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[1].position = max(0.05, min(1.0, rough_scale))
        nt.links.new(rough.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        nt.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = _load_image(os.path.join(base, "%s_nor_gl_1k.jpg" % slug),
                            non_color=True)
    nt.links.new(mapping.outputs["Vector"], nor.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_strength
    nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def pbr(name, color, metallic=0.0, roughness=0.6, noise=0.0, noise_scale=5.0,
        bump=0.0, emission=None, emission_strength=0.0):
    """Principled PBR material with optional procedural noise variation.

    NOTE (glTF): the base color must stay a plain socket value. Routing it
    through a MixRGB/noise chain makes the glTF exporter drop the base
    color entirely (material comes out white in viewers), so `noise` no
    longer varies the color — it is kept in the signature for compatibility
    and ignored unless `bump` is set, in which case the noise drives the
    bump map only."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump > 0.0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise_tex = nt.nodes.new("ShaderNodeTexNoise")
        noise_tex.inputs["Scale"].default_value = noise_scale
        noise_tex.inputs["Detail"].default_value = 2.5
        noise_tex.inputs["Roughness"].default_value = 0.7
        nt.links.new(tex_coord.outputs["Generated"], noise_tex.inputs["Vector"])
        bump_node = nt.nodes.new("ShaderNodeBump")
        bump_node.inputs["Strength"].default_value = bump
        bump_node.inputs["Distance"].default_value = 0.05
        nt.links.new(noise_tex.outputs["Fac"], bump_node.inputs["Height"])
        nt.links.new(bump_node.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def wood_oak(name="WoodOak"):
    """Procedural light-oak wood with grain."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.45
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (3.0, 0.6, 0.6)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 6.0
    wave.inputs["Distortion"].default_value = 8.0
    wave.inputs["Detail"].default_value = 4.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.62, 0.44, 0.24, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.85, 0.66, 0.42, 1)
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[0].default_value = 0.35
    nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[1])
    nt.links.new(noise.outputs["Fac"], mix.inputs[2])
    nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(wave.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


# ------------------------------------------------------------------ geometry
def _bevel(obj, width=0.03, segments=2):
    if width > 0:
        mod = obj.modifiers.new(name="Bevel", type='BEVEL')
        mod.width = width
        mod.segments = segments
        mod.limit_method = 'ANGLE'
    return obj


def box(name, loc, dims, mat, rot=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return _bevel(obj, bevel_w)


def cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), bevel_w=0.0, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        vertices=vertices, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return _bevel(obj, bevel_w)


def sphere(name, loc, radius, mat, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                         segments=segments, ring_count=max(8, segments // 2))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def cone(name, loc, r1, depth, mat, rot=(0, 0, 0), vertices=16):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=0.0, depth=depth,
                                    vertices=vertices, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def torus(name, loc, major, minor, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=32, minor_segments=10,
                                     location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def plane(name, loc, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def empty(name, loc):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    return obj


# ------------------------------------------------------------------ lights / world
def set_hdri(filename, strength=1.0, rotation=0.0):
    """World environment from a Poly Haven HDRI EXR in ~/workspace/blender-assets/hdris/."""
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (0, 0, math.radians(rotation))
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(
        os.path.join(ASSET_DIR, "hdris", filename), check_existing=True)
    nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return world


def set_world(color=(0.02, 0.02, 0.02), strength=1.0):
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    return world


def set_sky(turbidity=6.0, sun_elevation=25.0, sun_rotation=0.0, strength=1.0):
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'NISHITA'
    sky.turbidity = turbidity
    sky.sun_elevation = math.radians(sun_elevation)
    sky.sun_rotation = math.radians(sun_rotation)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return world


def point_light(name, loc, color=(1, 1, 1), power=300.0, radius=0.2):
    data = bpy.data.lights.new(name, type='POINT')
    data.color = color
    data.energy = power
    data.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    return obj


def area_light(name, loc, rot, size, power=500.0, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, type='AREA')
    data.shape = 'RECTANGLE'
    data.size = size
    data.size_y = size
    data.energy = power
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def sun_light(name, rot, energy=3.0, color=(1, 1, 1), angle=5.0):
    data = bpy.data.lights.new(name, type='SUN')
    data.energy = energy
    data.color = color
    data.angle = math.radians(angle)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = rot
    return obj


# ------------------------------------------------------------------ camera
def set_camera(loc, target, lens=50.0, fstop=None, focus_loc=None):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = fstop
        if focus_loc is not None:
            focus = empty("Focus", focus_loc)
            cam_data.dof.focus_object = focus
    return cam


# ------------------------------------------------------------------ render
def _is_anim():
    return "--anim" in sys.argv


def _is_export():
    return "--export" in sys.argv


def setup_cycles(samples=96, res=(1280, 720)):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.use_adaptive_sampling = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    try:
        scene.cycles.tile_size = 64
        scene.cycles.use_auto_tile = False
    except Exception:
        pass
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.film_transparent = False


def setup_eevee(res=(1280, 720)):
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    try:
        scene.eevee.taa_render_samples = 32
    except Exception:
        pass
    try:
        scene.eevee.use_soft_shadows = True
    except Exception:
        pass


def finish(name, samples=96):
    """Render the still, or (with --anim) an Eevee orbit clip frame sequence,
    or (with --export) a glTF binary (.glb) of the same scene for the web
    interactive viewer."""
    scene = bpy.context.scene
    if _is_export():
        out_dir = os.path.expanduser("~/workspace/teleop-site/models")
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "%s.glb" % name)
        print("EXPORT: exporting %s" % path)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB',
                                   export_apply=True, export_lights=True,
                                   export_cameras=True)
        print("EXPORT_DONE: %s" % path)
        return
    out_dir = os.path.expanduser("~/workspace/teleop-site/renders")
    os.makedirs(out_dir, exist_ok=True)
    if _is_anim():
        setup_eevee()
        cam = scene.camera
        center = Vector((0.0, 0.0, 1.0))
        radius = 9.0
        height = 3.0
        frames_dir = "/tmp/frames_%s" % name
        os.makedirs(frames_dir, exist_ok=True)
        scene.frame_start = 1
        scene.frame_end = 72
        scene.render.filepath = os.path.join(frames_dir, "frame_####.png")
        for f in range(1, 73):
            ang = 2 * math.pi * (f - 1) / 72
            loc = (center.x + radius * math.cos(ang),
                   center.y + radius * math.sin(ang),
                   height)
            cam.location = loc
            direction = center - Vector(loc)
            cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
            cam.keyframe_insert(data_path="location", frame=f)
            cam.keyframe_insert(data_path="rotation_euler", frame=f)
        print("ANIM: rendering 72 frames to %s" % frames_dir)
        bpy.ops.render.render(animation=True)
        print("ANIM_DONE: %s" % frames_dir)
    else:
        setup_cycles(samples=samples)
        scene.render.filepath = os.path.join(out_dir, "%s.png" % name)
        print("STILL: rendering %s" % scene.render.filepath)
        bpy.ops.render.render(write_still=True)
        print("STILL_DONE: %s" % scene.render.filepath)
