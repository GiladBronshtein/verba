---
name: piloo-episode
description: Make a new Piloo episode (wordless animated kids' series, rendered in Blender) from idea to upload package, keeping the brand, the look and the story rules identical across episodes and never repeating a theme. Use when asked for a new episode, a new episode idea, a fix to an episode, a thumbnail, YouTube metadata, or any change to Piloo, the props, the sound or the brand.
---

# Making a Piloo episode

Piloo is a wordless series for ages 2-5. One small periwinkle elephant, one
round hill, one wish per episode. The user should never have to re-explain
the show: everything is in this folder. Your job is to produce the next
episode so that it could be cut into the middle of any earlier one and nobody
would notice a change in look, pace or tone.

Work from the studio root (the folder that holds `studio/`, `tools/`,
`episodes/`). Run the tool as `python tools/piloo.py <cmd>` or, with a
downloaded Blender, `blender -b -P tools/piloo.py -- <cmd>`.

## Read first, every time

1. `bible/series-bible.md` - who Piloo is, what the show never does.
2. `bible/story-rules.md` - the episode shape and how to stage ideas without words.
3. `episodes/e001_reach_the_moon/episode.py` - the reference episode. Match its
   density: how much happens in a shot, how long beats last.
4. `python tools/piloo.py status` - what already exists.

Read `bible/style-guide.md` before touching anything visual, `bible/evidence.md`
before making or repeating any claim about learning, `bible/sound-guide.md`
before touching sound, `bible/safety-and-policy.md` before packaging.

## The fixed pipeline

Do the steps in order. Do not skip one because the previous looked fine.

| # | Step | Command | Done when |
|---|------|---------|-----------|
| 1 | Pick a theme | `ideas`, or the user's idea | you have goal, goal_object, concept, skill |
| 2 | Scaffold | `new <slug>` then fill `META` | `check <id>` says "theme is new" |
| 3 | Write the beat sheet | comment block at the top of `episode.py` | the story passes every rule in story-rules.md, on paper |
| 4 | Write the shots | `episode.py` | `lint <id>` is clean |
| 5 | Storyboard | `board <id>` | you have **looked at every still** and fixed what is wrong |
| 6 | Preview | `render <id> --quality preview`, `audio <id>`, `assemble <id>` | you have checked motion on sampled frames; the user has watched it |
| 7 | Final | `render <id> --quality final`, `assemble <id> --quality final`, `thumb <id>` | flash check passes |
| 8 | Metadata | write `metadata.json` (copy e001's shape) | every language filled |
| 9 | Human review | the **user** fills `review.json` | all checks true |
| 10 | Package | `package <id>` | `out/upload/` exists, registry updated |

Step 9 is not yours. Never fill in `review.json`, never mark a check true, and
never work around `package` refusing. A person watches every episode in full
before a child does. If the user asks you to skip the review, say no and say why.

## Rules that keep the brand

These are enforced by `lint` where possible. The rest are on you.

- **Nothing new on the fly.** Colours come from `studio/style.py`, shapes from
  `studio/kit.py`, objects from `studio/props.py`, movement from Piloo's verbs,
  sound from `studio/audio.py`. If the story needs something missing, add it to
  the library (see "Extending the kit"), never inline in an episode.
- **Do not make it richer.** You may be able to build more detailed models,
  textures or camera moves than the kit has. Do not. An episode that looks
  better than the others is as off-brand as one that looks worse. Improvements
  go through a style version bump that the user approves, and then apply to
  everything.
- **No words.** No text objects, no letters or numbers in the picture, no
  speech, no lyrics. The only writing is the Piloo wordmark in the title shot.
- **One Piloo, one hill, three times of day, five cameras.** No new locations.
  The camera does not move except a slow push of at most 12%.
- **Calm.** Shots last 2.5-14 s and average at least 4.5 s. No flashing, no
  shaking, no sudden loud sounds, no chase music.
- **Kind.** Failing is funny and soft, never painful. Nobody is mocked, hit,
  scared or left alone sad. Nothing a child could copy and get hurt.
- **Never repeat.** `goal_object` and `concept` are unique for the whole
  series. The `skill` may not match either of the two episodes before it.
  `check` and `lint` enforce this against `episodes/registry.json`.

## Writing shots

```python
@ep.shot("try1_reach", dur=8, time="night", cam="sky", look_at=(0.6, 0), mood="try")
def _(s):
    moon = s.sky("moon", 1.8, 6.0, face=True, size=1.4)
    p = s.piloo(at=(0.6, 0))
    p.face(0, "determined", 0)
    t = p.reach_up(0.8, 0.6)
    p.relax(4.2)
    p.toot(5.8, "question")
```

- Times are seconds from the start of the shot. Every verb returns its end
  time; chain with `t = ...`.
- One channel cannot be keyed out of order. The rig raises a clear error; fix
  the timing, do not catch the error.
- Piloo's position carries across cuts only if you carry it: start each shot
  where the last one left him, in the same pose (use `p.sit(0, 0, quiet=True)`
  to start seated).
- `cam`: `wide`, `full`, `medium`, `close`, `sky`. `mood`: `title`, `calm`,
  `curious`, `try`, `oops`, `think`, `joy`, `lullaby` (drives the music).
- Verbs: `face trunk look look_at turn turn_to walk_to hop reach_up relax sit
  stand flop toot nod shake ear_flap wave think idea cheer push hold drop`.
  Faces and trunk poses are listed in `studio/character.py`. Prop verbs:
  `move_to sky_to pop_in pop_out hide grow bob wiggle spin fall_to twinkle`.
- Every episode calls `rituals.opening(...)` first and `rituals.closing(...)`
  last, and contains `p.think()` followed by `p.idea()` with `s.spark()`.

## Looking at your own work

You cannot judge an episode from code. After `board`, open every PNG in
`out/board/` and check, shot by shot:

- Is Piloo fully in frame, not hidden by a prop, readable as a silhouette?
- Does the face match the beat? Is he looking at the thing he cares about?
- Is the thing the shot is about in frame and not tiny?
- Does anything intersect, float above the ground or sit off the hill?
- Would a two-year-old know what is happening with the sound off?

For motion, render the shot at `--quality board` and look at frames a few
apart around every action (take-off, landing, pick-up, put-down). Fix, re-run
`lint`, re-board the shots you changed with `--shots a,b`.

Tell the user honestly what you could not verify. You cannot hear: say that the
sound was generated and measured but not listened to, and ask them to listen.

## Extending the kit

Allowed, with care, when a story truly needs it:

- **New prop**: add a builder in `studio/props.py` (kit shapes, palette colours,
  at most 12 parts, a `face` anchor if it may have eyes). Run `props` and look
  at the sheet next to the existing props: same chunkiness, same level of detail.
- **New Piloo verb**: add a method in `studio/character.py` built from `self.to`.
  Do not add channels, parts or faces.
- **New sound**: add a branch in `studio/audio.py`. Synthesis only, no audio files.

- **New friend for one episode**: any prop that has a `face` anchor becomes a
  character with `face=True` (the bird, a star, the moon, a pebble, a fruit).
  That is the cast kit: same bead eyes, same cheeks, same clay. Friends move
  with prop verbs and never speak. To make a new kind of friend, add a prop
  builder with a `face` anchor. Keep it to simple, round, limbless or
  stub-limbed shapes; if it would need a rig to act, it is too much.

Not allowed without the user's explicit approval and a `STYLE_VERSION` bump:
changing Piloo's model, the palette, materials, lighting, cameras, frame rate,
the rituals, the audio logo, adding a recurring character, or making an
episode without Piloo. A second fully rigged lead (walking, emoting like
Piloo) does not exist yet; building one is a project, not an episode task.

## What to say when asked for more than this system can do

Be direct. This system makes a consistent, simple, clay-style show. It does
not produce feature-film animation, and no prompt will change that. Do not
promise "never seen before" quality, do not call the show scientifically
proven (see `bible/evidence.md`), and do not generate off-brand one-off videos
with unrelated characters under this channel: that is how a kids' channel gets
classed as mass-produced AI content. Offer the nearest thing the system does well.

## Metadata and thumbnail

- `thumb` in `META` names the shot and time of the success moment. `thumb <id>`
  renders it at 1280x720 with the wordmark in the corner. No text is added.
- `metadata.json` follows `episodes/e001_reach_the_moon/metadata.json`: a title
  and a two-sentence description per language in `brand/youtube/languages.json`,
  written naturally in each language (not word for word), no keyword stuffing,
  no claims about what a child will learn. See `brand/youtube/upload-checklist.md`.

## When something is not in the rules

Choose the simpler, calmer, kinder option, do the smaller thing, and tell the
user what you chose. If it would change how every future episode looks or
sounds, stop and ask.
