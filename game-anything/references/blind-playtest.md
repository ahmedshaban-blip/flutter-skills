# Blind playtest

## First play

Start in a fresh browser session with no prior game state. Open the preview at normal
speed with the game's guidance enabled. Use the visible controls with mouse, touch or keyboard. Keep
source, scripts, strategy notes and earlier runs closed. Ask the builder for launch help
only. If you already saw the opening, received a hint or watched someone play, say what
you saw and when. Keep any resulting observations as follow-up evidence.

1. **Around five seconds.** In your own words, say what you're doing here, what you're
   trying to achieve and which visible object or control you'd try first. Say if you're unsure.
   If you've already acted, say what led to that action.
2. **By 60 seconds.** Record the first thing you actually tried, what you expected and
   what changed on screen. Say what you think your next goal is and whether you've reached
   the first goal. Keep the last thing you saw or tried if you stopped sooner. Note pauses
   and interruptions. If no one timed a moment, leave the time unknown.
3. **Result and retry.** If you reach a normal result, say what happened and why you think
   it happened. A loss is an ending too. Say whether you want another go. If you retry, note
   which control you used, what reset and what you changed. A second viewport after this run
   is follow-up evidence. If you leave early, record the reason you know, the last visible
   state and which steps you missed. An interrupted tool or connection can end the session.

If you can capture real game screenshots, save them under `shots/` in the pack. Use
distinct images for the opening and result. An extra first-action or last-visible frame
can help reproduce an issue. Leave missing images pending.

Write `playtest.json` in the pack, or to the report path specified by your session prompt.

| Field | What to record |
| --- | --- |
| `player`, `packId` | Your actual identity or agreed participant label and the ID from `.ga-blind.json`. |
| `source` | `human` for a person or `agent` for an independent agent using the visible game. Fixed input sequences go in the scripted QA record. |
| `reachedEnding` | `true` if you saw a normal ending in the agreed run, `false` if you stopped first. |
| `firstPlay` | `goal`, `firstAction`, `result` in your words. When available, add `startShot` and `resultShot` with separate `shots/` paths. Omit unobserved values. |
| `issues` | An array. For each observed game issue include `severity`, `repro`, `consequence` and an `evidence` path if you have one. Use `[]` if you have no issue to report. |
| `blocker`, `pending` | If play or review could not be completed, describe the blocker if known. List missed steps, devices, locales or captures in `pending`. |

Use `P0` for blocked play, `P1` for serious confusion or a broken core action, `P2` for
recoverable friction and `P3` for minor issues. Add your first-minute notes, earlier
exposure and retry in `observations` if available. Leave a failed click, unclear goal or
missing result in the record as it happened. The organizer imports the returned pack with
`ga blind-import <pack> <dir>` or finishes the prepared session.

### Opening, Middle and Ending

Use the experience browser when the session supplies a ticket. Start it before
opening any other preview. Read the supplied screenshots and use the visible game
at its ordinary speed. Keep the frozen source, earlier play traces and builder
notes closed. Leave judgments you could not make unresolved. A screenshot-only
or scripted QA run cannot supply player testimony.

The experience browser reads one JSON object per line and responds on stdout. Keep
the process open between decisions. The first response contains the normal entry
URL and the path to the opening image. Use `look` to get another image. A route is
`a` unless you set `"route":"b"`. Read the image before deciding what to do.

1. **Opening.** Before sending any input, ask “What can you act on, and what will
   you try to accomplish?” Record the answer with
   `{"op":"opening","actionable":"…","intent":"…"}`. Try a meaningful move
   using only what the player sees. Record the zero-based input index and what
   changed. Start or setup alone does not demonstrate the game action.
2. **Middle.** Reach a decision during play. Show two available actions. Before
   clicking either, ask “What do you expect each to change?” Record both in
   `{"op":"fork","options":[{"option":"…","prediction":"…"},{"option":"…","prediction":"…"}]}`.
   Take the first option and record the visible result with `{"op":"effect"}`.
   Use `{"op":"alternate"}` to replay the same prefix from a fresh browser
   context. Then take the second option on route b and call `effect` there.
   Keep follow-up inputs fixed where legal. Record the affected object,
   relation or opportunity, the visible cue, and the state paths that changed.
   A highlighted step, cosmetic flash or changed counter alone is insufficient
   when it leaves the decision and play unchanged. For DOM-only games the paths
   are `/visible` for page copy and `/controls` for form values.
3. **Ending.** Play both routes through a normal result. Find a success and an
   intended failure, or two materially distinct endings in a single-ending genre.
   Use `{"op":"end","route":"a"}` and the equivalent for b to capture the
   results. If the driver says play is still underway, keep playing to the actual result.
   Ask “What caused this result? How can you tell?” for each result.
   Give the observed payoff or cue. A solved grid, an outcome revealed by
   dialogue or an audible cue can qualify when it explains the result.
4. **Time and retry.** Continue ordinary play for the recorded 60-second and
   five-minute samples, or to the first ending if it comes sooner. The driver
   timestamps these samples and counts inputs. Record activity, interruptions
   and what made play stop or continue. Ask “Would you try a different approach?
   What would you do?” Keep their actual answer and reason, including a refusal.
   Agreeing to another turn without an approach is evidence of interest only.

Inputs use `{"op":"input","input":{"kind":"tap","x":210,"y":340}}` for
viewport coordinates (mouse or touch according to the profile), or a unique
visible `target` locator. Other input kinds are `key` (`key`, optional
`target` and `holdMs`), `type` (`target`, `text`), `drag` (`x`, `y`, `toX`,
`toY`), `scroll` (`y`), and `wait` (`ms`). A short `settleMs` can
capture delayed feedback. Do not call game methods, change the DOM, force
a control or skip game time.

#### Scene evidence in each moment

Use `{"op":"scene","route":"a","step":4}` with the zero-based index returned by
the relevant input. Open its normal before/after frames and its HUD-hidden
before/after frames. At the ending also open `resultHidden` when returned.
Write your own answers before seeing the organizer's labels or any instrumented
verdict.

1. Where did your move land? Name the object or the panel, list, button bank
   or form you acted on. For a key, name what you controlled in the scene.
2. What changed in the play space? Name the object and what it did, or say
   whether you saw only numbers, text, meters or no visible response. For a
   placement, say where the piece started and what you can identify at the
   destination. Count a change limited to bar length, filled marks or a
   selection highlight as a readout, even when it depicts a resource.
3. Could you tell the outcome from the HUD-hidden scene? Say what the frame
   showed or what information you lost. In the ending, name a consequence in
   the playfield that reveals the result. The hidden frame removes result
   panels covering play. Decorative reactions alone do not show what happened
   to the objects you played with.

Cite the opening move from `opening.move`, a move between the middle fork and
its captured effect, and the final substantive move before a captured ending.
The cited step identifies the normal before frame for the landing, both
HUD-hidden frames for the change, and the HUD-hidden after frame for the outcome.
If play ran on after the last substantive move, use `outcomeStep` to cite the
final captured wait in the ending. Open that step's HUD-hidden frame too.
Record the ending scene for both routes when you reach them. Use `ending`
for the first and `endingAlternate` for the other. A win and an intended
loss both need a readable scene consequence, or two distinct results if
the session specifies a single-ending format. Record a witnessed scene
failure even if the other route is unfinished.

Finish with `{"op":"finish","review":{…}}`. Send the actual observations.
The fields below describe the review object. Use a true or false value only
for an observed judgment. Leave unknown judgments absent. Use `blocker` to
record an interrupted or impossible step with its reason.

| Field | Contents |
| --- | --- |
| `reviewer`, `source`, `blind` | Distinct reviewer label, `human` or `agent`, and whether they saw only the frozen build. |
| `opening` | `move` (input index), `purposeful`, `readable`, `reason`. |
| `middle` | `twoOptions`, `consequential`, `readable`, `reason`, `affected`, `observed`, `paths` (JSON pointers to the affected state), and `followUpReason` when routes require different later choices. |
| `ending` | `causesReadable`, `payoff`, `meaningfullyDifferent`, `reason`, and `a` and `b`, each with `outcome` (`won`, `lost`, `draw` or `terminal`), `cause` and `cue`. Use `terminalDifference` if both endings share the same outcome class. |
| `scene` | Entries keyed by `opening`, `middle`, `ending` and `endingAlternate` for the second route's ending. Each has `route`, `step`, optional `outcomeStep` and the three answers below. |
| `retry` | `answer` (`yes`, `no` or `unclear`), `reason`, and `approach` for yes. |
| `activity` | What the reviewer was doing and why at the recorded samples, including interruptions and inactivity. |

```json
{
  "route": "a",
  "step": 4,
  "landing": {"kind": "object", "answer": "I dragged the switch's handle."},
  "change": {"kind": "object", "object": "track switch", "answer": "The rails swung toward the siding."},
  "outcome": {"readable": true, "answer": "The connected rail shows the route to the siding."}
}
```

Use `landing.kind: "panel"` for panel inputs. Use `change.kind: "readouts"`
for numbers, text or meter changes, and `"none"` when there was no visible change.

Keep all three judgments independent. An incomplete record is pending. Report
an observed defect in the moment where it occurs even if the other moments
worked. Copy the first and result screenshot files to the legacy `shots/`
directory when also completing the original blind report.

Record a purposeful in-game move before setting the fork. If only one step is available after
reaching actual play, record the frame with an empty `options` array and say why the other
choice is unavailable. After both effects are captured, the driver supplies changed state path
names. Cite the paths that match the player-observed consequence.

An organizer can prepare a different device or locale using
`node harness/cli/lib/session-browser.mjs --prepare-experience <game> <review-dir> --device phone --locale en`
and import the review with
`node harness/cli/lib/session-browser.mjs --import-experience <game> <review-dir>`.
The organizer supplies the printed ticket to a fresh reviewer. For sound-led play,
a person can add `--headed` to the experience browser to hear the ordinary cues.
Enter the moves through the driver so they are present in the replay trace.

When the player wants to act on their retry answer, use `retry` with the same
`input` form after capturing the ending. This preserves the original result
and timing while recording the one visible restart action.


## First play

Run `ga blind-pack <dir>` to prepare a playable package and its first-play instructions.
The generated pack contains its own `PLAYTEST.md` with the procedure and report format.

- Build, hand off, recover and import a pack
- First-minute, early-exit, ending and prior-exposure examples
- Protocol bundled into each pack


## Blind playtest

Start with the supplied player build and ordinary controls. Keep source, test solutions and author notes closed. Record the first choice, the first surprise and the reason to retry or quit.

Blind playtest


## Blind playtest

Follow the `PLAYTEST.md` bundled with this pack. Keep the opening guidance enabled and play
through an outcome as a newcomer. Identify whether the player is human or an agent.
When the session prompt supplies an experience ticket, use its browser driver
first. The playtest file explains how to record Opening, Middle and Ending with
separate judgments, including where each move landed and what the scene showed
with the HUD hidden.

Use only the normal player-facing cues until you have recorded your judgments.
In the [shared play capture](playtest-review.md#shared-play-capture), cite the first purposeful input,
what you risked and could have done instead, the ending's actual cause as seen
in play, and whether you chose to retry with a changed move. Leave any inaccessible
capture or unobserved step pending.


## Blind play evidence and common mistakes

Keep the participant's words, actions and visible responses together. A report can be
worth keeping when play stops before a result. The examples identify which observations
are archived, which came from a tool and which are only examples of how to record a run.

### First goal at 60 seconds

This fill-in example uses an imagined delivery shift to show how an unfinished sample
reads. The times and quotation are illustrative.

| Moment | Observation |
| --- | --- |
| Opening, about 5 s | “I think I have to send this crate out before the bell. I'd try the blue lever.” |
| First attempt, 12 s | Pulled the lever, expecting the gate to open. The gate stayed shut and a light came on above the loading tray. |
| At 60 s | First goal `not_reached`. The crate was still on the bench. “Maybe the crate has to go in the tray first.” |
| Completion | First-minute sample `complete`. Run still in progress at sampling. Ending and retry pending. |

Record the planned attempt even if the player touches something else. If they leave at
23 s, keep the observations up to 23 s, mark the 60-second sample `not_observed` and
record the actual exit reason if known. When no timing was collected, leave it unknown.
The 60-second entry belongs in the optional notes, for example `observations.firstMinute`.

### Technical early exit before any visible play

In an archived preflight for `ex-physics-3d` (version `0.3.1`, playable digest
`sha256:5f0385da3d0b1176ab0dd21c8083c1d62a0c6832ff14a418bafc6f2bd653816d`),
the browser tool logged that fonts had loaded, then timed out after 10,000 ms while
capturing its preflight frame. The agent did not start gameplay. Record the trigger
and tool error. Leave the opening, first action, ending and retry pending. A timeout
alone gives no evidence that the player saw a blank game or that the game crashed.

The following is a reusable early-exit shape based on that record. Replace the
participant, pack ID and blocker with the actual values from the run before import.

```json
{
  "player": "REPLACE_WITH_PLAYER_LABEL",
  "packId": "REPLACE_WITH_ID_FROM_PACK",
  "source": "agent",
  "reachedEnding": false,
  "issues": [],
  "firstPlay": {},
  "blocker": "Preflight timed out during frame capture before gameplay.",
  "pending": ["opening", "first action", "60-second sample", "ending", "retry"]
}
```

Completion `incomplete`. If the player actually saw a broken control, use a separate
issue with its severity. Repro should specify the mode and viewport, the last state that
worked, the attempted input, what happened and what the player could no longer do. An
observed normal loss gets `reachedEnding: true`, even when the player stops after losing.

### Prior exposure and pauses

Record earlier play on another device and any opening images the reviewer saw before interpreting their first actions.

If someone says “the blue lever is the right one” at 10 s, preserve any valid responses
before 10 s and mark the rest as assisted. If an input arrives late because the reviewer
paused to inspect a frame, record the pause and what arrived late. Replay the visible
sequence separately to investigate timing. A click log alone leaves the reason uncertain.

### Evidence to send back for correction

| Bad example | Repair |
| --- | --- |
| “Player understood the goal because the script won.” | Keep the tool result and its `source`. Mark the human goal and explanation pending. |
| “The player finished,” with the last captured state at a checkpoint. | Record the checkpoint and agreed scope. Mark `reachedEnding: false` if the agreed run ended unseen. |
| Opening and result both point at the opening image. | Keep the real opening. Leave the result image pending and preserve the reason it is missing. |
| “Nobody knew what to do,” based on a single fast repeat tap. | Record the input and actual visible response. Ask the player what they expected. Keep the cause open if nobody reported it. |
| A report is returned after a playable file changed, so its ID or digest is edited to fit. | Archive the original pack under its actual build. Export the new build and collect fresh evidence. |


## Run and collect a blind playtest

Use a fresh player on a pinned build. Decide which run counts as the result before handing
off, for example the first full shift of a management game. Keep that definition in the
operator's notes. The player opens the normal localized entry at normal speed with guidance
enabled. Give them the entry and pack instructions without explaining
the goal, the correct first action or the ending criteria.

### Build and hand off

From the repository root, substitute your paths for `game` and `pack`. The output must be a
new or empty directory with an existing parent, outside the playable tree. Use a different
pack for each independent first play, even when the build is the same.

```sh
node harness/cli/ga.mjs build-id "$game"
node harness/cli/ga.mjs blind-pack "$game" --out "$pack"
node harness/cli/ga.mjs serve "$pack"
```

Use the entry URL printed by `serve` for a player on the same machine. To hand the pack to a
player elsewhere, deliver the playable folder to them and have them preview it locally.
Include the pack's `ga.json`, `RUN.md`, `PLAYTEST.md` and hidden `.ga-blind.json`. Keep the
playable files and marker intact. Keep the design, prior reports, scripts and first-look
answer key out of the handoff. The exporter copies the entire top-level directory containing
the entry. If that directory includes walkthroughs or QA materials, have the builder clean up
the game package before exporting a new candidate. The isolated preview still contains the
files it needs to run, so ask the player to stay in the rendered page.

For a prepared review session, use the following in place of `blind-pack`. It creates its
own pack with a prompt, ticket and report path. Open a fresh session rooted in that pack,
and preserve the ticket directory when returning it. The report must include the prompt's
`session.id` and `session.buildDigest` as well as the pack ID.

```sh
node harness/cli/ga.mjs session blind "$game" --host manual --out "$pack"
node harness/cli/ga.mjs session blind "$game" --finish "$ticket"
```

### Observe the first minute

- Before play, record participant label and source (`human` or `agent`), locale, viewport,
  device/input, build digest and pack ID. Ask whether they saw the game, an opening frame, a
  recording, a similar build or a hint. Record which parts they saw. For a second device or
  locale with the same player, carry over the exposure from the first run.
- Start the clock when the normal opening becomes visible. Around five seconds, ask what
  they think they're doing, what outcome they want and what they'd try first. Accept an
  uncertain answer and let them act. Capture the intended action and actual attempt
  separately, with what they expected and the visible response. Keep spontaneous actions
  that happen before the question. For timed games, record
  when your questions or the tools consumed time.
- At 60 seconds or at an earlier stop, mark the first goal `reached`, `not_reached` or
  `unknown` and quote the player's understanding. Use an observable milestone for `reached`.
  Record the last visible state and the player's next intention. Record any unknown time as
  `null` or omit it. Store a new hint, reset, or concealed first-run condition as follow-up
  with its timestamp. The 60-second sample is a comparison point for the notes.
- At the result, keep the actual outcome and player's explanation together. Record whether
  they wanted to retry and whether they actually did. If they tried, record the control,
  first visible reset and one thing they changed. Ask separately before recording media or
  keeping optional telemetry. Keep returned QA material local.

### Return and merge

1. For a direct pack, recover `playtest.json` and its referenced game-only images under
   `shots/`. Use pack-relative paths for all image references. Keep unknown fields or frames
   absent and describe the gap in `pending`. For recovery after an interruption, record the
   last confirmed observation, the reason if known and the attempts already made. Use the
   examples to phrase an actionable repro. A preflight error belongs
   in `blocker`. A visible game defect belongs in `issues`, with a blocker as well if the
   run could not continue. Give a fresh attempt its own record.
2. Compare `.ga-blind.json` with `ga build-id "$game"`. If the playable bytes changed,
   archive the returned pack under the build actually played and export a new one for the
   current build. Run the existing import on the matching package. A returned pack from
   prepared session uses `--finish` as above.

   ```sh
   node harness/cli/ga.mjs blind-import "$pack" "$game"
   node harness/cli/ga.mjs verify "$game" --only blind --json
   ```

3. Keep each raw return in its own pack. A successful import copies validated images to
   `qa/blind/play-*` and rewrites those references to package-relative paths. For `NOT_RUN`
   it saves the returned observations under `qa/blind/play-*/playtest.json`. A complete
   `PASS` or `FAIL` writes the single current `qa/playtest-v2.json`. Save the current report
   in local QA history before importing another complete run, and serialize imports to the
   same game. Keep the image references relative to the original game root when archiving
   its JSON. Preserve one record per player and run. In the check 2 handoff, link each raw
   report by build, pack and source, then summarize which goal, action and confusion recurred.
   Report early exits and serious issues from current-build runs even when a different
   player finished successfully. Count observations from each source separately.
   `--only blind` reads the canonical report and can still return `NOT_RUN` after an early
   attempt was successfully archived. `blind-import` exits 0 for `PASS`, 1 for a returned
   `NOT_RUN` or `FAIL` verdict, and 2 for rejected input such as a mismatched pack or build.

The importer requires a nonempty `player`, matching `packId`, Boolean `reachedEnding`,
and an `issues` array whose severities are `P0` through `P3`. The blind suite also needs
normal-play `firstPlay.goal`, `firstPlay.firstAction`, `firstPlay.result` and distinct actual
opening and result shots to issue a complete verdict. A recorded blocker or missing
evidence leaves the verdict `NOT_RUN`. With the required evidence, a P0/P1 or absence of
an ending yields `FAIL`. A complete loss can yield `PASS` if play through the ending is
documented and there are no P0/P1 issues. Source, timings, exposure and retry details are
notes for the reviewer. Check their provenance yourself before including them in check 2.

### First-look review and optional telemetry

For the screenshot comprehension check, run `node harness/cli/ga.mjs verify "$game" --only firstlook --json`.
This uses the browser and writes `qa/subsets/firstlook/verification.json`. In
`suites.firstlook.details` find `buildDigest`, `contractSha256` and the capture `rows`.
Each row includes the locale (`lang`), `phase`, local `screenshot` path and `sha256`.
An independent newcomer sees each captured image without the manifest's expected
answers. Use a different newcomer for the independent first-look ballot and for blind
play. If you also want a blind player's comments on the images, save their raw play
record before showing the images and keep those comments as follow-up.

Write `qa/firstlook.json` with `version: 1`, `buildDigest`, `contractSha256`, `reviewer`
and `screens[locale][phase]`. Copy each row's `screenshot` and `sha256` to the corresponding
entry. Keep the original images at the report paths. Add the reviewer's exact words in an
`answers` object. For `opening` ask `about`, `goal` and `firstAction`. For `after` ask
`confirmed` and `nextAction`. Use `?` for a reviewer who saw an image and could not tell.
Repeat the same `verify` command to score the ballot. Missing human review stays pending
in the handoff. If using `--firstlook-provider`, label its result as model review and
retain the current command's result including any incomplete or failed check. See
Local first-look review.

Optional [first-play telemetry](playtest-research.md) records attempts
and step timing in its own session JSON. Run `node harness/cli/ga.mjs playtest-summary "$trace"`
on that export. Preserve its `source`, `build`, `end`, funnel and `check2` result. A
scripted run can test the recorder and replay path. Record `ga build-id` with the trace
when its own `build` field is only a version label. It contributes tool evidence to the
handoff. The human goal, confusion, reason for stopping and desire to retry stay pending
until someone independently observes them. Keep owner acceptance and visual judgment in
their existing review records.
