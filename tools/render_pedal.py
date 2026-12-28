"""Blender 5.1: the 3D tabletop box on the butcher block, and its chicken-head knobs.

blender -b -P tools/render_pedal.py [-- --draft] [-- --desk | --plate | --knobs | --deck]   (no part = all)
Same route as Howlz / Junkz (handbook references/pedal-3d-process.md), desk as on Prismz. Positions are the print's own
pixels (face_paint.py, 400 x 550). Writes chassis/: desk.png, pedal.png (no live knobs), knobs/<name>_<frame>.png,
anchors.json.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

TOOLS = Path(__file__).resolve().parent
OUT = TOOLS / "chassis"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DRAFT = "--draft" in ARGS
PARTS = [a[2:] for a in ARGS if a in ("--desk", "--plate", "--knobs", "--deck")] or ["desk", "plate", "knobs", "deck"]
SW, SH = 1280, 628
W, L, H = 4.0, 5.5, 1.15                   # box, inches; 100 print pixels to the inch
KNOBS = {"deck": 85, "bias": 203, "enhance": 337, "head": 479}
COLUMNS = {"L": 73, "R": 327}
CONT, STEPS = 41, (-35, 0, 35)             # frames of a turning knob; the switch positions, degrees
DECK_STEPS = (15, -15, -45, 45)            # Master, Studio, Cassette, Bypass: the dial reads L P H, then off
PATCH = 116
TILT, DIST, LENS, SHIFT = math.radians(15), 25.6, 70, 0.3235


def srgb(c):
    return tuple(((v / 255.0) / 12.92) if v / 255.0 <= 0.04045 else (((v / 255.0) + 0.055) / 1.055) ** 2.4 for v in c)


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "METAL"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == backend
                s.cycles.device = "GPU"
                break
        except (TypeError, RuntimeError):
            continue
    s.render.use_persistent_data = True
    s.render.image_settings.color_mode = "RGBA"
    s.world = bpy.data.worlds.new("Dim studio")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.20, 0.19, 0.18, 1)
    bg.inputs[1].default_value = 0.45
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.view_settings.exposure = 0.02
    return s


def material(name, color, metal=0.0, rough=0.4, coat=0.0, spec=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if spec is not None:
        p.inputs["Specular IOR Level"].default_value = spec
    return m


def texture(nt, file, colour=True):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(OUT / file))
    if not colour:
        t.image.colorspace_settings.name = "Non-Color"
    t.extension = "EXTEND"
    t.interpolation = "Cubic"
    return t


def mapped(nt, loc, scale):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = loc
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def finish(o, name, mat, bevel=0.0, segments=5):
    o.name = name
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("Rolled edge", "BEVEL")
        b.width, b.segments = bevel, segments
        o.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def box(name, loc, dims, mat, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, mat, bevel)


def cyl(name, loc, r, h, mat, rot=(0, 0, 0), bevel=0.012, n=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    for f in o.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    return finish(o, name, mat, bevel)


def prism(name, pts, z0, z1, mat, bevel):
    n = len(pts)
    v = [(x, y, z) for z in (z0, z1) for x, y in pts]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return finish(o, name, mat, bevel)


def chicken_head(x, y, z, skirt, ink):
    """A pointer knob: a low round collar and the long tapered handle with its arrow inlay. Returns the turning root."""
    root = bpy.data.objects.new("knob", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, z)
    root.scale = (0.90, 0.88, 0.90)
    parts = [cyl("Skirt", (0, 0, 0.035), 0.335, 0.07, skirt, bevel=0.022),
             cyl("Hub", (0, 0, 0.11), 0.265, 0.09, skirt, bevel=0.03),
             prism("Handle", [(-.14, -.34), (-.09, -.395), (.09, -.395), (.14, -.34), (.125, .15), (.035, .46), (-.035, .46), (-.125, .15)],
                   0.09, 0.40, skirt, 0.055),
             prism("Arrow", [(-.014, .03), (.014, .03), (.014, .20), (.072, .235), (.0, .43), (-.072, .235), (-.014, .20)],
                   0.398, 0.406, ink, 0.0)]
    for p in parts:
        p.parent = root
    return root, [root] + parts


def area(name, loc, power, color, size, height, aim=(0, 0, 0.8)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = (Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler()
    o.data.energy, o.data.color, o.data.shape = power, color, "RECTANGLE"
    o.data.size, o.data.size_y = size, height


def lights():
    area("Key softbox", (-6.5, 3.5, 10), 950, (1.0, 0.95, 0.88), 6, 4)
    area("Front fill", (1.5, -9, 6), 260, (1.0, 0.98, 0.96), 8, 3)
    area("Right edge", (8, 1, 4), 330, (0.84, 0.91, 1.0), 3, 6)
    area("Back strip", (0, 9, 5), 300, (1.0, 0.90, 0.78), 9, 1.2)


def camera(s):
    target = Vector((0, -0.02, H * 0.6))
    bpy.ops.object.camera_add(location=target + Vector((0, -math.sin(TILT) * DIST, math.cos(TILT) * DIST)))
    cam = bpy.context.object
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.shift_x = LENS, SHIFT
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = SW, SH
    bpy.context.view_layer.update()
    return cam


def model(px, py):
    return (px - 200) / 100.0, (275 - py) / 100.0


def render(s, path):
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def pedal_scene(desk_only):
    s = start()
    cam = camera(s)
    lights()
    # the desk: butcher block, also the pedal's shadow catcher
    wood = material("Butcher block", (0.2, 0.1, 0.05), 0, 0.6, 0.10)
    nt = wood.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    TW, TH, TX = 18.0, 10.0, 3.9
    vec = mapped(nt, (0.5 - TX / TW, 0.5, 0), (1 / TW, 1 / TH, 1))
    alb, hgt = texture(nt, "desk_albedo.png"), texture(nt, "desk_height.png", False)
    for t in (alb, hgt):
        nt.links.new(vec, t.inputs["Vector"])
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.22, 0.012
    nt.links.new(hgt.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = 0.68, 0.50
    nt.links.new(hgt.outputs["Color"], rough.inputs["Value"])
    nt.links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    table = bpy.context.object
    table.scale = (TW, TH, 1)
    table.location.x = TX
    table.data.materials.append(wood)
    # Object coordinates of a unit plane run -0.5..0.5: bring them to inches first
    mp = vec.node
    mp.inputs["Scale"].default_value = (1, 1, 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    if desk_only:
        s.render.film_transparent = False
        s.render.image_settings.color_mode = "RGB"
        return s, cam
    table.is_shadow_catcher = True
    s.render.film_transparent = True

    cream = srgb((232, 230, 190))
    enamel = material("Cream enamel", cream, 0.0, 0.36, 0.55)
    nt = enamel.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    pic = texture(nt, "print.png")
    nt.links.new(mapped(nt, (0.5, 0.5, 0), (1 / W, 1 / L, 1)), pic.inputs["Vector"])
    geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    top = nt.nodes.new("ShaderNodeMapRange")
    top.inputs["From Min"].default_value, top.inputs["From Max"].default_value = 0.55, 0.90
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*cream, 1)
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], top.inputs["Value"])
    nt.links.new(top.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(pic.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    noise, orange = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value = 26
    orange.inputs["Strength"].default_value, orange.inputs["Distance"].default_value = 0.10, 0.02
    nt.links.new(noise.outputs["Fac"], orange.inputs["Height"])
    nt.links.new(orange.outputs["Normal"], bsdf.inputs["Normal"])

    chrome = material("Chrome", (0.82, 0.82, 0.82), 1.0, 0.09)
    nickel = material("Satin nickel", (0.60, 0.59, 0.55), 1.0, 0.30)
    black = material("Black plastic", (0.012, 0.011, 0.01), 0.0, 0.45)
    box("Die-cast box", (0, 0, H / 2 + 0.03), (W, L, H), enamel, 0.16)
    box("Base plate", (0, 0, 0.035), (W - 0.06, L - 0.06, 0.07), black, 0.015)
    top_z = H + 0.03
    for px in (19, 381):
        for py in (19, 531):
            x, y = model(px, py)
            cyl("Screw", (x, y, top_z + 0.018), 0.085, 0.036, chrome, bevel=0.016, n=48)
            for rot in (0.0, math.pi / 2):
                b = box("Screw slot", (x, y, top_z + 0.037), (0.11, 0.022, 0.014), black, 0.002)
                b.rotation_euler.z = rot + 0.6
    for px in COLUMNS.values():
        for py in KNOBS.values():
            x, y = model(px, py)
            cyl("Pot washer", (x, y, top_z + 0.008), 0.285, 0.016, nickel, bevel=0.004)
    for side in (-1, 1):
        for y in (1.55, 0.55):
            face, rot = side * W / 2, (0, math.pi / 2, 0)
            cyl("Jack washer", (face + side * 0.008, y, 0.62), 0.235, 0.016, black, rot, 0.004)
            cyl("Jack nut", (face + side * 0.045, y, 0.62), 0.205, 0.055, chrome, rot, 0.012, 6)
            cyl("Jack sleeve", (face + side * 0.100, y, 0.62), 0.145, 0.065, nickel, rot, 0.012)
            cyl("Jack bore", (face + side * 0.134, y, 0.62), 0.095, 0.004, black, rot, 0)
    return s, cam


def knob_materials(cap):
    if cap == "cream":
        return material("Ivory", srgb((236, 232, 208)), 0, .18, .5), material("Black ink", srgb((18, 15, 12)), 0, .4)
    return (material("Bakelite", srgb((15, 13, 16)), 0, .14, .45, .4),
            material("White ink", srgb((250, 247, 232)), 0, .35))


if "desk" in PARTS:
    s, cam = pedal_scene(True)
    s.cycles.samples = 24 if DRAFT else 180
    render(s, OUT / "desk.png")

if "plate" in PARTS or "knobs" in PARTS:
    s, cam = pedal_scene(False)

    def pixel(p):
        v = world_to_camera_view(s, cam, Vector(p))
        return [round(SW * v.x, 2), round(SH * (1 - v.y), 2)]

    layout = {"knobs": {}}
    for name, py in KNOBS.items():
        for tag, px in COLUMNS.items():
            c = pixel((*model(px, py), H + 0.03 + 0.22))
            layout["knobs"][name + tag] = [round(c[0]) - PATCH // 2, round(c[1]) - PATCH // 2]
    corners = [pixel((sx * W / 2, sy * L / 2, z)) for sx in (-1, 1) for sy in (-1, 1) for z in (0, H + 0.03)]
    layout["box"] = [min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners)]
    layout["patch"] = PATCH
    print("BOX", layout["box"])
    (OUT / "anchors.json").write_text(json.dumps(layout, indent=1) + "\n")
    if "plate" in PARTS:
        s.cycles.samples = 24 if DRAFT else 220
        render(s, OUT / "pedal.png")
    if "knobs" in PARTS:
        (OUT / "knobs").mkdir(exist_ok=True)
        skirt, ink = knob_materials("black")
        s.cycles.samples = 16 if DRAFT else 64
        s.render.use_border = s.render.use_crop_to_border = True
        for name, py in KNOBS.items():
            angles = DECK_STEPS if name == "deck" else STEPS if name == "head" else [-135 + 270 * i / (CONT - 1) for i in range(CONT)]
            for tag, px in COLUMNS.items():
                x, y = model(px, py)
                root, parts = chicken_head(x, y, H + 0.046, skirt, ink)
                x0, y0 = layout["knobs"][name + tag]
                s.render.border_min_x, s.render.border_max_x = (x0 + .01) / SW, (x0 + PATCH + .01) / SW
                s.render.border_min_y, s.render.border_max_y = (SH - y0 - PATCH + .01) / SH, (SH - y0 + .01) / SH
                for k, a in enumerate(angles):
                    root.rotation_euler.z = -math.radians(a)
                    render(s, OUT / "knobs" / ("%s%s_%02d.png" % (name, tag, k)))
                for p in parts:
                    bpy.data.objects.remove(p, do_unlink=True)

if "deck" in PARTS:
    (OUT / "knobs").mkdir(exist_ok=True)
    for cap in ("black", "cream"):
        s = start()
        lights()
        bpy.ops.object.camera_add(location=(0, -math.sin(TILT) * 20, math.cos(TILT) * 20), rotation=(TILT, 0, 0))
        s.camera = bpy.context.object
        s.camera.data.type = "ORTHO"
        s.camera.data.ortho_scale = 1.24
        s.render.resolution_x = s.render.resolution_y = 88
        s.render.film_transparent = True
        s.cycles.samples = 16 if DRAFT else 96
        bpy.ops.mesh.primitive_plane_add(size=6)
        bpy.context.object.is_shadow_catcher = True
        root, parts = chicken_head(0, 0, 0.01, *knob_materials(cap))
        for k in range(CONT):
            root.rotation_euler.z = -math.radians(-135 + 270 * k / (CONT - 1))
            render(s, OUT / "knobs" / ("deck_%s_%02d.png" % (cap, k)))
