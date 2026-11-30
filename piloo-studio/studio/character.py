"""Piloo. The model sheet, as code.

Do not edit proportions, colours or part list for an episode. Piloo looks the
same in every frame of every episode; only the channels move. Any change here
is a brand change (bump style.STYLE_VERSION, re-render brand assets).

Local axes: Piloo faces -Y, up is +Z. Height is about 1.35 units.
"""
import math

import bpy

from . import kit, style
from .rig import Animated

D = math.radians
TRUNK_BONES = 6
TRUNK_LEN = 0.66

# Trunk shapes: curl angle per bone in degrees, base to tip. Positive curls
# the tip up and forward.
TRUNK_POSES = {
    "rest":   (-30, -22, -6, 16, 30, 34),
    "droop":  (-34, -24, -10, -2, 4, 6),
    "up":     (40, 34, 24, 10, -14, -24),     # reaching, calling
    "high":   (56, 40, 20, 4, 0, -8),         # straight up to the sky
    "curl":   (-16, 0, 36, 58, 70, 66),       # happy tight curl
    "chin":   (-48, -44, -34, -20, -6, 8),    # tip tucked under: thinking
    "point":  (10, 6, 4, 2, 0, -4),           # straight ahead
    "sniff":  (-40, -30, -14, 6, 22, 30),     # tip near the ground
}

# Faces. Values are channel targets; anything not listed returns to neutral.
NEUTRAL_FACE = dict(brow_l=0, brow_r=0, brow_h=0, eye_open=1.0, eye_size=1.0,
                    ear_l=0, ear_r=0, ear_droop=0, cheek=1.0, eye_arc=0.0)
FACES = {
    "neutral":    dict(),
    "happy":      dict(brow_h=0.012, eye_open=0.82, ear_l=10, ear_r=10, cheek=1.25),
    "joy":        dict(brow_h=0.02, eye_arc=1.0, ear_l=24, ear_r=24, cheek=1.4),
    "wonder":     dict(brow_h=0.03, eye_open=1.18, eye_size=1.12, ear_l=16, ear_r=16),
    "surprised":  dict(brow_h=0.04, eye_open=1.25, eye_size=1.18, ear_l=30, ear_r=30),
    "sad":        dict(brow_l=-20, brow_r=-20, brow_h=-0.004, eye_open=0.8, ear_l=-18, ear_r=-18,
                       ear_droop=22, cheek=0.8),
    "determined": dict(brow_l=18, brow_r=18, brow_h=-0.012, eye_open=0.78, ear_l=6, ear_r=6),
    "think":      dict(brow_l=-10, brow_r=14, brow_h=0.008, eye_open=0.9, ear_l=-6, ear_r=12),
    "oops":       dict(brow_l=-14, brow_r=-14, brow_h=0.02, eye_open=1.1, ear_l=-10, ear_r=-10,
                       ear_droop=10),
    "sleepy":     dict(brow_h=-0.006, eye_open=0.3, ear_l=-12, ear_r=-12, ear_droop=14),
    "proud":      dict(brow_h=0.014, eye_arc=1.0, ear_l=18, ear_r=18, cheek=1.3),
}


class Piloo(Animated):
    def __init__(self, at=(0.0, 0.0), facing=0.0):
        super().__init__("Piloo")
        self.parts = {}
        self._build()
        self._register_channels()
        x, y = at
        self.channels["x"].value = x
        self.channels["y"].value = y
        self.channels["z"].value = kit.hill_z(x, y)
        self.channels["yaw"].value = facing
        self.channels["trunk"].value = TRUNK_POSES["rest"]
        self.rest()

    # ------------------------------------------------------------ model
    def _build(self):
        P = self.parts
        skin, dark = "piloo", "piloo_dark"

        root = P["root"] = kit.empty("piloo.root")
        root["piloo_face"] = True
        breath = P["breath"] = kit.empty("piloo.breath", root)
        body = P["body_pivot"] = kit.empty("piloo.body_pivot", breath)

        # body: a chubby egg
        kit.ball("piloo.body", 0.40, skin, body, (0, 0.10, 0.45), (0.98, 1.10, 0.94))
        kit.ball("piloo.tummy", 0.30, "cream", body, (0, -0.125, 0.385), (0.74, 0.80, 0.86))

        # legs: four soft stumps with cream toes
        for name, x, y in (("fl", -0.20, -0.10), ("fr", 0.20, -0.10),
                           ("bl", -0.21, 0.33), ("br", 0.21, 0.33)):
            hip = P[f"leg_{name}"] = kit.empty(f"piloo.hip_{name}", body, (x, y, 0.34))
            kit.capsule(f"piloo.leg_{name}", 0.125, 0.40, skin, hip, (0, 0, -0.15))
            for i, dx in enumerate((-0.062, 0.0, 0.062)):
                kit.ball(f"piloo.toe_{name}{i}", 0.034, "cream", hip,
                         (dx, -0.105 + abs(dx) * 0.35, -0.315), (1, 0.8, 0.8), segments=12)

        # tail
        tail = P["tail"] = kit.empty("piloo.tail_pivot", body, (0, 0.52, 0.50))
        kit.tube("piloo.tail", [(0, 0, 0), (0, 0.09, -0.02), (0, 0.15, -0.10)], 0.022, skin, tail)
        kit.ball("piloo.tail_tuft", 0.045, dark, tail, (0, 0.16, -0.13), segments=12)

        # head
        neck = P["neck"] = kit.empty("piloo.neck", body, (0, -0.10, 0.70))
        head = P["head"] = kit.empty("piloo.head", neck, (0, -0.12, 0.25))
        kit.ball("piloo.skull", 0.40, skin, head, (0, 0, 0), (1.04, 0.98, 0.96))

        # hair tuft: the little curl on top
        kit.tube("piloo.tuft", [(0, 0.0, 0.36), (0.0, 0.01, 0.46), (0.05, 0.0, 0.50), (0.09, -0.01, 0.46)],
                 0.022, dark, head)

        # ears: bigger than the head, sunny inside
        for side, sx in (("l", -1), ("r", 1)):
            hinge = P[f"ear_{side}"] = kit.empty(f"piloo.ear_hinge_{side}", head, (sx * 0.30, 0.06, 0.08))
            kit.ball(f"piloo.ear_{side}", 0.36, skin, hinge, (sx * 0.30, 0, 0.04), (1.0, 0.17, 1.08))
            kit.ball(f"piloo.ear_in_{side}", 0.27, "sun", hinge, (sx * 0.31, -0.034, 0.03), (1.0, 0.13, 1.08))

        # eyes: two shiny beads, wide apart
        for side, sx in (("l", -1), ("r", 1)):
            # nested pivots so blink, openness, size and the happy-arc swap never fight
            eb = P[f"eye_blink_{side}"] = kit.empty(f"piloo.eye_blink_{side}", head, (sx * 0.172, -0.352, 0.055))
            eo = P[f"eye_open_{side}"] = kit.empty(f"piloo.eye_open_{side}", eb)
            es = P[f"eye_size_{side}"] = kit.empty(f"piloo.eye_size_{side}", eo)
            eye = P[f"eye_{side}"] = kit.ball(f"piloo.eye_{side}", 0.062, "ink", es,
                                              (0, 0, 0), (1, 0.62, 1.16), glossy=True)
            kit.ball(f"piloo.glint_{side}", 0.021, "cloud", eye, (-0.02, -0.052, 0.024),
                     (1, 1.4, 0.9), emit=1.5, segments=12)
            brow = P[f"brow_{side}"] = kit.empty(f"piloo.brow_pivot_{side}", head,
                                                 (sx * 0.176, -0.358, 0.185))
            kit.ring(f"piloo.brow_{side}", 0.085, 0.0145, dark, brow, (0, 0.012, -0.07),
                     start=D(64), end=D(116))
            # closed happy eye: an upward arc that replaces the bead when joyful
            arc = P[f"arc_{side}"] = kit.empty(f"piloo.arc_pivot_{side}", head, (sx * 0.172, -0.372, 0.03))
            kit.ring(f"piloo.arc_{side}", 0.058, 0.0165, "ink", arc, start=D(25), end=D(155))
            arc.scale = (0, 0, 0)
            P[f"cheek_{side}"] = kit.ball(f"piloo.cheek_{side}", 0.068, "coral", head,
                                          (sx * 0.275, -0.285, -0.075), (1, 0.35, 0.78), segments=16)

        self._build_trunk(head)

    def _build_trunk(self, head):
        P = self.parts
        seg = TRUNK_LEN / TRUNK_BONES
        r0, r1 = 0.128, 0.070
        attach = (0, -0.335, -0.075)

        arm = bpy.data.armatures.new("piloo.trunk_rig")
        arm_ob = bpy.data.objects.new("piloo.trunk_rig", arm)
        kit.link(arm_ob, head)
        arm_ob.location = attach
        arm_ob.rotation_euler = (D(-72), 0, 0)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.mode_set(mode="EDIT")
        prev = None
        for i in range(TRUNK_BONES):
            b = arm.edit_bones.new(f"t{i}")
            b.head = (0, 0, -i * seg)
            b.tail = (0, 0, -(i + 1) * seg)
            b.roll = 0
            if prev:
                b.parent = prev
                b.use_connect = True
            prev = b
        bpy.ops.object.mode_set(mode="OBJECT")
        for pb in arm_ob.pose.bones:
            pb.rotation_mode = "XYZ"
        P["trunk_rig"] = arm_ob
        arm_ob.hide_render = True

        # skin: tapered tube with a rounded tip
        import bmesh
        bm = bmesh.new()
        rings, sides = 30, 20
        loops = []
        for j in range(rings + 1):
            t = j / rings
            r = r0 + (r1 - r0) * (t ** 0.8)
            z = -t * TRUNK_LEN
            if j == 0:
                r *= 1.05
            loops.append([bm.verts.new((math.cos(a) * r, math.sin(a) * r, z))
                          for a in (2 * math.pi * k / sides for k in range(sides))])
        for j in range(rings):
            for k in range(sides):
                bm.faces.new((loops[j][k], loops[j][(k + 1) % sides],
                              loops[j + 1][(k + 1) % sides], loops[j + 1][k]))
        tip_rings = 5
        last = loops[-1]
        for j in range(1, tip_rings + 1):
            a = (math.pi / 2) * j / tip_rings
            r = r1 * math.cos(a)
            z = -TRUNK_LEN - r1 * 0.8 * math.sin(a)
            if j == tip_rings:
                c = bm.verts.new((0, 0, z))
                for k in range(sides):
                    bm.faces.new((last[k], last[(k + 1) % sides], c))
            else:
                loop = [bm.verts.new((math.cos(b) * r, math.sin(b) * r, z))
                        for b in (2 * math.pi * k / sides for k in range(sides))]
                for k in range(sides):
                    bm.faces.new((last[k], last[(k + 1) % sides], loop[(k + 1) % sides], loop[k]))
                last = loop
        bm.normal_update()
        me = bpy.data.meshes.new("piloo.trunk")
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new("piloo.trunk", me)
        kit.link(ob, head)
        ob.location = arm_ob.location
        ob.rotation_euler = arm_ob.rotation_euler
        kit.paint(ob, "piloo")
        groups = [ob.vertex_groups.new(name=f"t{i}") for i in range(TRUNK_BONES)]
        for v in me.vertices:
            b = min(max(-v.co.z / seg, 0.0), TRUNK_BONES - 1e-4)
            for i in range(TRUNK_BONES):
                w = max(0.0, 1.0 - abs(b - (i + 0.5)))
                if i == 0 and b < 0.5:
                    w = 1.0
                if i == TRUNK_BONES - 1 and b > TRUNK_BONES - 0.5:
                    w = 1.0
                if w > 0:
                    groups[i].add([v.index], w, "REPLACE")
        mod = ob.modifiers.new("rig", "ARMATURE")
        mod.object = arm_ob
        P["trunk"] = ob

    # --------------------------------------------------------- channels
    def _register_channels(self):
        P = self.parts
        root, body, neck = P["root"], P["body_pivot"], P["neck"]
        pc = self._prop_chan
        pc("x", 0.0, root, "location", 0)
        pc("y", 0.0, root, "location", 1)
        pc("z", 0.0, root, "location", 2)
        pc("yaw", 0.0, root, "rotation_euler", 2, D)        # 0 faces camera, 90 faces screen-right
        pc("bob", 0.0, body, "location", 2)
        pc("lean", 0.0, body, "rotation_euler", 0, D)       # + leans back (looks up)
        pc("roll", 0.0, body, "rotation_euler", 1, D)

        def squash(v, frame):
            body.scale = (1 / math.sqrt(v), 1 / math.sqrt(v), v)
            body.keyframe_insert("scale", frame=frame)
        self._chan("squash", 1.0, squash)                   # <1 squashed, >1 stretched

        pc("head_yaw", 0.0, neck, "rotation_euler", 2, D)
        pc("head_pitch", 0.0, neck, "rotation_euler", 0, D)  # + looks up
        pc("head_tilt", 0.0, neck, "rotation_euler", 1, D)

        pc("ear_l", 0.0, P["ear_l"], "rotation_euler", 2, lambda v: D(v))    # + opens forward
        pc("ear_r", 0.0, P["ear_r"], "rotation_euler", 2, lambda v: D(-v))

        def ear_droop(v, frame):
            P["ear_l"].rotation_euler[1] = D(-v)
            P["ear_r"].rotation_euler[1] = D(v)
            P["ear_l"].keyframe_insert("rotation_euler", frame=frame, index=1)
            P["ear_r"].keyframe_insert("rotation_euler", frame=frame, index=1)
        self._chan("ear_droop", 0.0, ear_droop)

        pc("brow_l", 0.0, P["brow_l"], "rotation_euler", 1, lambda v: D(-v))  # + angry, - worried
        pc("brow_r", 0.0, P["brow_r"], "rotation_euler", 1, lambda v: D(v))

        def brow_h(v, frame):
            for s in "lr":
                P[f"brow_{s}"].location[2] = 0.185 + v
                P[f"brow_{s}"].keyframe_insert("location", frame=frame, index=2)
        self._chan("brow_h", 0.0, brow_h)

        def pair(prefix, fn):
            def setter(v, frame):
                for side in "lr":
                    ob = P[f"{prefix}_{side}"]
                    ob.scale = fn(v)
                    ob.keyframe_insert("scale", frame=frame)
            return setter
        self._chan("eye_open", 1.0, pair("eye_open", lambda v: (1, 1, max(v, 0.06))))
        self._chan("eye_size", 1.0, pair("eye_size", lambda v: (v, v, v)))
        self._chan("blink", 0.0, pair("eye_blink", lambda v: (1, 1, max(1 - v, 0.06))))   # owned by finish()
        self._chan("cheek", 1.0, pair("cheek", lambda v: (v, 0.35, 0.78 * v)))

        def eye_arc(v, frame):                              # 1 = closed happy "^ ^" eyes
            for side in "lr":
                P[f"arc_{side}"].scale = (v, v, v)
                P[f"arc_{side}"].keyframe_insert("scale", frame=frame)
                P[f"eye_{side}"].scale = (1 - v, 0.62 * (1 - v), 1.16 * (1 - v))
                P[f"eye_{side}"].keyframe_insert("scale", frame=frame)
        self._chan("eye_arc", 0.0, eye_arc)

        for leg in ("fl", "fr", "bl", "br"):
            pc(f"leg_{leg}", 0.0, P[f"leg_{leg}"], "rotation_euler", 0, D)   # + swings forward
        pc("tail", 0.0, P["tail"], "rotation_euler", 2, D)                     # owned by finish()
        pc("breath", 1.0, P["breath"], "scale", 2)                             # owned by finish()

        bones = P["trunk_rig"].pose.bones

        def trunk(v, frame):
            for i, a in enumerate(v):
                bones[f"t{i}"].rotation_euler[0] = D(-a)
                bones[f"t{i}"].keyframe_insert("rotation_euler", frame=frame, index=0)

        def trunk_side(v, frame):
            for i in range(TRUNK_BONES):
                bones[f"t{i}"].rotation_euler[2] = D(v * (0.4 + 0.6 * i / (TRUNK_BONES - 1)))
                bones[f"t{i}"].keyframe_insert("rotation_euler", frame=frame, index=2)
        self._chan("trunk", TRUNK_POSES["rest"], trunk)
        self._chan("trunk_side", 0.0, trunk_side)           # + swings to Piloo's left

    # ============================================================ acting
    # Every verb takes the start time `t` (seconds into the shot) and returns
    # the time it ends, so actions chain:  t = p.walk_to(t, (1, 0))

    def face(self, t, name, dur=0.25):
        if name not in FACES:
            raise KeyError(f"face must be one of {sorted(FACES)}")
        return self.to(t, dur, **{**NEUTRAL_FACE, **FACES[name]})

    def trunk(self, t, pose, dur=0.4, side=0.0):
        if pose not in TRUNK_POSES:
            raise KeyError(f"trunk pose must be one of {sorted(TRUNK_POSES)}")
        return self.to(t, dur, trunk=TRUNK_POSES[pose], trunk_side=side)

    def look(self, t, yaw=0.0, pitch=0.0, tilt=0.0, dur=0.3):
        """Turn the head. yaw + is Piloo's left, pitch + is up."""
        return self.to(t, dur, head_yaw=max(-70, min(70, yaw)),
                       head_pitch=max(-30, min(48, pitch)), head_tilt=tilt)

    def look_at(self, t, point, dur=0.3):
        """Turn the head toward a world point (x, y, z)."""
        px, py, pz = point if len(point) == 3 else (point[0], point[1], 1.0)
        dx, dy = px - self.get("x"), py - self.get("y")
        dz = pz - (self.get("z") + 0.95)
        yaw = math.degrees(math.atan2(dx, -dy)) - self.get("yaw")
        yaw = (yaw + 180) % 360 - 180
        pitch = math.degrees(math.atan2(dz, max(0.3, math.hypot(dx, dy))))
        return self.look(t, yaw, pitch, dur=dur)

    def turn(self, t, yaw, dur=0.35):
        """Turn the whole body. 0 faces the camera, 90 screen-right, -90 screen-left."""
        cur = self.get("yaw")
        yaw = cur + ((yaw - cur + 180) % 360 - 180)
        self.to(t, dur * 0.5, squash=0.94)
        self.to(t + dur * 0.5, dur * 0.5, squash=1.0)
        return self.to(t, dur, yaw=yaw)

    def turn_to(self, t, xy, dur=0.35):
        dx, dy = xy[0] - self.get("x"), xy[1] - self.get("y")
        return self.turn(t, math.degrees(math.atan2(dx, -dy)), dur)

    def walk_to(self, t, xy, speed=0.85, face_travel=True):
        """Walk on the hill to (x, y). About 0.85 units a second: a toddle."""
        x0, y0 = self.get("x"), self.get("y")
        x1, y1 = xy
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist < 0.05:
            return t
        if face_travel:
            t = self.turn_to(t, xy)
        step = 4 / style.FPS                       # one footfall every 4 frames
        n = max(2, int(round(dist / speed / step)))
        for i in range(1, n + 1):
            f = i / n
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            a = 24 if i % 2 else -24
            last = i == n
            self.to(t, step, x=x, y=y, z=kit.hill_z(x, y),
                    leg_fl=0 if last else a, leg_br=0 if last else a * 0.8,
                    leg_fr=0 if last else -a, leg_bl=0 if last else -a * 0.8,
                    roll=0 if last else (3.5 if i % 2 else -3.5))
            self.to(t, step / 2, bob=0.035)
            self.to(t + step / 2, step / 2, bob=0.0)
            self.cue(t + step, "step")
            t += step
        return t

    def hop(self, t, height=0.45, to=None, air=0.5, onto=0.0):
        """Jump. Squash, stretch, land. `to` is an optional (x, y) landing spot;
        `onto` is the height of what Piloo lands on (0 = the ground)."""
        x1, y1 = to if to else (self.get("x"), self.get("y"))
        z0, z1 = self.get("z"), kit.hill_z(x1, y1) + onto
        self.to(t, 0.17, squash=0.80)
        self.to(t + 0.17, 0.08, squash=1.16)
        up = t + 0.25
        self.cue(up, "boing", height=height)
        self.to(up, air / 2, z=max(z0, z1) + height, squash=1.06,
                leg_fl=30, leg_fr=30, leg_bl=-25, leg_br=-25)
        self.to(up + air / 2, air / 2, z=z1, squash=1.10, leg_fl=0, leg_fr=0, leg_bl=0, leg_br=0)
        if to:
            self.to(up, air, x=x1, y=y1)
        land = up + air
        self.cue(land, "land")
        self.to(land, 0.08, squash=0.80)
        return self.to(land + 0.08, 0.25, squash=1.0)

    def reach_up(self, t, dur=0.5):
        """Stretch up on tiptoe with the trunk straight at the sky."""
        self.to(t, dur, squash=1.13, lean=-14, leg_fl=38, leg_fr=38)
        self.look(t, pitch=40, dur=dur)
        return self.trunk(t, "high", dur)

    def relax(self, t, dur=0.4):
        """Back to the neutral standing pose (face is left alone)."""
        self.to(t, dur, squash=1.0, lean=0, roll=0, bob=0, leg_fl=0, leg_fr=0, leg_bl=0, leg_br=0)
        self.look(t, dur=dur)
        return self.trunk(t, "rest", dur)

    def sit(self, t, dur=0.45, quiet=False):
        """Sit down. Use sit(0, 0, quiet=True) to start a shot already sitting."""
        if not quiet:
            self.cue(t + dur * 0.8, "plop")
        self.to(t, dur * 0.8, bob=-0.11, lean=-20, leg_bl=62, leg_br=62, leg_fl=-12, leg_fr=-12)
        self.to(t, dur * 0.8, squash=0.90)
        return self.to(t + dur * 0.8, dur * 0.4, squash=1.0)

    def stand(self, t, dur=0.4):
        return self.to(t, dur, bob=0, lean=0, leg_bl=0, leg_br=0, leg_fl=0, leg_fr=0, squash=1.0)

    def flop(self, t):
        """Plop down on the bottom after a failed try. Never hurts, always soft."""
        self.face(t, "oops", 0.15)
        self.trunk(t, "droop", 0.3)
        return self.sit(t, 0.4)

    def toot(self, t, kind="hello", dur=0.7):
        """Piloo's voice. kind: hello, yay, question, sad, effort, call, bye."""
        self.cue(t + 0.12, f"toot_{kind}")
        pose = {"sad": "droop", "effort": "point"}.get(kind, "up")
        self.trunk(t, pose, 0.14)
        self.to(t, 0.12, squash=1.07)
        self.to(t + 0.12, dur - 0.24, squash=1.04)
        self.to(t + dur - 0.12, 0.12, squash=1.0)
        return self.trunk(t + dur - 0.2, "rest", 0.3)

    def nod(self, t, times=2):
        base = self.get("head_pitch")
        for _ in range(times):
            self.to(t, 0.17, head_pitch=base - 16)
            t = self.to(t + 0.17, 0.17, head_pitch=base)
        return t

    def shake(self, t, times=2):
        base = self.get("head_yaw")
        for _ in range(times):
            self.to(t, 0.17, head_yaw=base + 20)
            t = self.to(t + 0.17, 0.25, head_yaw=base - 20)
        return self.to(t, 0.17, head_yaw=base)

    def ear_flap(self, t, times=2):
        for _ in range(times):
            self.to(t, 0.17, ear_l=34, ear_r=34)
            t = self.to(t + 0.17, 0.17, ear_l=4, ear_r=4)
        return t

    def wave(self, t, times=2):
        """Wave with the trunk: hello and goodbye."""
        t = self.trunk(t, "up", 0.25, side=0)
        for _ in range(times):
            self.to(t, 0.25, trunk_side=22)
            t = self.to(t + 0.25, 0.25, trunk_side=-22)
        return self.trunk(t, "rest", 0.35)

    def think(self, t, dur=2.0):
        """Stop. Sit. Think. The beat every episode has before the idea."""
        self.cue(t + 0.4, "think", dur=dur - 0.4)
        self.face(t, "think", 0.3)
        self.trunk(t, "chin", 0.4)
        self.look(t, yaw=-14, pitch=20, tilt=10, dur=0.4)
        self.to(max(t + 0.45, t + dur * 0.5), 0.4, head_tilt=-8, head_yaw=12)
        return t + dur

    def idea(self, t):
        """The spark. Follows think()."""
        self.cue(t, "idea")
        self.face(t, "surprised", 0.12)
        self.look(t, pitch=10, dur=0.15)
        self.trunk(t, "up", 0.2)
        self.to(t, 0.1, squash=0.9)
        self.to(t + 0.1, 0.12, squash=1.14)
        self.to(t + 0.22, 0.25, squash=1.0)
        self.face(t + 0.6, "happy", 0.25)
        return self.trunk(t + 0.6, "rest", 0.3)

    def cheer(self, t):
        """Success: two hops and a happy toot."""
        self.face(t, "joy", 0.15)
        self.trunk(t, "curl", 0.2)
        t = self.hop(t, 0.35, air=0.42)
        self.cue(t - 0.5, "toot_yay")
        t = self.hop(t, 0.5, air=0.5)
        self.face(t, "happy", 0.3)
        return self.trunk(t, "rest", 0.3)

    def push(self, t, dur=1.2):
        """Lean in and push something heavy."""
        self.cue(t + 0.2, "toot_effort")
        self.face(t, "determined", 0.2)
        self.trunk(t, "point", 0.25)
        self.to(t, 0.3, lean=16, leg_bl=-24, leg_br=-24)
        return self.to(t + dur - 0.3, 0.3, lean=0, leg_bl=0, leg_br=0)

    # ----------------------------------------------------------- holding
    def hold(self, prop, t):
        """Pick `prop` up with the tip of the trunk. It follows until drop()."""
        prop.attach(self.parts["trunk_rig"], f"t{TRUNK_BONES - 1}", t)
        self.cue(t, "pick")

    def drop(self, prop, t, at):
        """Let go. The prop lands at `at` (x, y) or (x, y, z)."""
        prop.detach(t, at)
        self.cue(t + 0.15, "put")

    # ----------------------------------------------------------- finish
    def finish(self, dur, seed=0):
        """Called by the shot. Adds blinks, breathing and a slow tail sway."""
        import random
        rnd = random.Random(seed)
        t = rnd.uniform(0.8, 2.0)
        while t < dur - 0.3:
            self.to(t, 1 / style.FPS, blink=1.0)
            self.to(t + 2 / style.FPS, 1 / style.FPS, blink=0.0)
            t += rnd.uniform(2.4, 4.6)
        t, up = 0.0, True
        while t < dur:
            self.to(t, 1.0, breath=1.016 if up else 1.0, tail=10 if up else -10)
            t, up = t + 1.0, not up
