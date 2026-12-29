# Art polish

## Art polish loop

Find the weakest live frame. Compare the target silhouette with the same action at play size. Repair the lighting, pose or camera responsible, then replay the approach and contact.

Art polish loop


## Art polish loop

Compare the current playable screen with the approved target. Fix the
visible problems and reshoot the affected view. The visual reviewer (the owner or someone they name) reviews the current desktop
and phone openings for supported platforms in each shipped locale, plus one mid-play frame and one result. Record the
decision on that build. The catalogue profile requires the polish rounds below.

Start with the frozen desktop and portrait target, the action strip and the reference
matches in `design/art.md`. For an existing package that lacks a target, make it before
the next round. Shoot and record round 0 on the playable slice. Pin the build, seed, action
path, locale, viewport and capture moment so the same question can be checked after a change.

### Each round N

Use the [shared play capture](playtest-review.md#shared-play-capture) across rounds. Compare the same object,
decision and result cause with their moving evidence. Prioritize a fix that makes
the stake, choice or next try clearer in ordinary play.

1. **Capture the same decisions.** Start from the preceding round's frozen evidence or
   capture a new before shot if the playable build changed. Cover
   opening, crowded decision, signature action and both endings on desktop and phone.
   `npx --no-install ga art-shots <dir> --round N --all` covers the fixed shot plan on both viewports
   after the fix. Its informed replay uses the default locale and may supply only wins.
   Capture omitted beats in each shipped locale on its target layouts, including
   a narrow supported phone with the longest strings. Use targeted recaptures while iterating.
2. **Compare three views of the same moment.** Arrange the live shot, its visual target
   and the closest board image at comparable content scale. Use the target to check camera,
   actor-to-object placement, depth, value hierarchy and HUD footprint. Use the board and
   [review rubric §5](art-review.md#5-comparison-procedure-pairwise-against-the-references)
   to check finish at thumbnail size and at 100%, with the diagnostic views for the defect.
   Name the shot, target, reference and first unmet criterion. Mark unmatched moments. Use
   before/after only to confirm the fix under the same conditions.
3. **Repair the cause.** Inspect the renderer, layer order, actual assets and input targets.
   Fix the worst 3–5 defects, with flagship blockers first. Start with the camera, focal
   scale, usable cast and consequential action when those are wrong. Use the
   repair recipes. Keep domain rules and world coordinates
   stable when changing presentation.
4. **Recheck in motion.** Reproduce each defect on the same seed, action and locale and
   reshoot earlier fixes that share the same layer. Run `npx --no-install ga record <dir> --round N --losing`
   after the fixes. Watch desktop and phone at normal speed, then scrub idle and the
   largest action from anticipation through settle. Use a matching local capture if the
   recorder misses a beat. A still or an older clip cannot close a motion claim.
   Run `npx --no-install ga art-check <dir> --only art` and read A15–A17 under `details.live.details.staging`.
   For an overlap, record the covered face, body or object and the offending plate. For
   floating or popping, inspect the foot and its surface on the same frame and follow the
   root across the transition. For a late response, time the first visible actor cue and then
   the physical impact separately. Add a staging case for each reproducible regression.
   [Browser witness and style-specific repairs](art-direction.md).
5. **Check for stalled repairs.** If a flagship defect survives two comparable rounds,
   reopen the camera, art line, cast rig or state choreography that produced it. Prove the
   replacement on the same beat before polishing nearby details. Keep the original target
   and log any approved change of direction.
6. **Log** `qa/art/ROUND_NN.md`:

   ````markdown
   ```json
   {"round": 3, "flagshipDefects": 2, "ratings": {"silhouette": 3, "material": 2, "lighting": 3, "animation": 2, "effects": 3, "composition": 3, "palette": 3, "ui": 2, "identity": 3}, "fixed": ["..."]}
   ```
   ## Defects (worst first, with shot files)
   ## Fixes (files, what changed, root cause)
   ## Evidence (target, board frame, before → after, clip timestamps and coverage)
   ## Still open
   ````

   `flagshipDefects` counts the distinct flagship-level defects still visible **after** this
   round's fixes. Record a row per compared beat with the target path, board frame,
   before/after paths, clip times if relevant, seed or action, viewport, locale, criterion
   and remaining gap. Rate all nine dimensions against the reference board using the weakest
   evidenced shot. List unassessed coverage explicitly and resolve it before claiming a
   clean round. Record the automated checks and the motion ratings from rubric §5.5.
7. **Share the evidence.** `npx --no-install ga art-board <dir>` builds `qa/art/board.html` from references,
   shot metrics and round logs. Share it with the comparison rows and clips. Run the
   affected `npx --no-install ga validate <dir> --only ...` suites to check for play and layout regressions.

### Stop

Get a cold read on the playable slice while camera, cast and choreography are still cheap
to change. For completion, keep the existing minimum of five rounds, the last two each
logging `flagshipDefects: 0`, and the final full shot set from `--all`. Honor any tighter
package limits. A separate session
following [ga-art-review](art-review.md) must pass that same round and build.

Treat every failed criterion and flagship defect from review as open on its cited beat.
Add its viewport, locale and action to the regression evidence, repair and reshoot it, then
earn the clean streak on the revised build and request fresh independent review. If a fix
requires revisiting art direction, return to the playable proof. If the production budget
ends, report the remaining defects and stop the work with art acceptance pending.

### Release checks

- Finish the scene materials and give different characters recognizable silhouettes. Use lighting
  to clarify form and keep important cues legible.
- Relax a gate, budget or threshold to pass.
- Copy assets from the reference games.


## Repair the defects that repeat

| Symptom in play | Change at the source | Evidence to close it |
|---|---|---|
| Blurry or stretched portrait world | Size the main backing store to the displayed box in device pixels. Preserve camera projection and follow the active site with a portrait safe area. Extend scenery to fill the frame. Cut render cost in baked layers, draw calls or effect buffers. | Check width and height A1 ratios against the existing 0.95 floor, at native 3× phone capture. Compare a 100% actor or roof crop beside DOM text, and check that the subject keeps its proportions. |
| Worker dots, interchangeable figures or floating cutouts | Make role masks different in at least two of build, height, hat, carried tool and pose. Put the primary actor where the camera makes those differences visible. Rig a planted foot or hand, align pivots across poses, and cast a contact shadow clipped to its receiving surface. Add a role-specific idle and action pose. | Black silhouette sheet at play size on both devices. Scrub contact from idle into action. Check the planted point, shadow and near occluders at 100%. |
| One wide view with uniformly busy or empty planes | Give the live action the strongest value contrast, sharpest edge and smallest area of saturated light. Group background detail into quiet masses. Add form and contact shadows, a foreground occluder and a nearby landmark. Use a closer site view for consequential map actions. | At thumbnail and in greyscale squint, name the first object seen and its affordance. At native crop scale check light direction, material join and ground contact. |
| A photo looks pasted on or a state looks like a tint | Extract the motif, map it to the receiving material's ramps and follow the light direction. Split foreground, ground, actors and sky. Change local emitters, reflections, receiving surfaces and occlusion when state changes. | Compare both state colourways and crop the composited edges. Light or water should stop or change where geometry requires it. |
| A card or label row replaces the world action | Put the working form under the touch target. Project the actor, live target and hotspot with the same camera. Preview the response on the object, such as a route, tether or part about to move. Collapse idle labels, fit HUD plates to their content and keep decision text outside the actor-to-object sightline. | Act through live hit targets at the busiest step in zh-CN and en, at 390 × 844 and the narrowest supported phone. Inspect overlap with scenery as well as text, button hitboxes and the longest strings. Hide copy temporarily and check where an unfamiliar player would act. |
| Settlements pop in, puppets slide, or an outcome is mainly a toast | Stage anticipation on the actor and tool, show the object moving or changing on impact, and let the cast, environment and sound respond as it settles. A gate can swing and a defeated standard can fall. Let the changed physical state persist. Time the compact summary after the world has delivered the result. Keep rules deterministic and read the resolved action in the presentation layer. | In a real desktop and phone clip, identify all three beats and the next available action. Watch win and loss with copy hidden. The two outcomes and their causes should be distinguishable through visible objects and motion. |
