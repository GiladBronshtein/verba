"""The prop kit. Every object an episode can put on the hill.

A prop is built only from kit shapes and palette colours. To add a prop, add
a builder here (never inside an episode), keep it to 12 parts or fewer, give
it a one-line docstring, and re-run `tools/piloo.py props` to refresh the
prop sheet. Builders create parts around the origin; the origin is where the
prop touches the ground (or its centre, for things that float).
"""
import math

from . import kit, style
from .rig import Animated

D = math.radians
BUILDERS = {}


def builder(fn):
    BUILDERS[fn.__name__] = fn
    return fn


# ----------------------------------------------------------------- sky

@builder
def star(root, colour="sun", size=0.32):
    """Chubby glowing star. Floats; origin at its centre."""
    kit.star_mesh("star", size, colour, root, emit=0.9)
    return dict(face=(0.0, -size * 0.36, -size * 0.02, size * 0.2, size * 0.085))


@builder
def moon(root, size=0.95):
    """Full cream moon with three soft spots. Floats."""
    kit.ball("moon", size, "cream", root, emit=0.75, segments=48)
    for x, z, r in ((-0.35, 0.3, 0.2), (0.38, -0.05, 0.14), (-0.1, -0.45, 0.11)):
        y = -math.sqrt(max(0.0, 1 - x * x - z * z)) * 0.93
        kit.ball("moon.spot", r * size, "cloud", root, (x * size, y * size, z * size),
                 (1, 0.25, 1), emit=0.9, segments=16)
    return dict(face=(0.0, -size * 0.97, size * 0.05, size * 0.3, size * 0.09))


@builder
def sun(root, size=0.8):
    """Round sun with eight stubby rays. Floats."""
    kit.ball("sun", size, "sun", root, emit=1.6, segments=48)
    for i in range(8):
        a = i * math.pi / 4
        ray = kit.capsule("sun.ray", size * 0.11, size * 0.42, "sun", root,
                          (math.cos(a) * size * 1.42, 0, math.sin(a) * size * 1.42), segments=12)
        ray.rotation_euler = (0, math.pi / 2 - a, 0)
        ray.data.materials.clear()
        ray.data.materials.append(kit.material("sun", emit=1.6))
    return dict(face=(0.0, -size * 0.97, size * 0.06, size * 0.3, size * 0.09))


@builder
def cloud(root, size=1.0):
    """Four-puff white cloud. Floats."""
    for x, z, r in ((-0.55, 0, 0.36), (0, 0.14, 0.50), (0.55, 0, 0.40), (0.05, -0.12, 0.42)):
        kit.ball("cloud", r * size, "cloud", root, (x * size, 0, z * size), (1.15, 0.8, 1))
    return dict(face=(0.0, -0.42 * size, 0.1 * size, 0.2 * size, 0.07 * size))


# -------------------------------------------------------------- plants

@builder
def tree(root, size=1.0):
    """The hill's round tree: cocoa trunk, three leaf puffs."""
    kit.capsule("tree.trunk", 0.16 * size, 1.5 * size, "cocoa", root, (0, 0, 0.62 * size))
    kit.ball("tree.leaf", 0.78 * size, "leaf", root, (0, 0, 1.75 * size))
    kit.ball("tree.leaf", 0.55 * size, "leaf", root, (-0.6 * size, 0.05, 1.4 * size))
    kit.ball("tree.leaf", 0.58 * size, "grass", root, (0.55 * size, -0.1, 1.5 * size))
    return {}


@builder
def bush(root, size=1.0):
    """Low three-puff bush."""
    for x, r, c in ((-0.3, 0.3, "leaf"), (0.1, 0.38, "leaf"), (0.42, 0.26, "grass")):
        kit.ball("bush", r * size, c, root, (x * size, 0, r * size * 0.7))
    return {}


@builder
def flower(root, colour="berry", size=1.0):
    """Five-petal flower on a stem."""
    kit.tube("flower.stem", [(0, 0, 0), (0.02, 0, 0.18 * size), (0, 0, 0.36 * size)], 0.022 * size, "leaf", root)
    for i in range(5):
        a = i * 2 * math.pi / 5 + math.pi / 2
        kit.ball("flower.petal", 0.085 * size, colour, root,
                 (math.cos(a) * 0.105 * size, -0.01, 0.40 * size + math.sin(a) * 0.105 * size), (1, 0.5, 1), segments=16)
    kit.ball("flower.heart", 0.062 * size, "sun", root, (0, -0.035 * size, 0.40 * size), segments=16)
    return {}


@builder
def sprout(root, size=1.0):
    """Tiny two-leaf sprout. Scale it up over time to show growing."""
    kit.tube("sprout.stem", [(0, 0, 0), (0.015, 0, 0.12 * size), (0, 0, 0.24 * size)], 0.02 * size, "leaf", root)
    for sx in (-1, 1):
        leaf = kit.ball("sprout.leaf", 0.09 * size, "grass", root, (sx * 0.08 * size, 0, 0.27 * size), (1, 0.35, 0.55), segments=16)
        leaf.rotation_euler = (0, D(-30 * sx), 0)
    return {}


@builder
def fruit(root, colour="coral", size=1.0):
    """Round fruit with a stalk and a leaf."""
    r = 0.16 * size
    kit.ball("fruit", r, colour, root, (0, 0, r), (1, 1, 0.94))
    kit.capsule("fruit.stalk", 0.014 * size, 0.09 * size, "cocoa", root, (0, 0, 2 * r + 0.02 * size), segments=8)
    kit.ball("fruit.leaf", 0.05 * size, "leaf", root, (0.05 * size, 0, 2 * r + 0.04 * size), (1, 0.3, 0.5), segments=12)
    return dict(face=(0.0, -r * 0.95, r * 1.05, r * 0.42, r * 0.17))


# ---------------------------------------------------------------- toys

@builder
def block(root, colour="coral", size=0.42):
    """Soft cube. Stackable: each is `size` tall."""
    kit.block("block", size, colour, root, (0, 0, size / 2))
    return dict(face=(0.0, -size * 0.5, size * 0.55, size * 0.2, size * 0.085))


@builder
def ball(root, colour="berry", size=0.24):
    """Bouncy ball."""
    kit.ball("ball", size, colour, root, (0, 0, size))
    kit.ring("ball.band", size * 0.99, size * 0.05, "cream", root, (0, 0, size), plane="XY")
    return {}


@builder
def balloon(root, colour="coral", size=0.34):
    """Balloon on a string. Origin is the bottom of the string; floats 1 unit up."""
    kit.ball("balloon", size, colour, root, (0, 0, 1.0 + size), (1, 1, 1.18))
    kit.cone("balloon.knot", size * 0.16, size * 0.2, colour, root, (0, 0, 1.0 - size * 0.12))
    kit.tube("balloon.string", [(0, 0, 0), (0.04, 0, 0.35), (-0.03, 0, 0.7), (0, 0, 0.98)], 0.008, "cream", root)
    return dict(face=(0.0, -size * 0.96, 1.0 + size * 1.05, size * 0.3, size * 0.1))


@builder
def rock(root, size=0.4):
    """Smooth pebble."""
    kit.ball("rock", size, "stone", root, (0, 0, size * 0.55), (1.2, 1, 0.7))
    return dict(face=(0.0, -size * 0.93, size * 0.6, size * 0.3, size * 0.1))


@builder
def puddle(root, size=0.9):
    """Flat round puddle."""
    kit.disc("puddle", size, 0.04, "water", root, (0, 0, 0.005))
    return {}


@builder
def log(root, size=1.0):
    """Short log lying on its side."""
    ob = kit.capsule("log", 0.2 * size, 1.1 * size, "cocoa", root, (0, 0, 0.2 * size))
    ob.rotation_euler = (0, D(90), 0)
    return {}


# ------------------------------------------------------------- friends

@builder
def bird(root, colour="coral", size=1.0):
    """Small round bird. A friend: give it face=True."""
    r = 0.17 * size
    kit.ball("bird.body", r, colour, root, (0, 0, r * 1.25), (1, 1.1, 1))
    kit.cone("bird.beak", r * 0.22, r * 0.4, "sun", root, (0, -r * 1.12, r * 1.2)).rotation_euler = (D(90), 0, 0)
    for sx in (-1, 1):
        kit.ball("bird.wing", r * 0.55, colour, root, (sx * r * 0.92, r * 0.1, r * 1.15), (0.3, 1, 0.75), segments=16)
        kit.capsule("bird.leg", r * 0.06, r * 0.5, "sun", root, (sx * r * 0.35, 0, r * 0.2), segments=8)
    kit.ball("bird.tail", r * 0.3, colour, root, (0, r * 1.05, r * 1.5), (0.6, 1, 0.5), segments=12)
    return dict(face=(0.0, -r * 0.93, r * 1.62, r * 0.36, r * 0.15))


@builder
def butterfly(root, colour="plum", size=1.0):
    """Butterfly: two wing pairs and a tiny body. Floats."""
    kit.capsule("fly.body", 0.022 * size, 0.2 * size, "ink", root, segments=8)
    for sx in (-1, 1):
        kit.ball("fly.wing", 0.12 * size, colour, root, (sx * 0.11 * size, 0, 0.05 * size), (1, 0.2, 1.1), segments=16)
        kit.ball("fly.wing", 0.08 * size, "sun", root, (sx * 0.08 * size, 0, -0.07 * size), (1, 0.2, 1), segments=16)
    return {}


@builder
def spark(root, size=0.2):
    """The idea spark: a small star with four dots. Pops over Piloo's head."""
    kit.star_mesh("spark", size, "sun", root, emit=2.0)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        kit.ball("spark.dot", size * 0.16, "sun", root, (math.cos(a) * size * 1.5, 0, math.sin(a) * size * 1.5),
                 emit=2.0, segments=12)
    return {}


# ================================================================ Prop

class Prop(Animated):
    def __init__(self, kind, at, face=False, name=None, **kw):
        if kind not in BUILDERS:
            raise KeyError(f"no prop '{kind}'. The kit has: {sorted(BUILDERS)}")
        super().__init__(name or kind)
        self.kind = kind
        self.root = kit.empty(f"prop.{self.name}")
        self.root["piloo_prop"] = kind
        info = BUILDERS[kind](self.root, **kw) or {}
        self.has_face = False
        pc = self._prop_chan
        pc("x", 0.0, self.root, "location", 0)
        pc("y", 0.0, self.root, "location", 1)
        pc("z", 0.0, self.root, "location", 2)
        pc("rx", 0.0, self.root, "rotation_euler", 0, D)
        pc("ry", 0.0, self.root, "rotation_euler", 1, D)
        pc("rz", 0.0, self.root, "rotation_euler", 2, D)

        def scale(v, frame):
            self.root.scale = (v, v, v)
            self.root.keyframe_insert("scale", frame=frame)
        self._chan("s", 1.0, scale)
        if face:
            if "face" not in info:
                raise ValueError(f"prop '{kind}' cannot have a face")
            self._add_face(*info["face"])
        x, y, z = self._xyz(at)
        self.channels["x"].value, self.channels["y"].value, self.channels["z"].value = x, y, z
        self.rest()
        self._held = None

    @staticmethod
    def _xyz(at):
        """(x, y) sits on the hill; (x, y, h) floats h above the hill."""
        h = at[2] if len(at) == 3 else 0.0
        return at[0], at[1], kit.hill_z(at[0], at[1]) + h

    def _add_face(self, x, y, z, spread, size):
        """The same two-bead face Piloo has. Nothing else in the show has eyes."""
        self.has_face = True
        self.root["piloo_face"] = True
        self._eyes = []
        for sx in (-1, 1):
            piv = kit.empty("face.blink", self.root, (x + sx * spread, y, z))
            op = kit.empty("face.open", piv)
            eye = kit.ball("face.eye", size, "ink", op, scale=(1, 0.6, 1.16), glossy=True, segments=16)
            kit.ball("face.glint", size * 0.34, "cloud", eye, (-size * 0.3, -size * 0.85, size * 0.4), emit=1.5, segments=8)
            kit.ball("face.cheek", size * 0.8, "coral", self.root,
                     (x + sx * spread * 1.75, y + size * 0.3, z - size * 1.5), (1, 0.4, 0.75), segments=12)
            self._eyes.append((piv, op))

        def chan(idx):
            def setter(v, frame):
                for pair in self._eyes:
                    pair[idx].scale = (1, 1, max(v, 0.06))
                    pair[idx].keyframe_insert("scale", frame=frame)
            return setter
        self._chan("eye_open", 1.0, chan(1))        # 0.3 sleepy, 1 normal, 1.2 wide
        self._chan("blink_open", 1.0, chan(0))      # owned by finish()

    # ------------------------------------------------------------ verbs
    def move_to(self, t, at, dur=1.0):
        x, y, z = self._xyz(at)
        return self.to(t, dur, x=x, y=y, z=z)

    def sky_to(self, t, x, z, dur=1.0):
        """Move a sky prop (made with shot.sky) to x across, real height z."""
        return self.to(t, dur, x=x, z=z)

    def pos(self):
        """Current world position (x, y, z), for look_at()."""
        return (self.get("x"), self.get("y"), self.get("z"))

    def pop_in(self, t):
        """Appear with a soft pop. Call hide() at 0 first."""
        self.cue(t, "pop")
        self.to(t, 0.17, s=1.18)
        return self.to(t + 0.17, 0.17, s=1.0)

    def hide(self, t=0.0):
        return self.to(t, 0.0, s=0.001)

    def pop_out(self, t):
        self.cue(t + 0.1, "pop")
        self.to(t, 0.1, s=1.15)
        return self.to(t + 0.1, 0.12, s=0.001)

    def grow(self, t, scale, dur=1.0):
        self.cue(t, "grow", dur=dur)
        return self.to(t, dur, s=scale)

    def bob(self, t0, t1, amp=0.08, period=2.0):
        """Float gently up and down between t0 and t1."""
        base, t, up = self.get("z"), t0, True
        while t < t1 - 1e-6:
            step = min(period / 2, t1 - t)
            self.to(t, step, z=base + (amp if up else -amp))
            t, up = t + step, not up
        return self.to(t, 0.3, z=base)

    def wiggle(self, t, times=2, angle=12):
        for _ in range(times):
            self.to(t, 0.17, ry=angle)
            t = self.to(t + 0.17, 0.17, ry=-angle)
        return self.to(t, 0.17, ry=0)

    def spin(self, t, turns=1.0, dur=1.0):
        return self.to(t, dur, rz=self.get("rz") + 360 * turns)

    def fall_to(self, t, at, dur=0.6):
        """Drop and land with one soft bounce."""
        x, y, z = self._xyz(at)
        self.to(t, dur, x=x, y=y, z=z)
        self.cue(t + dur, "land")
        self.to(t + dur, 0.17, z=z + 0.12)
        return self.to(t + dur + 0.17, 0.17, z=z)

    def twinkle(self, t, times=2):
        """Pulse (stars, the moon, the idea spark)."""
        self.cue(t, "twinkle")
        for _ in range(times):
            self.to(t, 0.25, s=1.2)
            t = self.to(t + 0.25, 0.25, s=1.0)
        return t

    # ---------------------------------------------------------- holding
    def attach(self, rig_ob, bone, t):
        from .rig import frame_at
        con = self.root.constraints.new("CHILD_OF")
        con.target = rig_ob
        con.subtarget = bone
        con.inverse_matrix.identity()
        f = frame_at(t)
        con.influence = 0.0
        con.keyframe_insert("influence", frame=f - 1)
        con.influence = 1.0
        con.keyframe_insert("influence", frame=f)
        self._held = con
        self._held_scale = self.get("s")
        # in the bone's space: just past the trunk tip
        self.to(t, 0.0, x=0.0, y=0.17, z=0.0, rx=0.0, ry=0.0, rz=0.0)

    def detach(self, t, at):
        from .rig import frame_at
        if self._held is None:
            raise ValueError(f"{self.name} is not being held")
        f = frame_at(t)
        self._held.influence = 1.0
        self._held.keyframe_insert("influence", frame=f - 1)
        self._held.influence = 0.0
        self._held.keyframe_insert("influence", frame=f)
        self._held = None
        x, y, z = self._xyz(at)
        self.to(t, 0.0, x=x, y=y, z=z)

    def finish(self, dur, seed=0):
        if not self.has_face:
            return
        import random
        rnd = random.Random(seed)
        t = rnd.uniform(1.2, 2.6)
        while t < dur - 0.3:
            self.to(t, 1 / style.FPS, blink_open=0.0)
            self.to(t + 2 / style.FPS, 1 / style.FPS, blink_open=1.0)
            t += rnd.uniform(2.8, 5.0)
