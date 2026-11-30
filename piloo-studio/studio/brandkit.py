"""Brand images, rendered from the same model and palette as the show, so the
channel art can never drift from the episodes. Re-run after any style change:

    tools/piloo.py brand      avatar, banner, watermark, logos
    tools/piloo.py sheet      Piloo model sheet (every face and key pose)
    tools/piloo.py props      prop sheet
"""
import math
import os

import bpy

from . import kit, logo, stage, style
from .character import FACES, Piloo
from .props import BUILDERS, Prop

D = math.radians


def _flat_world(colour, strength=1.0):
    """Flat backdrop for the camera; neutral soft light for everything else,
    so the backdrop never tints Piloo."""
    world = bpy.data.worlds.new("piloo.flat")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    path = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.9, 0.9, 0.92, 1.0)
    mix.inputs["B"].default_value = style.colour(colour)
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = world


def _lights():
    sun = bpy.data.lights.new("key", "SUN")
    sun.energy, sun.angle = 3.4, D(20)
    ob = bpy.data.objects.new("key", sun)
    ob.rotation_euler = (D(52), 0, D(-38))
    kit.link(ob)
    rim = bpy.data.lights.new("rim", "AREA")
    rim.energy, rim.size = 160, 6
    ro = bpy.data.objects.new("rim", rim)
    ro.location, ro.rotation_euler = (2.5, 6, 5), (D(-58), 0, D(160))
    kit.link(ro)


def _camera(loc, target, lens=50):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.clip_end = 400
    ob = bpy.data.objects.new("cam", cam)
    ob.location = loc
    kit.link(ob)
    tgt = kit.empty("cam.target", loc=target)
    con = ob.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    bpy.context.scene.camera = ob
    return ob


def _shoot(path, w, h, samples=96, transparent=False, frame=13):
    scene = stage.setup_render("final", transparent)
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.cycles.samples = samples
    scene.frame_set(frame)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[piloo] wrote", path, flush=True)


def _portrait(face="happy"):
    p = Piloo()
    p.face(0, face, 0)
    p.to(0, 0, head_tilt=-5)
    return p


def brand_assets(folder, only=None):
    os.makedirs(folder, exist_ok=True)

    def want(name):
        return only is None or name in only.split(",")

    # avatar: Piloo's face, front, on coral. Reads at 24 px.
    for name, bg in (("avatar", "coral"), ("avatar-alt-cream", "cream")):
        if want(name):
            kit.reset_scene()
            _flat_world(bg)
            _lights()
            _portrait("happy")
            _camera((0.0, -6.2, 1.04), (0.0, -0.2, 1.0), lens=128)
            _shoot(os.path.join(folder, f"{name}.png"), 800, 800)

    # watermark: the same head, no background (YouTube shows it at 150 px)
    if want("watermark"):
        kit.reset_scene()
        _flat_world("cloud")
        _lights()
        _portrait("happy")
        _camera((0.0, -6.2, 1.04), (0.0, -0.2, 1.0), lens=128)
        _shoot(os.path.join(folder, "watermark.png"), 150, 150, samples=192, transparent=True)

    # logo: clay wordmark, transparent, plus a version on the day sky
    if want("logo"):
        kit.reset_scene()
        _flat_world("cloud")
        _lights()
        logo.wordmark(loc=(-logo.WIDTH / 2, 0, -0.71))
        _camera((0, -14, 0), (0, 0, 0), lens=85)
        _shoot(os.path.join(folder, "logo.png"), 1600, 800, transparent=True)

    # banner: 2560 x 1440. Logo and Piloo sit inside the 1546 x 423 safe area
    # in the middle; everything else is sky and hill that TVs may show.
    if want("banner"):
        kit.reset_scene()
        stage.build_set("day")
        logo.wordmark(loc=(-2.55, 0.6, 0.22), size=0.8)
        p = Piloo(at=(1.55, 0.0), facing=-18)
        p.face(0, "joy", 0)
        p.trunk(0, "up", 0)
        Prop("tree", (-6.6, 2.5), size=1.25)
        Prop("star", (4.4, 1.5, 2.5), face=True, size=0.3)
        Prop("cloud", (-4.6, 6, 4.3), size=1.3)
        Prop("cloud", (5.6, 7, 4.9), size=1.1)
        Prop("flower", (3.3, -0.8), colour="berry")
        Prop("flower", (-3.5, -0.6), colour="sun")
        Prop("block", (5.6, 0.6), colour="coral")
        Prop("ball", (-5.0, 0.2), colour="water")
        _camera((0, -13.0, 0.80), (0, 0, 0.58), lens=50)   # keeps Piloo's feet inside the safe area
        _shoot(os.path.join(folder, "banner.png"), 2560, 1440, samples=64, frame=1)


def model_sheet(folder):
    """Every face plus the key poses. Compare against the committed sheet
    after any change to character.py: nothing may drift."""
    os.makedirs(folder, exist_ok=True)
    poses = {f"face_{n}": (lambda p, n=n: p.face(0, n, 0)) for n in FACES}
    poses.update({
        "pose_reach": lambda p: p.reach_up(0, 0),
        "pose_sit": lambda p: p.sit(0, 0, quiet=True),
        "pose_think": lambda p: (p.sit(0, 0, quiet=True), p.think(0, 2.0)),
        "pose_toot": lambda p: (p.trunk(0, "up", 0), p.face(0, "happy", 0)),
        "pose_side": lambda p: p.to(0, 0, yaw=90),
        "pose_back": lambda p: p.to(0, 0, yaw=155),
    })
    for name, fn in poses.items():
        kit.reset_scene()
        stage.build_set("day")
        p = Piloo()
        fn(p)
        stage.add_camera("medium", side=1.6)
        scene = stage.setup_render("preview")
        scene.frame_set(13)
        scene.render.filepath = os.path.join(folder, f"{name}.png")
        bpy.ops.render.render(write_still=True)


def prop_sheet(folder):
    os.makedirs(folder, exist_ok=True)
    for kind in sorted(BUILDERS):
        kit.reset_scene()
        stage.build_set("day")
        floats = kind in ("star", "moon", "sun", "cloud", "butterfly", "spark")
        Prop(kind, (0, 0.6, 1.3) if floats else (0, 0.6))
        stage.add_camera("full", look_at=(0, 0), side=1.2)
        scene = stage.setup_render("board")
        scene.frame_set(1)
        scene.render.filepath = os.path.join(folder, f"{kind}.png")
        bpy.ops.render.render(write_still=True)


def thumbnail(ep, path):
    ep.run("thumb", still_path=path)
