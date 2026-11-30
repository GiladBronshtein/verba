"""The parts of an episode that never change. Children learn the pattern and
wait for it; the pattern is also the brand. Do not vary these per episode.

    opening(ep, icon=...)   8s hook is written by the episode; then the title card
    closing(ep)             the same goodnight every time
"""
from . import logo


def opening(ep, icon, hook, time="day", icon_kw=None):
    """`hook` is the episode's own 6-9 second cold open: hook(shot) shows what
    Piloo will want today. `icon` is the prop kind shown on the title card in
    place of a written title (the show has no words)."""

    @ep.shot("opening_hook", dur=8.0, time=time, cam="full", mood="curious")
    def _(s):
        hook(s)

    @ep.shot("title", dur=5.0, time="day", cam="wide", look_at=(0, 0.5), mood="title", board_at=3.6)
    def _(s):
        s.prop("cloud", (-4.6, 5.0, 4.0), size=1.1).move_to(0, (-4.0, 5.0, 4.0), 5.0)
        s.prop("cloud", (4.9, 6.0, 4.6), size=0.9).move_to(0, (4.4, 6.0, 4.6), 5.0)
        mark = logo.wordmark(loc=(-logo.WIDTH * 0.9 / 2, 1.2, 1.75), size=0.9)
        mark["piloo_prop"] = "logo"
        p = s.piloo(at=(-0.9, -0.2), facing=0)
        thing = s.prop(icon, (1.25, -0.2, 0.0 if _on_ground(icon) else 0.9), **(icon_kw or {}))
        thing.hide(0)
        p.face(0.2, "happy")
        p.wave(0.5, 2)
        s.cue(0.6, "toot_hello")
        thing.pop_in(2.4)
        p.look_at(2.5, (1.25, -0.2, 0.9))
        p.face(2.6, "wonder")
        p.ear_flap(3.0, 2)
        p.look(4.0)
        p.face(4.0, "happy")


def closing(ep, time="dusk"):
    @ep.shot("goodnight", dur=9.0, time=time, cam="full", look_at=(0.6, 0), mood="lullaby", push=0.06,
             board_at=4.5)
    def _(s):
        s.prop("tree", (2.3, 1.2))
        star = s.prop("star", (-1.6, 3.0, 3.3), face=True, size=0.3)
        star.hide(0)
        p = s.piloo(at=(-1.4, 0), facing=90)
        t = p.walk_to(0.3, (0.9, 0.3))
        t = p.turn(t, 0)
        p.sit(t)
        p.face(t, "happy")
        star.pop_in(t + 0.6)
        p.look_at(t + 0.9, (-1.6, 3.0, 3.3))
        p.wave(t + 1.5, 2)
        s.cue(t + 1.6, "toot_bye")
        star.twinkle(t + 2.6, 2)
        p.look(t + 3.6)
        p.face(t + 3.8, "sleepy", 0.8)
        p.trunk(t + 3.8, "droop", 0.8)


def _on_ground(kind):
    return kind not in ("star", "moon", "sun", "cloud", "butterfly", "spark")
