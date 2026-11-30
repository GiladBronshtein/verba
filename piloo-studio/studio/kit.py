"""Building blocks. Every shape in the show is made from these.

Rules the kit enforces:
  * every object gets exactly one palette material (see style.PALETTE)
  * everything is smooth, round and matte
  * no text objects, no image textures
"""
import math

import bmesh
import bpy
from mathutils import Vector

from . import style

# ------------------------------------------------------------------ scene


def reset_scene():
    """Empty the file completely and return a clean scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        import addon_utils
        addon_utils.enable("cycles")
    except Exception:
        pass
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = "BEZIER"
    prefs.keyframe_new_handle_type = "AUTO_CLAMPED"
    return bpy.context.scene


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.1
    ob.location = loc
    return link(ob, parent)


# -------------------------------------------------------------- materials

def material(name, glossy=False, emit=0.0):
    """Return the one shared material for a palette colour."""
    key = f"piloo.{name}" + (".gloss" if glossy else "") + (f".emit{emit:g}" if emit else "")
    mat = bpy.data.materials.get(key)
    if mat:
        return mat
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    rgba = style.colour(name)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = style.EYE_ROUGHNESS if glossy else style.CLAY_ROUGHNESS
    if "Sheen Weight" in bsdf.inputs and not glossy:
        bsdf.inputs["Sheen Weight"].default_value = style.CLAY_SHEEN
    if "Subsurface Weight" in bsdf.inputs and not glossy and not emit:
        bsdf.inputs["Subsurface Weight"].default_value = style.CLAY_SUBSURFACE
        bsdf.inputs["Subsurface Radius"].default_value = (0.08, 0.08, 0.08)
        bsdf.inputs["Subsurface Scale"].default_value = 1.0
    if emit:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emit
    mat.diffuse_color = rgba
    return mat


def paint(ob, colour, glossy=False, emit=0.0):
    ob.data.materials.clear()
    ob.data.materials.append(material(colour, glossy, emit))
    ob["piloo_colour"] = colour
    return ob


# ------------------------------------------------------------------ meshes

def _finish(name, bm, colour, parent, loc, smooth=True, glossy=False, emit=0.0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    link(ob, parent)
    paint(ob, colour, glossy, emit)
    return ob


def ball(name, radius, colour, parent=None, loc=(0, 0, 0), scale=(1, 1, 1),
         glossy=False, emit=0.0, segments=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments // 2, radius=radius)
    ob = _finish(name, bm, colour, parent, loc, glossy=glossy, emit=emit)
    ob.scale = scale
    return ob


def capsule(name, radius, length, colour, parent=None, loc=(0, 0, 0), segments=24):
    """Rounded stick along local Z, centred on its origin. length is tip to tip."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments // 2 + 1 - (segments // 2) % 2, radius=radius)
    half = max(0.0, length / 2 - radius)
    for v in bm.verts:
        v.co.z += half if v.co.z > 0 else -half
    return _finish(name, bm, colour, parent, loc)


def block(name, size, colour, parent=None, loc=(0, 0, 0), round_=0.18):
    """Soft rounded box. size is (x, y, z) or one number."""
    if isinstance(size, (int, float)):
        size = (size, size, size)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    ob = _finish(name, bm, colour, parent, loc)
    bev = ob.modifiers.new("soft", "BEVEL")
    bev.width = min(size) * round_
    bev.segments = 5
    return ob


def disc(name, radius, thickness, colour, parent=None, loc=(0, 0, 0), emit=0.0):
    """Pill-edged coin lying flat (axis = Z)."""
    ob = ball(name, radius, colour, parent, loc, emit=emit)
    ob.scale = (1, 1, thickness / (2 * radius))
    return ob


def cone(name, radius, height, colour, parent=None, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=radius, radius2=radius * 0.08, depth=height)
    ob = _finish(name, bm, colour, parent, loc)
    bev = ob.modifiers.new("soft", "BEVEL")
    bev.width = radius * 0.25
    bev.segments = 4
    bev.limit_method = "ANGLE"
    return ob


def tube(name, points, radius, colour, parent=None, loc=(0, 0, 0), closed=False,
         taper=None, emit=0.0):
    """Round tube through 3D points (smooth curve). Ends are rounded."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.resolution_u = 16
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (co[0], co[1], co[2], 1.0)
    sp.use_cyclic_u = closed
    sp.use_endpoint_u = not closed
    sp.order_u = min(4, len(points))
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    link(ob, parent)
    paint(ob, colour, emit=emit)
    if not closed:
        for i, co in ((0, points[0]), (1, points[-1])):
            ball(f"{name}.cap{i}", radius, colour, ob, co, emit=emit, segments=16)
    return ob


def ring(name, radius, thickness, colour, parent=None, loc=(0, 0, 0), start=0.0,
         end=2 * math.pi, plane="XZ", emit=0.0):
    """Circle or arc of round tube. Angles in radians, 0 = +X, counter-clockwise."""
    full = abs((end - start) - 2 * math.pi) < 1e-6
    n = 24 if full else max(6, int(abs(end - start) / (2 * math.pi) * 24) + 2)
    pts = []
    for i in range(n if full else n + 1):
        a = start + (end - start) * i / n
        c, s = math.cos(a) * radius, math.sin(a) * radius
        pts.append((c, 0, s) if plane == "XZ" else (c, s, 0))
    return tube(name, pts, thickness, colour, parent, loc, closed=full, emit=emit)


def star_mesh(name, radius, colour, parent=None, loc=(0, 0, 0), emit=0.0, points=5):
    """Chubby five-point star, facing -Y."""
    bm = bmesh.new()
    depth = radius * 0.42
    outer = []
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points
        r = radius if i % 2 == 0 else radius * 0.55
        outer.append((math.cos(a) * r, math.sin(a) * r))
    front = bm.verts.new((0, -depth, 0))
    back = bm.verts.new((0, depth, 0))
    rim = [bm.verts.new((x, 0, z)) for x, z in outer]
    for i in range(len(rim)):
        a, b = rim[i], rim[(i + 1) % len(rim)]
        bm.faces.new((front, b, a))
        bm.faces.new((back, a, b))
    ob = _finish(name, bm, colour, parent, loc, emit=emit)
    sub = ob.modifiers.new("round", "SUBSURF")
    sub.levels = sub.render_levels = 2
    return ob


# ----------------------------------------------------------------- helpers

def key(target, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(target, path)[index] = value
        else:
            setattr(target, path, value)
    target.keyframe_insert(path, frame=frame, index=index)


def children_recursive(ob):
    out = []
    for c in ob.children:
        out.append(c)
        out.extend(children_recursive(c))
    return out


def hill_z(x, y):
    """Height of the hill surface under (x, y). The top of the hill is z = 0."""
    r = style.HILL_RADIUS
    d2 = x * x + y * y
    return math.sqrt(max(0.0, r * r - d2)) - r


def vec(v):
    return Vector(v)
