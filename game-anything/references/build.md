# Build

## Build

Start with a playable transition in the chosen engine. Route player input and simulation through the same state change. Check reset, the visible result and the requested export before expanding the scene.

Build


## Build

Choose the template at adoption once the concept and art route are set. If no genre
template fits, start with `--engine scene` for a staged world or `--engine 3d` when
aiming, movement or scale depends on depth. Each starter separates the kernel, rules and view.

```
game/index.html      full-screen world with an engine canvas and DOM controls
game/style.css       scene layout and world positioning
game/style-pack/     selected tokens, UI kit, engine styles and rendering recipes
game/ga-kernel.js    turns rules into window.__GA__ (do not edit)
game/rules.js        pure rules: init, actions, apply, status, progress, tags
game/i18n.js         loads the selected locale before starting the view
game/i18n/*.json     table for each shipped locale
game/main.js         view: camera, world drawn from state, hotspots that follow world objects
ga.json             package metadata, locales and headless environment declaration
```

The template is world-first on purpose: keep its shape (world fills the screen, actions are
hotspots on world objects via `at`, words in bubbles and thin bands) and stage scenes with the
selected pack's artwork and UI components. Do not bring back a side panel, card list or button row as the main screen; the
`world` suite in `npx --no-install ga validate` fails it.

### Engines

| Template | Use it for | Init flag |
|---|---|---|
| `scene` | Default for a staged 2.5D world. `phaser` diorama has floor-plane depth, a walking crew, portrait dialogue, on-object input and a staged milestone. | `--engine scene` |
| `browser` | Small 2D scenes with a single camera frame and a few custom-drawn objects. | `--engine plain` (also the CLI default) |
| `realtime` | Timing and arcade games that need a clock, keyboard and touch controls. | `--engine realtime` or `--realtime` |
| `3d` | Spatial movement, timed abilities and 3D interaction with a responsive cast. | `--engine 3d` |
| `diorama` | A lit three.js set with a toy-like cast, made from named props and people, no model files or keys. Turn-based or point-and-act games set in a room, yard or shop. | `--engine diorama` |

For procedural 3D use the Three kit in `game/three`. Start from
`game/lamps.js` for lathed shapes, glass, particles and physics. Use the code route without
an editor. A request for original offline props can use `ga assets blender <dir> <recipe.json> --author <name>`.

For a three.js set built from named props, run `npx --no-install ga init <dir> --id <id> --title "<title>" --engine diorama`
and follow Diorama engine: place things by slot, never invent geometry,
and fix every A18 layout message the art suite prints. For a 2.5D `phaser` scene run
`npx --no-install ga init <dir> --id <id> --title "<title>" --engine scene`. Read
Engine notes for `phaser` version and renderer details, scaling a map
to a full game, and browser capture. The scene template forces Canvas for predictable headless
captures. Verify the actual pixels when changing renderer or introducing a new effect.

For timing-driven action, the realtime template runs one `__GA__.step` per 100 ms tick in
normal play and hands the clock to the harness in `?fast=1` or agent mode. `game/clock.js`
samples timestamped keyboard and touch edges before each tick. Keep the move buffer and
named cancel windows in `rules.js`, where `apply` and `tags` can share the same prediction.
Update the environment observation space when an action clock or queued input changes what
the player can do. Reuse the [action contract](animation.md#realtime-action-contract)
for events, contact order and replay checks.

#### Editor export at adoption

Choose this route when the concept requires an editor-authored scene. Check the host with
`ga doctor` for the editor and matching Web export support. Unity also requires build activation.

```sh
ga init <dir> --adopt --id <id> --title "<title in ga.json>" --engine godot
ga init <dir> --adopt --id <id> --title "<title in ga.json>" --engine unity
```

Use one of these commands and omit `--adopt` for a standalone scaffold. For non-plain
engine starters, omit `--title-zh` and set the localized titles in `game/i18n/`.
Run `ga build <dir>` on trusted local editor sources to build `game/web/index.html` before asking for an
in-game still. After export, run `ga verify <dir> --only launch,render,input,determinism,i18n,env`.
Continue after a current native frame paints and a live action changes state. If the build
host lacks a prerequisite, record the export as unverified.
Engine export contract

### Apply the chosen look

A game started with `ga start` takes its look from its art bible and art route, and its template
is added with `ga init --adopt` without `--style`; make the art on that route. For a browser
starter outside that flow, pass the owner's confirmed style pack ID to
`npx --no-install ga init <dir> --id <id> --title "<title>" --engine <engine> --style <pack>`.
For a matched reference, also pass `--style-overrides` with the confirmed palette role JSON.
Keep the exact owner choice in the frozen requirements. Build characters, terrain and
interactive props from this pack's pinned art family. Stage one playable moment against
its sample before expanding. Keep the buttons, HUD, panels, dialogue and results in the
supplied kit. Place targets over the visible world objects and use token roles for the
Canvas, `phaser` or 3D renderer view. Style pack guide

Run `npx --no-install ga art-check <dir> --only style --json` after each visual change. Fix the reported
rule IDs and rerun until the diagnostic passes. Run the browser with normal controls and
capture the first screen in each shipped locale and target layout, a mid-play frame and the staged
result. Send the captures and matched sample to the art reviewer. Apply the review's
specific corrections and rerun both checks before adding more content.

### Rules layer (`rules.js`)

- Pure functions of `S` and the `tools` the kernel passes (`rand`, `int`, `pick`, `chance`,
  `log`). Never `Math.random`, `Date`, `performance.now`, DOM or timers in rules.
- `actions(S)` lists what the player can do now, each `{ id, ...data }`, with exactly one
  `idle: true` action (end day / wait). Ids are stable strings (`approve-3`, `rate-up`).
- `apply(S, a, t)` changes state. Put anything the view needs to animate into `S` as events
  (`S.events.push({ kind: 'default', loan: 3 })`) and let the view consume them.
- `progress(S)` is a careful player's closeness to winning (see ga-game-design).
- `tags(S, a)` returns `['K1:violate']` etc. exactly as the design says.

### Environment contract from the first commit

Use [activity first](game-design.md) to name the capability
that gets stronger through the player's repeated actions. Keep one playable loop working
in the browser and headlessly from the first commit. When replacing the template scenario,
update `ga.json.env` and the corresponding `rules.env` hooks in the same change.
Follow the Game API and [environment skill](environment.md).

- Declare version 1, the observation and action spaces, and a capability card with a held-out
  evaluation and game-specific metrics. Keep every browser action on the same deterministic
  rules path as headless play. A standalone classic rules script can load in both without Node flags.
- Write `observe` as a projection of what the player can perceive or infer at the decision.
  Keep future draws, hidden events and seed/RNG state out of public task specs, observations
  and legal masks. Keep raw snapshots with the evaluator.
  In `counterfactual`, change those private values while preserving what the player can know.
- Use `task` and `setup` to exercise at least three difficulties that change play through
  mechanics such as budgets, timing or objectives. Reserve disjoint train and held-out seed
  ranges. Make every task terminate and have `verify` report trusted success, outcome and score.
- On each playable milestone, run
  `npx --no-install ga verify <dir> --only i18n,env,launch,determinism,world,life,notext`.
  This checks locale switching, task termination, hidden state, matching headless/browser hashes
  and the visible cast and world responses. Replay a task win and loss when changing a verifier.

### Declare and Test the Shipped Locales

- Declare the shipped languages in `ga.json.i18n` and ship their locale tables. The catalogue requires `zh-CN` and `en`.
  Use matching, flat keys with nonempty values. Put the whole phrase in the table when
  interpolating values.
- Load `game/i18n.js` before the view and resolve `const t = await window.GAI18n` before
  rendering. Use `data-i18n` for static text, `data-i18n-label` for accessible names and
  `t(key, vars)` for dynamic HUD, hotspots, dialogue, errors, ceremonies and endings.
  Use stable IDs and message keys in rules so the same episode replays in either locale and headlessly.
- Keep the default locale in `ga.json.i18n.default` and the locale loader aligned. Serve the
  package over HTTP and check each shipped language through the ending on the declared
  layouts. Write startup and controls for those languages in `RUN.md`.

### View layer (`main.js`)

- Read `K.S` in `requestAnimationFrame` or the engine's frame callback. Keep `apply` independent of rendering.
- Mark the view dirty when state changes and batch redraws for the next paint. Never redraw per agent step or restore. Use `K.api.withoutNotifications` during speculative rollouts and apply the chosen move normally so the view receives its event.
- Animate toward state (tweens keyed by ids) so `?fast=1` and agent play never wait on animation.
- Every legal action is a DOM element with `data-ga-action="<id>"` calling `K.api.step(id)`:
  transparent hotspots positioned over the world object the action names (`at`), recomputed from
  the camera every layout. Only the idle action and rare global commands live in the HUD band.
  Real-time games may add an on-screen pad mirroring the keys; mark each pad button with
  `aria-keyshortcuts` (it then counts as direct control, not a panel button).
- Keep text in the DOM at ≥ 18 px at 1080p with ≥ 4.5:1 contrast. Canvas text only for labels
  that are also available in the DOM.
- Scale the canvas to the window with `devicePixelRatio` handled; keep the layout inside the
  viewport (no page scroll on desktop).

### Give the scene a cast

Use the life kit from the first playable frame. The scene and 3D templates
ship local copies. If you choose a Canvas template, adapt the kit to its renderer from the
first playable frame. `phaser` and 3D renderer put illustrated, skippable dialogue over actors in the world and
give accepted actions a visible pose response. Start with a framed scene with layered
foreground, playable ground and background. Use an oblique diorama for board-like spaces
or a perspective camera where aiming, traversal or scale depends on it.

- Translate rules events into presentation cues. Give each actor a goal, a floor-space
  route and a look target. Visible roles need distinct silhouettes and readable idle, walk,
  work, react, celebrate and fail poses. Give each player verb an actor and a witness.
- Play at least one reciprocal NPC exchange in ordinary play. Place brief barks at their
  cause and keep the speaker and target in frame when timing and camera allow. Send only
  localized keys and public facts to the dialogue layer.
- Review each shipped locale at player speed. Check action responses with dialogue skipped, while
  panning and at the smallest viewport. Clear presentation queues on reset or restore.
- Publish the current rendered cast and depth basis using the life witness.
  Use the life gate to check visible responses within 300 ms. Use a live review to judge
  the acting and the scene's staging.

### Traps that fail silently

- Audio: create or resume the `AudioContext` on the first click; before that `play()` is blocked.
- Background tabs stop `requestAnimationFrame`; time-based animation must use elapsed time.
- Replacing `innerHTML` drops focus and listeners; delegate clicks on a stable parent.
- Headless `Chromium` may use software WebGL. A created canvas and a ready API can coexist with
  a blank playfield. Run `npx --no-install ga validate` and open `qa/shots/render-0-start.png`.
- Lay out `phaser` hotspots after the camera has rendered, using its current matrix. Project the
  sprite's actual tweened position, including camera shake, before placing the DOM element.
- Reset and restore must discard view effects from the previous state. In `?fast=1` position the
  sprites and camera directly. A rules step may finish before the next engine frame.
- Fonts missing a glyph fall back silently; self-host fonts or use system stacks.

### Done when

Run `npx --no-install ga validate <dir>`, `npx --no-install ga playtest <dir>` and the full `npx --no-install ga verify <dir>` for
release evidence. Use `RUN.md` for startup and controls.


## Real-time 3D with the Game API

```sh
node harness/cli/ga.mjs init games/my-arena --engine 3d --id my-arena --title "My Arena"
node harness/cli/ga.mjs serve games/my-arena
node harness/cli/ga.mjs validate games/my-arena
node harness/cli/ga.mjs playtest games/my-arena
```

Relay 09 is a graybox third-person vertical slice. It serves the pinned 3D renderer r187
WebGL2 modules and project licence locally. 3D renderer handles cameras, lights and meshes,
with a small dependency surface for a static package. Arena collision, timing and bot
behavior live in plain JavaScript. [3D renderer r187](https://github.com/mrdoob/three.js/releases/tag/r187)

### Keep the clocks separate

- `rules.js` owns collision, enemy behavior, resources, objectives, and endings. One
  legal command advances one 125 ms tick through the unchanged `ga-kernel.js`. The
  opening exposes three commands plus Wait. The later beats unlock the turning and
  strafing commands and offer Pulse when a charged player reaches its range.
- `main.js` quantizes keyboard, touch and pointer-lock input into those same ids. A tap
  takes the next tick, then buffered mouse yaw and held controls take turns according
  to the input priority. A frame accumulator catches up at most three ticks per frame
  and clears on a visibility change. Raising the simulation rate requires retuning
  movement per tick, command resolution, combat windows and agent search cost.
- `scene.js` receives current and previous poses. Interpolate the actors and camera
  along the shortest yaw arc. Show legality cues such as the shield opening on the
  authoritative tick. Mesh poses, idle motion and ceremony timers stay outside
  snapshots. Snap the view on reset and restore.
- In `?fast=1`, and when the harness injects its driver, there is no automatic tick.
  Controls still invoke `step` explicitly. Capture a frame after advancing a known
  number of ticks. Keep `phase()` aligned with `design/levels.json` and tag actual
  rule applications in `actionTags()`. The player sees shield plates, a dashed range
  ring, hit markers and a lifting relay mast. The knowledge check reads the tags.

### Adapt the slice to the genre

| Genre | Camera and actions | Rules and opponents |
| --- | --- | --- |
| FPS | Attach the camera to the eye pose. Add bounded yaw and pitch as legal commands. Map pointer deltas to those commands and keep the pad and keyboard equivalents. | Give gates, bots and targets simple collision volumes. Resolve sight and hits with the same authoritative collision data. Start with authored patrol links and explicit aim, telegraph, cooldown and reposition states. |
| Third-person action | Follow outside the avatar and shorten the camera boom near walls. Keep camera occlusion queries in the view. Add distinct telegraphs and silhouette changes for movement, impacts and cancels. | Use fixed tick windows for commitment, cooldown and recovery. Use simple sweeps for movement and define a stable update order when several actors enter the same space. |
| MOBA-style arena | Use an elevated chase or orthographic view with readable lane, objective and unit silhouettes. Turn world clicks into discrete actions such as move to a nearby node, focus a legal target or use an ability. | Advance minion waves and objectives on tick counters. Build deterministic lane graphs and threat checks. Keep team, cooldown, target and spawn data in snapshots. Give bots lane, contest and retreat states with fixed tie breaks. |

Relay 09 uses an X/Z arena plane, clamped bounds, axis-separated movement, simple
cover boxes and planar ray tests. Keep collision and navigation data alongside the
level's authored layout so rendered cover and blockers agree. Add a deterministic
spatial grid when brute force becomes expensive. For longer routes, start with
waypoint or lane graphs and a bounded A* search with a stable tie break. Escalate to a
baked navmesh for free roaming with many obstacles. Version baked data with the map,
and keep target selection and partial paths reproducible through restoration.

Drive bots from rules. Advance stable unit ids in a documented order, or collect
intents before resolving simultaneous effects. Use the seeded RNG only for decisions
that call for variation. The harness agents use the public API and `progress()`
for evaluation, so give progress a measurable relationship to the actual objective.
Avoid references to render meshes, physics timers or frame callbacks in tool-facing
state. A different runtime's floating-point behavior deserves its own replay checks
before promising cross-platform lockstep.

### Performance tiers and traps

| Tier | Rendering budget |
| --- | --- |
| CI / software WebGL | Use a 1× viewport, primitives, reused geometries and materials, and no shadow maps or postprocessing. Check scene pixels and replay hashes independently. |
| Mobile | Cap DPR around 1–1.5 as a starting point. Use instancing for repeated props, conservative visibility distances and few blended effects. Measure frame times on a device. |
| Desktop | Profile before adding shadow maps, skinned meshes or passes. Fit any directional shadow camera to the active play area and dispose replaced level resources. |

Keep the rules tick and action legality identical across graphics tiers. The template
batches static boxes and range markings with instancing and shades the scene with a
diffuse key and fill. CI may render with SwiftShader, llvmpipe, or another fallback. Log the actual canvas
`RENDERER` or `UNMASKED_RENDERER_WEBGL` and confirm a screenshot has meaningful pixels
after `window.__GA__` is ready. A healthy software frame verifies compatibility.
Use hardware runs for GPU budgets. Test context recovery by losing and restoring the
context and shooting again. Direct pixel reads can be empty once the WebGL drawing
buffer has been presented. A canvas screenshot avoids relying on buffer preservation.
If a resize stretches the scene, check the backing buffer, camera aspect and
`updateProjectionMatrix()`. A black scene can come from a misplaced camera, missing
lights or a failed module request. Start with a known unlit primitive to narrow it
down. Color textures imported by hand need an explicit sRGB color space. When adding
glTF actors, initialise shared loaders and clone skinned rigs with `SkeletonUtils`
before assigning animation mixers. Serve modules and any loader decoders from the
package and keep them aligned with its pinned release.


## Diorama engine

`npx --no-install ga init <dir> --id <id> --title "<title>" --engine diorama` copies the diorama kit into
`game/diorama/` and a playable farm-yard sample into `game/main.js`. The kit holds the look: a
three-band toon ramp with ink outlines, warm sun and sky light, soft shadows, a fixed camera per
orientation, a curated palette and a chibi cast with faces, poses and emotes. A game only says
*what* is in the scene and *where it belongs*. That is why it looks good with any model behind it,
and with no 3D-model service or key.

### Rules

1. Compose with the kit's words only. Do not write meshes, materials, lights, shaders or camera
   code; if a thing is missing, use the nearest prop and give it a palette colour.
2. Place by slot, not by coordinates. The kit finds a free spot, turns the thing the right way and
   throws an error that names what to try when there is no room.
3. Give an `id` to everything the player acts on or that speaks. Rules name those ids in `at`;
   the view puts a hotspot on them and `d.pick()` turns a click on them into the same action.
4. Keep `window.__GA_LAYOUT__ = () => d.audit()`. The art suite runs it in every captured frame on
   desktop and phone (A18) and prints each problem with its fix. Fix the scene, not the check.
5. Big moments use the kit's staging, not pop-ups: `d.react`, `d.talk`, `d.sparkle`, `d.punch`,
   `d.celebrate`, `d.mood('gold' | 'night')`.

### Words

```js
d.room({ w: 16, d: 12, floor: 'planks' | 'tiles', windows: [-4.5, 4.5] });  // or d.yard({ w: 22, d: 16 })
d.prop(kind, { slot, id, scale, ...kindOptions });
d.person(id, { slot, outfit, hairStyle, hair, hat, apron, glasses, tie, accessory, face, scale, seated });
d.bake();                       // after the static set, before live props
d.mood('day' | 'gold' | 'dusk' | 'night');
d.react(id, face, { emote: '!' | '?' | '♥' | '…' | '♪' | '✓' | '✗' }); d.talk(id, seconds);
person.setPose('idle' | 'point' | 'cheer' | 'slump' | 'think' | 'carry' | 'shrug' | 'wave' | 'work');
```

Prop kinds: table, desk, chair, stool, bench, counter, shelf, cabinet, crate, barrel, sack,
plant, tree, pine, bush, rock, fence, lamp, lantern, sign, rug, papers, cup, jar, oven, stove,
cart, bed, stall, well, house, flower, board, clock, bread, pot, anvil, mailbox, easel, books, observatory, telescope, orrery.

For a sky-watching scene, put the observatory in a yard's `back` slot and the tripod telescope on
the `floor`. The orrery fits on a large table at `scale: 0.5`. All three accept `color` for the enamel
finish. The orrery's two planets move with `d.update` and pause for reduced motion. Their orbits
are decorative. Drive any assessed orbital mechanics with the game's own simulation.
In a repository checkout, preview `harness/tools/art-kits/diorama/gallery/index.html?scene=observatory&look=clay`.

Faces: neutral, happy, smile, angry, worried, shocked, sad, thinking. Hair: short, bun, bob, long,
ponytail, spiky, bald, cap, curls, none. Hats: chef, straw, beanie, helmet, crown. Looks
(`createDiorama(host, { look })`): toon (default), lowpoly, clay, voxel.

Slots: `back-wall`, `left-wall`, `corner`, `floor`, `front` in a room; `back`, `left`, `right`,
`front`, `floor` in a yard; and relative to an id: `behind:<id>` (faces the camera, e.g. a baker
behind the counter), `front:<id>` (three-quarter turn toward the target), `beside:<id>`,
`on:<id>` (stacks on its top), `around:<id>` (chairs around a table).

### Finish (built in, do not rebuild)

The kit already renders with a finished image pipeline: ambient occlusion in creases, bloom on lamps and
glowing things only, neutral tone mapping that keeps the palette, a warm grade, vignette, and a tilt-shift
focus band that makes the set read as a miniature. It also adds a gradient sky with a sun glow, distance
fog, environment light, bevelled box edges, floating dust (fireflies at dusk and night), and in `yard()`
rolling terrain, a draped path with edging stones and swaying instanced grass that keeps clear of every
placed prop. Do not add another renderer pass, EffectComposer or lights on top. To tune, change
`d.post.settings` (`bloom`, `threshold`, `exposure`, `focus`, `band`, `tilt`, `saturation`, `vignette`,
`ao`); `d.mood()` already sets the grade per mood. Software renderers in headless checks skip the post
chain on purpose, so judge the look in a real browser (or `?quality=full`).

### Audit messages

| Code | Meaning | Usual fix |
|---|---|---|
| overlap | two things pass through each other | place one of them with a slot |
| offscreen | a person, or most of a named prop, is outside the frame | move it toward the middle |
| under-hud | the top of a named thing is under the top HUD band | move it forward |
| tiny | a named thing is under 7% of the screen | bring it forward or scale it up |
| hidden-face | something stands between the camera and a face | move the person or the thing in front |
| bare-floor | most of the visible floor is empty | add props in the named region or shrink the room |
| back-turned (warning) | only the back of a named person's head shows | turn them if they speak or react |

Calibration lives in `harness/tools/art-kits/diorama/gallery/audit.html`: the healthy scenes pass
and each broken scene fails its own check at 1280×720.


## Web engines for Game-Anything

### 2D scene template

Choose a rule with a visible consequence before opening the editor. In a dispatch game, the
kernel decides whether a vehicle can leave. The scene renderer paints the gate and positions the vehicle
using that decision. Compare a permitted dispatch and a blocked dispatch through the real DOM
control, then send the same action IDs to the rules runner. Keep the scene responsive in both
cases.

`scene` pins its scene renderer at version 4.2.1 and defaults to Canvas so opening the yard avoids software
WebGL shader compilation and readback stalls. `?renderer=webgl` enables the original GPU camera
pass on compatible browsers, with its Canvas fallback. The browser bundle and licence
ship in `game/vendor/`. The asset manifest records the runtime in `reuse`. Site textures,
the crew kit, and the sound cues are generated
in code. A static server serves the game without a CDN or build step.
[Scene renderer 4.2.1 release](https://github.com/phaserjs/phaser/releases/tag/v4.2.1)

#### Draw and input

1. Keep the rules, phases and seeded RNG in the kernel. The scene projects that state into
   procedural ground textures, props, a circuit, and the crew. Tie an action's `at` to a
   visible object, and send DOM input through `K.api.step`. Camera movement spends no turn.
2. Author objects on one ground plane. `layout.js` projects it in isometric or top-down view.
   `world.js` bakes the floor and cuts walls into short sortable pieces. Sort props, machines,
   and crew by the screen Y of their ground contact, with contact shadows on a lower layer.
   Split long occluders at tile boundaries. Position DOM hotspots from the rendered
   `matrixCombined` and the current foot or relay anchor. Convert backing pixels through
   the canvas bounds if you introduce a HiDPI buffer.
   [Pinned camera implementation](https://raw.githubusercontent.com/phaserjs/phaser/v4.2.1/src/cameras/2d/Camera.js)
3. Reset the rules and publish the synchronous Game API in `boot.js`, before CSS, the locale
   table or scene renderer. Load the view asynchronously and reconcile the latest snapshot when it
   starts. Paint the ridge, floor, crew and relays first. Add the prop atlas and optional
   camera pass on the following frame. Reset and restore discard transient cues, and
   `?fast=1` snaps the camera and crew without playing a ceremony. Keep presentation flags
   outside the rule state.
4. Swap material ramps, outline, key direction, phase lighting, bloom, vignette, and the
   five-point RGB lookup curve in `lookdev.js`. The default is neutral. Use `?look=oxide`,
   `?look=midnight`, and `?look=newsprint` to compare replacements. The WebGL camera pass in
   `post.js` grades the composited scene. Canvas uses baked face lighting and shadows
   with a CSS vignette.
   [Custom filter example for the scene renderer](https://phaser.io/oss/examples/v4.1.0/renderer/view/custom-filter)
5. Show phase and terminal changes in the world itself. Commissioning uses a punch-in and a
   stamp, while win and loss change the gate and site light after the effects settle.
   The reduced-motion preference keeps the scene response while removing shake and camera punch.
   `?view=map` checks the same play state in an overhead camera.

#### Expanding the vertical slice

The template stages a three-sector relay run with 22 decisions. Carry forward the shared
projection, camera and scene feedback. Write the new game's rules and content independently
of its presentation. The local headless declaration demonstrates task difficulty, disjoint
evaluation seeds, observations derived from visible geometry and a terminal verifier.

| Game | Map and content | Interaction and simulation |
|---|---|---|
| 4X / tactics | Store integer tile IDs, terrain, ownership and occupants separately. For hexes use axial coordinates, a hex distance heuristic, and the same hex-to-world projection for sprites, cursor and path overlays. Stream fixed-size chunks near the camera. Store explored/fog state per faction. | Select by tile or visible unit, then preview legal targets and movement costs. Run A* or a bounded movement flood on the rule grid. Advance turns in a stable unit order. Start with one playable civilization and a complete turn cycle before producing additional factions. |
| City builder | Chunk terrain and parcels independently of the camera. Use separate layers for zoning, roads, structures and optional utility overlays. Store buildings by footprint and stable ID. | Convert pointer coordinates to a snapped footprint. Compute occupancy and adjacency in rules. Recalculate traffic or utilities on dirty graph regions or deterministic ticks. Review one growing district in the first slice before producing the full city. |
| RPG | Store authored collision, navigation and spawn data separate from display tiles. Keep NPC and portal IDs stable across maps. Stream neighboring tiles or load by room through a scene transition. | Route walks across valid grid neighbors, show the sprite traversing those tiles, and anchor dialogue and actions to characters. Reconcile footsteps and animations to movement already resolved by rules. Build a connected quest or combat loop in one region before adding regions. |
| Circuit sandbox | Store grid cells, facing ports, components and connected nets. Keep trace segments and reusable parts in separate layers. Chunk the display while keeping logical net IDs global. | Snap and rotate parts on the grid, show a candidate connection, then let rules resolve compatible ports and recompute affected nets. For larger circuits use dirty-net propagation with stable event ordering and bounded simulation steps. |

Measure performance at the expected visible-unit count under pan, zoom and effects. At 60 fps
the whole frame has about 16.7 ms. Log p95 frame time on target devices and keep a representative
busy-map save to replay. Cull static tiles by visible chunk, reuse an atlas and pool transient
sprites. Update only changed unit poses and dirty map layers. Keep DOM hotspots for currently
actionable targets. At high counts, use a spatial index to select targets and expose their
legal actions in the DOM. Profile before adding an ECS, renderer changes or workers.

For production saves, store a schema version with the kernel snapshot, seed and RNG state,
content IDs, turn or tick, queued decisions and any pending simulation needed to resume.
Persist camera and selection preferences with the view settings. Migrate or reject incompatible
snapshots explicitly. Restore a busy-map save into a fresh page and replay the next few actions,
comparing state hashes. Use a new save-schema version when adding content that changes state
shape or rule interpretation.

### Runtime checks and silent failures

- `ga validate` captures `qa/shots/render-0-start.png`. Open it and a frame of a scripted
  world interaction or ceremony. Record browser errors and renderer type. A ready API or
  non-empty display list can coexist with missing textures or an empty canvas. Scene transitions queue for the next engine step. Wait for the target scene and a rendered frame.
- The scene test holds the scene runtime and the locale response to exercise the rules API before
  presentation. It also launches `?renderer=webgl` in the automation browser with `--use-angle=swiftshader`
  and `--enable-unsafe-swiftshader`, then checks the WebGL context and the canvas pixels
  after `#stage[data-detail="full"]` reports the finished frame.
- Verify a Canvas launch and real input as well. `data-renderer` on the stage identifies
  the active renderer. Cap the backing resolution for expensive scenes and profile
  presentation on the target device before growing the map or adding filters.
- Queue textures in preload, check the actual texture key and watch for 404s. A missing-texture
  placeholder can look like valid graybox art. Resume audio on the first player gesture and
  verify it separately because a screenshot cannot catch a suspended audio context.
- Keep event handlers on stable DOM parents. Remove document and registry listeners when
  scenes can restart. Clamp large visual delta-time jumps after a background tab resumes.
  Keep elapsed wall time out of deterministic rules.
