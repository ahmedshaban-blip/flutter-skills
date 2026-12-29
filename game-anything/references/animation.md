# Animation

## What does the pose promise?

Block the silhouette before adding in-betweens. In a heavy pull, plant the heels, take slack out of the line, then move the load. Mark the instant tension changes the simulation. When a handle slips, the body can continue while the rope goes slack. If every layer stops together the object has no apparent weight.

Tie a planted foot to the ground through its contact phase. Compare travel per cycle to stride length before speeding up a sliding walk. Keep action age per actor so a second strike can restart without resetting the whole crowd.

Sample anticipation, contact and the first actionable recovery frame. Test an interrupt at each boundary and a repeated action before the trail fades. Keep hit rules independent of dropped render frames. Cap transient effects. With effects disabled the lasting result still needs a readable pose.

### Further reading

characters · planning · sequences · vfx

[Actor sampling, impact envelopes, camera follow and timelines](#source-examples)

Animation and VFX


## Animation and VFX

At art planning, pick one real decision, a common mistake in that decision, and the decisive
ending from the chosen loop. Identify who acts, the object that answers, what the player sees
before and after, and the static equivalent when motion is reduced. Block them with placeholder
art before buying or generating sheets. Keep actor feet, contact marks, dialogue anchors and
effects in the same world space.

1. In `design/animation.md`, put the three scenes in the
   [feedback table](#feedback-for-the-first-playable), then record the state and transition
   table and elapsed-time charts. In `design/assets.json`, give each clip its facing, view size, pivots,
   source and licence. List sound IDs against the same contact times. Planning and timing
2. Play the core verb from input through first acknowledgement, contact and recovery, then play
   it again during recovery. Let the rules commit synchronously. Read events into the view and use
   the H2 cast for paths, idle life and actor state. Character animation · Drop-in kit
3. Stage the result at the prop. Give the principal silhouette and contact effect priority over
   ambient motion. Run the largest ceremony with the controls still reachable and with motion
   reduction enabled. VFX recipes · Staged sequences
4. At Stage 7, open `ga checkpoint <dir> greybox`. Inspect the representative feedback
   and the short win and loss clips it captures on the same frozen play link the owner will use.
   Use the [existing art replays](#feedback-for-the-first-playable)
   to drive the probe. Share the link after checking the actual object and its visible response.
5. For full verification, declare `anim.cases`, including the busy scene, repeated input
   and both endings. Run `ga verify <dir>` for broad motion and feel checks. Keep local captures
   and frame-time distributions with device and viewport for changed milestone clips in both
   motion settings. Motion gate and performance

Tie motion to rule consequences such as a taut line, a slipping clutch or rising water. Keep
presentation clocks and cue RNG outside the headless engine and keep player-facing copy in the
locale tables. The win, loss and resulting legal actions stay identical when a sequence is
skipped or the motion preference changes.

The shared kernel offers `api.withoutNotifications(fn)` for synchronous speculative search.
It suppresses `K.on` view callbacks inside the scope while keeping reset, step, snapshot and
restore semantics intact. Restore the search snapshot inside the scope, then apply the chosen
move normally so the view receives its step event. The scope restores notifications on exit,
including when the search throws. Games using a copied kernel can pick up the updated kernel
when they next refresh their template code.

Position a floating label at its anchor and animate its offset with `transform: translate(...)`.
Changing `left` or `top` every frame can cause layout. Advance particles, camera nudges and
transient cues from the game's animation frame clock so their timing follows the rendered action.
Create and reuse the `AudioContext` at load where supported. Resume it from the first trusted
pointer or keyboard gesture, including a touch, so it satisfies the browser's autoplay policy.
Keep decoding and audio graph construction out of action handlers when possible.

### Start from the kit

Choose the action's material and use its motion preset.
Choose an animated GLB with native clips, a sprite atlas or articulated parts based on the
actual style and tools. Check the first travel, contact and reaction in a playable scene.
Review normal and reduced motion side by side with the same rules result. The
local workshop shows the comparison. Use the
rigger and animator paths when assigning the work.

The paired pixel probe advances JavaScript on a virtual clock and disables CSS animations
and transitions in its capture pages. Drive world motion required by the gate from the
render loop. The separate live frame-time probe runs with the game's normal CSS.

### Realtime action contract

Switchyard in `realtime` is a running example. `game/rules.js` owns the
100 ms tick, one-tick input lifetime after sampling, one recovery tick, and a directed
reverse-steer cancel during that recovery tick. A cancel commits immediately and adds zero
recovery. While locked, the latest direction replaces the pending one. A neutral tick can
consume a pending steer through its expiry tick. A training barrier locks the cart for the
next two ticks. Steering on the crossing tick can succeed. A later direction can only affect
future crossings. For airborne games, publish coyote grace as a tick range from the last
grounded tick and test the last valid tick and the first invalid one.

Each tick samples input, resolves steering, gathers all arrivals against the committed lane,
and resolves one contact. Fatal barriers outrank training barriers, then sparks. Stable wave
IDs break equal-priority ties. A hit ID combines wave, target kind and lane. A wave is eligible
only on its crossing tick. The event batch records steering or cancel, any three-tick advance
warning, then hit and stagger if present. Headless play receives the same rule outcomes.

`game/main.js` subscribes to `step` notifications with `K.on`. Telegraphs light the affected
lanes, hits mark the contact and play distinct cues, and stagger changes the cart pose. Barrier
impact holds the cart render position for 70 ms and nudges the world camera. The crossing clock,
incoming traffic and input keep advancing. Reduced motion keeps static marks. Reset and restore
clear transient cues. A press lights the corresponding `data-ga-feedback` control immediately,
including when the move will wait in the buffer. Keep the HUD outside the camera transform. See
[game feel](ux-flow.md) for presentation budgets.

Run `node --test harness/cli/test/action-contract.test.mjs`. Replay timestamped inputs with the shipped
clock at 30, 60 and 144 FPS in both contact enumeration orders. Compare every tick's sampled
input, full snapshot and events. Include late input, buffer expiry, a normal hit, a cancel and
competing contacts. Use browser play to verify the resulting pose, camera and sound cues.

### Source examples

Actor sampling · Impact envelopes · Camera follow · Timeline. Keep sibling imports together.


## Character motion in code

Use H2 `Cast` for actor position, facing, path, state, age and explicit action cues.
`castClip(actor, clips)` chooses an action-specific clip before the generic state clip.
Sample each actor's own `age`. A new `revision` can also restart a cue in the same
state. Advance H2 once each presentation frame. The renderer owns blend history, rig poses
and attachments. The rules own collision, reach, rewards and terminal state.

| Treatment | When to choose it | First proof |
| --- | --- | --- |
| Sprite atlas | Strong hand-drawn silhouettes or a compatible open pack | One idle, one directional walk and one contact action at intended camera scale. |
| Canvas cut-out or bone rig | Repeated manipulation of tools and targets, or small casts sharing limbs | Two contact positions at different heights, one interrupt and one stable foot. |
| 3D renderer rig | Characters turn in depth, pass behind objects, or already ship skinned meshes | One glTF rig with idle, walk and a contact clip, under the actual scene lighting. |

### Atlas production

- **Generated art.** Approve one hero silhouette and one facing. Derive key poses from that
  image. Supply a fixed view, flat background or clean alpha, consistent scale and lighting, and
  mark the hand and ground contacts. Use a grid with equal cells or export trimmed rectangles and
  per-frame pivots from the untrimmed grid. Begin at 6–12 distinct poses per 1 s loop and inspect
  the result at target size. For a 64 px actor, prioritize clear shapes and recover important
  details when downscaling. Flip one proven facing only for symmetric costumes and props.
- **Open pack.** Read the asset's own licence and author terms. Record upstream revision, author,
  licence and credit in the manifest. Verify matching facings, pivots, contact poses and allowed
  recolouring or mirroring. Preserve licence and attribution when copying any file.
- **Packing.** Export transparent PNG or WebP with lossless alpha where contact edges matter.
  Leave 2 px gutters with extruded edges for a filtered atlas. Record the sole pivot and a
  tool socket. Check for frame-to-frame changes in implied foot height, light direction and
  volumes, and trim away transparent padding if it consumes the budget.

`spriteAt` accepts cumulative exposure endpoints, a duration, a loop flag and an optional reduced
frame. Translate to the actor's projected foot before calling `drawSprite`, which draws the
atlas rectangle relative to its pivot. Use a reduced frame with visible contact when the
rules are already resolved.

### Cut-out and IK-lite

Author each segment in parent coordinates with local +x as the default limb direction. Put a
forearm child at `x: upperLength` and draw each segment from its own pivot. Store scalar keys
as ordered `[ms, value, easingIntoKey]` tuples. `poseAt` samples translations, radians and scales.
`drawCutout` composes transforms down the tree. For a dressed silhouette, split the rear arm,
torso and front arm into ordered layers. Put contact marks on the artwork where tool sockets
actually land.

Project the target into actor coordinates, undo the root and parent transforms (including any
mirroring), then subtract the shoulder. Call `twoBone(x, y, upper, lower, bend)` with positive
lengths and a consistent bend sign. Blend the solved angles over the authored pose at reach
and let go after contact. The solver clamps anatomical reach. Keep contact and collision under
the rule engine's authority. `lookAngle` returns a shortest signed bearing clamped to the given
joint limit. A 15–35° glance often suffices. Pair one glance at a prop with one reaction from
someone else when it helps players trace a result through the scene.

Replay the same handoff with two visible workers. Each glTF rig needs its own mixer so the first
can walk while the second finishes an interaction. Select an `AnimationAction` when the H2
state or revision changes. Set positions from `Cast.at`, attach carried objects at bone sockets
and feed mixer time in seconds. Start locomotion blends at 80–120 ms. Interrupt a one-shot during
the replay and stop or reset the old action before handing the worker a new cue.
For reduced motion, sample a stable contact pose or use a designated still, then keep essential
actor relocation and hit targets synchronized. For `phaser`, use the atlas animation driver or
sample a shared elapsed-time clip and set the visible frame. Use the relevant H2 stage adapter
to project head and object anchors and publish the painted cast.

### Check the import and the clip

Record a close pass of idle → travel → contact → return. Superimpose the foot marker across
poses, inspect one clip or blend with no VFX, scrub the contact frames, and repeat after changing
direction mid-action. Check principal and reduced poses with the art stage, portrait bubbles,
camera projection and world hotspots active.


## Animation planning

Freeze the interaction and the camera before polishing the clip. A scene can have music, weather
and several actors, but reserve the strongest silhouette change for the person or thing that
made the result happen. Name the relevant visual constraint from `design/art.md` for each
game event. Specify the event, the actor, the prop, the visual/material treatment and the
contact sound in one row.

### Feedback for the first playable

Put these three rows in `design/animation.md`. Keep the row IDs and use the project's language
for the scenes. Start with the target in view, show the state change there, and leave the outcome
readable in reduced motion. Describe both branches in the ending row.

| Scene | Target | Visible before | Visible after | Reduced equivalent |
| --- | --- | --- | --- | --- |
| decision | Sluice latch | Latch raised, water held | Latch seats and water crosses the threshold | Seated latch with a continuous waterline |
| mistake | Same latch and its obstruction | Latch raised, debris in the track | Latch stops against the debris and water stays above the sill | Braced latch with a fixed obstruction mark |
| ending | Channel and stop gate | Water one step from the marked line, exit closed | Water at the line opens the exit on a win. Overflow jams it on a loss | Hold the resulting gate and water positions through the result |

In `design/art-play.json`, keep the seed, first moves and both ending routes from the same
starting state. Use `outcomes.platform` and `outcomes.locale` for the representative
preview. Add `motion.reject` as a live-input witness with an explicit `expect.equals` state,
such as the rejection reason or a value that stays unchanged when a placement is blocked.
The accepted route uses `firstMove[platform]` by default. Set `motion.accept` in the same
format if the representative decision needs different input. For example:

```json
{
  "motion": {
    "reject": {
      "id": "blocked-latch",
      "events": [{ "kind": "click", "target": "[data-ga-action='close']" }],
      "expect": { "source": "state", "path": ["notice"], "equals": "blocked" }
    }
  }
}
```

`ga checkpoint <dir> greybox` prints the motion evidence index after replaying the actual
inputs on the frozen play URL. Check the no-input view against the accepted and rejected
frames, then compare acceptance at the same target with reduced motion enabled. The two
sampled ending clips start just before the deciding input and hold the result. Keep the
existing independent art review in `design/slice-scores.json` and use the same owner verdict.

### State and transition chart

This lockkeeper example uses the H2 state names. Elsewhere, name states for the local craft.

| From | Trigger | To | Blend or cut | Interrupt and resume |
| --- | --- | --- | --- | --- |
| Idle | Route to sluice accepted | Walk | 80 ms, foot phase preserved on retarget | New destination retargets from rendered position. |
| Walk | Foot plants at crank | Work | Blend for 60 ms after the foot plants and anchor the hand to the crank. | A newer input may settle the old pose immediately. |
| Work | Mechanics commit jam | Reaction | Cut to braced pose on the first frame | Jam pose and latch marker persist until cleared. |
| Work | Mechanics commit clear passage | Celebrate | Work contact hands off to cheer | Next input settles the sequence and uses the new legal actions. |
| Any affected state | Rules commit loss | Fail | Cut on impact and hold a distinct final silhouette. | Reset clears effects, pending sound and camera before placing cast. |
| Reaction or celebration | Presentation recovery ends | Idle, walk or work | 80–120 ms matching the supported weight | Select next pose from current cast goal. |

Track looping idle and walk separately from one-shots. Give an action or result priority over
ambient gestures. For repeated strikes, reuse the outgoing displayed pose as the start of the
new blend, or cut on contact. For directional cues, keep the gameplay heading stable through
the impact. Use the same contact time to align prop, character and sound.

### Timing chart for a player-operated lock

| ms from input | Pose and props | Camera and effects |
| ---: | --- | --- |
| 0–32 | Hand braces, handle depresses, latch index updates | Frame stays on the handle, soft click. |
| 32–96 | Weight shifts as the wheel pushes back from torque. | Small handle accent at the contact point. |
| 112 | Latch seats and water starts answering | One spray, projected ripple and metal contact cue. |
| 160–320 | Character follows through as the mechanism settles. | Ring widens and fades around the persistent outcome shape. |
| 520 | Recovery complete | Restore gameplay framing. |

For a world-originated warning, add a 100–300 ms anticipation or a full turn of telegraph.
Reserve 50–120 ms hit-stop for large impacts and cap ordinary mandatory resolution at 1 s.
Record key times in milliseconds. At 60 Hz, 1 frame is about 16.7 ms, but a sprite exposure
can last several frames. Time action and hold by elapsed time so it reads on a slow phone.

### Twelve principles at play size

The numbers below are starting points for browser games. Material, spacing, and legibility at
the actual camera scale decide the final values. For terminology and examples of how keyframes
carry traditional animation principles, see [Animation principles for computer graphics, 1987](https://www.cs.utexas.edu/~fussell/courses/cs384g-fall2011/projects/animator/lasseter.pdf).

| Principle | Starting measurement in engine |
| --- | --- |
| Squash and stretch | Land a soft body on a 0.88× vertical key for 50–80 ms and expand width to roughly 1.14×. Keep a rigid tool's geometry fixed and flex the hand or mount. |
| Anticipation | Give a 100–300 ms world telegraph and answer the player's own input within 100 ms. |
| Staging | Hold the contact silhouette open for 2–4 displayed frames. Check silhouette and prop overlap at the smallest supported viewport. |
| Straight ahead and pose-to-pose | Key 3–5 poses for an interaction (ready, brace, contact, follow, settle). Simulate loose sparks between poses at the view's elapsed step. |
| Follow through and overlapping action | Delay coat, line or hanging tool by 30–80 ms and settle it 100–250 ms after the primary mass. |
| Slow in and slow out | Give a 240 ms transfer about 40–60 ms at each eased end. Use a hard arrival on intentional collisions. |
| Arcs | Start with a 10–20% rise relative to throw distance. Constrain a grabbed handle to its actual pivot. |
| Secondary action | Delay the glance or free hand by 50–120 ms and start with 3–6° of rotation. Check that the reaction reads behind the main verb. |
| Timing | Compare a 100–160 ms light press with a 230–360 ms heavy pull while keeping initial acknowledgement on the first available frame. |
| Exaggeration | Amplify the key pose by 10–20%, then inspect silhouette, hand contact, and neighboring hit targets. |
| Solid drawing | Overlay 4–8 landmark poses. Hold a planted foot or tool contact to within 1–2 CSS px at final play scale and check volume through the turn. |
| Appeal | Compare 3 distinct silhouettes and two pose rhythms at the intended camera. Give the role one identifiable pose and one characteristic recovery. |

Reuse clip data and contact marks across levels. Expand the cast only after the slice's hero
verb still reads with the camera moving, with effects stacked and with text hidden.


## Staged sequences

Stage a result at the affected object, then let the camera lead the eye from the cause to the
world consequence. If a ceremony follows a rule commit, put an immediate cue at input time and
stage the reaction around a contact the player can see. Author a clear final pose for winning,
failing and interrupted outcomes. Dialogue uses H2's portrait bubble and locale keys. When the
rules award anything or reveal an opponent's state, the rules decide what is visible and when.

| Time | Camera | Character and object | VFX | Audio |
| ---: | --- | --- | --- | --- |
| 0 ms | Gameplay view framing the sluice | Hand braces as the latch index changes. | Short contact edge | Press cue |
| 40 ms | Start a local push toward the handle | Operator pulls and a nearby watcher turns. | Hold waterline until the mechanism moves | Movement layer |
| 112 ms | Subject and contact inside safe frame | Sluice seats, reaction begins | Water burst and ripple at gate | Gate contact and water cue together |
| 304 ms | Ease back to playable framing | Character plants and the waterline stays readable. | Ripple decays | Clear next cue in the mix |
| 520 ms | Gameplay framing restored | Final prop pose, controls aligned | Transients clear | Stop or release sequence-owned voices |

Use continuous tracks for camera, pose and light, and one-shot cues for sound and emissions.
For a portrait cut-in, protect the actionable part of the world and focus order. Put a 2–3 s
optional hold after the playable decision. Let the next action or explicit skip settle it.
Time sound from the event that defines visual contact. A skipped cue should never start later.
Clear or fade sequence-owned sound along with VFX on cancellation. Localise skip labels.
After restore, restart and scene unload, release timeline state, restore camera and overlays,
and ensure warmed audio is safe to resume after the next gesture.

For a rendered video cut-in, prove the branch and exit with placeholder frames first, then
review one generated segment before batching. Verify the costume, held prop and final frame
against the approved scene. On skip or load failure, present the same final frame and retain
the same branch. Keep essential dialogue on the localized subtitle track.

### Reduced motion

Use the system media query at startup and respond to live changes. Offer a persisted in-game
reduction setting where appropriate and combine it with the system preference. Listen to
`matchMedia('(prefers-reduced-motion: reduce)')` for JS and use the media query for CSS
driven accents. [web accessibility technique C39](https://www.w3.org/WAI/WCAG22/Techniques/css/C39)

| Sequence element | Alternative |
| --- | --- |
| Pan, shake, zoom and parallax | Keep gameplay framing and direct attention with an anchored outline. |
| Flying reward, broad wipe or sweeping effect | Set the prop and final reference mark immediately. A local opacity fade can work where the snapshot still reads in both settings. |
| Idle motion and decorative trails | Hold a visibly occupied pose and keep existing world landmarks. |
| Required traversal | Move directly to the committed position in a turn-based scene, or retain essential position and aim cues in realtime. |
| Contact | Keep a distinct static result or pose alongside the sound. |
| Mid-sequence preference switch | Finish or replace the current ceremony immediately. Keep rules state, input and the new result intact. |

A fixed visual map from event to result makes reduced motion reliable even during overlapping
impacts. On reset or skip, set every transient to rest in one `finish` path. Test skipping just
before contact, after contact, and while opening the pause/settings menu. Compare the same
seed and actions in both modes and confirm the next legal action works.


## Motion performance and verification

### Budget a crowded scene

Targets for a 60 Hz game start at 16.7 ms per displayed frame. Use these as provisional
authoring budgets for the vertical slice, then profile the actual target phone and desktop.

| Work | Starting budget |
| --- | --- |
| Presentation update including pose and particles | ≤ 2 ms p95 CPU, measured around those systems. |
| Whole frame | ≤ 16.7 ms target, plus headroom for input, browser layout and GPU work. Avoid repeated 33 ms frames. |
| Concurrent transient particles | 48 on low tier, 96 on standard, with one declared cap per stage. Lower rare burst density when several cues collide. |
| Backing pixel ratio | Begin with caps of 1.5 on low tier and 2 on standard. Check text, silhouettes and compositor cost on the actual viewport. |
| Atlas residency | Start with ≤ 16 MiB decoded color textures for the visible cast and effects in a mobile slice. RGBA8 consumes about 4 MiB for a 1024² page without mipmaps. Measure current residency as the cast grows. |
| Non-essential translucent passes | Start with ≤ 2 over a given area. Reduce the occupied area and inspect overdraw when the busy frame spikes. |

Run 30 seconds of the busiest authored scene after warmup, including repeated input and
one ceremony. Log p50, p95, p99, biggest gap and long events, viewport, DPR, device, browser,
build and replay. Inspect the browser performance profile for CPU, compositing and GPU
bottlenecks. Compare the same replay on a real phone in both reduced and normal modes. Check
the final pose, audio, focus and placement by playing. Use the same rule trace when disabling
optional layers to locate expensive effects.

### Required motion suite

`harness/cli/lib/anim.mjs` exports `anim({ pkg, browser, base })` with the suite's usual
`{ status, summary, details }` result. Full `ga verify` requires `anim` to pass. A
missing, malformed or empty plan fails. Declare replay cases in `ga.json` using action IDs and seeds.

```json
{
  "anim": {
    "cases": [
      { "id": "lower-sluice", "seed": 7, "prefix": [], "action": "lower" },
      { "id": "raise-sluice", "seed": 7, "prefix": ["lower"], "action": "raise" }
    ]
  }
}
```

Choose opening, later and busy rule states, and explicitly include the major outcome
ceremonies. By default each prefix step gets 1008 ms to settle. For turn-based rules where
every step completes synchronously, a case can set `"synchronousPrefix": true` to settle
once after the last prefix step. Every step still has to be legal. The measured action
still uses live input with the same motion, timing and reduced-motion checks.
At the target state the probe clicks a hit-tested `[data-ga-action]` on the actual page.
For an ending triggered by the turn's idle action, set `"terminal": "won"` or `"terminal": "lost"`
on that case. The visible action must trigger the named ending while the no-input run stays
in play. Normal input, motion, and reduced-motion checks still apply.
Each non-idle phase and action ID exposed at prefixes and observed endpoints needs a case.
A package with ten different destination IDs in one sampled state should exercise all ten.
Review any branch the authored cases never visit in a playable session.

- **Motion per action.** Render normal speed in a seeded acted and no-input pair on matched
  virtual presentation clocks. Read compositor pixels inside the world wrapper. Ignore
  marked HUD and suppress DOM/SVG lettering. Subtract the quiet signal at each sample and
  require the action-dependent signal to evolve by 96 ms after the initial 32 ms sample.
  A baseline mismatch fails the case. The minimum changed area is 24 CSS pixels or
  0.005% of the sampled world, whichever is larger, with an 18/255 channel delta.
- **Motion density.** Take eight visible-world samples at 32, 64, 96, 160, 224, 304, 600 and
  1008 ms. Compare each sample to its predecessor, starting at the pre-input frame. For
  idle density count changed pixels in the quiet view. For action density count changes
  in the action-dependent signal after subtracting quiet motion. Each share must reach
  four of eight samples above the same pixel threshold. A snap registers one sample.
- **Reduced motion.** Repeat with the OS preference emulated in the browser. Require a
  visible local cue at the 32 ms and 160 ms samples, no evolving action-dependent pixels
  above the same floor after 32 ms, and identical post-action rules snapshots in both modes.
  Author the local cue as a static reduced-motion equivalent.
- **Frame time.** Use a fresh real-clock browser context. Prime first-gesture initialization with
  one click, reset and replay the case prefix, then measure page frame delivery from the next
  pointerdown. The 900 ms span needs at least 24 frame samples, p95 ≤ 22 ms and a
  largest gap ≤ 100 ms. Confirm one budget miss with a fresh run and retain both samples
  in the report. The numbers are a headless smoke budget. Use the device profile for release.

Full verification also needs a target on a playing beat and on the named win and loss
where those endings exist. Use a stable visible selector. For a canvas or shared stage,
use a normalized `target.region` of `[x, y, width, height]` to describe the affected region in
the stage. Give a playing beat a legal `nextAction` and a result beat its `terminal`.
For example:

```json
{ "id": "lower-sluice", "seed": 7, "prefix": [], "action": "lower",
  "target": { "selector": "[data-ga-world]", "region": [0.42, 0.3, 0.16, 0.36] },
  "nextAction": "raise" }
```

For these beats the real compositor replay checks a local response against the no-input
control. Tag unrelated prompts and HUD so the harness can exclude those pixels. The
reduced and live preference-change replays need the same persistent world answer, and
the next action must still work while play continues. Evidence includes the seed and
input sequence, the sampled region and elapsed browser time under QA shots.

The probes can miss motion between samples. Embedded video, essential realtime traversal,
sound, and authored stages beyond the first second need separate review and profiling.
Judge acting, readable causality and the quality of the alternative through play and recordings.


## Effects placed in the world

For every consequential action, take a frame with the world object before and after its rule
changes. If a gate latch closes, the closed latch carries the state and a brief tremor can mark
contact. Record the socket, impact frame, visible radius, cap and palette. Replay with effects
reduced. The latch still needs to tell a player whether the route is open.

| Recipe | Normal motion | Reduced variant |
| --- | --- | --- |
| Particles | Use `Particles.emit` at the position of contact. Begin with 0–4 for a light action, 6–12 for a normal impact or 20–40 spread across a major event. Hold a distinct silhouette at impact. | Keep an anchored fleck, notch or contact shape. |
| Trail | Add one stamp per 6–12 rendered px of travel with a 120–180 ms life. Cap stamps per tick after hitches. Use a short polyline or instanced strip for a continuous wake. | Show the final contact dot or a static path when direction matters. |
| Impact | Place a 1–3 frame pose change on the receiver. Spread 6–12 chips outward and give the struck material its own direction and palette. Reserve world hit-stop and shake for consequential beats. | Switch to the struck pose or dent at the same contact and keep it readable. |
| Shockwave | Expand a single 2 px ring from 6 to roughly 42 px over 180–300 ms using ease-out. Project it as a ground ellipse in a diorama. Mask it behind foreground props. | A fixed outlined footprint or an impact disc. |
| Water | Use a narrow upward fan with gravity plus one surface ellipse. Keep a changed shoreline or wet edge when the mechanics raise the water level. | Snap the waterline, keep bands and contact outline still. |
| Fire | A real flame stays attached to its fuel or draft path. Layer one low-frequency core change with 2–4 rising embers per tick at 6–10 ticks/s. Pool and cap by scene. | Fixed flame silhouette and visible char or heat footprint. |
| Magic | Charge the prop silhouette, give the geometry of the result a clear local edge, then let 10–16 fragments fall away over 250–480 ms. Give failure its own shape. | Render the final symbol aligned with the affected object. |
| UI flourish | Use 80–150 ms for a pressed bead or inlaid gauge notch. Show signed changes immediately and ease a gauge value over 300–600 ms when legible. Keep the hit region stationary. | Update the value and marker immediately. Preserve focus and the visible alternative to colour. |

Use an explicit origin and deterministic cosmetic seeds for captures, with the rules RNG
separate. Advance particles in seconds. Advance the tween keys and H2 actor in milliseconds.
A wave or trail should clear across scene reset and camera change. Budget for several
overlapping cues, and keep important warnings and silhouettes unobscured. Keep low-area colour
changes, motion limits and photosensitivity constraints from the house rules. [Game feel](ux-flow.md)

The supplied particle emitter uses a bounded pool and skips emission at capacity. Smaller
scenes can draw direct Canvas shapes. For a large 3D renderer or `phaser` scene, reuse engine batches,
common atlases or instanced meshes, and keep texture writes and translucent fill under the
measured budget. Choose a baseline before adding additional layers.
