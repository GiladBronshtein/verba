"""The Piloo wordmark, built from tubes and rings. No font is involved, so
there is nothing to license and the logo is always in the show's own clay.

Origin: left end of the baseline. Faces -Y. Width is about 3.8 units at size 1.
"""
from . import kit

WIDTH = 3.78


def wordmark(parent=None, loc=(0, 0, 0), size=1.0, colour="piloo", dot="coral", fill="sun"):
    root = kit.empty("logo", parent, loc)
    root.scale = (size, size, size)
    th = 0.115                      # stroke radius
    x = th
    # P: stem and bowl
    kit.tube("logo.P.stem", [(x, 0, 0), (x, 0, 0.7), (x, 0, 1.42)], th, colour, root)
    kit.ring("logo.P.bowl", 0.36, th, colour, root, (x + 0.36, 0, 1.42 - 0.36))
    x += 0.36 * 2 + th + 0.26
    # i: stem and dot
    kit.tube("logo.i.stem", [(x, 0, 0), (x, 0, 0.4), (x, 0, 0.76)], th, colour, root)
    kit.ball("logo.i.dot", th * 1.25, dot, root, (x, 0, 1.16))
    x += th * 2 + 0.2
    # l
    kit.tube("logo.l.stem", [(x, 0, 0), (x, 0, 0.7), (x, 0, 1.42)], th, colour, root)
    x += th + 0.2
    # oo: Piloo's two ears, sunny inside
    for _ in range(2):
        kit.ring("logo.o", 0.36, th, colour, root, (x + 0.36, 0, 0.38))
        if fill:
            kit.disc("logo.o.fill", 0.27, 0.12, fill, root, (x + 0.36, 0, 0.38)).rotation_euler = (1.5708, 0, 0)
        x += 0.72 + th * 2 + 0.04
    return root
