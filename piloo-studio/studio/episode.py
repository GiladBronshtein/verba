"""Episode engine: an episode is a list of shots; a shot is a function that
places Piloo and props on the hill and calls their verbs.

    def build(ep):
        rituals.opening(ep, icon="moon", time="night")

        @ep.shot("sees_moon", dur=7, time="night", cam="full", mood="curious")
        def _(s):
            p = s.piloo(at=(-2, 0), facing=90)
            ...

        rituals.closing(ep, time="night")

Modes: lint (build every shot, check the rules, render nothing), board (one
still per shot), render (all frames). All three run the same build code.
"""
import json
import os
import zlib

import bpy

from . import kit, stage, style
from .character import Piloo
from .props import Prop
from .rig import frame_at

MOODS = ("title", "calm", "curious", "try", "oops", "think", "joy", "lullaby")
SKILLS = ("persistence", "asking for help", "helping a friend", "patience", "sharing",
          "calming down", "trying a new way", "being brave", "being gentle", "taking turns")
REQUIRED_META = ("id", "slug", "title", "goal", "goal_object", "concept", "skill", "time")


class Shot:
    def __init__(self, ep, name, dur, time, cam, look_at, side, push, mood, board_at, lift=0.0):
        self.lift = lift
        self.ep, self.name, self.dur = ep, name, float(dur)
        self.time, self.cam, self.look_at, self.side, self.push = time, cam, look_at, side, push
        self.mood, self.board_at = mood, board_at
        self.cues, self.actors, self.pil = [], [], None
        self.start = 0.0
        self.problems = []

    # ------------------------------------------------------ what a shot can do
    def piloo(self, at=(0.0, 0.0), facing=0.0):
        if self.pil is not None:
            raise ValueError("there is only one Piloo")
        self.pil = Piloo(at, facing)
        self.pil.shot = self
        self.actors.append(self.pil)
        return self.pil

    def prop(self, kind, at, face=False, name=None, **kw):
        p = Prop(kind, at, face=face, name=name or f"{kind}{len(self.actors)}", **kw)
        p.shot = self
        self.actors.append(p)
        return p

    def sky(self, kind, x, z, depth=9.0, face=False, name=None, **kw):
        """A prop in the sky behind the hill: x across, z is real height
        (the hilltop is 0). Move it with prop.sky_to(t, x, z, dur)."""
        p = self.prop(kind, (x, depth, z - kit.hill_z(x, depth)), face=face, name=name, **kw)
        p.depth = depth
        return p

    def spark(self, t):
        """The idea spark over Piloo's head. Use together with piloo.idea(t)."""
        p = self.pil
        sp = self.prop("spark", (p.get("x"), p.get("y") - 0.1, 1.85), name="idea_spark")
        sp.hide(0)
        sp.pop_in(t)
        sp.twinkle(t + 0.4, 1)
        sp.pop_out(t + 1.1)
        return sp

    def cue(self, t, sound, **params):
        if not (-0.01 <= t <= self.dur + 0.01):
            self.problems.append(f"sound '{sound}' at {t:.2f}s is outside the shot (0..{self.dur}s)")
        self.cues.append(dict(t=round(self.start + t, 3), sound=sound, **params))

    # ------------------------------------------------------------- checks
    def _check(self):
        lo, hi = style.SHOT_SECONDS
        if not lo <= self.dur <= hi:
            self.problems.append(f"lasts {self.dur}s; shots must be {lo}-{hi}s")
        if self.mood not in MOODS:
            self.problems.append(f"mood '{self.mood}' is not one of {MOODS}")
        props = [a for a in self.actors if isinstance(a, Prop)]
        if len(props) > style.MAX_PROPS_PER_SHOT:
            self.problems.append(f"{len(props)} props; the limit is {style.MAX_PROPS_PER_SHOT}")
        faces = sum(1 for a in props if a.has_face) + (1 if self.pil else 0)
        if faces > style.MAX_FACES_PER_SHOT:
            self.problems.append(f"{faces} faces; the limit is {style.MAX_FACES_PER_SHOT}")
        for a in self.actors:
            for ch in a.channels.values():
                if ch.last_t is not None and ch.last_t > self.dur + 0.05:
                    self.problems.append(f"{a.name} is still moving at {ch.last_t:.2f}s; the shot ends at {self.dur}s")
                    break
        if self.pil:
            x, y = self.pil.get("x"), self.pil.get("y")
            w, (y0, y1) = style.STAGE_HALF_WIDTH, style.STAGE_DEPTH
            if abs(x) > w + 2.5 or not (y0 - 0.01 <= y <= y1 + 0.01):
                self.problems.append(f"Piloo ends at ({x:.1f}, {y:.1f}), off the stage")
        for ob in bpy.data.objects:
            if ob.type == "FONT":
                self.problems.append(f"text object '{ob.name}': the show has no written words")
            if ob.type in ("MESH", "CURVE"):
                for slot in ob.material_slots:
                    if slot.material is None or not slot.material.name.startswith("piloo."):
                        self.problems.append(f"'{ob.name}' uses a material that is not from the palette")
        if bpy.data.images:
            extra = [i.name for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
            if extra:
                self.problems.append(f"image textures are not allowed: {extra}")


class Episode:
    def __init__(self, meta, folder):
        self.meta, self.folder = meta, folder
        self.shots = []
        self.out = os.path.join(folder, "out")
        self.problems = []
        for k in REQUIRED_META:
            if not meta.get(k):
                self.problems.append(f"META is missing '{k}'")
        if meta.get("skill") and meta["skill"] not in SKILLS:
            self.problems.append(f"META skill '{meta['skill']}' is not one of {SKILLS}")

    def shot(self, name, dur, time="day", cam="full", look_at=(0.0, 0.0), side=0.0, push=0.0,
             mood="calm", board_at=None, lift=0.0):
        def register(fn):
            if any(n == name for n, _, _ in self.shots):
                raise ValueError(f"two shots are called '{name}'")
            self.shots.append((name, dict(dur=dur, time=time, cam=cam, look_at=look_at, side=side,
                                          push=push, mood=mood, board_at=board_at, lift=lift), fn))
            return fn
        return register

    # ---------------------------------------------------------------- run
    def run(self, mode="lint", quality=None, only=None, log=print, still_path=None):
        quality = quality or {"lint": "board", "board": "board", "render": "preview", "thumb": "final"}[mode]
        os.makedirs(self.out, exist_ok=True)
        timeline, cues, problems = [], [], list(self.problems)
        start = 0.0
        for idx, (name, kw, fn) in enumerate(self.shots, 1):
            tag = f"{idx:02d}_{name}"
            shot = Shot(self, name, **kw)
            shot.start = start
            kit.reset_scene()
            stage.build_set(shot.time)
            fn(shot)
            seed = zlib.crc32(f"{self.meta.get('id')}/{name}".encode())
            for i, a in enumerate(shot.actors):
                a.finish(shot.dur, seed + i)
            stage.add_camera(shot.cam, shot.look_at, shot.side, shot.push, shot.dur, shot.lift)
            shot._check()
            problems += [f"shot {tag}: {p}" for p in shot.problems]
            n_frames = int(round(shot.dur * style.FPS))
            timeline.append(dict(shot=tag, start=round(start, 3), dur=shot.dur, frames=n_frames,
                                 mood=shot.mood, time=shot.time, cam=shot.cam))
            cues += shot.cues
            start += shot.dur
            if only and name not in only and tag not in only:
                continue
            if mode == "board":
                scene = stage.setup_render(quality)
                t = shot.board_at if shot.board_at is not None else shot.dur * 0.6
                scene.frame_set(frame_at(t))
                scene.render.filepath = os.path.join(self.out, "board", f"{tag}.png")
                bpy.ops.render.render(write_still=True)
                log(f"board {tag}")
            elif mode == "thumb":
                th = self.meta.get("thumb") or {}
                if th.get("shot") not in (name, tag):
                    continue
                from . import logo
                scene = stage.setup_render("final")
                scene.render.resolution_x, scene.render.resolution_y = 1280, 720
                scene.cycles.samples = 96
                cam = scene.camera
                cam.data.dof.use_dof = False
                mark = logo.wordmark(parent=cam, loc=(-0.335, 0.125, -1.0), size=0.045)   # brand bug, top left
                mark.rotation_euler = (-1.5708, 0, 0)
                scene.frame_set(frame_at(th.get("at", shot.dur / 2)))
                scene.render.filepath = still_path
                bpy.ops.render.render(write_still=True)
            elif mode == "render":
                scene = stage.setup_render(quality)
                folder = os.path.join(self.out, f"frames_{quality}", tag)
                os.makedirs(folder, exist_ok=True)
                for f in range(1, n_frames + 1):
                    path = os.path.join(folder, f"{f:04d}.png")
                    if os.path.exists(path):
                        continue                      # resume: finished frames are kept
                    scene.frame_set(f)
                    scene.render.filepath = path
                    bpy.ops.render.render(write_still=True)
                log(f"rendered {tag} ({n_frames} frames)")

        total = start
        lo, hi = style.EPISODE_SECONDS
        full = not self.meta.get("is_test")
        if full:
            if not lo <= total <= hi:
                problems.append(f"episode runs {total:.0f}s; it must be {lo}-{hi}s")
            names = [n for n, _, _ in self.shots]
            if not names or names[0] != "opening_hook" or "title" not in names[:2]:
                problems.append("the episode must start with rituals.opening()")
            if not names or names[-1] != "goodnight":
                problems.append("the episode must end with rituals.closing()")
            sounds = [c["sound"] for c in cues]
            if "think" not in sounds or "idea" not in sounds:
                problems.append("every episode needs the think() beat followed by idea()")
            if sounds.count("toot_sad") + sum(1 for s in timeline if s["mood"] == "oops") < 2:
                problems.append("the story needs at least two failed tries (mood='oops') before the idea")
            if not any(s["mood"] == "joy" for s in timeline):
                problems.append("the story needs a joyful success (a shot with mood='joy')")
        if self.shots and total / len(self.shots) < style.AVG_SHOT_SECONDS_MIN:
            problems.append(f"average shot is {total / len(self.shots):.1f}s; the show cuts no faster than "
                            f"{style.AVG_SHOT_SECONDS_MIN}s on average")
        data = dict(meta=self.meta, style_version=style.STYLE_VERSION, fps=style.FPS,
                    total=round(total, 3), shots=timeline, cues=sorted(cues, key=lambda c: c["t"]))
        with open(os.path.join(self.out, "timeline.json"), "w") as fh:
            json.dump(data, fh, indent=1)
        return data, problems
