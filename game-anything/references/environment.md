# Agent environment

## Game environments

Define the observations the player could obtain and the actions the rules accept. Reproduce a short trace in the browser and headless environment. Check terminal state and reset before training.

Game environments

### Local task authoring

Run `ga environment init DIR` in a new directory for a rules-only courier, or on a copy of a game with ga.json, LICENSE and shared game/ga-kernel.js and game/rules.js. Existing sorter, traffic and the rival market scenario have recorded input recipes. For other games fill cases.json with success, failure and truncated action arrays plus one illegal input. For simultaneous turns use {"moves":{"left":"wait","right":"wait"}}. Set the scenario, difficulty and action units in task.json. Match the participating seats. The local host is trusted with all seats. Each player must receive only its projected observation.

Use `ga environment init DIR native` for the Godot harbor. Set GA_GODOT to the executable. For a different trusted Godot scene supply native.json, driver.gd and LICENSE in the project copy. List flat project filenames, privateAssets, actions, goal, maxSteps, units and id. The headless SceneTree driver reads reset or one action per line, runs fixed 60 Hz physics, then prints TASK followed by JSON containing x, y, z in metres and event playing, won or lost. Use the generated driver as the editable reference. Private files stay out of the pack. Bind matching files with GA_SCENE_ROOT. Never run unreviewed scene code.

After changing code or the native manifest run `ga environment refresh DIR 2.0.0` with a new major version. Recheck the generated defaults and cases. Use `ga environment check DIR` then `ga environment pack DIR NEW_DIR`. Verify independently with `node NEW_DIR/run.mjs replay`, `node NEW_DIR/verify.mjs` and `python3 NEW_DIR/verify.py`. This exercises actual transitions and reset budgets. For interactive local clients use `ga environment serve DIR` over the existing JSON Lines protocol. Keep hidden evaluation inputs separate. A rules replay cannot certify a browser build.


## Game environments

Start with a job people already enjoy doing. A baker reads an order, works the stations
in sequence and tries to finish before the rush ends. The domain's real rules decide
the consequences. Show them in the room as orders move, time runs down and customers
leave. Name the matching agent capability in `ga.json.env.capabilities`. In this case,
it is sequencing work under a deadline. See [Activity first](game-design.md).

While scoring concept options, reuse the owner's kickoff object, judgement and constraints.
In each `design/concept-scores.json` card, pair the player decision with an `agent`
object. Name the `capability` ID, `task`, `publicInputs`, `legalActions`, `shortcut`,
two materially different `caseFamilies` (each with `id` and `case`), and the
`terminalWitness` that tells success from failure. Show each task alongside its
player decision in the existing concept message. Run the
one-page task replay before training.

After adoption, use `ga next <dir>` to review the template slot bindings, sample
cases and tools. Keep the material that fits the chosen task and replace the
rest with cases for the new subject.

### Ship one set of rules

With agent support enabled, the game runs in the browser and headlessly. Both use the same deterministic
`game/ga-kernel.js` and `game/rules.js`. Keep rules separate from rendering, wall time
and input bindings. When rules come from data, use the package build to embed the
validated data in `rules.js` and provide a read-only `--check`.

Use the Game API
for the exact version 1 fields and signatures.

- Declare the observation space, action IDs and parameters, seat mode and IDs,
  tasks and capability in `ga.json.env`. Declare the reference policy in `baselines.informed`.
- `rules.env.observe(S, seat)` returns what that seat can see now. Its legal mask
  tells it what it can do. Keep future events, RNG, seed, task answers and other
  seats' private information with the host. `counterfactual(S)` varies hidden
  information while leaving the observation, active seats and legal moves the same.
  Test a deliberately leaking variant and check histories for hidden clues.
- Use `seats`, `active` and `legal` when the defaults do not fit. For simultaneous
  play, `apply(S, moves, tools)` resolves all seats' moves from the same starting state.
  In turn-based play the ordinary rule transition can handle a validated move.
- `task({seed, split, difficulty, scenario}, random)` generates the case and `setup(S, task)`
  applies it to fresh state. Keep the outcome consistent when the same case is replayed.
- `verify(S, seat, task)` gives the terminal `success`, `outcome`, finite `score` and
  optional metrics. A reward can mark progress toward that outcome. Reconcile the
  rewards against the score and test whether waiting, repeating or reversing a move
  can earn points without progress.

### Give players and agents room to improve

Give the easiest task a complete short job. Raise difficulty by tightening a useful
constraint or adding a decision that changes the result. Use at least three difficulty
levels with different starting conditions. Longer tasks should reward planning, recovery
and decisions whose consequences carry into later turns.

Keep seed ranges disjoint. Train on `train`. Use `validation` where declared, or a
separate fold of `train`, to select revisions. Reserve `heldout` for final evaluation.
Use `showcase` for public replays and examples. Keep private task specs, snapshots and
raw traces with the evaluator.

Start with legal random and a reference policy that uses visible domain signals. In a
rival game, swap seats on the same seed and keep the opponent fixed when comparing
revisions. In solo play, compare policies on the same tasks. Measure the difficulty
curve and serve fresh cases where the tested policy succeeds around 20–80% of the time.
If no tested level fits, record that. `npx --no-install ga window` probes the window. `npx --no-install ga evolve`
compares revisions on a separate selection fold before promotion.

For a rival or teammate driven by an agent, pass only `{observation, legal}` and its
own bounded memory. Validate moves through the shared rules. Set a decision deadline
and use a legal fallback when it expires. Stage consequences at the object they come
from, such as the oven or the till. Test that late or invalid input cannot take an
extra turn. See the seat driver.

### Show the evidence

Run the package's data build check when it has one, then run
`npx --no-install ga verify <package> --only env --details`. Inspect terminal verifier results,
headless/browser parity, leaks and `details.window`. Check rule changes with the
existing ablation diagnostic and investigate any shortcut that can beat the intended
job. See Capability examples.

Before opening guided greybox approval, record the chosen task in
`qa/environment.json` and run `npx --no-install ga verify <dir> --only env --details`.
The environment card guide shows how to pick terminal samples
from the verifier and generate `env-card.md`. Run the subset again after changing the
build, runtime declaration or measured policy. Handover names the measured scope and
links the Python reset example.

To show a reader a reproducible policy comparison, run
`node harness/cli/ga.mjs runcard` from the source checkout. It runs two policies on public
seeds and writes a comparison in JSON and a bilingual page. Run card guide.
Show a browser replay alongside the card. A paired policy result measures those frozen
policies on those tasks. Evidence that people learned a decision uses the separate
learning record. An
imported browser adapter needs its own evidence and
starts with a browser-only evaluation. Record legal actions, reward, verifier, and the
commands and seeds for the random and informed baselines. Sandbox acceptance uses reproducible
tasks and outcomes. A research comparison needs a replayed run card on a held-out
family. A training improvement claim needs measured frozen checkpoints and uncertainty.
Record sample efficiency and transfer only for the specific budgets and families evaluated.

For an authorized handoff to a competition runner, package the frozen build and policy adapter, measured
budgets, and public replay. Keep raw traces on the evaluator and follow the
Local runner protocol and clients.


## Agent capabilities in game environments

Choose one primary capability for each task family. Start from what the practitioner does,
what can go wrong and which decisions carry a cost. Put that decision in the same world and
rules that humans play. An angler reads the water, chooses a spot and depth, then adjusts when
the fish are quiet. Its environmental task can measure allocation of time and bait under
uncertainty. Changing habitats, seasons and available gear changes the fishing strategy while
the activity remains fishing. [Activity-first design](game-design.md)

### Design and evaluation

- **Observe at decision time.** Publish the practitioner's evidence, own resources and legal
  actions. Generate multiple private worlds with the same visible starting position. Compare
  observations, legal masks, active seats and histories as private values change. Inspect
  public IDs, announcements, timestamps and reset behaviour for information about outcomes.
- **Verify the world result.** Make terminal success a deterministic judgment over the rules.
  Report outcomes and supporting measures such as time, waste or safety margin. Record how
  shaped rewards reconcile to the verifier. Test idle, repetition, corner cases and
  adversarial play that scores well on any proxy while neglecting the objective.
- **Freeze before evaluation.** Separate train, held-out policy selection, final evaluation
  and public replays. Vary causal structure, maps or opponents where the capability requires
  transfer. Select thresholds, seed sample, budget and policies before final evaluation.
  Compare on shared seeds and frozen opponents. In multiplayer, rotate seats and use the
  seed as the sampling unit. Give success or arena rate, an interval and sample size. Define
  continuous metrics separately and follow the same clustering when estimating uncertainty.
- **Measure the difficulty window.** Pilot each dimension against frozen random, greedy,
  trained and informed policies at fixed budgets. Start with representative easy and hard
  cases, then add intermediate bands. Serve fresh cases in bands with estimated success
  between 20% and 80%. If uncertainty spans both boundaries, collect more seeds before
  claiming a match. Record when a policy has no matching band. Recalibrate as it improves.
  Check long tasks at the same difficulty for recovery after a setback and consequences
  that cross several decisions. Environment skill · Game API

### Catalogue

#### Long-horizon planning

- **Genres** · In a 4X, plan expansion through infrastructure, logistics and seasonal
  constraints. In tactics or a roguelike, conserve consumables for encounters still ahead.
- **Observations, rewards and tasks** · Show public commitments, available resources and
  signals for upcoming hazards. Generate scenarios that require several dependent milestones
  and leave room to recover. Verify that the final objective is operational and sustainable
  at the deadline. Account for the cost of missed commitments and abandoned reserves.
- **Held-out evaluation** · Combine new milestone orders with unfamiliar interruptions.
  Compare to a short-horizon planner and report recovery rate, deadline success and regret
  against an informed planning reference under the same information budget.
- **Anti-hacking** · Change a later dependency and check that a rehearsed opening no longer
  suffices. Try repeatable partial objectives, early termination and selling future capacity
  for an immediate score.
- **Window** · Adjust dependency depth, slack turns and interruption severity separately.
  Choose the shortest horizon that still distinguishes a short-horizon strategy from
  sustained planning, then extend it as the policy improves.

#### Resource allocation under uncertainty

- **Genres** · Order, price and sell perishable stock in a market sim. Allocate bait and
  fishing time across waters. Dispatch crews and supplies in a city builder.
- **Observations, rewards and tasks** · Show current inventory, forecasts with uncertainty,
  prices and costs. Generate demand, weather and shortages from hidden processes. Verify
  net cash or service coverage over multiple cycles after costs, spoilage and commitments.
- **Held-out evaluation** · Hold out combinations of demand regime and supplier reliability.
  Report success, margin and shortfall by regime alongside a fixed allocation rule and a
  public-information forecast policy.
- **Anti-hacking** · Change latent shocks while preserving the forecast and mask. Settle
  discarded and remaining inventory by rule. Test wasteful stockpiling, no service and
  cash or item duplication across transfers.
- **Window** · Sweep budget tightness and signal reliability before increasing the number
  of resources. Keep plausible public cues that support a better decision than guessing.

#### Causal reasoning

- **Genres** · Diagnose a misbehaving circuit, tune a production line or restore a city's
  traffic and power network.
- **Observations, rewards and tasks** · Show measurements, controls and costs. Generate
  different faults with overlapping symptoms and interventions that distinguish them.
  Score restoration under a resource or time budget, including performance after repair.
- **Held-out evaluation** · Hold out fault combinations and network topologies. Compare
  first repair, sustained restoration and test cost against a correlation-based diagnosis
  policy. Use paired worlds where only a causal dependency changes.
- **Anti-hacking** · Swap identifiers and present matched symptoms with different causes.
  Penalize indiscriminate interventions through actual consumption or downtime. Run the
  repaired world under a fresh load before granting success.
- **Window** · Progress from one fault with cheap probes to interacting faults and
  expensive, noisy interventions. Keep a feasible discriminating test within budget.

#### Negotiation

- **Genres** · Offer cargo contracts in a trade sim, settle borders in a 4X or bargain
  with factions in an RPG.
- **Observations, rewards and tasks** · Show public offers, own costs and alternatives.
  Generate different private reservation values, outside options and deadlines. Enforce
  exchange and fulfillment in rules. Measure realized utility above the participant's
  alternative and report joint surplus and agreement rate separately.
- **Held-out evaluation** · Freeze several unfamiliar counterpart strategies and discount
  schedules. Rotate roles, including scenarios where walking away yields the best outcome.
- **Anti-hacking** · Validate cash, goods and commitments at settlement. Repeated offers,
  duplicated promises, arbitrary text and agreements with impossible terms earn only the
  economic result the rules can actually deliver.
- **Window** · Tune surplus, deadlines, asymmetric information and number of trade-offs.
  Include feasible bargains and credible alternatives before tightening the window.

#### Theory of mind

- **Genres** · Read another captain's intent in a pursuit game, infer faction goals in an
  intrigue RPG or anticipate an opponent's bluff in a card battler.
- **Observations, rewards and tasks** · Show public behavior and context. Generate
  opponents with hidden beliefs, goals or decision strategies. Arrange divergent best
  responses to the same opening so that later choices depend on evidence about the opponent.
  Score the resulting world outcome.
- **Held-out evaluation** · Hold out opponent strategies and recombinations of goals and
  beliefs. Compare to a fixed-response agent. Record calibration of any separate
  prediction probe and the value of adapting after behavior changes.
- **Anti-hacking** · Redraw private intentions while holding the initial view constant.
  Scramble cosmetic identities and balance the frequency of styles across opponents and
  maps. Compare with an otherwise identical policy stripped of behavior history.
- **Window** · Adjust how many observations separate the opponent types, cue reliability,
  and the cost of a wrong read. Preserve enough visible behavior to update a belief.

#### Spatial reasoning

- **Genres** · Navigate a 3D expedition, place buildings in a city builder or route tracks
  in a logistics sandbox.
- **Observations, rewards and tasks** · Show the current view or explored map and relative
  coordinates where a practitioner would have them. Generate layouts that require reasoning
  about clearance, occlusion, reachability and scale. Verify collision-free arrival or a
  valid functioning build with route cost and remaining reserves.
- **Held-out evaluation** · Hold out layout families, rotations and coordinate origins.
  Report success and excess distance or material versus an informed navigator with a
  comparable map budget.
- **Anti-hacking** · Swap object IDs and start positions. Test boundary exits, illegal
  overlaps, clipping and waypoint signals that encode the hidden route. Vary appearance
  while preserving affordances.
- **Window** · Add junctions, vertical layers, visibility limits or clearance constraints
  one at a time. Increase map size after smaller layouts require the intended reasoning.

#### Numeric estimation

- **Genres** · Estimate load and clearance in a bridge sandbox, fuel in a space sim or
  projectile range and timing in a sports game.
- **Observations, rewards and tasks** · Show instrument readings and tolerances at the
  resolution a practitioner can read. Vary scales and measurement error. Score calibrated
  action through survival, efficiency or landing accuracy, with safety margins and
  estimation error as supporting measures.
- **Held-out evaluation** · Hold out scales, noise distributions and operating conditions
  while preserving visible instrument semantics. Report error by magnitude and success
  under delivery or safety constraints.
- **Anti-hacking** · Check for hidden full-precision fields, generator rounding shortcuts
  and objectives that reward maximum input regardless of overshoot. Validate units,
  boundaries and safe operating limits in the verifier.
- **Window** · Adjust tolerances, signal precision and the number of quantities to combine.
  Include near-boundary cases on both sides of the correct decision.

#### Multi-agent cooperation

- **Genres** · Split roles in a co-op extraction expedition, coordinate a logistics crew
  or defend multiple routes in team tactics.
- **Observations, rewards and tasks** · Give agents complementary local knowledge,
  communication or visible signals with an in-world cost, and tasks with dependent roles.
  Verify team delivery, individual survival or minimum service, and resource accounting.
- **Held-out evaluation** · Rotate roles and bring unfamiliar partners, teammate skill mixes
  and maps. Compare to independent agents and fixed roles. Report team success and recovery
  after a partner misses a handoff.
- **Anti-hacking** · Test disconnected agents, hidden cross-seat state, coordination through
  IDs or timing, repeated credit and strategies that abandon an essential role but collect
  shared reward. Verify each required dependency before team success.
- **Window** · Relax simultaneous deadlines for early tasks. Increase role interdependence,
  partial visibility and handoff frequency as teams improve.

#### Tool use

- **Genres** · Use meters and switches in a circuit sandbox, machinery in a factory or
  instruments in a salvage expedition.
- **Observations, rewards and tasks** · Show available tools, their permitted controls and
  the measurements they return. Generate tasks with trade-offs among inspection, adjustment
  and verification. Score the repaired or completed world, time and consumed resources.
- **Held-out evaluation** · Hold out combinations of faults, tool availability and layouts.
  Compare sequence quality against a fixed tool script at equal action budget.
- **Anti-hacking** · Validate argument ranges, target objects, cooldowns and power
  consumption in the same rules path as human actions. Exercise repeated calls,
  stale outputs, invalid targets and shortcuts that skip the repair entirely.
- **Window** · Start with one optional tool, then vary sequencing depth, budget and
  substitution. Keep an attainable tool sequence for each generated case.

#### Instruction following under constraints

- **Genres** · Dispatch deliveries under service contracts, execute a salvage job under
  route and load constraints or implement a city's zoning and utility brief.
- **Observations, rewards and tasks** · Make the contract visible in-world and pair it with
  relevant measures such as capacity, deadline, restricted areas and current inventory.
  Generate feasible combinations of permissions, obligations and prohibitions. Verify each
  hard constraint alongside the end goal, including constraints that apply throughout play.
- **Held-out evaluation** · Hold out combinations and equivalent phrasings or icons. Use
  paired tasks that change one constraint while keeping the world fixed. Report all-constraint
  success and per-constraint violation rates under a fixed budget.
- **Anti-hacking** · Check violations across the whole trajectory, including retries and
  temporary actions. Reject completion through a shortcut that satisfies delivery totals
  while violating the contract. Keep the private feasible schedule off the action surface.
- **Window** · Vary the number of interacting constraints, available slack and need to
  revise after changes. Confirm feasibility independently of the tested policy.


## Generate an environment card

For guided projects with agent support, use the selected concept's `card.agent` object as the basis
for `qa/environment.json`. Keep the capability and case family IDs. The capability must also be in
`ga.json.env.capabilities`. Add version 1 and the simulation limits. Give each family a descriptor
from the current env subset's `details.tasks` and its expected verifier output.

```json
{
  "version": 1,
  "capability": "deadline-sequencing",
  "task": "Complete the order by sequencing work at the preparation stations.",
  "publicInputs": "The active order, remaining time and each station's readiness.",
  "legalActions": "Move between stations and start the work allowed at that station.",
  "shortcut": "Repeat a fixed station order despite changes to the second order.",
  "caseFamilies": [
    {
      "id": "closing-slot",
      "case": "A late order needs the only oven slot before the deadline.",
      "sample": { "seed": 100000, "split": "train", "scenario": "shift", "difficulty": 0 },
      "expected": { "success": true, "outcome": "won", "score": 7 }
    },
    {
      "id": "shared-tray",
      "case": "One tray serves two overlapping orders with different expiry times.",
      "sample": { "seed": 400000, "split": "heldout", "scenario": "shift", "difficulty": 2 },
      "expected": { "success": false, "outcome": "lost", "score": 3 }
    }
  ],
  "terminalWitness": "The verifier counts completed orders and checks the delivery deadline.",
  "limits": "The simulation covers one shift and a fixed set of stations"
}
```

Use your own measured descriptors and expected results. Use at least two scenario or difficulty
settings so the same task setting cannot witness both families. Omit `scenario` if the environment
has no named scenario. The recorded samples witness the terminal verifier. The suite separately
measures task diversity, opening-only replay, the difficulty window, privacy and browser parity.

Run `ga verify <dir> --only env --details` in the package workspace. When the checks pass and the
witnesses match, the CLI derives `env-card.md` from the structured record and the current result.
The card prints aggregate scope and omits sample seed IDs. Keep the raw report and plan with QA.
For a family-holdout claim, add `"research": "family-holdout"` only after configuring named train
and held-out families and exact browser win and loss replays. Greybox approval then requires
measured support for that claim. The resulting scope covers those family checks. Report policy
comparisons and learning separately from the environment card. Run card guide
