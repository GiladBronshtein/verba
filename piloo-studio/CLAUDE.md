# Piloo Studio

A production system for "Piloo", a wordless animated series for ages 2-5,
built in Blender from Python. Everything about the show (character, look,
story shape, sound, brand, YouTube setup) is defined in this folder so that
no episode has to be described from scratch.

- To make or change an episode, use the `piloo-episode` skill
  (`.claude/skills/piloo-episode/SKILL.md`) and follow it exactly.
- `studio/style.py` is the only place a colour, size limit or render setting
  may be defined. `studio/character.py` is Piloo's model sheet. Changing
  either is a brand change: ask the user first.
- `episodes/registry.json` is the memory of what has been made. Themes never repeat.
- A person must watch every finished episode and sign `review.json` before it
  is packaged. Never sign it for them.
- Report honestly: say what you rendered and looked at, and what you did not.
  You cannot hear the audio.

Commands: `python tools/piloo.py --help`.
