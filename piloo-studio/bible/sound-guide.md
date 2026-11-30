# Sound guide

All sound is synthesised by `studio/audio.py`. No recordings, no samples, no
licensed music: nothing can be claimed by anyone else, and episode 50 sounds
like episode 1.

## Layers

1. **Voice** - Piloo's toot, a soft reedy toy-trumpet. Kinds: `hello`, `bye`,
   `yay`, `question`, `sad`, `effort`, `call`.
2. **Actions** - made automatically by verbs: steps, boing, land, plop, pop,
   pick, put, twinkle, idea, think, grow, whoosh, splash.
3. **Music** - one continuous bed, C major, 96 bpm, kalimba, soft bass and
   pad. Each shot's `mood` chooses chords and how busy it is. Music ducks
   under voice and actions.

## The audio logo

G4 (short) then C5 (long): "pi-loo", followed by three rising bells. It plays
in the title shot of every episode and is the channel's sound. Never change
the notes, never use it for anything sad. `toot("bye")` is its mirror, C5 then
G4, and belongs to the goodnight.

## Rules

- No speech, no singing, no words in any language, no sounds that mimic words.
- Nothing sudden or loud. The mix is soft-limited to -3 dB peak and normalised
  to -16 LUFS on export.
- Silence is allowed and good: the think beat is nearly quiet.
- Same action, same sound, always. Do not vary a boing for comedy.
- To add a sound, add a branch to `sfx()` built from the same simple waves.

## Honest limit

The model that builds an episode cannot hear it. The numbers (peak, loudness,
cue count) are checked; whether it is pleasant is the reviewer's call. If the
user replaces the music with composed or licensed tracks later, keep the audio
logo and keep written proof of the licence.
