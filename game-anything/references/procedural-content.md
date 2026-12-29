# Procedural content

## Test reachability with the real costs

Construct a viable underlying situation before placing uncertain branches. For a lock puzzle a connected map may still strand the player. Explore position together with keys held, doors opened and one-way changes. For clues, generate the solution first and count solutions consistent with all revealed facts.

Separate rule randomness from decoration. Keep stable iteration order and save the seed with generator version. Bound regeneration and keep a known valid fallback. Replay the smallest failing seed with the same moves.

Compare outcomes across seeds. Count repeated layouts, first meaningful choices and solution lengths. Swapping textures across the same route creates visual variety without changing the strategy.

### Further reading

content as data

Procedural content


## Procedural content

Start from one authored level, route or case that already plays well. Identify the decision that should
survive across seeds and two variables that may change it. In a canal routing game every map offers a
short route with a narrow lock and a longer route that fits the largest load. Vary the distance and
traffic where the resulting choice is visible. Use [level design](level-design.md) to pace the
beats and keep a known playable reference case.

### 1. Generate and validate plain data

Give the generator an identity and version and record its input descriptor. With
`rules.env.task`
use the supplied seeded random source. Run the same generator and authored tables in the shared runtime.
Keep render calls, ambient effects, locale and wall-clock time outside generation. Give IDs and iteration
stable order. Keep split membership out of gameplay and protect hidden specs from observation and UI.
If the package compiles authored JSON into rules, run its data build `--check` when that data changes.

1. Place the required beats and their dependencies. For a spatial level, build the start-to-goal route
   with its locks and resources, then add branches and dress the layout. For a card or case generator,
   select a legal underlying situation first and derive the available evidence and distractors from it.
2. Validate the generated result against the actual moves and costs. Flood-fill checks simple
   connectivity. A one-use key, consumable fuel or irreversible door needs reachability over position
   **and** relevant inventory, budget and flags. In timed play, include the time bound. A search cap
   reached without a solution is unknown. Log it separately and reject that candidate.
3. Start with at most eight deterministic attempts per episode. Use the same sequence from the same
   descriptor after reset. After exhaustion, use a versioned, prevalidated fallback if it fits that
   scenario and difficulty. Record fallback frequency and test the fallback on purpose. When no valid
   fallback exists, report the seed and failure with the reason.
4. Run one solver witness through the **shipped** rules from the generated start to a terminal result.
   Record the action sequence, final verifier outcome and seed. Keep solved routes and witnesses in QA.

| Invariant | Test |
| --- | --- |
| The first intended move is possible | Check spawn clearance and the initial legal mask |
| A gate can open in the right order | Start the search from the actual empty inventory and look for the required key or resource before each gate |
| Each route affects play | Compare travel cost and consequences for both routes from a matched setup using rule transitions |
| A deciding rule changes the result | Replay the same seed and actions with the original and altered rule. Assert the expected outcome difference. |

### 2. Sweep seeds and inspect variation

Try 32 fixed train seeds spanning scenarios and tiers while building. Record descriptor, generator
version, candidate attempts, invariant result, solve length or pressure at a checkpoint, and elapsed
generation time. Before changing the generator version for release, run a broader sweep. For a fast
generator start with 256 fresh descriptors stratified across tiers and scenarios. Report denominators,
invariant failures, timeouts, fallback share and median/95th-percentile cost. Under independent,
identically distributed draws, zero failures in 256 gives a one-sided 95% upper bound of about 1.2%.
Report stratified sweeps by stratum. Keep a first failure, slowest case, and each fallback as named
regressions.

Check variation on decision-relevant features, such as number of viable routes and difference in
travel time. Distinct art, IDs and rotations can leave the exact same puzzle. Keep a stable showcase
seed for visual review. Play a median case, a pressure extreme and a fallback with normal controls.
Give the reviewer frames from the actual build, including the busiest generated layout.

### Checks

```sh
ga content check "$game"
ga validate "$game" --only env,determinism
ga arena "$game" --split heldout --n 64 --policies informed,random
```

Set `game` to the package directory. Use `content check` for supported authored inputs such as level
plans and content packs. It checks the files and the environment suite samples tasks and replay parity.
Keep the generator's invariant and seed sweep as a package-local check. The arena measures outcomes on
sampled tasks. Use the same scenario and tier for comparisons and rerun on fresh held-out evaluation
seeds after tuning.


## Content as data

Write the rules once and use them to play each new JSON row. Start with one normal case, one cheap mistake and a visible result. Add a second case by changing only JSON and locale strings, then play it before authoring a batch.

### Files and IDs

For cases and cards, use a versioned object with one array per table and relationships by ID. The engine-specific tables can already live in a single `rules.json`. Keep that layout if it admits new rows without switch statements. New mechanics need executable rules and a new effect or constraint type, while new instances of a supported mechanic should need data only. Use the existing pack format when a supported genre already has one.

Keep IDs stable across languages, array reordering and visual revisions. Keep all selection weights positive and finite, validate the range and unit of every numeric field, and reject duplicate IDs, unknown references and effects with missing parameters during the data build. An opening list and weighted pools can reference the same case IDs. Keep random selection seeded and use a deliberate ordering for pool draws. Preserve legacy IDs or write an explicit save and replay migration when replacing them.

The shipped browser and headless runner must use the same rule inputs. Use the package's `build-rules.mjs` to embed validated JSON in `game/rules.js` for the VM, as described by the game API. Make `--check` compare expected and shipped bytes without writing. Keep train and held-out selections disjoint and hidden future rows out of observations. Test a known winning route and its tempting failure against the terminal verifier. A structurally valid route can still fail its actual time, budget, load, or sequencing constraints.

Here are two package-specific data rows. The workshop resolves `recipeId` and spends turns on actual station operations. The card game resolves `block` from its supported effects and adds two block when the card is played. A second ticket or card can use the same fields and handlers.

```json
{"version":1,"cases":[{"id":"tube-repair","titleKey":"case.tube-repair","ruleIds":["K1"],"recipeId":"patch-and-fit","goal":{"completedTickets":1,"deadlineTurns":4}}]}
```

```json
{"version":1,"cards":[{"id":"brace","nameKey":"card.brace.name","descriptionKey":"card.brace.description","cost":1,"effect":{"id":"block","amount":2},"rewardPools":["workbench"]}]}
```

### Playable route catalog

Use this format when the level has an authored route graph. It models a route at the scale of rooms, stations, landings or stages. World geometry and family-specific parameters can live in their own tables keyed by level or point ID.

```json
{
  "version": 1,
  "kind": "level-catalog",
  "levels": [
    {
      "id": "lookout-run",
      "kind": "teach",
      "titleKey": "lookoutTitle",
      "goalKey": "lookoutGoal",
      "intendedDifficulty": 1,
      "newConcepts": ["Follow a marked trail"],
      "optional": false,
      "start": "trailhead",
      "goal": "lookout",
      "nodes": [
        { "id": "trailhead", "x": 1, "y": 3 },
        { "id": "lookout", "x": 6, "y": 1 }
      ],
      "links": [{ "from": "trailhead", "to": "lookout" }]
    }
  ]
}
```

Ridge Dispatch reads its catalog on startup. Its preview and direct browser entry share `walk`, `destinations` and `reset`. Start at the trailhead, turn at the switchback and deliver the parcel to the lookout.

### Previewing an unsaved route

The editor opens the live browser entry with `?editor=1&lang=<locale>`. An editor-aware game can load the draft in memory through the existing version-1 `postMessage` channel.

| Direction | Message | What to do |
|---|---|---|
| Editor → game | `{type: "ga-editor:hello", version: 1}` | Accept messages only inside the editor preview and from the parent on the expected loopback origin. Remember that origin after the handshake. |
| Game → editor | `{type: "ga-editor:ready", version: 1, picks: [], drafts: ["level-catalog"]}` | Advertise draft support after the real gameplay renderer and rules can reset from the catalog. Keep `picks` if the game already supports tile or character placement. |
| Editor → game | `{type: "ga-editor:test", version: 1, request, path, catalog, level}` | `path` is the edited package-relative file. Check that this path is an accepted catalog input. Find the requested level ID in the validated catalog and start the normal gameplay loop with it in memory. |
| Game → editor | `{type: "ga-editor:test-ready", version: 1, request}` | Echo that request to the verified origin once the preview has reset and can take input. |

See the trail preview for the exchange. Existing games still open their saved build in the same preview. On those builds, save the changes, run the package's data build if needed and reload. The existing live-placement handshake uses `ga-editor:mode` and `ga-editor:pick` with either `point: {x,y}` for tiles or `point: {region}` for characters.

Give every route connector a durable DOM ID. Redraw the route behind it and use Tab to verify focus survives both a connection and its undo.

### Template integration

| Template | Current input | Where to add a JSON content seam |
|---|---|---|
| Room management | `recipes` are pairs of station indices. The opening takes the first three and future tickets draw from the pool. The rules finish a ticket after two steps. | Use stable case and recipe IDs, an explicit opening queue and weighted shift pools. Put order deadlines and station loads in a case row. Preserve the two-step contract or generalize completion to the actual recipe length in both runtimes. |
| Card roguelite | Four fixed action slots and a four-way counter table. The opening intent order is fixed in source and later encounters are generated. | Put intent sequences and reward pools in encounter rows and put card effects in card rows. Keep actions as hand slots and resolve a card ID from the current hand. Extend the observation view to describe available cards without leaking future draws. |
| Builder sandbox | The rules generate boards with fixed row indices and `length`. Two material types are applied by the existing placement actions. | Give contracts authored boards, start and finish IDs, budget and load constraints. Translate route graph points to the builder's live geometry before applying edits. Reuse the actual load and budget test and make any JSON-only variation pass it. |

For a family that adopts the route map, wire the draft handshake into the existing shell and reuse the level setup function in both normal and draft play. A package can use data-driven cases or cards without adding a route graph. Prove the seam by adding one row and one fixed-seed acceptance replay per adopted family.
