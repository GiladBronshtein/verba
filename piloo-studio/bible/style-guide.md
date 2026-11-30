# Style guide (style version 1.0)

The numbers live in `studio/style.py`. This page explains them. If the two
disagree, the code wins and this page is the bug.

## Look in one sentence

A soft clay toy on a small round hill, lit like a sunny nursery: round shapes,
matte surfaces, six bright colours, a locked-off camera.

## Palette

| Name | Hex | Use |
|---|---|---|
| piloo | #7F9BF7 | Piloo's body, the wordmark |
| piloo_dark | #5468CF | brows, curl, tail tuft |
| sun | #FFC83A | inner ears, stars, sun, idea spark |
| coral | #FF7B69 | cheeks, accents, avatar background |
| cream | #FFF3DA | tummy, toes, moon |
| ink | #2A2440 | eyes only |
| grass / leaf / cocoa | #86D873 / #3DB07A / #A56C4B | hill, plants, wood |
| water / berry / plum / stone / cloud | #57D3DE / #F26BA9 / #8E63D9 / #B7B2D2 / #FFFFFF | props |
| sky_* / far_* / grass_night | see style.py | sets only |

Brand trio for anything off-screen (channel art, documents): **periwinkle,
sun, coral**, on cream or white. Free-choice prop colours come from
`style.ACCENTS`. No other colours, no gradients on objects, no black, no grey.

## Surface

One recipe: Principled BSDF, roughness 0.58, sheen 0.35, subsurface 0.22.
Eyes are the only glossy thing. No textures, transparency, metal, glass,
outlines or particles. Glow is plain emission on sky objects and the spark.

## Shape

- Built from balls, capsules, soft blocks, discs, tubes and the chubby star.
- Chunky: nothing thinner than a flower stem. No sharp corners.
- A prop is 12 parts or fewer. If it needs more, it is too detailed for the show.
- Faces are always the same kit: two ink beads with a glint, two coral cheeks.

## Piloo's proportions

Height 1.35 units. Head as big as the body. Ears wider than the head. Legs are
stumps. Do not restyle per episode; `brand/assets/model-sheet.png` is the
reference and must not change between episodes.

## Sets and light

Three sets (`day`, `dusk`, `night`) share one rig: a soft sun from front-left,
a rim light from behind, sky light. Night is told by sky colour and stars;
Piloo is as bright at night as by day. No dark scenes, no coloured mood
lighting, no lens effects besides gentle depth of field on `close`, `medium`
and `full`.

## Camera

Five presets (`wide`, `full`, `medium`, `close`, `sky`), all locked off, eye
level or lower, never tilted. Optional slow push up to 12%. `side` slides the
camera sideways for a three-quarter view. No zooms, pans, shakes, POV shots or
over-the-shoulder shots.

## Motion

- 12 drawings a second (on twos), held poses, squash and stretch on every
  jump and landing, a blink every 2-5 seconds, breathing always.
- Movement is toddler-speed: walking 0.85 units per second.
- One thing moves at a time when possible.

## Render

Cycles (looks the same on any machine; EEVEE is not used). Standard view
transform. `board` 640x360 for stills, `preview` 960x540 for checking,
`final` 1920x1080 at 48 samples with denoising.

## Changing the style

Any change to the above is a new style version: bump `STYLE_VERSION`, re-run
`brand`, `sheet` and `props`, update this page, and note it in the registry.
Old episodes are not re-rendered unless the user asks.
