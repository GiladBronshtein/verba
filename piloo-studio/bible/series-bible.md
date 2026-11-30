# Piloo - series bible

## One line

A small elephant on a small round hill wants something, fails kindly a few
times, stops to think, and finds a new way. No words. Three to four minutes.

## Audience

- Core: ages 3-5. Watchable from 2. Not designed for under 2.
- Watched on a phone, a tablet or a TV, often on repeat, often with the sound low.
- The buyer is the parent. The parent's question is "is this safe and calm
  enough to leave on?" Every choice below answers yes.

## Promise to parents

Calm, kind, wordless, the same every time. Nothing to translate, nothing to
skip, nothing that sells.

## Piloo

- A young elephant. About four in human terms. Neither boy nor girl is ever
  stated or shown; no clothes, bows or lashes. In documents use "Piloo", not
  "he" or "she", where it reads naturally.
- Periwinkle body, huge round ears that are sunny yellow inside, coral cheeks,
  cream tummy and toes, one dark curl on the head, bead eyes, no visible mouth.
- Talks only in toots. The two-note call (G4 then C5: "pi-loo") is the
  hello, the brand sound and the name.
- Temperament: curious first, stubborn second, gentle always. Gets frustrated
  and shows it (ears down, a sad toot, a sit-down sigh) but never throws,
  hits, blames or gives up for good.
- What Piloo cannot do: fly, do magic, use tools a small child could not use.
  Solutions are small and physical.
- The trunk is the hand: it reaches, carries, points, waves, hugs and thinks
  (tip tucked under the chin).

## The world

- One round hill under a big sky. Day, dusk or night. One round tree. Flowers,
  far hills, clouds or stars. Nothing else is permanent.
- Everything is soft clay: round, matte, chunky, no sharp edges, no textures.
- Things may have a face (two bead eyes and cheeks): the moon, a star, a bird,
  a pebble. They never speak. At most two faces besides Piloo in a shot.
- No humans, no hands from off-screen, no screens, vehicles, weapons, money,
  food brands, holidays, flags or writing.

## What an episode is about

Each episode has exactly one of each, recorded in `episodes/registry.json`:

| Field | Meaning | Repeat rule |
|---|---|---|
| goal | "Piloo wants to ..." in one sentence | never |
| goal_object | the one thing it is about (moon, star, puddle) | never |
| concept | one idea a small child can see (near and far, float and sink) | never |
| skill | how Piloo copes (list in `studio/episode.py`) | not in the 2 episodes before |

The concept is shown, not taught. Nobody points at the camera, nothing is
named, counted aloud or quizzed. If a parent can say the concept in three
words after watching, it worked.

## Tone rules

- Failure is funny for Piloo too, a beat later. A flop is a soft plop.
- Sad beats last under ten seconds and always end with something that comforts
  or interests Piloo.
- Help is asked for and given freely. Friends are thanked (a wave, a toot).
- Success is shared: Piloo looks at the friend or the thing, not at the camera.
- The end is always quiet: the same goodnight on the hill.

## Never

Villains, chases, fights, tricks played on others, laughing at someone,
danger played for thrills, potty humour, kissing, food as reward, shopping,
phones, "subscribe" asks, fourth-wall breaks, baby talk sounds that imitate
real words in any language, references to other shows.

## Runtime and format

- Story 3:00-4:30 (lint enforces). 16:9, 1920x1080, animated at 12 fps and
  delivered at 24 fps. Wordless audio: synthesised effects and music.
- Longer watch time comes from compilations of finished episodes (5 episodes
  per 20 minutes), never from stretching one story.
