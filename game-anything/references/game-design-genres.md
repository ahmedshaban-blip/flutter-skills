# Game design: genres

## Genre cards

Start with [the activity](game-design.md). Find who uses the knowledge, what
they do for pleasure or under pressure, and what makes them better at it. Read the matching
commercial genre card alongside `design/knowledge.json`. Specify which rule changes a repeated
decision, what the player touches, and what the camera shows when the decision works or fails.
Record the source and simulation boundaries in the knowledge map. Use knowledge ablation internally
to check whether changing a domain rule also changes how a player wins.

Size the game to the activity. Fish in one watershed can carry a complete fishing minigame. A larger
domain can carry a campaign when later regions, opponents or contracts make the player use
different parts of it. Let the player accumulate catches, allies, territory or working designs
through play. Those collections give the player a reason to try unfamiliar parts of the system.

### Domain → strongest genres

| Domain | Strongest genres | What the rules govern |
|---|---|---|
| History and civics | 4X / civilization strategy, RTS, Turn-based tactics, Visual novel / narrative adventure | Institutions and technologies change each civilization's campaign. Terrain and supply shape maps, and public obligations change what characters can commit to. |
| Physical and human geography | City builder, RTS, Survival / crafting | Terrain, climate, water, transport and land use govern settlement viability, field supply and expedition routes. |
| Economics and industrial engineering | Tycoon / production chain, Builder / route logistics, Management sim, Auto-battler | Rates, queues, working capital and scarcity drive output, staffing and roster investment. |
| Language, rhetoric and literature | Story-driven RPG, Visual novel / narrative adventure | Register, address, rhetoric and subtext change behavior and the available routes through dialogue and combat. |
| Telecommunications, electronics and computing | Simulation sandbox, Puzzle | Circuit laws, signal paths and timing make devices work. Logic and dependency order determine whether an arrangement can run. |
| Physics and materials science | Simulation sandbox, Turn-based tactics, Action RPG, Third-person action, FPS, Platformer / metroidvania, Racing, Sports | Motion, grounding, signal propagation and material response govern reach, aim feedback, recovery, grip and contact. |
| Chemistry | Simulation sandbox | A bounded virtual process model makes conservation, rates and equilibria govern which designs meet the operating target. |
| Biology and ecology | Fishing, Survival / crafting, Tower defense | Species, habitat, season and feeding behavior govern the catch. Resource renewal and population pressure change route and defense choices. |
| Law, journalism and historical method | Detective / deduction, Visual novel / narrative adventure | Source independence and chronology govern what can be proved, and who witnessed a commitment governs what can be enforced. |
| Mathematics and statistics | Puzzle, Roguelike / roguelite, Deckbuilder, Tower defense, MOBA-style arena | Constraints determine solvability, conditional odds drive builds and draws, and geometry and opportunity cost determine coverage and rotations. |
| Music and acoustics | Rhythm | Meter, phase, articulation and timing determine whether a part holds together with the ensemble. |

### Required fields

| Field | What to specify |
|---|---|
| **Core verb** | The repeated action that gives the game its identity. |
| **Fantasy** | The player's role and what they want to accomplish in this world. |
| **Knowledge fits** | The domains that fit, their rule families and a concrete mistake that changes play. |
| **Screen** | The edge-to-edge place, camera, inhabitants, and the world object touched for each verb. Choose on-object indicators, a compact overlay, an edge strip or context-only controls based on the decisions and the viewport. In a deckbuilder, the deck is an object and an effect acts on its world target. |
| **Examples** | Two distinct pitches showing how the same verb fits different settings, eras and scopes. Derive the new pitch from its own activity and constraints. |
| **First minute** | A purposeful world action within 30 seconds, with the first consequence visible in the scene. |
| **Ask** | Optional clarification topics and defaults to fold into the harness's single clarification round. |
| **Tension** | A decision with a real cost, and what the player can see before committing. |
| **Feel** | Immediate, local action feedback. |
| **Ceremonies** | Two or three significant outcomes with framing, motion and sound timed to the result. |
| **Playable trial** | Name one decision, the rule that changes its consequence, and the ordinary inputs and snapshots needed to replay it. Use visible outcomes and a held-out task in the same simulation. |
| **Design examples** | Describe a complete design move first. An optional reference line can name a specific system, effect or staging choice to study. |
| **Traps** | Genre-specific failure modes that undermine the core loop or make outcomes hard to read. |
| **Edu trap** | The shortcut that would turn this genre into a quiz or reader and the win-relevant mechanic that guards against it. |
| **Scale** | A production slice has at least 60 minutes of distinct content reached through ordinary play and a working loop between runs or milestones. Size the full release in maps, factions, systems, stages or hours. A narrow standalone minigame has its own scoped release target. |
| **Agent challenge** | The capability practiced across an episode, a difficulty lever, the rules that verify the result, and the scenario families held out. |
| **Later** | Production milestones that follow a playable slice, ordered by the dependency they need to prove. |

### Prove the verb, then expand across sessions

1. **Write a one-question prototype brief.** Record the player verb, a timebox (start with an hour),
   the observation to capture and an explicit `KEEP IF` and `KILL IF`. For a factory, ask
   “Can a fresh player spot the limiting station by watching the line?” Keep if the player redirects
   feed to the starved station and shipment rate rises. Kill if players need a spoken explanation
   of the queue to act. Retune if they recognize the right station but miss its overly small input socket.
2. **Greybox the smallest complete scene that answers it.** Show one safe interaction, repeat it
   under pressure and combine it with a familiar constraint. Check the critical route from start
   to finish and every one-way gate at the real controller's scale. Script start, action, result
   and retry. Use debug readouts to measure the decision and keep them outside the player surface.
3. **Make the call from an uncoached play.** Apply the brief's criteria. Watch whether a fresh
   player acts on purpose within 30 seconds, reads the result and tries again on their own. RETUNE
   when a specific parameter explains the miss, then run the same test. Record the observed action,
   result and decision.
4. **Build one end-to-end vertical slice.** Include a real win and loss, a representative
   knowledge decision, repeatable play, representative art and sound, and a staged climax.
   Give routine actions small local cues. Reserve the largest changes in framing and sound for
   the ceremonies and keep the result readable with muted audio and reduced motion.
   Use distinct routes, opponents or objectives to fill the hour and show how outcomes change
   the player's next run or milestone. [Slice evidence](production.md#vertical-slice)
5. **Budget content milestones by the production risk they retire.** Prove a second map, faction
   or quest whose rule mix changes the optimal play. Then expand the roster and campaign in
   batches, with play, replay and relevant harness checks at each milestone. Carry forward the
   implemented systems, versioned content, save state and remaining playtest findings so the next
   session can resume from a working build.

### Make the same game an agent environment

Use the card's challenge to pick a task family whose outcome the game rules can verify. Give the
agent the observations and actions available to its seat. Keep winning sequences, hidden opponent
state and verifier internals out of task descriptions and observations. Test on held-out scenario
families as well as fresh seeds, and tune difficulty from measured success so the next tasks sit
just beyond the current policy. Include an episode long enough for early decisions to affect later
outcomes. Compare policy iterations on held-out tasks, with self-play and past opponents where
there are opposing seats. Human players encounter those same rules, characters and consequences.


## Action RPG

- **Core verb** Fight, loot, equip and refine a build that changes how the next real-time encounter
  plays.
- **Fantasy** Develop a build and put it under pressure in the field.
- **Knowledge fits** Materials science and mathematics govern visible resistance, thresholds,
  cooldown and build synergy. High nominal impact delivered slowly can fail against a short exposed
  window. Conduction paths and interrupt thresholds reward builds with different timing and
  targeting.
- **Screen** Third-person follow for spacing or fixed rooms for readable party and enemy positions. Show cooldowns on the avatar, weapon or a compact HUD.
- **Examples**
  - A 1970s stunt performer chains slides through a one-arena robot show, trading momentum for control.
  - A fantasy desert caravan guard changes equipment between towns to handle heat, reach and enemy movement.
- **First minute** Clear one small group with basic strikes, install a visible new fitting at the
  nearby anvil, then see it break a guardian's outer stance on the next encounter.
- **Ask** Perspective, gear progression and the cost of changing a build.
- **Tension** A fast fitting handles swarms but cannot interrupt a large construct alone. Heavy
  fittings force early commitment and leave more recovery time.
- **Feel** Each fitting changes the stance or reach immediately. Weak, absorbed and interrupted
  impacts have distinct silhouette and audio responses.
- **Ceremonies**
  - A guardian's stance break keeps its exposed joint central and drops the background sound for one
    beat.
  - A major drop settles as a physical part on the floor and the anvil montage shows the hunter
    fitting it to their weapon.
- **Playable trial — Storm salvage**
  - **Decision.** Swap rigging and recover loose cargo while the deck pitches. A brace changes how much load a winch can move at a given angle.
  - **Evidence.** Put the same load on wet and dry decking. Let the player see when a cautious reposition secures it and when a fast pull loses it. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Hold out waves and cargo layouts. Score completed lifts against actual cargo integrity and safe time remaining. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Let a specialization change what a move does within a build.

    Reference: Last Epoch’s skill specialization.

  - Give each combination of skills and equipment its own combat plan.

    Reference: Path of Exile’s skill and equipment combinations.
- **Traps** Random attribute noise and scale-matched enemies can erase build breakpoints.
- **Edu trap** A materials quiz that awards higher gear numbers leaves the fights interchangeable.
  Require fitting choice and material interactions to change which enemies can be interrupted and
  when.
- **Scale**
  - **Vertical slice** At least 60 minutes across foundry wings with different enemy
    combinations, two builds that open different fights and a staged boss. Boss parts unlock a
    new build route back through the forge.
  - **Full content** Add a region with new resistance combinations, then 5–7 regions, 40+ meaningful
    gear parts, multiple bosses and 25–40 hours of campaign and build play.
- **Agent challenge** Build adaptation under delayed loot. Vary exposed-window lengths and the
  parts offered. Verify a full wing clear within the recovery budget. Hold out enemy-family and
  loot-pool combinations.
- **Later** Add rarer loot tiers after the base sets produce distinct time-to-interrupt and
  area-control outcomes.


## Auto-battler

- **Core verb** Recruit, position and combine units, then release them to resolve a round
  autonomously.
- **Fantasy** Assemble a lineup whose interactions pay off once the match starts.
- **Knowledge fits** Combinatorics and economics drive roster synergy, formation and saving. A wide
  formation may minimize shared hazards yet break adjacency bonuses. Budget preserved across rounds
  can buy a counter just when it becomes decisive.
- **Screen** Use a full-board view or a side-on contest with clear positions and resolution order. Mark synergies on the affected units.
- **Examples**
  - Draft a five-bot team for a single orbital league match. Charging order determines who stays powered.
  - Build a season-long 1920s relay club. Runners hand off on marked track segments and fatigue changes the best order.
- **First minute** Recruit one defender, shift it a tile in front of a scout and pull the chain.
  Watch the first targeting rule play out against an openly previewed rival formation.
- **Ask** Draft cadence, scouting visibility and whether roster growth lasts between matches.
- **Tension** Buying a support unit now can amplify two neighbors or spend the money for a visible
  rival's next counter. Formation protects one vulnerable unit while exposing another.
- **Feel** A moved unit projects linked partners on the floor. A triggered ability has an origin,
  path and recipient even in a crowd.
- **Ceremonies**
  - Round release drops the barrier on a drumbeat and the camera pulls wide.
  - In a comeback win the defeated formation falls quiet, the surviving one gathers and the
    standings advance in the rail.
- **Playable trial — Freight yard dispatch**
  - **Decision.** Place shunters, cranes and inspectors, then watch dispatch resolve. Crane reach affects which loads can be cleared before the departure window.
  - **Evidence.** Keep the roster fixed and move one crane. Show the missed reach and the train that waits for that load. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose the preview and public queue. Score punctual trains on held-out freight mixes, with an event log linking outcomes to placement. Compare informed and baseline runs with matching seeds.
  - [Design and review examples](game-design-teardowns.md)
- **Design examples**
  - Show both formations and their active alliances before the round resolves.

    Reference: Dota Underlords’s opening formation and alliance effects.

  - Order the team so that each effect visibly triggers the next.

    Reference: Super Auto Pets’s ordered effect chains.
- **Traps** Live redeployments remove the commitment. Unclear target priority makes spectators feel
  cheated.
- **Edu trap** Upgrading units through fact prompts makes lineup choice irrelevant. Make economy,
  placement and interaction guarantees decide who survives.
- **Scale**
  - **Vertical slice** At least 60 minutes of draft and tournament play across arenas with
    different formation constraints, counter lineups and finals. League promotion changes the
    draft pool and next bracket.
  - **Full content** Add cross-family counters, then 6 arenas, 50+ recruits and 25–50 hours of
    rotations, challenges and tournament play.
- **Agent challenge** Drafting and formation under competition. Vary the shared pool and rival
  adaptation rate. Verify tournament placement across rounds. Hold out pools and opponents.
- **Later** Add competitive seasons after a player can watch a defeat and name one different
  purchase or placement.


## Board and abstract games

- **Core verb** Read the shared board, commit one piece to a physical slot, then read what that placement lets the next seat do.
- **Fantasy** Run the test table at a lamp workshop or share the last weighing bench at a market. Make the last useful connection or close an order with the weights you saved.
- **Knowledge fits** Graph connectivity determines which edges actually join. Discrete weights and finite supply determine what can close an order. A cap facing the wrong seam can turn a near win into the rival's win. The heaviest weight can spoil the only open order that would put you ahead. The samples use their own versioned rules.
- **Screen** Keep the whole board and the affected corners in one overhead shot. Give the two seats different rail patterns and silhouettes. In Hinge Lights, cut a visible notch at the cap and draw each open port to the edge of its tile. In Last Weigh, set the quota and two bays on each scale, with one or two private pieces at the active viewer's edge. Use a warm paper ground, flat ink contours and a separate value for active contacts. A low idle pulse at the current seat's rail can settle into a steady outline in reduced motion.
- **Examples**
  - **Hinge Lights / 铰灯盘.** An old inland lamp workshop tests a shared 4×4 grid. A new tile rotates the tile its capped edge points at. One placement can close your light path and rewire the rival's. The whole position and both objectives are public.
  - **Last Weigh / 合秤收摊.** Two stallholders fill three two-bay orders at a covered market. A closed order pays only if its weights add to the posted quota. You see your own weights, the occupied bays and how many pieces the rival holds. Show the next order you could finish with the piece you kept back.
- **First minute** Start Hinge Lights with one obvious empty cell by your rail. Select it, point its cap and place. Watch the next move stay outlined until you answer it, then try a cap that turns an already placed neighbor. In Last Weigh, pick a weight from your sleeve and drop it into an open bay; read the remainder on the scale, see the private replacement arrive, then watch the other seat's follow-up. The first deliberate placement is a 30-second playtest target.
- **Ask** Seats and devices, who starts, which information can be shared, and whether the match ends on a board condition or by tally. Default the fully public sample to one shared device. Use one private seat view per player for Last Weigh, or a neutral handoff screen for trusted same-device play.
- **Tension** In Hinge Lights, an easy path might let the other seat rotate the same hinge next turn. Preview the closed seam, the turned neighbor and both affected paths. In Last Weigh, use the right weight now or save it for a larger order; show the known remainder and score change for the selected piece. Future draws and the rival's weights stay face down.

### Five visible responses

| State | What the player sees | Boundary |
|---|---|---|
| Select | Raise only the selected piece or ghost. Show the cap tabs or eligible bays in the board plane. Keep the target preview under the pointer or focus. | Selection and preview stay in the view. They change neither the turn nor the random stream. A private selection stays on its seat's view. |
| Place | Seat the piece in the marked cell with a dry click. Let the neighboring hinge turn or let the scale arm settle before the next emphasis. | Resolve the action once. Soft-snap only from a gutter into an unambiguous, visibly marked target. Over an occupied cell or beyond the board, return the piece to its origin. |
| Reject | Keep the rejected target in view, put a stop mark on the occupied cell or unavailable bay, and return the piece. Use a short reason at focus and a steady mark in reduced motion. | Keep the board, turn, score, remaining supply and random stream. A valid over- or under-weight placement still fills its bay. |
| Hand off | Move a solid arrow from the old seat rail to the new one; hold the last accepted board change until the next accepted placement. In shared-device private play, close the old sleeve before offering the new one. | The next seat is determined by the rule state. The handoff overlay and animation have no effect on action order. |
| Settle | Hinge Lights lights the actual connecting path and its two rails. Last Weigh stamps each closed order in board order and moves the credited weights to the seat totals. Both leave the final board and rematch control in view. | The result and score are already final when these cues begin. Skip and reduced motion retain the full explanation and result. |

- **Ceremonies** A connection sweeps from the feeding rail to the far rail and holds on the final cap. A double connection holds both rail patterns. At the market's close, walk the three scales from top to bottom, with a quiet stamp for zero and one short click for each credited weight. A broken seal stays visible on the order that missed.
- **Playable trials** From the same six-move Hinge Lights position, point the cap in `a4` east to protect A's connection or south to feed B's. For Last Weigh, restore after the fifth parcel and try both weights at the last bay to change the winner from B to A. Test an occupied-cell attempt between snapshot and placement. [Frozen rules, paper replays and nearest references](game-design-teardowns.md)
- **Traps** Dropping over a forbidden cell silently moves to a different one. Revealing the next weight in the hover preview erases the choice to reserve a piece. Hiding board changes under a winner modal makes the outcome hard to explain.
- **Edu trap** A question about connectivity or sums between turns breaks the loop. Let the wrong seam route the light to the other rail, or let the wrong weight seal the order for zero.
- **Scale** Start with a complete short match and rematch. A production slice earns its hour through different public layouts or quota sets and rivals that change the best opening. Use a small scenario ladder so the previous match determines which board to try next. A standalone minigame can keep the single-match scope.
- **Agent challenge** Plan around the rival's best reply on public boards or reserve a weight under partial information. Use uniform legal placement as the baseline. Compare it with a position evaluator that checks both rail axes or a policy that uses public quota gaps and its own hand. Vary opening congestion or quota pressure. Hold out layout families and quota/deal combinations. Verify rule outcomes from the committed board and rotate seats on matching tasks before judging the difficulty window.
- **Later** Teach the reply with a replay of the final hinge or rejected order. Add layout and quota families after the first decisive choice and both endings survive uncoached play.


## Visual novel / narrative adventure

- **Core verb** Explore a scene, choose how to approach someone and commit a gesture, exchange or
  promise.
- **Fantasy** Make commitments that the cast and the world remember.
- **Knowledge fits** Language, literature and civics drive subtext, voice and social rules. The same
  promise spoken in public can create a civic obligation while a private offer builds personal
  trust. Story conventions earn their place by changing choices or consequences.
- **Screen** Choose close conversation shots, a walkable room or a stage-wide ensemble. Show the recipient and the local effect of the choice. Short subtitles, gestures and contextual prompts can share the work.
- **Examples**
  - In a 1960s radio studio, a producer gives an interview slot to one of two guests. The on-air lineup changes in one episode.
  - Over a medieval fantasy court season, a steward appoints apprentices in public or privately. Witnesses affect who keeps a promise.
- **First minute** Answer a request by acting on a person or prop. Show how the other characters
  respond before the next choice.
- **Ask** Route structure, degree of free movement and how commitments are revealed.
- **Tension** Keeping one promise in full view can alienate someone who could help later. At least
  one intervening opportunity reflects what the player saw before committing.
- **Feel** Faces turn toward the speaking character and chosen objects get local reactions. Keep
  both speaking and receiving characters in sight when their reactions matter.
- **Ceremonies**
  - A broken promise is staged as a missed handoff while the neighbor leaves across the frame.
  - At the final return, a familiar room changes layout and the people who came back act on
    earlier commitments.
- **Playable trial — Archive opening day**
  - **Decision.** Choose which records a volunteer can view and what to disclose. A pending permission limits access even after the archive director gives a verbal go-ahead.
  - **Evidence.** Replay a branch with and without the written permission. Check that a later handoff still respects the documented scope. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Keep sealed records outside observations. Verify what was disclosed and whether the chosen branch reached an actual ending. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Return to familiar rooms and have changed relationships reveal the effect of earlier choices.

    Reference: I Was a Teenage Exocolonist’s return visits with relationship consequences.

  - Revisit the same cast and place in later years to show the consequences of the player’s choices.

    Reference: Pentiment’s recurring cast across years.
- **Traps** Cosmetic forks presented as major commitments, and long unbroken dialogue during an
  actionable scene.
- **Edu trap** Glossary clicks and comprehension checks turn the world into an illustrated page.
  Consequential language and commitments must change who helps, what can be done and which ending
  becomes reachable.
- **Scale**
  - **Vertical slice** At least 60 minutes across consequential routes, recurring characters,
    mutually exclusive commitments and distinct endings. A route record lets players follow
    missed leads without counting repeated scenes as new content.
  - **Full content** Add intersecting locations, characters and endings as the release calls for them.
- **Agent challenge** Reasoning about commitments and witnesses. Vary overlapping obligations across
  scenes. Verify the actor responsible and which commitments were kept. Hold out cast and route combinations.
- **Later** Add voice recording and parallel storylines after a route test confirms every important
  choice has a local effect and a later payoff.


## Builder / route logistics

- **Core verb** Place, connect and reroute a network through terrain and constrained junctions.
- **Fantasy** Get a freight crew, relief convoy or expedition through a shifting map on time.
- **Knowledge fits** Grade, capacity, travel times, operating windows and handling requirements
  govern which links can serve a route. A cheap shortcut can fail when demand spikes or a
  cold-chain handoff slips.
- **Screen** Pan across a junction network or follow loads at road level. Show capacity and queues at actual transfers.
- **Examples**
  - Route medieval mail carts around a market street in one town.
  - Build a 1980s intercity sleeper network over a season. Track occupancy, maintenance and connection windows.
- **First minute** Connect a staffed transfer point to one destination and see the first load
  make the handoff. A second route exposes the trade-off between distance and capacity.
- **Tension** Share equipment across compatible routes, reserve scarce slots and keep a detour
  available when bridges, locks or weather close a link.
- **Feel** Preview the grade, capacity and ETA before placing a connection. Dispatch produces
  immediate movement. A missed handoff stalls locally and leaves a readable recovery option.
- **Ceremonies** Show the loaded train leaving, the last rescue crew reaching shelter or the
  first complete supply route lighting up from origin to destination.
- **Playable trial — Milk before the market opens**
  - **Decision.** Send today's milk through the short road with one cold-storage bay or the
    longer road that has two. Confirm when a load loses its temperature margin while waiting.
  - **Evidence.** Replay both routes at the same seed with one cart and then a queue of three.
    Show the wait at the transfer, the temperature at arrival and which contract pays. Reopen
    a route after a missed delivery and finish from ordinary controls.
  - **Environment.** Give the policy the public schedule, current loads and legal dispatch
    slots. Hold out hub layouts and arrival schedules. Verify delivery condition and time
    in the same state machine that settles the browser trip.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Scale**
  - **Vertical slice** At least 60 minutes across shifts with distinct terrain, freight mixes and
    deadline conflicts. Contracts and persistent hubs change the routes available next.
  - **Full content** Expand into a network of hubs, seasonal disruptions and competing operators
    after the core network is fun to operate.
- **Agent challenge** Long-horizon routing and placement under capacity constraints. Vary origin,
  terrain, disruptions and deadlines. Verify delivery condition, lateness and throughput on
  held-out layouts and demand profiles.

Use the city builder card when the activity is growing districts and maintaining
services for residents. Use the production chain card when staged
transformation and throughput matter more than the placement and routing decisions.


## Deckbuilder

- **Core verb** Draw a hand, commit effects to targets in order and acquire or skip additions to
  change the next draw.
- **Fantasy** Build a deck whose draws and ordering give you options in the arena.
- **Knowledge fits** Probability and combinatorics govern draw consistency and sequencing. Effects
  may strengthen or open a target for the next card. Adding every useful card reduces the chance
  of drawing particular combinations.
- **Screen** Use a compact board, stage or scrolling arena. Keep drawings and world targets readable together.
- **Examples**
  - In an 1800s greenhouse, draft gardening tools in one short match. Care order changes plant growth before judging.
  - In a future rescue league, draft braces and lifts over a campaign. Stabilizing a slab lets later cards reach new targets.
- **First minute** Play a card on a visible target, then play an effect that depends on the change.
  Show the two results in causal order.
- **Ask** Supply (small starting deck) · reward (take one or skip) · rival (intent telegraphed).
- **Tension** A specialist counters the current opponent but crowds out flexible effects in later
  hands. Visible intent helps decide where to spend a rare card.
- **Feel** Drawn tools rise from their bays and lock onto their actual targets. World effects land
  in causal order and leave persistent signs.
- **Ceremonies**
  - A combined effect holds the camera on linked targets as each one changes.
  - The arena settles at the end of a close match before the next draft opens.
- **Playable trial — Conservatory restoration**
  - **Decision.** Play irrigation, pruning and shade cards on visible plants. Water and light requirements differ by species, and leaves recover only when roots can supply them.
  - **Evidence.** Reverse two card plays on the same seed. Then compare passing on a reward with taking it and diluting the combination needed in the next room. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose the hand, public discard and visible plant conditions. Score surviving plants across held-out rooms; keep future draws private. Compare informed and baseline runs with matching seeds.
  - [Design and review examples](game-design-teardowns.md)
- **Design examples**
  - Show enemy intent before the player commits a costly card. Draft for an answer the current hand lacks.

    Reference: Slay the Spire’s enemy intent and drafting.

  - Let the target’s position determine how the same card resolves.

    Reference: Monster Train’s position-dependent card effects.
- **Traps** Cards that only inflate stats, opaque reshuffles and effects resolving in a different
  order from their visible sequence.
- **Edu trap** Cards that ask for facts or advance a reading sequence erase the build. Preserve
  draw, draft and discard, and require correctly targeted, sequenced effects to win the encounter.
- **Scale**
  - **Vertical slice** At least 60 minutes across circuits with distinct opponent plans, draft
    pools and bosses. The collection opens different deck plans for the next circuit.
  - **Full content** Add a second archetype and dual effects, then 100+ cards, 4–6 archetypes, 20+
    enemy packs and 30–50 hours of repeatable builds.
- **Agent challenge** Sequencing and selective drafting under uncertain draws. Vary hand limits
  and rival intent patterns across a circuit. Verify the match and circuit outcomes. Hold out
  opponents and tool pools.
- **Later** Add interacting status chains after replays show a visible causal order under maximum
  stack depth.


## City builder

- **Core verb** Lay streets, zone land and route utilities where people can live and work.
- **Fantasy** Grow a settlement by connecting services within its terrain and budget.
- **Knowledge fits** Physical and human geography drive siting and transport. Grade, climate,
  utility reach and land use shape where travel and services are reliable.
- **Screen** Choose a survey map, angled street view or hillside section. Preview service reach and show bottlenecks at the connections.
- **Examples**
  - In a Roman hill district, keep fountains below the supply tanks. One block makes water pressure visible.
  - Grow a near-future desert metropolis. Shade and transit determine where people can work during heat peaks.
- **First minute** Extend one connection into an empty block. Watch a household arrive once the
  block is reachable and its service requirement is met.
- **Ask** Map extent, service priorities, growth model and failure conditions.
- **Tension** The cheapest road saves funds now and may be too steep for a heavy service vehicle.
  Preview the grade and eligible vehicles before laying it.
- **Feel** Preview snapped routes, grades and cost in the terrain. The ground settles and curb
  lights follow a successful connection.
- **Ceremonies**
  - A district comes online from its connection to the farthest occupied lot.
  - At a peak load, frame the first failure and the change the player can make in response.
- **Playable trial — Night-shift district**
  - **Decision.** Place a clinic or reroute a bus while dispatch calls accumulate. Travel and service capacity determine which calls miss their deadline.
  - **Evidence.** Replay the same calls with the clinic on opposite sides of the railway. Show both queues and the missed handoff at the crossing. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose travel forecasts and current backlog. Score served calls at closing on layouts with crossings held out. Compare informed and baseline runs with matching seeds.
  - 领域落地示例、参考出处和总审用法见[城市建造拆解](game-design-teardowns.md)
- **Design examples**
  - Show the street where a queue blocks a service vehicle so the player can trace the delay.

    Reference: Cities: Skylines’s street-level traffic and service diagnostics.

  - Show new buildings and worn paths as a district fills out.

    Reference: Foundation’s visible district growth.
- **Traps** Treating a zone as instant population makes roads, services and climate irrelevant.
- **Edu trap** A district worksheet with a skyline behind it hides geography in prerequisites. Make
  terrain and network capacity decide which layouts survive a season.
- **Scale**
  - **Vertical slice** At least 60 minutes across connected wards with distinct terrain, service
    bottlenecks and ways to recover. Infrastructure and commitments carry into expansion.
  - **Full content** Extend into regional networks and distinct maps with a persistent sandbox.
- **Agent challenge** Long-horizon infrastructure placement. Vary terrain, demand and peak load.
  Verify service and cash over the scenario. Hold out terrain networks and demand profiles.
- **Later** Add power and freight after district-scale service and rush-hour faults are readable.


## 格斗 / Fighting

- **核心动作** 走位骗出对手的出招，在防守或闪空留下的窗口里回击。
- **玩家身份** 在《苇轮擂台》操纵一具藤骨偶，先拨落对手腰间的两枚赛签。接住对手的拍板会让它的赛签翻到身前，接下来的短拍由你做主。
- **适合的领域** 接触范围、运动时序和先后手。隔一格可以架住拍板，隔两格会让对方打空，但此时短拨也够不到赛签。原型采用作者的器偶赛事规则 v1。
- **两个落点** 苇器厂天井里，参赛偶在窄道上争风签，练习读前摇和退出接触距离。木工社巡演车上，两人用长短不同的台偶争先，使压退对手和抢中线形成两种打法。
- **画面** 平视侧台，画面同时留住两具偶、脚下距离刻线和赛签。纸筋、靛蓝轮廓与藤黄接触点承担动作信息。扎稳时膝盖压低，回拨窗出现时赛签翻面。手机裁掉外侧观众席，保留台口和彼此脚点。

### 首分钟与重试

- **0–10 秒** 对手在台线上敲一次地板，亮出自己腰间的风签。场边学徒向选手示意架板，玩家踏上带刻线的对位格。
- **10–30 秒** 对手的拍板扬起，玩家第一次架接或退步。架接时两块板相碰，对手的赛签弹到胸前。退开时拍板扫过脚边空位，回程同样露签。
- **30–60 秒** 玩家选择短拨或探拨。落签挂上场边钉，下一交换的预备姿势更短。先挂两签的一侧收局，双方和场边学徒还留在同一画面。
- **失败与重试** 落败显示最后一次接触，脚印和板面停在碰撞位置。通过场边重开铃用同一 seed 重试，比分、距离、对手节奏和输入锁一并回到初始值。复看线索只在结算层出现。

| 动作族 | 键盘与触屏 | 风险与反馈 |
| --- | --- | --- |
| 走位 | 左右方向键；点相邻地板格 | 退一格躲开近线，反击可能够不到。脚跟与台线同时可见。 |
| 架接 | 按 J；点自己偶的架板 | 窗口在按下之后打开，过早会在命中前收板，过晚会被碰签。角色先起板，接触时定格一拍。 |
| 短拨 / 探拨 | 按 K / L；点对手近侧 / 远侧赛签手势区 | 短拨更快，探拨更长且收势更慢。打空的板尖和收势时长都留在场上。 |

- **可玩试验** 同场重试，比较近线架接后短拨与退到外线后探拨。两路都能赢，误判防守窗会丢签。[规则、回放及参照](game-design-teardowns.md)
- **体感与仪式** 手势先响应，再由接触决定结果。有效架接用板缘压陷和回弹交代；末枚签落下时由地板弹起，学徒接签挂钉。静音与减弱动态下仍保留板位、签面和计数。
- **询问** 本地单人对手，还是双人同屏。默认先做一个对手、三种动作，双人和更多偶型留到下一轮。
- **原型判断** 给新手一小时原型的第一场。若能在 30 秒内主动防守，并从画面说出一次早接或晚接的原因，保留；若只会不停按短拨且同样能获胜，重做对手和窗口。
- **陷阱** 动作优先级随着动画结束时刻漂移，或者把架接变成一直按住的常驻保护。将架姿、接触和回程各自画清，输赢由接触判定。
- **规模与环境** 首轮只验一场双节奏对位。后续竖切沿两种场宽、不同接触节奏和可重赛对手扩到至少 60 分钟的不同内容。环境练读前摇和转换距离，留出未见的节奏顺序与起始站位，用赛签和局状态验收。


## Fishing

- **Core verb** Read the water, pick a bait and depth, cast, strike on the bite and play the fish.
- **Fantasy** Work a familiar stretch of river at dawn and find the fish that make the trip worth it.
- **Knowledge fits** Freshwater ecology and hydrology determine which species can feed at a
  location, depth and time. Seasonal temperature, current and cover shift fish activity. A bait
  and depth that work along a slow reed margin can drift past fish holding deep in the channel.
  Use documented local species and model their behavior within the selected watershed.
- **Screen** Choose a bank-side view, depth cutaway or boat follow camera. Put bite and tension cues on the float, line or rod.
- **Examples**
  - Ice fish for perch in a short present-day lake session. Choose a hole, a depth and jig movement.
  - Run a 1930s mountain-reservoir angling circuit across seasons. Lure choice, temperature and fish depth change the best route.
- **First minute** Bait the hook and cast beside an eddy within 30 seconds. The float rides upright
  at depth, twitches once, then dives on a committed bite. Bring the first fish to the bank or see
  it slip away and have the rig back in hand for a new cast.
- **Ask** Waters (one seasonal river) · pace (quiet wait and short fight) · stakes (land a target
  catch before the trip ends) · progression (catch log and new water access).
- **Tension** Stay in water with visible feeding activity or walk to deeper water with a chance at
  a different species. A bait swap spends fishing time. Pulling harder can win line while the fish
  is tired or snap it during a surge.
- **Feel** The float leans with current, dips briefly at a nibble and disappears with a splash on
  a bite. Line angle, rod bend and reel sound change together as the fish pulls.
- **Ceremonies**
  - On a committed bite, the camera holds on the float for the splash and the rod tip bends into
    frame. The line stays visible while the player strikes.
  - On landing a first species or personal record, pan with the fish to the bank as the angler
    holds it briefly above the water. Enter its size, habitat and season in the catch log after the
    release, with a distinct sound for a new entry.
- **Playable trial — Reservoir sampling trip**
  - **Decision.** Choose a reed edge or the old channel and set bait depth. A warm surface layer can move the target species down while cover changes where it feeds.
  - **Evidence.** On the same trip seed, switch only the bait depth and log encounters. At the same bite, replay taking line in a lull and through a surge. Show the difference at the float and rod. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose visible water and tackle cues only. Verify the landed species on held-out weather and water combinations. Compare informed and baseline runs with matching seeds.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Give different waters distinct groups of fish so a new catch rewards exploring.

    Reference: Call of the Wild: The Angler’s waters with distinct species.

  - Show line tension at the rod and let rig choice affect the fish’s visible response.

    Reference: Fishing Planet’s line response to fish and rig choice.
- **Traps** Identical catches across habitats, a float with unreadable states, or a catch log that
  awards the same entries before the player lands anything.
- **Edu trap** A species ID prompt that awards a catch bypasses angling. Make habitat, bait, depth
  and strike timing change the catch itself. The log records what the player landed.
- **Scale**
  - **Vertical slice** At least 60 minutes across waters and seasons that change habitat,
    tackle, hook timing and the fight. Catches fill the log and open trips with different
    conditions. A brief for one species can be a complete minigame around one short trip.
  - **Full content** For a whole freshwater ecology brief, prove a second seasonal pattern, then
    build 6–10 waters, 25+ documented species and 12–25 hours of trips and collection.
- **Agent challenge** Habitat inference and action timing under partial observation. Vary current,
  temperature and bite cues. Verify the landed catch before the trip ends. Hold out site and
  season combinations and keep the fish's hidden state out of observations.
- **Later** Add the second water when changing a rig or fishing at a different depth already
  changes which fish the player can reliably land at the first.


## 4X / civilization strategy

- **Core verb** Scout territory, found cities, commit institutions and negotiate or contest control.
- **Fantasy** Lead a country across eras while its merchants, settlers and rivals redraw the map.
- **Knowledge fits** History carries the campaign. Each supported country has one playable
  civilization whose documented institutions, technologies, governments and constraints determine
  its tech tree, unique units and victory routes. Historical geography and economics decide where
  trade, surplus and expansion are possible. In a start without navigable rivers, a river-freight
  bonus buys no reach. Specify the date and sources for polities that change borders.
- **Screen** Compare a regional map, projected globe or sector network. Show ownership and travel at the scale of the decision.
- **Examples**
  - Guide an early Bronze Age upland polity through a compact contest over tin routes.
  - Lead industrial-era societies into an age of flight on a fictional continent. Rail corridors, research and treaties change the costs of expansion.
- **First minute** Send a scout to a fork within 30 seconds. Revealing a navigable channel makes one
  of two settlement sites newly viable. Plant the standard and watch the first supply cart reroute.
- **Ask** Start date (one documented era) · rivalry (two AI rivals) · launch win (trade reach or
  territorial control).
- **Tension** Found early at the road junction or scout farther for a mountain pass. The extra turn costs a
  claim window and reveals possible freight savings.
- **Feel** Scouting peels fog off exact hexes. A founding flag catches the wind as workers lay the
  first street.
- **Ceremonies**
  - Founding lights the first street as the camera drops to roof height and catches the opening
    bell.
  - An era transition sweeps a new horizon across the continent and traces the institution that
    enabled it with a brass motif.
  - On victory, animate the winning routes, alliances or holdings in the order they were secured.
    End on the capital and bring back the first founding bell.
- **Playable trial — River federation**
  - **Decision.** Choose which town gets the spring grain quota before opening a market. Floodplain farms gain yield and lose storage during flood season.
  - **Evidence.** Keep the first town plan fixed and toggle the flood season. The reliable supply route and the victory clock should both change. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose surveyed land, stored grain and public treaties. Verify the required towns remain supplied through winter on held-out maps. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Show tile yields, district bonuses and faction abilities on the settlement preview.

    Reference: Sid Meier’s Civilization VI’s settlement and district trade-offs.

  - At an era boundary, surface which objectives and viable strategies changed.

    Reference: HUMANKIND’s era transitions.
- **Traps** A faction bonus that never changes an optimal decision and endgame turns with no viable
  counterplay.
- **Edu trap** A clickable history atlas and fact unlocks turn campaigns into reading. Require at
  least two polity-specific choices whose payoff changes with institutional and geographic
  constraints, and exercise them in the win path.
- **Scale**
  - **Vertical slice** At least 60 minutes across civilizations with distinct openings, era
    transitions and competing victory routes. Campaign milestones carry institutions and rival
    relationships into the next region.
  - **Full content** First expand to two documented regions, then ship the defined country roster,
    four or more era bands, 8–12 maps and 20–40 hours of campaigns.
- **Agent challenge** Long-horizon planning under incomplete information. Vary scarce routes,
  starting terrain and rival policies. Verify the selected victory route by the turn limit. Hold
  out maps and civilization matchups.
- **Later** Add interregional diplomacy and cross-era transitions after all three slice starts yield
  distinct strategies.


## First-person shooter (FPS)

- **Core verb** Traverse, aim, fire and choose safe opportunities to reload or change tools.
- **Fantasy** Navigate by sight and sound while using aimed fictional tools.
- **Knowledge fits** Optics, acoustics and mechanics control readable threat cues and fictional tool
  behavior. Reflective surfaces can carry a signal around a bend, and heavy service drones demand
  sustained exposure during a short actuator window. Mapping and spatial memory determine safe
  movement.
- **Screen** Choose free first-person traversal, a fixed gallery or an on-rails course. Put target state on its body and charge on the tool.
- **Examples**
  - A present-day stage technician tags reflectors with light in a two-minute rehearsal. The angle determines whether each sensor lights up.
  - A lunar maintenance operator tags faulty robots with a fictional pulse tool across a station. Occlusion and energy use shape a campaign.
- **First minute** Cross a marked threshold toward a stalled partner and hit one slow drone at the
  far wall. Its light and pose change on contact, revealing the safe route to the partner.
- **Ask** Arena (three connected rooms) · tool (one direct pulse and one reflector) · run (rescue
  plus exit).
- **Tension** A direct approach reaches the partner sooner but spends charge under pressure. The
  secondary corridor offers a clearer view at the cost of time.
- **Feel** Contact sparks at the struck material and changes the drone's motion. Sight and sound
  agree on where pressure originates.
- **Ceremonies**
  - A relay restored at a pivotal corner lights successive rooms toward the rescued crew.
  - The last drone shuts down in the player's view and the crew opens the exit under a sustained
    beacon tone.
- **Playable trial — Optical instrument range**
  - **Decision.** From eye height, aim an instrument at reflective panels to classify signals. Angle and intervening panels determine what comes back to the sensor.
  - **Evidence.** Keep the aim command sequence fixed and rotate a panel. The screen and the logged return should agree about the occluded target. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Publish returns and available instrument commands. Verify classifications on held-out angles and panel positions. Compare informed and baseline runs with matching seeds.
  - 案例、领域落地和试玩评审见[类型拆解](game-design-teardowns.md)。
- **Design examples**
  - Give each fictional threat one readable role. Use alternate paths through the room to keep the player moving.

    Reference: DOOM (2016)’s enemy roles and arena routes.

  - Use equipment, lighting and sound to reveal routes and nearby interactions in the first-person view.

    Reference: Deep Rock Galactic’s first-person environmental cues.
- **Traps** Camera effects that move aim or uniform silhouettes that make distinct roles look
  identical.
- **Edu trap** Science prompts that grant ammo turn the encounter into a reward. Propagation, charge
  use and movement must decide whether the rescue succeeds inside the arena.
- **Scale**
  - **Vertical slice** At least 60 minutes across rescue missions with different traversal,
    drone behaviours and extraction conditions. Debriefs open new assignments and equipment
    options that change the route back in.
  - **Full content** Add a second objective and equipment set, then 8–12 missions, distinct arenas
    and a 10–16 hour campaign.
- **Agent challenge** Spatial search and resource use under partial observation. Vary room
  layouts, reflector positions and fictional drone roles. Verify the rescue and exit. Hold out
  full layouts and drone mixes.
- **Later** Add co-op or dynamic layout variation once the camera, controls and threat feedback hold
  up through a full mission.


## Detective / deduction

- **Core verb** Inspect traces, corroborate independent sources and reconstruct an event where it
  happened.
- **Fantasy** Build and test an explanation from traces people may have missed or misread.
- **Knowledge fits** History, journalism, statistics and forensic reasoning carry source provenance,
  chronology and competing causal models. Two records from the same slate can agree and still
  be wrong. A clock or light direction can rule out a reconstruction.
- **Screen** Choose object close-ups, a walkable scene or time-scrubbable reenactment. Preserve where and when traces appeared.
- **Examples**
  - In a 1930s photo studio, compare two negatives and the clock in each frame to establish who arrived first.
  - Investigate outages across a future orbital farm. Logs that share a clock can agree and still misdate an event.
- **First minute** Compare two traces with different origins. Test an explanation and see which
  trace supports or rules out the proposed sequence.
- **Ask** Case structure, time pressure and how hints should direct attention.
- **Tension** A quick reconciliation agrees with two witnesses but assumes independent records. An
  independent object trace takes another visit and can reverse the explanation.
- **Feel** A close view preserves a trace's location and scale. A failed test visibly stops at the
  first impossible movement or timestamp.
- **Ceremonies**
  - At a breakthrough, stage both previously incompatible clues in the same wide frame.
  - On resolution, replay the whole sequence with observed details appearing at their original
    positions and time.
- **Playable trial — Rail signal inquiry**
  - **Decision.** Join a timing record to a maintenance entry and make a claim about an outage. A timestamp from an unsynchronized clock cannot establish ordering by itself.
  - **Evidence.** Swap an exhibit for an apparently similar record without a clock correction. The hearing should expose the missing link at the claim. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Keep sealed exhibits and explanations private. Verify admissible claims and cited evidence in held-out cases. Compare informed and baseline runs with matching seeds.
  - [Design and review examples](game-design-teardowns.md)
- **Design examples**
  - Give players a scene to revisit spatially. Have them identify people through evidence and confirm groups of answers together.

    Reference: Return of the Obra Dinn’s spatial deductions and grouped confirmation.

  - Have players combine several scene details into a causal account the rules can check.

    Reference: The Case of the Golden Idol’s causal deductions from scene details.
- **Traps** Guessing until a check passes, false certainty from copied evidence and weak clues whose
  locations have no causal meaning.
- **Edu trap** A source worksheet with one correct assertion turns inspection into reading. Progress
  must come from using independent traces and workable timelines to exclude alternatives.
- **Scale**
  - **Vertical slice** At least 60 minutes across an interlocking case file with distinct leads,
    competing explanations and a hearing that tests the evidence. Closing a case opens linked
    assignments with different standards of proof.
  - **Full content** Add an intersecting case, then 8–12 cases, revisitable locations and 12–20
    hours of deduction.
- **Agent challenge** Causal inference from partial and dependent evidence. Vary plausible
  timelines and how many traces share an origin. Verify the linked reconstruction as a whole.
  Hold out cases and their evidence graphs.
- **Later** Add a shared case network after the first reconstruction has a recoverable wrong
  hypothesis and a reproducible proof path.


## Puzzle

- **Core verb** Manipulate objects, discover constraints and commit an arrangement that makes the
  scene work.
- **Fantasy** Set a theatrical machine into motion by fitting its moving pieces to a shared set of
  limits.
- **Knowledge fits** Maths carries invariants, parity, spatial transformations and dependency order.
  Logic and language can define composable conditions when their effect is visible. A piece that
  fits a single socket can consume the only orientation that makes the full mechanism work.
- **Screen** Choose a full-screen assembly, mechanism close-up or walkable space. Keep affected objects in view.
- **Examples**
  - In an 1890s print shop, set movable letters so a reversed impression reads correctly in a single task.
  - Route signals through a future research campus. Carry switch states across rooms in a branching campaign.
- **First minute** Slide one beam to meet two painted studs. Try a rotation and see the connected
  track either turn or stay visibly blocked.
- **Ask** Family (deterministic placement) · pace (untimed) · hints (one interacting constraint on
  demand).
- **Tension** The most obvious local fit closes an alternative route. Undo is cheap and makes it
  possible to inspect what changed before reconsidering.
- **Feel** The touched piece follows the hand. A violated gauge flags the nearest conflicting joint
  and a settled gauge answers with a distinct latch.
- **Ceremonies**
  - The first coupled solve follows motion through two previously isolated devices.
  - The last placement starts a whole-stage performance with a held wide shot and a resolving chord.
- **Playable trial — Shared kiln schedule**
  - **Decision.** Fit batches into a single kiln while respecting cooldown and temperature bands. Show the first placement conflict at the shelf and time slot.
  - **Evidence.** Replay a feasible schedule with one longer cooldown. If exactly one schedule is promised, count complete solutions. Undo a conflicting placement and compare the full state. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Generate varied schedules and keep solved boards private. Verify every constraint from the terminal arrangement. Compare informed and baseline runs with matching seeds.
  - [Design and review examples](game-design-teardowns.md)
- **Design examples**
  - Make manipulation change one rule and apply it visibly to the board in the same move.

    Reference: Baba Is You’s visible rule manipulation.

  - Teach one constraint in isolation, then combine it with a second constraint in a later puzzle.

    Reference: The Witness’s sequenced constraint teaching.
- **Traps** Multiple valid boards marked wrong, impossible generation or visual effects that resolve
  in a different order from the state.
- **Edu trap** A sequence of worksheet questions with theatre art erases the object system. A
  solution must physically satisfy constraints and perform differently after one change.
- **Scale**
  - **Vertical slice** At least 60 minutes of solver-checked rooms across rule families, with
    safe discovery, composition and a finale. The workshop unlocks new tools and alternate
    branches through solved rooms.
  - **Full content** Add major rule families as chapters, then 60+ authored levels with a 10–18 hour
    path and optional expert boards.
- **Agent challenge** Constraint reasoning and backtracking. Vary dependency depth and the
  number of locally plausible moves. Verify the final board against the actual constraints. Hold
  out puzzle structures and operators.
- **Later** Add generation after exact undo and authored progression are verified. Record solver
  effort as one difficulty signal alongside blind plays.


## Management sim

- **Core verb** Allocate stock and staff, change service priorities and settle the shift.
- **Fantasy** Keep a service running through demand changes, staffing limits and deadlines.
- **Knowledge fits** Economics and operations research drive arrivals, queueing, opportunity cost
  and working capital. Putting every worker on sales can raise visible service briefly and block
  tomorrow's replenishment. Human geography can distinguish customer catchments.
- **Screen** Use a building section, walking view or floor plan. Put queues at their sources and totals at a till or in a small overlay.
- **Examples**
  - In a 1950s cinema, move one usher between ticket and seating queues before a single screening.
  - Run a modern regional animal shelter network. Rebalance shifts, adoption desks and transport while obligations carry over.
- **First minute** Move a person or resource between two visible posts and watch which queue changes.
- **Ask** Service scope, settlement cadence, interruptions and staffing autonomy.
- **Tension** Open a second counter to shorten a visible queue or free a worker to unload a delivery
  due before closing. Cash from today's shift may arrive after the next outlay.
- **Feel** Payments and holds appear at the point of service. Blocked work is legible in the
  worker's pose and a growing queue.
- **Ceremonies**
  - A rush ripples from the door inward across the floor as the bell changes cadence.
  - At close, shutters fall in order and the till settles after the last customer leaves, with a
    short accounting beat.
- **Playable trial — School lunch service**
  - **Decision.** Set the prep schedule and order ingredients. Staff time, oven space and holding limits decide which trays can be offered at lunch.
  - **Evidence.** Repeat a day with one changed arrival time. The queue, empty shelf and closing balance should show where the shortage began. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose the forecast and kitchen status. Score served meals and waste separately across held-out menus and attendance. Compare informed and baseline runs with matching seeds.
  - 领域落地示例、参考出处和总审用法见[经营模拟拆解](game-design-teardowns.md)
- **Design examples**
  - Show staff movement, room layout and queues together so players can trace a service delay.

    Reference: Two Point Hospital’s service queues and staff movement.

  - Tie occupant needs to nearby service placement and show how the result changes growth.

    Reference: Project Highrise’s occupant needs and service placement.
- **Traps** A permanently winning max-staff rule and invisible delayed payment flatten management.
- **Edu trap** A staffing worksheet with instant points turns the floor into decoration. Queues,
  work schedules and cash deadlines must determine service and solvency.
- **Scale**
  - **Vertical slice** At least 60 minutes across shifts with different service demands,
    shortages and incident recoveries. Settlement and reinvestment change which venues, staff
    and contracts are available next.
  - **Full content** Add multi-venue staffing, then 6–10 sites with distinct demand patterns and
    20–35 hours of scenarios.
- **Agent challenge** Scheduling and queue management over multiple shifts. Vary demand surges
  and equipment outages. Verify service and solvency at closing. Hold out arrival patterns and
  floor plans.
- **Later** Add cross-site budgets after every queue failure can be diagnosed at a post and every
  liability is traceable.


## MOBA-style arena

- **Core verb** Farm a lane, position and cast, coordinate a push, and convert an opening into an
  objective.
- **Fantasy** Captain a runner whose team can turn one favorable wave into a breach of a rival
  relay.
- **Knowledge fits** Game theory, networks and operations research drive lane pressure, rotation
  cost and team role complementarity. Leaving a stacked wave to join a short fight can concede more
  territory than the fight gains. Collision geometry and timing determine what each ability can
  protect or reach.
- **Screen** Use lane tracking or a zoomable field view. Put commitments and timers near the units and contested sites.
- **Examples**
  - Play a five-minute 1980s robot-club match on two school-court lanes. Passing a battery to a teammate exposes your lane.
  - Compete across fantasy tournament maps with gates and neutral goals. Travel time changes when the team can rotate.
- **First minute** Move behind the first allied wave, finish one exposed training construct and land
  one short-range cast on a contested ground mark. Allied couriers advance visibly.
- **Ask** Map (one lane with a side route) · teams (one player plus bots) · victory (destroy the
  rival relay).
- **Tension** Rotate through a visible shortcut for a brief advantage or stay to protect a wave with
  a favorable arrival time. Opponents can read the same lane pressure.
- **Feel** Ability footprints anchor to terrain and snap away on commitment. Bot teammates answer an
  objective ping with immediate route lines and a short call.
- **Ceremonies**
  - The first relay breach opens the sightline as allied couriers surge through and a signal rings
    across the map.
  - Final capture centers the relay as its color and pulse change in sequence.
- **Playable trial — Pressure district**
  - **Decision.** Steer a maintenance team between branches of a pipe network. Repairing a control valve shifts available pressure to a distant branch and changes where demand can be served.
  - **Evidence.** Keep the starting teams fixed and move the peak demand. The useful first assignment should change and the pressure response should appear at its outlet. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose public pressure and team locations. Verify coverage under held-out demand schedules, with the same team controls in the browser. Compare informed and baseline runs with matching seeds.
  - 案例、领域落地和试玩评审见[类型拆解](game-design-teardowns.md)。
- **Design examples**
  - Show the next wave, role coverage and cooldown windows before players commit to an objective.

    Reference: Dota 2’s wave and cooldown timing.

  - Give aimed abilities paths shaped by lane geometry and player position.

    Reference: SMITE’s aimed abilities and lane geometry.
- **Traps** Bots chasing every visible opponent and unreliable ability footprints turn macro
  decisions into noise.
- **Edu trap** An economics prompt before a lane unlock makes the map incidental. A rotation and a
  push must win or lose through tempo, matchup and positioning.
- **Scale**
  - **Vertical slice** At least 60 minutes across short matches with distinct lane pressures,
    hero roles, objective timings and team compositions. A league rotation unlocks matchups and
    invites another role.
  - **Full content** Add objectives and a second competitive layout, then 3+ maps or modes, 18+
    heroes and 30–60 hours of mastery and matchup play.
- **Agent challenge** Team coordination and timing across lanes. Vary wave timings, role
  matchups and opposing policies. Verify relay control at match end. Hold out maps and
  opponents, with past policies available for self-play.
- **Later** Add online matches only after the single-player match proves lane pressure, role
  readability and a fair loss.


## Party games and local short rounds

Put two to four seats around one work surface. Give each seat a visible object to operate, a reason to watch the other seats, and a quick way back from a result. Use simultaneous commitments when players should choose independently. Use a shared turn when the next player should react to what just happened.

| Design field | What to specify |
| --- | --- |
| Core verb and fantasy | Send a parcel through a sorting chute, or pull a courtyard theatre's awning into its catch. The other hands in the room change the outcome of each familiar motion. |
| Knowledge fit | Capacity and congestion decide the sorting game. Discrete travel and alignment decide the awning game. The rules below are original fictional specifications, `party-game@1`. Use a governing source if adapting a real process. |
| Screen and feel | Keep the whole work surface in one shot. Put the seat's symbol and control cue on its tool. Use a local lock or contact cue on acceptance, then stage the shared result at the place that caused it. The seat symbol, motion or pose carries the meaning in muted and reduced-motion modes. |
| First minute | The opener picks the seat count, claims a control and sees a short instruction at the live object. Aim for a purposeful play action within 30 seconds. Invite a second person to join after a round, then play through the next result and rematch. |
| Ask | Resolve expected device, seat count, whether people share controls, and whether simultaneous selections may be discussed aloud. Default to two seats, one shared display and one bot if a friend is absent. |
| Tension and ceremony | Give spectators an explicit prediction to shout. Show parcels bunching at the mouth of a contested chute or the catch snapping shut on an exact pull. Leave the score and cause visible through handoff and on the final result. |
| Playable trial | Play a complete match and a rematch from normal controls. Repeat with a vacant seat, a late join and reversed input order. Use the [worked cases and source notes](game-design-teardowns.md). |
| Traps | A countdown that runs during seat selection, identical keys taking one person's input twice, a countdown or sound revealing an unrevealed choice, and scores people cannot attribute to what just happened. The learning trap is asking players to name a rule. Make them operate the object and see the consequence. |
| Scale and agent challenge | Start with one work surface and a complete short match. Make a second scenario change the current offer, likely conflict or setup value. Hold out scenario families and seeds. Test a projected-state policy against a legal random baseline, using matched seat rotations. Expand after a fresh group can tell who acts, why a point changed and how to run it back. |

### Common local loop

| Stage | What players do | How play moves on |
| --- | --- | --- |
| Take seats | Choose `N` from 2–4. Create `s1` through `sN` in order. Each person claims one free seat and confirms its distinct control. With a passable controller in turn mode, name the next seat and have it confirm receipt. |
| Open together | The local host opens after at least one human is ready and each seat is either human-ready or a confirmed bot. Mark every bot visibly. The host can release an unready claim and confirm bot replacement. The decision clock starts when the scene accepts inputs. |
| Play and lock | Map the real gesture to one seat and one choice for the open window. Accept the first valid edge per eligible seat. Release held controls before they can act again. Resolve immediately when all required choices arrive or at the deadline. |
| Handoff | A turn-mode player passes control after the visible score or object update. Between rounds, the local host can confirm queued joins, bot replacements or controller swaps before pressing Continue. The next round opens after all new bindings are confirmed or the proposal is canceled. |
| Result and rematch | Keep the top score, seat symbols and the decisive event on screen. A unique top seat wins. If several tie for top, those seats draw and seats beneath them lose. Rematch opens the seat-confirmation screen with the last roster prefilled, scores cleared and a fresh local input generation. Offer replay of the same seed separately from a new seed. |

Joining after the first input window opens queues a claim on a bot seat for the next round boundary. A seated human can queue Leave to put a bot in that seat, or two humans can request a swap there. Keep the current round's choices and owners until it settles. At the boundary, show the scores on the seats involved before confirmation. The score belongs to the seat, including when a bot replaces a human, a human replaces a bot, or two humans take over each other's controls. When a seat has queued Leave, skip receipt pauses for its remaining turns and give them the normal timeout. If every human leaves, hold the settled round on screen until someone confirms a human binding. Results remain available until a player chooses Rematch. On reset or a successful restore, discard local pending input and rebuild the window or boundary from the restored rules state. A mid-window restore starts that decision again with the full local allowance.

### Recipe A · Parcel Chutes

You work the back of an inland parcel depot. Push one parcel toward a chute. A brass shutter marks the chute worth two points, but any chute receiving two or more parcels jams and pays nobody. The other two chutes pay one point for a sole arrival. The top-down depot shows all three mouths in one strip, with each seat's marked trolley aimed at them. During the reveal, queued trolleys roll out together and a crowded mouth visibly buckles. The room can call which lane it thinks will clear.

| Rule | Contract |
| --- | --- |
| `P-CHUTE-1` Capacity | Four rounds. Each active seat commits `send-left`, `send-centre`, `send-right` or `wait` in the same eight-second window. A group of size one scores 2 in the brass chute or 1 elsewhere. A jam and `wait` score 0. Clear the chutes between rounds. |
| `P-CHUTE-2` Commitment | Lock the first valid choice locally. A raised, neutral seat marker confirms the tap without moving a trolley toward its target. Reveal after the complete batch resolves. At the deadline insert `wait` for every missing seat. |
| `P-CHUTE-3` Empty seat | A bot uses the current public offer only. For the baseline policy, draw once from the bot seed keyed by round and seat. Assign twice the weight to the brass chute as to either plain chute. Submit through the same local buffer and reveal bot choices with human choices. |

Use four offers generated from the episode seed and publish only the current one. The brass chute makes a tempting opening. If the room crowds it, the return match gives players a reason to try the safe flank or call someone else's bluff. At 4 seats the three mouths still fit in one strip, and a jam can leave an entire side visibly clear.

Opening cue **选一个槽口 / Pick a chute**. After lock, place **等其他席 / Waiting for other seats** by the neutral markers. Put the two-point tag on the brass shutter and the jam consequence directly on the stopped parcels.

### Recipe B · Awning Catch

You are the crew adjusting a courtyard theatre's awning between acts. Pull the communal cord one or two notches. The person who hits the catch exactly gets the applause, even if someone else did most of the pulling. A pull past the catch drops the cloth and costs a point. Frame the side-cut stage, toothed reel and catch together, with the active seat's emblem on the live handle. Let the room watch the last tooth approaching and shout for the short pull.

| Rule | Contract |
| --- | --- |
| `P-AWNING-1` Alignment | The seed selects one public target, 3 or 4, for the match. Position begins at 0 each round. `pull-one` and `pull-two` add 1 or 2. Below target, retain the new position and score 0. Exact scores +2, overshoot scores −1, and either returns position to 0 for the next turn. Scores may go below zero. `wait` consumes the turn and keeps position and score. |
| `P-AWNING-2` Turn order | Play `N` rounds of exactly `N` turns. Starting seat advances one slot clockwise each round, starting at `s1`. Each seat acts once per round. Clear the reel at every round boundary. A player has eight seconds once their turn opens, and a missing input becomes `wait`. A shared-controller receipt pause sits before that window. |
| `P-AWNING-3` Empty seat | A bot pulls exactly to the catch when it is one or two notches away, otherwise pulls one notch. It uses the same active-seat action set and the same feedback as a human. |

On passable controls, show **交给三号席 / Pass to Seat 3** at the inactive handle. The next player confirms receipt to start their decision clock. If a receipt never arrives, the host can resume the named player's clock so the turn can time out. With independent controls, open the next turn after the prior result is readable. If a late join or controller swap is queued, apply it between rounds, then show the next active seat.

Opening cue **拉一格或两格 / Pull one or two notches**. After a turn, the handle first shows which seat acted and the catch that scored or slipped, then points to the next seat. At the end of the match, offer a fresh set with the same reel or a new seed.

### What the table can see

| Boundary | Shared screen and spectator replay | Seat policy and local input |
| --- | --- | --- |
| Lobby and handoff | Seat symbol, human/bot, ready status, quiet score display after a round, and whose confirmation is needed. | Control bindings and pending joins live in the local session. Headless active seats and legal actions come from rules. |
| Window opens | Current offer or reel, scores, active seat symbols, public countdown. The screen has one common view. | Policies receive only their own projected observation and legal mask. Inactive seats have an empty mask. Countdown controls when the local UI supplies `wait`. |
| Partial simultaneous lock | Show only which seats have committed. Keep the same neutral cue for every choice, including a manual `wait`. | Buffer choice IDs locally. A ready badge does not change rules state, runner activity or runner legal masks. The view may disable that seat's local controls. |
| Settled round or turn | Show the choices that have resolved, what happened to the objects, score deltas and the next actor or Continue. The final score and outcome remain visible through rematch confirmation. | Joint resolution applies all moves atomically. A turn exposes its applied action immediately. Emit a public event after the rule decision and render from it. |
| Future and recovery | Show the current situation until its window closes. Public replays contain only revealed events and public state. | Keep future offers, RNG, pending moves and raw host snapshots out of player and policy views. Raw snapshots support host restore and verification. A shared browser spec protects ordinary play, with hardware cues and runtime inspection outside that privacy model. |

The Game API owns the runtime interface. The [teardown](game-design-teardowns.md) pins window and action semantics for the template and gives negative cases for projection, timing and handoff.


## Platformer / metroidvania

- **Core verb** Run, jump and use movement abilities to reach new terrain and reopen old routes.
- **Fantasy** Master movement through terrain that makes new routes possible.
- **Knowledge fits** Mechanics and geometry determine reach, airtime, changing surfaces and
  physically accessible space. Maintaining horizontal speed can cross a long gap but overshoot a
  narrow ledge. Graph structure drives persistent shortcuts and return routes.
- **Screen** Choose side-scrolling, single-screen rooms or a follow camera. Frame the next landing before commitment.
- **Examples**
  - A 1920s stagehand climbs counterweight ropes to reset a theatre backdrop in one vertical room.
  - An alien climber crosses linked canyons using wall grip, glide and return shortcuts across several regions.
- **First minute** Cross one small gap above a safe lower path within 30 seconds. A route sign and
  visible tall ledge suggest the later move that will reach it.
- **Ask** Structure (connected rooms) · fall (fast checkpoint retry) · first unlock (wall grip).
- **Tension** A fast jump reaches the far lip but risks losing a safe landing. The lower recovery
  route costs time and reveals a shortcut anchor.
- **Feel** Launch, grab and landing have separate silhouettes and materials. Show the destination
  before a jump and keep the camera steady through it.
- **Ceremonies**
  - The new grip tool locks onto the courier's gloves, followed immediately by its first climb in
    the same frame.
  - A switch opens a long-seen shortcut as the camera pans across both connected floors.
- **Playable trial — Glassworks inspection**
  - **Decision.** Choose how to cross a catwalk and revisit an upper duct after acquiring a heat shield. Hot surfaces and unstable planks change the safe route.
  - **Evidence.** Keep the jump and landing commands fixed and replace a firm landing with a moving one. At the first obvious heat barrier, show why the later shield matters. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Capture reachable landings and collected inspection marks. Verify routes on held-out layouts without giving the policy the route. Compare informed and baseline runs with matching seeds.
  - 案例、领域落地和试玩评审见[类型拆解](game-design-teardowns.md)。
- **Design examples**
  - Give the player a safe first jump, then combine it with a harder crossing. Retry from the room entrance immediately.

    Reference: Celeste’s fast room retries and staged jumps.

  - Let a new movement ability reopen a shortcut the player saw earlier.

    Reference: Hollow Knight’s traversal abilities and reopened shortcuts.
- **Traps** Checkpoint geometry that invalidates the planned jump and a required ability behind its
  own lock.
- **Edu trap** Word problems that open doors turn traversal into a hallway. Make the move's physical
  reach and timing determine which routes can be taken.
- **Scale**
  - **Vertical slice** At least 60 minutes across linked room sets with distinct traversal
    pressures, two ability gates, shortcuts and a finale. Each acquired move opens a route with
    fresh platforming decisions.
  - **Full content** Expand the measured room graph to 5–7 regions, 60+ rooms and a 12–20 hour
    critical path with optional challenges.
- **Agent challenge** Movement planning and route memory. Vary transfer timing and the order in
  which paths become usable. Verify that the courier reaches the exit through the required
  gates. Hold out room graphs and moving-platform patterns.
- **Later** Add chained movement gates after measuring actual jump and grab distances and verifying
  every one-way return.


## 点击冒险 / Point-and-click

- **核心动作** 查看物件上的限制，改变手中物件的状态，再把它用到现场。
- **玩家身份** 在《白榆翻牌亭》替值班人翻出晚场告示。纸片折出合适的宽度才塞得进槽，凹口仍要转到锁舌同侧，告示轮才会翻面。
- **适合的领域** 形状约束、部件依赖与物件状态。拿到正确部件后，折叠改变宽度，翻面改变手性，互不替代。原型采用作者的翻牌亭工件规格 v1。
- **两个落点** 小镇翻牌亭里，折纸模板帮助校对新时刻。山谷梨园的蒸汽留声棚里，对着三根不同截面的音管配垫片，让机件按正确顺序对齐。
- **画面** 固定斜视画出整间窗边作业亭。窗格、工作台、翻牌轮与值班人都可见。奶白纸纹、白榆木切边、砖红刻度为主要材料。槽齿和纸片缺角靠剪影读形，手机缩窄桌边及空墙，保留工作台与告示轮。

### 首分钟与重试

- **0–10 秒** 值班人指向还露着白日字样的牌，槽口中看得到偏在一侧的锁舌。
- **10–30 秒** 玩家点查槽，拿起手边纸片或试插。宽度卡住时，纸片在入口回弹，碰到的框边随即露出擦痕。
- **30–60 秒** 玩家折纸、翻面，或请值班人借用桌上的折模。入槽扣住后，拉动旁边的拨杆，翻牌轮在两人面前转开。
- **失败与重试** 插错的纸片留在手上，可马上换姿态再试。已装的纸片拉下复查，不损失前一步加工状态。练习从同种子重开时，纸片和模型归位，槽口规格保持不变。

| 动作族 | 指针、触屏与键盘 | 风险与反馈 |
| --- | --- | --- |
| 查验与问询 | 点场景热点；键盘焦点进入后 Enter 选择查看或交谈 | 角色用手比槽宽或指锁舌，分别给到可见线索。交谈可借折模，同时增加一步往返操作。 |
| 加工与取用 | 点纸片取起；点工作台的折线、翻面支架或折模，或以焦点点按对应物件 | 每次只改变真实规格所允许的部位，纸角变化可立即确认。折模对错侧的槽仍需自行翻面。 |
| 安装与试运转 | 选中纸片后点槽；点拨杆试转；点已装纸片取回 | 卡住时只拒绝这个组合，先反馈宽度再反馈凹口侧。入槽发出扣合声，拉拨杆才会交付晚场牌。 |

- **可玩试验** 右槽手工路线与借模路线都能完成。把槽口换到左侧，保持原输入，原先正确的组合必须卡住，并有一步可逆修正。[规则、回放及参照](game-design-teardowns.md)
- **体感与仪式** 玩家点按产生位置明确的回折、碰边和扣合。留出手、槽口、告示轮在同一画面的运动区。进位声和字牌翻面同时出现，减弱动态时用前后两帧和闩位表示。
- **询问** 默认一间房、一位有实事可做的搭档、可选提示。触屏长按可补充查看，关键动作同时提供点按与键盘入口。
- **原型判断** 若新手能从一次失败反馈指出该改宽度还是改凹口，并独自完成下一次尝试，保留。若新手靠逐像素擦过整间房才能找到目标，修正热点和构图。
- **陷阱** 用正确对话当无形钥匙、错选后吞掉唯一必需品、把提示直接写成动作序列。依赖应能在物件和动作结果上读到。
- **规模与环境** 先做一室一条完成链。后续竖切以可逆携带和不同依赖顺序扩到至少 60 分钟的不同物件题。环境练辨明约束、制定转换序列和定位故障，留未见的锁舌组合与物件依赖图。


## Tycoon / production chain

- **Core verb** Feed a line, automate handoffs, rebalance queues and dispatch orders for margin.
- **Fantasy** Build a reliable line by finding where materials and jobs wait.
- **Knowledge fits** Industrial engineering and economics decide throughput, working capital and
  contracts. A kiln's batch time and the packing rate set the capacity of the whole line. A faster
  feeder can tie up cash in inventory while output stays flat. In a materials variant, firing
  shrinkage determines which blanks make the required fit, changing both yield and station load.
- **Screen** Use a scrolling plan, factory-floor cutaway or machine close-up with zoom-out. Mark queues at the station that causes them.
- **Examples**
  - A 1910s bakery feeds one mixer, oven and cooling rack. Batch size shifts the bottleneck over a morning.
  - A lunar recycling cooperative expands through several workshops. Processing, storage and power capacity limit the contracts it can accept.
- **First minute** Carry a clay blank to the first bench within 30 seconds. Attach one feeder and
  watch the next run automatically into a short packing queue.
- **Ask** Line (two rates and one buffer) · demand (one contract with a deadline) · rebuild (refund
  during opening order).
- **Tension** Another kiln may look productive. A cheap packing shift raises output sooner but
  leaves the line exposed to the next batch change.
- **Feel** Input starvation raises a hollow flag and output obstruction raises a solid wedge. A
  remedy visibly drains the right queue.
- **Ceremonies**
  - The first automated batch follows the line in one tracking shot and the dispatch bell interrupts the
    machine rhythm.
  - A contract closes as the driver seals the loaded vehicle and the floor settles to idle.
- **Playable trial — Community print shop**
  - **Decision.** Promise the next order, allocate drying racks and route pages to binding. Wet ink occupies rack space and delays the next batch.
  - **Evidence.** Keep the press schedule fixed and change paper stock. Show where the blocked batch is held and what finishes by pickup. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose queue lengths and estimates available to the operator. Verify conforming orders delivered under held-out order mixes. Compare informed and baseline runs with matching seeds.
  - 领域落地示例、参考出处和总审用法见[生产链拆解](game-design-teardowns.md)
- **Design examples**
  - Show items in motion so the stopped input or backed-up output identifies the faulty station.

    Reference: Factorio’s visible bottlenecks.

  - Show the full production line working and mark the first completed dispatch.

    Reference: Satisfactory’s first dispatch from an automated line.
- **Traps** Selling stored goods at a fixed premium regardless of cost can make stockpiling dominate
  the chain.
- **Edu trap** A production accounting form with decorative belts removes the routing game. Shipment
  success and margin must follow the rates, buffers and costs of what is installed on the floor.
- **Scale**
  - **Vertical slice** At least 60 minutes across orders with distinct materials, station
    bottlenecks and competing delivery windows. Fulfilled orders finance equipment that opens a
    different production chain.
  - **Full content** Add power and competing contracts, then 6–10 sites, 20+ production chains and
    25–45 hours of production goals.
- **Agent challenge** Bottleneck diagnosis and throughput planning. Vary part mixes, cycle rates
  and delivery deadlines. Verify shipments against demand and input budgets across several
  batches. Hold out station graphs and orders.
- **Later** Add reusable blueprints after performance and save/restore hold for a full shift at the
  first factory.


## Racing

- **Core verb** Steer, brake and accelerate to find a faster line and pass at the right point.
- **Fantasy** Drive a light rally buggy through switchbacks where weather and the road surface
  change each stage.
- **Knowledge fits** Mechanics gives grip, load transfer, corner radius and momentum consequences.
  An early brake buys a more stable turn and faster exit on loose gravel. Geography shapes gradient
  and drainage, changing the same road after rain.
- **Screen** Choose cockpit, chase or overhead. Show speed at the vehicle and the next choice in the track geometry.
- **Playable example** Open Sunset Run in a browser. On the first
  right turn, compare steering alone with holding Space while steering and releasing as the road
  straightens. Watch the charge bar, exit speed and remaining room before the opposite bend.
  Repeat on the mirrored route. If a collision traps the player, check low-speed steering and
  rival separation before adjusting the race pace.
- **Examples**
  - Run one lap of a 1930s dirt oval. Throttle and corner radius determine slip.
  - Race solar cars down future mountain stages. Energy and descent speed shape your racing line over a season.
- **First minute** Reach a bend within 30 seconds. Compare coasting into it against braking earlier
  on the paved lead-in, with the tire response audible and visible.
- **Ask** Driving model (arcade handling with distinct grip) · format (rivals and time trial) ·
  surface (dry and wet on one track).
- **Tension** A narrow inside line shortens distance and increases turn demand. A wider entry gives
  up space before the bend and can gain speed through the exit.
- **Feel** Tire tracks spread when grip goes. Engine tone and visible body load change together, and
  motion effects can be reduced without losing the grip cue.
- **Ceremonies**
  - A close pass holds both cars in frame through the next braking point.
  - At the finish beam, marshals flag the winner and the delta banner lands after the timing flash.
- **Playable trial — Rain at the quarry bend**
  - **Decision.** On a marked gravel approach, brake before turn-in or coast to the apex. A wet rut
    changes when the front tires can carry both turning and braking force.
  - **Evidence.** Keep the approach speed fixed and run the two inputs on dry and wet seeds. Draw
    the slip onset on the road and show the split at the next timing beam. Include one recovered
    slide and a clean retry with ordinary controls.
  - **Environment.** Expose grip cues at the visible road only. Score checkpoints in order and
    compare the fastest legal sectors on held-out gradients and weather.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Let braking and weight transfer visibly change tire load and the car’s turn-in.

    Reference: Assetto Corsa’s weight transfer under braking.

  - Cue upcoming surfaces and terrain early enough to influence speed through each sector.

    Reference: DiRT Rally’s surface changes and route cues.
- **Traps** Invisible grip variation, arbitrary opponent speed changes and recovery that skips a
  hard corner.
- **Edu trap** A physics quiz that grants a speed boost makes the track incidental. Lines and
  surface interactions must determine sector time and finishing position.
- **Scale**
  - **Vertical slice** At least 60 minutes across events with distinct layouts, grip conditions
    and rival tactics. Championship results unlock tuning options and new disciplines.
  - **Full content** Add contrasting disciplines or surfaces, then 10–16 tracks, 8+ tuned cars and
    15–30 hours of events and time trials.
- **Agent challenge** Control across changing surfaces. Vary grip transitions and corner
  sequences. Verify stage time and checkpoint order. Hold out course families and surface
  layouts.
- **Later** Add weather variation through each lap and a championship after grip and sector feedback
  stay consistent at all speeds.


## Roguelike / roguelite

- **Core verb** Read a route, fight through it, draft one upgrade and carry the build until escape
  or loss.
- **Fantasy** Guide a courier through shifting maintenance tunnels with a lamp and whatever tools
  fit the pack.
- **Knowledge fits** Probability and decision theory drive conditional risk, information and
  attrition. A promising route can be a poor bet with a damaged lamp or a build that has exhausted
  its crowd control. Material properties can govern what tools do.
- **Screen** Choose framed rooms, side-view traversal or top-down navigation. Show upgrades on the avatar and pressure on its routes.
- **Examples**
  - A Bronze Age courier crosses three caves. A larger lamp reaches farther and slows the entry to each jump.
  - An orbital repair unit explores a branching station across repeat runs. Different power budgets favor different tools and routes.
- **First minute** Enter a safe chamber, use the dash to pass a slow creature, then take one of two
  tools presented beside the exit. The next doorway visibly favors one of them.
- **Ask** Loop (six authored rooms shuffled by seed) · pace (real-time dash and strike or turn-by-turn
  grid) · persistence (new starts or horizontal unlocks).
- **Tension** Take a specialized tool for a visible next route or pick a weaker one that keeps more
  routes plausible. Either leaves a resource under pressure.
- **Feel** A selected tool fits onto the avatar and changes the next swing or dodge trail. A latch
  clicks distinctly on the chosen route.
- **Ceremonies**
  - A room clear gives a short quiet beat after the last creature falls, then unlocks both exits.
  - At escape the camera follows the lamp into morning as the sound of the tunnels gives way to street
    traffic.
- **Playable trial — Tidal cave survey**
  - **Decision.** Pick gear after each chamber and decide whether to take a low passage. Water rise can close an exit while a heavy kit extends survey reach.
  - **Evidence.** Replay a dry route after increasing the tide schedule. A lighter kit and an early turnaround should now pay off. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Hold out chamber connections and tide sequences. Score confirmed survey marks only when the team exits. Compare informed and baseline runs with matching seeds.
  - [Design and review examples](game-design-teardowns.md)
- **Design examples**
  - Use clear room endings, visible upgrades and immediate contact cues to mark progress through a run.

    Reference: Hades’s room clears and upgrade cadence.

  - After a change in route risk, show the remaining recovery margin before the next commitment.

    Reference: Loop Hero’s route changes and accumulating risk.

  - Give turn-based movement and abilities consequences in the environment that can change later runs.

    Reference: Caves of Qud’s systemic interactions between turns.
- **Traps** Permanent stats can trivialize the choices that make a fresh seed worth trying.
- **Edu trap** Randomly ordered fact rooms are still a quiz. Known route odds, remaining charges and
  build synergies must determine which risks the player can survive.
- **Scale**
  - **Vertical slice** At least 60 minutes across short, branching runs with distinct
    encounters, upgrade trade-offs and boss phases. Between runs, open new starting builds and
    routes that change the next attempt.
  - **Full content** Add a second biome with new builds, then 4–5 biomes, 50+ authored rooms, 5+
    bosses and 20–40 hours of viable repeated runs.
- **Agent challenge** Sequential risk and build adaptation. Vary encounter combinations,
  pressure and upgrade availability. Verify a full seeded run clear. Hold out room families and
  upgrade combinations.
- **Later** Add lasting unlocks after the template build can win and fresh seeds require different
  decisions.


## Real-time strategy (RTS)

- **Core verb** Dispatch workers, build supply, scout and issue simultaneous field orders.
- **Fantasy** Keep a mobile expedition supplied long enough to capture a contested field station.
- **Knowledge fits** Operations research and geography power gathering, travel and tempo. Shorter
  worker cycles increase deployable capacity. A bigger force can arrive late if its staging and
  replenishment cycle is longer than the opponent's.
- **Screen** Use a scrolling field or fixed arena. Show paths and interrupted orders on the map with the unit that received them.
- **Examples**
  - A 1700s expedition gathers timber for one hill station before a rival closes the approaches.
  - Guide settlers across a science-fiction frontier. Competing supply networks and simultaneous objectives span several maps.
- **First minute** Order one worker to a visible seam, then send the scout to the flagged ridge.
  Both act while the rival starts crossing.
- **Ask** Economy (one resource and workshop) · opponent (signaled AI waves) · objective (hold a
  field station).
- **Tension** Dispatch workers to a dense remote deposit or take the nearby thin seam and reinforce
  sooner. Scouting shows which opening the rival might contest.
- **Feel** An order draws its route and gives one short acknowledgement. Longer paths show where the
  unit is trying to go when blocked.
- **Ceremonies**
  - An approaching wave is revealed in silhouette on the ridge, with a horn before it arrives.
  - The captured station sends a visible signal to the workshop and crews answer in chorus.
- **Playable trial — Orchard frost response**
  - **Decision.** Order scarce crews to shield saplings or open warm-air paths. Night winds and travel times determine which rows stay above the damage limit.
  - **Evidence.** Reverse wind for the same orchard and replay one set of timed orders. Mark which tree rows now need crews first. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Provide crew assignments, public forecasts and measured temperatures. Score surviving trees on new wind and terrain pairs. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Begin with assigning workers, let the economy settle, then apply the first pressure.

    Reference: Age of Empires II: Definitive Edition’s worker-to-economy opening cadence.

  - Make new territory affect the supplies available before a resource-scarce season.

    Reference: Northgard: Definitive Edition’s seasonal pressure on territory.
- **Traps** Autonomous retargeting and unseen casualties make a strong economic decision feel
  arbitrary.
- **Edu trap** A resource-allocation quiz between fights strips out real-time opportunity cost. Make
  travel, stock and order timing jointly determine whether the force can arrive and hold.
- **Scale**
  - **Vertical slice** At least 60 minutes across scenarios with different terrain, faction
    economies and objective races. Campaign results carry a roster choice into the next
    operation.
  - **Full content** Add adaptive rivals, then 4–6 factions, 12+ skirmish maps and 15–25 hours of
    campaign missions.
- **Agent challenge** Concurrent resource allocation under fog of war. Vary harvest access,
  simultaneous fronts and rival policies. Verify objective control at the deadline. Hold out
  maps and opponents, with past policies available for self-play.
- **Later** Add fog and adaptive base building after order handling and simultaneous economy hold
  under load.


## Sports

- **Core verb** Move into position, time contact, aim a return and set up the next point.
- **Fantasy** Play a court sport in a breezy outdoor league where positioning and shot shape beat
  raw power.
- **Knowledge fits** Mechanics and geometry drive rebound angle, spin, momentum and court coverage.
  In a racket sport, topspin lets a faster return dip inside the baseline, then changes how high
  and fast it bounces. A short diagonal trades depth for a longer recovery run by the opponent.
  Game theory drives deceptive setups, anticipation and doubles roles.
- **Screen** Choose broadcast, overhead or athlete-follow framing. Keep contact, equipment and landing in view.
- **Examples**
  - Play one 1920s clay-court tennis set. Spin changes the opponent’s return height.
  - Run a future roller derby season. Body position and team rotation shape scoring on banked tracks.
- **First minute** Meet a slow serve and return to the visibly open side. The rival's recovery makes
  the next placement opportunity legible.
- **Ask** Format (best of three short sets) · opposition (one AI rival) · shots (flat, lob and
  volley).
- **Tension** A powerful shot can win fast if the opponent is late. A shorter angled shot draws them
  off the court but concedes time to recover.
- **Feel** Racket contact, floor bounce and net clips each have distinct sounds and trajectories.
  Player pose makes both input and committed recovery visible.
- **Ceremonies**
  - A long rally draws crowd sound down near match point, with camera framing held through the
    winning bounce.
  - At set point the line judge signals first and the scoreboard then turns with a short stadium
    cue.
- **Playable trial — Courtyard bowls**
  - **Decision.** Choose aim and release weight to land near the marker. The court slope and surface drag change where each bowl stops.
  - **Evidence.** Keep release weight fixed and switch the slope. Show which lane gains the advantage and how a short shot affects the next end. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Give the agent the markings and bowls a player can inspect. Verify the match result over held-out court conditions. Compare informed and baseline runs with matching seeds.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Keep the ball, player positions and momentum visible and show the scoring move in the goal replay.

    Reference: Rocket League’s momentum and goal replays.

  - Offer timing assists while keeping shot placement consequential and the match state visible.

    Reference: Super Mega Baseball 4’s timing assists and shot placement.
- **Traps** Aiming assistance that guarantees open corners and a camera that crops either athlete
  during a placement decision.
- **Edu trap** A rules quiz before each serve turns the court into a reward. Shot choice, contact
  timing and coverage must govern point outcomes.
- **Scale**
  - **Vertical slice** At least 60 minutes across short fixtures with distinct opponents,
    surface conditions and score pressures. League standings open fixtures that reward a
    different match plan.
  - **Full content** Add doubles and surface differences, then 8+ venues, a league roster and 15–30
    hours of seasons and challenges.
- **Agent challenge** Interception and adaptation to an opponent. Vary bounce surfaces and
  opponents' placement policies. Verify final match score under the sport's fault rules. Hold
  out opponents and courts.
- **Later** Add online ranking after contact windows and bounce rules remain legible with local play
  and bots.


## 潜行 / Stealth

- **核心动作** 读巡灯、借遮挡前进，带着目标撤回起点。
- **玩家身份** 在《绒线巡灯房》帮织班送出色票。巡灯偶会把亮缝上的身影与金属板上的响声分别记一笔。同一步同时触发两种线索，就会被盖上退回章。
- **适合的领域** 路径图、可见性和离散感知。短路跨两块地板，落脚时同时被看到和听到，反而比走弯路更危险。原型采用作者的巡灯规则 v1。
- **两个落点** 织样馆的回廊中，值班员要带回色票，绒帘给折返留了缓冲。雪镇的戏偶后台，提灯维修员接回掉落的曲谱，帘后安全，但幕帘每次开合都会换掉可走的路线。
- **画面** 俯视一座浅赭画布托盘，绒布用短线纹，铜栅用并列空隙，巡灯的地面光域用边线示意。色票台和返还桌在同一镜头，手机从纵向折叠两条路，仍能同时看清落点与退路。

### 首分钟与重试

- **0–10 秒** 返还桌上的织班伙伴指过色票台。巡灯偶转一次头，在地面短暂画出光域。
- **10–30 秒** 玩家先走到近处绒布，看到原处铜缝亮起，再选择等它转身、走过铜缝或在拐角拉动假影。第一次安全移动就能看到脚印和布帘震动。
- **30–60 秒** 玩家拿到显眼的三角色票。若巡灯抬起一根警戒针，退进绒帘可退回安全刻度，再带着票回桌交接。退回章与织班接票用同一个俯拍构图，留住相应动作痕迹。
- **失败与重试** 双针亮起触发退回章。失手帧显示眼形与波纹中的相关线索，颜色、节奏和色票在同种子重试时复位。

| 动作族 | 键盘与触屏 | 风险与反馈 |
| --- | --- | --- |
| 穿行 | 方向键/点邻接地块小步走；Shift 加方向/在铜缝捷径点冲步标记 | 冲步省一个决策拍，金属震动留下声圈。小步允许在中间观察。 |
| 守候与撤退 | 空格/点当前脚印等；方向键/点身后的遮挡退 | 等一步可错开光域，也可能多吃一次目击。退到绒帘后，警戒针会在安静的一拍落回。 |
| 调开巡灯 | 在绒角按 E/点线绳 | 假影占一个行动拍，每轮一次。线影留住巡灯两个后续行动拍，提前以一枚双格旗提示时长。 |

- **可玩试验** 固定巡灯相位与起点，比较静步无警戒返还、假影后带一格警戒撤退、硬冲触发双针。[规则、回放及参照](game-design-teardowns.md)
- **体感与仪式** 先看到光擦过布边，再看到警戒针。声纹配空间音，关音后两种线索仍各有形状。返还时三角色票被夹进空卡位，搭档开口说话，灰灯落回巡逻。
- **询问** 以零警戒自选挑战，还是只求安全返还。默认取回票即完成，零警戒与剩余假影记进结果供再玩。
- **原型判断** 若新手能在第一次警戒后指出自己为何被注意，并主动选一条看得到的退路，保留。若需要口头告知巡灯何时能看到玩家，重画灯域和脚点。
- **陷阱** 警报只有满格结论，冲步声和目击无法追溯，或目标到手后镜头再找出路。线索和返回路都应在作决定之前有形。
- **规模与环境** 先做一室一灯。后续竖切扩至至少 60 分钟的不同空间、双目击路线和交接条件。环境练预判感知与带物折返，在未见房形和相位测试带票返回；观测只给当前信号和地图可见部分。


## RPG (story-driven)

- **Core verb** Explore, intervene in arguments and fights, and build a party that can change how a
  conflict ends.
- **Fantasy** Lead a party of interpreters through cities where speech, alliances and magic all have
  consequences.
- **Knowledge fits** Chinese and English can be the combat and dialogue system. Address, register
  and indirect requests change trust, concessions and resolve. A direct demand can put a public
  official on the defensive while a private offer opens a coalition. In magic, address chooses
  whom a binding utterance reaches, and the scope of a negation determines which vow it undoes.
  Literature adds voice and conflicting motives.
- **Screen** Choose follow exploration, room-wide scenes or close conversation framing. Keep active characters and usable exits readable.
- **Examples**
  - A multilingual band reaches a 1970s festival by repairing a missed handoff. One town and one gig make a short adventure.
  - An interpreter party challenges oaths and brokers alliances across a Renaissance-inspired mountain campaign. Where they speak changes future access.
- **First minute** Walk into a dispute within 30 seconds. Address either speaker and offer the
  bridge token where both can see it. A companion shifts position when one responds, opening a
  distinct route or next move.
- **Ask** Setting, party composition, conflict format and how speech affects outcomes.
- **Tension** A public challenge can break an adversary's resolve and raise the cost of future
  alliances. Companion reactions signal who will back a quieter route.
- **Feel** An addressed companion turns before speaking, participants lean in or pull away and the
  affected speaker's stance changes on commitment.
- **Ceremonies**
  - A decisive intervention cuts to the affected characters in order, then opens the path the
    alliance secured.
  - A chapter return stages changed greetings and a new procession through the same street.
- **Playable trial — Traveling repair crew**
  - **Decision.** Choose who repairs the lift and what the crew promises a town. A licensed mechanic can sign off the lift, and a pledge uses stock needed in the next town.
  - **Evidence.** Save before the pledge. Compare the same later request from both branches and show the changed supplies and conversation options after restore. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Publish commitments the party knows about. Verify which towns receive working service on new routes without exposing dialogue answers. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Have accumulated traits change the dialogue choices and show the consequence in the scene.

    Reference: Disco Elysium’s traits in dialogue outcomes.

  - Let party roles support different approaches with distinct quest and combat outcomes.

    Reference: Divinity: Original Sin 2’s party roles and multiple resolutions.
- **Traps** A binary politeness meter flattens context. Multiple identical outcomes make character
  motives irrelevant.
- **Edu trap** Vocabulary checks, translation blanks and speech graded by a dictionary make language
  an exam. Let utterances change what allies and rivals do in combat and dialogue, with distinct
  viable approaches.
- **Scale**
  - **Vertical slice** At least 60 minutes across consequential quests, conflicting loyalties
    and contrasting party builds in one district. The chapter ending carries relationships and
    access into a different quest route.
  - **Full content** Add a second city arc and persistent allies, then 4–6 regions, 6–10 companions
    and a 25–40 hour branching campaign.
- **Agent challenge** Contextual negotiation and long-horizon relationship planning. Vary
  audience, goals and conflicts between obligations. Verify the chapter outcome and its costs.
  Hold out alliances and conflict graphs.
- **Later** Add optional voiced languages and companion arcs after the opening conflict supports two
  materially different resolutions.


## Survival / crafting

- **Core verb** Read conditions, gather materials, fabricate shelter and choose when to leave it.
- **Fantasy** Keep a lone traveler and a pack animal alive on a windy chain of northern islands.
- **Knowledge fits** Geography, ecology and thermodynamics govern seasonal access, renewable
  resources and heat loss. A closer hollow may retain more warmth than a fully exposed ridge.
  Gathering more from one accessible patch can make subsequent trips longer.
- **Screen** Choose first-person exploration, terrain section or elevated follow. Show exposure and supply in gear, structures and nearby life.
- **Examples**
  - In a 19th-century snow valley, keep a traveler warm for one night. Windbreak placement changes fuel use.
  - On a distant planet, maintain safe rooms across seasons. Available materials and air loss determine which trips are possible.
- **First minute** Take fallen fuel from a nearby stand and place it in a hearth behind a windbreak.
  A sudden gust visibly affects both sheltered and exposed positions.
- **Ask** Pressure (wind and cold) · shelter (modular on site) · recovery (checkpoint at the
  shelter).
- **Tension** Travel farther before night for durable materials or build a basic wall now. Wind
  direction and fuel weight make the decision legible.
- **Feel** Gathering changes the resource silhouette. Breath, clothing and flame respond locally to
  a change in shelter.
- **Ceremonies**
  - The first cold front pulls light and sound out of the open coast as the shelter stays lit.
  - Dawn pushes smoke straight up and the animal emerges once the weather has passed.
- **Playable trial — Snowfield shelter**
  - **Decision.** Choose whether to gather insulation or patch the shelter before nightfall. Wind exposure and wet materials change heat loss.
  - **Evidence.** Hold the gather route fixed and start with a damp inner layer. Show which repair buys more warm time and why a familiar shelter plan fails. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose weather, gear and visible wear. Verify survival through held-out night conditions with a budget on materials. Compare informed and baseline runs with matching seeds.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Show weather, carried weight and shelter cost before the player chooses a route.

    Reference: The Long Dark’s weather and shelter trade-offs.

  - Let players assemble shelter directly, then return to it for improvements unlocked along the route.

    Reference: Valheim’s shelter construction and return loop.
- **Traps** Slow depletion with no counterplay and crafting recipes with interchangeable material
  properties.
- **Edu trap** A field guide quiz that grants warmth makes the environment scenery. Soil, wind,
  access and materials must change the actual cost of staying alive.
- **Scale**
  - **Vertical slice** At least 60 minutes across distinct expeditions, weather threats and
    shelter decisions. Recovered tools and mutual aid open new routes with different resource
    pressures.
  - **Full content** Add resource renewal and seasons, then 5–7 biomes, 30+ meaningful recipes and
    25–45 hours of expedition goals.
- **Agent challenge** Resource planning over an expedition. Vary weather, regeneration and
  travel duration. Verify arrival at the destination with the required resources through the
  final weather window. Hold out biomes and forecast patterns.
- **Later** Add cooperative play and ecosystem feedback after the first night's stakes and recovery
  are readable alone.


## 生存恐怖 / Survival horror

- **核心动作** 用有限的灯芯换取可靠移动和观测，听到动静时改走摸索退路。
- **玩家身份** 在《灰窑听灯室》取回一枚仍能留下声纹的窑片，把拓印带回气闸。灯每点一次少一格。沿扶手摸路能省芯，却要在原地多留一拍。
- **适合的领域** 资源账、折返距离和可感知的危险相位。去时省下的一格灯芯，可能恰好够你在危险贴上来之前照亮返程。作者的虚构窑室规则 v1 界定威胁和灯芯。
- **两个落点** 停用的灰窑保存着窑工的声纹，回程可解开扶手门。山腹封存所的馆员要在回声翻面前捧回一页唱片模具，停在原地比负重跨过门槛更危险。
- **画面** 近俯视切开的窑室，折返的扶手始终留在一侧，耐火砖、层层灰痕和邻室铜片给房间辨认度。暗部用炭褐，白灰勾轮廓，舱门内呈低饱和琥珀色。开灯照亮手和邻室，离开后仍能看到门槛、扶手端点和危险来源。

### 首分钟与重试

- **0–10 秒** 气闸搭档递来灯，灯匣上看得见五格。手边的扶手通向灰廊，窑槽方向传回一声窑片敲击。
- **10–30 秒** 玩家择一照过去，或沿扶手摸过去。格数和停留时间在脚点上给出反馈，灰廊附近第一次听见威胁的前奏。
- **30–60 秒** 把纸按在窑片上取拓印。此时远处的击声变为有方向的连续敲响，可以花最后一格快退，或去拉开侧闩沿扶手回。灯和气闸同框时，先让人看出是否带回拓印，再让搭档接过。
- **失败与重试** 碰撞时留下尚余灯芯、最后停留处与威胁前奏。空手退到气闸也会结束，结果说明可从何处折返。气闸重开同一 seed，灯芯、闩、威胁和取件状态均回到初始值。

| 动作族 | 键盘与触屏 | 风险与反馈 |
| --- | --- | --- |
| 照明快走 / 取拓 | 方向键/点相邻门槛；在窑片按 E/点拓纸 | 每次耗一芯。快走只用一拍，取拓必须在窑片就位并有灯芯。指尖下的灯环熄一格。 |
| 沿扶手摸行 | Shift 加方向/点扶手末端 | 省一芯，多占一拍；原处响动正在逼近时会被堵住。扶手上的指节逐个落下，用停留计时提示速度。 |
| 开闩撤离 | 在侧廊按 E/点门闩，随后按门向/点相邻气闸目标 | 开闩耗一拍。可以带着拓印走侧门，也可空手先撤。门闩开合与安全室室内光同时可见。 |

- **可玩试验** 固定灯芯与敲击表，对照快退零芯归来、侧门带余芯归来、在同一时刻摸退而被截。[规则、回放及参照](game-design-teardowns.md)
- **体感与仪式** 先听击声或看到对应边缘纹震，再看到局部逼近。气闸里保留搭档的呼吸与交接动作，闭门后才熄灯。静音与减弱动态下，房间震纹、方向符号和余芯仍可辨。
- **询问** 威胁出现方式、舒适度及是否支持中途存档。默认采用无跳惊的单次远足，供给在气闸复位，关卡内先做确定性资源损失。
- **原型判断** 保留能让新手明确说出“我该花这一格”或主动撤回的版本。若关闭音频就无法作出有依据的撤退，补足方向 cue 再试。
- **陷阱** 危险靠随机扑脸，把黑场当遮挡判定，或让资源花完以后仍可照亮读件。信息和余量要在路线决定处兑现。
- **规模与环境** 先验一趟窑室进出。后续竖切用不同气闸、供给分布与威胁轨迹扩到至少 60 分钟的不同远足。环境练资源保全与及时撤退，留未见的返程结构与前奏组合，终局验证带回拓印与余芯。


## Simulation sandbox

- **Core verb** Assemble a working system, run it, trace what it does and revise it against a
  contract.
- **Fantasy** Build devices at a working test range where behaving as designed is the payoff.
- **Knowledge fits** Electronics carries voltage, current, loads, power, feedback and timing through
  a documented circuit model. Physics carries constraints, conservation and stability through joints
  and loads. Chemistry carries modeled conservation, equilibrium and kinetics in sealed, inert
  virtual process modules. In the circuit variant opening one branch can stop its load while a
  separately wired parallel load keeps running.
- **Screen** Choose a bench close-up, free assembly view or node-and-object projection. Attach probes to the measured parts and show the test at the output.
- **Examples**
  - On a present-day repair bench, wire a light and use one probe to find its open circuit.
  - Build lift mechanisms for a Renaissance hill city. Load, leverage and clearance determine success across contracts.
- **First minute** Connect one load across the source, then throw the switch. A visible response and
  current trace distinguish a complete circuit from an open return.
- **Ask** Engine (circuits) · pace (pause and step) · goal (stable power delivery under a changing
  load).
- **Tension** Adding capacity uses space and cost. A simpler design may fail the visible load
  excursion or exceed a component rating.
- **Feel** Sockets show contact by shape and tone. A probe follows the signal and flags the first
  modeled fault at its component.
- **Ceremonies**
  - First live load makes the robot take its first step on camera.
  - A stress test follows the fault or stable response from source to load, with the contract seal
    landing only after the test window.
- **Playable trial — Two lights at the bench**
  - **Decision.** Wire both lights to the source within the connector budget. Choose which branch
    to isolate when one bulb cuts out. Define what the battery and the load models approximate.
  - **Evidence.** Save the initial board, open the branch and measure the output at both bulbs.
    Undo, replay the same probe and compare against a series-wired board. Show a failed test and
    a working redesign in the browser.
  - **Environment.** Expose public probe readings and legal ports. Score steady output through
    the required test window. Hold back load and fault combinations.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Let the player connect terminals directly and probe individual junctions with live instruments.

    Reference: CRUMB Circuit Simulator’s direct wiring and live circuit probes.

  - Test the same machine both in the construction view and in operation. Show which design choice caused the operating result.

    Reference: Kerbal Space Program’s construction-to-operation feedback.

  - Accept any build that meets the contract and show the costs of alternate working machines.

    Reference: Opus Magnum’s open-ended machine contracts.
- **Traps** A solver that masks invalid states, arbitrary part exceptions or unlabelled model limits
  defeats diagnosis.
- **Edu trap** An experiment recipe with a prescribed answer becomes a lab worksheet. Allow original
  designs and let engine behavior, calibrated measurements and a load contract determine whether
  they work.
- **Scale**
  - **Vertical slice** At least 60 minutes across contracts with different operating constraints
    and failure modes. A saved bench, parts inventory and completed designs open more demanding
    contracts.
  - **Full content** Add model fidelity and instrument milestones, then 40+ components, 30+
    contracts and 20–40 hours of design challenges in the selected domain.
- **Agent challenge** System identification and iterative design. Vary load profiles, part
  tolerances and component budgets. Verify sustained test performance over a full contract. Hold
  out loads and fault combinations.
- **Later** Add additional engine families only after the first passes deterministic replay and
  visibly differentiates viable designs.


## Third-person action

- **Core verb** Read an enemy windup, evade or interrupt, then chain a different attack through the
  opening.
- **Fantasy** Fight as an acrobat against hulking courtyard automatons that can be turned against
  the scenery.
- **Knowledge fits** Mechanics and geometry give mass, balance, reach and momentum consequences. A
  tall construct can be tilted outside its support base by a sweep during a weight transfer. A
  height advantage can open a different follow-up.
- **Screen** Use shoulder follow, orbiting arena or fixed encounter framing. Frame contact and the resulting movement.
- **Examples**
  - An 1880s acrobat dodges a wind-up machine in a three-minute act, then trips it during a weight shift.
  - A future salvage athlete moves through a chain of derelict habitats. Different machine masses and outlines change when counters work.
- **First minute** Read one slow windup, sidestep and interrupt its exposed recovery. The automaton
  stumbles into a nearby prop in full view.
- **Ask** Defense (dodge first) · structure (short arena sequence) · optional scoring (variety and
  clean reads).
- **Tension** A longer chain raises stagger while narrowing the recovery window. Two enemies
  entering on different beats make the shorter route safer.
- **Feel** Silhouettes track mass transfer. A clean evade draws a tight afterimage, while a heavy
  impact sends fragments from exactly where it landed.
- **Ceremonies**
  - A perfect counter keeps both actors framed in a brief readable impact pose.
  - The champion topple follows its shifting balance to the landing, then returns the camera before
    control resumes.
- **Playable trial — Parcel sorting yard**
  - **Decision.** Move a worker, line up a rolling crate and redirect it at a junction. The mass and approach angle determine how much braking room is needed.
  - **Evidence.** Replay one approach with an empty and a loaded crate. Show contact and slide in the world and clear enough camera space to plan recovery. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose the same angle and load information available to the player. Verify intact arrivals on new junction layouts. Compare informed and baseline runs with matching seeds.
  - 案例、领域落地和试玩评审见[类型拆解](game-design-teardowns.md)。
- **Design examples**
  - Give launches and follow-ups distinct timing and poses so each available move reads during the combo.

    Reference: Devil May Cry 5’s launch and follow-up rhythm.

  - Have the opponent’s posture show the current phase and the opening during recovery.

    Reference: Black Myth: Wukong’s silhouettes for phase and recovery.
- **Traps** Camera occlusion hides the opening. Identical hit effects mask whether positioning
  worked.
- **Edu trap** An anatomy or physics question selecting a combo removes embodied timing. Balance,
  range and recovery must change which route through the fight can win.
- **Scale**
  - **Vertical slice** At least 60 minutes across distinct arena layouts, enemy combinations and
    boss phases. Recover a style kit that changes how the next mission can be approached.
  - **Full content** Add a second kit, then 10+ arenas or missions, multiple boss phases and 10–20
    hours plus replay ranks.
- **Agent challenge** Timing and adaptation to telegraphed behavior. Vary move sequences and
  overlapping threats. Verify encounter clears and the final objective. Hold out arenas and
  adversary patterns.
- **Later** Add extra styles after camera collision, cancel windows and silhouette readability pass
  throughout the slice.


## Rhythm

- **Core verb** Anticipate the phrase and strike, hold or release at the moment the performance
  needs it.
- **Fantasy** Lead a rooftop percussion ensemble that answers one another across a neighborhood.
- **Knowledge fits** Music theory drives pulse, meter, subdivisions, syncopation and phrasing.
  Correct timing can mean sustaining across a strong beat or answering an offbeat. Acoustics can
  shape which strike brings out a layer.
- **Screen** Put cues on instruments, performers or a track that follows a moving object. Keep timing legible with reduced motion.
- **Examples**
  - A 1950s tap duo alternates steps across two patches of stage floor in one song.
  - At a future dance festival, build ensembles for several venues. Different meters and holds alter how the parts fit.
- **First minute** The partner plays a clear pulse. Strike one resonator on the accented return,
  then see what one early strike changes in the response.
- **Ask** Input (keys and touch) · calibration (quick and repeatable) · scoring (timing plus held
  duration).
- **Tension** Chasing every audible note makes the player's part late. Read the accented gesture to
  hold silence or sustain while the partner fills the gap.
- **Feel** Each instrument answers with its own pose and note. Early and late cues have opposing
  directions and the same visual timing reference remains in reduced motion.
- **Ceremonies**
  - At the first full phrase, the other players join and add their layers on successive accents.
  - The finale holds the ensemble in its last shared pose before the crowd answers and the grade
    settles in the rail.
- **Playable trial — Bell foundry trial**
  - **Decision.** Commit a strike when the cast is in range. Different sizes ring at different rates and change where the next strike belongs.
  - **Evidence.** Replay the input pattern on two bell sizes. Make early, late and on-time results distinct in muted play. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Expose the same phase cues and input quantization to the policy. Verify completed patterns at held-out rates. Compare informed and baseline runs with matching seeds.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Teach one input, then vary its timing with meter, rests and overlapping parts.

    Reference: Rhythm Doctor’s layered timing from one input.

  - Animate the stage continuously to show performance quality, including near misses and imperfect notes.

    Reference: Trombone Champ’s continuous feedback for imperfect notes.
- **Traps** Frame-count charts, uncalibrated touch input and a moving camera obscuring cue timing.
  Use deterministic song ticks for harness replay.
- **Edu trap** A music notation quiz between tracks makes musicians props. Accuracy and recovery
  must come from meter, phrasing and phase while the ensemble plays.
- **Scale**
  - **Vertical slice** At least 60 minutes across authored tracks and charts with genuinely
    different rhythm and timing patterns. Set results unlock new meters or arrangement paths.
  - **Full content** Add contrasting meter and styles, then 25–40 tracks across several difficulty
    paths and 12–25 hours of progression and mastery.
- **Agent challenge** Predictive timing and recovery after errors. Vary tempo, meter and phrase
  density. Verify accuracy and completion over the complete set. Hold out tracks and chart
  families.
- **Later** Add authored remixes and a chart editor after calibration and signed timing feedback
  hold for touch and keys.


## Tower defense

- **Core verb** Place, aim and upgrade defenses along routes, then commit the next wave.
- **Fantasy** Hold an orchard skyport against mechanical pests that follow different approach arcs.
- **Knowledge fits** Geometry and control systems determine overlapping coverage, reload phase and
  throughput. A wide range is weak if it clips only one short section of a fast enemy's path.
  Population dynamics can supply bounded waves whose timing creates real capacity pressure.
- **Screen** Choose an overhead network, a side-on front or a rotating small arena. Preview coverage and mark breaches on their routes.
- **Examples**
  - In a Victorian glasshouse, arrange traps for mechanical beetles. Corners and reload timing matter over three waves.
  - Defend a planet’s relay chain from simulated debris. Phase interceptors across a network with varied terrain and trajectories.
- **First minute** Place one turret beside a bend and ring the bell. See two corridors of different
  overlap and a visible first catch before expanding enemy types.
- **Ask** Layout (two approaches) · planning (waves separated by a breath) · first counters (fast
  and shielded).
- **Tension** A forward turret covers more ground. Two shorter arcs make shield windows overlap and
  leave the back route thin.
- **Feel** Arc previews trace reachable segments on the ground. Impacts and blocked shots have
  different shapes and notes.
- **Ceremonies**
  - Arrival starts with the warning vane snapping toward an entrance before the swarm appears.
  - A clear ends with a gate seal, a short sting and a quiet build interval with the last blocked
    route still visible.
- **Playable trial — Water treatment intake**
  - **Decision.** Fit screens and settle basins along two channels. Screen aperture and flow split determine which debris reaches the intake.
  - **Evidence.** Send fine silt through yesterday’s coarse-debris setup, then change one device. Show where the retained material and the leakage go. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Generate loading sequences and hold out channel shapes. Score outlet quality and throughput together. Compare informed and baseline runs with matching seeds.
  - [Design evidence and paired play examples](game-design-teardowns.md)
- **Design examples**
  - Keep the path and each defense’s reach visible so a leak can be traced to placement.

    Reference: Kingdom Rush’s paths and visible tower coverage.

  - Give threat types distinct properties and upgrades complementary strengths.

    Reference: Bloons TD 6’s complementary defense upgrades.
- **Traps** One tower dominating all maps makes coverage and wave reading irrelevant.
- **Edu trap** A quiz that grants turrets or stops each wave turns the lane into a reward. Range,
  timing and counter coverage must determine real leaks.
- **Scale**
  - **Vertical slice** At least 60 minutes across maps and wave sets with different terrain,
    threat mixes and counter budgets. Defense results unlock tower roles that change the next
    placement plan.
  - **Full content** Add branching terrains, then 20+ maps, 10+ tower roles and 15–25 hours of
    campaigns and challenges.
- **Agent challenge** Spatial coverage and budget allocation over waves. Vary entry routes,
  threat mixtures and supply timing. Verify the protected route survives the full sequence. Hold
  out maps and wave schedules.
- **Later** Add route editing after the fixed-path game tests overlapping fire and a leak stays
  understandable.


## Turn-based tactics

- **Core verb** Position a small squad, forecast the reply and commit a coordinated turn.
- **Fantasy** Commit a team move whose position and timing survive the reply.
- **Knowledge fits** Mechanics, geometry and geography drive reach, displacement, cover and line of
  sight. A pull can clear a hostile piece yet expose the crew it was blocking. Conditional
  probability can govern uncertain moves when the odds and downside are visible.
- **Screen** Choose a fixed grid, a rotatable board or a zoomable field. Draw movement and threats on the terrain.
- **Examples**
  - Send mountain rescuers across a short 1980s avalanche board. Weight and support determine which moves leave a route back.
  - Command a squad in a science-fiction tournament. Cover, line of sight and timing differ across a season of arenas.
- **First minute** Preview one threatened position, move a unit and commit. Keep its destination
  and the answering move in frame.
- **Ask** Forecast certainty, board extent, roster size and mission objective.
- **Tension** Moving first can unlock a chain pull, but spending that action now can strand the
  escort. Preview landing surfaces and downstream collisions.
- **Feel** Foot rings step along the intended route, with different border shapes for affordable and
  unreachable tiles. Pushes leave directional traces.
- **Ceremonies**
  - A chain displacement plays from the first shove through the final collision without a camera
    cut.
  - The escort escapes and the frame widens as gate lights switch one by one.
- **Playable trial — Cold-room handoff**
  - **Decision.** Assign each worker a move on the loading floor. Loaded carts turn more slowly and two workers cannot use the same narrow transfer lane together.
  - **Evidence.** Swap the move order for a two-cart handoff. Make the blocked lane visible and restore the exact turn for a second attempt. Include the first meaningful choice and finish through a result and retry with ordinary controls.
  - **Environment.** Publish reachable destinations and visible carts. Verify safe deliveries within the shift on new floor plans. Compare informed and baseline runs with matching seeds.
  - [类型拆解与切片对照](game-design-teardowns.md)
- **Design examples**
  - Show target intent before the move, then preview which tile a push will change and who it affects.

    Reference: Into the Breach’s telegraphed intent and displacement.

  - Preview cover and uncertainty before a move so the player can weigh the cost of committing.

    Reference: XCOM: Enemy Unknown’s cover and positional risk.
- **Traps** Cinematics that conceal the acting unit or a preview different from resolution undermine
  planning.
- **Edu trap** Interleaving fact checks with moves makes the board cosmetic. Misreading reach, cover
  or forces must expose a unit and threaten the objective.
- **Scale**
  - **Vertical slice** At least 60 minutes across boards with distinct terrain, squad counters
    and objectives, including a meaningful loss and recovery. Squad progression changes the next
    deployment.
  - **Full content** Add terrain and squad progression, then 20–30 authored battles, 10+ roles and
    15–25 hours of campaign play.
- **Agent challenge** Multi-turn planning with interacting actions. Vary the terrain and the
  number of simultaneous threats. Verify the mission objective and loss limit through
  extraction. Hold out maps and enemy plans.
- **Later** Add persistent injuries after a player can recover from a clear positional mistake and
  replay the battle quickly.
