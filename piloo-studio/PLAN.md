# Piloo - master plan

Status on 30 Nov 2026: the production system is built and tested up to
storyboards. No episode is finished. This plan takes it from here to a
running channel. It does not depend on any particular model release.

Who does what: **You** = the owner. **Model** = Claude in this folder, using
the `piloo-episode` skill. **Pro** = a paid professional (optional).

---

## Decisions only you can make (do these first)

| # | Decision | My recommendation | Why |
|---|---|---|---|
| D1 | Name | Keep "Piloo" as the working name; clear it before launch | Short, sayable everywhere, the logo is built on it. Two unrelated trademark filings exist; the Italian slang issue is real but small. See `bible/safety-and-policy.md`. |
| D2 | One lead or many characters | One lead (Piloo) plus friends from the cast kit | Children attach to a character, and a recurring lead is the difference between a show and generated filler. |
| D3 | Wordless | Keep, and add one "ask your child" question per description | Universal reach. The cost is no language learning; co-viewing is the fix. See `bible/evidence.md`. |
| D4 | Quality ceiling | Decide if the code-built look is enough | If you want a visibly higher level, budget for a character artist (`docs/upgrade-path.md`, step 1). No model release replaces this. |
| D5 | Episode length | 3:00-4:30 | Matches attention at ages 3-5 for wordless stories and keeps render cost sane. Compilations give long watch time. |
| D6 | AI disclosure | Say it plainly in the channel description | Hiding it is the bigger risk if a parent or YouTube asks. |
| D7 | Budget | Set a number for phases 0-3 | See "Costs". |
| D8 | Rebuild with a newer model | Allow one rebuild before launch, gated by side-by-side comparison with v1 | A better model may well design a better character. It can also drift. One rebuild, then freeze. |

---

## Phase 0 - Prepare (now, before any new model)

Goal: on the day a better model arrives, nothing but production remains.

- [ ] **You:** make decisions D1-D7.
- [ ] **You:** move this folder to its own private repository. It does not
      belong in the Verba repo.
- [ ] **You:** install Blender 5.x and ffmpeg on the machine that will
      render. A recent GPU matters more than anything else here.
- [ ] **You:** run `lint e001` and `board e001`, and open
      `episodes/e001_reach_the_moon/out/board.png`. This is the look. Decide D4.
- [ ] **You:** play `brand/assets/audio-logo.wav` and run `audio e001`, then
      listen to `out/audio.wav`. Nobody has heard these yet. If the sound is
      not good enough, plan for a composer (`docs/upgrade-path.md`, step 2).
- [ ] **You:** check the YouTube handle, the domain and the trademark databases.
- [ ] **You (optional, Pro):** commission the character rig.
- [ ] **You (optional, Pro):** find an early-childhood educator to review
      `bible/` (half a day of their time).
- [ ] **Model:** run `docs/model-readiness-test.md` with today's best model
      to get a baseline score.

Exit: decisions made, machine renders a storyboard, baseline score recorded.

## Phase 1 - Model readiness (day one of any new model)

Goal: know in two hours whether the new model is better at this job, with
numbers instead of impressions.

- [ ] **Model:** run `docs/model-readiness-test.md` unchanged.
- [ ] **You:** score it with `docs/quality-rubric.md`; compare with the baseline.
- [ ] Decide: produce with it, or keep the previous model.

Exit: a recorded score and a go or no-go.

## Phase 1b - Rebuild (optional, 1-2 weeks, once)

The owner's intent is that a more capable model rebuilds everything: the
character, the logo, the channel art and how the videos are made. Version 1
in this folder is the worked example and the fallback.

- [ ] Only if the model passed phase 1. A model that cannot follow the system
      should not redesign it.
- [ ] **Model:** follow the `piloo-rebuild` skill: three directions as real
      renders, then character, world, brand, sound, proof, freeze.
- [ ] **You:** pass each gate yourself. Pick the direction, compare the new
      model sheet with v1 side by side, listen to the sound, score the new
      e001 with the rubric.
- [ ] Keep v1 if v2 is not clearly better. Do not rebuild twice.

Exit: one frozen style (v1 or v2), tagged, with every brand asset regenerated.

## Phase 2 - Pilot (1-2 weeks)

Goal: one finished episode that passes the rubric and a human review.

- [ ] **Model:** preview-render e001; fix what the motion shows.
- [ ] **You:** watch the preview; give notes; repeat up to three rounds.
- [ ] **Model:** final render, thumbnail, metadata.
- [ ] **You:** review, sign `review.json`, `package e001`.
- [ ] **Model + You:** write down every rule the pilot taught you into
      `bible/`. The bible is allowed to change now, and only now, cheaply.
- [ ] Freeze: tag the repository `style-1.0`.

Exit: `e001_final.mp4` scoring at least 3 on every rubric line.

## Phase 3 - Launch set (2-3 weeks)

Goal: three episodes and proof that children understand them.

- [ ] **Model:** e002 and e003 from `episodes/season-1.md`.
- [ ] **You:** comprehension test with 10-15 children aged 3-5 (friends'
      children, a kindergarten, with parents' consent): what did Piloo want,
      why did it not work, what worked. Method in `bible/evidence.md`.
- [ ] **Model + You:** change `bible/story-rules.md` from what the children
      did not understand. Re-cut if needed.
- [ ] **You:** create the channel with `brand/youtube/channel-setup.md`.

Exit: three packaged episodes, test notes, channel configured and private.

## Phase 4 - Launch (week 1 of the channel)

- [ ] Publish e001, e002, e003 over one week with `upload-checklist.md`.
- [ ] Add title and description translations for all 15 languages.
- [ ] Do nothing else. No promotion spend until retention data exists.

## Phase 5 - Season 1 (weeks 2-12)

- [ ] One episode a week, in the order in `episodes/season-1.md`.
- [ ] After each: note retention dips; one lesson into the bible.
- [ ] After episode 5 and 10: a 20-minute compilation.
- [ ] After episode 12: season review (below).

---

## What "good" means (the bar)

"The best ever" cannot be planned or checked. This can:

1. Every episode scores 3+ on every line of `docs/quality-rubric.md`, and
   the season average rises.
2. At least 70% of test children can say what Piloo wanted and what worked.
3. Zero items a parent could object to (the review checklist).
4. Any two frames from any two episodes look like the same show.

## Numbers to watch (starting targets, adjust after 5 episodes)

| Signal | Target | Meaning if missed |
|---|---|---|
| Viewers still watching at 0:30 | 65% | the hook is weak |
| Average percentage viewed | 55% | the middle drags; look at try 2 |
| Returning viewers after 8 weeks | rising | no attachment to the character |
| Views from non-English regions | over half | translations are working |
| Policy warnings | 0 | stop and read the policy page again |

These targets are my assumptions, not industry facts.

## Season review (after episode 12)

Continue only if: retention is at or near target, production takes under two
working days of your time per episode, and you still like the show. Otherwise
stop, or invest in the upgrade path, before making 40 more of the same.

---

## Costs (rough estimates, not quotes)

| Item | Estimate | Needed? |
|---|---|---|
| Rendering: a PC with a recent GPU, or cloud GPU hours | PC you own, or tens of dollars per episode in the cloud | yes |
| Model usage per episode (writing, storyboard rounds, fixes) | tens of dollars; unknown for future models | yes |
| Your time per episode (notes, full review, upload) | 3-6 hours | yes |
| Trademark search and filing, one class, one region | several hundred to low thousands of dollars | before launch |
| Character artist: model and rig, one-off | roughly 1,500-5,000 dollars | only for D4 |
| Composer: theme and mood loops, one-off | roughly 500-3,000 dollars | optional |
| Educator review | a few hundred dollars | recommended |

Income: made-for-kids videos earn little per view, and nothing before 1,000
subscribers and 4,000 watch hours. Plan for this to cost money for at least
the first season.

## Risks

| Risk | Chance | Effect | What the plan does |
|---|---|---|---|
| YouTube treats the channel as mass-produced AI content | medium | demonetised or removed | one episode a week, human review, unique stories, open disclosure |
| The look is not good enough to stand out | medium-high | no growth | D4 decision early; artist upgrade path |
| The synthesised sound is poor | unknown until you listen | children leave early | listen in phase 0; composer path |
| New model is not much better at Blender | real | plan slips | readiness test; the system works with current models |
| Wordless stories are not understood | medium | low retention | child test in phase 3 before launch |
| Name conflict | low-medium | rebrand | clear the name before spending on it; the name lives in one place in code |
| Render time on your machine | depends on GPU | slow cadence | measure in phase 0 (`docs/measurements.md`) |
| You lose interest reviewing every week | real | channel stalls or review gets skipped | season review; never automate the review |
