# Upgrade path: how to raise the quality for real

The current look is built entirely from code: balls, capsules and tubes. That
caps the quality. Prompting harder, or a newer model, moves that cap a little.
These steps move it a lot, in order of value for money.

## 1. Hire a character artist once (biggest step)

Pay a professional 3D artist to model and rig Piloo (and the tree, the hill
dressing and 10-15 props) to this brief: `bible/series-bible.md`,
`bible/style-guide.md`, `brand/assets/model-sheet.png`.

Ask for a `.blend` file with:

- one armature, clean deformation, squash and stretch on the body
- controls or shape keys for every channel listed in
  `studio/character.py` (`_register_channels`): eyes open, eye size, happy-arc
  eyes, brows, ear sweep and droop, cheeks, six-joint trunk curl and sway,
  head yaw, pitch and tilt, four legs, tail, blink, breath
- the same proportions, palette and matte surface
- full rights assigned to you in writing

Then one engineering task: replace `Piloo._build()` with code that appends the
artist's file and maps each channel to the rig's controls. Verbs, episodes,
lint, sound and brand renders keep working, because they only talk to
channels. This adapter is **not written yet**; it needs the real file.

## 2. Real music and sound

Commission a composer for a theme built on the G4-C5 call, plus 8 mood
loops matching `studio/audio.py` moods, and a small set of recorded effects.
Keep written licences. The synth stays as a fallback.

## 3. Test with children

See `bible/evidence.md`, "What would make the claim real". Ten to fifteen
children, three questions, and changes to the story rules based on what they
understood. This is what separates an educational show from a nice cartoon.

## 4. An animator's pass on the verbs

A character animator reviews walk, hop, sit and the faces, and tunes timing
and arcs in `studio/character.py` once. Every episode improves.

## 5. Only then: more

Shorts (vertical camera set), a second lead character, new locations. Each is
a style version bump and affects the brand.
