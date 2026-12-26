"""仅在独立 Blender 进程内运行。Never reset a user's open scene."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


def rgb(value):
    # sRGB → linear. 灯光与材质在同一线性空间计算。
    def channel(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return tuple(channel(c) for c in value)


def aim(obj, target, roll=0):
    q = (Vector(target) - obj.location).to_track_quat("-Z", "Y")
    obj.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(roll))).to_euler()


def material(m):
    """共享相同节点树。顶面用生成坐标的 XY 分量，避免依赖默认 UV 展开方向。"""
    key = json.dumps(m, sort_keys=True)
    if key in cache:
        return cache[key]
    mat = bpy.data.materials.new("Surface")
    cache[key] = mat
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bsdf = nodes.get("Principled BSDF")
    for socket, field in [
        ("Metallic", "metallic"),
        ("Roughness", "roughness"),
        ("IOR", "ior"),
        ("Specular IOR Level", "specular"),
        ("Transmission Weight", "transmission"),
        ("Alpha", "alpha"),
    ]:
        bsdf.inputs[socket].default_value = m[field]
    base = (*rgb(m["color"]), 1)
    bsdf.inputs["Base Color"].default_value = base

    def node(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    coords = node("TexCoord", -1360, 0)
    color = None
    if m["texture"]:
        img = node("TexImage", -1090, 560)
        img.image = bpy.data.images.load(m["texture"], check_existing=True)
        img.extension = "EXTEND"
        link(coords.outputs["Generated"], img.inputs["Vector"])
        mix = node("MixRGB", -660, 480)
        mix.inputs[1].default_value = base
        link(img.outputs["Alpha"], mix.inputs[0])
        link(img.outputs["Color"], mix.inputs[2])
        color = mix.outputs[0]
    if m["variation"] or m["bump"] or m["pores"]:
        noise = node("TexNoise", -1070, 40)
        noise.inputs["Scale"].default_value = m["grain"]
        noise.inputs["Detail"].default_value = m["detail"]
        noise.inputs["Roughness"].default_value = 0.72
        link(coords.outputs["Object"], noise.inputs["Vector"])
        height = noise.outputs["Fac"]
        if m["pores"]:
            cells = node("TexVoronoi", -1080, -350)
            cells.inputs["Scale"].default_value = m["grain"] * 0.52
            link(coords.outputs["Object"], cells.inputs["Vector"])
            pits = node("ValToRGB", -820, -380)
            pits.color_ramp.elements[0].position = 0.12 * m["pores"]
            pits.color_ramp.elements[1].position = 0.32 * m["pores"]
            link(cells.outputs["Distance"], pits.inputs[0])
            product = node("Math", -525, -230)
            product.operation = "MULTIPLY"
            link(pits.outputs[0], product.inputs[0])
            link(height, product.inputs[1])
            height = product.outputs[0]
        if m["variation"]:
            ramp = node("ValToRGB", -430, 140)
            for e, pos, val in zip(ramp.color_ramp.elements, (0.27, 0.73), (0.18, 1.82)):
                e.position = pos
                e.color = (val, val, val, 1)
            link(height, ramp.inputs[0])
            mix = node("MixRGB", -100, 380)
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = m["variation"]
            mix.inputs[1].default_value = base
            if color is not None:
                link(color, mix.inputs[1])
            link(ramp.outputs[0], mix.inputs[2])
            color = mix.outputs[0]
        if m["bump"]:
            bump = node("Bump", -95, -220)
            bump.inputs["Strength"].default_value = m["bump"]
            bump.inputs["Distance"].default_value = 0.85 / m["grain"]
            link(height, bump.inputs["Height"])
            link(bump.outputs[0], bsdf.inputs["Normal"])
    if color is not None:
        link(color, bsdf.inputs["Base Color"])
    return mat


def make(b):
    data = b["data"]
    if b["kind"] == "mesh":
        geom = bpy.data.meshes.new("Geometry")
        geom.from_pydata(data["vertices"], [], data["faces"])
        geom.update()
        obj = bpy.data.objects.new("Mesh", geom)
        scene.collection.objects.link(obj)
    else:
        if b["kind"] == "box":
            bpy.ops.mesh.primitive_cube_add(size=1)
            bpy.context.object.dimensions = data["size"]
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        elif b["kind"] == "cylinder":
            bpy.ops.mesh.primitive_cone_add(
                vertices=data["sides"], radius1=data["radius"], radius2=data["end_radius"], depth=data["height"]
            )
        elif b["kind"] == "sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=data["sides"], ring_count=data["rings"], radius=data["radius"]
            )
        obj = bpy.context.object
    obj.location = b["center"]
    obj.rotation_euler = tuple(map(math.radians, b["rotation"]))
    obj.name = b["name"] or b["kind"]
    obj.data.materials.append(material(b["material"]))
    if b["top"]:
        obj.data.materials.append(material(b["top"]))
    for face in obj.data.polygons:
        face.use_smooth = b["smooth"] or (b["kind"] == "cylinder" and abs(face.normal.z) < 0.99)
        if b["top"] and face.normal.z > 0.999:
            face.material_index = 1
    for op, tool in b["cuts"]:
        cutter = make(tool)
        cutter.hide_render = True
        cutter.display_type = "WIRE"
        mod = obj.modifiers.new("Cut", "BOOLEAN")
        mod.operation = op.upper()
        mod.object = cutter
    if b["bevel"]:
        bevel = obj.modifiers.new("Edge", "BEVEL")
        bevel.width = b["bevel"]
        bevel.segments = b["segments"]
        bevel.harden_normals = True
        obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return obj


def render(root):
    global scene, cache
    cfg = json.loads((root / "job.json").read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cache = {}
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = cfg["threads"]
    scene.cycles.samples = cfg["samples"]
    scene.cycles.seed = cfg["seed"]
    scene.cycles.max_bounces = cfg["bounces"]
    scene.cycles.use_denoising = cfg["denoise"]
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = cfg["threshold"]
    scene.render.resolution_percentage = 100
    w, h = cfg["size"]
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.film_transparent = cfg["transparent"]
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = cfg["exposure"]
    world = bpy.data.worlds.new("Studio")
    scene.world = world
    world.use_nodes = True
    env = world.node_tree.nodes.get("Background")
    env.inputs[0].default_value = (*rgb(cfg["ambient_color"]), 1)
    env.inputs[1].default_value = cfg["ambient"]
    for b in cfg["bodies"]:
        make(b)
    if cfg["floor"] is not None:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, cfg["floor"]))
        floor = bpy.context.object
        floor.is_shadow_catcher = cfg["transparent"]
        floor.data.materials.append(material(cfg["ground"]))
    for l in cfg["lights"]:
        bpy.ops.object.light_add(type=l["kind"].upper(), location=l["position"])
        lamp = bpy.context.object
        aim(lamp, l["target"])
        data = lamp.data
        data.energy = l["power"]
        data.color = rgb(l["color"])
        data.use_shadow = l["shadows"]
        if l["kind"] == "area":
            data.shape = "DISK"
            data.size = l["size"]
        elif l["kind"] == "sun":
            data.angle = math.radians(l["angle"])
        else:
            data.shadow_soft_size = l["size"]
            if l["kind"] == "spot":
                data.spot_size = math.radians(l["angle"])
                data.spot_blend = l["blend"]
    c = cfg["camera"]
    bpy.ops.object.camera_add(location=c["position"])
    cam = bpy.context.object
    scene.camera = cam
    aim(cam, c["target"], c["roll"])
    cam.data.type = "ORTHO" if c["projection"] == "ortho" else "PERSP"
    cam.data.ortho_scale = c["scale"]
    cam.data.lens = c["lens"]
    cam.data.shift_x, cam.data.shift_y = c["shift"]
    cam.data.clip_start, cam.data.clip_end = c["clip"]
    if c["fstop"]:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = c["fstop"]
        cam.data.dof.focus_distance = (cam.location - Vector(c["target"])).length
    # 保存真实相机矩阵，后续添加标注无需再次渲染。World to clip space.
    bpy.context.view_layer.update()
    matrix = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=w, y=h) @ cam.matrix_world.inverted()
    (root / "projection.json").write_text(json.dumps([list(row) for row in matrix]))
    if cfg["blend"]:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(root / "scene.blend"))
    scene.render.filepath = str(root / "frame.png")
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(Path(sys.argv[-1]))
