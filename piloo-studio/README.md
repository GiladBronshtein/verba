# Piloo Studio

Everything needed to produce **Piloo**, a wordless animated series for
children aged 2-5, with Blender and an AI coding model, without describing
the show again each time.

![Piloo](brand/assets/banner.png)

## What is in here

| Folder | What it is |
|---|---|
| `PLAN.md` | The roadmap: decisions, phases, costs, risks. **Start here.** |
| `bible/requirements.md` | The owner's brief: everything that was asked for, in one place. |
| `.claude/skills/piloo-episode/` | The skill. Tell Claude "make the next Piloo episode" and it follows this. |
| `.claude/skills/piloo-rebuild/` | The skill for a more capable model to redesign everything once (character, logo, channel art, engine). |
| `docs/` | Quality rubric, model readiness test, measurements, upgrade path. |
| `bible/` | The show's rules: series bible, story rules, style guide, sound guide, safety and policy, research evidence. |
| `studio/` | The engine (Python for Blender): the palette, Piloo's model and acting verbs, the hill, props, cameras, sound and music synthesis. |
| `episodes/` | One folder per episode, the registry of what has been made, a backlog of 30 unused ideas, a template. |
| `brand/` | Brand guide, logo, avatar, banner, model sheet, prop sheet, audio logo, YouTube setup and upload checklists. |
| `tools/piloo.py` | One command for every step. |

## Why it stays consistent

Consistency is in code, not in prompts. An episode cannot pick a colour, a
light, a camera or a sound that is not in the library, and `lint` rejects an
episode that breaks the pacing, structure or uniqueness rules. The brand
images are rendered from the same model as the episodes.

## Setup

1. Install [Blender](https://www.blender.org/download/) 5.x and `ffmpeg`.
   A computer with a recent graphics card is strongly recommended (see timings).
2. Open this folder in Claude Code.
3. Try it:

```bash
blender -b -P tools/piloo.py -- status
blender -b -P tools/piloo.py -- lint e001
blender -b -P tools/piloo.py -- board e001      # one still per shot, about a minute
```

(With `pip install bpy` you can run `python tools/piloo.py ...` instead.)

## Making an episode

Ask Claude: *"Make the next Piloo episode"* or *"Make a Piloo episode about a
fallen star"*. The skill takes it through: theme check, beat sheet, shots,
lint, storyboard, preview, final render, thumbnail, metadata. Then **you**
watch the whole video, fill in `review.json`, and run `package`.

```
ideas -> new -> check -> lint -> board -> render -> audio -> assemble -> thumb -> [you review] -> package
```

## Render time

Measured on a 4-core cloud CPU with no graphics card, style 1.0: see
`docs/measurements.md`. A final episode is about 2,200 frames at 1080p. On a
CPU alone that is days; on a modern GPU expect hours. Preview quality is for
checking, final quality for upload.

Everything visual here is **version 1**, a worked example. The plan allows a
more capable model to rebuild it once (`piloo-rebuild`), judged side by side
against this version.

## State of things (be clear-eyed)

- **Works and tested here:** the engine, lint, storyboard, brand renders,
  thumbnail, audio synthesis, video assembly, flash check. The pilot `e001`
  is fully written (20 shots, 3:01) and storyboarded, and a 5-second section
  (the title shot) was rendered, mixed and assembled into a video with sound.
- **Not done:** no full episode has been rendered at final quality. Nobody has
  listened to the audio; it was generated and measured only.
- **Quality level:** a clean, simple clay-toy look. It is not studio feature
  animation and will not become that through prompting. The upgrade path is
  in `docs/upgrade-path.md`.
- **Legal and platform:** the name is not cleared; YouTube is strict with
  AI-assisted kids' content. Read `bible/safety-and-policy.md` before spending money.
