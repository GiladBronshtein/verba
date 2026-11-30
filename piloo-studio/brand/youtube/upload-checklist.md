# Upload checklist (per episode)

Start only when `tools/piloo.py package <id>` has produced `out/upload/`.

## Files

- `eNNN_final.mp4` - 1920x1080, 24 fps, H.264, AAC 48 kHz, -16 LUFS
- `thumbnail.png` - 1280x720, under 2 MB, a real frame, no text
- `metadata.json` - titles and descriptions per language

## In YouTube Studio

1. Upload the mp4 as **Private**.
2. Title and description: paste the `en` entry.
3. Thumbnail: upload `thumbnail.png`.
4. Playlists: as listed in `metadata.json`.
5. Audience: **Yes, it's made for kids**. Age restriction: none.
6. Altered content: animation that is clearly unrealistic is exempt; answer
   "No" unless YouTube's question has changed. Read the question each time.
7. Paid promotion: none.
8. Tags: from `metadata.json`.
9. Language: no linguistic content (verify the option name). Captions: none.
10. Category: Film & Animation.
11. Subtitles tab > Add language: for every language in `metadata.json`, paste
    the translated **title and description**. This is what lets the video be
    found in that language; it is the main growth lever for a wordless show.
12. Wait for HD processing and the checks to finish. Watch the processed
    video once on a phone with the sound on.
13. Schedule or publish. Same weekday and hour every week.

## After publishing

- Set the registry entry's `status` to `published` and add the video URL.
- 48 hours later, note average view duration and the retention dip points in
  the episode folder (`notes.md`). No personal data is involved.

## Title pattern

`Piloo and the <Thing> <one emoji> Wordless Cartoon for Kids | Piloo Ep. N`

- The thing first, then the format, then the series and number.
- One emoji, matching the thing. No capitals for shouting, no "!!!", no
  "learn", "educational", "best", "for babies".
- Under 70 characters where the language allows.

## Thumbnail pattern

- The success moment (`thumb` in META), Piloo large, the thing clearly visible.
- No text, no arrows, no circles, no shocked faces that are not in the episode.
- The wordmark sits top-left (added by `thumb`).
