"""e000 - <Title>.

Story in three sentences: what Piloo wants, why the first tries fail, what new
way works.
"""
from studio import kit, rituals   # noqa: F401

META = dict(
    id="e000",
    slug="the_slug",
    title="",            # English working title, e.g. "Piloo and the Fallen Star"
    goal="",             # one sentence: "Piloo wants to ..."
    goal_object="",      # the one thing the episode is about: "star"
    concept="",          # the one idea a child can take away: "up and down"
    skill="",            # one of studio.episode.SKILLS
    time="day",          # day | dusk | night  (the set for most of the episode)
    thumb=dict(shot="", at=0.0),   # the frame for the thumbnail: the moment of success
)


def build(ep):

    def hook(s):
        """8 seconds, no setup: show the thing Piloo will want today."""
        p = s.piloo(at=(-0.6, 0))
        p.face(0.5, "wonder")

    rituals.opening(ep, icon="star", hook=hook, time=META["time"])

    # act 1: the wish (2-3 shots)
    # try 1, oops (2-3 shots)
    # try 2, oops (2-4 shots)
    # optional try 3, oops
    # think -> idea (1 shot, uses p.think() then p.idea() and s.spark())
    # the new way works (2-3 shots, mood="joy")

    @ep.shot("example", dur=6, time=META["time"], cam="full", mood="curious")
    def _(s):
        p = s.piloo(at=(0, 0))
        p.face(0.3, "happy")
        p.toot(1.0, "hello")

    rituals.closing(ep, time="dusk")
