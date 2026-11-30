# Story rules

## The shape (every episode)

| Part | Time | What happens | Mood |
|---|---|---|---|
| Hook | 0:00-0:08 | The thing Piloo will want appears. No setup. | curious |
| Title | 0:08-0:13 | The same title shot: wordmark, Piloo waves, pi-loo. The episode's object pops in beside Piloo as its "title". | title |
| Wish | ~25 s | Piloo meets the thing and wants it. One clear want. | curious |
| Try 1 | ~25 s | The obvious way. Fails softly. | try, oops |
| Try 2 | ~35 s | A bigger or cleverer version of the same way. Fails. | try, oops |
| Try 3 (optional) | ~30 s | Something lucky arrives; nearly works. Fails. | try, oops |
| Think | ~10 s | Piloo stops, sits, thinks. Then the spark. | think |
| New way | ~40 s | A different kind of answer, not a bigger push. It works. | joy |
| Share | ~10 s | Piloo enjoys it with the thing or the friend. | joy |
| Goodnight | 9 s | The same closing. | lullaby |

`rituals.opening` and `rituals.closing` supply the title and the goodnight;
never rewrite them. Use e001 as the measure for how much fits in each part.

## The idea must be a new way

The lesson of the whole series is "when it does not work, stop and try
differently". So the solution may never be: trying harder, getting lucky,
magic, or a friend simply doing it for Piloo. It is one of:

- look at it from another place (e001)
- do it slower or more gently
- use a different thing that was in view from the start
- ask a friend to do one half
- wait
- want something slightly different (the rock becomes a seat)

Plant the answer early: whatever solves it must be visible, unremarked, in an
earlier shot.

## Staging without words

- **One idea per shot.** If you need "and then", cut.
- **Show the want with eyes.** Piloo looks at the thing, then the camera sees
  the thing, then Piloo again with the face changed. Use `look_at`.
- **Size tells distance and difficulty.** Use the `sky` camera when the goal is
  out of reach; `close` for feelings; `full` for doing.
- **Count with rhythm.** Three wiggles with three `pick` sounds reads as
  one-two-three. Never show numerals.
- **Feelings in order.** Face first, then body, then toot. A beat of stillness
  before every change of mind.
- **Time passing** is a change of sky (`day` to `dusk` to `night`), never a
  caption or a clock.
- **The think beat** is always `p.think()` seated, then `p.idea()` with
  `s.spark()`. It is the show's ritual for self-regulation; keep it unhurried
  (3 seconds of thinking minimum).

## Pace

- 18-26 shots. Average shot at least 4.5 s; e001 averages 9 s. Slower is on-brand.
- Leave 0.5 s of stillness at the start and end of each shot.
- At most one new prop introduced per shot.
- Never more than three actions by Piloo without a pause to look or feel.

## Originality

Folk patterns (rule of three, try-fail-think) are free. Specific stories are
not. Do not retell a picture book, film or episode of another show, and do
not borrow a character design, a named place or a tune. If an idea reminds
you of a specific existing work, change the goal or the solution until it
does not, and say so to the user.

## Checklist before `board`

- [ ] The want is clear in the first 20 seconds without sound.
- [ ] Each failed try fails for a visible reason.
- [ ] The answer was in view earlier.
- [ ] The answer is a new way, not more force.
- [ ] No beat could scare or be copied dangerously (falls are low and soft;
      water is ankle deep; nothing goes in a mouth; no climbing above Piloo's
      own height except onto soft blocks, ending in a soft plop).
- [ ] Piloo ends happier and a little wiser, and thanks whoever helped.
