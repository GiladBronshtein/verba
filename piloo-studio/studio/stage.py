"""The world: one small round hill, three times of day, one lighting rig.

Every shot of every episode happens on this hill. Sets differ only by time of
day and by the props an episode brings. Cameras are locked off (no handheld,
no whip pans); at most a slow push.
"""
import math

import bpy

from . import kit, style

D = math.radians

# time of day -> sky colours, ground colour, light strengths and tints
SETS = {
    "day":   dict(top="sky_day_top", low="sky_day_low", ground="grass", far="far_day",
                  key=3.6, key_col=(1.0, 0.96, 0.88), sky=1.0, rim=140),
    "dusk":  dict(top="sky_dusk_top", low="sky_dusk_low", ground="grass", far="far_dusk",
                  key=3.2, key_col=(1.0, 0.84, 0.72), sky=0.9, rim=180),
    # night is told by the sky, never by darkness: Piloo is always fully lit
    "night": dict(top="sky_night_top", low="sky_night_low", ground="grass_night", far="far_night",
                  key=3.4, key_col=(0.94, 0.95, 1.0), sky=0.95, rim=240),
}

# camera presets: where it stands relative to its target, and the lens.
# (distance back, height above target, lens mm, target height)
# f-stop per preset: close shots have a soft background, wide shots are sharp
FSTOP = {"close": 2.0, "medium": 2.8, "full": 4.5}
CAMERAS = {
    "wide":   (11.0, 1.3, 50, 1.0),    # whole stage
    "full":   (7.0, 0.9, 50, 0.85),    # Piloo head to toe with room to move
    "medium": (4.6, 0.5, 55, 0.80),    # Piloo fills half the frame
    "close":  (2.9, 0.25, 60, 0.92),   # face
    "sky":    (8.0, -0.7, 35, 2.0),    # low, looking up: Piloo small, sky big
}


def build_set(time_of_day="day"):
    if time_of_day not in SETS:
        raise KeyError(f"set must be one of {sorted(SETS)}")
    cfg = SETS[time_of_day]
    scene = bpy.context.scene

    # ground
    r = style.HILL_RADIUS
    hill = kit.ball("set.hill", r, cfg["ground"], loc=(0, 0, -r), segments=96)
    hill["piloo_set"] = True

    # sky: vertical gradient, drawn by the world shader
    world = bpy.data.worlds.new("piloo.sky")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    # Camera rays see a screen-space gradient (same framing in every shot, whatever
    # the camera angle). All other rays get one flat ambient colour, so the light
    # the sky throws on Piloo never changes with the camera.
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = style.colour(cfg["low"])
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = style.colour(cfg["top"])
    path = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    lo, hi = style.colour(cfg["low"]), style.colour(cfg["top"])
    # ambient light: the sky colours, pulled halfway to white so colours stay true
    mix.inputs["A"].default_value = tuple((a + b) / 4 + 0.5 for a, b in zip(lo, hi))
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(coord.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs[0], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = cfg["sky"]
    nt.links.new(bg.outputs[0], out.inputs[0])
    scene.world = world

    _dress(time_of_day, cfg)

    # key light: big soft sun from camera-left, high
    sun = bpy.data.lights.new("set.key", "SUN")
    sun.energy = cfg["key"]
    sun.color = cfg["key_col"]
    sun.angle = D(18)
    sun_ob = bpy.data.objects.new("set.key", sun)
    sun_ob.rotation_euler = (D(52), 0, D(-38))
    kit.link(sun_ob)

    # rim light from behind so Piloo always separates from the sky
    rim = bpy.data.lights.new("set.rim", "AREA")
    rim.energy = cfg["rim"]
    rim.size = 6
    rim.color = (1.0, 0.95, 0.85)
    rim_ob = bpy.data.objects.new("set.rim", rim)
    rim_ob.location = (2.5, 6, 5)
    rim_ob.rotation_euler = (D(-58), 0, D(160))
    kit.link(rim_ob)
    return hill


def _dress(time_of_day, cfg):
    """Set dressing that is the same in every episode: far hills, a few flowers
    at the edge of the stage, clouds by day, stars by night. Not props."""
    import random
    rnd = random.Random(11)
    for x, y, r, drop in ((-16, 30, 18, 19.4), (15, 36, 22, 23.6), (0, 52, 30, 32.6)):
        far = kit.ball("set.far", r, cfg["far"], loc=(x, y, -drop - style.HILL_RADIUS * 0.1), segments=64)
        far["piloo_set"] = True
    colours = ["berry", "sun", "coral", "cloud", "plum"]
    spots = [(-4.6, 2.9), (-3.9, -1.9), (-2.3, 3.3), (3.6, 3.0), (4.7, 1.2), (4.2, -2.0),
             (-5.6, 0.6), (1.2, 3.6), (-0.9, 3.9), (5.6, 3.4), (-5.2, 4.0), (2.6, -2.4)]
    for i, (x, y) in enumerate(spots):
        z = kit.hill_z(x, y)
        c = colours[i % len(colours)]
        kit.tube("set.stem", [(0, 0, 0), (0.015, 0, 0.1), (0, 0, 0.2)], 0.014, "leaf", loc=(x, y, z))
        kit.ball("set.bloom", 0.07, c, loc=(x, y, z + 0.22), scale=(1, 1, 0.75), segments=12)
        kit.ball("set.bloom_heart", 0.03, "sun" if c != "sun" else "cloud", loc=(x, y - 0.045, z + 0.235), segments=8)
    for i in range(10):                                   # soft grass tufts
        x, y = rnd.uniform(-6, 6), rnd.choice((rnd.uniform(2.9, 4.6), rnd.uniform(-2.8, -1.9)))
        kit.ball("set.tuft", rnd.uniform(0.07, 0.12), "leaf", loc=(x, y, kit.hill_z(x, y) + 0.02),
                 scale=(1.3, 1, 0.8), segments=12)
    if time_of_day == "night":
        for i in range(26):
            x, z = rnd.uniform(-34, 34), rnd.uniform(1.5, 24)
            kit.ball("set.star", rnd.uniform(0.06, 0.13), "cream", loc=(x, 40, z), emit=4.0, segments=8)
    else:
        for x, z, sc in ((-13, 9.5, 2.2), (9, 12.5, 2.8), (20, 7.5, 1.8)):
            for dx, dz, r in ((-0.55, 0, 0.36), (0, 0.14, 0.5), (0.55, 0, 0.4), (0.05, -0.12, 0.42)):
                kit.ball("set.cloud", r * sc, "cloud", loc=(x + dx * sc, 34, z + dz * sc), scale=(1.15, 0.8, 1))


def add_camera(preset="full", look_at=(0.0, 0.0), side=0.0, push=0.0, dur=None, lift=0.0):
    """Locked-off camera. `look_at` is the (x, y) it frames; `side` moves the
    camera sideways for a three-quarter view (in units); `push` is an optional
    slow move toward the subject over the shot, as a fraction (0.08 = 8%)."""
    if preset not in CAMERAS:
        raise KeyError(f"camera must be one of {sorted(CAMERAS)}")
    if abs(push) > 0.12:
        raise ValueError("push is limited to 0.12: the camera never rushes")
    dist, height, lens, target_h = CAMERAS[preset]
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.sensor_width = 36
    cam.clip_end = 400
    ob = bpy.data.objects.new("cam", cam)
    kit.link(ob)
    tx, ty = look_at
    tz = kit.hill_z(tx, ty) + target_h + lift      # lift: raise the whole camera (sky portraits)
    target = kit.empty("cam.target", loc=(tx, ty, tz))
    con = ob.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    def place(scale):
        return (tx + side * scale, ty - dist * scale, tz + height * scale)
    ob.location = place(1.0)
    if push and dur:
        ob.keyframe_insert("location", frame=1)
        ob.location = place(1.0 - push)
        ob.keyframe_insert("location", frame=1 + int(round(dur * style.FPS)))
    if preset in FSTOP:
        cam.dof.use_dof = True
        cam.dof.focus_object = target
        cam.dof.aperture_fstop = FSTOP[preset]
    bpy.context.scene.camera = ob
    return ob


def setup_render(quality="preview", transparent=False):
    scene = bpy.context.scene
    w, h, samples = style.QUALITY[quality]
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = True
                    scene.cycles.device = "GPU"
                    break
            except Exception:
                continue
    except Exception:
        pass
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = style.MAX_BOUNCES
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.seed = 7
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.fps = style.FPS
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = style.VIEW_TRANSFORM
    scene.view_settings.look = "None"
    scene.render.use_persistent_data = True
    return scene
