# Measurements (30 Nov 2026, style 1.0)

Machine: cloud container, 4 CPU cores, no GPU, Blender 5.3 (bpy), Cycles.

| What | Size, samples | Time |
|---|---|---|
| Storyboard still | 640x360, 8 | about 3 s |
| Preview frame | 960x540, 16 | about 13 s |
| Thumbnail | 1280x720, 96 | 85 s |
| Avatar | 800x800, 96 | about 50 s |
| Banner | 2560x1440, 64 | about 3 min |
| Whole storyboard of e001 (20 shots, includes building every shot) | | under 1 min |
| Lint of e001 (no rendering) | | about 10 s |
| Audio for e001 (181 s, 101 cues) | | about 1 min |

## What this means for a full episode

e001 is 181 s at 12 drawn frames a second: **2,172 frames**.

| Quality | Per frame here | Whole episode here |
|---|---|---|
| board | 3 s | about 2 hours |
| preview | 13 s | about 8 hours |
| final (1080p, 48 samples) | about 95 s (extrapolated from the thumbnail, not measured) | about 57 hours |

A 4-core CPU is the wrong tool for final renders. Cycles on a current
mid-range or better graphics card is commonly an order of magnitude faster,
which would put a final episode in the range of a few hours. That is an
expectation, not a measurement: time 20 final frames on your own machine in
phase 0 and replace this paragraph with the real number.

Ways to cut time without changing the look: render only changed shots
(`--shots`, frames already on disk are skipped), check motion at `board`
quality, and run `final` once.

## Audio measurements for e001

Integrated loudness -15.2 LUFS, range 6.6 LU, peak -3.1 dBFS, no silent gap
longer than 2 s. Export normalises to -16 LUFS. These are numbers only;
**nobody has listened to it yet**.

## Pipeline test

A 5-second section (the title shot) was rendered, mixed and assembled to
H.264 with AAC sound, and passed the flash check. Full-length assembly uses
the same code path but has not been run.
