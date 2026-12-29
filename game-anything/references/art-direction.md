# Art direction

## Establish a visual hierarchy at play size

Choose a shape language and lighting rule that express the place. A wax workshop might use rounded pools, opaque cool edges and warm translucent centers. Apply the rule to objects of different scale. A picture with the same highlight on wax, stone and cloth loses the material distinctions the player needs.

Block actor, target and ground as three values. Check the reach point and destination on the smallest supported screen before detailing interiors. Reserve strongest local contrast or motion for the current decision. Let accents travel with changing priority. A decorative window can accidentally look more actionable than a door.

Compare the opening, a crowded moment and a failure at normal speed. Squint or remove hue. If the affordance disappears, adjust overlap, value or negative space. [View and depth](camera-feel.md).

### Further reading

[Check a local effect against the playable volume](assets.md#local-effects)

[code art craft](art-direction-code-art.md) · code art recipes · staging

Art direction, live framing and style review


## Art direction

### Approve the style

Write the art bible with `npx --no-install ga art bible <dir>` (`design/art-bible.json`) and
choose the art route at step 4 of `ga next`, before the template. Take the place, responsive cast and
payoff from the chosen [experience target](game-design.md). At step 6, make a styled, playable first move before asking for the style decision. Show where the player acts and where its consequence lands
on the desktop and target touch layouts. Keep the key art separate from the board. Render the title
and interface in the game. In the first contact frame the target and its changed state should be
readable together. Declare the assets carrying the scene in the [asset ledger](assets.md).

Write `design/art-play.json` and run `npx --no-install ga shots <dir> --art`. Use one `firstMove`
entry per platform, including `desktop`. Each entry uses a live input witness
and observes a state value that changes because of the input. Use selectors for taps and touch
drag coordinates for a canvas where needed. A real placement, redirection or timing decision makes
a suitable first move. Keep the capture seed fixed.

```json
{
  "version": 1,
  "seed": 7,
  "firstMove": {
    "desktop": {"id":"plant","events":[{"kind":"click","target":"#sunny-bed"}],"expect":{"source":"state","path":["bed","planted"],"equals":true}},
    "phone": {"id":"plant","events":[{"kind":"click","target":"#sunny-bed"}],"expect":{"source":"state","path":["bed","planted"],"equals":true}}
  }
}
```

Open `npx --no-install ga checkpoint <dir> style --still <key-art>` and inspect the comparison
in the owner’s language. The page offers one style decision and a link to the frozen preview. Use
the host's private preview for another device. Record the same key art, `--art-capture` ID and
revision with the owner’s verdict. The desktop and touch views are captured in each shipped locale.

For an original project style, set `ga.json.style` to
`{ "source": "project", "artBible": "design/art.md", "palette": "design/palette.json", "fonts": [] }`.
The palette file accepts a JSON array or map of six-digit hex colors. To declare typography and
UI sizes, use the same `style.palette` path for a JSON definition such as
`{"palette":{"ink":"#22303c"},"properties":{"--project-font":"system-ui, sans-serif","--project-body":"18px"}}`.
Expose each palette colour and each declared property as CSS custom properties on `:root`.
Use the declared properties in font, spacing and sizing declarations. Read the same tokens
when drawing text on canvas. Derive blends and opacity from approved colours. Keep live inline
styles for positioning. List shipped fonts by their package-relative paths under `game/` and
load them locally. Style packs can also carry checksum-pinned fonts and their upstream licence
texts under `game/style-pack/`.

Run `npx --no-install ga verify <dir> --only style --json` to get the
`projectStyleDigest` for the independent art review. Include it with the current build digest
and the reviewer's screenshot verdict. For built-in styles, set `source` to `builtin` with the
pack ID. Existing `style.pack` declarations retain their meaning.
Checkpoint commands

### Greybox and playable slice

After the owner approves the style, develop the full board, crowded decision,
motion and failure strip, and engine proof in §§0–4 within the approved look. Compare the current
opening, mid-play and result against the chosen target and matched references.
Add an `outcomes` object to `design/art-play.json` with its `platform`, shipped `locale`, and
`success` and `failure` input witnesses. Run the two paths from the same seed and observe the same
state field. The success must end `won` and the failure `lost`. Capture again with `ga shots --art`.
Give a separate reviewer the live build and captured frames. Ask them to identify the actionable
object at contact and explain what they saw change in each outcome. In `design/slice-scores.json`,
put the printed capture ID in `artReview.capture`, the contact path and description in
`artReview.object` (`shot`, `what`), and each outcome path and explanation in
`artReview.success` and `artReview.failure` (`shot`, `because`).

Outputs include `design/art-bible.json` (from step 4), `design/references.md`, `design/refs/`
(saved reference images), `design/art.md` (the longer art notes), three style frames and the chosen visual target in `design/targets/`, `look` in `ga.json`, and
`game/assets/manifest.json` if any file assets ship.

### 0. The playable scene

A playable scene fills the viewport and places the characters, tools and decisions in the world.
Keep actionable objects and their consequences visible in the same space.

1. **A place on screen.** A staged scene seen through a chosen camera (cutaway diorama, street,
   lab bench, battlefield, star map, a body seen from inside) that fills the screen edge to edge.
2. **The scene reacts.** Show a visible response at the subject of the action. A character-led
   game uses expressive cast and anchored speech. The portfolio's separate `life` suite
   requires live cast, barks and a reciprocal NPC exchange.
3. **The player touches the scene.** Actions sit on things in the world (a customer, a valve, a
   lever, a map tile), not on a list of buttons.
4. **Big moments are staged.** Ceremonies (a dice check, a stamp slamming down, the camera
   pushing in, slow motion, a crowd reacting) with sound, timed to the result.
5. **The UI is part of the art.** Use in-world instruments, local cues, a small overlay or an
   edge HUD in the game's own graphic language. Leave the action and its consequences visible.
6. **A bold identity.** The chosen treatment guides framing, materials, UI and characters.
   Give important state changes a recognisable cue through colour, motion, shape or light.

`npx --no-install ga validate` measures 1, 3 and the word count (`world` suite: world ≥ 60% of the desktop screen,
≥ 60% of actions on world objects, median ≤ 80 words). Points 2, 4, 5 and 6 are judged by the
independent art review. **The reference is the bar for game-ness and finish, never the style to
copy.** Each game finds its own style from its setting.

For a character-led diorama, use the owner's reference for visible speakers, physical exchanges and
scene-sized ceremonies. Stage the cast, contact point and consequence in the same shot.
For an abstract game, the affected object or shape can be the painted focal subject in
`__GA_ART_STAGE__`. Give it stable bounds, a contact point and consecutive roots in the same
shot. Bind the witness to a real input that changes the object visibly. Dialogue-led games can show shifts through staging and responsive typesetting. In 2D, overlapping silhouettes and planted feet establish depth; in 2.5D or 3D,
use floor planes and ground contacts. Each medium needs quiet world motion and
an action that changes visibly from anticipation through contact to recovery.

During the greybox and slice, block the opening, a crowded decision, the signature action
and both endings before drawing finished assets. Check desktop, the shipped portrait size
and 320 × 568. Mark the visible cast,
the live object, the planted point and the screen area they sweep through during the action.
Reserve that area when placing speech, labels and HUD. Prove the longest string in each
locale and include declared landscape. Use the
style-specific staging recipes and browser witness.

Choose the project's style and dimension for the brief, then record them in the art bible
before choosing asset sources. When submitting to a catalogue, compare the look against its
explicitly registered games.
Generic painterly realism, glossy concept-art lighting and stock fantasy styling are
banned defaults. Use those treatments only with an explicit allocation and a reference
showing how the treatment serves the game at play scale.

Polish in short rounds against matched reference frames. Compare the same camera, action
and outcome after each change. Code-drawn scenes, open-licence assets and generated art
can all use the same review process (§3).

### 1. Reference board first (≥ 10 real sources)

For the greybox and slice board, research real work in the same genre and setting: shipped games,
broadcasts, art-director interviews, GDC talks, technical breakdowns, photos of the real place.
Write `design/references.md` by describing each source’s genre, mechanism and observable trait.
Keep reference titles and source URLs in private review notes when the public design would identify another game.
Record a local `design/refs/` frame path with its palette logic, lighting, silhouette rule, layout or density.
Open each source. Save the exact frames you will compare in `design/refs/` and name the
moment and, for video, the timestamp. Cover the opening, a busy decision, the biggest action
and an outcome. Pair the owner's frames with genre references that show the same kind of
moment and camera scale.
If a moment has no comparable frame, record the gap and find a closer match. Learn principles
from these sources and use original assets, characters and layouts.

### 2. The art bible (`design/art-bible.json`, with notes in `design/art.md`)

`ga art bible <dir>` checks the core fields in `design/art-bible.json` at step 4. Keep the longer
notes below in `design/art.md`, one line each:
- **Mood** and what the player should feel at first sight.
- **Style and dimension**: one controlled style from the manifest schema and one of
  `2d`, `2.5d` or `3d`. Specify how the material shapes the cast, terrain and HUD.
- **Camera** and framing: the world fills the screen (≥ 60% at desktop, edge to edge, no side
  panels). Specify ground, foreground and elevation, how actors sort against props, camera
  scale, and where portrait bubbles and the two thin HUD bands can fit.
- **Shapes**: the shape language and the silhouette rule (every unit kind readable in black).
- **Values**: a greyscale thumbnail plan with 2–4 value groups, one dominant, and the focal
  point in the opposite group; the eye goes to contrast.
- **Palette** with roles (ground, ink, accent, danger, money, highlight), each a 5-step ramp
  with hue-shifted shadows and lights (handbook §3); role colours unique; saturation budget
  spent at the focus; colours traced to references.
- **Materials and light**: the key light as a unit vector, the ambient (shadow) colour, light
  pools, rim light, ambient occlusion, and how day/night/event states change the light map
  (never a translucent veil).
- **Detail density**: high at focal points, calm elsewhere; no large empty or flat areas.
- **Motion**: quiet activity (breathing, work, patrol), where characters look during dialogue,
  which bodies answer an action, and how the biggest moments read from anticipation to settle.
- **Identity** (`## Identity`): one concept from the theme that sets the frame device, the
  background (with a colourway per game state), the UI skin and the character conceit, plus the
  two or three ceremony moments (handbook §13). Learn the reference's principles; never copy
  its concept, assets or layout.
- **Signature**: the one idea people remember.
- **Visual target** (`## Visual target`): link the chosen images, ceremony strip, and matched
  board frames. Name the actor, target, strongest contrast and protected screen area per
  aspect ratio. Give each important claim an observable check for the playable slice (§4).
- **Never**: a text column, cards or a button list as the main screen; emoji as art, plain rectangles or circles standing in for characters, one body
  template recoloured for everyone, flat fills without light, cheap glow, text baked into images,
  incoherent palettes, stock controls or imagery that obscures the action.

### 3. Choose the art line and the source of every visual element

Choose code, open, local or generated art by fit and record the reason in
`design/art-route.json`. Read art lines for
the chosen line. On the code route, pick a look code can reach from
the nine code-art recipes and check the screenshot against its
list. Within any route, code still draws what gains precision from geometry, shaders, pixel grids
or live simulation. Every generated asset follows the frozen style, camera and motion requirements.
Record the reason and the source of each layer in `design/art.md`. Declare
`"art": { "line": ... }` in `ga.json` according to the assets that ship. State-driven world
composition, UI, motion and effects live in the renderer on every line. Record shipped file
provenance in `game/assets/manifest.json` and run `npx --no-install ga assets check`.

Generate parametrically from the game's own data (the map, the queue, the level size) so
positions and scale always match the rules and one generator yields many variants.

Read `references/ai-3d-techniques.md`: what the best AI-made browser games do (visual target
first, hero assets as scripts, light first, visual QA, a designed shell, a performance budget).

### 4. Explore at Style Review, Then Develop the Approved Look

There is **no house style**: no default palette, font, material or stylisation. A default is how
three different textbooks came out as the same warm-paper card app.

1. **Find the world of the activity.** Where does this happen?
   Who works there, what do they hold, what goes wrong there? (Mechanics live in a workshop, a
   launch pad, a rollercoaster yard; a dynasty lives in a court, a frontier, a market.) The world
   decides the camera and the characters before any colour is chosen.
2. **Explore before approval.** For a catalogue assignment make three visible studies of the key moment and vary at least two of the following axes. Private projects can use the same exercise when a real style choice is unresolved. Keep exploratory studies local. The owner sees one key-art still beside live opening and contact frames:
   **stylisation** (surface or edge treatment, handbook §7), **palette family** (hue range and value key: night/neon,
   high-key pastel, earth, ink-and-one-colour, saturated pop), **camera** (side view, top-down,
   isometric cutaway, first-person instrument, map), **material conceit** (what everything is
   "made of": paper cut-outs, enamel signs, chalk, blueprint, clay, glass, woodcut, neon tube).
   Draw the concepts in Canvas, SVG or 3D, then export raster screenshots. A study can
   incorporate cleared assets or generated elements directed by the style and dimension
   allocation. Put the cast, actionable object,
   contact surface, intended light and HUD footprint in each frame. Keep the alternates in
   `qa/art/style-frames/` and generation prompts in `design/prompts/`.
3. **Score them** in `design/art.md` `## Style choice` for fit to the playable world and fit to the
   audience, how close the chosen line can get to the bar in §0, and distance
   from every other game already in this workspace (`ls games/*/ga.json`, read their `look`).
   Pick one and say why. Put its treatment into the playable preview. Keep the alternate frames in
   `qa/art/style-frames/`.
4. **Freeze the chosen target.** Save the selected full-screen play frame and its deliberately
   recomposed portrait counterpart in `design/targets/`. Add a short anticipation → impact →
   settle strip for the signature action and a distinct failure frame. Mark the actor and
   target anchors, where major forms overlap, the value hierarchy and HUD safe areas in
   `design/art.md`. Give each frame a matched board image and one visible check, such as
   “the actor, lever and moving gate are all visible through impact on phone.” Keep localized
   UI as a separate overlay in the target mockup. If the direction changes, keep the earlier
   target and explain the change in the art bible before comparing another round.
5. **Prove it in the engine.** Make one playable beat with the actual camera, actor or creature,
   prop, light, HUD and physical response, including a readable consequence when it goes wrong.
   Show the target, `npx --no-install ga art-shots <dir> --round 0 --all` and the closest board frame side by
   side. Check desktop, portrait and each release locale at play size. Rework camera, asset family,
   rig or light here if the screen misses the target. Use the proved slice to scale production.
6. Declare `look.dimension` and `look.style` in `ga.json` using the
   manifest schema. Keep one short phrase each for
   `stylisation`, `palette`, `camera` and `conceit`. A swatch array also works for
   `palette`. The catalogue check compares the registered entries for repeated style keys
   and close matches on the descriptive axes.
7. Ship an `anim.cases` replay for the live motion gate. Preview the screen at rest, after
   ordinary inputs and through the biggest ceremony. Check that reduced motion preserves a
   local visible cue and the same rules outcome. [Motion cases](animation.md)

### Code-art craft

Read the [canvas recipes and worked example](art-direction-code-art.md) before drawing.

- **Crisp, full frame**: canvas backing store = CSS box × `devicePixelRatio`. Use a uniform
  camera scale and reframe the active area in portrait. Fill the frame with world dressing
  outside that safe area. Check crispness on the 3× art capture and recover render cost through
  caching, LOD or effect buffers (§14).
- **Order of work**: frame → value plan → shapes → palette ramps → light and material → texture
  → set dressing → motion → UI skin. Check the greyscale and squint views before adding detail
  (§2).
- **Light every object**: form shadow, contact shadow, hue-shifted shadows, rim on characters,
  and a light map for dim states (§4).
- **Texture with seeded noise** at two or more scales, baked once, with low amplitude, and
  every repeated element jittered (§5, §10).
- **Characters from a constructed parts kit** (neck, hands, feet, ≥ 3 body types, props by
  intent), passing the silhouette test. Reuse a mature open-source set when the kit can't reach
  the reference (§8).
- **Eased, layered motion** following the 12 principles: anticipation, arcs, squash and settle,
  follow-through, idle life (§9). Effects in three phases (§11).
- **UI built from the world's materials**, with no empty panels and overlays kept off the
  focal point (§12).
- **One graphic identity** across frame, background, UI and characters; game states change the
  identity's colourways rather than overlaying it (§13).
- Use `integrations/skills/ga-art-review/references/rubric.md` to judge the playable proof at actual scale.
  Use the ceremony strip and matching gameplay clips to assess motion.

### Direction for a game with a selected style pack

For a game with `ga.json.style.pack`, the pack's playable sample and cited screenshots
supply the visual target for the first slice. Open and play the sample. Record the
camera, focal silhouette, ground contact, light and HUD placement you will carry into
the game's own scene. Freeze those decisions in the art bible before assembling the
slice. Use the pinned human-made art family, tokens and kit. Scope the world and its
actions to the user's domain and scene. Record any user-approved palette overrides and
their reference in the art bible. Style packs

Use the staged construction and polish steps above against this fixed target. Prepare the
opening, mid-play and result beside the sample and its closest cited reference. Use the
reference for visual criteria and the sample for the chosen style's implementation.


## What the best AI-made browser games do (and what we require)

Use the staged production sequence and make the scene and assets original.

1. **A visual target before the scene build.** Follow [art direction §4](#4-explore-at-style-review-then-develop-the-approved-look)
   for the three style studies, selected desktop and portrait targets, and signature action
   strip. Add turnarounds when the hero props need to read from several angles. Compare live
   frames with both the chosen target and the reference board during polish.
2. **Hero assets as reproducible scripts.** One to three hero assets built by script (model editor → GLB with named parts, or a code parts kit for 2D), verified in the game, optimised
   (using a GLB optimizer); everything else procedural or from one open family.
3. **Visual QA the agent cannot skip.** Desktop and phone screenshots at the art capture's DPR (2× and 3×), diagnostic
   captures (high-contrast pass, draw calls, overdraw), and a short recorded run watched for
   flicker, z-fighting and dead moments (`ga record` when available).
4. **Light first.** One low key light (golden hour, moon, a lamp), layered fog or haze, emissive
   accents, environment reflections (PMREM / RoomEnvironment), then bloom, colour grade,
   vignette and ambient occlusion (pmndrs/postprocessing, N8AO; both permissive licences). The
   strong references are defined by lighting and palette more than by geometry.
5. **Textures and a budget.** Tileable textures or a material atlas baked at build time (or
   vertex colour and triplanar textures without UVs). Keep native resolution for the main
   world and use smaller effect buffers, batched meshes, few shadow-casting lights and LOD
   to meet the performance budget.
6. **A designed shell.** Title screen typography, HUD and transitions are designed, because the
   first screen sets perceived quality.
7. **A separate polish pass** in the production plan, after content, with its own rounds.

Choose libraries by the job. Use a browser renderer and an offline model optimizer for asset staging.
For dense meshes, use a bounding-volume hierarchy for picking. For key art, a GPU path tracer can render a still
without loading into play. Keep the post-processing and physics dependencies local and retain their applicable notices.

Beware staged footage: a clip in a popular article was gameplay from a commercial game, not AI
work. Only use references you or the board actually opened.


## Art lines

Hosts differ: some can only write code, some can download, some can generate images or video.
The harness runs on all of them. All three lines face the same checks (the style frames, the polish
loop, the world gate, the independent art review). Choose code, an open family, or [generated art](generated-art.md)
according to how well it fits the requested interaction and art direction. Run
`npx --no-install ga assets lines` to see what this machine offers, add your host's own image or video tool
if it has one, pick a line in `design/art.md` with reasons, and declare it in `ga.json` as
`"art": { "line": "code" | "open" | "gen" }`. `ga assets check` then rejects assets from outside
the declared line.

| Line | Available when | Best at | Ceiling and its fix |
|---|---|---|---|
| **code** | always | procedural worlds, geometric or print stylisation, instruments and objects that change shape with state | reserve detail for one playable area and build distinctive, animatable actor silhouettes at play scale |
| **open** | verified assets are available locally or can be downloaded | coherent animated casts, modular 3D or 2D kits, textures, fonts and sound | fit one family to the camera and match palette, outline, pivots, key light and receiving surfaces before importing more |
| **gen** | the host has image or video generation, or a configured API key (`ga assets gen … --yes`) | original target images, key art, cast, landscapes and props in a precise style | derive assets from one hero anchor and plan the separate layers or poses needed for grounded interaction |

Lines combine: the line names the main source and allows the sources before it (gen allows open
and code; open allows code). Whatever the line, the world, UI, motion and effects stay in code so
they follow the game state.

Start with the allocated style and dimension. Choose the shipping line after placing the hero,
target prop and ground together at play scale. Gen serves that target. Specify the material,
edge treatment, values, proportions and camera before prompting. Generic painterly realism,
glossy concept-art lighting and stock fantasy styling require an explicit allocation. If a
tool cannot provide consistent poses, transparent layers or usable perspective, use an authored
part rig or a compatible open family. Keep one lighting and material design across sources.

### Code line

Follow `code-art-craft.md` in full: value plan, ramps, light every object, seeded texture, parts-kit
characters, eased motion, UI from the world's materials. Generate from the game's own data so one
generator yields many variants.

Paint the chosen target at final camera scale before expanding the procedural system. Start
with three depth planes, distinct lit and shadow faces, an inhabited focal cluster and one
interaction prop with working parts. Use a parts kit where actor silhouettes differ in
proportion and pose. At map scale, switch presentation to a site view or a brief camera
push for decisive beats so a worker, rider or resident can perform the action on screen.
Bake static shading and seeded texture. Spend the interactive render budget on the actor,
the object and their consequences.

#### Draw and animate the allocated style

Prototype one idle loop and one playable verb with the renderer. Each row can start with
authored geometry, sprites or shaders and use generated files only where the slice calls for them.

| Style | Draw it | Animate it |
|---|---|---|
| `ink-wash` | Cache seeded bristle strokes and sparse washes on paper. Use hard dark silhouettes at contact points and wet edges on distant layers. | Stretch fish shadows with the current. Let a cast draw a tapering arc followed by ripples and a spreading wash where the lure lands. |
| `low-poly` | Build broad faceted forms with flat normals, bevel only close props, and separate buildings by roof silhouette and value. | Run miniature traffic along ground curves and move water along the terrain. Push the camera toward the affected block when a levee breaks. |
| `paper-cut` | Stack cut silhouettes, reserve one light direction for offset shadows, and keep tabs or seams visible at joins. | Rock upright figures on planted bases, flip folded markers around their hinges, and unfold a route as its pieces move. |
| `pop-comic` | Use ink contours, high-contrast spot colours and halftone patches clipped to planes. Keep the deciding prop legible at the panel edge. | Show quiet gesture loops in the scene. At contact, hold a strong silhouette, then move a crop or a burst of action lines toward the consequence. |
| `pixel` | Draw at a fixed internal resolution with nearest-neighbour scaling, aligned pivots and short hand-authored sprite loops. | Offset idle cycles between actors. Key distinct anticipation, contact and recovery poses, with grid-aligned one-shot effects and sparse moving weather. |
| `neon-vector` | Render thin geometric paths, junctions and instrument grids. Reserve bright strokes for active components and signals. | Move pulses along the actual powered branches, update the scope trace, and show a short burst at the connection that completes the circuit. |
| `crt-vector` | Use sparse phosphor lines, a dark field and limited trace persistence. Keep scan effects behind readable silhouettes. | Let selected shapes travel on strong arcs and draw linked effects along the activated paths. A global scan overlay alone gives no action feedback. |
| `noir-ink` | Build with black masses, negative space and one accent for decisive objects. Use hatching for intermediate values. | Shift heads and hands against stable backgrounds. Cut on the look to a document turning, then land the accent on the evidence. |
| `voxel` | Assemble chunky colour-coded blocks with clear lit and shadow faces. Group repeated geometry by material. | Carry individual packets through pipes and along conveyors, with a visible local plume or block displacement at each process transition. |
| `blueprint` | Draw measured line weights and dimension marks over a restrained grid. Make loaded members readable by width and value as well as colour. | Update load paths as weights move, interpolate flex under load, and stage failure at the first joint that gives way. |
| `clay` | Use rounded meshes, rough diffuse shading, soft contact shadows and subtle mould or fingerprint variation. | Step character poses on twos, plant the feet, and use a volume-preserving squash and recoil at the hand or object contact. |
| `cel-shaded` | Use two or three discrete light bands, crisp silhouettes and restrained outlines. Read silhouettes before adding effects. | Show readable body arcs, short impact holds and a recovery pose. Let the camera follow the action while keeping the target and landing point in frame. |
| `bioluminescent` | Draw translucent membranes and dark water with small emission masks keyed to active cells. | Drift cells along currents and make emitted particles trace a defence or attack. Confine the brightest bloom to contact. |
| `motion-graphics` | Build modular geometric shapes with clear beat accents, active areas and hold states. | Change scale and alignment on the beat; animate timing feedback on the played object and settle back to a readable next beat. |
| `woodcut` | Cut lights out of dark shapes with directional marks. Use a short ink palette and keep the visible grain aligned to each surface. | Move rain and wind along the direction of the cuts. When tools make contact, shed chips along the stroke and show the cut deepening. |

Give quiet layers separate rhythms. Put input acknowledgement at the point of contact, finish
the response in the same view, and retain a still pose or shape cue under reduced motion.

### Open line

1. Start with the open asset families. Recheck the exact release you choose,
   including the licence and notices in the archive. Use terms that allow commercial distribution
   and adaptation. Follow attribution and any share-alike obligations for the asset and its
   adaptations. Pass on NC, ND and unknown licences.
2. Assemble one play-scale scene with the actual character, ground, interactable and HUD.
   Prefer a single family for each recurring group of actors and props. Keep silhouettes distinct
   and align frame pivots so each actor stays grounded through its animation cycle. Prove one
   idle and action cycle in the chosen camera. A lone background texture or emblem leaves
   the cast, world materials and choreography to the code line.
3. Use the Canvas art pass for sprite palette ramps, one outline width,
   directional key and ambient fill, and contact shadows. Use the art bible's colours and lighting
   in the 3D scene materials and light rig. When using a photo as an ornament, isolate its
   motif and translate its edges and values into the receiving material. Check the join at
   100% before committing to the source family.
4. List every shipped file in `game/assets/manifest.json`. The top-level `kind` describes the
   medium, such as `sprite` or `model`. Set `source.kind` to `pack` for an asset pack or `reuse`
   for reused open-source material. Set `source.url`, `source.author` and `source.license`.
   Record actual file pixels under `size` for PNGs and put intended display size in the asset
   plan. Add required attributions to the workspace root `THIRD_PARTY_NOTICES.md` and ship required upstream licence texts.

#### Import a downloaded file

The fetch helper in `harness/cli/lib/assets-fetch.mjs` is available to the CLI adapter. Its contract is
`fetchAsset(pkg, { url, license, author, out?, kind?, sourceUrl?, sourceKind? })`, where `pkg`
comes from `loadPackage(gameDir)`. It returns `{ file, entry }`. The intended CLI argument order
is `ga assets fetch <url> <game-dir> --license <id> --author <name>`.

Give it a direct file URL. For publishers that serve files from a CDN or with an opaque URL,
use `sourceUrl` for the publisher's asset page and `out` for a path relative to `game/assets/`.
When `kind` is omitted, it is inferred from the extension. Supply it for an unfamiliar extension
or to identify a transparent character PNG as a sprite. The helper checks the declared licence, downloads the
file and adds its manifest entry without replacing existing files. The caller checks the
publisher's rights and records the applicable credit. For archives, unpack outside the playable
package and import only the selected runtime files, recording the parent pack's provenance.
Run `node harness/cli/ga.mjs assets check <game-dir>` after imports.

#### Prepare runtime files from local sources

The local importer reads files under your control. A known open licence needs `--author` and the publisher's `--source-url`. For your own artwork, use
`--license own`. A source already listed under `game/assets/` keeps its existing provenance.
Record required credits and notices before importing a third-party asset.

```sh
node harness/cli/ga.mjs assets import yard ./source/signals.png --kind atlas --grid 2x2 --recipe ./source/signals.json --license own
node harness/cli/ga.mjs assets import yard ./source/lever.glb --recipe ./source/lever.json --license own
node harness/cli/ga.mjs assets import yard ./source/relay.wav --license own
```

| Source | Recipe and runtime output |
|---|---|
| Transparent PNG or WebP | Use `--kind atlas` with `--grid COLSxROWS` or a recipe's `grid` and optional row-major `names`. For a packed atlas use `frames` with `name`, `rect: [x, y, width, height]` and optional `pivot: [x, y]` per frame. Without an atlas, one source produces one sprite. |
| GLB with embedded resources | Choose `codec: "meshopt"` (default) or `"draco"` and `maxTexture` (default 1024). The GLB goes through the model optimizer deduplication, texture resize and compression. It ships with a parts report including node parent indices and local and world pivots. Configure the matching decoder in the game loader. |
| WAV, Ogg, MP3, FLAC, M4A or AAC | `ffmpeg` trims silence at the ends, preserves pauses inside the cue and writes 48 kHz PCM WAV. Recipe keys `lufs`, `truePeak` and `silenceDb` default to −18 LUFS, −2 dBTP and −50 dB. Brief cues without measurable integrated loudness use true-peak normalization. The manifest records the measured result, including audio limited by the peak ceiling. |

Transcribe the art-kit recipe from the approved art bible into
`design/art-import.json` and use the recipe's `swatches` to match source colours to material
ramps. An explicit `art` object in a recipe takes precedence. With neither configuration, the
import preserves source colours. The default frame pivot is bottom centre in source-cell
pixels. Set a shared `pivot` in the recipe or a per-frame pivot in packed atlases. The manifest
reports the pivot in output pixels after cropping and transparent padding. Divide it by
the output dimensions for a `phaser` origin.

`game/assets/manifest.json` links each runtime file to an `imports` record with the original
file's SHA-256, provenance and recipe. Source files outside the game stay there. The
aggregate `qa/asset-import/index.html` shows frames and pivots, model wireframes and parts
reports, and playable audio. An identical import reuses the checked files. Run the existing
assets check and try the files in the target camera at play scale.

For a host-generated hero image, declare the `gen` art line and import it with
`--from-gen --anchor`. Include the actual `--provider`, full effective `--prompt`,
`--license`, `--terms-url` and a generation timestamp with time zone in `--at`. Import each derivative with
`--from-gen --derived-from <hero path relative to game/assets>` and its own generation
provenance. The hero must be the package's sole generated anchor. The import reads files
already created by the host and works without generator credentials.

Raster imports use the same the automated verification browser as the gates. Model imports use
`@gltf-transform/core`, `@gltf-transform/extensions`, `@gltf-transform/functions`,
`meshoptimizer`, `draco3dgltf` and `sharp`. They can be installed in a separate local dependency
directory pointed to by `GA_ASSET_TOOLS`. Audio needs `ffmpeg` on `PATH` or
`GA_ASSET_FFMPEG` set to its executable.

### Gen line

1. **Make one hero anchor.** Start from the frozen visual target and generate the protagonist
   or key-art frame. Specify camera elevation, proportions, shape language, material ramps,
   key direction, ambient colour and output dimensions. Ask for transparent output for cutouts.
   Place the candidate in the scene at gameplay zoom, iterate on its weak points, then freeze the
   selected file with `anchor: true`.
2. **Derive the set from the frozen image.** Attach it to image-to-image requests and specify
   only what changes per output. With a text-only generator, reuse the full frozen anchor prompt
   and append the requested change. Generate related props or poses together as a kit sheet with
   clean gutters and consistent pivots. Slice and preview at play size. Give each design a cell
   of at least 128 × 128 pixels before downsampling. Author one facing and mirror at runtime where costume,
   equipment and lighting permit. Keep the still plate, near occluders, actor, moving prop and
   state-dependent light separate. Request or author planted idle, action and reaction poses
   with matching contacts. Composite them before generating more backgrounds.
3. **Stage generated video against game events.** Use the anchor as the visual reference and
   describe the first pose, motion beat and final pose. Keep clips short, locally bundled and
   compressed. Give each clip a still fallback and let the runtime drive timing, HUD, outcome and
   player input. Extract a loop into frames if it must respond to a character state, and verify
   the seam and frame timing. The rules and headless runner stay independent of media playback.
4. **Ship the chosen files.** Export into staging first, check alpha, frame pivots, consistency
   and play-scale legibility, then copy only approved outputs into `game/assets/`. Use only
   original designs and cleared inputs. Keep real people, trademarks and identifiable commercial
   game designs out of the prompts. The browser should load all approved files from the package.

#### Use the current host

| Host | Workflow |
|---|---|
| Session with a built-in image tool | In a session that exposes `image_gen`, ask it to generate the anchor using the built-in tool. Attach the saved anchor for image edits and derivatives. Copy the selected result from the path reported by the tool (the image CLI’s tool instructions use `$CODEX_HOME/generated_images/` by default) to the game workspace. [Built-in image tool instructions](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/imagegen/SKILL.md) |
| Session with image and video tools | Use the session’s image tool for the anchor and image-to-image variants. If media tools are deferred, look them up by capability and follow their returned schemas. Give the video tool the anchor or an anchor-derived start pose and the motion brief. Check the tool's credit prompt, then save the returned files to the authorized workspace; download through the host if it returns an artifact link. [Media tool reference](https://cloud.tencent.com.cn/document/product/1831/137062), [Tool availability notes](https://www.workbuddy.ai/docs/cli/release-notes/v2.152.0) |
| Session without a media tool | Use the open or code line. When the project calls for gen, use an already configured media connector, or generate in an authorized media host and hand off the selected files with their actual provider, prompts, terms and anchor path. The builder can assemble, animate and verify those files locally. [Connector setup](https://code.claude.com/docs/en/mcp) |
| Providers | `ga assets providers` lists every generation provider, the media it makes (image, mesh, audio, video), its key variable and its `--param` settings. Each provider is one file in `harness/cli/lib/providers/`; a folder in `GA_PROVIDER_PATH` adds more without changing the harness. Every provider shares the same rules: the person's own key, `--yes` for paid calls, one generated hero per set, and provenance in the asset manifest. |
| API fallback | The CLI image provider `openai` uses `OPENAI_API_KEY` and requires `--yes` for paid calls. Generate the anchor with `node harness/cli/ga.mjs assets gen <game-dir> --out hero.png --kind sprite --prompt "<anchor prompt>" --yes`. Pass `--derived-from hero.png` for each derivative. This adapter prepends the anchor's recorded prompt to the derivative request. |
| Mesh API fallback | The CLI mesh provider `meshy` uses `MESHY_API_KEY`, writes one textured GLB and requires `--yes` for paid calls. Turn the approved hero or a prop image into a model with `node harness/cli/ga.mjs assets gen <game-dir> --provider meshy --image hero.png --out models/hero.glb --yes`, or describe it with `--prompt` instead of `--image`. A model made from a generated image keeps that image's hero link; with `--image`, `--prompt` guides only the texture. In a set that already has a generated hero, a text model needs `--derived-from <hero>`, and the hero image guides its texture, because Meshy prompts stop at 800 characters. A model made from a listed image records that image's licence under `source.input`. The default is 30,000 faces; set `--param polycount=<faces>` to the brief's budget and `--param model=<id>` to choose a [Meshy model](https://docs.meshy.ai/en/api/v2/models). |

Use `codex -i path/to/hero.png` or `codex exec -i path/to/hero.png "…"` to attach an image.
Check what your session exposes before committing to a video deliverable. [Command reference](https://developers.openai.com/codex/cli/reference/).

#### Generated manifest entries

Append to the existing version 1 manifest. Paths, including `derivedFrom`, are relative to
`game/assets/`. Every generated file has `source.kind: "generated"` and the actual provider,
the full effective prompt, and the applicable terms under `source.license`. Include a terms URL
and generation date in the provenance. Record the real file dimensions for PNGs. Use one
`anchor: true` entry and point each generated derivative directly at that file, even if a kit
sheet or video was an intermediate. Record intermediates in the production notes when they
stay outside the shipped package. Apply the terms covering
your provider, plan and account. [Example provider terms](https://openai.com/policies/terms-of-use/).

```json
{
  "version": 1,
  "assets": [
    {
      "path": "cast/courier.png",
      "kind": "sprite",
      "size": { "w": 256, "h": 256 },
      "anchor": true,
      "source": {
        "kind": "generated",
        "provider": "<provider that generated this file>",
        "prompt": "Original courier, three-quarter view, canvas jacket, blue-grey ramp, amber key from upper left, transparent background.",
        "license": "<terms that apply to this file>",
        "termsUrl": "https://example.org/actual-provider-terms",
        "at": "2026-11-30T12:00:00Z"
      }
    },
    {
      "path": "cast/courier-lift.png",
      "kind": "sprite",
      "size": { "w": 256, "h": 256 },
      "derivedFrom": "cast/courier.png",
      "source": {
        "kind": "generated",
        "provider": "<provider that generated this file>",
        "prompt": "Match the attached courier anchor's camera, canvas jacket and light. Change only the pose to a two-handed parcel lift, feet on the original baseline. Transparent background.",
        "license": "<terms that apply to this file>",
        "termsUrl": "https://example.org/actual-provider-terms",
        "at": "2026-11-30T12:05:00Z"
      }
    }
  ]
}
```

A shipped clip uses `kind: "video"`. Its generated fallback still gets its own
`kind: "background"` or `"sprite"` entry with the same anchor. Run
`node harness/cli/ga.mjs assets check <game-dir>` and inspect the files in the running scene. Check the
actual anchor target and look consistency in the art review.


## Nine code-reachable looks

Code reliably reaches the rendering rules of a beautiful scene: palette, light, fog, composition and
UI area. Figurative characters and intricate buildings often need assets modelled in an external 3D editor. Choose or combine these
optional starting points according to the activity and medium. Numbers marked *start* are starting thresholds
not yet calibrated on healthy samples; calibrate both sides (the best reference must not trip,
a known-bad frame must) before turning one into a gate.

Choose one observable trait from each work you study. In published design notes, describe
the genre and rendering mechanism. Keep the title, version and exact frame in local review notes. Design the new game's silhouettes, camera, interface and level layouts
around its own activity.

### Rendering recipes

#### 1. Warm-fog low poly

≤7 main colours in ≤2 hue families; no pure white or black (*start* L* 3–97); fog colour = sky at the horizon (*start* ΔE < 8); two-colour vertical gradient background; hemisphere + **tinted** ambient + one shadowing sun; flat shading with visible facet contrast; constant small motion.

Reference: The Aviator’s tinted low-poly lighting.

#### 2. Atmospheric landscape

Warm sun ~1.0–1.5, blue sky fill ~0.2, warm bounce ~0.3 opposite the sun; albedo ~0.2; exponential fog warmer toward the sun; far hills brighter, bluer, less saturated; horizon at or below the upper third with a leading line; UI < 3% (*start*).

Reference: Slow Roads’ atmospheric depth.

#### 3. One palette texture

Every colour from one small palette texture or ≤5 colour masks; change mood by swapping palettes, not relighting; grey-scale shows three value bands (*start* ≥10% each); one sun, lifted shadows, light fog.

Reference: Dorfromantik’s unified palette.

#### 4. Low-res pixelated 3D

Render to a low-res target (e.g. 320×180), nearest-neighbour upscale, no anti-aliasing; optional colour quantisation; soft outlines; integer pixel size, no half-pixel blur.

Reference: A Short Hike’s low-resolution scene rendering.

#### 5. 1-bit dither + outline

Exactly two colours (ink + paper allowed); continuous outlines on every subject; dither only on gradients; dither pattern stable while the camera moves.

Reference: Return of the Obra Dinn’s stable two-colour dithering.

#### 6. Line art and flat fill

Thin, tunable outlines (not always black); soft flat fills with almost no shading; sparse detail with deliberate landmarks; low value variance inside each fill.

Reference: Sable’s thin outlines and flat shading.

#### 7. Floating miniature world

Orthographic or isometric camera; a small world in negative space, no horizon; muted background, saturated subject; soft AO and contact shadows; dense small variation in a small area; graphic, wordless UI.

Reference: Townscaper’s miniature world framed against open space.

#### 8. Abstract diagram

Pure 2D vector, no lighting or texture; 0°/45°/90° lines; one plain background; each line colour maps to one icon shape.

Reference: Mini Metro’s route geometry and icon shapes.

#### 9. Dark field, point lights

Near-black areas can isolate a focal action; a few coloured point lights frame the composition; emissive accents ignore light and fog; brightest area at the player or the goal (*start* 10–35% lit).

Reference: Underrun’s isolated pools of point light.

### Example fits by genre
- Management: 7; alternates 3, 8. Investigation or courtroom: 5; alternates 9, 6.
- Cards: 8; alternates 6, 3. Building: 7; alternate 3. Action: 1; alternates 4, 9.
- Exploration: 2; alternates 6, 1.

### Traits to try where they fit
1. Colour has one source (palette texture, colour masks or a fixed table); no object brings its own random colour.
2. Value first, hue second: check the palette in grey-scale.
3. Fog and sky are the same colour, so the world never shows its edge.
4. Simple light, but tinted: warm sun, cool fill, warm bounce; ambient is never neutral grey.
5. Few object kinds, many instances, one focal point.
6. Subtraction: remove systems and detail until the read is clear.
7. Composition before props: low horizon plus a leading line, or a small world in negative space.
8. UI almost absent or drawn as part of the scene.
9. Everything moves a little: grass, leaves, water, cloth.

### Common failures in agent-made web games
1. UI or foreground panels cover faces, tools or results.
2. Unresolved values and palette: generic silhouettes, no focal point.
3. One hue everywhere, or all values crowded into the mid-tones.
4. Engine defaults: saturated blue sky, saturated green grass, pure white highlights, neutral ambient, fog that does not match the sky.
5. Rewarding "fully procedural" by itself; procedural is a means, the rules above make it beautiful.
6. Trying to draw cute figurative characters and houses in code; choose a recipe that hides form.
7. Too few, too sparse props, or decoration everywhere.


## Open asset families

The licence column quotes each source and gives
the identifier to record in `game/assets/manifest.json`. Use the listed release as a starting point
and verify the exact files you download against its licence and bundled notices.

| Family and author | Licence as published | Use in the game and style fit | Publisher or author page |
|---|---|---|---|
| Pixel Adventure 1, the credited sprite author | “CC0” · `CC0` | Animated 2D protagonists, pickups and terrain tiles in one bright, chunky pixel family. Strong fit for a full-screen sidescroller or arcade traversal game. | [Pixel Adventure 1](https://pixelfrog-assets.itch.io/pixel-adventure-1) |
| Pixel Adventure 2, the credited sprite author | “CC0” · `CC0` | Animated enemies in the same pixel scale as Pack 1. Choose actors whose movement and silhouettes make their behaviour readable across a room. | [Pixel Adventure 2](https://pixelfrog-assets.itch.io/pixel-adventure-2) |
| Kings and Pigs, the credited sprite author | “CC0” · `CC0` | A separate castle family with animated actors, decorations, interactables and tiles. Use its stone-and-wood vocabulary for a compact fortress with readable doors, platforms and hazards. | [Kings and Pigs](https://pixelfrog-assets.itch.io/kings-and-pigs) |
| Ultimate Animated Character Pack, the alternate character collection | “CC0” · `CC0` | Low-poly animated cast for an elevated third-person camera, a diorama RPG or a tactics scene. Convert the rigged interchange or native scene files to runtime GLB and inspect each chosen clip and its foot placement. | [Ultimate Animated Character Pack](https://quaternius.com/packs/ultimatedanimatedcharacter.html) |
| Ultimate Modular Ruins Pack, the alternate character collection | “CC0” · `CC0` | Low-poly dungeon modules, props and one animated character for a coherent kit. Compose original room layouts from repeated arches, masonry and ground modules. | [Ultimate Modular Ruins Pack](https://quaternius.com/packs/ultimatemodularruins.html) |
| Animated Cute Fish Pack, the alternate character collection | “CC0” · `CC0` | Animated low-poly fish with rods and lures for a stylized fishing world. Select silhouettes and movement patterns that read under the water at the actual camera angle. | [Animated Cute Fish Pack](https://quaternius.com/packs/cutefish.html) |
| Fantasy Props MegaKit, the alternate character collection | “CC0 License” · `CC0` for the base release | Low-poly tools, stalls, furniture and containers with shared textures. Build a coherent market or workshop and rig the props players can open, move or break. | [Fantasy Props MegaKit](https://quaternius.com/packs/fantasypropsmegakit.html) |
| Universal Animation Library, the alternate character collection | “CC0 License” · `CC0` for the base release | Humanoid motion library for a compatible or retargeted low-poly rig. Set character scale, check the first and last frame of loops and confirm root motion against the game's movement rules. | [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) |
| Wood Planks Dirt and Rocky Terrain 02, an open texture and model collection | “CC0 License” on both pages · `CC0` | PBR wood and rocky ground with albedo, normal and roughness maps. Fit a grounded dock, workshop or outdoor map. Use smaller derivatives sized for the camera's texel density. | [Wood Planks Dirt](https://polyhaven.com/a/wood_planks_dirt), [Rocky Terrain 02](https://polyhaven.com/a/rocky_terrain_02) |
| Cloud Layers, Greg Zaal / an open texture and model collection | “CC0 License” · `CC0` | Open-air HDRI for a sunlit waterside, farm or driving scene. Use a small environment map for ambient reflections and align the direct key to the sky. | [Cloud Layers](https://polyhaven.com/a/cloud_layers) |
| an icon catalogue, credit each icon's author | “CC BY 3.0” · `CC-BY-3.0` | Monochrome SVG silhouettes for in-world tools, etched gauges and compact HUDs. Choose symbols from one visual family and place them inside the game's own frames and materials. | [an icon catalogue licence and author guide](https://game-icons.net/about.html), [example by Delapouite](https://game-icons.net/1x1/delapouite/fishing-pole.html) |
| Atkinson Hyperlegible, Braille Institute | `OFL-1.1` | Distinct numerals and letterforms for captions, dials and small controls in a contemporary, readable sans. Use the distributed web fonts and keep the bundled OFL notice. | [Project and web fonts](https://github.com/googlefonts/atkinson-hyperlegible/blob/main/README.md), [OFL.txt](https://raw.githubusercontent.com/googlefonts/atkinson-hyperlegible/main/OFL.txt) |
| 512 Sound Effects (8-bit style), the credited audio author | “CC0” · `CC0` for this submission | Related retro attacks, pickups and effects for pixel arcade or tactics. Pick a small tonal family so cues for hits, alerts and rewards stay distinct. | [Author's 512-sound release](https://opengameart.org/content/512-sound-effects-8-bit-style) |
| 1000 Retro Sound Effects, the credited audio author | “CC BY 4.0” · `CC-BY-4.0` | Expanded retro cues for a larger action game. Credit this release under its own terms when using files from it. | [Author's 1,000-sound release](https://subspaceaudio.itch.io/1000-retro-sound-effects) |
| Footsteps, GboxMikeFozzy | “CC0” · `CC0` | Six recorded footfalls for grounded interiors, tunnels or close-camera exploration. Alternate variants at each foot plant. | [Author's Footsteps release](https://opengameart.org/content/footsteps-0) |
| Short Loops Background Music Pack, hernandack | “CC0” · `CC0` | Short Ogg loops for electronic, gentle fantasy or swing cues. Pair one palette of instruments with quiet play and the next escalation, and audition the loop seam in the browser. | [Author's Short Loops release](https://opengameart.org/content/short-loops-background-music-pack) |
| 8-bit Music Pack (Loopable), CodeManu | “CC-BY 3.0” · `CC-BY-3.0` | Loopable NES-style music for a bold pixel or arcade game. Choose matching tracks for exploration and the big payoff without masking short interaction sounds. | [Author's 8-bit Music Pack](https://opengameart.org/content/8-bit-music-pack-loopable) |

Use one base family for the playable cast and world wherever it covers both. Assemble a style frame
at gameplay zoom before importing the rest of the set. Every role should have a recognizable
silhouette at that size, including against the busiest background. Frame the tiles and props around
what players can touch and use the HUD's materials on the world objects it refers to. Treat an asset
pack's preview scenes as a catalogue and build your own level composition.

For CC-BY files, put the asset title, original author, source, licence link and your changes in
the workspace root `THIRD_PARTY_NOTICES.md`. Keep the original notices supplied with OFL and other
redistributed packages.
A download host's site terms, paid tier or collection tags can differ from the licence on the
particular file. [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).


## 2D 油画感、速写与照片拼贴

《末班校样》把最后一张燕纹印在旧印房的校样台上。左半在台上，两张候选纸片都画着右翅，只有一张能在切口处接上。点纸片，把它放到接缝边，觉得对准了就压手柄。压对时两段燕纹连成一笔，错位时纸上会留下断开的两段墨迹。先拼后印，试错留在纸面上。

用同场景样例并排试三种画法。开局选片、就位检查、压印出样共用一套机位、输入对象和结算。这里的对缝规则只属于样例。做真实工艺题材时，应另查它的规则来源。

| 画法 | 玩家跟着什么做决定 | 动作和结果怎么画 | 适用的场景 |
| --- | --- | --- | --- |
| 油画感 | 顺着深墨刷痕读切口。台面边缘松，线索边缘硬。 | 纸片进槽时笔触由薄至实，压下后墨迹闭合或断开。 | 少量高价值物件，玩家靠光、厚薄和笔触去读现场。 |
| 速写 | 对照两侧线头的方向和高低。重线找轮廓，浅排线只交代背光面。 | 线稿从接缝向外逐段显出，最后定在同一轮廓。 | 检查、标注、比对手势或结构。 |
| 照片拼贴 | 先认纸面、织物底片和台面之间的切边，再认纸上的燕纹。 | 底片与桌面有薄的接触影，纸片抬起时影子分开，落定时收拢。 | 物件像可拿取的现场材料，内容可在固定槽位内换图。 |

### 机位、槽位和交互

1. 先画透视和遮挡关系，标好接触点。样例固定在俯看的同一张工作台。左半固定在 `x=337` 的缝边，墨线终点 `y=282`。两个右半的起点分别是 `y=282` 和 `y=307`。查看态允许换片，压印后保留一份结果，重试归零。把动作扫过的区域留给纸片与手柄。
2. 将视觉与点选写在同一组物件坐标上。样例的 `TARGETS` 同时供绘画轮廓、焦点环和原生按钮的裁切多边形使用。照片裁切依据目标框和源图长宽比。图片的 alpha、纹理强度、尺寸和就位过程均在绘制端处理。点选始终落在台前固定的两张样纸和手柄上。输入、焦点和场景跟同一投影变换。
3. 把关键辨认区留在板内的浅纸上。两种纹样用位置和接合形状区分。结果用连线或断线加勾叉，焦点用深浅双线。小屏先查眼睛要追的接缝和指尖要按的剪影。样例用 44 CSS px 做点选框的工程目标，静态色对按 4.5:1 审文字与燕纹用色、3:1 审深浅焦点线。最终应量最差相邻像素，并手测每个重要区域。参考 [网页无障碍指南 2.2，2024-12-12 建议标准，文档许可证 2023](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) · [许可证](https://www.w3.org/copyright/document-license-2023/)。
4. 视差按层做。台面、台垫、样纸和手柄固定；后部便笺跟随鼠标位移的 0.35 倍，近笔跟随 1 倍，基准幅度限制在横 6、竖 4 世界单位。静帧、触摸和减少动态效果模式用固定机位。未来若要给可点击物件加视差，物件、焦点和命中剪影必须同帧共用一个变换。

### 材料做法

#### 油画感

先把灯下纸面和暗桌面分成明度组。木台暖棕、台垫灰绿，墨色压回深绿，最亮的一小块留给纸。把宽、中、窄三档干刷痕烘成 192×108 的可重复笔刷图，在木台、台垫和墨纹的形状内裁切。密度和刷向随材质走，暗部仍能认出体块。纸面减少纹理，墨迹整体轮廓用硬边，刷痕始终在该轮廓内。镜头摇动时，纹理应贴住对应物面。

#### 速写

先画两端的线头和手柄剪影，再加受力面和短排线。样例把台垫与机座压到约 2 个世界单位的外轮廓，内标线约 1–1.5，家具远线低于 1，浅复线偏移不足 1。线重和错位在物体坐标中固定，线稿入位时只改变显出的范围。细线在大屏有细节，小屏上用厚的燕纹线体和稳定的接合高度承载规则。

#### 照片拼贴

照片先裁出相机不动时看到的实体面。槽位在 `PHOTO_SLOTS` 定义。木桌槽用暖棕 `#704c3d` 作基调，台垫和样纸露边共用灰青 `#506f6c` 槽。照片读入时缩至长边最多 512 px，按源图亮度相对均值做有幅度限制的偏移，再映入目标底色。这样保留木纹、布纹，同时控制一张偏黄、一张偏蓝的照片并排出现带来的色温跳变。原图相机白平衡未给实测值，配色用输出 sRGB 记录。

木桌铺底，台垫沿不规则多边形剪出，纸片下的照片衬边露一圈，靠短接触影与浅色硬边分层。纸面和墨纹单独画在上方，连最亮的替换照片也进不了纸芯。换图只替换该槽的像素，需要保留上一个好素材直到新图解码成功。若生产素材带透明边，先按项目的纸面或布面底色处理半透明像素，检查反白边和缩放后的漏边。

素材表应保存槽名、作者、版本或内容哈希、许可、原始网址、裁切窗口、色温目标和允许露出的边。离线发布按项目条件另做资产计划。样例的三份外部照片可按需加载，也可手选本地素材，具体出处见样例素材表。

### 对照与验收

- 每种画法先采一组开屏、检查、结果。开屏用 1280×800、390×844 的中英四张，额外测 320×568 点选与提示位置。检查态用同一张上接点纸样，对照正常画面和只加一块压住接缝的纸签。固定视口、材质、缩放、相机、时相和语言。拼贴另留同一状态换木纹前后，实际重走原按钮中心及边缘的点击路径。
- A13 的实现用宽 640 的整帧统计，每张和画板最小色彩丰富度的 0.75 倍比。彩色像素份额一同输出。A14 是全帧亮度 Sobel 边缘密度的诊断，比较 0.75 倍画板最低密度。当前包级画板位置为 `design/refs` 第一层 PNG/JPEG，代码见 artchecks.mjs。现有画板和门槛原样保留。
- 对同一对待测帧做两轮比较。匹配板用无故障、同媒介、接近同构图、相似色阶和照明的独立参考。错配板用另一个媒介的可比定帧，记录错配因素及板的色彩范围。低彩速写可能在暖油画板上被压低，纹理密的拼贴可能让遮盖对照的边缘统计看起来正常。这两项是待验证假设。样例给出复跑命令和记录栏。
- 先让评审在无文字提示的画面上指出哪里接合、哪里能按、是否已压印。再给同一位评审看匹配参考和遮盖帧，记录他们第一次判断、受阻处和需要重画的边。换素材后重复。只有能看清和能操作的实机证据才能支持视觉批准。

### 运行代价

样例把桌面、台垫、固定纸片和工具底座烘到一个背景缓存。选片和压印期间逐帧画可动物件，检查态每 125 ms 更新手柄亮边。照片改色只在加载时做。设备像素比最高取 1.5。按两张 RGBA 画布的像素尺寸推算，1280×800 约 17.58 MiB，390×844 约 5.65 MiB，两份 512² RGBA 照片缓存上限再加 2 MiB。这些是原始像素开销估算，解码峰值、浏览器副本、CPU/GPU 帧时和降低动态效果的实机结果为待验证 (browser)。

先在低端手机记首次可点、换图解码耗时、动画期间 p95 帧间隔、后台停止重绘和热重载内存。避免为每片纸开全屏透明缓存。必要时先减台面纹理像素和闲置时相更新，再复查长短语言的手柄、线头和焦点。


## 像素分代、低清 3D 与磷光 CRT

示例源码里的「窑口接火」是一座傍晚的山坡窑场。披斗篷的看火人先拨开双叉风口，再升起横闸，最后把火种引进陶盏。提前碰闸或陶盏会看到该处的拦阻标记，脚点和进度保持原位。陶盏接住火时，盏口会留着一束火。切换画法、语言和对照开关时保留进度，便于拿同一步比较轮廓与像素尺度。

从仓库根目录启动本地静态服务，例如 `python3 -m http.server 4173 --bind 127.0.0.1`，再访问 `http://127.0.0.1:4173/integrations/skills/ga-art-direction/examples/retro-pixels/`。直接点场上装置，也可以用下方触控按钮或 `1`、`2`、`3`。`?lang=en` 打开英文，`?mode=8-bit`、`16-bit`、`hi-bit`、`low-3d`、`crt` 选择画法，`?blur=1` 打开拉伸对照。低清 3D 使用 WebGL 2，其余画法使用 Canvas 2D。3D 不可用时保留当前进度，继续用像素画法。

### 五种画法

世界以 160×90 为共同坐标系，原点在左上。地面接触线 `y=70` 是两只鞋底的边界。出生、风口后、闸门后、陶盏后四个脚点依次是 `(24,70)`、`(42,70)`、`(76,70)`、`(115,70)`。每个姿态用同一脚点放置；斗篷垂褶与低头反馈都发生在它上方。装置分别用**双叉中缝、两柱间可抬的横杆、宽口窄脚的陶盏**辨形。它们的命中区中心横坐标依次为 `55`、`91`、`129`，半宽 `10`、`11`、`11`，纵向为 `45,72)`。场景规则和画法共用这组坐标。

| 模式 | 源像素、脚点 | 轮廓与色阶 | 取样位置 |
| --- | --- | --- | --- |
| 8-bit | 160×90。`(24,70) → (42,70) → (76,70) → (115,70)` | 用整格色块搭双叉、横杆和盏口，留住开口的负形。砖、布和山共享 12 色；暗线 `#241f2a`、地台 `#513c4b`、陶面 `#aa624d`、灯点 `#f5daa0`。 | 以窑砖的两格交替花纹和右下陶砖边缘判断粗格是否需要保留。 |
| 16-bit | 320×180。`(48,140) → (84,140) → (152,140) → (230,140)` | 保留外轮廓，用 1 源像素增加袖线和砖缝。地台、砖缝 `#956272`、烧釉 `#e2a76c` 形成独立层次。开场出现 15 色。 | 看 1 源像素袖线和右下陶砖边缘是否清楚。 |
| Hi-bit | 640×360。`(96,280) → (168,280) → (304,280) → (460,280)` | 仍用大色块构图。新增 1 源像素釉线、尘点和半世界格砖缝。用 `#5f394c`、`#7f9b86`、`#eab38a`、`#fbe5b4` 划分薄暗边、布面和反光。开场出现 19 色。 | 对比袖线、釉线与 16-bit 的阅读距离。竖屏整数倍率可能把整幅画限制在阵地中部。 |
| 低清 3D | 320×180。目标投影脚点同 16-bit。 | 正交相机看见箱形物件的顶面。把台阶、风口、闸门和盏唇做成网格立体件。各面指定暗、中、亮，如 `#241f2a`、`#aa624d`、`#e2a76c`。材质颜色为作者设定，输出颜色数和读回值待 GPU 取样。 | 记录首次有效 GPU 帧、砖边和三个触地投影点。检查因侧面遮挡而损失的开口。 |
| 磷光 CRT | 320×180。脚点同 16-bit。 | 深磷绿 `#081d1c`、暗迹 `#285644`、中迹 `#73aa69`、亮迹 `#d8f6a2` 和暖色阻挡 `#ffc581`。背景从源像素 `y=2` 开始每四行画一行栅线，再画装置轮廓、脚点和反馈。动作火花每 80 ms 沿斜线上移两世界格，共 240 ms，最多显示本点和两段衰减迹线。 | 在静态天空逐行取样。观察短余辉退去后，接火结果和装置轮廓能否留住。 |

### DPI、缩放与输入

1. 先确定离屏像素与整格脚点。在 8-bit、16-bit、Hi-bit、CRT，用 `density = 1, 2, 4, 2` 将共同坐标变成源像素。Hi-bit 的细节可以占四分之一世界格，源坐标仍为整数。有滚动时先量化相机偏移，再用同一个偏移画地面、角色、装置、选中标记并反解点击。示例相机固定。
2. 3D 用同样的 160×90 正交投影视野。把共用脚点换成 NDC，以正交相机反投影，并沿视线与 `y=0` 地面相交。地上的模型点通过同一相机投影回屏。固定机位中装置用手写投影矩形，样本里的色面分界来自几何。如果改成跟拍相机，把交互对象眼位拾取改成反投影后的射线，按最近的可交互表面命中，并验证遮挡。固定离屏靶 320×180，渲染像素比为 1，关 MSAA、开深度，纹理最小和最大过滤均为 nearest，无 mipmap。先把线性色彩画进靶，经载有靶纹理的全屏平面转换到 sRGB，同一绘制回调把结果送上可见 Canvas。
3. 读舞台的 CSS 矩形和 DPR，将四边向内对齐到整数设备像素。取 `k = floor(min(可用设备宽 / 源宽, 可用设备高 / 源高))`。`k ≥ 1` 时用 `源宽 × k`、`源高 × k` 作可见 Canvas 的 backing，居中放置，CSS 宽高各除以 DPR。设置 `imageSmoothingEnabled = false`，一次整格绘制。浏览器测得的 CSS 矩形用于实测，布局模型的整数值用于诊断。缩放、DPR 或舞台尺寸变化后重算。
4. 当最大完整倍率小于 1，示例按可用宽高比用 nearest 缩小并保留原生命中坐标。缩小可能丢失单格细节。正式游戏遇到这种情况，可以为小屏提供较低内部分辨率的完整资产，或按机位裁掉无操作的边区。保留一行完整对照，供检查触地、阴影和按键区。
5. 指针使用可见 Canvas 自己的 `getBoundingClientRect()`。令 `u = (clientX − left) / width`、`v = (clientY − top) / height`，越界拒收。共同坐标为 `160u, 90v`，源像素地址为 `floor(u × 源宽), floor(v × 源高)`。坏样本与健康样本共用 CSS 矩形，切换 backing 对这组映射没有影响。窄屏使用画面下的 44 CSS px 高按钮作等价操作。
6. 监听 `prefers-reduced-motion`，切换时立即静止或恢复循环。减动状态固定背景蒸汽姿态、停止余辉和低头动画，仍同步显示放热、升闸、拦阻和点亮陶盏。静态 CRT 栅线保留。手机需要验证系统设置、页面动态响应，以及同一次操作的触屏结果。

以示例壳的 1,152 CSS px 桌面舞台和有 32 CSS px 两边总留量的手机舞台为例。下表由同一布局函数计算，尺寸是设备像素。桌面假定 DPR 1，手机假定 DPR 3。

| 画法 | 1280×800 桌面 | 390×844 手机 | 320×568 窄屏 |
| --- | --- | --- | --- |
| 8-bit | `×7` 1120×630 | `×6` 960×540 | `×5` 800×450 |
| 16-bit、低清 3D、CRT | `×3` 960×540 | `×3` 960×540 | `×2` 640×360 |
| Hi-bit | `×1` 640×360 | `×1` 640×360 | `×1` 640×360 |

390 CSS px 手机上的 Hi-bit 帧因此约宽 213 CSS px。这里保留边区来呈现整数渲染的实际取舍。

### 对照与取样

在「显示与取样」打开 **CSS 拉伸对照**。两幅共用相机、场景、离屏画面、CSS 矩形和命中区。健康画法的可见 backing 覆盖设备像素。坏画法先以 nearest 取到至多原图宽高 75% 的可见 backing，再交给 CSS 按 `image-rendering: auto` 拉到完整矩形。样本右下两片明暗陶砖可以观察边缘过渡，窑面交替格可以观察掉点。关闭开关时，棋格逐格变化但被限制在砖面上；CRT 的固定栅线同样有行相位，并让出动作轮廓。验收时要在显示画面核对这些差别。`getImageData()` 读到的是 CSS 合成前的像素。

控制台调用 `retroPixels.sample()`，可读当时的 `mode`、关卡状态、减动、DPR、CSS 大小、实际 backing 比、离屏与 backing 的 RGBA。砖面取 `(86.25,36.25)`、`(87.25,36.25)`；栅线取 `(15.25,10.25)`、`(15.25,11.25)`；陶砖取边界 `x=143` 左右的五个相邻像素，`y=81`。这组定位随模式缩放。3D 同样返回这些取样坐标的数据，砖面格纹来自二维墙面绘制，3D 只对照立体轮廓和右下砖边。

下表取样来自 [定向 Node 测试，用示例自己的矩形绘制指令栅格化开场。变化计数比较 `0 ms` 和 `500 ms` 的离屏色值，判断 RGB 有无差异。

| 模式 | 开场颜色数 | 右下明暗砖 | 砖面双点 | 栅线双点 | 500 ms 像素变色 |
| --- | ---: | --- | --- | --- | ---: |
| 8-bit | 12 | `#241f2a / #f5daa0` | `#e2a76c / #aa624d` | `#cf9a79 / #cf9a79` | 94 / 14,400 |
| 16-bit | 15 | `#241f2a / #f5daa0` | `#e2a76c / #aa624d` | `#cf9a79 / #cf9a79` | 768 / 57,600 |
| Hi-bit | 19 | `#241f2a / #f5daa0` | `#e2a76c / #aa624d` | `#cf9a79 / #cf9a79` | 3,072 / 230,400 |
| 低清 3D | 待验证 (browser) | 待验证 (browser) | 待验证 (browser) | 待验证 (browser) | 待验证 (browser) |
| 磷光 CRT | 14 | `#081d1c / #d8f6a2` | `#73aa69 / #336a50` | `#112b27 / #1b3931` | 768 / 57,600 |

#### A1 与 A8

Live art 实现中的 A1 用每个纳入的可见 canvas 实际 backing 宽高分别除以 `CSS 尺寸 × DPR`，任一低于 `0.95` 即失败。离屏画布留在 DOM 外。坏样本预算会落到门槛之下，实际 `dpr`、`displayed`、`backing`、两个 ratio 和 verdict 等浏览器原始字段均待验证 (browser)。

A8 取舞台 canvas 合成图的一对无输入帧，目标间隔 500 ms。间隔超过 550 ms 时此对不可用。对每像素用色彩空间的 Oklab `abs(ΔL) > 0.02` 判断变化，变化占比须在 0.3%–25%，且 8×8 网格至少 3 格各有 0.5% 的像素变化。保留原始 `motionIntervalMs`、`motionAttempts`、`motionReason`、`movingShare`、`movingCells` 和 verdict，分别记录标准动效、系统减动及 CSS 对照。若减动画面静止，记录原样的 A8 判定及实际点击反馈。阈值和正式检查实现保持原样。台上的 Node 变色计数用于定位本地蒸汽与栅线，正式 A8 数据待验证 (browser)。

### 复用入口

从 recipe.mjs 的 `fitStage`、`backingSize`（健康调用传 `false`）、`worldPoint` 和 `paintRaster('8-bit', ...)` 开始。可以沿用坐标、整数取样与点击反解，风格包自己的关卡、图集与调色按其授权制作。先以 160×90、8 源像素 tile 和 12 色作标尺；给出生、移动、阻挡、收获和重来各一个格点或 pose；碰撞格、相机、脚点和目标拾取相互对齐。用这个示例的右下双砖和窑面交替格作对照流程，再为包的图集画同类边缘。默认动效与减动都沿真实输入验收，记录作用对象与结果帧。

### 技术来源

- Canvas 2D 由浏览器提供。仓内像素取样和接触做法见 Canvas art pass 与 现有像素场景，适用 Game-Anything `MIT` 许可，以本仓 `0.1.0` 源码为准。示例的模型、场景数据、色板和图形均为本例原创。
- 3D 直接导入仓内 `three.js` r187 模块，`MIT` 许可见 现有第三方通知。模块及其依赖按原路径解析，示例目录无复制库文件。
- 用双 pass 渲染离屏画面，在同一回调内把结果转存到 Canvas 并完成合成。


## Stage an action before drawing the final art

In the graybox, draw the focal actor, live object and support in three flat colors.
Mark the face, hand or tool, contact point and destination with temporary outlines.
Run the action at playing speed. The outlines should keep the same relationship
to the painted objects at desktop, the declared portrait size, 320 × 568 and
landscape if shipped. Test the longest English and Chinese labels during the same
decision.

### Separate the actor, object and copy

1. Project the body, face and tool or target with the camera that draws them. Pad
   that envelope by one UI spacing unit. During an important move reserve the
   swept area from wind-up through impact and settle, including any camera move.
2. Place the speech plate into candidate positions beside the speaker. Reject
   positions that intersect the swept area or another live target. Use a short tail
   or leader line, and keep the touch target projected from the actual object.
   If every position is crowded, shorten the bark or delay secondary speech
   until contact. Keep the focal actor and live option visible.
3. Reserve HUD and action rails in the camera framing before fitting the actors.
   Keep the renderer and DOM in the same layout snapshot when a rail wraps or
   changes height. Keep the scene's full-bleed composition.

### Keep the contact and give the action a beginning and an end

Author a support point for each grounded pose. Trim sprite frames around a fixed
pivot that sits on the foot, then derive each cel's drawing offset from that pivot.
A mesh uses a root at the floor and a planted joint on the walkable surface. Draw
the support and foot through the same transform. If a deck or platform moves,
parent the planted root to it until the release pose. A shadow helps read depth
and should follow the support surface. Scrub actual contacts before tuning shadows.

Keep the root separate from frame offsets and immutable across a pose swap.
Move characters on a path over time. Preserve the old position until the next
shot of an authored cut. Verify that the new shot re-establishes the actor, object
and location. Within a shot, move the camera and project the actor and support
together. Run the same sequence while the viewport, language and HUD change.

On input, show the responsible actor initiate a readable cue near the object.
Play anticipation, physical contact and recovery on one presentation timeline.
Reveal the result at physical contact and surface the compact summary after
the cast and object have had time to register. A slow heavy swing can start
promptly. Its contact can land later. Schedule secondary dialogue and reward
effects outside the focal envelope. With reduced motion, use a stable changed
pose or object state to preserve the same cause and result.

### Fit the catalogue style

| Matrix family | Coding-first staging at play size |
|---|---|
| 1 · Watercolor ink | Fix the boot or boat-seat pivot beneath the brush mask. Put speech over quiet wash, and keep fish entry and landing silhouettes free of congratulations. Animate reeds or a line under tension while the brush holds. |
| 2 · Tilt-shift low poly | Project people and the live machine before placing permits. Sample ground under each planted leg, use local contact shadows, and keep the evacuation shot's travel on connected ground. |
| 3 · Paper-cut tabletop | Use the base of each standing token as its pivot. Put orders in map margins or reveal them after the token clears the route. Slide the base along the board, then let folded paper rock or snap at contact. |
| 4 · Pop comic | Put balloons in negative space or a gutter with the tail pointing to the speaker. Keep the floor anchor when panels resize within a shot. Use a new shot for a planned panel cut and stage the touch or transfer in a readable cel. |
| 5 · 16-bit pixel | Store a per-cel offset from one integer foot pivot. Snap the camera and actors on the same pixel grid. Keep the envoy's head, hand and item free of word slots and anchor any animated glyph to its source. |
| 6 · Neon vector | Give the probe tip, socket and signal leg priority over console and portrait plates. Project the crew and workbench from the same responsive scene. Start with a hand motion or local trace before current reaches its destination. |
| 7 · Cel-shaded 3D | Reserve the actor and contact silhouette in the chase camera. Test a camera ray for model occlusion and move or fade a near occluder before the lock. Render the shutter meeting the stop before the result caption. |
| 8 · Clay stop motion | Hold cels at the authored cadence, with a planted pivot at each exchange. Use a separate focus zone for badges. Plan the handoff contact cel and keep a result plate away from the cast during settle. |
| 9 · 1-bit dither | Stabilize screen composition by anchoring stipple to the world. An archival tableau may hold still. Give live page, stamp and speaker distinct places and let camera travel, page turn or a witness move carry the active beat. |
| 10 · ASCII terminal | Allocate separate cells for the active icon, operand and label. Preserve the pivot cell through glyph substitutions and show a local symbol change before any global character burst. |
| 11 · Isometric voxel | Reserve projected pipe mouths, transfer joints and vehicle bases. Use shared integer cells for geometry and contact, then interpolate travel across cells and mark the actual junction when flow changes. |
| 12 · Animated blueprint | Anchor structures to the same joints used by the deformation pass. Put dimensions outside the moving span with leaders. Show load transfer at the joint before the result overlay. |
| 13 · Art Deco print | Put queue feet and counter hardware on a shared floor grid. Restrict print misregistration effects to layers that leave the contact visible. Use the teller's hand and a moving counter object before the tally. |
| 14 · Bright-field stain | Treat membrane contact or a substrate attachment as the planted point. Keep markers outside the contact edge. Start with a local change of outline before a bigger diffusion or engulfing effect. |
| 15 · Atmospheric silhouettes | Place footprints relative to the local contour, and keep rain veils behind the priorities. Use silhouette changes at the active tool, followed by a localized environmental response. |
| 16 · Kinetic typography | Reserve the cue lane and current hit cell. Keep the glyph baseline during swaps and pin hits to that cell. Time the visible onset to the player's action independently of the song's decoration. |

### Live art gate

Run `npx --no-install ga art-check <dir> --only art --json`. Under `suites.art.details.live.details.staging`,
each case names the locale, viewport, seed, action path and worst measured frame. Run it
before requesting independent review.

Declare `ga.json.art.staging.cases` from the acts planned above. Choose the seed and
normal action prefix that brings each defect or distinct action to the screen. Use the
ID of the actor who must acknowledge that action, matching the visible cast ID used by
`__GA_LIFE__`. Include the final actions that trigger success and failure. Add cases for
defects discovered in live play.

```json
{
  "art": {
    "staging": {
      "cases": [
        { "id": "fit-under-load", "seed": 1001, "prefix": ["open-panel"], "action": "fit", "actor": "technician" }
      ]
    }
  }
}
```

Publish `window.__GA_ART_STAGE__()` from the same frame that paints the subjects. Its
`scene` is the current shot, and its `subjects` contain the visible cast and live
target or tool. Omit off-camera actors. `bounds`, `face`, `contact.point` and
`contact.surface` are viewport CSS-pixel coordinates including the stage's offset.
`layer` is the actual paint element, such as the world canvas or an actor DOM node.
Use a stable world-space `root` and nominal actor `height` in the same units even as
the camera pans, scales or swaps a pose. A `contact` value can be `null` in genuine
flight; publish the actual foot and projected support on planted poses. For an abstract
actor use its working pivot and support. Change `scene` only for an authored hard cut.

```js
window.__GA_ART_STAGE__ = () => ({
  scene: paintedSceneId,
  subjects: [
    {
      id: 'technician',
      kind: 'actor',
      layer: worldCanvas,
      bounds: bodyRectangle,
      face: faceRectangle,
      root: worldRoot,
      height: actorHeightInWorldUnits,
      contact: { point: projectedFoot, surface: projectedBench },
    },
    { id: 'socket', kind: 'target', layer: worldCanvas, bounds: socketRectangle },
  ],
});
```

- **A15** probes rectangles on a 5 × 5 grid in the initial decision and through
  700 ms after the pointer arrives. It flags UI covering at least half of a face,
  30% of the body or 35% of a target. The hit stack distinguishes foreground plates
  from layers behind the actor. Use existing HUD, speech and action tags for UI
  and `data-ga-art-occluder` for painted DOM plates whose content cannot be inferred.
  A large backdrop can paint below every actor. Canvas-internal overlaps, glyph
  silhouettes, translucent in-world occluders and unreadable colour still need visual review.
- **A16** checks contact against the larger of 2 CSS px and 5% of the actor's
  projected height. It flags a root step larger than the greater of 0.35 actor heights
  and a rate of 8 actor heights per second at the observed frame interval. It needs
  a planted pre-input sample and consecutive frames within one shot. Inspect sliding
  feet, support clipping and rigid held poses on the clip.
- **A17** requires a visible action-tagged pose revision within 300 ms of the real
  browser pointer event. Reuse the painted cast witness. A blocked actor, a HUD toast
  or ambient weather movement cannot satisfy it. An overloaded frame gap can make the
  timing sample unavailable. The gate measures acknowledgement, while review judges the
  order and weight of impact, sound and recovery.
- Legacy packages can surface estimated face coverage and reaction timing from
  `__GA_LIFE__`; A16 requires the painted contact and root witness. Missing evidence
  stays pending in the art suite. Check the regular A8 and `anim` reports for idle and
  action motion as well.
