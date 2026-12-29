# Interactions and game feel

Pause just before commitment. Can the player locate the target, the threat and their own reach? In a crowded harbor a dark pier behind a pale rope can make the landing point obvious. A bright foam trail across the rope can undo that contrast. Check a reduced frame, then watch at speed.

Keep aiming space steady through a turn. Test reversing at an edge, dragging off the surface and releasing focus while moving. A smooth camera that trails behind the next landing spot costs reaction time. Lead the view or reduce lag before widening the entire scene.

Separate contact from consequence. A short dry tap can acknowledge a latch, a rising chord can mark the whole lock opening. If both fire on a miss, the sound teaches the wrong rule. Try it muted, with reduced motion and with rapid repeated input. Preserve the timing cue in another channel. Let sound begin from a user gesture.

Inspect a decision while it is still open. Can you read the tradeoff before you commit? A large emblem can cover the duration of a contract even when all its text appears in the page transcript. Check the actual frame with the longest label, a disabled alternative and focus on the cheapest choice. Reserve space for both the picture and the consequence. If alternatives still look interchangeable, check [cost and recovery](economy-balance.md).

Contact and recovery · [Framing](camera-feel.md)

### Further reading

feel · game feel

Design from the player's point of view


## Design from the player's point of view

Read the original brief. Keep deliberate decisions such as quizzes, turn-based choices or accessible tap alternatives. Choose whichever exercises below help. Work in the game itself. No form, plan file or approval step is required.

### What does the player change?

Imagine one action before writing its UI. Which object responds? What stays changed after the animation? What can the player do differently next? A change of score can be useful feedback, but it rarely explains a physical rule.

For example, when routing trains, let a switch change the connected track. Show the new route before the train arrives. An incorrectly routed train can end up at a siding where the player can reverse or redirect it. The same track state should drive the switch, train motion and outcome.

### Work through one risky interaction

Pick the action whose implementation could most easily miss the brief. Compare two attempts from the same starting position. Predict what the player can see and do after each. Use those differences to decide which values belong in game state.

For example, a courier has two empty cargo spaces and a stop with three parcels. Loading a parcel takes it off the platform and occupies a space. After two loads the last parcel stays visible. The player can unload one to change the delivery order. At the destination, look up the parcels actually on board. If dragging a parcel merely enables a submit button, the loading decision is missing.

Derive the scene and outcome from the same data. Here each parcel has one location. Drag and tap can both call the same move operation. A cancelled drag leaves the parcel where it was. Try dropping outside the truck, filling it and unloading twice. Check that every parcel is still visible exactly once.

For an intentional quiz, preserve the answer choices. A wrong prediction can still show why it fails. For example, run the selected route up to the blocked track and let the player change the switch. Where the brief asks for immediate marking or a later retry, keep that timing.

### Does the interaction survive a change of labels?

For a multi-scene brief, imagine swapping the instructions between two scenes. If they still play identically, check whether a requested operation got lost. A shared shell for progress and sound is useful. Individual scenes can keep different inputs, state transitions and recovery paths. A drag target that only grades a label has the same limitation as a row of buttons.

### Try to disprove your design

Use your host's browser or the game tools. Try a near miss, a different order, a repeated input and a retry. Inspect what a first-time player can see before and after each action. If a mistake only flashes red, reveal the specific cause in the scene. Recheck the interaction after the change. Distinguish paths actually played from those inspected only in code.

For tuning response and input forgiveness use game feel. For an observation that can guide a revision use [play review](playtest-research.md).


## Input and game feel

Game feel depends on how an intention becomes an action and how clearly the result answers it. Tune around the requested devices and experience. A heavy crane, a nimble character and a patient puzzle need different response curves.

### Tune a short repeated activity

Try a few seconds of the core action before expanding its rules. Observe the delay from intention to response, movement and stopping, contact, recovery and the next input. Camera movement can change the perceived speed, weight and precision of the same action. For a turn or a menu choice, inspect acknowledgement, state change and the opportunity to choose again.

Ask what makes repeating or varying this action appealing. A small response, a controllable arc, an interesting contact or an expressive variation may already reward the player. Match feedback to the activity's rhythm. Give a quiet or careful action enough space for its result to register. Check whether repeated sounds, effects or forced waits become tiring after several attempts.

### Separate commitment and consequence

In a bell workshop the mallet lifts when pressed, rings only on contact and rebounds before it can strike again. A loud chime on the press makes a miss sound successful. Watch the mallet just before contact, at contact and just after it. If the animation plays faster, sound and scoring should still follow the intersection. Compare a glancing blow, a square hit and an empty swing.

Try a second strike during recovery, then release and wait. A short buffer may help a rhythm game but surprise someone delicately tuning a bell. Check that an old press cannot fire after changing tools. Pause mid-swing, resume and listen for a duplicate. Compare muted play and reduced motion. Preserve the timing cue in each.

### Tune forgiveness against intent

A platformer may accept a jump briefly after leaving an edge or remember a press made shortly before landing. Start with a small interval, observe early and late attempts, then adjust for the audience. Treat these as options. A precision game may deliberately demand exact timing.

Separate the accepted input window from the reachable trajectory. The [jump calculation and replay example](physics-tuning.md#a-jump-that-always-falls-short) distinguishes an early press from insufficient range.

Capture a miss just before, inside and just after the intended window. Check whether the input reached the game, whether the action was accepted and where the result diverged. Predict which attempt a change should rescue and which should still fail. If every attempt succeeds after widening a window, check whether the timing decision still serves the game. A failed attempt also needs a readable cause so the next attempt can change.

For dragging, retain the pointer's offset inside the object so pickup does not jump. Make the destination readable before release. Consider a generous hit area around a small visible handle. Cancel or return an invalid drop visibly. Touch and mouse may share the same move operation while using different input handlers. Test release outside the target, an interrupted gesture and an immediate second gesture.

### Make feedback explain the event

A successful hit can combine target movement, a contact sound and a brief accent. Keep the point of contact visible. A failed placement can show the occupied space or incompatible connection. Color, words and sound can reinforce each other, helping players who miss one cue.

Use shake, flashes and particles sparingly enough to preserve the next cue. Provide a mute control and honor reduced motion where available. Unlock browser audio from the player's gesture and check the mix during actual interaction. Loudness and rapid repetition can make otherwise clear feedback tiring.

The shipped glider keeps the warning tied to current conditions. In `games/glider/game/rules.js`, `stallSpeed(bank)` raises the required speed as the bank steepens. In `games/glider/game/main.js`, `drawTape` moves the warning band with that value, while `flightMessage` uses current instrument readings for lift and sink guidance. A past lift message could otherwise outlive the patch of rising air.

Test the proposed benefit by changing bank at the same airspeed and watching the band before a stall. Ask a fresh player what changed and what they will try. If the band moves correctly but the player repeats the same mistake without understanding it, inspect cue placement or interpretation. If the band disagrees with the actual stall, inspect the state connection. Faster reactions and larger effects alone do not resolve either problem.

### Compare one change in play

Hold the starting situation constant. Try the action before and after changing input timing, movement or feedback. Observe whether the player can anticipate, commit, see the result and act again. Separate intended weight from input delay. Smooth animation alone does not establish a usable control.


## Game feel and juice

Game feel is the player's sense that their input does something, now, with weight. "Juice"
is the extra feedback that makes an action satisfying. In Jonasson & Purho's *Juice It or Lose
It* (the developer conference 2012) a plain game is made satisfying live on stage with small tricks (particles,
reactions). In the *Art of Screenshake* talk (Nijman, Control Conference, Amsterdam, 2013)
a deliberately dull side-scrolling shooter gets 30 small tweaks, e.g. kicking the screen
opposite to the gunfire. The counterweight is
The game-feel talk author's *Don't the live game-feel demonstration* (the developer conference 2014): polish that does not fit the world
(off-palette effects, needless bounce) reduces immersion. Juice must serve readability of
consequences, not decorate.

Feedback makes the consequences of the game's rules unmistakable. Reserve the strongest
effects for events that change play, such as a bank run, a default, or the vault crossing the
reserve line.

### 1. Latency budget

| Limit | Meaning | Source |
|-------|---------|--------|
| **0.1 s** | feels instantaneous; the result itself is enough feedback | Nielsen 1993, after Miller 1968 and Card et al. 1991 |
| **1 s** | flow of thought stays uninterrupted | same |
| **10 s** | attention stays on the task | same |

### 2. Anticipation → impact → settle

Animation principles (anticipation, follow-through, slow in/slow out: Thomas & Johnston,
*the animation handbook*, 1981, ch. 3 "The Principles of Animation"). Each meaningful event has
three phases:

| Phase | Purpose | Duration (house defaults, 60 fps) |
|-------|---------|-----------------------------------|
| **Anticipation** | tells the player something is coming; for world events (a crowd gathering, a loan card trembling before default), not for the player's own input | 100–300 ms, or a whole turn as a telegraph |
| **Impact** | the moment of change: peak scale/flash/shake/sound, the number delta appears | 1–3 frames to peak; delta chip appears at once |
| **Settle** | returns to rest so the new state is readable: ease-out, small overshoot (5–10 %), particles fade | 150–400 ms |

Never put anticipation between the player's click and the acknowledgement: that is latency.
The acknowledgement is immediate; anticipation belongs to consequences the world produces.

Numbers: tween a counter over 300–600 ms, but show the signed delta chip (`−15`) at once so the
result is readable instantly, and in `?fast=1` jump straight to the value.

### 3. Screenshake

- **Scale with importance**: none on routine actions; small (2–4 px at 1080p) on notable
  events; ≤ 12 px for the biggest (house rule). Duration 100–300 ms with decay.
- **Smooth, not white noise**: drive offsets from smooth noise or damped sine, translation plus
  ≤ 1° rotation; random per-frame jitter reads as a glitch.
- **Shake the world, not the text.** HUD, buttons and numbers stay still so they remain
  readable and clickable.
- **Directional**: kick away from the impact source when there is one.
- **Off under reduced motion** and behind an in-game setting (game guidance intermediate: "Provide an
  option to turn off / hide background movement"; web accessibility criterion 2.3.3 Animation from Interactions).
- Camera-juice math for shake and smoothing is covered by Eiserloh's *Juicing Your Cameras
  With Math* (GDC 2016); the talk's internal details were not verified here.

### 4. Hit-stop (freeze frames)

A brief freeze at impact that sells weight. Sakurai describes it as the pause that emphasises a
hit's power ("both parties momentarily freeze"), with a cap so it never grows without limit
(Famitsu column vol. 490, 2015, English translation by Source Gaming). Reference values from Smash Bros. (SSBWiki): Smash 4 hitlag
`⌊(d·0.3846 + 5)⌋` frames → ~8 frames (133 ms) for a 10 % hit; Ultimate `⌊(d·0.65 + 6)⌋` → ~12
frames (200 ms); cap 30 frames.

### 5. Flashing and photosensitivity

- **≤ 3 flashes in any 1-second period** (web accessibility criterion 2.3.1, Level A), unless the flash is below the
  general and red flash thresholds.
- A *general flash* is a pair of opposing changes in relative luminance of ≥ 10 % of the
  maximum where the darker image is below 0.80; a *red flash* involves a saturated red.
- Area threshold: concurrent flashing area under 0.006 sr (≈ 25 % of a 10° visual field); the web accessibility standard
  approximates it as a 341×256 px rectangle on a 1024×768 screen, i.e. ~11 % of screen area.
- Practice: damage or alarm signals are vignettes or edge glows with ≥ 100 ms ramps, not full
  screen on/off; avoid saturated red full-screen pulses; avoid high-contrast stripes and
  repetitive patterns (game guidance basic: "Avoid flickering images and repetitive patterns").

### 6. Sound

- Every player action has a short acknowledgement sound; success and failure sound different;
  each key event has a distinct sound (game guidance intermediate).
- No information by sound alone (game guidance basic); every sound cue has a visual twin.
- Separate volume for effects and music, plus mute (game guidance basic); remember the settings (game guidance
  basic: "Ensure that all settings are saved/remembered").
- Start or resume the `AudioContext` on the first gesture (ga-build trap).
- Repeated sounds: vary pitch/sample slightly to avoid fatigue (house practice); cap
  simultaneous voices; duck music under important cues.

### 7. Easing and timing

Use the standard easing equations to shape acceleration and deceleration. The cited 2002 motion and tweening chapter (ch. 7) derives the curves.

| Motion | Curve | Duration (house defaults) |
|--------|-------|---------------------------|
| Response to input (press, pop-in) | ease-out (fast start reads as responsive) | 80–150 ms |
| Element entering | ease-out, optional small overshoot / spring | 150–250 ms |
| Element leaving | ease-in | 100–200 ms |
| Moving between two places (coin to vault) | ease-in-out, arc path | 250–600 ms, scaled by distance |
| Panel / sheet | ease-out | 200–300 ms |
| Scene change | crossfade | 300–500 ms |

Linear only for things that represent time (progress bars, timers). Use elapsed time, not frame
counts, so background tabs and slow machines stay correct (ga-build).

### 8. Juice budget and the reduced-motion map

| Tier | Example | Duration | Hit-stop | World shake | Particles | Sound | Number pop |
|------|---------|----------|----------|-------------|-----------|-------|------------|
| Small | A customer hands over a deposit | 80–150 ms | 0 ms | 0 px | 0–4 at the contact point | One soft clink | Show the signed change immediately when useful |
| Medium | The vault drops below reserve | 150–300 ms | 0 ms by default, 50–60 ms for a major impact | 0–4 px for 100–180 ms | 6–12 local sparks or dust motes | A distinct cue for the resulting state | Show the signed change immediately and ease the counter toward its new value over 300–600 ms |
| Large | The run peaks and the bank shutters | 250–600 ms for the impact and settle | 100–120 ms | 6–12 px for 150–300 ms | 20–40 in a short, scene-local burst | A signature cue with room in the mix | Show the signed change immediately when it matters and leave the final value readable |

Place the primary cue on the affected object. For example, let the reserve bar physically
unlatch before the crowd reacts, then use the HUD to show the amount. Give failure a silhouette
or composition of its own. Pair alarm colour with shape, pose or movement. Pool particles and
cap simultaneous bursts so a busy scene stays readable.

Reduced motion (`prefers-reduced-motion: reduce` or the in-game toggle, browser API documentation):

| Effect | Reduced variant |
|--------|-----------------|
| shake, parallax, zoom punches | off |
| moving tweens (coin arcs, sliding panels) | crossfade or instant |
| pulsing highlights | static outline + icon |
| hit-stop | keep (no motion) or off |
| flashes | slow fade |

Scaling and panning large objects are typical vestibular triggers (browser API documentation); opacity changes are
not motion animation under web accessibility criterion 2.3.3.

### 9. Check the graybox with the text hidden

Build the true core loop with placeholder art and reach both endings before producing final
assets. Turn off DOM and SVG lettering while you play. Use value and distinct silhouettes to
identify the actor, target, interactable objects and hazards at play size. Record the nearest
reference game and the difference in your core interaction. Use the reference to check clarity
and pacing, and draw your own objects and layout.

- Capture the target with and without its control mark. For a transparent hotspot on a DOM or
  SVG prop, `data-ga-world-object` on the prop lets the verifier isolate its pixels. For a
  canvas sprite, mark the sprite-aligned hotspot with `data-ga-world-object` so the verifier
  can check for local contrast through the hotspot. Put both inside `data-ga-world`.
- Capture the same starting scene with an action and without input. Look for an action-dependent
  change in the world. Use `data-ga-hud` on the HUD bands so the comparison can exclude them.
  The automated no-text check allows up to 300 ms for that evidence. Keep the 100 ms design
  target in §1.
- Compare settled win and loss frames from the same seed. Check both can also be told apart
  by silhouette or composition by someone who has never seen the rules.
- Fire two impacts 30 ms apart. Verify that motion settles, the second stop completes, and
  another purposeful input works during the freeze. Check a paused or stuck screen by
  comparing it against equivalent play without input.
