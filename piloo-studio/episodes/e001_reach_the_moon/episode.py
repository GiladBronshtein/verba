"""e001 - Piloo and the Moon.

The pilot and the reference episode. When in doubt about how busy a shot may
be, how long a beat lasts or how an idea is staged without words, copy this.

Story: Piloo wants to touch the moon. Stretching, jumping, stacking and
floating all fail, because the moon is far away. He stops and thinks, then
finds a new way: he lines his trunk up under the moon and "holds" it.
"""
from studio import kit, rituals

META = dict(
    id="e001",
    slug="reach_the_moon",
    title="Piloo and the Moon",
    goal="Piloo wants to touch the moon",
    goal_object="moon",
    concept="near and far",
    skill="trying a new way",
    time="night",
    thumb=dict(shot="catch", at=6.0),      # the frame used for the thumbnail
)

MX = 1.8                      # where the moon hangs for most of the night
STACK = (1.9, 0.2)            # where the blocks get stacked
B = 0.42                      # block size
LOW = 0.95                    # the moon late at night: low enough to "sit" on the trunk (tuned with the catch camera)


def build(ep):

    # ---------------------------------------------------------------- hook
    def hook(s):
        s.prop("tree", (-3.1, 1.7))
        moon = s.sky("moon", MX + 0.4, -2.4, face=True)
        p = s.piloo(at=(-0.6, 0), facing=15)
        p.sit(0, 0, quiet=True)
        p.face(0, "sleepy", 0)
        p.trunk(0, "droop", 0)
        s.cue(1.0, "grow", dur=3.2)
        moon.sky_to(1.0, MX + 0.4, 1.75, 3.4)
        p.face(3.2, "surprised", 0.2)
        p.look_at(3.2, (MX + 0.4, 9, 1.75))
        p.stand(3.5)
        p.trunk(3.5, "rest", 0.4)
        p.face(4.6, "wonder")
        p.toot(5.4, "question")
        moon.twinkle(6.5, 2)

    rituals.opening(ep, icon="moon", hook=hook, time="night", icon_kw=dict(size=0.5, face=True))

    # ------------------------------------------------------- act 1: the wish
    @ep.shot("hello_moon", dur=10, time="night", cam="sky", look_at=(0.6, 0), mood="curious")
    def _(s):
        s.prop("tree", (-3.4, 1.8))
        moon = s.sky("moon", MX, 6.0, face=True, size=1.4)
        moon.bob(0, 6.0, 0.08, 4.0)
        p = s.piloo(at=(-1.8, 0), facing=90)
        t = p.walk_to(0.3, (0.6, 0))
        t = p.turn(t + 0.1, 0)
        p.look_at(t, (MX, 9, 6.0))
        p.face(t, "happy")
        t = p.wave(t + 0.5, 2)
        s.cue(t - 1.6, "toot_hello")
        moon.twinkle(6.6, 2)
        p.face(7.2, "joy")
        p.ear_flap(7.6, 2)
        p.face(8.6, "wonder")

    @ep.shot("wants_moon", dur=8, time="night", cam="close", look_at=(0.6, 0), side=0.9, mood="curious", push=0.06)
    def _(s):
        p = s.piloo(at=(0.6, 0))
        p.face(0, "wonder", 0)
        p.look(0, yaw=12, pitch=34, dur=0)
        p.trunk(1.2, "up", 1.4)
        p.to(2.8, 0.5, trunk_side=10)
        p.to(3.4, 0.5, trunk_side=-6)
        p.to(4.0, 0.4, trunk_side=0)
        p.trunk(4.6, "rest", 0.5)
        p.face(5.2, "determined")
        p.look(5.2, pitch=10)
        p.nod(6.0, 2)

    # ---------------------------------------------- try 1: stretch and jump
    @ep.shot("try1_reach", dur=8, time="night", cam="sky", look_at=(0.6, 0), mood="try")
    def _(s):
        moon = s.sky("moon", MX, 6.0, face=True, size=1.4)
        p = s.piloo(at=(0.6, 0))
        p.face(0, "determined", 0)
        p.reach_up(0.8, 0.6)
        p.to(1.8, 0.5, squash=1.2)
        for i in range(4):                               # trembling with effort
            p.to(2.3 + i * 0.34, 0.17, roll=2.5)
            p.to(2.47 + i * 0.34, 0.17, roll=-2.5)
        s.cue(2.4, "toot_effort")
        p.to(3.7, 0.2, roll=0)
        p.relax(4.2, 0.5)
        p.face(4.4, "oops")
        p.look_at(5.2, moon.pos())
        p.toot(5.8, "question")
        moon.to(6.4, 0.3, eye_open=1.2)

    @ep.shot("try1_hop", dur=10, time="night", cam="sky", look_at=(0.6, 0), mood="try")
    def _(s):
        moon = s.sky("moon", MX, 6.0, face=True, size=1.4)
        p = s.piloo(at=(0.6, 0))
        p.face(0, "determined", 0)
        p.look(0, pitch=30, dur=0)
        t = p.hop(0.5, 0.5)
        t = p.hop(t + 0.15, 0.85, air=0.6)
        p.trunk(t, "high", 0.25)
        t = p.hop(t + 0.3, 1.2, air=0.75)
        p.look(t, dur=0.3)
        t = p.flop(t + 0.1)
        s.cue(t, "toot_sad")
        p.look_at(8.0, moon.pos())
        moon.wiggle(8.4, 1, 5)

    @ep.shot("oops1", dur=6, time="night", cam="medium", look_at=(0.6, 0), side=0.8, mood="oops")
    def _(s):
        s.prop("block", STACK, colour="coral", size=B)
        p = s.piloo(at=(0.6, 0))
        p.sit(0, 0, quiet=True)
        p.face(0, "sad", 0)
        p.trunk(0, "droop", 0)
        p.look(0, pitch=-10, dur=0)
        p.to(0.8, 0.6, squash=1.05)                      # a sigh
        p.to(1.4, 0.8, squash=0.95)
        p.to(2.2, 0.5, squash=1.0)
        p.look(3.2, yaw=48, pitch=-4)                    # notices something to the side
        p.face(3.6, "wonder")
        p.ear_flap(4.2, 1)

    # --------------------------------------------------- try 2: build a tower
    @ep.shot("sees_blocks", dur=8, time="night", cam="full", look_at=(0.6, 0.2), mood="curious")
    def _(s):
        a = s.prop("block", STACK, colour="coral", size=B)
        b = s.prop("block", (-0.5, -0.3), colour="sun", size=B)
        c = s.prop("block", (-1.2, 0.5), colour="water", size=B)
        p = s.piloo(at=(0.6, 0))
        p.sit(0, 0, quiet=True)
        p.face(0, "wonder", 0)
        p.look(0, yaw=48, dur=0)
        a.wiggle(0.8, 1)                                 # one...
        s.cue(0.8, "pick")
        p.look(1.8, yaw=-50)
        b.wiggle(2.3, 1)                                 # two...
        s.cue(2.3, "pick")
        c.wiggle(3.3, 1)                                 # three
        s.cue(3.3, "pick")
        p.look(4.2, pitch=30)                            # ...and up at the moon
        p.face(4.6, "happy")
        p.stand(5.0)
        p.trunk(5.0, "rest", 0.4)
        p.look(5.6)
        p.toot(6.2, "call")

    @ep.shot("try2_stack", dur=13, time="night", cam="full", look_at=(0.6, 0.2), mood="try")
    def _(s):
        s.prop("block", STACK, colour="coral", size=B)
        b = s.prop("block", (-0.5, -0.3), colour="sun", size=B)
        c = s.prop("block", (-1.2, 0.5), colour="water", size=B)
        p = s.piloo(at=(0.6, 0))
        p.face(0, "determined", 0)
        t = p.walk_to(0.3, (0.3, -0.3))
        t = p.turn(t, -90)
        t = p.trunk(t, "sniff", 0.3)
        p.hold(b, t)
        t = p.trunk(t, "point", 0.3)
        t = p.turn(t + 0.1, 90)
        t = p.walk_to(t, (0.95, 0.2), face_travel=False)
        p.drop(b, t + 0.2, (STACK[0], STACK[1], B))
        t = p.trunk(t + 0.3, "rest", 0.3)
        t = p.walk_to(t + 0.1, (-0.45, 0.5))
        t = p.trunk(t, "sniff", 0.3)
        p.hold(c, t)
        t = p.trunk(t, "point", 0.3)
        t = p.turn(t + 0.1, 90)
        t = p.walk_to(t, (0.95, 0.2), face_travel=False)
        t = p.trunk(t, "up", 0.3)
        p.drop(c, t + 0.1, (STACK[0], STACK[1], 2 * B))
        t = p.trunk(t + 0.2, "rest", 0.3)
        p.face(t, "happy")
        p.ear_flap(t + 0.3, 2)

    @ep.shot("try2_climb", dur=11, time="night", cam="sky", look_at=(1.3, 0), mood="try")
    def _(s):
        moon = s.sky("moon", MX, 5.7, face=True, size=1.4)
        a = s.prop("block", STACK, colour="coral", size=B)
        b = s.prop("block", (STACK[0], STACK[1], B), colour="sun", size=B)
        c = s.prop("block", (STACK[0], STACK[1], 2 * B), colour="water", size=B)
        p = s.piloo(at=(0.95, 0.2), facing=90)
        p.face(0, "determined", 0)
        t = p.hop(0.6, 0.7, to=STACK, air=0.6, onto=3 * B)
        t = p.turn(t + 0.1, 0)
        t = p.reach_up(t + 0.1, 0.5)
        for blk, ang in ((a, 3), (b, 5), (c, 7)):        # the tower wobbles
            blk.wiggle(t + 0.2, 2, ang)
        p.face(t + 0.3, "oops")
        p.to(t + 0.3, 0.25, roll=6)
        p.to(t + 0.55, 0.3, roll=-7)
        t = p.to(t + 0.85, 0.3, roll=8)
        c.fall_to(t + 0.1, (2.9, 0.5), 0.5)              # and tumbles, softly
        b.fall_to(t + 0.2, (2.6, -0.5), 0.5)
        p.to(t, 0.55, x=1.0, y=-0.1, z=kit.hill_z(1.0, -0.1), roll=-18)
        p.to(t, 0.5, squash=1.0, lean=0, leg_fl=0, leg_fr=0)
        p.look(t)
        s.cue(t + 0.55, "land")
        t = p.to(t + 0.55, 0.2, roll=0)
        t = p.flop(t)
        t = p.shake(t + 0.4, 2)
        p.look_at(t + 0.4, moon.pos())
        p.toot(t + 1.1, "sad")

    @ep.shot("oops2", dur=7, time="night", cam="medium", look_at=(1.0, -0.1), side=-0.6, mood="oops")
    def _(s):
        s.prop("block", STACK, colour="coral", size=B)
        s.prop("block", (2.6, -0.5), colour="sun", size=B)
        s.prop("block", (2.9, 0.5), colour="water", size=B)
        p = s.piloo(at=(1.0, -0.1))
        p.sit(0, 0, quiet=True)
        p.face(0, "sad", 0)
        p.trunk(0, "droop", 0)
        p.look(0, pitch=-12, dur=0)
        p.to(1.0, 0.6, squash=1.05)
        p.to(1.6, 0.8, squash=0.95)
        p.to(2.4, 0.5, squash=1.0)
        p.look(3.6, yaw=-50, pitch=10)                   # something floats in from the left
        p.face(4.0, "wonder")
        p.ear_flap(4.6, 1)

    # ------------------------------------------------- try 3: float up
    @ep.shot("balloon_comes", dur=8, time="night", cam="full", look_at=(0.4, 0), mood="curious")
    def _(s):
        s.prop("block", STACK, colour="coral", size=B)
        s.prop("block", (2.6, -0.5), colour="sun", size=B)
        s.prop("block", (2.9, 0.5), colour="water", size=B)
        bal = s.prop("balloon", (-3.4, 0, 1.5), colour="berry")
        p = s.piloo(at=(1.0, -0.1))
        p.sit(0, 0, quiet=True)
        p.face(0, "wonder", 0)
        p.look(0, yaw=-50, pitch=10, dur=0)
        s.cue(0.2, "whoosh", dur=1.5)
        bal.move_to(0.2, (-0.25, 0, 1.2), 3.4)
        bal.bob(3.6, 7.6, 0.06, 2.4)
        p.stand(1.6)
        p.trunk(1.6, "rest", 0.4)
        p.look(2.6, yaw=-40, pitch=30)                   # the balloon goes up...
        p.look(3.6, yaw=20, pitch=40)                    # ...the moon is up
        p.face(4.4, "happy")
        p.look(4.6)
        t = p.walk_to(4.9, (0.55, 0))
        t = p.turn(t, -90)
        p.trunk(t, "up", 0.4)

    @ep.shot("try3_float", dur=13, time="night", cam="sky", look_at=(0.3, 0), mood="try")
    def _(s):
        moon = s.sky("moon", MX, 5.7, face=True, size=1.4)
        bal = s.prop("balloon", (-0.25, 0, 1.2), colour="berry")
        p = s.piloo(at=(0.55, 0), facing=-90)
        p.trunk(0, "up", 0)
        p.face(0, "determined", 0)
        z0, b0 = p.get("z"), bal.get("z")
        s.cue(1.0, "grow", dur=2.6)
        p.to(1.0, 3.0, z=z0 + 1.6)                       # up they go
        bal.to(1.0, 3.0, z=b0 + 1.6)
        p.to(1.2, 0.6, leg_fl=18, leg_fr=-18, leg_bl=-14, leg_br=14)
        p.to(1.8, 0.6, leg_fl=-18, leg_fr=18, leg_bl=14, leg_br=-14)
        p.to(2.4, 0.6, leg_fl=18, leg_fr=-18, leg_bl=-14, leg_br=14)
        p.to(3.0, 0.6, leg_fl=0, leg_fr=0, leg_bl=0, leg_br=0)
        p.face(1.8, "joy")
        p.look_at(4.2, moon.pos())
        p.face(4.4, "wonder")
        p.to(4.6, 0.5, squash=1.12)                      # still too far
        p.to(5.3, 0.4, squash=1.0)
        bal.grow(5.6, 0.72, 2.6)                         # the balloon gets tired
        p.face(5.8, "oops")
        p.to(5.8, 2.6, z=z0)
        bal.to(5.8, 2.6, z=b0 - 0.25)
        s.cue(8.4, "land")
        p.to(8.4, 0.1, squash=0.85)
        p.to(8.5, 0.25, squash=1.0)
        s.cue(8.8, "whoosh", dur=1.0)
        bal.move_to(8.8, (-5.5, 0, 4.5), 1.2)            # and flies away
        p.trunk(8.8, "rest", 0.4)
        p.look(8.9, yaw=10, pitch=25)
        t = p.turn(10.0, 0)
        p.look(t, dur=0.3)
        t = p.flop(t + 0.1)
        p.toot(t + 0.3, "sad")

    @ep.shot("oops3", dur=7, time="night", cam="close", look_at=(0.55, 0), side=-0.7, mood="oops")
    def _(s):
        p = s.piloo(at=(0.55, 0))
        p.sit(0, 0, quiet=True)
        p.face(0, "sad", 0)
        p.trunk(0, "droop", 0)
        p.look(0, pitch=-14, dur=0)
        p.to(1.0, 0.6, squash=1.05)
        p.to(1.6, 0.9, squash=0.94)
        p.to(2.5, 0.5, squash=1.0)
        s.cue(3.4, "twinkle")                            # the moon calls
        p.look(3.9, yaw=-14, pitch=28)
        p.face(4.3, "wonder", 0.4)

    # ---------------------------------------------------- stop, think, idea
    @ep.shot("think", dur=11, time="night", cam="medium", look_at=(0.55, 0), side=0.7, mood="think")
    def _(s):
        p = s.piloo(at=(0.55, 0))
        p.sit(0, 0, quiet=True)
        p.face(0, "wonder", 0)
        p.look(0, yaw=-14, pitch=28, dur=0)
        p.trunk(0, "droop", 0)
        t = p.think(0.8, 3.2)
        p.look(t, yaw=-14, pitch=28)                     # looks at the moon...
        p.trunk(t + 0.2, "up", 0.8)                      # ...lifts the trunk toward it
        p.to(t + 1.2, 0.5, trunk_side=-14)               # ...moves it across
        p.to(t + 1.8, 0.5, trunk_side=4)
        p.look(t + 1.4, yaw=0, pitch=14, tilt=6)
        t = t + 2.6
        p.to(t - 0.15, 0.1, trunk_side=0)
        p.idea(t)
        s.spark(t)
        p.stand(t + 1.3)
        p.nod(t + 1.9, 2)

    @ep.shot("idea_walk", dur=8, time="night", cam="wide", look_at=(-0.3, 0.3), mood="curious")
    def _(s):
        s.prop("tree", (-3.6, 1.9))
        moon = s.sky("moon", -1.0, LOW, face=True)
        p = s.piloo(at=(0.55, 0))
        p.face(0, "happy", 0)
        p.look_at(0.3, moon.pos())
        t = p.walk_to(1.0, (-0.6, 0))
        t = p.turn(t, 0)
        p.look(t, pitch=24)                              # not yet under it...
        p.face(t, "think")
        t = p.hop(t + 0.7, 0.3, to=(-1.0, 0), air=0.4)   # one more hop to the side
        p.face(t, "determined")
        p.look(t, dur=0.3)
        moon.twinkle(t + 0.4, 1)

    @ep.shot("catch", dur=12, time="night", cam="full", look_at=(-1.0, 0), lift=0.35, mood="joy", board_at=6.0)
    def _(s):
        moon = s.sky("moon", -1.0, LOW, face=True)
        p = s.piloo(at=(-1.0, 0))
        p.face(0, "determined", 0)
        p.look(0.5, pitch=16, dur=0.4)
        p.trunk(1.2, "high", 2.0)                        # slowly, slowly...
        s.cue(3.2, "put")
        moon.twinkle(3.2, 1)                             # the moon sits on the trunk
        p.face(3.3, "surprised", 0.15)
        p.face(4.4, "joy")
        p.to(5.4, 0.9, trunk_side=7)                     # it sways with him
        moon.to(5.4, 0.9, x=-0.82)
        p.to(6.3, 1.2, trunk_side=-7)
        moon.to(6.3, 1.2, x=-1.18)
        p.to(7.5, 0.8, trunk_side=0)
        moon.to(7.5, 0.8, x=-1.0)
        s.cue(8.6, "toot_yay")
        p.to(8.5, 0.15, squash=1.07)
        p.to(8.65, 0.5, squash=1.0)
        p.face(9.6, "proud")

    @ep.shot("moon_wink", dur=9, time="night", cam="wide", look_at=(-1.0, 9.0), lift=LOW + 2.66, mood="joy")   # a portrait of the moon
    def _(s):
        moon = s.sky("moon", -1.0, LOW, face=True)
        s.sky("star", -3.4, 2.6, size=0.26).twinkle(4.0, 2)
        s.sky("star", 1.5, 2.9, size=0.2).twinkle(5.2, 2)
        moon.to(1.0, 0.25, eye_open=1.2)
        moon.to(2.0, 0.15, eye_open=0.08)                # a slow, happy blink
        moon.to(2.5, 0.2, eye_open=1.0)
        moon.twinkle(3.4, 2)
        moon.wiggle(5.0, 2, 6)
        moon.to(6.6, 0.15, eye_open=0.08)
        moon.to(7.0, 0.2, eye_open=1.0)

    @ep.shot("cheer", dur=10, time="night", cam="full", look_at=(-1.0, 0), lift=0.35, mood="joy")
    def _(s):
        moon = s.sky("moon", -1.0, LOW, face=True)
        p = s.piloo(at=(-1.0, 0))
        p.face(0, "proud", 0)
        p.trunk(0, "high", 0)
        p.look(0, pitch=16, dur=0)
        p.trunk(0.8, "rest", 0.8)                        # he lets the moon go...
        moon.sky_to(1.6, -1.0, 2.3, 2.4)                 # ...and it floats back up
        p.look(1.6, pitch=30, dur=0.6)
        p.look(4.2, dur=0.3)
        t = p.cheer(4.4)
        p.look(t, pitch=30)
        p.wave(t + 0.2, 2)
        moon.twinkle(t + 0.8, 2)

    rituals.closing(ep, time="night")
