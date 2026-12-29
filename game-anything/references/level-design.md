# Level design

## Separate learning from endurance

Find the smallest skill the next situation assumes. Give the player a readable place to try it. Change one condition to test transfer, then combine demands when the combination itself is interesting. Repeating an identical solution with less time mostly tests execution.

Trace the safe route and what a tempting detour costs. A locked shortcut teaches navigation only if the player can recognize the place when they return. Compare sightlines in both directions. A threat just beyond a forced camera cut gives no opportunity to prepare.

Count new demands and recovery time separately. A quiet planning interval can carry a hard decision. Measure the time from an error to the next useful attempt, including repeated travel and dialogue. Difficulty and retries.

Players pass the lesson and stall at the next encounter

### Further reading

difficulty · encounter patterns · levels · pacing · spatial

Encounter planning, content data and the level editor

### Replay the old policy

Hold the player's reasoning fixed across situations, even when coordinates change. Compare a safe and a risky line before and after the new constraint. Record the cue, what is lost, the recovery option and which choice you would now make. In a routing puzzle, vary the destination or the order in which switches close. In a race, a wet bend can favor braking early while a dry passing lane rewards carrying speed. A longer route to the same solution or a missed coordinate alone provides no evidence of a new decision.

When controls stay comparable, compare_routes accepts two setups and two routes. Each setup is a sequence of ordinary inputs from the opening. Both routes run after each setup. Check that both situations were reached. Inspect the frames for the contrast even if the published outcomes differ.

### Test the old solution, including shortcuts

Keep the old goal configuration and try to reconstruct it from each new start. Also try the same reasoning with controls remapped. A fresh layout can defeat recorded coordinates while rewarding the identical plan. For discrete levels, compare the sets of successful configurations where practical. A common solution invites a memorization test. Disjoint sets still allow trivial one-move answers.

In a rescue game, first teach the player to open a sluice and float a raft. Next, show that opening it strands a second passenger. Compare boarding first with opening first, including the cost of the return trip. Then test the last legal move, recovery after a wrong commitment and a restart at the new checkpoint. Show where and why the old plan starts losing value.

When a game can identify a winning configuration, publish a stable solutionKey with the won state and numeric level. Derive it from meaningful choices in the actual rules. Exclude the level number, elapsed time and cosmetic changes. A repeated key is a reason to investigate. Distinct keys alone cannot demonstrate depth.

### Change the value of a choice

Give the first encounter a forgiving route. In the next, change one visible constraint so an overlooked plan earns something useful. In the last, let an earlier commitment affect what the player can afford. A blocked path can teach a rule but only tests compliance when it leaves one legal click. Test whether the player can adapt in two ways. Keep the best short encounter when another stage only repeats instructions.

Separate navigation clicks from gameplay in the test record. Try a mistake, pay for recovery, and verify the restored position and remaining allowance. A closed dialog alone does not prove recovery.

### Vary the question across encounters

Sketch the likely action sequence with the artwork hidden. In the next encounter change what the player must predict. An early commitment could remove a rescue option later. A reserve kept for that rescue could cost a bonus now. Carry one visible consequence across the boundary. Give the player a chance to exploit the new situation before adding pressure. Keep inputs stable.

Test a single repeated move with one emergency switch and an alternating pair. Record the final payout compared with a deliberate plan. A cheap survival route can be good accessibility if planning earns a genuinely different outcome. Avoid an extra confirmation, a moving button or a forced interlude to defeat a test. Check the blind player's reasons before claiming variety.


## Level and encounter design

Start from the role, verb and stakes in [activity first](game-design.md). Choose a real domain rule that changes how the player acts. Put a clear goal and a safe first attempt in the scene. The first level can say which object to touch and what the action does. Let the player discover why a choice works through the world's response.

1. **Choose a first level and a finale.** Copy the structure of a pattern for the game's family from Encounter patterns. Name what the player can do, their likely mistake, the feedback, and the outcome the rule actually decides. In the opening, introduce one idea and give the player an immediate retry or undo. Make the core action possible within 30 seconds.
2. **Build the middle from a variation, a twist and a combination.** Change one condition at a time at first. Give the player a breather after a peak, then put previously seen mechanics together in the finale. Put mastery off the main route and give it a reason to exist. Use the family reference to pick one pressure knob and a reward schedule.
3. **Put repeatable content in JSON.** Follow Content as data for stable IDs, translation keys, deterministic compilation and runtime verification. Keep the planned beats in `design/levels.json`. Report the active beat with `window.__GA__.phase()` and resolve the displayed goal from the active locale table. Put playable routes, cases and cards in `game/data/`.
4. **Play the first minute and the result before tuning.** Watch a newcomer try a normal build without coaching. Record time to first intended action, the first confusion or retry, and whether the player can explain the result. Replay fixed seeds and log clear rates, time in each beat or pressure at checkpoints, and choices across viable builds. Change the scene, order or rule feedback when a numeric adjustment would leave the confusion intact.

For the current beat schema and existing diagnostics, use Level plan and measurement. Start with `teach` at difficulty 1 or 2. Introduce no more than two concepts in a later beat, put dependencies before first use, and complete the planned duration. A persistent campaign can measure turn pressure instead of discrete beat losses. Keep diagnostics internal to the six player-facing checks.

Read spatial design for routes and sightlines, difficulty for measurement and seed selection, balance and economy for rewards and dominant options, and playtest review for repair. Beats and skill atoms helps when a domain rule needs several actions before the player can use it. Pacing has timing worksheets for longer runs.

### Edit and test

From the repo root, try the Ridge Dispatch demo with
`npx --no-install ga edit "$(npx --no-install ga where)/integrations/skills/ga-level-design/examples/ridge-dispatch"`. Open the printed
address, choose **Playable levels**, then use **Test draft** to walk the route in the preview.

Run `npx --no-install ga edit <game-dir>` and open its loopback URL. In **Playable levels**, select a level and place points on the route map. Select a point and choose **Connect path** to create a one-way link. Select the points that mark the start and finish. The editor shows how to repair broken routes and early difficulty steps. **Test draft** runs the working copy in a game that supports draft play. Move through the actual game to the result before using **Review changes** and **Save file**. The language menu changes the editor and game preview while preserving your edits.

In **Level plan**, edit beats and turn-pressure checkpoints. **Measure draft** runs the existing difficulty check against the draft plan and the current playable build. After saving content compiled into the game, run the game's data build and reload the preview. `npx --no-install ga content check <game-dir>` checks the same documents without opening the editor.


## Balance and economy

Balance is what a systems designer owns: the numbers and flows that decide whether the
interesting choices really are choices. **Account for how the long-run returns depend on
the domain rules and quantify the cost of shortcuts.**

### 1. Internal economy: sources, sinks, converters

Adams and Dormans (*Game Mechanics: Advanced Game Design*, 2012, ch. 4 "Internal Economy",
ch. 5 "Machinations", ch. 9 "Building Economies") model a game's resources as flows between
nodes. The main Machinations node types are **sources** (create resources), **pools** (hold
them), **drains** (remove them for good, the usual "sink"), **converters** (turn one resource
into another), **traders** (move resources between owners) and **gates** (redistribute flow by
probability or condition). The feedback structures these diagrams expose largely determine how
the game behaves over time.

Do this for every game with a resource:

1. List every resource the player can see (money, cash, confidence, time, health, actions per
   turn, cards).
2. For each one, list its sources, sinks and converters, with the rate per turn or day at the
   start, middle and end of the game. Put the table in `design.md`.
3. Mark the feedback loops:
   - **positive** (more → more): compounding, snowballing. It creates excitement and decides
     games early. Brake it (caps, rising costs, diminishing returns) or the lame-duck phase
     appears.
   - **negative** (more → less): catch-up and stability. Too much, and good play stops
     mattering (rubber-banding).
4. Tie each knowledge rule to a flow. The misconception should be a policy that *looks* like a
   source but is a drain over time (high deposit rates bring cash in but drain capital every
   night), or a source that *looks* safe but has a delayed drain (risky loans).
5. Check the steady state: with informed play, does each resource stay in a range where
   decisions still matter? A resource that only grows stops being a constraint by mid-game and
   the game goes slack. A resource that only shrinks makes the end feel like a death march.

Hunicke and Chapman's Hamlet (2004) frames difficulty itself as supply and demand of inventory
(health, ammunition). Tuning supply against demand is the economy designer's main difficulty
lever, and it is visible to the player as abundance or scarcity.

### 2. Cost curves

In transitive systems, where some options are simply stronger, balance comes from cost: stronger
options cost more. Schreiber and Romero’s *Game Balance* (CRC Press, 2021, chapter
“Transitive Mechanics and Cost Curves”) describes the method. Express every option’s benefits and
costs in one currency, fit the curve that maps benefit to cost, and look for options above it
(undercosted, overpowered) or below it (overcosted, dead). The curve's shape sets the pacing. A
rising curve rewards saving for later, and a flat or falling one rewards acting early. An option
that offers a choice of benefit X or Y should cost more than X alone or Y alone.

When comparing policies:

- Put the rule-relevant options on the curve with their **true long-run value**, including
  expected losses (EL = PD × LGD in the bank example). The misconception option should sit
  *above* the naive curve, so it looks cheap, and *below* the true curve, so it really costs.
  Trace the gap to the state transition that creates it.
- Every non-misconception option should be on or near the true curve. An option far below it
  is dead content. An option far above it is a dominant strategy.
- For intransitive sets (rock-paper-scissors counters, unit types), check the payoff matrix:
  every option must be the best reply to something the game actually presents.

### 3. Dominant strategies and restricted play

A *dominant strategy* wins regardless of circumstances, so it removes decisions. In a learning
game the worst case is a dominant strategy that ignores the rule, such as always declining
every loan, always holding maximum cash, or spamming one action.

Jaffe et al. (AIIDE 2012, "Evaluating Competitive Game Balance with Restricted Play"; expanded
in Jaffe's 2013 PhD thesis, ch. 4) give the method. To measure how much some dynamic matters,
measure the win rate of an agent that is *restricted* from it, playing against (or, in our
single-player case, compared with) an unrestricted agent of similar skill. Their catalogue of
restrictions maps directly onto checks we can run with `ga` agents:

| Restriction (Jaffe) | Question | Our check |
|---------------------|----------|-----------|
| an action must be used the first *k* times it is available | is that action too strong? | **mono policy**: always pick action type *T* when legal. Win rate must be < 50 % (gate), target < 25 % |
| an action may never be used (or ≤ *k* times) | does that action matter at all? | **ablate an action type**: informed agent forbidden *T*. If its win rate barely drops (< 10 points), *T* is dead or redundant |
| search depth ≤ *k* (random → greedy → deeper) | how much long-term planning is needed? | **skill ladder**: random, depth-1 greedy and informed. Delayed payoffs should leave greedy play below informed play |
| bonus for states near the end | is the outcome known long before the end (lame duck)? | **decided-at**: how early `progress()` predicts the result |
| low-entropy play (few distinct moves) | does unpredictability matter? | mostly for opponents; rarely relevant here |
| treat some win states as losses | are multiple win paths real? | for games with alternative wins |

Our version of restricted play adds one restriction Jaffe did not need: the **misconception
agent** (the `groundTruth` gate), which is restricted to act out a wrong belief whenever it can.
That is restricted play used as a learning measure.

Thresholds and their reasoning are in `levels-json-and-gates.md`. Design guidance:

- If the mono policy for some action type wins often, the action is undercosted or its
  counter-pressure never comes. Add the situation where spamming it fails (the run that
  punishes zero reserves, the customer who needs a loan), rather than nerfing the number.
- If *never use T* barely hurts, either cut *T* or give it a situation where it is the best
  reply.
- If greedy depth-1 play wins nearly as often as informed play, the rule has no delayed
  consequence. Revisit the knowledge → mechanic table.

### 4. Randomness: input, not output

Input randomness gives the player information before a decision, such as a new map, face-up
market or customer queue. Output randomness changes the result after the player commits, such
as a roll to hit. The less time the player has to respond to a random event, the harder it is to
connect the outcome to their decision.

Make it possible to attribute an outcome to the decision and to the risk implied by it. Treat
a single random outcome as one draw from a visible range. Rules:

- Deal randomness before the decision: who walks in, which clue is available, what the weather
  forecast says.
- When an outcome must be probabilistic because the rule is about probability (default risk),
  show the odds before the choice, and judge the player over many draws, not one. Twelve loans
  with a visible default rate teach expected value, and one coin flip teaches nothing.
- Cap the variance of any single draw so that no one roll can end a run that was played well.
  Check it: the informed agent's losses should not cluster on single unlucky events. Read the
  seeds it lost on and see what killed it.
- Never let randomness touch the knowledge rule's verdict. The misconception loses
  deterministically or with high, visible probability, every time.
- All randomness comes from the seeded RNG (the `determinism` gate).

### 5. Balance review numbers (ours)

| Check | Healthy | Smell |
|-------|---------|-------|
| informed win rate | 60–85 % | > 95 %: no tension. < 60 %: fails `outcome` |
| best mono policy | < 25 % | ≥ 50 %: fails the gate |
| misconception agents | ≥ 30 points below informed (`groundTruth` gate) | close to informed: the rule does not decide |
| depth-1 greedy | ≥ 20 points below informed | close to informed: no planning needed |
| ablating any core action type | ≥ 10 points drop | ~0: dead action |
| informed losses caused by a single random event | < 20 % of its losses | high: output randomness decides |
| resource ranges at mid-game | each limiting resource binds in ≥ 1 decision per beat | never binds: slack |


## Beats and skill atoms

How to turn the knowledge map into an ordered sequence of beats that teaches by play.

### 1. Skill atoms: the unit of learning

A *skill atom* is one learning loop: the player
**acts**, the game **simulates** the result, the game shows **feedback**, and the player updates
a **mental model** of how the world works. Once the model is right and the player can apply it
without effort, the atom is *mastered*, and repeating it stops being interesting. Atoms form a
directed graph, the *skill chain*: you cannot learn "time the loan so cash covers Friday's
withdrawals" until you have learned "approving a loan takes cash out of the vault".

How we use it:

| Knowledge map | Skill-atom view |
|---------------|-----------------|
| rule `K` (skill) | 1–3 atoms: the basic use, the use under pressure, the use combined with another rule |
| `misconception` of `K` | the wrong model the player brings. The atom must let the player act on it and see it fail |
| `dependsOn` | edges of the skill chain |
| controls, UI verbs, resources | atoms too: "drag a piece", "read the vault meter" |
| `newConcepts` in a beat | the atoms that first appear in that beat |

Write the chain as a small table in `design.md`:

```
atom            | action                | world answers              | feedback seen             | model learned           | needs
A1 serve        | click the customer    | coins move in or out       | vault stack grows/shrinks | the vault is the cash   | -
A2 lend         | approve a loan        | coins leave, a card appears| vault drops, loan board   | lending uses cash       | A1
A3 reserve (K1) | keep vault ≥ line     | tomorrow's withdrawals paid| queue served / blocked    | liquidity ≠ solvency    | A1 A2
```

An atom with no visible feedback cell cannot be learned. Fix the feedback first, because no beat
order can rescue it.

### 2. Beat kinds and what each one is for

| kind | job | new concepts | misconception | stakes | typical intendedDifficulty |
|------|-----|--------------|---------------|--------|----------------------------|
| `teach` | show one atom in isolation and let the player find it by doing | 1 (≤ 2) | present and cheap to try, so failing teaches | low: failure costs seconds | 1–2 |
| `practise` | repetition with variation until the atom is automatic | 0–1 (a variation) | present, mildly costly | medium | 2–3 |
| `test` | the atom under pressure, with no help | 0 | tempting: it looks better in the short run | real | 3–4 |
| `twist` | the atom combines with another rule, or the familiar situation turns around | 0–1 (the twist itself) | an old correct habit becomes the trap | real | 3–4 |
| `rest` | release after a peak; consolidate; show the payoff; quietly foreshadow the next idea | 0 (may *preview* one) | absent or harmless | low | 1–2 |
| `climax` | every skill rule at once, at the session's highest stakes | 0 | all misconceptions available | highest | 4–5 |

Rules of thumb (ours, from the sources below; calibrate per game):

- **One idea at a time.** Open each new skill with a simple puzzle, give room to practise and combine it, and raise
  difficulty until the next skill arrives. Lower the pressure when you introduce that new skill.
  The gate allows two new concepts because a control and the rule it carries
  sometimes have to arrive together (for example "dial" and "deposit cost").
- **Teach by contrast, not by instruction.** In a teach beat the wrong option exists, and
  trying it costs little and shows why it fails. A teach beat without the misconception option
  only teaches a button.
- **Practise needs variation, not repetition.** Change one surface feature at a time (amount,
  position, timing, which customer) so the player generalises the rule instead of memorising a
  setting.
- **Test means the player is alone.** No hint, no new concept. Make the misconception
  attractive in the short term: a myopic (1-step greedy) policy should pick the `K:violate`
  action when it is offered. See the temptation metric in `levels-json-and-gates.md`.
- **Twist builds on mastery.** Reuse an atom the player already owns, in a situation where the
  habit it formed is wrong, or where two rules pull in opposite directions.
- **Rest is part of the design.** It is where the player notices what they learned. Show the
  payoff (the healthy vault, the calm queue), and drop a hint of what comes next.

### 3. Kishōtenketsu inside a beat group

Build a level around one mechanic in four movements. The mechanic is
**introduced** safely, **developed** so the player grows the skill, **twisted** so the player
sees it differently, and finally **concluded** with a test or flourish that uses everything.
The structure comes from the four-part *ki-shō-ten-ketsu* form of East Asian poetry and comics.
The key idea is that the surprise comes from the twist, not from conflict escalation alone.

Map it onto our beat kinds for each rule, or for each group of 3–5 beats:

| Kishōtenketsu | Our beats |
|---------------|-----------|
| ki (introduce) | `teach` |
| shō (develop) | `practise` |
| ten (twist) | `twist` (or a `test` that reframes) |
| ketsu (conclude) | `test`, or the `climax` for the last group |

A whole 15–20 minute game is then 2–4 such groups in a row, separated by `rest` beats, with the
final group's conclusion as the `climax`. Inside one beat the same four movements can still
shape the moment-to-moment content (the first customer is easy, the third is the variation).

### 4. From `dependsOn` to beat order

1. Topologically sort the skill rules by `dependsOn`. Break ties by putting first the rule whose
   misconception is easiest to show.
2. For each rule in that order, place a `teach` beat. A rule with no dependents and a simple
   atom may be taught inside a `practise` beat of an earlier rule as its one new concept.
3. Interleave: after a rule's teach and practise, start teaching the next rule before testing the
   first one. Spaced, mixed practice keeps earlier rules alive. A beat may exercise several
   `rules` while introducing only one new concept.
4. Place the first `test` of a rule at least one beat after its teach beat. Place a `twist` only
   after both rules it combines have been practised.
5. Add a `rest` after every peak with intendedDifficulty ≥ 4, except the final climax, which
   ends the game.
6. Put the `climax` last or second to last (a short coda or recap may follow as `rest`).
7. Check: every skill rule appears in ≥ 2 beats and in at least one of test, twist or climax.
   Fact rules (`kind: "fact"`) may appear once, inside the beat where they matter.

Validity conditions (the structural part of the gates):

- For every rule `K` and every beat `b` that lists `K`, each rule in `K.dependsOn` appears in
  some beat at or before `b`.
- The first beat that lists `K` has `kind` `teach` or `practise`.
- No beat lists more than 2 `newConcepts`. Each concept string is introduced only once in the
  whole plan.

### 5. Naming new concepts

`newConcepts` are short noun phrases a player would use: "deposit-rate dial", "borrower
clues", "central bank window". Count as separate concepts: a control, a resource or meter, an
entity type with its own behaviour, a rule of the world, a win/lose condition. Do not count:
cosmetic variants, a larger number of something already known, flavour text.

If a beat needs three new concepts, split it. Two beats of 60 seconds that each introduce one
concept play better than one 2-minute beat that introduces three.


## Content as data

Write the rules once and use them to play each new JSON row. Start with one normal case, one cheap mistake and a visible result. Add a second case by changing only JSON and locale strings, then play it before authoring a batch.

### Files and IDs

| File | What belongs there | What reads it |
|---|---|---|
| `design/levels.json` | Planned beat IDs, rule IDs, new ideas, expected difficulty and the time or turn-pressure plan | Existing difficulty and onboarding diagnostics. A running game reports the current beat with `window.__GA__.phase()`. |
| `game/data/levels.json` | Playable map routes when points and directed links fit the game | The game's rules and renderer. The editor and `ga content check` recognize the catalog below. |
| `game/data/cases.json` | Authored jobs, encounters or contracts. Each row has an ID, an initial situation, applicable rule and asset IDs, goal parameters and a locale key. | A package-local validator and the rules' seeded selector. |
| `game/data/cards.json` | Card rows with stable ID, name and description keys, cost, effect ID and parameters, and reward-pool membership | A package-local validator, rules that dispatch to supported effects, and the hand renderer. |
| `game/i18n/{en,zh-CN}.json` | Display names, goals, choices, outcomes, and accessibility labels keyed by content ID | Browser UI and any tool that displays that copy. |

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

- Use lowercase slug IDs. Each point is on an 8 × 5 integer grid using zero-based coordinates. A square holds one point. Add two directed links where movement is legal both ways. Start and goal are distinct existing points, and the goal needs at least one directed path from the start.
- Array order is the campaign order. The first required level is `teach` and difficulty 1 or 2. Playable levels use the same type names as the beat plan. The first two required levels and any `teach` level introduce at most one idea. Later levels can introduce up to two. Leave `newConcepts` empty where the game reuses known ideas. Increase required difficulty by at most two bands per step and use easier steps for breathers. Optional rows sit outside this mainline comparison.
- The editor discovers the default file. If `ga.json.editor.contentPacks` is set, include the catalog in that list of package-relative JSON paths under `game/data/`. Existing production packs can be listed alongside it. The standalone check can also run on a single catalog with `node harness/cli/lib/content.mjs lint <file>`.
- `ga content check` checks the graph, the difficulty sequence and early idea count. Run the normal i18n check for displayed copy and the rules verifier or solver for actual play. Verify a deliberate dead end gives feedback or an affordable retry.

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

The three genre templates compile `game/data/rules.json` with `game/data/environment.source.txt` and `game/data/domain.source.txt`. Preserve that shared browser and headless build. Their generated `design/levels.json` phase IDs must still match `phase()`. Their current runtime uses fixed phase boundaries. Adding a row to the plan alone adds no playable encounter.

| Template | Current input | Where to add a JSON content seam |
|---|---|---|
| Room management | `recipes` are pairs of station indices. The opening takes the first three and future tickets draw from the pool. The rules finish a ticket after two steps. | Use stable case and recipe IDs, an explicit opening queue and weighted shift pools. Put order deadlines and station loads in a case row. Preserve the two-step contract or generalize completion to the actual recipe length in both runtimes. |
| Card roguelite | Four fixed action slots and a four-way counter table. The opening intent order is fixed in source and later encounters are generated. | Put intent sequences and reward pools in encounter rows and put card effects in card rows. Keep actions as hand slots and resolve a card ID from the current hand. Extend the observation view to describe available cards without leaking future draws. |
| Builder sandbox | The rules generate boards with fixed row indices and `length`. Two material types are applied by the existing placement actions. | Give contracts authored boards, start and finish IDs, budget and load constraints. Translate route graph points to the builder's live geometry before applying edits. Reuse the actual load and budget test and make any JSON-only variation pass it. |

For a family that adopts the route map, wire the draft handshake into the existing shell and reuse the level setup function in both normal and draft play. A package can use data-driven cases or cards without adding a route graph. Prove the seam by adding one row and one fixed-seed acceptance replay per adopted family.


## Difficulty

### 1. Flow channel: challenge against skill

Csikszentmihalyi (*Flow*, 1990, ch. 4 "The Conditions of Flow") describes optimal experience as
a balance between the challenge of an activity and the person's skill. Too much challenge for
the skill produces anxiety, and too little produces boredom. Flow sits in a channel between the
two. Because skill grows with practice, the challenge has to grow too, or the player drifts into
boredom.

Chen (CACM 2007, "Flow in Games (and Everything Else)") brings this to games:

- The listed components of flow include a challenging activity requiring skill, clear goals,
  and direct, immediate feedback. Those three are the ones a level designer controls directly.
- Different players have different flow zones (novice vs. hardcore). A single static curve
  keeps the typical player in flow and loses both ends.
- The answer is not to pile on menus of choices. Embed the choice of challenge in the core
  activity, the way a surfer chooses which wave to ride.

What this means for us:

- The curve is planned for **the intended player** (recorded in `knowledge.json.learner`). Write their
  starting skill into the Difficulty section.
- Build **embedded difficulty choices** into beats: an optional harder customer for a bonus, a
  safe route and a fast route, a stretch goal. These widen the flow channel without a difficulty
  menu, and they are the only form of adaptation that leaves the `ga` agents' measurements
  honest (see DDA below).
- The channel has slack. Chen notes we tolerate a short lack of stimulation if more is promised.
  This is why rest beats work.

### 2. Sawtooth curves

One way to teach several skills is a sawtooth curve. It rises while the player practises a
set of skills, and it drops when a new skill arrives, because the new skill is taught on easy
material. Then it rises again, ending a little higher than the previous peak. Linehan et al.
(2014) found this pattern in all four puzzle games they analysed: difficulty climbs until a new
skill is introduced, then the cycle restarts with a simple puzzle.

Planning rules (ours):

- Each tooth is one rule's teach → practise → test (→ twist). Its peak is 1 band above the
  previous tooth's peak, or equal for the first two teeth.
- A drop after a peak is 1–2 bands. Never drop to 1 after the opening, because that reads as
  filler.
- A beat that introduces a new concept sits at difficulty ≤ 2, or no harder than the beat
  before it. New material is taught on easy content.
- No more than 3 rises in a row (each beat harder than the last) without a plateau or drop.
  After any peak of 4 or more, the next beat drops, unless that peak is the climax.
- The climax is the unique maximum (5, or 4 in a gentle game). The last tooth must be the
  highest.
- A jump of ≥ 2 bands between adjacent beats needs a reason in `design.md` (usually a twist that
  reuses mastered atoms). A jump that also introduces a new concept is a **wall**: split it.

### 3. Measurable difficulty

"Hard" must mean a number. These are the measures `ga` and the playtest can produce.

| Measure | Definition | Source of data |
|---------|------------|----------------|
| clear rate of beat *b* for agent *A* | P(the game is still `playing` or `won` when the phase leaves *b*, given *A* entered *b*) | agent episodes with `phase()` |
| hazard of *b* | 1 − clear rate: the share of entries that end in a loss inside *b* | same. This is what the `difficulty` gate uses for the random agent |
| restart clear rate | clear rate of *A* when started from a healthy snapshot taken at *b*'s entry (removes damage carried over from earlier beats) | snapshot / restore |
| skill-ladder rung | the weakest agent in a ladder (random → depth-1 greedy → informed with 1 rollout → informed) that clears *b* ≥ 80 % | ladder runs |
| win margin | how far past the win line the informed agent finishes (for example capital 63 vs. needed 50 = +26 %) | final state |
| decision sharpness | the gap in rollout value between the best and the median legal action at decision points in *b* | search agent internals |
| attempts per clear, time per attempt | per beat, from humans | blind playtest log |

Survival analysis is the professional framing for hazard. Isaksen, Gopstein and Nealen (FDG
2015, and their 2018 extension) estimate difficulty curves from the hazard of losing, using
simulated players. Published studies from 2018 and 2020 predict per-level pass rates with
automated play before release, using calibration against millions of human attempts. The
Game-Anything gate checks consistency between the plan and agent measurements. A blind
playtest supplies the human evidence.

Known biases of the random-agent hazard (the current gate):

1. **Delayed consequences are attributed late.** If over-lending in beat 2 sinks the bank in beat
   4, the death counts against beat 4. In a knowledge game with delayed consequences (common:
   see the "delayed consequence" rule shape), put the payoff beat right after the cause, or
   measure with the restart clear rate.
2. **Late beats are reached rarely.** Random play dies early, so later beats may have < 10
   entries and be unmeasurable. Add a noisy informed agent (informed with ε ≈ 0.3 random moves)
   that reaches every beat.
3. **Long beats look harder.** Hazard is per entry, not per minute. Compare beats of similar
   length, or report hazard per minute alongside.

**Target bands.** For the *intended player*, which we approximate with a mid-ladder agent
(informed with 1 rollout, or ε-noisy informed), and for first-time humans in the playtest:

| kind | target clear rate | why |
|------|-------------------|-----|
| teach | ≥ 95 % | failure here teaches only if it is cheap and rare |
| practise | 80–95 % | near the "85 % rule" sweet spot for learning (below) |
| test | 65–85 % | real pressure; the misconception must bite |
| twist | 60–85 % | same, plus surprise |
| rest | ≥ 95 % | release |
| climax | 50–75 % (per attempt) | highest stakes; retries expected and cheap |
| whole game, informed agent | ≥ 60 % (current `outcome` gate) | winnable by rule-following play |
| whole game, random | ≤ 5 % (current gate) | the knowledge, not luck, wins |

Two anchors behind these bands, with their limits:

- Wilson, Shenhav, Straccia and Cohen (Nature Communications 2019) derive that, for learners
  trained by gradient descent on binary classification, learning is fastest at an error rate of
  about 15.87 %, roughly 85 % accuracy. This is a model result for simple two-choice tasks,
  checked on artificial learners and against earlier animal-learning data. It is a reasonable
  anchor for practise beats, not a law for whole games.
- Lomas et al. (CHI 2017) ran three experiments with more than 20,000 sessions of an online
  educational game. When difficulty was assigned at random, the easiest versions were the
  most motivating. When players chose, moderate difficulty did best. Suspense in close games
  helped. The authors suggest that educational games aim for "easy and interesting". So do not
  push teach and practise beats harder in pursuit of flow. Put the challenge in tests and the
  climax, and make wins close rather than rare.

**Margins.** A healthy informed win is close: a median margin of roughly +10 to +40 % over the
win line (ours). A margin above +60 % means the late game is a formality (Jaffe's "lame duck"
phase, see balance). A margin under +5 % means the informed policy wins only by luck. Track
how early the outcome becomes predictable. If the final result can be read off `progress()`
in the first third of the game, the remaining two thirds have no tension.

### 4. Difficulty knobs

Name the knob for every rise in `design.md`. Prefer the knowledge knobs.

**Knowledge knobs** (difficulty comes from understanding the rule):

- temptation: how good the `K:violate` action looks in the short run (higher immediate payoff)
- consequence delay: steps between a mistake and its visible cost
- rule interaction: how many rules a decision must weigh at once
- signal clarity: how directly the clues reveal the rule-relevant property (for example
  borrower clues from obvious to subtle)
- distractors that match the misconception (red herrings)
- the margin for error around a threshold (reserve line at 20 % with ±5 tolerance, then ±1)
- the share of decisions where the rule matters, compared with neutral ones

**Load knobs** (use sparingly, never as the only source of difficulty):

- volume: customers, enemies or pieces per beat
- tempo: actions per minute required, timers
- simultaneous threats or parallel queues
- branching: legal actions per decision (keep ≤ 4 at the start, per the `onboarding` gate)
- required lookahead (steps of planning)

**Economy knobs:** starting resources, income rate, cost of mistakes, recovery tools (loans,
undo, shields), and the size of random variance.

**Forgiveness knobs** (lower the *cost* of difficulty without lowering the challenge):
checkpoints, undo, previews of an action's effect, slower tempo, partial credit.

### 5. Dynamic difficulty adjustment (DDA)

DDA changes the game in response to how the player is doing.

- *Hamlet* (Hunicke and Chapman 2004, a first-person prototype) watches inventory statistics to
  predict when a player is "flailing" and adjusts supply and demand: a health pack appears,
  enemies get weaker or less accurate. Its two example policies keep the player around a target
  health band, about 50 % in a "comfort zone" and fighting back from 15–20 % in a "discomfort
  zone". The authors warn that DDA systems "take control away from the designer and put it in
  the hands of code".
- A pacing system can estimate each player's intensity and vary the interval between
  encounters. After the buildup, hold the peak briefly, fade it and leave 30–45 seconds of
  relief. Keep scripted finales outside the adjustment.
- Offer player-selected assistance for speed, damage tolerance and stamina. Keep the
  baseline rules as the default.

Pros: wider audience, fewer quits at walls, less tuning for skill extremes. Cons: it hides the
designer's intent; it can be exploited (play badly to get help); when noticed, it devalues
success; it makes outcome measurement meaningless if it reacts to the same signal it is meant to
measure.

**Policy for Game-Anything** (the gates depend on it):

| Allowed | Not allowed |
|---------|-------------|
| player-chosen assists that are visible and recorded in state (slower tempo, previews, undo) | hidden adjustments in `test`, `twist` or `climax` beats |
| pacing-side adjustment: longer rests or fewer simultaneous threats after a loss streak, in `teach`, `practise` and `rest` beats | any adjustment that changes the outcome of a knowledge rule (the misconception must fail every time) |
| between attempts: offer an easier retry of a failed beat, recorded in state | rubber-banding that rescues a failing player |
| embedded difficulty choices (optional harder goals) | randomness from wall-clock time or anything outside seed + actions (breaks `determinism`) |

Why: an adjustment that rescues a flailing human also rescues the random agent and the
misconception agent. It raises random win rates (the `outcome` gate) and shrinks the learning
gap (the `groundTruth` gate). It is also the honest reason: if the game forgives the misconception,
it stops teaching the rule.

### 6. Failure cost proportional to frequency

If a beat fails with probability *p* per attempt and each failure costs *L* seconds of replay,
the expected replay overhead per clear is *L · p / (1 − p)*. At *p* = 0.5 a player spends as
long replaying as playing. Rules (ours):

- Expected replay overhead per beat ≤ 50 % of the beat's own `minutes`. Across the whole
  session, ≤ 25 % of `sessionMinutes`.
- Beats with a planned clear rate < 80 % restart at the beat's start (a checkpoint), never at
  the game's start. The retry is one click and under 3 s to playable.
- The rarer a failure, the more it may cost (a climax loss may cost the climax; a teach-beat
  slip costs seconds).
- Every loss screen names the cause and the moment ("Day 7, 10:40: the vault could not pay
  Mrs. Li, 3 customers waiting"). This is what the blind playtest checks as P1 "cannot
  understand why it lost".

### 7. Recovery

- **Avoid death spirals.** A positive feedback loop where losing makes you lose faster must have
  a brake: a recovery tool whose cost teaches (borrowing from the central bank at a penalty
  rate), or a soft floor.
- **Lose forward.** After a failure, the next attempt starts with one piece of information more
  (the clue now highlighted, the line drawn on the meter).
- **Recovery is a beat.** After the first big hit (the test), the next beat lets the player fix
  the damage using the rule. That is a twist or a rest with a goal, not dead time.
- **Keep the comeback honest.** Recovery must still require following the rules. A comeback
  that random play also gets is rubber-banding.

### When to change the curve

Plot attempts and recoveries alongside objective complexity. A short quiet interval after an expensive choice gives the player time to inspect consequences. A second identical quiet interval can turn into waiting. A rising sequence can work when each attempt tests a different hypothesis and failure is cheap. In endurance play a sustained plateau may be the entire point.

Example. Ask for one accurate placement, then one on a moving surface. Follow it with a slower surface and a tighter gap. Watch whether the player adjusts aim or appears to abandon a control they just learned. If errors cluster at the jump, hold speed constant while introducing the gap. Comparing those attempts tells you more than lowering every speed. Try ending on a use of mastery rather than a spike if the intended emotion is relief.

Identify which parameter changes the decision before combining changes.


## Encounter patterns

Choose the row that answers the design question on your current build. Start from a real rule
and add one reason for the player to change their next move. In a stockroom, compare two
deliveries on the same seed and give only the second delivery a short expiry window. Record what
players saw, where they acted and how much stock reached the shelf or spoiled. Repeat with the
same inputs in the runner before adding a new kind of pressure. Record separate player and
policy results, using the same decision and verifier.

### Room management

The player moves people, jobs or materials through a working room. Make waits, unfinished work and consequences visible at the station where they arise.

| Pattern | Situation and decision | Measure in play | Avoid |
|---|---|---|---|
| Safe opening | Put a single repair, order or patient in the room with two steps and a slack clock. Highlight the first live station. A wrong station visibly leaves the job in place and allows a retry. | Time to finish first ticket, wrong-station clicks before that finish, whether the next ticket needs the prompt again. | A queue, staff rota and stock screen before the first service. |
| Ramp | Send a second job through the same stations. Arrival spacing is the only change. The player decides which job should use the shared station first. | Idle station time, late tickets by order of service, margin remaining at the last handoff. | Shortening every timer while adding simultaneous new tools. |
| Twist | A job arrives with a readable priority or needs a different familiar station sequence. The usual ordering now risks lateness. | How often players act on the cue before a delay, and whether the recovered queue still functions. | A priority change visible only in the results. |
| Combination | Overlap two familiar needs and leave two feasible sequences, one with less rework. The player plans across stations and keeps track of the deadline. | Completions by sequence, rework time and how often players switch plans when a queue forms. | One hidden scheduling answer or one station that invalidates every other approach. |
| Finale | Run a short busy shift using the known jobs. Give advance notice of the rush and visibly clear the final order or close the doors. | Full-shift clear rate, number of missed jobs, time or supplies left and whether losses point to a recoverable decision. | A new required procedure in the last shift. |
| Optional mastery | Offer an extra rush order or a low-waste shift after the player has a viable service routine. Reward a precise handoff with a shop upgrade choice or keepsake. | Opt-in, clears within the bonus constraint, and variety of successful sequences. | Required income tuned around the bonus. |

**Curve.** Quiet handoff → overlapping jobs → exception → one ordinary ticket to recover → closing rush. Use arrival spacing, steps per job or buffer time as the primary pressure knob. Overlay lateness against the schedule to distinguish crowding from a single unusually expensive ticket.

**Rewards.** Give visible completion feedback on each handoff. Pay at the end of a ticket or shift, whichever the economy uses. Offer a meaningful upgrade after a stable shift and a choice after a hard one. Verify the next main shift with no optional payout.

### Card roguelite

The player reads a visible threat or opportunity, plays a hand and takes a route. Every draft choice should change what the player can do on later turns.

| Pattern | Situation and decision | Measure in play | Avoid |
|---|---|---|---|
| Safe opening | Present one visible intent and a small hand with a fitting response. A poor play costs a little and the same decision occurs again. | Time to first play, whether a missed counter is recognized, and counter use on the repeated intent. | Exhaust, hand retention, two statuses and an enemy glossary on turn one. |
| Ramp | Show the same intent with less slack or a less tidy draw. Keep a feasible response or a visible fallback. | First loss by turn and draw, HP spent per clear and the frequency of hands with no legal defense or recovery. | Treating unlucky draws as skill failures. |
| Twist | Let a familiar threat arrive off-tempo or offer a branch with a visible hazard. A greedy play is tempting but forces a different follow-up. | Choice rate by hand and route, loss cost of the greedy line, frequency of a deliberate retreat or route change. | An ambush that players only learn to dodge from its fixed seed. |
| Combination | Pair two seen intents in a known order. Offer both a fast clear and a defensive sequence with different resource costs. | Clears across at least two deck builds, HP and turns per line, use of expensive and cheap cards. | A universal card that solves both intents at less cost. |
| Finale | Give the final opponent or hazard a readable rhythm. Reuse known intents and let a short respite precede the highest pressure. | Clear rate by route and build, failure at each phase, and whether players can name the intent they missed. | A surprise counter to builds the run pushed the player to draft. |
| Optional mastery | Offer an elite branch with a disclosed trade-off such as persistent damage for better loot. Route choice is meaningful before committing. | Risk-path take rate by health, clear and finish rates with and without the reward. | An elite reward so strong the safe branch becomes a losing choice. |

**Curve.** Read and respond → build pressure → risky fork → rest or deck decision → finale. Measure HP lost, recovery and clear chance on matched seeds. Use one primary knob per ramp such as intent order, hand flexibility or time to impact.

**Rewards.** Give immediate hit, block or counter feedback. Make drafting a choice, including skip if a card would dilute the deck. Use a known rest or upgrade stop before the finale. Replay a viable build with no rare or elite reward.

### Builder sandbox

The player places, connects and tests a working object or network. The test should show what failed and where. A connected layout can still exceed a real load or budget.

| Pattern | Situation and decision | Measure in play | Avoid |
|---|---|---|---|
| Safe opening | Mark two endpoints and give compatible pieces. Show the connection and its response when tested. Let the player undo a wrong piece without spending the contract. | Time to first placement and test, first valid connection rate, and cause named after a failed test. | An empty field with every material unlocked and no contract. |
| Ramp | Lengthen the route or make one span need a stronger part. Keep the endpoints clear and leave one spare piece. | Tests to completion, cost and load margin, and use of the stronger part where it matters. | Simultaneously changing budget, geometry, material list and controls. |
| Twist | Keep the toolkit but add a visible obstruction or expensive segment. The cheapest local move may force a costly detour. | Route diversity, undo use and the proportion of builds changed after seeing the obstruction. | An invisible constraint discovered only when pressing Test. |
| Combination | Apply two previously seen constraints to one job. Provide a short costly route and a longer economical one if both respect the real rules. | Clear rate by route, trade-off between budget and capacity, failure location in the test trace. | One precise solution disguised as a sandbox. |
| Finale | Stage an acceptance run under known operating load. Keep the build editable after failure and show the machine, bridge or network working on success. | Passes under nominal and peak load, bottlenecks, repair attempts, and budget remaining. | Success awarded for a drawn connection whose simulation fails. |
| Optional mastery | Add a budget, capacity or space target after the baseline build works. Let the player improve a working design without putting the baseline result at risk. | Opt-in, improvement over the player's first build, and number of distinct feasible designs. | A bonus that gives builders a reason to exploit an unphysical shortcut. |

**Curve.** Quick connection → constrained extension → first load test → easy repair or open build window → commissioning load. Check the baseline goal with the simplest legal build before balancing optional targets.

**Rewards.** Animate or sound the first working connection immediately. Pays or grants follow the commissioned result. Reserve part variety and cosmetics for mastery or new contracts. Test that late parts cannot trivialize an earlier contract's intended choice.

### General patterns

Use this table for templates that lack a family-specific recipe, such as fishing, exploration and tactics. Start with the practitioner and copy the visible structure into the game's own world.

| Pattern | Situation and decision | Measure in play | Avoid |
|---|---|---|---|
| Safe opening | Start within reach of the tool and goal. Give a quick cue at the object. Let a bad attempt fail cheaply and a good one visibly change the scene. | Seconds to purposeful action and success, repeated prompt use, and cost to retry. | A mandatory explanation screen before control starts. |
| Ramp | Repeat the verb in a slightly more demanding situation. Increase one pressure variable and keep the effect readable. | Clear rate, completion time and the main error on the same seed set. | More repetition with the same decision and stakes. |
| Twist | Change the visible context so the old tactic no longer works everywhere. Leave a contrasting safe case for comparison. | Adaptation on the next attempt and whether players can identify the difference. | A surprise exception with no cue. |
| Combination | Make two familiar rules matter at once through position, resource or timing. Leave two defensible lines. | Strategy variety and differences in result by route or loadout. | Checks passed by one rote input chain across all cases. |
| Finale | Make the stakes clear, then ask for a known skill under pressure and show the consequence in the world. | Completion, why players think they won or lost, and voluntary retry. | A new essential input, rule or icon in the decisive moment. |
| Optional mastery | Offer a detour, stricter contract or rarer target with a legible cost and a path back or retry. Reward precision or exploration. | Take rate and completion by prior experience, and return time to the main route. | Locking core progress behind the detour. |

**Curve.** Plot decision pressure and recovery separately from spectacle. A scene can be dramatic while decision pressure falls. Aim for a rising envelope with a trough before the largest peak. When a new idea needs another safe attempt, put that attempt in the trough.

**Rewards.** Use strong immediate feedback for the verb, a concrete result at the end of the encounter, and progression at a natural break. Space durable rewards so each gives the player time to try it before the next arrives. Play two fixed seeds without bonus resources and check for stock, health or currency shortages introduced by the reward schedule.


## Writing `design/levels.json`, and what the gates check

Schema: `harness/core/schemas/levels.schema.json` (frozen). `version: 1`, optional `sessionMinutes`, and
`beats` (≥ 3), each with `id`, `kind`, `intendedDifficulty` (1–5), `rules`, `newConcepts`,
`goal`, and optional `minutes`.

### 1. Field by field

| Field | Write | Avoid |
|-------|-------|-------|
| `id` | short, stable, lowercase: `d1-open`, `run`. **Exactly** what `window.__GA__.phase()` returns during the beat | ids that change with the seed; reusing an id for two beats |
| `kind` | the beat's job (beats-and-skill-atoms.md §2) | labelling a hard beat `practise` to make the curve look tidy |
| `intendedDifficulty` | your prediction for the intended player, on the band scale below | all 3s; difficulty that only rises |
| `rules` | every knowledge rule id whose correct use *matters* for the outcome in this beat | rules that are only mentioned in text |
| `newConcepts` | the 0–2 atoms first introduced here, as player-facing noun phrases | listing every UI label; re-listing a concept introduced earlier |
| `goal` | one checkable outcome, ≤ 80 characters when displayed from the locale table during the beat | instructions ("Click X"), two goals joined by "and" |
| `minutes` | planned duration for a first-time player | omitting it (the pacing review needs it) |
| `sessionMinutes` | the sum of `minutes`, from the brief's session length | a number unrelated to the beats |

**Difficulty band scale** (what the integers mean). Use the same scale across games so
reviewers can compare.

| Band | Meaning for the intended player | Target clear rate (mid-ladder agent / first-time human) |
|------|----------------------------------|----------------------------------------------------------|
| 1 | cannot really fail; failure is a cheap demonstration | ≥ 97 % |
| 2 | fails only through the misconception, and recovers in the same beat | 90–97 % |
| 3 | needs the rule applied with some care; occasional loss of the beat | 75–90 % |
| 4 | needs the rule under pressure or two rules combined; losses expected | 60–80 % |
| 5 | the climax; all rules, little slack | 45–70 % |

**How `phase()` should behave:** it returns the id of the beat whose goal is on screen. It
changes at the moment the new goal appears, not when the animation ends. It is a pure function
of state, so it survives `snapshot`/`restore`. After a win or loss it keeps the id of the beat
in which the episode ended.

### 2. Worked example: bank-run pacing

| Days | Beat | Rules |
|------|------|-------|
| 1–2 | teach: deposits fill the vault, a safe loan, first night interest | K1, K3 |
| 3–5 | practise: risky borrowers with high rates appear; first maturities and defaults | K2 |
| 6–7 | foreshadow: the paper hints at a bank lending out everything; a thin vault starts whispers | K1 |
| 7–8 | test: the run, a queue of withdrawals | K1, K4 |
| 9–12 | twist: recovery; the rate dial and risky loans tempt you to make up losses | K2, K3 |

1. **Days 1–2 introduce too much**: serving, lending, the vault, nightly interest and the rate
   dial (K1 and K3 together) make ≥ 4 concepts in one beat. That fails `≤ 2 newConcepts`.
2. **K4 is first met in the test.** The central bank window is the rule's mechanic, and the
   first time the player can need it is during the run. That violates "teach before test" (K4's
   first beat is `test`).
3. **K2 has no teach beat.** Risky borrowers arrive inside a practise beat together with
   maturities and defaults. That can pass (practise may introduce one concept), but two new
   concepts and a new rule in the same beat is a wall.
4. **No rest after the run**: the twist (recovery under temptation) follows the peak
   immediately, and the session's highest intensity is in the middle rather than near the end.
5. **No climax beat**: the last stretch (days 9–12) is a twist, so the game ends on a long tail.

The revised plan adds a safe shortfall on day 6 and a second rumour near the end.

```json
{
  "version": 1,
  "sessionMinutes": 19,
  "beats": [
    { "id": "d1-open", "kind": "teach", "intendedDifficulty": 1, "rules": ["K1"],
      "newConcepts": ["serve a customer", "approve a loan"],
      "goal": "Serve today's two customers", "minutes": 1.5 },
    { "id": "d2-reserve", "kind": "practise", "intendedDifficulty": 2, "rules": ["K1"],
      "newConcepts": ["reserve line on the vault"],
      "goal": "Close the day with the vault above the line", "minutes": 2 },
    { "id": "d3-rate", "kind": "teach", "intendedDifficulty": 2, "rules": ["K3", "K1"],
      "newConcepts": ["deposit-rate dial"],
      "goal": "Grow deposits without losing money overnight", "minutes": 2 },
    { "id": "d4-clues", "kind": "teach", "intendedDifficulty": 2, "rules": ["K2"],
      "newConcepts": ["borrower clues", "maturity and default"],
      "goal": "Lend only to borrowers who will repay", "minutes": 2 },
    { "id": "d5-defaults", "kind": "practise", "intendedDifficulty": 3, "rules": ["K2", "K1", "K3"],
      "newConcepts": [],
      "goal": "End day 5 with more capital than you started", "minutes": 2.5 },
    { "id": "d6-window", "kind": "teach", "intendedDifficulty": 2, "rules": ["K4", "K1"],
      "newConcepts": ["central bank window"],
      "goal": "Pay every withdrawal today, even if you must borrow", "minutes": 1.5 },
    { "id": "d7-run", "kind": "test", "intendedDifficulty": 4, "rules": ["K1", "K4"],
      "newConcepts": [],
      "goal": "Keep the doors open through the run", "minutes": 2.5 },
    { "id": "d9-calm", "kind": "rest", "intendedDifficulty": 2, "rules": ["K4", "K3"],
      "newConcepts": [],
      "goal": "Repay the central bank", "minutes": 1.5 },
    { "id": "d10-tempt", "kind": "twist", "intendedDifficulty": 4, "rules": ["K2", "K3", "K1"],
      "newConcepts": [],
      "goal": "Rebuild capital without chasing risky loans", "minutes": 2 },
    { "id": "d12-rumour", "kind": "climax", "intendedDifficulty": 5, "rules": ["K1", "K2", "K3", "K4"],
      "newConcepts": [],
      "goal": "Finish day 12 with capital ≥ 50 and the doors open", "minutes": 1.5 }
  ]
}
```

Why this works:

- 7 concepts over 19 minutes (one every ~2.7 min); every beat ≤ 2; test, twist, rest and
  climax beats introduce none. K2's two atoms (read the clues, see a default arrive) are taught
  together in d4 because one is the feedback of the other.
- Rule order: K1 (no deps) in d1; K3 (needs K1) taught in d3; K2 (no deps) taught in d4; K4
  (needs K1) taught in d6 on a small, safe shortfall, then tested in d7. Every rule appears in
  ≥ 2 beats and in a test, twist or climax beat.
- Curve: 1, 2, 2, 2, 3, **2**, 4, **2**, 4, 5. Three teeth: (1→2→2→2→3), (2→4), (2→4→5). Every
  beat that introduces a concept sits at difficulty ≤ 2; never more than 2 rises in a row; each
  peak ≥ 4 is followed by a drop, except the climax, which is the unique maximum in the last 8 %
  of the session.
- Intensity: a hook in d1 (coins fly into the vault), foreshadowing in d6 (the paper's rumour),
  a peak in d7, release in d9, the final peak in d12, then the recap.
- Bank-run implementation note: `phase()` maps day ranges to ids (day 1 → `d1-open`, day 2 →
  `d2-reserve`, ..., days 7–8 → `d7-run`, day 9 → `d9-calm`, days 10–11 → `d10-tempt`,
  day 12 → `d12-rumour`).

The Difficulty section of `design.md` then states, per beat, the knob ("d7-run: withdrawal
volume 25 % → 45 % of deposits if the vault was thin; temptation: closing the doors looks like
it saves cash") and the predicted clear rate from the band table.

### 3. The gates: definitions and proposed defaults

These are proposals for the gate implementer. Each lists a default, how strict it is, and why.
The current values in `harness/evaluation/suites.mjs` (work in progress at the time of writing) are noted
where they differ.

#### G1. Concepts per beat (static, `onboarding`)

- **Fail** if any beat has `newConcepts.length > 2`.
- **Warn** if a `test`, `climax` or `rest` beat has any new concept, if a `twist` has > 1, if a
  `teach` beat has 0, or if a concept string repeats across beats.
- Why 2: one-at-a-time is the norm in the strongest puzzle games (Linehan et al. 2014). 2 allows
  a control to arrive with the rule it carries.

#### G2. First beat easy (static + measured, `onboarding` / `difficulty`)

- Static: `beats[0].kind === "teach"` and `intendedDifficulty ≤ 2` (current code agrees);
  recommend 1.
- Measured: random-agent survival of the first beat **≥ 0.85** (current: 0.70), and the
  informed agent **never** loses in the first beat (0 of all episodes).
- Why 0.85 rather than 0.70: with 40 random episodes, a beat whose true survival is 0.75 still
  fails a 0.70 bar 18 % of the time from noise alone. More importantly, a teach beat that kills
  30 % of uninformed players is not a teach beat. Random play is a floor for a first-time human,
  so the first beat should survive it nearly always. Use ≥ 0.70 as an absolute floor if 0.85
  proves too strict for genres where random clicks are extreme (timing-arcade).

#### G3. Rule order (static, needs `knowledge.json`)

- **Fail** if a rule appears in a beat before any of its `dependsOn` rules has appeared.
- **Fail** if a rule's first beat has `kind` `test`, `twist` or `climax`.
- **Warn** if a skill rule appears in < 2 beats, or never in a test, twist or climax beat.

#### G4. Plan matches measurement (measured, `difficulty`)

Measured difficulty per beat = hazard (losses in the beat ÷ entries into the beat), aggregated
over agent episodes.

- **Minimum measurable beats**: a beat counts if it has ≥ 10 entries by default. Require
  at least three measurable beats.
  Why: with 5 entries the standard error of a hazard near 0.3 is about 0.20, so a two-band
  difference cannot be told apart from noise.
- **Rank agreement**: Spearman ρ between `intendedDifficulty` and measured hazard over measurable
  beats must reach the minimum for *n*. The table also gives the chance of reaching ρ ≥ 0.5
  with a random order of distinct ranks.

  | n beats | P(ρ ≥ 0.5) if the plan were a random guess | Gate minimum ρ |
  |---------|--------------------------------------------|----------------------------------------|
  | 3 | — | 0.90 |
  | 4 | 0.21 | 0.90 |
  | 5 | 0.23 | 0.80 |
  | 6 | 0.15 | 0.66 |
  | 7 | 0.13 | 0.57 |
  | 8 | 0.11 | 0.55 |
  | 9 | 0.09 | 0.50 |
  | ≥ 10 | ≤ 0.07 | 0.50 |

  Why: at 5 beats a flat 0.5 passes 23 % of plans that are pure guesses, so the gate would not
  catch a reversed or random plan. Ties in intendedDifficulty (common with integers 1–5) widen
  the null further, so treat these minimums as lower bounds. Keep the `mut-revplan` fixture
  (reversed plan) as the mutation test that must fail.
- **No gross inversions** (works even at small *n*): fail if any pair of measurable beats has
  `intended(a) ≥ intended(b) + 2` while `hazard(a) < hazard(b) − 0.10`. In words, a beat planned
  two bands harder must not measure clearly easier.
- **Sawtooth sanity** (warn): every `rest` beat measures easier than the beat before it. The
  `climax` is in the top two measured beats.

**Measurement caveats** (see difficulty.md §3): the pooled sample combines random and
noisy-informed play (30% random moves). A delayed loss counts in the beat where it surfaces.
Compare hazards by policy when diagnosing the plan. The pooled hazard can fall even when each
policy's hazard rises, because later beats can receive more of their entrants from the stronger
policy. For a standalone level, a useful diagnostic is its clear rate under noisy play from
the same reset state at the level entrance.

When late beats are hard to reach, predeclare `mortalityCohorts` in `design/levels.json`
before measuring. Each entry has a `beat` ID and `routes`, an array of
`{"seed": 3001, "actions": ["cross", "enter"]}` replays. Use at least 10 distinct
seeds per beat, or the higher manifest minimum. Each route starts at reset with legal
inputs and ends at the first playable decision in the named beat. Choose representative
routes and seeds before seeing their measured hazards.

The same random and noisy policies each play from the replayed entrance until they
leave the beat or the run ends, within the ordinary episode step budget including the
prefix. The gate uses the conditional hazard for a non-opening beat only when its
full-run sample misses the minimum. It reports both estimates and the source of each
row used for rank agreement. Opening survival always uses the original full-run
cohort. Choose this model or campaign turn pressure.

#### G4b. Campaign turn pressure

Use `turnPressure` in `design/levels.json` when persistent systems determine the challenge.
For example, a city can accrue required upkeep as it expands, or an opponent can bring more
units into attack range. Keep the beats for pacing, rule order and opening survival.

```json
{
  "turnPath": ["season"],
  "pressurePath": ["ledger", "upkeepShare"],
  "checkpoints": [
    { "turn": 0, "intendedDifficulty": 1 },
    { "turn": 4, "intendedDifficulty": 2 },
    { "turn": 10, "intendedDifficulty": 3 },
    { "turn": 18, "intendedDifficulty": 5 }
  ]
}
```

- Derive the metric from a consequence the simulator actually resolves, such as mandatory
  upkeep divided by a fixed supply budget. Use one normalization across the campaign and
  document the units, denominator and consequence it predicts. The clock, planned bands and
  milestone completion are unsuitable as pressure readings. Changing a pressure mechanic
  should change the metric and the world it measures. Populate the metric in the shared
  simulation state so browser and headless replays agree. Keep hidden inputs out of observations.
- Pick at least three checkpoints at exact game-clock turns, beginning at zero. The final
  planned band must be at least two higher than the opening band. The clock must be a
  nondecreasing integer. The gate reads `state()` on the first playable state of each
  checkpoint and expects a finite pressure in [0, 1]. Choose checkpoints that the informed
  policy will reach before early victories can end the campaign.
- `ga` replays the informed agent's action traces. It compares mean pressure on the same
  seeds at every checkpoint, requiring at least 10 complete traces by default. It reports
  reach counts and keeps opening mortality and rule-order checks. The same rank thresholds
  and two-band inversion check apply. The final pressure must also exceed the opening by at
  least 10 percentage points on the fixed scale.
- Playtest that the measured pressure makes decisions consequential. Test a flat or reversed
  rule schedule against the same plan. Human difficulty and the held-out RL task ladder
  still need their own evidence.

#### G5. No single-action-type policy wins (measured, `dominance`)

Mono policy for type *T*: whenever an action of type *T* is legal, take it; otherwise play
neutrally (random or idle, stated in the gate). Type = action id without a trailing numeric
suffix (the current convention; games should give same-function actions the same id prefix,
for example `approve`, `approve-2`).

- **Fail** if any mono policy's win rate ≥ **0.50** (the owner's rule).
- **Recommend** as the target and warn level: < 0.25 *and* ≤ informed − 0.30 (the same gap as
  `learningGap`). Why: with informed at the minimum 0.60, a mono policy at 0.49 passes the hard
  rule while being nearly as good as understanding the game. The relative rule catches that.
- **Episodes**: ≥ 40 per type (current: max(10, randomEpisodes/2) = 20). Why: with 20 episodes,
  a policy whose true win rate is 0.40 measures ≥ 0.50 about 25 % of the time (false fail), and
  one at 0.55 measures < 0.50 about 25 % of the time (false pass). With 40 episodes these fall
  to about 13 % and 21 %. Alternatively, fail only when the Wilson 90 % lower bound is ≥ 0.50.

#### G6. Advisory metrics (report, do not fail yet)

| Metric | Healthy | Meaning when off |
|--------|---------|------------------|
| temptation rate in `test` beats: share of offered `K:violate` actions that a depth-1 greedy agent picks | ≥ 0.5 | the misconception is not tempting, so the test is too easy |
| informed median win margin | +10 % to +40 % over the win line | > +60 %: lame duck; < +5 %: luck |
| decided-at: earliest point where `progress()` predicts the result with ≥ 90 % accuracy | ≥ 70 % of the episode | the end is a formality |
| depth-1 greedy win rate | ≥ 20 points below informed | the rule has no delayed consequence |
| ablate each core action type (informed forbidden *T*) | win rate drops ≥ 10 points | dead or redundant action |
| `sum(minutes)` vs. `sessionMinutes` | within ±10 % | the plan is incoherent |
| blind playtest actual minutes per beat | ≤ 1.5× plan | pacing defect |

### 4. Self-check before hand-off

- [ ] `levels.json` validates against the schema; ids match `phase()` exactly.
- [ ] Beat 1: teach, difficulty 1, ≤ 2 controls, ≤ 2 minutes.
- [ ] ≤ 2 new concepts everywhere; 0 in test, rest and climax.
- [ ] Rule order respects `dependsOn`; no rule first appears in a test, twist or climax.
- [ ] Sawtooth: beats that introduce a concept sit at difficulty ≤ 2 (or no harder than the beat
      before); ≤ 3 rises in a row; a drop after every peak ≥ 4 except the climax; climax unique
      maximum.
- [ ] `minutes` sum to `sessionMinutes` ±10 %; 6–10 beats for 15–20 minutes.
- [ ] Every goal is one checkable outcome, ≤ 80 characters.
- [ ] Difficulty section names the knob and the predicted clear rate per beat.
- [ ] Balance section has the resource flow table and the mono / ablation expectations.


## Level progression

Progression can develop an activity through new places, relationships, expressive possibilities or skills. Use the goals, audience and length in the brief to choose what changes. Difficulty depends on the precision, decisions and information a situation demands. Small games often need only a few well connected situations.

### Teach a rule through situations

Imagine a platform game with moving lifts. The first lift crosses a small gap with a safe floor underneath. The player can observe its cycle, miss the jump and try again. The next landing requires riding the lift to the far end. A later section combines two familiar lifts with different phases, asking the player to wait for a useful connection.

The second lift adds a timing relationship. Increasing every speed at once would make the source of difficulty harder to understand. Vary one meaningful property while introducing the idea, then combine properties once the player has evidence of how each works.

A first room can teach that shadows reveal hidden doors. In a second room turn the light sideways. If players search the illuminated edge, they may have memorized the first layout. Keep one new arrangement out of your own tuning attempts and try it after the edit.

### Give repetition a purpose

Practice can stabilize a new skill. A new layout can ask for the same skill from a different approach. A combination can ask which previously learned rule applies. A harder stage can reduce spare time or recovery space. Choose the change that supports the intended experience.

Look for a strategy that solved the previous scene. Does the next scene require observing a new cue, changing timing or weighing a different cost? If the same input sequence still succeeds without attention, the new content may need another situation. If the brief calls for a drill, repeated practice can be the intended result.

### Pace effort and recovery

After a demanding section, give the player enough space to read the result and prepare. A checkpoint just before a new challenge lets a failed attempt test that challenge again. Long returns through mastered content increase repetition without teaching the failing skill.

Watch where mistakes occur. Failure before a cue is visible suggests an information problem. Repeated near misses with a clear cue may suggest tighter timing than the audience can manage. Effortless success may still be suitable for an opening. Change the relevant property and try the same situation again.

### What does retry cost?

Start the clock at a miss. Stop when the player can try a different move. Separate useful time spent reading the failure from loading, travel and repeated setup. A long walk can carry anticipation or a fresh route decision. Skip it in a copy and see which experience disappears.

Try restarting while a key is still down and after changing a setting. Check that the old attempt cannot score twice, that the next attempt accepts a fresh input and that the player can still use their preferred controls. Keep intended persistent consequences. After assisted progress, look for a later unaided use of the same skill.

### Check content selection

Keep the full content collection separate from the sample used in one session. Trace how a supplied item enters the actual selector, then inspect repeated sessions and retries. A large data array can coexist with a fixed short list that never uses it. Preserve requested session lengths while allowing the intended collection to appear over time.


## Pacing

Difficulty is how hard a beat is. Pacing is how the experience *feels* over time: intensity,
novelty, tension and release. They are related, but they are separate curves. Plan both.

### 1. Intensity curve

Schell (*The Art of Game Design*, 3rd ed., ch. 17 "Experiences Can Be Judged by Their Interest
Curves") treats an experience as a curve of the player's interest over time and judges it by
its shape. Plan a buildup, a short sustained peak, a fade and 30–45 seconds of relief before
the next buildup in fast action. Vary the spacing to keep peaks from becoming predictable,
give players time to recover and avoid a long wait with no decision.

Draw the curve for the whole session before you write `levels.json`: one point per beat, with
intensity on a 1–5 scale, next to intendedDifficulty.

Shape rules (ours, consistent with the sources above):

- **Hook.** The first 30–60 s holds a small, immediate interest spike (something happens because
  of the player's first action). It is not a difficulty spike.
- **Rising peaks.** Each peak is a little higher than the one before. The climax is the highest
  point, in the last 15–25 % of the session.
- **Valleys are short.** A rest lasts 30–90 s (or one short beat). Long enough to breathe and see
  the payoff, short enough not to drift. Booth's relax window is 30–45 s in a fast action game.
  A turn-based game can afford a little more.
- **Spacing.** Plan a release every 3–5 minutes of play. Three or more beats at high intensity
  without release fatigues players, and fatigue shows up as quits in the playtest.
- **End on a resolution.** After the climax, give a ≤ 60 s denouement: the recap that names the
  decisive choice and the rule behind it.

Intensity knobs, independent of difficulty: tempo of events, audio density, number of moving
things on screen, visible stakes (a crowd growing), countdowns, music layer, camera proximity.
A rest beat can be visually calm while the next threat is foreshadowed (a headline, a rumour).

**Difficulty against intensity.** They usually move together, but not always:
- a *test* can be quiet and tense (the decision is hard, the screen is calm);
- a *rest* can be visually busy (celebration) while being trivially easy;
- a *teach* beat must be low on both.

### 2. Tension and release

Tension comes from *uncertainty about an outcome the player cares about*. Build it with:

- **Visible stakes:** show what will be lost (coins in the vault, the crowd at the window).
- **Foreshadowing:** announce the threat before it arrives (rumour on day 6, run on day 7). The
  player then spends the waiting time preparing, which is where the rule gets applied.
- **Close outcomes:** Lomas et al. (2017) found suspense in close games motivating. Aim for
  informed wins with small margins (see difficulty.md, margins).
- **Delayed resolution with a clock:** maturities on a known day, a timer the player can see.

Release comes from *resolution plus reward*: the threat is met, the payoff is visible, the
player gets a moment of control with nothing pressing.

### 3. Session length planning

`sessionMinutes` comes from the clarify round (the four always-asked questions include session
length and device). Genre cards assume a 15–20 minute build. Budget:

| Part | Share of session | For 18 min |
|------|------------------|-----------|
| first beat (teach) | 5–10 % (≤ 2 min) | 1.5 min |
| other teach / practise beats | 35–45 % | 7 min |
| tests and twists | 25–30 % | 5 min |
| rests | 8–12 % | 1.5–2 min |
| climax | 10–15 % | 2–2.5 min |
| denouement / recap | ≤ 5 % | 0.5 min |

- Beats: 6–10 for 15–20 minutes. Average 1.5–3 minutes each. Under 1 minute is hard to
  measure, and over 4 minutes usually hides two beats.
- New-concept rate: ≤ 1 per 2 minutes averaged over the session. Total concepts for a 15–20
  minute game: about 6–10.
- `minutes` per beat must sum to `sessionMinutes` within ±10 %. The blind playtest reports
  actual times. A beat that runs > 1.5× its plan is a pacing defect even if it is not too
  hard.
- If a session must be interruptible (phone, classroom), end beats at natural save points and
  keep any beat ≤ 3 minutes.

### 4. The first minute

From the harness: the player acts on purpose within 30 s, with at most two controls, and learns
by doing. The `onboarding` gate checks ≤ 4 legal actions at the start and the blind player's
time to the first purposeful action.

Script it second by second in `design.md`:

| Time | What happens | Check |
|------|--------------|-------|
| 0–5 s | the opening scene shows the first target and result to aim for | nothing to read longer than one line |
| 5–20 s | the one thing to do is obvious (highlighted, centred, pulsing) | ≤ 2 controls exist |
| ≤ 30 s | first purposeful action, which the world answers visibly within 0.2 s | gate: ≤ 30 s |
| 30–60 s | a second action that varies the first; the first consequence of a knowledge rule appears | the player could say what the rule did |

The opening level of a side-scrolling platformer (as discussed in a 2015 developer interview)
is the standard reference. The first screen teaches movement, jumping and the first enemy
without text. Miyamoto has said that a first-time player with no prior knowledge will run into
the first Goomba and lose a life. That failure is expected, cheap and immediately legible,
which is exactly what a teach beat's failure should be.

### 5. The first five minutes

By minute 5 the player must have:

1. completed the core loop (observe → decide → act → world answers → read result) at least 3
   times;
2. seen one knowledge rule decide something, including one cheap failure caused by its
   misconception, and recovered from it;
3. seen the long-term goal and how far they are from it (progress visible);
4. faced at least one real choice with a cost;
5. had a first small success celebrated in the world (minute 1–2);
6. glimpsed something coming (foreshadowing), which gives them a reason to continue.

If the playtest shows the player still reading, still unsure what the goal is, or still without
a decision at minute 5, the opening is broken. Restructure the first two beats rather than
adding tutorial text.

### 6. Goal visibility

- Give the immediate objective a clear priority in the beat. Describe it in `levels.json`.
  Show it at the target, on a matching instrument or in a consistent part of the HUD.
  If the cue uses text, use the active locale and name a checkable outcome, such as
  “Keep both workstations powered.”
- The long-term goal (win condition) and progress toward it are always one glance away.
- When the beat changes, the goal changes with a visible transition (≤ 2 s, not modal).
- The goal must be checkable from the screen. If the player cannot tell whether they are
  meeting it, it is not a goal.
- Subgoals may chain within a beat (serve the queue → close the day), but only the active one
  is emphasised.
- Show the goal *in the world* when possible: three open spaces in a delivery tray, a flag on the map, or a
  target band on an instrument.

### Measure the pause in play

Time the gap between seeing an opportunity and being allowed to act. In a handling game, offer room to try a bad turn before introducing a penalty. In a mystery, an early contradiction can give purpose to a longer period of reading. Check whether players inspect the relevant clue by choice or scroll only to find a way forward.

A lucky first win followed by the same automatic choice can conceal an empty system. Change one readable condition and observe whether the player changes tactics. Compare the moment of recovery, any new cost and how long the player waits before trying again. If expertise eliminates most of the activity, decide whether speed, expression or a new problem should sustain it.


## Design review, anti-patterns, playtest observation

### 1. Lead level designer's review questions

Ask these of the plan, then of the build. Each needs an answer that points to something: a
beat id, a number, a screenshot, a log line.

**Structure**
1. What is the one thing the player learns in each beat, and where is it first *done*, not
   read?
2. Show the skill chain. Which atom does each beat's new concept add, and what does it depend
   on?
3. Where is each misconception first available, what does trying it cost there, and what does
   the player see?
4. Which beat is the first real test of each rule? Is it at least one beat after the rule was
   taught?
5. Where do two rules first pull in opposite directions (the twist)?
6. Which beats could be cut without losing a rule? Cut them, or justify them.

**Difficulty**
7. What is the knob for each rise? Is it a knowledge knob or a load knob?
8. Where are the drops, and does each new concept arrive on easy material?
9. Which beat do you expect to be the hardest for a first-time player? Does the measurement
   agree? If not, which is wrong, the plan or the game?
10. What does failure cost in each beat, and how often do you expect it?
11. Can the player always say why they lost? Show the loss screen for each lose condition.

**Pacing**
12. Draw the intensity curve. Where are the rests? How long is the longest stretch without one?
13. What happens in the first 30 s, the first minute and the first five minutes?
14. Is there one goal on screen in every beat, and can the player tell whether they are meeting
    it?
15. How long does the session run for a first-time player against the plan?

**Space** (if any)
16. Where is the landmark in each area? Is the goal visible at the start of each beat?
17. What opens each gate, and how does the player know?

### 2. Systems / economy designer's review questions

1. Show the resource flow table: sources, sinks and converters, with rates early, mid and late.
2. Which feedback loops exist? Which one snowballs, and what brakes it?
3. Where does each misconception sit on the cost curve, naive and true?
4. What is the best single-action-type policy's win rate? What does the informed agent lose
   when each core action type is forbidden?
5. How far is depth-1 greedy play below informed play? If close, where is the delayed
   consequence?
6. Which random draws happen after a decision? Why can they not happen before it?
7. On the seeds where the informed agent loses, what killed it? Was it a decision or a draw?
8. What is the informed agent's win margin, and how early is the result predictable?
9. Is there any resource that stops binding by mid-game?

### 3. Anti-patterns

| Anti-pattern | Symptom | Fix |
|--------------|---------|-----|
| **Fake difficulty** | the beat is hard because of speed, hidden info or tiny targets, not the rule | move the challenge into a knowledge knob; ablation test: remove the rule and see if it is still hard |
| **The wall** | a jump of ≥ 2 bands that also introduces a new concept; playtest quits cluster at one beat | split it: teach the concept on easy material first |
| **Concept stacking** | 3+ new things in one beat; players miss one of them | one new concept per beat; spread across beats |
| **Teaching under pressure** | the first encounter with a rule is in a test or during a run | add a teach beat with the misconception cheap to try |
| **Tutorial text dump** | instructions before the first action; modal pop-ups explaining rules | the first action within 30 s; the world shows the rule |
| **Flat curve** | every beat at 3; no tension rises or drops | sawtooth with rests and one climax |
| **Endless ramp** | difficulty rises every beat; late-game fatigue and quits | drops with each new concept; rests after peaks |
| **Front-loaded peak** | the most intense moment is mid-game, followed by a long tail | move the peak late, or add a climax that recombines all rules |
| **Lame duck** | outcome known early; the rest is going through motions | brake positive feedback; late events that can still swing |
| **Rubber band** | losing players get rescued; good play does not matter much | remove outcome-side catch-up; keep forgiveness on the pacing side |
| **Dominant strategy** | one action type or one setting wins | add the situation that punishes it; cost curve fix |
| **Dead option** | an action nobody needs | cut it or give it a situation where it is the best reply |
| **Dice decide** | correct decisions lose to a single roll | move randomness to input; cap variance; show odds |
| **Misconception unpunished** | acting out the misconception still wins (`groundTruth` gate) | make its cost certain and visible within the beat or the next one |
| **Punitive restart** | a loss sends the player to the start; replay > play | checkpoint at beat start; cost proportional to frequency |
| **Invisible goal** | players ask "what am I supposed to do?" | one goal on screen, checkable, stated as an outcome |
| **Number-only feedback** | consequences shown only as counters | show the change in the world first |

### 4. Playtest observation protocol for difficulty

For the blind playtest (`ga-blind-playtest`) and any human session. The observer does not help,
hint or explain. The player may think aloud.

**Log per beat** (keyed by `phase()` id; the game can log it from state):

| Field | How |
|-------|-----|
| enter / exit time | when `phase()` changes |
| attempts and outcome of each | beat cleared, beat failed (and the lose reason), quit |
| time to first purposeful action in the beat | first non-idle action that changes state |
| hesitations | gaps > 10 s with no input while `playing` |
| wrong-action repeats | the same `K:violate` action taken ≥ 2 times in the beat |
| actions per minute and distinct action types used | from the action log |
| help-seeking | hint or rules screen opened, "what do I do?" said |
| failure explanation | after each loss, ask "why did that happen?" and write the answer verbatim; mark correct / partly / wrong |
| self-rated difficulty | after each beat, one question: 1 (too easy) to 5 (too hard), 3 = right |
| quotes | any remark about boredom, confusion, frustration, delight |

**Signals: too hard**
- ≥ 3 failed attempts on one beat, or time in the beat > 2× plan.
- The failure explanation is wrong or "I don't know" (that is P1 in the blind-play severity
  scale: cannot understand why it lost).
- Input turns erratic after a failure: actions per minute up, distinct types up, hesitations
  down. That is flailing, the signal Hamlet tried to detect.
- Self-rated 5, or the player quits or asks to skip.
- Rising time per attempt across retries (the player is not converging).

**Signals: too easy**
- No failures in any test, twist or climax beat.
- Decisions under 1 s each, repeatedly, in beats planned at 3 or above (autopilot).
- One action type used almost exclusively (mono play that works).
- Beat finished in < 50 % of planned minutes. Self-rated 1. Remarks of boredom.
- The player cannot say what the rule is but wins anyway (the knowledge is not deciding).

**Signals: just right**
- Failures cluster in test, twist and climax beats, with correct explanations, and the next
  attempt succeeds.
- The player talks about the rule ("I kept too little in the vault") rather than the interface.
- Self-ratings of 3–4 in tests and climax, 2–3 elsewhere.

**After the session:** plot planned vs. observed difficulty (self-rating and attempts) per beat
next to the agent measurements. Disagreements among the three sources are the agenda for the
repair round. Route each to its owner per the harness: plan problems to this skill, rule
problems to `ga-domain`, feedback and readability to `ga-build` and
`ga-art-direction`. Retuning a number is not a fix for "I don't get it".


## Sources

Status: **opened** = the text or primary page was read when this skill was written (2026-11-30).
**bibliographic + secondary** = the citation was confirmed and its content checked through
secondary summaries, but the primary text could not be opened. **book** = a well-known book
cited by author, title and chapter.

### Flow and difficulty

- Csikszentmihalyi, M. *Flow: The Psychology of Optimal Experience*. Harper & Row, 1990, ch. 4
  "The Conditions of Flow". *Book* (chapter title and page 71 confirmed via table-of-contents
  search).
- Chen, J. "Flow in Games (and Everything Else)". *Communications of the ACM* 50(4), 2007,
  pp. 31–34. doi:10.1145/1232743.1232769. *Opened* (full text).
- Wilson, R. C., Shenhav, A., Straccia, M., Cohen, J. D. "The Eighty Five Percent Rule for
  optimal learning". *Nature Communications* 10, 4646, 2019. doi:10.1038/s41467-019-12552-4.
  *Bibliographic + secondary* (abstract-level summaries: optimal error ≈ 15.87 % for
  gradient-descent learners on binary classification).
- Lomas, J. D., Koedinger, K., Patel, N., Shodhan, S., Poonwala, N., Forlizzi, J. L. "Is
  Difficulty Overrated? The Effects of Choice, Novelty and Suspense on Intrinsic Motivation in
  Educational Games". CHI 2017, pp. 1028–1039. doi:10.1145/3025453.3025638. *Bibliographic +
  secondary* (abstract-level: 3 experiments, more than 20,000 sessions).
- Linehan, C., Bellord, G., Kirman, B., Morford, Z. H., Roche, B. "Learning curves: analysing
  pace and challenge in four successful puzzle games". Game design research proceedings, 2014, pp. 181–190.
  doi:10.1145/2658537.2658695. *Opened* (UCC research portal abstract; the PDF was refused).
- Isaksen, A., Gopstein, D., Nealen, A. "Exploring Game Space Using Survival Analysis". FDG 2015.
  *Bibliographic + secondary* (the PDF's TLS certificate had expired; content via the 2018 IEEE
  ToG extension's description: hazard rates and difficulty curves from simulated players).
- Gudmundsson, S. F., et al. "Human-Like Playtesting with Deep Learning". IEEE CIG 2018.
  doi:10.1109/CIG.2018.8490442. *Bibliographic + secondary* (match-three puzzle level
  difficulty predicted by a network trained on player moves).
- Roohi, S., Relas, A., Takatalo, J., Heiskanen, H., Hämäläinen, P. "Predicting Game Difficulty
  and Churn Without Players". Game design research proceedings, 2020, pp. 585–593. doi:10.1145/3410404.3414235.
  *Bibliographic + secondary* (168 bubble-puzzle levels, pass rate from learned agents).

### DDA and pacing

- Hunicke, R., Chapman, V. "AI for Dynamic Difficulty Adjustment in Games". Northwestern
  University, 2004 (users.cs.northwestern.edu/~hunicke/pubs/Hamlet.pdf). *Opened* (Hamlet,
  flailing detection, comfort and discomfort zone policies, quoted warning about DDA).
- Hunicke, R. "The Case for Dynamic Difficulty Adjustment in Games". ACE 2005, pp. 429–433.
  *Bibliographic only*. Not used for any specific claim.
- An adaptive pacing presentation describes estimating team pressure and changing when to introduce a new encounter.
- Player-selected assistance can change speed, damage tolerance and stamina independently.
- Schell, J. *The Art of Game Design: A Book of Lenses*, 3rd ed. CRC Press, 2019: ch. 14 "Game
  Mechanics Must Be in Balance", ch. 17 "Experiences Can Be Judged by Their Interest Curves",
  ch. 22 "Worlds Contain Spaces", ch. 28 "Good Games Are Created through Playtesting". *Book*
  (chapter numbers confirmed from the publisher's table of contents).

### Level structure

- Four-part platformer structure introduces, develops, twists and concludes one mechanical idea.
- An opening platformer level demonstrates how a harmless obstacle can teach a move
  before the next obstacle requires it.

### Space

- Lynch, K. *The Image of the City*. the academic publisher, 1960. The five elements: paths, edges,
  districts, nodes, landmarks. *Book* (elements confirmed via the Wikipedia summary).
- Totten, C. W. *An Architectural Approach to Level Design*, 2nd ed. CRC Press, 2019, section
  on organising sandbox spaces with Lynch's *Image of the City*. *Book* (section confirmed via
  the table of contents in search results).
- Taylor, D. "Ten Principles for Good Level Design". GDC 2013 (see the cited publication for the original discussion.
  recaps; only the first principle, "fun to navigate", is used here).

### Balance and economy

- Jaffe, A., Miller, A., Andersen, E., Liu, Y.-E., Karlin, A., Popović, Z. "Evaluating
  Competitive Game Balance with Restricted Play". AIIDE 2012. doi:10.1609/aiide.v8i1.12513.
  *Bibliographic*. The paper page refused automated access. The measures used here were read in
  Jaffe, A. *Understanding Game Balance with Quantitative Methods*, PhD thesis, University of
  Washington, 2013, ch. 4 "Introducing Restricted Play" (§4.2–4.3), which restates them.
  *Opened*.
- Adams, E., Dormans, J. *Game Mechanics: Advanced Game Design*. New Riders, 2012: ch. 4
  "Internal Economy", ch. 5 "Machinations", ch. 9 "Building Economies". *Book* (chapter list
  confirmed on designersnotebook.com; Machinations node types confirmed via the Machinations
  docs and lecture summaries).
- Schreiber, I., Romero, B. *Game Balance*. CRC Press, 2021, chapter “Transitive Mechanics and
  Cost Curves”. *Book* (chapter confirmed via the book’s table of contents).

### Numbers computed for this skill

- Spearman null probabilities (P(ρ ≥ 0.5) for 4–10 beats, the 10 % critical values): exact
  enumeration of all permutations for n ≤ 9, and 300,000 random permutations for n = 10, by
  the author of this skill on 2026-11-30.
- Binomial false-pass and false-fail rates for the dominance and first-beat gates: exact
  binomial tails, computed the same day.
- All other numeric defaults marked "ours" are design heuristics proposed for this harness.
  They are not taken from a source, and they should be calibrated against blind-playtest data.


## Spatial level design

This applies when the game has space: a map (turn-strategy, roguelite rooms), a scene to search
(investigation), a lobby or floor (management-sim), a board or network (builder-route,
logic-puzzle), or lanes (timing-arcade). Even a single-screen game has a spatial layout: the
screen itself is the level. Skip this file only for pure menu or story games.

### 1. Mental maps: Lynch's five elements

Kevin Lynch (*The Image of the City*, 1960) found that people build mental maps of a city from
five kinds of element: **paths** (routes they move along), **edges** (boundaries that are not
paths: walls, shorelines), **districts** (areas with a recognisable character), **nodes** (points
of focus where paths meet) and **landmarks** (reference points seen from a distance). Totten
(*An Architectural Approach to Level Design*, 2nd ed., in the section on organising sandbox
spaces) applies them to game levels.

| Element | In a Game-Anything world |
|---------|----------------------------|
| path | the route a customer, unit or signal travels. Keep it readable as a line on screen |
| edge | the board's border, a counter between staff and public, the gap between platforms |
| district | zones with distinct roles and looks: the warm-up court, the track and the equipment shed |
| node | where decisions happen: a workstation, a junction or a contested tile |
| landmark | a recognizable reference such as a clock tower, painted stair or damaged antenna |

Rule: guide the eye to the decision point. Use a landmark for an area the player navigates,
a consistent origin or scale for a device they inspect, and route cues for large networks.

### 2. Critical path and optional space

- The **critical path** is the shortest sequence of locations and actions that completes the
  beat's goal. Draw it on the layout sketch. It must be readable without guessing: the next
  step is visible from the current one.
- Optional space (side routes, bonus customers, hidden clues) is where embedded difficulty
  choices live (difficulty.md §1). Mark it clearly as optional, and make the reward visible
  before the cost is paid.
- Keep critical-path length per beat proportional to the beat's `minutes`. Backtracking on the
  critical path is a pacing defect unless the backtrack itself teaches something (the room is
  now different).

### 3. Sightlines and goal visibility

- **Show the goal before the path.** At the start of each beat the target (exit, flag, the
  threatened building, the target band on a graph) is in view or pinned in the HUD. A player
  who can see where they are going plans. A player who cannot see it wanders.
- **Frame the first view.** Frame the first actionable object and where an action can send the player, signal or item.
  A close-up, board view or moving camera can each do this.
- **Reveal threats before they act.** An enemy, a queue or a rumour is visible at least one
  decision before it can hurt the player, so a loss is always legible.
- **Use leading lines** (roads, light, colour gradients, moving particles) toward the node that
  matters now.

### 4. Gating

| Gate type | Opens when | Use for |
|-----------|-----------|---------|
| hard gate (lock and key) | an item or state is reached | sequencing beats strictly |
| skill gate | the player can perform an atom | checking a practised atom before moving on |
| knowledge gate | the player applies the rule correctly (the door opens only for the right classification or a balanced budget) | the preferred gate in Game-Anything: the rule *is* the key |
| soft gate (pressure) | the player chooses to accept risk | tests and optional challenges |
| time gate | a day, turn or event arrives | management and sim games; foreshadowed in advance |

Every gate shows what opens it. A gate the player cannot read is a P1 defect.

### 5. Readability

Dan Taylor's GDC 2013 talk "Ten Principles for Good Level Design" opens with a principle that a
good level is fun to navigate: the player should always know where to go. Concretely:

- **One visual language.** The same colour, shape and motion mean the same function everywhere
  (a distinctive outline for interaction, a reserved motion or symbol for danger). Write the table into the
  art bible (`ga-art-direction`) so art and level design agree.
- **Silhouette and contrast first.** Interactive objects separate from the background at a
  glance: value contrast before hue. The `readability` gate checks text contrast ≥ 4.5:1. Hold
  interactive objects to the same intent.
- **Affordances are honest.** What looks clickable is clickable (`data-ga-action`), and what is
  not does not look clickable.
- **Density.** At most 3–4 things competing for attention in a teach beat. Raise density as a
  difficulty knob only in tests and the climax.
- **State is visible in the world.** The rule-relevant quantity (an order queue, opening width or troop count) is drawn as a physical amount, not only as a number in a panel.
- **Layout stability.** Keep each cue anchored to its object, instrument or screen region. If the camera
  or play layout changes, show where the cue moved before the next decision.
- **Screen budget.** At each supported viewport, make the target, forecast and likely result
  readable together. Reserve the relevant part of the frame for motion and input. Place score or
  progress on an instrument, context cue or small overlay where it leaves that area usable.

### 6. Spatial pacing

- Alternate open and enclosed areas (or calm and busy screens) to mirror the intensity curve. A
  rest beat is a calm, open space with the payoff in view.
- Place the first appearance of a new element where the player has room and time: no threats
  in the same frame.
- Reuse a space under new conditions for twists (the same lobby on the run day). Familiar
  space with new rules makes the twist legible.


## Find the first demand that changed

Sketch the route as decisions. Mark the first place a cue is visible, the last place a response works and the cost of a wrong guess. If the first two are reversed, move the cue upstream. If players see it but lack a response, change the space or tool availability.

### Block out a jump using the actual controller

Run off a flat ledge at the speed available in the room. Measure the landing position at the destination height for a short tap, a held jump and a late takeoff. Repeat from the checkpoint. A jump reachable with a full runway may be impossible after respawn.

Suppose a held jump travels 4 tiles at cruise speed but only 2.6 from the checkpoint. With a 3-tile gap the original route works and the retry fails. Move the checkpoint back until the player can build speed. Test the shortest runway again before changing gravity everywhere.

Teach release height above a floor. Lower a ceiling over the same jump. Then put a moving platform beyond it. Watch where attempts diverge.

| First problem | Change one thing | Replay |
| --- | --- | --- |
| Head hits ceiling before the hazard enters view | Reveal the ceiling from the approach | Jump on first sight |
| Landing works only at one platform phase | Add a safe ledge to watch a cycle | Arrive early and late |
| Player dies learning the second jump and repeats a solved corridor | Move the checkpoint to the observation ledge | Restart with the real saved velocity and platform phase |

### Check dependencies in a quiet level

Trace a locked archive backward from the exit. The seal is inside the study, the key is in the courtyard and the clue to its hiding place is in the archive. A player who guesses the spot can finish while a careful reader stalls. Move the clue to the gate. Walk the intended path and the key-first shortcut. Check that finding the clue late never asks the player to collect the key twice.
