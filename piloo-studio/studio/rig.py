"""Pose-to-pose animation on named channels.

Everything that moves (Piloo, props) is an `Animated`. A channel is a name
mapped to one or more Blender properties. The only way to animate is:

    thing.to(t, dur, channel=value, ...)

which holds the previous value until `t`, then arrives at the new value at
`t + dur`. Times are seconds from the start of the shot. Calls on the same
channel must be made in time order; the rig raises if they are not, because
out-of-order keys are the usual cause of pops and slides.
"""
from . import style


def frame_at(t):
    """Shot time in seconds -> frame number (shots start at frame 1)."""
    return 1 + int(round(t * style.FPS))


class Channel:
    def __init__(self, default, setter):
        self.default = default
        self.setter = setter      # setter(value, frame) -> inserts keyframes
        self.value = default
        self.last_t = None


class Animated:
    def __init__(self, name):
        self.name = name
        self.channels = {}
        self.shot = None          # set by the Shot that owns it

    # -- registration helpers -------------------------------------------
    def _chan(self, name, default, setter):
        self.channels[name] = Channel(default, setter)

    def _prop_chan(self, name, default, target, path, index=-1, fn=None):
        """Channel that drives one property (optionally through fn)."""
        def setter(value, frame, target=target, path=path, index=index, fn=fn):
            v = fn(value) if fn else value
            if index >= 0:
                getattr(target, path)[index] = v
            else:
                setattr(target, path, v)
            target.keyframe_insert(path, frame=frame, index=index)
        self._chan(name, default, setter)

    # -- the one animation primitive ------------------------------------
    def to(self, t, dur=0.0, **values):
        for name, value in values.items():
            if name not in self.channels:
                raise KeyError(f"{self.name} has no channel '{name}'. Channels: {sorted(self.channels)}")
            ch = self.channels[name]
            if ch.last_t is not None and t < ch.last_t - 1e-6:
                raise ValueError(
                    f"{self.name}.{name}: key at {t:.2f}s is before the previous key at "
                    f"{ch.last_t:.2f}s. Write actions in time order (or they overlap: "
                    f"shorten the earlier action).")
            if ch.last_t is None or t > ch.last_t + 1e-6:
                ch.setter(ch.value, frame_at(t))           # hold
            ch.setter(value, frame_at(t + dur))            # arrive
            ch.value = value
            ch.last_t = t + dur
        return t + dur

    def get(self, name):
        return self.channels[name].value

    def rest(self):
        """Key every channel at its current value on frame 1."""
        for ch in self.channels.values():
            ch.setter(ch.value, 1)
            ch.last_t = 0.0

    def cue(self, t, sound, **params):
        if self.shot is not None:
            self.shot.cue(t, sound, **params)
