# Production

## Production data contract

The selected workflow JSON supplies the paths, row minimums, required fields and
reference checks in addition to _base.json. Paths are relative to the game
package. The workflow's own minimums are slice floors. The PRD and milestones own release counts.
Keep stable data IDs across both locales. Refer to locale keys for displayed names, goals and
descriptions. Use the same data loader and rules for playable and headless scenarios.

Use UTF-8. Markdown uses ATX headings such as `## The screen` with prose or table entries
underneath. Discipline templates can keep numbering such as `## 1. Screens and states`.
A heading needs the configured number of words below it. Headings, comments, fenced
blocks and image links do not contribute to its word count. Both Latin and CJK prose are
segmented into words. Delete prompts and placeholders before review.

### Shared tables

| File | Row meaning |
| --- | --- |
| `design/levels.json` | Follow the repository's levels schema. Use stable ASCII beat IDs matching the controller's `phase()`. A separate `design/levels/<beat>.md` explains every beat, including the opening and endings represented as beats. |
| `design/balance.json` | One tunable per row. Record `id`, `unit`, bounded numeric `min`, `start`, `max`, and the `target` evidence. Keep IDs stable when results change. |
| `design/style-frames.json` | One treatment per row. Record `id`, local `file`, `status` (`selected` for exactly one, `alternative` for the others), `stylisation`, `palette`, `camera` and `conceit`. Attach actual images, with separate paths for each treatment. |
| `design/assets.json` | Per asset record `id`, `purpose`, `size` at play scale (with units), `placement`, `states`, `animations`, `source`, `recipe`, `costMinutes`, `costMinorUnits` and `currency`. Put the provenance or reproducible authoring location in `recipe`, including upstream license for reuse. Actual shipped file provenance goes in `game/assets/manifest.json`. |
| `design/audio-events.json` | One cue per row. Supply `id`, observable `trigger`, `bus`, playable `source` or synthesis recipe, `priority`, `lengthMs` and `visualEquivalent`. |
| `production/milestones.json` | Ordered rows with `id`, `kind`, `scope`, `deliverables` and `gates`. Kinds run graybox, vertical-slice, one or more content increments, content-complete, polish. Gate names are specified by milestone kind in `_base.json`. Every ID has a same-named Markdown milestone. |

The levels file is a versioned object with a `beats` array. The other shared files are top-level
arrays. Here is a balance row.

```json
{
  "id": "silt-per-turn",
  "unit": "tonnes per turn",
  "min": 0,
  "start": 4,
  "max": 12,
  "target": "The main gate remains passable on seed 71 after two scheduled dredges."
}
```

### Genre tables and evidence

A workflow's Markdown describes when its tables are authored, when they acquire measured
data, and what to run. Keys are declared in the matching JSON. Unless a rule declares
an `array` key, the table is a top-level array. Common types are trimmed nonempty `text`,
stable ASCII `id`, `texts` or `ids` lists, finite numbers and bounded integers. Array
descriptors list allowed literal values. `coverBeats` matches the exact set of playable IDs,
while `references` links a field to the target table and column. `file` requires a nonempty
package-local file. Use empty arrays where the schema allows one and there really are no
values, such as the prerequisite list of a starting technology.

For runtime tables, make the loader read these files and use stable keys in saves, replay inputs
and map references. Run a known seed first, add a new row through the loader and replay the
old seed before reporting the content increment.

The headless loader reads `game/ga-kernel.js` and a self-contained `game/rules.js`. For tables used
by the rules, keep the authored JSON in `game/data/` and use a package-local script to validate it
and embed it in `game/rules.js` at build time. The browser and headless loader use that same file.
Give the script a read-only `--check` that regenerates the expected bytes in memory and fails if
the shipped bundle differs. Run it before `ga validate <pkg> --only env`. Save the command, bundle
identity, one replay that reaches the new content and the unchanged result on the older seed.

Keep results such as solver counts, timing,
economy runs and full-play witnesses traceable to a build, command and input seed. The
production suite checks declared structures and relationships on disk. Run simulations,
solvers and playtests for empirical evidence and save their output with the milestone.


## Game production

Choose a playable milestone that tests the most uncertain interaction. Identify what content it consumes and what can be cut without losing the decision. Play the result before scaling production.

Game production


## Game production

Follow the pipeline (`ga start`, then `ga next`)
for the kickoff, concept pick, style still, first playable and hand-over. Choose the slice's decisions with
[activity first](game-design.md) and source the rules with
[ga-domain](domain.md). Players see a world, roles and actions. The domain
governs what choices cost and what happens next.

### Pipeline v2 milestones

Use the concept the owner picked, the art bible and route, then the template chosen for it and the
team. Run the style checkpoint (one still) once the art is in the game, and the two-minute greybox
checkpoint with the goal, first action, visible consequence, next goal, result and retry.
Requirements are settled at the start; after the kickoff the owner only picks a concept, approves
the style still, plays the first two minutes and answers the hand-over question, and none of these
reopen the requirements. Finish the full loop, check each shipped locale and show the visual
reviewer the six current screenshots. A hand-over reply with changes starts a new round through
`ga next`. Keep the procedure and evidence for each decision with the build.

For a larger build, add maps, encounters or scenarios through the existing data loader.
Use stable IDs, a normal unlock path and a recorded replay. Rerun an earlier seed and check
the new decision in the shipped locale layouts and headlessly. Keep the build, launch command,
representative seed, owner feedback and next playable increment in `production/STATE.md`.
Use the acceptance evidence for the
domain rules, human play and the agent sandbox.

### Existing release workflow

Use the chosen genre card and the workflow routing table to select
the workflow. Choose the [engine template](build.md#engines) for the core interaction,
create the package with `npx --no-install ga init`, and set `ga.json.workflow`. For a hybrid, use the core
loop's workflow and add the second genre's checks to the relevant milestones. A workflow's
JSON adds to _base.json. Keep its required headings and paths and use
the templates and data contract.

In the concept, record at least three candidate concepts with different places, eras, verbs or
scale, scored by a separate reviewer as in [experience first](game-design.md).
In the PRD, record the concept the owner picked, the kickoff answers and the defaults you assumed,
then the session and progression model, camera and interaction layout, visual palette and tone
that follow from them and the art bible. In art and UX planning, test alternative ways to
frame the same decision, such as a close-up with object cues and a wide view with a compact HUD.
Pick what makes the playable action clearest. Record the final selection and compare it against
sibling profiles before producing assets. Catalogue profile

### Production artifacts for expanded releases

Write the named artifacts and review the exit evidence before moving forward. Start
`production/STATE.md` at 立项 to capture preproduction decisions, then link the current milestone
once planned. Record the artifact or build, evidence path, verdict and owning role in that log or
the current milestone. A failed review sends work back to its owner. An unrun required check stays `NOT_RUN`. At the
verify step of `ga next`, a `NOT_RUN` check blocks, except `blind`, `firstlook` and `mastery`,
which need a newcomer, a model host or a `ga trust` review. At the slice exit, review the fantasy and playing experience, visual
identity, technical risks and whether the team can produce another pack on the same pipeline.
Phase reviews check decisions and quality. The `production` suite checks the artifact contract on disk.

| Phase | Write | Exit evidence |
| --- | --- | --- |
| 1. 立项 | `design/concept.md`, then `ga.json.workflow` | One specific promise, an original screen with a verb on a world object, and observable KEEP IF / KILL IF. Compare two nearby games on the interaction and run the concept ablation veto. |
| 2. Product and game design | `design/prd.md`, `design/design.md` with `ga-game-design` | The frozen requirement IDs have acceptance evidence specified. Walk a seeded full loop, win, loss and recovery on paper. Size the release and slice in maps, routes, factions, encounters or equivalent content. Name the agent capability, verifier, observation boundary, train and held-out splits and difficulty window. Record the locale, device and input commitments. |
| 3. World and cast | `design/narrative.md` with `ga-narrative` | Read each recurring role in silhouette at gameplay distance. Show what that role does to the state and what the player can do about it. Check that the world's reactions follow its systemic rules. |
| 4. Systems and economy | `design/systems.md`, `design/balance.json`, workflow specifications | Walk a normal transition, a bad policy and a recovery. Price the opportunity cost, give numeric tunables units and bounds, and state how different policies will be compared. Define data boundaries, inputs and outputs for each system the slice needs. |
| 5. Level and content design | `design/levels.json`, `design/levels/<beat>.md`, level data and workflow-specific plans | Walk the route or stage from the starting state through its exit. Check camera, affordances, pressure, recoverability, consequential ceremony and the tempting wrong move. Match each played beat ID to the level plan and a separate document. Budget the slice by distinct decisions and link its normal unlock paths. |
| 6. Art preproduction | `design/references.md`, `design/art.md`, three actual frames and `design/style-frames.json`, then `design/assets.json` | Build three treatments of the same representative gameplay scene. Vary at least two axes per pair among stylisation, palette, camera and visual conceit. Select one and declare the [art line](art-direction.md). Approve the hero treatment in engine before batching. Use one recorded anchor for generated derivatives. |
| 7. Audio and UX | `design/audio.md`, `design/audio-events.json`, `design/flow.md` with `ga-audio` and `ga-ux-flow` | Walk the first meaningful action, a missed input, collision or failure, retry, pause and mute. Every critical event has a world cue. Test the shipped locale layouts and the flow with audio off and reduced motion. |
| 8. Milestone and playtest plan | `design/production.md`, `production/milestones.json`, `production/<milestone>.md`, `production/STATE.md`, `design/playtest.md` | Each planned increment has playable scope, owners, dependencies, exit commands and a handoff. Give blind players the isolated package. Before recruiting, choose comparable scored runs, a genuine stopping point and a route plan for timing the slice. |
| 9. Build and review | `game/`, current milestone evidence, updated `production/STATE.md` | Build the graybox, run to a terminal state and reset. Prove the shared headless rules and the shipped locales on the slice, then collect owner feedback through playable revisions. Deliver successive content milestones, content complete and polish. Fill gameplay-dependent workflow data from runs on the corresponding build. |

A risky verb can be tested immediately after 立项 in a timeboxed throwaway prototype: a single
verb in a representative situation, one result and exact tuning values. Set KEEP IF / KILL IF before
the run. Open the result on the target viewport, capture a shot and compare one real input with
an idle run. Isolate high-risk transitions such as landing, camera handoff or dynamic routing and
verify the transition in motion. Carry the replay and measured values into the PRD if it earns
further work.

### Milestones across sessions

| Milestone kind | Exit |
| --- | --- |
| Graybox | A fixed seed goes from clean launch through real input and a core loop to an outcome, then restarts. Run `npx --no-install ga validate <pkg> --only launch,render,input,determinism,restart,coreLoop`. Save the input trace and observed states. |
| Production vertical slice | Ship a near-release-quality loop through an outcome and the next playable objective. Prove at least 60 minutes of distinct content on the same build and time the routes below. Run `npx --no-install ga validate <pkg>`, `npx --no-install ga playtest <pkg>` and `npx --no-install ga validate <pkg> --only production,notext,ux,feel,env,i18n`. Obtain independent art and blind reports before checking `art,blind` on that build. Record replay intent, voluntary time and run-by-run scores. Run the headless mastery and coverage checks. Add one representative data row through the loader and replay an old seed. |
| Content increment | Land a playable pack with changed IDs, schema validation, representative seed or replay, and regression of the existing slice. Time the distinct new material, trace its unlock path and check its knowledge rules on fresh held-out cases. Run `npx --no-install ga validate <pkg>`, `npx --no-install ga playtest <pkg>` and `npx --no-install ga validate <pkg> --only production,env,i18n`. |
| Content complete | Reconcile release commitments against the inventory and retest new routes and cross-system interactions. Run `npx --no-install ga validate <pkg>`, `npx --no-install ga playtest <pkg>` and `npx --no-install ga validate <pkg> --only production,assets,spec,env,i18n`. |
| Polish | Run the full `npx --no-install ga verify` on the release candidate, with evidence from independent spec, art and blind reviews. Record final owner acceptance before publish. |

Use `npx --no-install ga validate <pkg> --only production` to inspect the artifact contract during production.
Save milestone output under `production/evidence/<milestone>/`. The full `npx --no-install ga verify <pkg>`
writes `qa/verification.json` for the candidate. `production` checks planned gate names and artifact structure.
Record actual run results separately in milestone evidence so a future check can remain `NOT_RUN`
while an earlier milestone closes. Advance only when that milestone's exit gates and review pass.

#### Prove the hour of play

List the playable encounters, routes or objectives by ID. For each entry, identify the decision
that changes, the world consequence, associated knowledge rule IDs and how a player reaches it
from a clean launch. Include a launch-to-resolution route and follow its reward, collection,
upgrade or world-state change into a different next objective. Keep choices and outcomes as
visible in the world as the opening. Review the screen-filling scene, visible roles, actions on
world objects, staged outcomes and art-integrated HUD. A narrow standalone minigame can have its
own shorter release brief. The 60-minute minimum applies when claiming a production vertical slice.

The first owner-playable is the checkpoint for two minutes or the first result.
A template campaign has its own structure and pacing plan, with a goal of 8–12
levels and a 15–20-minute qualified-player median. Apply the 60-minute evidence requirement only when the release claims a production vertical slice.

Time active play on the actual build at normal speed. Use one or more legal routes and count
shared stretches once. Count a variant when its constraints change the decisions a player makes
and what can happen. Exclude retries of already timed content, AFK time, mandatory waits,
grinding, repeated traversal and cosmetic variants. Save route, seed or save, start and end
markers, measured active seconds, excluded intervals and evidence links per entry. Sum the
distinct entries to at least 3,600 seconds. Unplayed estimates can guide planning. They do not
count toward the exit.

Collect the blind report and the timed content inventory on the same build. Use the report to
see the first purposeful action, how the tester understood a loss, and whether they chose to
return. A brief first run can lead to an hour of distinct routes, and repeated voluntary play can
extend past that hour. Judge both with [the evaluation protocol](playtest-review.md).

After the hand-over, each owner reply with changes is a feedback round on the playable build.
Start it with `ga start <dir> "<their reply, word for word>"`, then use `ga next <dir>`. Give the owner a launch URL and controls. In the current milestone, record each played build, exact feedback, affected
requirement IDs, repair and retest. Update frozen scope only with the owner's approval.
Repeat the independent checks affected by changes. Use the final revision for acceptance.

Keep locale keys and task references alongside each playable content increment. Inspect the shipped
locale layouts at representative moments and exercise a headless task on the new content.
Use fresh held-out evaluation cases, and check that the same action trace still produces the
same outcome in the browser and headless runner.

At the start of a session, read `production/STATE.md`, the named milestone, frozen requirements
and relevant workflow. Inspect the live build and rerun the named entry or repro before accepting
any earlier verdict. End each session with the build identifier, seed, actual gate results and
evidence paths, active risks, and one executable next action.

For a large 4X, author a playable civilization per scoped country. Plan the country roster,
eras, region packs, and checks in the full-game design. Begin with a representative regional
conflict using a small faction roster and a complete path to victory or loss. Store faction
profiles, techs, map regions, unit stats and scenarios in `game/data/` under stable IDs. Have
the runtime load these tables, validate links and replay a baseline campaign before adding the
next region. Use the same pattern for districts and services, RPG encounters, and waves. A new
row uses the current engine rules. A new system gets an explicit design change and migration for
persisted IDs. Keep package-local content sources and bounds with the data.


## Content packs

After the vertical slice, add maps, units, encounters and other playable material through the
same data loader the slice uses. Keep record IDs stable in saves, replays and task definitions.
Each pack is a versioned JSON object with tables keyed by content kind. The Draft 2020-12
schemas resolve shared definitions from common.schema.json. Keep the
schema files together when registering them in an editor or JSON Schema validator.

| Workflow | Schema | Content kinds |
| --- | --- | --- |
| Civilization-scale 4X | strategy-4x.schema.json | `civilizations`, `regions`, `techs` (technology and civic nodes), `units`, `districts`, `eras`, `victoryConditions` |
| City builder | city-builder.schema.json | `terrainTiles`, `zones`, `services`, `hazards`, `policies` |
| RPG | rpg.schema.json | `regions`, `quests`, `npcs`, `dialogue`, `items` |
| Simulation sandbox | system-sandbox.schema.json | `parts`, `contracts` |
| Management sim | management-sim.schema.json | `products`, `demandCurves`, `staff` |

### Author and validate

From the harness root, generate a draft, then validate the merged pack with the game's
knowledge map. With a packaged harness install use `node node_modules/game-anything/harness/cli/lib/content.mjs`
from the workspace. The commands exit with status 1 on malformed data or validation errors.

```sh
node harness/cli/lib/content.mjs generate strategy-4x 123 > .ga-tmp/strategy-4x-content.json
node harness/cli/lib/content.mjs validate strategy-4x .ga-tmp/strategy-4x-content.json
node harness/cli/lib/content.mjs validate strategy-4x path/to/game/data/content.json path/to/design/knowledge.json
node harness/cli/lib/content.mjs generate strategy-4x 123 techs
```

The seeds are unsigned 32-bit integers. The template rows have stable IDs and vary tunables,
routes or requirements with the seed. Replace or reconcile the template IDs, locale keys,
citations and numbers with the game's setting and model. Commit the reviewed data used for
play and load the same version from the browser and headless rules. Run an old replay and
a new representative task after each merge. Keep the existing production workflow artifacts
and gate runs alongside this authoring check.

For a single-table edit, the module can validate candidate rows in the context of the full
pack so references into and out of the edited table get checked together.

```js
import { generateContent, generateContentKind, validateContentKind } from './harness/cli/lib/content.mjs';

const current = generateContent('rpg', 123);
const dialogue = generateContentKind('rpg', 'dialogue', 123);
const { ok, problems } = validateContentKind('rpg', 'dialogue', dialogue, current);
```

### Provenance and presentation

Every content row records a `source` (a standard, regulation, manual, textbook, dataset or expert), a precise
`locator`, an accuracy `boundary` and an optional URL. Use the source for the domain rule
represented by the record and review the abstraction separately, including authored game
costs, pacing and simplifications. Dialogue skill checks and physical parameters and targets
have their own provenance. Use `knowledgeTag` for the matching `design/knowledge.json` ID
such as `K1`. The game rules emit action tags such as `K1:follow` on appropriate actions.
Keep the source metadata internal. Resolve all displayed names and dialogue via
`nameKey`, `textKey` and the package's zh-CN and en locale tables.

### Static checks

- **4X.** Research and civic prerequisites form one directed acyclic graph. An era's entry
  requirements come from earlier eras. Unlocks can require research available by their own
  era. The validator checks one civilization per country code, opening loadouts, region
  access along map edges, terrain for districts and structural victory ceilings for each
  civilization. A `district-types` victory counts distinct buildable district IDs.
- **City builder.** Tile adjacency is orthogonal. Starting tiles must be buildable. The
  checker finds usable zone and service sites and measures service range in Manhattan tiles
  as a placement feasibility bound. Supply routing, co-placement restrictions and service
  loads are evaluated in the city simulation.
- **RPG.** Region exits, quest completion nodes, NPC stock and rewards form a reachability
  graph. Access checks assume accumulated quest flags and items and consider both branches
  of each language check. A choice's `to` is its normal or passing destination. The `onFail`
  field leads to the failed outcome or recovery. A null destination or a line with zero choices
  ends the conversation. The verifier checks reference ownership and an exit from each
  dialogue node. Exercise costs, consumables and mutually exclusive outcomes in replays.
- **Simulation sandbox.** Declare the unit, quantity and numeric bounds for each
  parameter and goal. Use a consistent unit for a quantity across the pack. The validator
  checks common quantity–unit pairs, the minimum bill of materials, available parts,
  prerequisites and budget feasibility. Run the game's solver or simulation to verify
  each target. The template contract's target is centered on the ideal series current
  calculated from the seeded voltage and resistance.
- **Management.** Demand points have strictly increasing prices and nonincreasing quantities
  for ordinary demand. Interpret demand by linear interpolation between knots. A product
  needs some positive demand in its price band and reachable prerequisite products. Staff
  capacity and wages are per shift. Schedules and liquidity remain simulation checks.

The dominance check compares rows with the same declared role and access conditions. It
flags rows when another has all costs equal or lower and all benefits equal or higher, with
at least one strict improvement. In 4X it compares unit movement and power or district
output. In the other genres it compares service coverage and capacity, hazard mitigation,
item power, physically identical parts, or staff capacity. Use deterministic game replays
to check actual balance and advancement across the full campaign.


## Production templates

Copy the relevant headings into the target file and replace every drafting prompt with a game
decision and its observable consequence. Use ATX Markdown headings and keep the required titles.
The JSON rules in workflows give the exact per-section minimums. Keep headings
in English for the artifact contract. Write the content in the project's language.

| Template | Package artifact |
| --- | --- |
| Concept | `design/concept.md` |
| PRD and GDD | `design/prd.md`, `design/design.md` |
| World and character bible | `design/narrative.md` |
| Systems and balance | `design/systems.md`, `design/balance.json` |
| Level | `design/levels/<beat>.md`, one per beat |
| Art and assets | `design/art.md`, `design/style-frames.json`, `design/assets.json` |
| Audio | `design/audio.md`, `design/audio-events.json` |
| UX | `design/flow.md` |
| Production plan | `design/production.md`, `production/milestones.json` |
| Milestone and State | `production/<milestone>.md`, `production/STATE.md` |
| Playtest plan | `design/playtest.md` |

Open the selected workflow Markdown for its additional document prompts and testing procedure.
Use the data contract and the selected workflow JSON to author data and results.


## Art bible and asset plan

### Identity
Name the one visual conceit that carries through scene, props, character shapes and HUD.
Reference the actual board and explain the project's own treatment of each borrowed principle.

### Camera and silhouettes
Specify camera, view distance, character scale, landmark placements and the visual separation
of actors, affordances, state changes and scenery.

### Lighting and palette
Give colour roles, material and light cues, and change in colourway with a key game state.
Check critical cues at play size, in grayscale and when colour cues are ambiguous.

### Style choice
Compare all three real frames of the same gameplay situation on stylisation, palette, camera
and conceit. Record the selected frame and the tradeoff it solves in play.

### Asset pipeline
Declare the package's code, open or gen line and why it fits the chosen frame. Show the
hero treatment and any related assets at play scale. For generated assets record the shared
anchor. Specify transform, export and import conventions and shipped provenance. Give each asset
its on-screen size, placement, states, animations, source, recipe and cost. Plan a budget check
before batch production.

**Thin example:** “Pixel art, dark palette, three enemies.” It gives no camera proof, asset scale,
states, recipe, provenance or family to build.


## Audio direction

### Direction
Describe the world sound, materials and emotional arc, including what stays quiet until the
main ceremony and what should cut through the mix at ordinary play pace.

### Event table
Link the event data. List input confirmation, warning, loss or comparable outcome, and the
milestone ceremony with its trigger, source, timing and visual equivalent.

### Mix
Name the audio buses and their priority. Define concurrency, ducking, repeated inputs, loop
transitions and one case where a quiet cue must remain audible.

### Controls and accessibility
Describe gesture unlock, persistent mute and volume, and what visually conveys critical events
with every bus muted.

**Thin example:** “Add background music and sound effects.” It gives no trigger, priority or
evidence that the event works without audio.


## First playable decision

### What the player will do

Describe one moment from the intended opening in the owner's language. Name the player's role,
the object they can act on, and the result they want. Pin the reference game and the moment you
will play together. Record the genre workflow and catalogue profile in `ga.json`.

### What makes the choice matter

Name the source-backed rule and its limits. Start from one seed and write two legal actions
that can produce different results. For a grocery delivery game, show the same half-full shelf
and two orders. At closing, compare the sales and spoiled stock. Put the consequences at the
shelf and the receiving door. Choose the camera, palette and first actionable object for the
art bible and the style still. Catalogue profile

### What will earn the next build

Watch a newcomer enter, act and finish the run. Write the observation that would justify a
second scenario and the observation that would send the concept back for revision. If swapping
the domain rule leaves the better action and its payoff unchanged, return to the rule map.
Write one question the smallest playable slice can answer before building the rest.


## Game design document

### Pillars and camera
State how each pillar constrains a real interaction. Sketch the active frame with camera, world
actors, reachable objects, HUD and the moment when the composition changes.

### Knowledge → mechanic table
Use columns for rule ID, manipulated world object, player decision, effect of the misconception
and visible or audible evidence. Include an ablation prediction for each skill rule.

### Core loop
Describe the repeatable loop and its verbs and costs. Name the short and long feedback loops and
what makes an otherwise similar situation demand a different action.

### First minute
Walk the first screen and first purposeful action, the world's immediate answer and the next
goal. State the time and what a player can infer through play.

### Beats
Refer to `design/levels.json` and the companion docs. Describe the sequence of pressure, recovery
and combination and why each shift occurs there.

### Win, lose, and recovery
Define terminal conditions, the retry point and the world cues that make the result legible.
Include one seeded start-to-win route with action and state anchors.

### Progress heuristic
Define the normalized score used by `progress()` with worked values for one winning and one
tempting losing path. Identify what the search agent should value before a delayed payoff. Keep this heuristic and private state out of policy observations.

### Knowledge tags
Identify the action and game-state conditions for `K:follow`, `K:violate` and neutrality.
Explain the expected observed effect of each misconception.

### Scope
List what plays in this build, which choices are representative stand-ins and which releases or
milestones own the remaining commitments.

### Content and progression
Describe player and world progression together. Name the data tables and stable IDs used for
new maps, factions, encounters, equipment or equivalent content.

### Agent environment
Name the capability play develops and the longer-horizon task that exercises it. Describe the
rules-based verifier, what observations reveal, and how you check for answer leakage. Define a
task generator, difficulty controls, disjoint training and held-out splits, and a current baseline.
Name the scenarios just beyond its capability and how you will measure the gap.
Use self-play for meaningful competition and repeated policy improvement for solo play.

**Thin example:** “Click buttons, earn resources, progress to the next level.” A builder still
cannot implement the rules, moment-to-moment decisions or loss state from it.


## Level or beat

### Goal
Give the beat ID, starting state, visible objective and exit condition. Match the ID to
`levels.json` and the runtime phase. Name the locale key used for the visible goal.

### Layout
Draw the route or reference real map data and identify the focal landmark, entry, inputs,
challenge, detour and exit. Note camera, scale and collision or reach constraints.

### New idea
Name the new decision or combination and the low-risk situation that exposes it before pressure.

### Difficulty
Name the intended 1–5 difficulty, pressure knobs, safe recovery, and the replay used to check
either reachability or survival.

### Ceremony
Stage the decisive moment with a world-state change, motion, camera, sound and a readable cue
when motion or sound is off.

### Misconception
Name the tempting move, the internal rule it violates and the effect that lets a player infer
what happened through the scene.

**Thin example:** “Harder room, more enemies, celebration.” No one can build a layout or predict
how a specific choice will change it.


## Milestone

### Playable scope
Name the milestone ID and the experience available on launch, including a seed and the playable
end point. State which release commitments this advances.
For a vertical slice, link the inventory of at least 60 minutes of distinct reachable play and
the route that shows the result changing the next run or stage.

### Deliverables and owners
List content and code paths, measurable done conditions and the content IDs the milestone adds or modifies.

### Exit checks
Write executable commands, what observation passes and the evidence paths. Link actual results
and build when run. Before the run record a check as NOT_RUN. When collecting owner feedback, link
the tested build, their words, requirement IDs and retest.
Link the blind report with replay intent, voluntary active time and scores by run. Link the
headless mastery and knowledge coverage reports with each uncovered rule and any follow-up.

### Dependencies and risk
Identify assumptions, blockers, data references and any prerequisite milestone. Name the test
that decides whether to remove a blocker or change scope.

### Handoff
Record the expected launch command, seed or save, next session entry point and unresolved choice
the following milestone may encounter.

**Thin example:** “Slice done when playable.” It misses the route, evidence,
dependencies and what the next session can start.


## Playtest plan

### Test focus
Tie the session to a build and decision. Name the route, pressure case and release risk that
the observation could confirm or reject.

### Sessions and tasks
Name devices, input, tester profile and what instructions first-time testers see. Define five
comparable scored runs after the 180-second no-text trial and a point where the tester can freely
stop or continue. Include both required locales. Plan owner sessions on actual builds and
separate independent spec, art and blind play.

### Measures and evidence
Capture time to purposeful action, uncertainty, outcome and recovery. Record route, comparable
conditions, score and active seconds for each run, and compare run 1 with run 5. Ask for replay
intent with a concrete next move. Record actual voluntary seconds across optional runs and why
the tester stopped. Save the slice content timings and evidence from the same build.

### Severity and retest
Define P0 and P1 and the criterion for a retest. State which reviewer sees only the playable
pack, and which replay the developer uses to check the repair.

**Thin example:** “Ask testers if it was fun.” It gives no action to observe, reproducible
evidence or exit decision.


## Product requirements

### Audience and outcome
Describe who would pick this genre, what satisfying play looks like, and why a session is worth
replaying. Describe the player experience in game terms.

### Scope and platform
Specify devices, inputs, session length and performance budgets. Name the distribution format,
save/restart expectations and device constraints the build must prove. Specify the default and
additional locales alongside the required Simplified Chinese and English versions.

### Requirements and acceptance
Reference the frozen requirement IDs and the state, visual or play evidence corresponding to
each. Name the playable slice,
owner feedback rounds and the final acceptance build.

### Risks and constraints
Rank scope, design, art and technical risks by consequence. Give each a bounded test and the
decision to make if the result fails.

### Full game and slice
Quantify the release inventory and show how it covers the subject. Name the representative
start, pressure and outcome in the slice, its loop into the next objective and the scope of
at least 60 minutes of distinct content reached through ordinary play. Identify later increments.

**Thin example:** “PC, fun, historically accurate, levels later.” It leaves scope, requirements and
acceptance to be guessed.


## Build plan

### Graybox
Name the smallest interaction that reaches an outcome, a deterministic starting situation and
its observable exit checks. Identify the most important technical risk.

### Vertical slice
Describe the representative start-to-outcome route, finished camera and feedback, what the
next content pack will reuse and the decision to expand. Walk the
outcome into the next objective through a collection, unlock, build choice or changed world.
Plan owner play and the feedback rounds that follow the hand-over on playable revisions. Record `env`, `i18n`,
mastery and coverage results.

Record at least 3,600 measured seconds of distinct active play on this build. One row per
distinct playable segment, with editable estimates until timed. Count shared segments once.
Exclude idle time, loading, repeat attempts, grind and waits that add no decisions.

| Content ID | Normal entry and exit | Changed decision and consequence | Knowledge IDs | Active seconds and exclusions | Build, route/seed and evidence |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Link the separate blind play report. Review replay intent, actual voluntary time and the change
from the first to fifth comparable scored run before deciding to expand.

### Content complete
Describe the release inventory and its coverage, then name each playable pack and its exit
replay. Reconcile the scope against the frozen requirements.

### Polish
Name severe defects that block release.
Specify how to regression-test older saves and device constraints where they apply.

### Content pipeline
List input tables, ID ownership, validation command and reproducible loader/replay. Include locale coverage and seeded headless tasks. Give one
example of adding a new content row and the existing logic that interprets it.

**Thin example:** “Build MVP, add all content, polish.” It has no terminal test, quality bar or
session boundary.


## Production state

### Current milestone
Name the preproduction phase, or the milestone ID and its file once scheduled. Record the latest
verdict and which deliverables the current session can start or close.

### Last verified build
Record a build identifier, launch command, viewport/input or seed, exact gate outcomes and
evidence. When nothing has run, state the exact first command and its NOT_RUN status.

### Open work
List the current defect or missing evidence with a reproduction
or acceptance condition and affected file or content ID. If all work is complete, record
what was closed and where its acceptance evidence lives.

### Resume
Give the first executable step, expected result, and the design, data or evidence paths to
inspect if the result differs.

**Thin example:** “Everything mostly done, continue later.” It gives no verified build, issue
to reproduce or first action.


## Systems and balance

### Rules and transitions
For each system, name states, triggers, update order, inputs and outputs, with one fully worked
action. Call out shared resources and which system owns each value on a simulation tick.

### Balance and economy
Define flows, sinks, caps, cooldowns and bottlenecks. Give a named policy and its opportunity
cost. Reference the balance sheet rows for unit, range, initial value and target result.

### Edge cases
Walk tie order, zero resources, overflow, restart and unavailable actions. Specify bounded
behaviour when the player exhausts their usual recovery route.

### Tuning and proof
Name the fixed seeds and compared policies, actual measurements to capture, expected ranges
and a decision rule for which knob to adjust if the measurements disagree.

**Thin example:** “Balance by feel, tweak gold later.” It neither explains where gold moves nor
gives a competing policy and a measurable prediction.


## UX flow and feel

### Screens and states
Draw transitions through opening, active play, pause, success, fail and retry. Name each player's
state data and what the game restores or clears on exit.

### First minute script
Walk the real device inputs from the first frame to a purposeful action and its consequence.
Name timing, camera target, first affordance and recovery if the player hesitates.

### HUD spec
Name the instrument, world anchor or HUD strip for every essential signal and why its position,
shape and timing help the player make the next decision.

### Action catalogue
Give action ID, visible object, hit area, input mapping, unavailable state and local response
for every slice verb.

### Feel spec
State timing targets and staging for ordinary actions, denied input and one major swing.
Describe the reduced-motion response and how the interaction is timed in a replay.

### Accessibility
List supported inputs, safe sizes, focus behaviour, mute/reduced-motion settings and replacement
cues for colour or sound, with the device used for the check.

### DOM contract
Map world, HUD and clickable targets onto the GA selectors and API calls. Confirm that the
visible receiver and the scripted receiver share the action path.

**Thin example:** “Home → game → game over.” It leaves opening input, collision feedback, layout
and the user's ability to recover unspecified.


## World and character bible

### Premise, role, stakes
Locate the game in time and place. State who the player is, why their role controls the core verb,
what can be lost in the world, and how the opening frame shows that.

### World laws
Describe the subject-derived rules and how factions, creatures or the environment respond.
Name relevant rule IDs, what is modelled faithfully and any intentional abstraction.

### Cast
| Role ID | Silhouette at play size | Idle and stressed pose | Behaviour and state change | Player interaction |
| --- | --- | --- | --- | --- |

Give each recurring role a gameplay function and a recognisable shape. Name a relationship that
changes through play and show which tracked event causes the change.

### Environment
Describe landmarks, navigation, and one before/after world state for a major decision. Name the
objects whose wear, movement or absence shows what happened.

**Thin example:** “Chef, guard, merchant” with portraits alone. The cast still needs to be
distinguishable at camera distance and affect what the player does.


## Choose a production workflow

Pick the row for the interaction the player repeats. Write its ID in `ga.json.workflow`.
Read the Markdown and its matching JSON beside the shared contract. Genre
cards describe the player's experience. Workflow IDs name the production evidence that proves
the loop. For a hybrid, use the workflow for the dominant verb and take additional exit checks
from the other genre as needed.

These detailed workflows support existing builds. Pipeline v2 uses the playable slice and adds content as data.
Use the workflow's graybox to prove the smallest complete loop, then give the slice enough
distinct routes, opponents or objectives to earn the hour. Play the between-run or between-stage
progression through to its effect on the next decision. Review the measured content inventory
and several uncoached runs before approving the next pack.

| Workflow ID | Primary game |
| --- | --- |
| strategy-4x | A 4X campaign of discovery, expansion, institutional change, diplomacy and competing victories |
| city-builder | District placement, geography, infrastructure, service failures and city growth |
| rpg | Role, party, quests, encounters and long-term character builds |
| system-sandbox | Circuit or other system simulation, repeatable experiments and phase changes |
| roguelite-run | Seeded runs, branching encounters, builds and reset or carryover |
| turn-strategy | Turn-based tactics, unit counters, readable AI and spatial control |
| action-realtime | Real-time action, FPS, or MOBA roles, movement and contested space |
| tower-defense | Placement, threat waves, counters and an economy between waves |
| management-sim | Resource allocation, stock and flow, operations and recovery |
| branching-story | World actions route or rejoin scenes, with materially different outcomes |
| logic-puzzle | Discrete state puzzles with a reproducible solver |
| platformer | Spatial movement and authored reach margins |
| timing-arcade | Periodic real-time actions scored against a clock or response window |
| fishing | Find water, choose tackle, read a bite and land a catch, from one pond to a fishing career |
| builder-route | Placement and routing, logistics and production chains |
| card-duel | Deck construction, deterministic effect order and counters |
| investigation | Collection and testing of evidence in a place, with competing explanations |

### Genre card routing

Card links point into the [genre library](game-design-genres.md).

| Genre cards | Workflow ID |
| --- | --- |
| [4X](game-design-genres.md) | `strategy-4x` |
| [City builder](game-design-genres.md) | `city-builder` for terrain, services and settlement growth. Use `builder-route` for connected routes and placement. |
| [Story RPG](game-design-genres.md), [action RPG](game-design-genres.md) | `rpg` for quests, character builds and long progression. Use `action-realtime` when movement and combat timing are the dominant risk. |
| [System sandbox](game-design-genres.md) | `system-sandbox` |
| [Roguelite](game-design-genres.md) | `roguelite-run` |
| [Turn-based tactics](game-design-genres.md), [auto-battler](game-design-genres.md) | `turn-strategy` for placement and counters. Include a deterministic resolution replay for auto-battlers. |
| [FPS](game-design-genres.md), [MOBA](game-design-genres.md), [third-person action](game-design-genres.md), [RTS](game-design-genres.md) | `action-realtime` for live positioning, timing and contested space. For RTS also check unit-command latency, economy and counter timing. |
| [Tower defense](game-design-genres.md) | `tower-defense` |
| [Management sim](game-design-genres.md), [survival / crafting](game-design-genres.md) | `management-sim` for stock, flows and scarcity. Use `action-realtime` when physical survival under live pressure is the primary loop. |
| [Branching story](game-design-genres.md) | `branching-story` |
| [Logic puzzle](game-design-genres.md) | `logic-puzzle` |
| [Platformer / metroidvania](game-design-genres.md) | `platformer` |
| [Timing arcade](game-design-genres.md) | `timing-arcade` |
| [Racing](game-design-genres.md), [sports](game-design-genres.md) | `action-realtime` for continuous steering, positioning or contact. Use `timing-arcade` when the core verb is a timed press or release. |
| [Fishing](game-design-genres.md) | `fishing` |
| [Production chain](game-design-genres.md) | `builder-route` for supply networks. Use `management-sim` when allocation dominates. |
| [Card duel](game-design-genres.md) | `card-duel` |
| [Investigation](game-design-genres.md) | `investigation` |


## Real-time action, FPS and MOBA

Prototype the control loop in one arena and tune input, motion and feedback on-device
before multiplying modes or characters. For FPS, test movement, view, engagement spacing and
clear encounter telegraphs. For MOBA, design contested lanes, objective turns, distinct role
priorities and a readable retreat path. A local deterministic match is enough to test a slice
unless the contract calls for network play.

For a racing or sports game, use the same evidence to test continuous movement, contact or
grip, and the effect of control effort on the result. Use a representative sector or match
scenario as the encounter. For an RTS, use a squad-scale encounter to measure command timing,
unit counters, response under resource pressure and the cost of a delayed order.

In `design/action.md`, **Input and movement** gives input map, fixed tick and cancellation.
**Encounter and counterplay** gives contrasting role decisions and response windows.
**Camera and readability** covers occlusion, silhouette, aim/target cue and critical warnings.
**Feel probes** gives sequences to measure input response, contact and comeback indicators.
“Fast and juicy” is too thin.

Store encounters or role matchups in `game/data/matchups.json`. Capture target and observed
times in `design/feel-tuning.json` from real inputs under normal and reduced motion.
Play the same seeded encounter with each role, including a missed action and a response to a
telegraph. If multiplayer ships, exercise latency and rejoin on the target transport before release.


## Narrative game

Drive branches with things the player commits to in the world. Stage the acknowledgment of an
earlier act through changes in a recurring character, object, place or available route.

In `design/branches.md`, **Branch conditions** lists tracked events and route predicates.
**Consequences in the scene** gives the state and staging when routes rejoin or diverge.
**Route replays** gives a reproducible path per ending and for a remembered-variable case.
“Choices have consequences” without a state transition is too thin.

In `design/branch-graph.json`, put the entry scene first, list next IDs, conditions
and effects, and mark at least two routes' endings as terminal. Check every node is reachable
and can reach an ending. Play at least one pair of histories that reach the same scene with
different prior commitments, and verify a visibly different consequence.


## Builder and route logistics

Choose a placement or connector verb with a world preview. Expose the resource flowing through
it and how rerouting changes congestion, demand fulfilment or safety.

In `design/routing.md`, **Placement and flow** gives rules and units. **Bottlenecks and
alternatives** describes a short route and a robust detour, their constraints and costs.
**Route checks** identifies reproducible seeds and measured throughput. “Connect the points
for higher score” with unnamed flow is too thin.

Author nominal and detour runs in `design/route-cases.json`. Run the same load from the same
source to sink along both paths, observe blockages on the map, and measure recovery when
a segment closes. Add resource and map packs as data.


## Card battler

Design a board with inhabiting actors and a world result for each card or ability. Prototype
a full draw, play, resolve and counter cycle with visible opponent intent.

In `design/duel.md`, **Zones and order** gives exact resolution order including ties and
empty piles. **Power budget** explains costs and opportunity costs. **Draw and counterplay**
links the starting pool to credible responses and shuffle behaviour. A deck of themed
fact cards is too thin.

Author `design/deck-list.json` with actual world verbs, effects and counters. Play a seeded
poor draw and a good draw, then verify that the game still presents different meaningful
responses. Add deck and enemy packs as data and check the starting pool after additions.


## City builder

Begin with geography and utility constraints that make two sites meaningfully different.
Build a small settlement from bare terrain through growth, service overload and recovery.
Design district characters, traffic or street activity that makes each state visible.

Write `design/city.md`. **Land and zoning** ties land, height, water and routes to placement.
**Service networks** identifies delivery capacity, coverage and the unit on each budget line.
**Growth and failure** traces a neighbourhood from siting to stress, the readable symptom and
a recovery the player can perform. **City stress cases** declares seeded comparisons and
measures unserved demand. “Build houses to level up the city” is too thin.

Author districts and services in `game/data/`. Record `growth`, `outage` and `recovery`
in `design/city-runs.json` from the built simulation. Use the same map seed for a healthy
and a flawed policy, then restore service through the real layout. Reuse the layout and
service rules in later region packs and check stored city IDs still load.

### Content increments

Use the content pack for map tile coordinates, buildable zones, services, hazards and the policies
that respond to them. Apply the JSON Schema and reference
checks with the Node authoring command before replaying the milestone.


## Fishing

Start at the water with a target the player can observe. Run cast, wait, strike and reel through
landed fish, missed bite or broken line. Changes in depth, season, habitat and bait change which
fish approach and how they fight. Use ripples, line tension and silhouettes to signal the result.

Write `design/fishing.md`. **Water and fish behaviour** ties species to habitats, seasons, depth
and approach cues. **Tackle and timing** explains what the player chooses, the comparable
conditions for different choices and how strike or drag timing affects the catch. **Catch and
collection** describes the staged reveal, the record it adds to the collection, and what makes
the next trip worth taking. A reskinned timing bar with randomly assigned fish is too thin.

Author `game/data/species.json`, `waters.json` and `bait.json`. Reuse the same seed and spot for
a matched and mismatched setup, and capture bite and catch results in `design/catch-cases.json`.
Replay a landed fish, a missed bite and a line break. A standalone minigame can use one pond with
several spots. For a career slice, time reachable trips across waters, seasons and tackle that
change decisions. Show a catch opening a trip with new conditions. Exclude repeated casts whose
only purpose is to fill a quota or run down a timer.


## Investigation

Give the player a place to examine and people whose actions or knowledge can change. Let
conflicting evidence support a mistaken conclusion before a visible new fact overturns it.

In `design/investigation.md`, **Claims and evidence** ties objects to propositions.
**Competing explanations** names the tempting interpretation and what would falsify it.
**Reveal and replay** stages consequences and gives seed or route witnesses. A string of
dialogue questions is too thin.

Author `design/evidence-map.json` with supporting, contradictory and ambiguous relations.
Walk two orders of evidence discovery and confirm that no route resolves via unavailable
information. Check that the first-time player acts on evidence in the scene before reading
any optional record.


## Discrete logic puzzle

Author one small board on which a player can see why a legal move changes the result. At a
number-switch station, changing one connection can exhaust a shared capacity and stop a second
route. Put the affected route and its reading on the board. Make the browser and headless runner
use the same deterministic resolver and let undo restore the whole state, including the RNG.

### Put the completion contract in the package

In `design/puzzle.md`, give the update order, completion predicate, difficulty metric and exact
state that undo restores. Say when two routes count as the same answer. A puzzle can admit several
valid constructions or require exactly one under the stated equivalence.

### Reproduce each beat

Run `node design/solver.mjs` with the documented options and write `design/puzzle-checks.json`.
Include every playable beat, its minimum moves, explored states and number of distinct solutions.
Reject a board with no solution and reject a second solution for a uniqueness-required board.
The production suite reads the generated records. Save the command output and a browser trace
that makes a move, undoes it and makes it again. Compare the restored state and the two results.


## Management sim

Show a work site where people, stock or services move. Expose the scarce resource at its
point of use, then let a policy decision change who is served, delayed or unable to recover.

In `design/management.md`, **Stock and flow** gives the sources, sinks, caps and schedule.
**Policy comparisons** defines the same-seed baseline and plausible misconception.
**Distress and recovery** describes failure onset and the player's levers to recover.
“Earn money by making good decisions” is too thin.

Extend the shared `design/balance.json` with economic sources, sinks and capacities. Record
`baseline`, `misconception` and `stress` simulated runs in `design/economy-runs.json`.
Keep a reproducible command and measured stock, throughput or wait metric. Compare identical
seeds with distinct policies and replay a pressured run until recovery or failure.

### Content increments

Use the content pack for products, price and demand points, staff roles, wages and shift capacity.
Apply the JSON Schema and reference checks with the
Node authoring command before replaying the milestone.


## Platformer

Make one room express the movement fantasy. Use fixed physics ticks and size the critical route
from measured movement, with margin before optional maximum-reach jumps.

In `design/platformer.md`, **Movement contract** includes control mapping, releases, tick
rate and actual movement constants. **Teaching geometry** connects the safe first jump,
pressure and combinations. **Measured reach** records a seeded input sequence and collision
that decides whether the route fits. “Good jumps, more pitfalls” is too thin.

Use `design/jump-tuning.json` to record buffer, coyote window, apex, measured reach and
required gap. Exercise tap and hold, inputs just inside and outside the grace window,
a ceiling collision and a quick retry. Keep the geometry and spawn/exit data for each stage.


## Roguelite

Build a repeatable run through a world. Give two credible build directions, a route fork
with a real trade-off, an outcome, and the next run's opening. Show where a build changes
how the next room plays.

In `design/run.md`, **Run and reset** defines the sequence and inventory reset.
**Generation and fairness** names generation constraints, dead ends and seeded replay.
**Carryover and run variety** maps permanent unlocks, their scope and varied strategies.
“Procedural rooms and permanent upgrades” is too thin.

Capture distinct seeds and both terminal outcomes in `design/seed-sweep.json`. Replay a seed
with different build choices and verify that generation does not change under the same seed
and inputs. Author `game/data/rooms.json` and `game/data/loot.json` with room layout files,
threat tiers, weighted rewards and existing effect IDs. Test a route with a scarce reward and
one with a capped modifier. Land new rooms and rewards as data and retest old seeds for pool
compatibility.


## Role-playing game

Choose a lived role, a place with recurring inhabitants and verbs that drive quests and
encounters. A language RPG could make register, commitments and evidence affect alliances,
access and bargaining. Stage the consequence as an action or change to the world.

Write `design/rpg.md`. **Role and party** describes distinct silhouettes, verbs and
abilities. **Quest and encounter structure** links geography, motives, objectives and response.
**Builds and progression** defines trade-offs, unlock order and two viable builds.
**Consequences and recovery** covers failure, alternate route and retention of prior choices.
A quest log with names and scores alone is too thin.

Author `game/data/archetypes.json`, `quests.json` and `encounters.json`. Graybox one town
or hub, one contested objective and a terminal state. Walk the slice with contrasting builds,
verify arrival and failure for each quest and preserve next-quest access after a setback.
Add quest and encounter packs as data and replay one old build through a world-state change.
At the slice exit, keep the complete, uncoached first-player route record with its elapsed time,
build and start/end conditions. Map later quests, alternate routes and consequences to at least
60 minutes of distinct active play. Count the shared hub route once. Play from the chapter
resolution into a next quest whose access, ally or approach changed.
Show one newly added data-backed quest or encounter reaching its intended outcome and
replay an existing seed to check that its prior outcome still holds.

### Content increments

Use the content pack for regions, NPCs, quest and item progression, and dialogue choices with
language checks and recovery branches. Apply the JSON Schema and
reference checks with the Node authoring command before replaying the milestone.


## Civilization-scale 4X

Choose a whole historical or cultural field and define playable countries, overlapping eras and
region packs in the PRD. A slice should let the player discover, settle, contend, reform and win
through a complete small campaign. Pick one frontier where geography, supply and institutions
produce different viable openings. Use factions and region asymmetry supported by the subject.

Write `design/strategy-4x.md` using these headings. An era list and attack buttons are a thin draft.

- **Era and victory model** explains entry, thresholds, competing victories and counterplay before
  each victory locks in.
- **Civilizations and asymmetry** identifies each slice faction's originating country, geography,
  distinctive decision, opposing response and local character or unit silhouette.
- **Turn order and diplomacy** gives tie order, visibility, information leakage, resource cost and
  a worked pact with consequences if broken.
- **AI and counterplay** names goals, available information, threat priorities and a reproducible
  replay for each opposition policy.
- **Campaign scale** gives the one-playable-civilization-per-country inventory for the scoped
  subject, maps eras to region packs, and reconciles every intended addition with a milestone.

Author `game/data/factions.json`, `techs.json`, `regions.json`, `units.json` and `scenarios.json`
under the same directory. IDs link starting regions and units, tech prerequisites, movement,
counters and beat scenarios. Test a full scenario from each distinct slice faction's opening,
verify tech unlock order, and check one treaty or territorial swing with two different policies.
Show the change on the map with faction motion and an in-world HUD or landmark cue. Land each
later country and region as a data pack, and replay an old region to catch changes in defaults.

### Content increments

Use the content pack for country rosters, region links, research and civic prerequisites, units,
districts, era unlocks and victory thresholds. Apply the JSON Schema
and reference checks with the Node authoring command before replaying the milestone.


## Simulation sandbox

Build a workbench around real objects and repeatable trials. Let the player change a
parameter, launch or probe, then see the consequence in the system. In a circuit sandbox,
components, connections, meters and load changes carry the interaction.

In `design/sandbox.md`, **Model and boundaries** states units, state and intentional
approximations. **Experiment design** defines the stable seed, controls and observables.
**Tipping points** explains thresholds and what changes before and after crossing.
“A realistic sim with sliders” is too thin.

Write `design/parameters.json` with bounded values. Capture tests on both sides of each
investigated threshold in `design/tipping-points.json`, with a single changed parameter
and reproducible seed. Author `game/data/components.json` with existing model IDs, ports and
parameter IDs, then `game/data/experiments.json` with a seeded setup and goal for every beat.
Add a challenge with a new arrangement of the same components and replay both old and new
experiments from reset. Verify extreme settings and disconnected ports before expanding the kit.

### Content increments

Use the content pack for model parts, unit-bearing parameters, supported assemblies and contract
goals and budgets. Apply the JSON Schema and reference
checks with the Node authoring command before replaying the milestone.


## Timing arcade

Prototype one periodic verb before scaling patterns. Give the player timing cues in
the world and visible differences for early, on-time and late actions.

In `design/timing.md`, **Input and clock** describes the clock, pause and error handling.
**Timing and pressure** names the patterns and how they intensify. **Feel probes** gives actual
press times, response windows, local feedback and a reduced-motion check.
“A rhythm game with combos” is too thin.

Fill `design/feel-tuning.json` for the common, denied, and decisive actions. Play against
fixed inputs just on either side of the scoring boundaries. Check that pause and fast mode
do not move the model's judgement clock. Add new timing patterns as data.


## Tower defense

Start with a spatial choice on a lane map, threat telegraphs and real costs. Show the enemy
flow in the scene and stage leak or wave-clear feedback at the defended landmark.

In `design/defense.md`, **Lane and placement** specifies the map, build nodes, ranges and
sight limits. **Waves and telegraphs** gives escalation, leads and spawn spacing.
**Counter matrix** links tower roles to threats. **Economy and recovery** prices purchases,
sinks, and recovery after a leak. A rising count and rows called wave one and wave two are
too thin.

Store tower and wave data in `game/data/towers.json` and `waves.json`. Play each wave's
intended counter and a plausible weak placement, verify regular and reduced-motion tells,
and compare equal-budget layouts. Change one encounter parameter at a time before baking
wave packs. Recheck an earlier lane after adding new content.


## Turn-based tactics

Start with one readable board where movement, reach and order change the result. Telegraph
intent through facing, landmarks or silhouettes, and preview the consequence of a move near
the affected tile.

In `design/strategy.md`, **Turn order and visibility** defines activation, reveal and
resolution. **AI notes** gives priorities, legal information and decision traces.
**Counterplay and first-turn bias** specifies at least two unit roles, responses and a mirrored
scenario. A unit roster with attack ratings alone is too thin.

Author `design/units.json` with costs, moves, ranges and roster-linked counters. Test the same
encounter from each side, including ties and blocked movement. Add unit and scenario packs
under stable IDs and rerun a baseline match when the roster changes.

For an auto-battler, the player turn covers the draft and formation. Record the deterministic
resolution trace of that formation and the rival's priorities. Then mirror the encounter and
test what a changed formation or purchase does to the result.
