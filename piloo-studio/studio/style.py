"""Piloo brand constants. The single source of truth for the look.

Nothing outside this file may define a colour, a frame rate, a resolution or a
render setting. If a value is not here, it is not part of the brand.
Changing anything here changes every future episode, so it needs a new
STYLE_VERSION and a note in bible/style-guide.md.
"""

STYLE_VERSION = "1.0"

# ---------------------------------------------------------------- palette
# sRGB hex. Every material in every episode comes from this table.
PALETTE = {
    # Piloo
    "piloo":      "#7F9BF7",   # body, periwinkle
    "piloo_dark": "#5468CF",   # brows, tail tuft, shadow side accents
    "sun":        "#FFC83A",   # inner ears, stars, sun, idea spark
    "coral":      "#FF7B69",   # cheeks, accents
    "cream":      "#FFF3DA",   # toes, moon, highlights
    "ink":        "#2A2440",   # eyes only
    # world
    "grass":      "#86D873",
    "leaf":       "#3DB07A",
    "cocoa":      "#A56C4B",
    "cloud":      "#FFFFFF",
    "water":      "#57D3DE",
    "berry":      "#F26BA9",
    "plum":       "#8E63D9",
    "stone":      "#B7B2D2",
    "sky_day_top":      "#6FC3FF",
    "sky_day_low":      "#FFEACB",
    "sky_dusk_top":     "#7A6BE0",
    "sky_dusk_low":     "#FFB48A",
    "sky_night_top":    "#1B2A7E",
    "sky_night_low":    "#A586F0",
    "grass_night":      "#63C7A0",
    # far hills (set dressing only)
    "far_day":          "#A9E89C",
    "far_dusk":         "#F2B38F",
    "far_night":        "#3F97A6",
}

# Colours a prop may use for "free choice" parts (blocks, balls, flowers).
ACCENTS = ["sun", "coral", "berry", "water", "plum", "leaf"]

# ---------------------------------------------------------------- surface
# One surface recipe for everything: matte soft clay. No textures, no
# transparency, no metal, no glass. Eyes are the only glossy thing.
CLAY_ROUGHNESS = 0.58
CLAY_SHEEN = 0.35
CLAY_SUBSURFACE = 0.22        # light glows a little through the clay: soft, toy-like
EYE_ROUGHNESS = 0.12

# ---------------------------------------------------------------- time
FPS = 12                 # animated "on twos"; the delivered file is 24 fps
DELIVERY_FPS = 24

# ---------------------------------------------------------------- pacing
EPISODE_SECONDS = (180, 270)   # 3:00 - 4:30 story, hard limits
SHOT_SECONDS = (2.5, 14.0)     # per-shot hard limits
AVG_SHOT_SECONDS_MIN = 4.5     # calm cutting; lint fails below this
MAX_PROPS_PER_SHOT = 14        # complexity budget (set dressing included)
MAX_FACES_PER_SHOT = 3         # Piloo + at most two other things with eyes

# ---------------------------------------------------------------- render
QUALITY = {
    #            width height samples
    "board":   (640,  360,  8),    # storyboard stills
    "preview": (960,  540,  16),   # animation check
    "final":   (1920, 1080, 48),   # upload master
}
VIEW_TRANSFORM = "Standard"   # keeps palette colours true
MAX_BOUNCES = 3

# ---------------------------------------------------------------- stage
HILL_RADIUS = 13.0       # the world is a small round hill; top is z = 0
STAGE_HALF_WIDTH = 4.0   # Piloo stays within x in [-4, 4]
STAGE_DEPTH = (-1.5, 2.5)  # and y in [-1.5, 2.5]


def srgb_to_linear(hex_colour):
    h = hex_colour.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def colour(name):
    """Linear RGBA for a palette name. Raises on anything off-palette."""
    if name not in PALETTE:
        raise KeyError(f"'{name}' is not a brand colour. Use one of: {sorted(PALETTE)}")
    return srgb_to_linear(PALETTE[name])
