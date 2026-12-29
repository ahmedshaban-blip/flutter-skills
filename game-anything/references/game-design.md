# Game design

## Build the moment the player came for

For a short game, put the rules in the playable page first. Test one input in play_game before building search tools. If a standalone simulation is useful, import the same rules the page runs. Return to real browser play after each finding. Keep helper scripts out of the delivered game.

Play the current build or inspect the brief. Identify the player's verb, the signal they can read before committing and the consequence they can influence. For a new design, pick a nearby genre and borrow one relationship worth testing. Find a second way to deliver the same experience and choose between them by playing the uncertain part.

For example, [fishing](game-design-genres.md) can reward reading a current or managing a struggling fish. In the first, watch the float drift past the target and recast upstream. In the second, feel the line load and ease off before it breaks. A bank selector with fish counts tests arithmetic. It leaves both experiences untested.

Try the obvious tactic, its opposite and a response to the cue. Observe the actual scene at play speed. If the difference exists only in a log, make it perceptible where the player is looking. If all three attempts play alike, change the rule. If the action already feels expressive, protect it when adding challenge. [Player evidence](playtest-research.md) · Playable contrast.

### Pick one question from play

- The theme changed but the winning move stayed the same
- [Players pass the lesson and stall at the next encounter](level-design.md)
- [An upgrade never pays off or one strategy runs away](economy-balance.md)
- [A hit feels late or a cast seems to disappear](input-controls.md)
- [The enemy seems to cheat or forces a single response](npc-behavior.md)
- [Players finish once and have no new plan](playtest-research.md)

Keep the opening and inputs fixed across builds. Locate the first different consequence, then try a different tactic and a fresh situation. Say what changed in play and what still needs an independent player. A route count establishes reachability. It cannot tell you whether a game is worth repeating.

### Further reading

gameplay · genres · hooks · mda

First attempts, genre choices and staged design

### Test whether the decision changes

Name two plausible tactics and the cue that makes the player prefer one over the other. Try both tactics in both situations. For example, bank a catch early when the storm will close the dock, or keep fishing when a buyer rewards a full hold. Keep a recovery move with a real cost. Show the changing constraint before the choice, then show the cost where the player acted.

A warning from playtesting: three puzzles took one, two and three turns but shared the same solved arrangement. Memorizing the destination beat all three. Change a relationship such as what carries forward, which crossing closes, or whether a resource is more valuable now or later. Prove the change by playing the old tactic again and comparing a viable alternative. Preserve an expressive game with multiple winning routes when their consequences differ.

### Try to break the decision

Play the cheapest plausible win before adding presentation. Skip the upgrade, ignore the side objective, hoard the resource or repeat the opening move. For a small deterministic puzzle, search reachable states using the actual rules, then play the shortest candidate in the browser. Include resources, irreversible changes and turn order in the state. For continuous games, compare representative attempts under matching conditions.

Separate inputs from decisions. A six-click win with four corrections may contain only two choices. Remove a planned action and observe what becomes impossible or more expensive later. If nothing changes, cut the action. To deepen a short route, let an early choice change a later opportunity. Avoid padding it with confirmations.

For example, spend the last battery to reveal a safe crossing now or reserve it for the rescue beacon. A visible tide forecast changes which loss is tolerable. Try both plans to the end. If the battery always refills before the beacon, the supposed sacrifice disappears. Make the consequence legible before commitment and let the player recover at a price.

### Give each option a reason to exist

For a small game, make one decision worth replaying. Pick two plausible plans and compare what each preserves at the same milestone. If one pays at least as much on every relevant axis and costs less, remove the weaker plan or give it a benefit that matters before the ending. Extra inputs, a different animation or unused currency cannot pay for a sacrifice.

A courier can sprint to catch a closing gate or coast to retain charge for a hill. Show both the gate timer and the slope before the fork. Play both plans on a short downhill finish and again with the uphill return. Spend the saved charge in the second trial. If both routes always receive the best grade and the reserve never changes a later choice, the extra resource is decorative.

When the rules have numeric benefits, expose comparable higher-is-better fields in gameState.payoff, such as {delivered, energyLeft}. Use compare_routes on matching starts through the same milestone. Check a claimed tradeoff all the way to the ending. Do not invent a score solely for the check.

### Follow the reward to settlement

Write two winning policies and the visible condition that makes each attractive. Run the same fork twice. Spend the saved resource or show which option it unlocks. Then finish both runs. If the reserve disappears unused and both players receive identical rewards, the ending erased that incentive. Let the reserve buy a different opportunity, carry risk forward, or simplify the choice.

Keep intermediate gameState.payoff separate from gameState.settlement. At victory publish only actual displayed or carried rewards in settlement, using stable numeric keys where higher is better. For example a fast delivery might earn a time bonus while a safe trip preserves cargo value. Compare both endings with compare_routes and inspect the receipts on screen. Equal payouts can be intentional if risk or later options differed. A fabricated badge or an irrelevant leftover balance proves nothing.

### Revise before spending a blind play

For a focused tactical game, test the weakest shortcut before finishing the art. Build two reachable situations where the same controls mean the same tactics. Keep both alternatives usable. Run compare_routes with setups and routes on game/index.html. Each setup is a sequence from a fresh start. Each route is a sequence added after either setup. Publish the numeric level before the branch, and outcome plus payoff or settlement after each action. Look for a different column that advances or has a clear advantage in each situation. A tactic that wins more slowly with less health and the same ending needs a benefit the player actually wants.

Follow review.next. A rework result calls for changing the rule and replaying the counterexample. A needs-test result calls for repairing the evidence. Do not replace a failed policy with a convenient one, hide a level, rename a reward or clear the requested focus. Repeat the checks after every edit including edits following the final player.

### Let the player infer the plan

For a short tactical game with visible rewards select depth alongside strategy and levels. Decide what players can give up now for a distinct opportunity later. Carry the consequence into a new decision before settlement. Show the cost and the threatened outcome on the board. Let two viable plans end with different things worth protecting. Test the same pair of tactics in two situations and take the better plan through the ending.

Teach the input with a neutral example. Keep targets, costs, deadlines, danger and remaining resources legible. Remove default arrows to the solution, green rankings and automatic recommendations from both canvas and text. Offer a clue on demand or after failure. Debrief the consequence of the actual move. If the player could choose by following a highlight, ask what evidence could replace it.

Run play_game through a win. For depth, publish compact outcome and actual numeric settlement. The host tries repeating one control, preserving one exception and alternating two controls. If that pays just as well, change when an investment matures or which future options it closes. Keep the same buttons in the same places. After a blind session check whether the player cites a forecast, quotes a recommendation or simply repeats. Fix the strongest observed issue, rerun the winning and losing plans and invite a fresh player on the revised build.


## Game design

### Designing directly in a new game

Keep the player's role, requested controls, win conditions and explicit teaching goals. Find a moment where the player has to notice something and act on it. If the brief already gives the action, work out its consequences before inventing extra mechanics.

- **Find the decision.** In a fishing game a taut line tells the player to ease off. Reeling brings the fish closer but increases tension. Easing off gives up distance to save the line. Show both distance and tension while the player can still react.
- **Tune the first attempt.** Try reeling continuously, then alternate reeling and resting. If both always win, tension has little effect. If the line snaps before the warning is readable, move the warning earlier or slow the rise. Preserve any difficulty or timing the player requested.
- **Build progression from what changed.** A second fish might surge after a visible wind-up, asking the player to anticipate the pull. Check whether the first strategy now needs adjustment. A new sprite alone changes the presentation.
- **Check coverage.** For a supplied collection, trace entries from the data through the actual selection rules. Compare two runs. Look for unreachable items, broken retries and repeats that crowd out new content.

For input handling, alternative actions and recovery see [interaction design](interactions.md). For deeper examples choose a topic from game development knowledge, including alternative actions and consequences. Use whichever examples fit the game. New direct projects can stop here.

## Existing staged projects

The remaining instructions apply when resuming a recorded concept or design stage.

Inputs: `brief.md`, `requirements.json`, `design/knowledge.json`.
Outputs: `design/concept.md`, `design/design.md`.

### Concept (Step 2)

Start from the activity. In a fishing game, anglers pick water, depth and tackle, read the
bite and land the catch. Species, habitat, season and behaviour change what lands. The
collection gives players a reason to fish new waters. For a larger release, use
[ga-domain](domain.md) to choose situations and rule families that add decisions.
Use the setting agreed in the brief. For a house release follow the catalogue profile.
Open the governing constraints with [domain sourcing](domain.md) and choose a genre for the activity before writing concept cards.

Run the seven-step activity-first derivation and write
the practitioner, verb, stakes, rules, genre, collection and scale in `concept.md`.
Then run the hook method: friction list, ban the five obvious concepts,
at least 22 hooks through 11 lenses, a four-line card each, and the eight tests. Only hooks that
score 10 of 16 go on to the vetoes below; every concept must be fun to watch as well as to play.
Then design each surviving concept backwards with experience first: the
experience the player should feel, the dynamics that produce it, then the rules. Run its early
loop: calibrate on the obvious design, have a separate reviewer score the rubric, revise up to
three rounds, and drop concepts that still fail. No template is chosen before this loop passes.

Read the genre cards in `genres/` whose "Knowledge fits" match the rule shapes in the knowledge
map. Write at least three concepts, one paragraph each: the player's role, the core verb, what is
at stake, and how the main skill rule decides wins and losses. Then veto any concept that fails:

1. **Ablation** – swap the domain rules for arbitrary ones: if play would feel the same, veto.
2. **Outside the loop** – the knowledge appears only in text, questions or rewards: veto.
3. **Number go up** – progress is only scrolling text or growing counters: veto.
4. **The person's words** – the concept contradicts a `user` requirement: veto.
5. **Reader** – the player would mostly read text, pick from cards or click a list of buttons on
   a panel: veto. Show a place with inhabitants, objects the player can act on and staged results.
   The built game is checked too: `ga verify` fails a game whose turns are mostly a worded choice
   menu (U28).
6. **Stepper** – the player carries out the domain's procedure step by step, each turn has one
   obviously right move, or the screen tells the player which move is right: veto. Put the procedure's laws in the
   world and give the player a problem they do not solve for them (see the plays-itself red flags
   in experience first).

Each concept names the location, era, player verb and camera. Describe who or what moves on
screen, the targets of the player's actions, and the payoff the game should stage. Sketch two
different ways to frame the same decision. For example, a tactics board can show threats from
above, while a close inspection view can place the evidence and the disputed event in one shot.
Choose controls and a HUD that leave the action readable at the target play size. The card
examples show possible premises. Derive a fresh premise and give it a plain working title. Record the five catalogue IDs when preparing a portfolio submission.

At least two concepts must pass the separate reviewer's rubric. Mark the one you recommend and
say why in `concept.md`; the owner picks among the passing concepts, shown as cards (step 3 of
`ga next`). If the requested genre fails the veto, describe the
specific loop failure and offer the closest passing concept. From the matching genre teardown,
pick one playable reference with a comparable core decision and payoff. In published `concept.md`
and `brief.md`, record its genre, mechanism, teardown path and comparison segment. Keep the
playable source and version in private working notes. Carry the reference into [play-first acceptance](playtest-review.md).
Match the chosen genre card to
the [workflow ID](production.md#genre-card-routing), then pass the
concept and workflow to [production](production.md).

### Develop the Chosen Design

`design.md` holds, in this order:

**Experience targets.** The primary and secondary experience as moments a player would retell,
the dynamic behind each and the behaviour a recording would show, copied from the passing
concept with its rubric scores. Every later section serves these.

**Knowledge → mechanic table.** One row per skill rule:
`rule | the world object the player manipulates | the decision it creates | what the misconception does in play | the feedback that shows why`.
Name an object in the scene such as a cart, valve or courtier. In a card battler, give the
card a target in the world and stage its effect there. Name feedback the player can see or
hear in the world, such as a queue forming, a wall cracking or a customer leaving.

**Core loop** in one line: observe → decide → act → the world answers → read the result.
The loop should present consequential choices, whether they resolve per turn, per event or continuously.

**Opening.** What the player sees first, the one thing they can do, and how they learn it
by doing. They act on purpose within 30 seconds, with at most two controls introduced.
During the first minute, a new player should have met a meaningful decision, received a clear
response and seen what is at stake. Observe the normal opening before giving help.

**Beats.** Follow the rule dependencies. Give the player a safe first encounter, repeat under
pressure, stage a costly temptation and combine familiar rules. Introduce one new idea per
beat where possible and respect the two-concept ceiling.
Plan beats, difficulty, pacing and balance and write `design/levels.json` with `ga-level-design`.

**The hook (上头).** Aim for a game people want to replay. Teach the controls in the scene and let
the world's response reveal how the rules work (润物细无声). Design three nested loops and write each in
one line with its time scale:
- **Moment loop (seconds)**: act → instant, juicy answer in the world (ga-ux-flow feel tiers).
- **Run loop (minutes)**: a run, a day, a match or a level with rising stakes, a near miss that
  shows how close the player was, and a result screen staged as a ceremony.
- **Meta loop (hours)**: what persists and grows across runs (collection log, tech tree, city,
  roster, rank) and the next goal visible before the current one ends ("one more run").
Add variety the player can read (new situations, rare finds, rivals), choices that create
stories, and a reason to replay with a different strategy. The knowledge rides on all three:
it is what makes the moment land, the run succeed and the collection grow. The blind playtest
asks whether the player wanted another run; "no" is a P1.

**Rule granularity (the action grammar).** Express play as a small set of general verbs (often
move, speak/signal, interact, plus the genre's own: build, trade, aim…) acting on objects that
carry attributes, and let rules combine them, instead of one bespoke button per situation. Fine,
robust rules are what let strategies emerge, let agents find play humans did not script, and make
the same grammar the environment's action space for humans and agents alike. Systems depth comes
before visual polish: a beautiful world on thin rules is not immersive.
Give actions that share a verb the same explicit `type` in `legalActions()` and keep their
IDs stable per target. For example, two circuits can use `probe-input` and
`probe-output` with type `probe`.

**Win, lose, and recovery.** Losing must be possible through the misconceptions, legible
(the player can say why), and cheap enough to retry. Winning should take many decisions.

**Progress heuristic.** Define `progress(S)` in 0..1 as how close a careful player is to winning
(not just score). The search agent in `npx --no-install ga verify` uses it; a poor heuristic makes a winnable game
look unwinnable.

**Knowledge tags.** For each action, when it is `K:follow` and when `K:violate`. Tag the action
that acts out the misconception at the moment it would.

**Agent environment.** Name the capability, the longer-horizon task that exercises it and
the baseline to beat. Define the rules-based verifier, observations and legal actions, the
difficulty controls and the train/held-out split. Use the shared rules and test for leakage.
Follow [ga-environment](environment.md).

**Scope.** List what is in this build, what is a thin stand-in, what is later. Cut features,
never the gates.

**Visible response.** For each verb from activity first,
name the acting role, the target, the first visible response and the state it exposes. A rival
can change posture, a crew can move a load, or a system can show a physical state change. Plan
idle, action and recovery for the chosen cast. Select speech, gesture and instrument feedback
where each helps the player read the decision.

### Feel rules that apply to every genre

- Every action answers within a fraction of a second: motion, sound, a number that moves.
- The cause of every loss is visible on screen at the moment it happens.
- Show consequences in the world first, numbers second, words last.
- Randomness creates situations; it should not decide outcomes the player could not influence.
- Each beat leaves the player with one clear next goal on screen.


## Activity first

When the subject matters, look for an action whose outcome changes with what the player learns.

### Why the fishing example works

1. **Knowledge exists because someone uses it.** Facts about fish matter to an angler: which
   species, where, how deep, what season, what bait, how it fights.
2. **That person has a verb with their hands**: cast, wait, feel the bite, strike, reel.
3. **Every attempt has stakes and a reveal**: a bite or nothing, the fish breaking the surface,
   a trophy for the wall.
4. **Knowledge changes the odds, visibly**: the right depth and bait mean more bites; the
   novice's mistake (wrong bait, wrong season) is punished by an empty bucket, in the world,
   with no quiz.
5. **The activity is already a game genre** with a mature loop (fishing games), so existing games
   can help calibrate the delay between a bite and a strike.
6. **Collecting closes the loop**: the fish log fills up, rare species pull the player into new
   waters, and the player has learned the taxonomy without being taught it.

Try two casts in the same pool with different depths. Can a novice tell a passing shadow from a bite before the next cast? A silent empty bucket alone gives little guidance.

### Questions for a subject-driven game

1. **Who uses this knowledge?** List the practitioners, in life and in fiction (fish: angler,
   chef, aquarium keeper, marine biologist, a fishing village).
2. **Pick the one with the best verb**: physical, repeatable, with anticipation and a reveal.
3. **What is at stake for them per attempt, per day, per career?** That is the loop, the session
   and the progression.
4. **Which knowledge changes their outcome?** Each skill rule → a variable the practitioner
   controls or reads. Each misconception → the novice's mistake and its visible cost.
5. **Which existing genre is already this activity?** Take its mature loop, feel and staging
   (genre cards, Genre and mechanism comparison). Test whether that convention fits the intended audience.
6. **What do they collect, build or become?** Logs, collections, a growing city, an empire, a
   reputation: progression that is itself the knowledge map.
7. **Scale by scope**: a topic is one activity (a fishing game); a chapter adds places and
   seasons (a fishing career); a larger domain can use a genre where many activities meet (a
   coastal town builder where fishing, trade and weather all matter, or a 4X for history).

If step 1 finds nobody who uses the knowledge, ask what the knowledge *explains* and who lives
with the consequences (history: rulers, generals, merchants; geology: miners, builders).

### Knowledge shape → practitioner → genre

| Knowledge shape | Practitioner | Genres that are already this activity |
|---|---|---|
| Identifying and classifying (species, minerals, plants, stars, artefacts) | angler, hunter, collector, photographer, curator | fishing, wildlife photography, foraging, creature collector, museum or shop management |
| Quantitative natural laws (mechanics, energy, waves, orbits) | engineer, pilot, builder, athlete | bridge or vehicle builder, rocket building and flight sandbox, golf / billiards / artillery, racing with tuning |
| Circuits, signals, telecom | maker, radio operator, hacker | circuit-simulation sandbox, signal-routing puzzle, factory of logic, spy radio and codebreaking |
| Reactions and materials (chemistry) | cook, alchemist, plant operator | crafting, potion or dye shop, cooking, production-chain factory, mining and smelting |
| Living systems (body, ecology, genetics) | doctor, ranger, farmer, breeder | hospital or surgery sim, ecosystem sandbox, farming, animal breeding, survival |
| Places, climate, terrain, resources (geography) | mayor, explorer, navigator, trader | city builder, expedition and sailing, trade-route tycoon, survival in a biome |
| Causes of events, institutions, technology over time (history) | ruler, general, merchant, diplomat | historical 4X about competing states and their institutions, grand strategy, tactics battles, trade empire, court intrigue |
| Incentives, markets, policy (economics, politics) | banker, trader, mayor, minister | tycoon, bank or market sim, management, negotiation card game |
| A language (Chinese, English) | traveller, negotiator, bard, detective, spy | dialogue RPG where words are the combat and persuasion system, interrogation detective, word-as-spell action, translation and codebreaking |
| Literature, poetry, rhetoric | bard, storyteller, orator | narrative RPG, rhythm game on metre, debate duel, visual novel with consequential choices |
| Mathematics (geometry, probability, algebra) | architect, gambler, strategist | puzzle, tower defense on ranges and angles, deckbuilder and roguelike odds, builder |
| Algorithms, programming | programmer, engineer | automation and programming puzzles, factory logistics, robot programming |
| Astronomy | navigator, captain | space flight and trading sim, sailing by the stars |
| Music theory | musician, composer | rhythm, composition sandbox |
| Law and evidence | lawyer, detective | courtroom and deduction |

### Action genres (FPS, MOBA, action RPG)

The genre's core verb must be the practitioner's verb, and the knowledge must change how that
verb lands, not sit between rounds. Examples of honest fits: ballistics, materials and acoustics
in a tactical shooter; an element or reaction system as hero abilities in an arena (chemistry
decides counters); vocabulary and grammar as spell construction in an action RPG; anatomy as
weak points against creatures. If the knowledge would only appear as a quiz or a loading-screen
tip, the action genre is wrong for it: pick another from the table.

### Checks before you commit

- **Swap test**: replace the real knowledge with arbitrary rules. If the game plays the same,
  the knowledge is decoration.
- **Practitioner test**: would a real practitioner recognise their own good decisions in the
  winning strategy?
- **No-lesson test**: can the whole game be played without a single explanatory paragraph,
  with the knowledge learned from what the world does?
- **Collection test**: does progression (log, tech tree, city, roster) map the knowledge, so a
  completed game gives the player a satisfying range of decisions?


## Player activity and gameplay

### What would a player miss?

Try a small moment with the reward hidden. Does anyone lean in to line up the next shot, arrange a different shape or try out a theory? If the fun comes from planning, keep the information needed to plan. If it comes from collecting, hiding the collection removes the very thing under test.

A puppet theatre could be about matching a silhouette with your hands or deciding which witness sees a secret. For the first, moving a cutout toward the lamp changes its size and softness. Try forming two shapes with the same cutout. For the second, moving it behind a curtain changes who can later identify it. Play the next conversation with each witness. A different line immediately followed by identical testimony would break that promise. Converging branches can work when the expression itself was the point.

Choose the version that lets the player experience what drew them to the brief. Reuse a component for what it does under the fingers. A smooth orbit controller can serve inspection and ruin a game about carefully holding a fixed alignment. Try the essential gesture both ways before adopting it.

### Give space a purpose

Choose how the player uses the scene. Position, distance, reach, sightlines, routes, scale and object arrangement can change what is possible or interesting. A camera should support the action at its actual speed and scale. In a 3D game, try an action from more than one position and check what the player gains by moving, looking or manipulating objects in depth. In a 2D or abstract game, layout and adjacency may carry the same responsibility.

Use spatial interaction where it serves the intended activity. A game designed around instruments, text, turns or a board can be complete in that form. Judge the requested experience by what players actually do with its representation. [Visual and spatial design](camera-feel.md) covers viewpoint and composition.

### Make the first success lead somewhere

Let the opening show a reachable purpose and enough information to attempt it. The first meaningful result should make a next action legible. Observe how long a new player spends finding controls, waiting for a response and doing the activity. An attractive scene can still leave the first objective inaccessible.

Create curiosity through something the player can investigate or affect. A partly revealed route, a responsive object, a change in the scene or a surprising result can suggest an experiment. Keep enough cues for a plausible attempt, and let the consequence invite exploration or recovery. Choose the amount of explanation for the intended audience.

A first attempt can expose a rule with room to recover. Watch what the player expects and infers afterward. A visible cause lets a miss inform a different next attempt. Immediate failure before a cue is readable gives little evidence about skill. For relaxed play, expressive variety and discovery can supply direction without costly mistakes.

### Find a decision with a visible consequence

Trace an action beyond its animation. What persists, which options does it open or close, and what can the player use to predict that? For example, committing a scarce resource now may leave a later task without it. A useful alternative should have a situation in which choosing it makes sense. Extra buttons with equivalent consequences add control burden.

Try the print study. On Band, pick Triple and stamp the third block. With solid ink the width saves pulls. Repeat on Islands and the neighboring paper stains. Single can finish Islands cleanly. With masked ink a wide stamp is safe even there. If the intended pleasure is reading negative space, the mask removes a reason to pay attention. If the game is a gentle toy for experimenting with patterns, protection may be exactly right.

Check a situation you did not tune against. Border needs both widths under solid ink. Does a first-time player notice this from the marks on the sheet, or only after reading the solution? A calculated tradeoff can still be invisible in play.

### Let knowledge participate in the action

For a game about electrical circuits, connecting components can close a loop and light a lamp. The wire endpoints and component behavior determine the result. Showing a red X after a connection teaches less about the open circuit than showing the broken path. A deliberate prediction quiz can use that same simulation after the answer, revealing why the prediction succeeded or failed.

A simulation can be simplified. Choose the part of the subject that changes decisions and keep it internally consistent. The player should be able to use an observed result to make a different next attempt. Ask what they expect to happen before the next action, then compare that prediction with the scene. Accurate jargon and long explanations cannot repair a rule that produces the wrong consequence.

### Choose an implementation to adapt

Search for the behavior that would support the activity, such as continuous dragging, camera framing, movement or a readable contact cue. A source package may contain a useful small module even when its title describes a different game. Inspect the API, dependencies, source and license of a few candidates. Run one in isolation when that resolves uncertainty, then adapt only the parts that help. An implementation's presence in the game needs a runtime check. Its benefit needs player observation.

### Decide what to build first

Try the least understood part of the activity in a small playable scene. Observe a first attempt, a meaningful result, the next action and recovery from a plausible mistake. Add enough context to make the goal readable. Use [play review](playtest-research.md) to distinguish author-known success from what a new player can discover. If an uncertain rule or tradeoff matters, use [contrasting play](physics-tuning.md) to test it.

Keep the original request nearby. A fixed sequence or explicit answer choice can be intentional. Evaluate whether the requested activity works and communicates its lesson. For hands-on scenes, trace what remains changed after the animation and how that affects the next action.


## Decisions by genre

Start from the [domain index](game-design-genres.md) or use a nearby genre to examine the risk in a choice, the timing of a cue or an exception to a familiar strategy. The examples are alternatives. Choose the scale and controls to suit the brief.

[action rpg](game-design-genres.md) · [auto battler](game-design-genres.md) · [board and abstract](game-design-genres.md) · [branching story](game-design-genres.md) · [builder route](game-design-genres.md) · [card duel](game-design-genres.md) · [city builder](game-design-genres.md) · [fighting](game-design-genres.md) · [fishing](game-design-genres.md) · [four x](game-design-genres.md) · [fps](game-design-genres.md) · [investigation](game-design-genres.md) · [logic puzzle](game-design-genres.md) · [management sim](game-design-genres.md) · [moba](game-design-genres.md) · [party game](game-design-genres.md) · [platformer metroidvania](game-design-genres.md) · [point and click](game-design-genres.md) · [production chain](game-design-genres.md) · [racing](game-design-genres.md) · [roguelite run](game-design-genres.md) · [rts](game-design-genres.md) · [sports](game-design-genres.md) · [stealth](game-design-genres.md) · [story rpg](game-design-genres.md) · [survival crafting](game-design-genres.md) · [survival horror](game-design-genres.md) · [system sandbox](game-design-genres.md) · [third person action](game-design-genres.md) · [timing arcade](game-design-genres.md) · [tower defense](game-design-genres.md) · [turn strategy](game-design-genres.md)


## Hooks: the small clever idea every concept needs

A stock premise gives the player little reason to remember the game. Look for a decision
that surprises the player and gives someone watching a reason to react.

### Five principles
1. **Take an unusual angle on the domain.** In a market game, a queue marshal can have a more interesting decision than a shopper.
   Try a side role, an opposing role, a tool, an animal or the system itself.
2. **Mine friction points in place of life experience.** Most hits come from the developer's own
   life. A model has none, so list the domain's real friction first (below) and build hooks from it.
3. **One surprising rule you can say in a sentence.** In a lighthouse puzzle, the weather advances only when you turn the beam. In a warehouse puzzle,
   moving a label changes what the matching conveyor accepts.
4. **Fun to watch, not only to play (the most important one).** Someone watching over the player's
   shoulder or on a stream can follow what is happening, guess the right move and react out loud at
   the big moment. Make stakes, timer and outcome readable from across the room; stage one payoff
   moment worth clipping; end with something the player wants to share.
5. **Make the hook fair on repeat play.** Communicate the odds and difficulty honestly.
   A successful run must be attainable through play. Keep ads and paid skips out of retries.

### Method (concept stage, before the vetoes in `../workflow.md`)
1. **Friction list.** At least 3 items for each of the 8 kinds, each traceable to the domain ground
   truth: what insiders complain about most; unwritten rules and tricks; the domain's objects
   (forms, tools, tickets, labels, gauges); numbers insiders judge at a glance; funny mistakes and
   serious mistakes; who is against whom (two sides at least); where time pressure comes from;
   rules that surprise outsiders.
2. **Ban the obvious.** Write the five most obvious game concepts for this domain and ban them.
   A hook with the same viewpoint and the same verb as a banned one is void.
3. **At least 22 hooks: two per lens.**

| Lens | Question |
|---|---|
| A Life structure | Which step of the activity already is matching, unlocking, collecting or sorting? |
| B Viewpoint flip | Who is invisible here? Who is the villain, the tool, the animal, the object? |
| C Single-action prototype | Keep only one verb. What counter-intuitive rule could it get? |
| D Constraint | One action only, 60 seconds, look but never speak, a single room? |
| E Unmet needs | Which decisions feel awkward in existing games or real play? Which original mechanic addresses that friction? |
| F Mash-up | Draw an unrelated genre (rhythm, stealth, horror, dating, tower defence, puzzle, deduction, racing) and force it on. |
| G What if | The most forbidden "what if" in the domain: how can it be played safely? |
| H Friend night | 3–6 people on voice: what does only one person know? When does everyone scream together? |
| I Real interface | What interface do insiders really use (forms, search box, radio, recordings)? Make it the play. |
| J Restraint | Once a day? Five minutes a run? Only one chance? |
| K Failure as content | Can the moment it goes wrong be the best moment to watch? What does failure leave behind? |

4. **Four-line card per hook.** A hook that cannot fill a line is not ready.
   - Friend sentence: how a player would tell a friend (one short line).
   - Rule twist: the one rule that goes against common sense or the usual game.
   - First screenshot: what is on screen and what is obviously happening.
   - Best 10 seconds: the moment a streamer or player would clip.
5. **Score 0–2 on eight tests; 10 of 16 passes to the vetoes.**
   1. Retell: does the friend sentence make someone laugh, freeze or say "wait, what?"
   2. Twist: is there a rule against common sense or the usual fantasy?
   3. Screenshot: is the first screenshot unusual and readable at a glance?
   4. Shoulder: can a watcher follow it in 10 seconds and shout advice?
   5. Funny moments: can you list five "wouldn't it be funny if" moments?
   6. Insider nod: would a practitioner say "yes, that is exactly how it goes"? Does the tension come from the real rules?
   7. Shareable result: does a run end in something to show (score card, replay, verdict, catch photo)?
   8. Together (multiplayer) or failure worth watching (single player).
6. **Test the core action before writing the story.** At the first playable, after the owner has
   approved the style still, run a two-minute test of the core action.
   Try one verb plus one twist. Continue only if it makes someone laugh or tense up within two minutes.

Surviving hooks go on to the vetoes and the separate reviewer's rubric; the owner picks among
the passing concepts, shown as cards, before any build.

### Anti-patterns
1. A job as menus and numbers: the player clicks "take case / go to trial / settle" and watches stats.
2. The default protagonist: law = the lawyer wins the case; fishing = catch the big fish; retail = grow the shop.
3. Knowledge as a quiz, multiple choice or pop-up fact card.
4. A pile of systems instead of one sharp rule ("management + narrative + cards + roguelike").
5. Failure is only a score penalty: no picture, no joke, no story.
6. No room to misbehave: everything is proper and educational.
7. The domain is a skin: swapping law for magic would play the same.
8. Candidates that differ only in setting while viewpoint and verb stay the same.
9. Adjectives instead of a picture ("tense, cosy, deep"): no first screenshot can be written.
10. Copying virality instead of fun: stall-and-pay, ads to revive, infringing assets.


## Experience first: Mechanics, Dynamics, Aesthetics

A designer builds rules (mechanics). Rules in motion make patterns of play (dynamics). Those
patterns are what the player feels (aesthetics). The player meets them in the opposite order:
they feel the game first and discover the rules last. So design backwards: decide the experience,
then the dynamics that produce it, then the smallest set of rules that produce those dynamics.
A design that starts from the topic's procedure and adds buttons produces a stepper, not a game.

Run this twice: once on the concept before any template or build (the early loop), and once on
the playable slice (the late loop). Both use the rubric below.

### 1. Aesthetic targets

Pick one primary and at most one secondary experience. Write each as a moment a player would
describe, never as an adjective.

| Experience | What the player feels | Written as a moment |
|---|---|---|
| Challenge | stretched to the edge of skill, then succeeding | "I had four ticks left and saved the last car by giving up on the middle." |
| Discovery | the world has a rule they can figure out | "Oh, the big ones always end up at the back, so I should fix the front first." |
| Fantasy | being someone, somewhere | "I'm the night yard master and the express leaves at six." |
| Narrative | a story unfolds from what they did | "The cook I ignored on day one ran the rival kitchen on day five." |
| Expression | leaving their own mark | "My route looks nothing like my friend's and still wins." |
| Fellowship | sharing it with people | "We both screamed when the last crate slid in." |
| Sensation | the moment feels good in eyes, ears and hands | "The swap clacks, the lamp flips green, the whole train shudders forward." |
| Submission | a calm loop to sink into | "One more shift before bed." |

### 2. Dynamics that produce them

For each target, name the dynamic that creates it and the player behaviour you would see on a
recording. If no behaviour is visible, the dynamic is not there.

Useful dynamics: tension that rises and releases; risk against reward; a trade-off with no free
option (time, space, resources, information); triage under pressure; planning ahead because a
move now changes options later; reading an opponent or a system; information that is partly
hidden and can be bought; combinations that grow stronger than their parts; comebacks; a skill
curve the player can feel themselves climbing; failure that teaches something visible.

### 3. Mechanics

Only now write the rules: verbs, objects, resources, information, timing, win and loss. Each rule
must serve a named dynamic; a rule that serves none is cut. The domain knowledge goes here as the
law of the world (what can move, what it costs, what happens next), not as the procedure the
player recites.

### 4. The player's view (UX)

For each dynamic, check the player can perceive it: the goal and stakes readable from across the
room, the first move obvious at its object, every action answered in the world within a fraction
of a second, the cause of a loss visible when it happens, at most two new ideas in the first
minute, and the next goal on screen after each beat.

### 5. The look carries the experience

Aesthetics includes what the screen looks like. Write: the place (a location and era, never a
blank panel), who is in it and how they react, the first screenshot, and the payoff shot (the
best ten seconds). These four become the subjects of the art bible and the style still in
[art direction](art-direction.md). Tokens on a plain background with counters
across the top is a template look, not an art direction.

### Plays-itself red flags

Any one of these sends the design back:

- Each turn has one obviously right move, and a careful player never hesitates.
- The screen marks the next move (a "click here next" marker, a highlighted pair, a hint that is
  always on). Hints are earned or cost something, and the player can turn them off.
  A skippable first-move prompt and showing an action's consequence in the same turn are
  expected by the `ux` and `onboarding` checks and are not this red flag; the red flag is telling
  the player which action is right.
- The player executes the domain's procedure step by step (sorting algorithm, recipe, form) and
  the game checks each step. Put the procedure's *laws* in the world and let the player face a
  problem the procedure does not solve for them.
- Progress is a counter going up; nothing in the world changes.
- The topic could be swapped for another with the same buttons and the play would feel the same.

### Rubric (score 0, 1 or 2)

| # | Dimension | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | Experience target | adjectives ("fun, educational") | a named type, no moment | a concrete moment a player would retell |
| 2 | Dynamics chain | none named | named, no visible behaviour | each target has a dynamic and a behaviour you could film |
| 3 | Real decisions | one right move per turn, or the screen shows it | some turns have options, most are obvious | most turns have two or more options a careful player weighs, and the move that looks best now is sometimes wrong later |
| 4 | Knowledge in the rules | knowledge is text, quiz or the procedure itself | knowledge shapes a few outcomes | removing the domain law would break the best strategy |
| 5 | Feedback and first minute | consequences are numbers or words | some world response, unclear first move | first move obvious at its object, consequences in the world first, loss cause visible |
| 6 | Place, cast and screenshot | tokens on a panel | a backdrop with no one in it | a specific place with characters who react, first screenshot and payoff shot described |
| 7 | Fun to watch | a watcher has nothing to follow | followable, no peak | a watcher can shout advice, and there is a clip-worthy moment |
| 8 | Replay | same run every time | variety in content only | a reason to try a different strategy next run |

**Pass:** at least 13 of 16, no zero, and dimension 3 scores 2.

### The early loop (concept, before any template)

1. Write the experience targets, dynamics and mechanics for at least three concepts.
2. **Calibrate the scorer.** Write the obvious design for the topic in three lines (for example,
   "click adjacent pairs to bubble-sort a row; a hint shows the next pair"). Score it. It must fail,
   with dimension 3 at 0. If it passes, the scoring is too generous: rescore everything more
   strictly before going on.
3. **Score with fresh eyes.** Use a separate reviewer (another session, a fresh agent or a person)
   given only the design text and this file. The reviewer's job is to find the lowest defensible
   score per dimension and quote the line that justifies it. The reviewer must be separate: the
   author's own pass does not count, and `ga next` refuses a reviewer named "self".
4. Revise the weakest dimension and rescore, up to three rounds. A concept that still fails is
   dropped, not padded. At least two concepts must pass. Record the final scores and the quoted
   evidence in `design/concept.md` and `design/concept-scores.json`.
5. Show the owner two or three passing concepts as cards (who you play, the decision, the first
   screen, the best ten seconds) with the one you recommend marked. The owner picks one before
   any template is chosen.

### The late loop (playable slice)

Score the same rubric again against the build, not the document: play it, and read the opening,
mid-play and result shots and a recorded run. For each dimension quote what is on screen. Every
dimension that drops from the concept score is a defect with a fix and a retest. A slice that
scores below the pass line is not ready for the owner's play session.

Before the owner's session, ask a fresh player to use the
[blind playtest protocol](blind-playtest.md) on the frozen build.
Keep the Opening, Middle and Ending judgments independent. Use the
[shared play capture](playtest-review.md#shared-play-capture)
to record what they can act on, what they predict before the fork and which visible
consequences explain each result. A high rubric total does not settle an unobserved
first action, an unclear consequence or a missing retry opportunity.

### Worked example: bubble sort

**Stepper (fails: 1, 0, 0, 0, 1, 0, 0, 0).** A row of numbered bubbles; click a pair, it swaps if
the left one is larger; a marker shows the next pair; counters count comparisons. The player
follows the marker. Nothing to decide, nothing to watch, and the knowledge is the procedure.

**Experience first (one possible answer).** Target: Challenge, written as "four ticks left, I gave
up the middle to save the front". Fantasy secondary: the night yard master on a single track.
Dynamics: triage under a departure clock; planning ahead, because each swap changes which cars
can leave next. Mechanics: cars sit on one track and can only trade places with a neighbour (the
law bubble sort lives by); each swap costs one tick; every few ticks the front car leaves, and it
must be in order with the cars already gone; the largest car drifts back one place per pass, so
the player learns where to spend swaps. Look: a yard at night under sodium lamps, a dispatcher
who shouts the clock, cars that clank and shudder; the payoff shot is the last car coupling as the
signal turns green. The player never recites the algorithm; they discover why adjacent swaps,
passes and inversions decide whether the express leaves full.


## Prototype the part that could make the game distinctive

Read the brief for the experience someone would miss if it disappeared. Try the closest existing build and observe the decisions it already supports. For a new game, use one genre breakdown to find a promising interaction. Preserve the player's requested controls and format.

### Work backward from a moment

For a game about [fishing](game-design-genres.md), decide what the player is learning to read.

* A water-reading game could let the player watch the current bend a trail of bubbles, cast upstream of a feeding fish and mend the line to keep the lure drifting naturally. Compare this with aiming directly at the fish. Reverse the flow. If the same cast always works, inspect how the lure actually moves before adding tackle.
* A game about landing a powerful fish could start with the hook already set. Hold to reel. The rod bends and the fish comes closer. A tail flick signals a surge. Release to yield line and avoid a break. Try holding throughout, releasing throughout and yielding only during the surge. If holding always wins, increase the load during the surge. If a timely release still snaps the line, measure the time between flick and break and check when release takes effect.

Choose the one that best fits the brief. Combining both immediately makes it hard to tell whether the cast or the retrieve lost the fish. In a turn-based planning game, let the player place the lure, preview the drift and watch the path resolve. Preserve the reasoning about water even when timing is optional.

Try 潭影 · Pool Shadows. Click downstream to miss, then aim at the upstream ripple. Space or the cast button bypasses aiming so you can isolate the fight. Hold through the first burst, retry without reeling, then release on the tail flick and resume when the splash clears. The last fish shortens the interval before its second burst. Check whether you follow the fish or the previous rhythm.

### Change the relationship

For a stealth game where hiding always wins, let sound open a path. A thrown stone draws a sentry away but wakes a sleeping dog. Place the dog near one passage and leave another out of earshot. Play both routes with and without the throw. If the same throw solves both, check hearing range and arrival times. If neither works, give the sentry longer to investigate before offering more stones.

In an expressive game, try to make two recognizable results with the same tools. A pottery wheel could preserve finger pressure as a ridge for the next revolution. Try making a thin lip and a thick rim. If both snap into the same silhouette, reduce automatic smoothing before adding a scoring system.

### Decide what to keep

Play through the first consequence and a recovery. Watch the scene once without the debug overlay. Where does the player look before acting? What changes under their hands? What happens if they try the opposite? Keep the rule that gives them a reason to adjust. If only the score changes, check whether the brief actually promises a score puzzle. For a physical activity, put the missing response back into the world before expanding progression.


## Short tactical games · verify the decision before the production pass

Start in game/index.html with the actual part. Use the first browser receipt to choose the next change. If a solver seems necessary before the first click, choose a smaller decision with clearer consequences.

1. Budget the requested clicks across the entire game. Keep the whole path short enough to play twice. Use the smallest board that can answer two different tactical questions. Carry an earlier decision into the second situation. Show what can be lost. Let the player decide how to prevent it.
2. Build a deterministic playable slice first. On each click resolve the rule immediately and animate its result. Keep the actual part input and readback in this path. Use stable clickable targets even when the underlying art moves. For continuous motion offer a visible landing or trajectory forecast. Preserve the cost of commitment.
3. Run play_game on the first real input now. Run compare_routes on two reachable starts before writing auxiliary scripts. If a small game needs a separate simulator just to find a win, simplify the rules and return to browser play. Use viewport points throughout, including navigation. A conditional button can disappear in the muted or losing replay. Avoid idle waits and confirmation steps.
4. On every click publish a small gameState with numeric level, outcome (playing until final won or lost), and payoff with higher-is-better numbers. Settlement at the ending contains only real numeric rewards. Use a separate field for solutionKey. Keep all three signals readable through transitions.
5. Test a complete win in play_game. Inspect review.checks and fix the first failing cause. Replay a loss and a different plan. When the first player reports, improve the specific decision or feedback they encountered. Recheck the winning route on the revised build, replay the old attempt and request the fresh player. Keep the retested version intact.

After a failure distinguish retry skill from busywork. Count how many already solved actions the player repeats before they can test a different idea. Let them retry from the last consequential fork when the prefix is deterministic. Preserve costs and committed resources. If they must replay the prefix, give them a new reason to vary it. Check all three separately: a label identifying an interactive object, a clue describing a risk, and a line that recites the order of moves. Move the last kind behind a requested hint. A player who hits a host history cap did not choose to quit.

For depth, carry one scarce resource or irreversible choice from the opening to the finale. Name the tempting immediate payoff and the later option it costs. Demonstrate a case where preserving it matters and another where spending it pays. Keep the higher-is-better settlement identical in meaning across these routes. For a repeated action, remove one occurrence and run the remaining plan. If rewards are unchanged, collapse the chore. If the play report includes `retryEvidence`, check whether retries force the player to repeat solved steps. Test that a retry restores the stakes and the decision together.


## Heron Tide play notes

Open the game beside its rules. E means East (D), W means West (A). Each row starts fresh. Try early selects the prototype, unwinnable on Spring and Neap. Try tuned restores the revised rule. The target stays at 18.

| Tide and route | Early | Tuned | What to inspect |
| --- | ---: | ---: | --- |
| Spring EWWEEWWW | 10 | 21 | Cast three changes from theft to +4. Cast four still punishes staying. |
| Spring EWEWEWEW | 17 | 17 | Automatic switching misses the streak. |
| Neap EWWEEWWW | 11 | 18 | East on four draws a dive on five. |
| Neap EWWEWEEW | 13 | 21 | Switch on five and watch the threat follow the rich catch. |

Only the shoal threshold for attracting a dive changes from one to three. With two banks and eight inputs there are 256 routes per chart. On Spring and Neap, Early peaks at 17 and 16 respectively. Tuned peaks at 21 on both, with 46 Spring and 41 Neap routes reaching the target. These are route counts, not player success rates.

### Does the forecast matter?

On the first two charts, taking a strictly smaller catch never improves the best reachable finish. Try Next tide twice from Spring. Flood changes only cast seven from 1/2 to 3/3. After EWWEEW you have 15. West pays four but summons a dive over the final three. Switch East on eight and finish at 20. Instead take East for three on seven and West for three on eight to finish at 21. This is a reason to look ahead even with a safe lead. Flood has one winning route in Early and 43 in Tuned.

The source checkout regression runs with `node --test harness/cli/test/design-tide.test.mjs` after installing project dependencies and Chromium. It enumerates all three charts and plays selected routes through the browser at 390 × 740. The comparison establishes attainable streaks and a reason to adjust tactics. Independent player comprehension and willingness to replay remain open.


## Template campaign structures

Each JSON file describes one reusable play sequence. The level IDs `l01` onward are also the proposed phase IDs. An act's `focus` is a production instruction. Levels name the player action and acceptance condition, the main new element and its relevant slot IDs. Keep terms and concrete domain values inside `examples`.

A slot defines a rule shape, the names and JSON types of the inputs a fill supplies, and its progression through play. A fill supplies all parameters under the same names, a claim with its applicable conditions, and a glossary of distinctive terms. Each example supplies a complete, independent fill for every slot. Parameter strings describing an operator or test are authoring data for selecting a bounded evaluator. Array order, units, nested fields and allowed operators need a template-specific content contract when the runtime is built.

| Shape | Relationship in play | Existing code that informed it |
| --- | --- | --- |
| `additive-combination` | Combine independently contributed amounts, possibly signed or vector-valued. | `card-duel/rules/calibration.mjs` adds two readings in one join mode. |
| `bottleneck` | The least available capacity limits all-or-nothing flow or caps actual service. | `production-chain/rules/domain.js` dispatches the minimum of stock, demand and capacity. |
| `classification` | Select a class, eligibility or effect from feature values or a keyed mapping. | `breeding-sim/rules/domain.js` maps latent states to visible traits. |
| `conservation` | Start from a reserve and account for every inflow and outflow or retained excess. | `production-chain/rules/domain.js` updates stock through make and send. |
| `delayed-cause` | Store a cause and evaluate its effect at a scheduled time or after a lag. | `policy-turns/rules/domain.js` advances delayed effects from command history. |
| `evidence-update` | Change a candidate set or belief using provenance, likelihood or a discriminating observation. | `breeding-sim/rules/domain.js` narrows parental candidates using observed outcomes. |
| `ordering-constraint` | Precedence, sorted rank or composition order determines legal or scoring outcomes. | `room-management/rules/domain.js` advances only the next requested operation. |
| `periodic-alignment` | Match phases within a cycle, accounting for offsets and elapsed time. | `timing-arcade/rules/domain.js` wraps time and constructs directional cue offsets. |
| `ratio-trade-off` | One input scales the effect or cost of another through a ratio, rate, product or nonlinear response. | `racing/rules/model.mjs` models a square-root speed limit from radius and grip. |
| `spatial-constraint` | A relationship between positions, edges, directions or regions determines legality or quality. | `grid-tactics/rules/geometry.mjs` supplies line-of-sight and intersection checks. |
| `threshold` | A comparison against a boundary changes an outcome. The comparator defines endpoint membership. | `courtroom-reaction/rules/domain.js` uses inclusive absolute tolerance. |
| `transformation` | Map an input state or representation to an output using an explicit operation. | `logic-puzzle/game/data/solver.mjs` applies lane transforms. |

Paths in the final column are relative to `modes/guided/templates/`. Choose the shape that captures the main decision, then use parameters to specify its variant. A threshold can depend on a scaled quantity. An arrival can depend on both a delay and phase alignment.

| Stage | Required opportunity |
| --- | --- |
| Meet | Reach the first clear interaction where applying the slot changes a consequence. |
| Practise | Repeat the decision after a relevant condition changes. |
| Combine | Make a choice where at least two already familiar slot constraints matter together. |
| Transfer | Apply the relationship in a different configuration or with a changed boundary, without repeating the original solution. |

Run `node integrations/skills/ga-game-design/structures/validate.mjs` from the repository root. It checks the live registry, schema, references, stage order, planned pacing and complete typed example bindings. It searches the skeleton's keys and values for the declared example topics and glossary terms after case, punctuation and Unicode normalization. For the action, card and city pilots it also compares each example's claim with the matching template knowledge statement. Review new fills for accurate claims, applicable conditions, consistent units and meaningful outcomes.

For a reusable campaign, build two reviewed topics from the same pinned structure. Run
`ga verify <dir> --only difficulty,groundTruth,coverage` on each build. Then run
`node harness/cli/lib/structure-witness.mjs <first-fill-dir> <second-fill-dir>` to check
both replays, a changed decision at a matched transfer slot, and qualified human pacing on
each build. Replays supply causal evidence while timing is pending. Built-game evidence and pacing format


## Compare a built campaign with its structure

Pin the structure template ID, version and digest with the build under test. For a template release, build two different fills of the same structure and verify both against that digest. List the required campaign phase IDs in `design/levels.json.beats[].id`, preserve their order, and compare them with ordered `phase()` transitions in uninterrupted successful replays. Verify that the last successful phase is the declared climax. Fail missing, unknown, skipped or reordered required phases. A checkpoint within a level can be recorded as a replay event while `phase()` continues to return the required ID.

Use `design/levels.json.beats[].rules` to map the slot IDs to `design/knowledge.json` and fill in the existing `kind`, `intendedDifficulty`, `newConcepts` and `goal` fields. Keep first introductions in eligible beat kinds. The current suite reads `beats` and aggregates random and noisy mortality by emitted phase, or samples informed turn-pressure replays at the declared checkpoints. Its minimum Spearman correlation depends on the number of usable points. Keep those thresholds, the opening survival check and the rule order checks. Structure tension is a planned dramatic curve and does not change the mortality or turn-pressure gate.

### Evidence from replays

| Measurement | Per-level method |
| --- | --- |
| Informed completion time | Record entry and objective completion on the authoritative gameplay clock. For live action use simulation ticks at the declared clock rate. For turn-based games use recorded active human pacing or a frozen human-calibrated action-time model on the informed trace. Count ordinary decision and interaction time, forced in-level animation and active rest activities. Exclude pause, menu dwell and harness execution time. Capture failures, skips and timeouts with entry denominators and censoring. Report median and spread for completed runs alongside completion rate. Compute the whole-game median from complete runs, since summing level medians can distort the answer. |
| New element appears | Arm an element witness for the first declared phase. Require a reached state presenting the new constraint, a legal player action under it and a rule-derived transition proving it was exercised. Mechanic witnesses record a new action's effect. Knowledge-rule witnesses record a boundary or relevant rule input and result. Combination witnesses record the coupled preconditions and joint effect. Pressure witnesses record the tightened limit actually binding a plausible alternative. Compare earlier traces and content for the same semantic element. A label, idle animation or emitted tag by itself supplies no witness. |
| Knowledge changes the outcome | At every promised rule and stage, classify a local success from the actual acceptance condition, such as a delivery made within limits, an in-range prediction, or a level clear. For recoverable teaching and rest levels measure the first scored attempt and eventual recovery separately. Measure paired informed and rule-ablated success and the paired difference, including confidence intervals and the two discordant counts. Record any campaign outcome differences and resource margins as supporting evidence. |
| Progression and pacing are observable | At meet, reach the first protected decision. At practise, change one relevant condition. At combine, show a case where varying either slot changes which joint action is valid. At transfer, vary the context and verify that a memorized earlier move fails on a held-out configuration. At each rest, exercise the specified low-cost or reversible action. Witness the midgame change and the climax through their state transitions, and review each ceremony in a normal-play recording. |

Replay through ordinary reset, legal actions and stepping. Record playable digest, campaign and policy versions, task family, seed, action sequence, phase, elapsed play time, local outcomes and witness inputs. Use the same scenario, seed, seat, opponent, budget and starting state for the policies. If normal full runs undersample a later phase, predeclare independent legal entry prefixes, replay them from reset and fork at the first reachable decision. Report conditional evidence alongside whole-game evidence and audit the snapshots or state hashes after replay. Missing decision opportunities fail the causal replay. Missing human clock evidence leaves the campaign pacing verdict pending.

A rule-ablated policy should have the same controls, execution competence, other rule models and planning budget as the informed policy. Remove the targeted inference from the policy or replace it with a specified plausible misconception. Leave the world's rule unchanged during this paired comparison. Audit leakage through search, progress heuristics and feedback gained before the fork. Separately run a same-seed, same-action rule counterfactual with one configured parameter or predicate changed. Require the expected state and acceptance difference at a real decision boundary. For example, replay a card value exactly at a comparator boundary and switch its inclusivity, or replay a scheduled action before and after increasing its declared delay. Ordinary transition results are the witness. Use alternate valid solutions and held-out configurations to test for memorized solutions.

### Human pacing and the two-fill verdict

Keep the local record at `qa/structure-pacing.json` for each build. Use version 2 with the
current `buildDigest` and `planDigest` from `details.structure`. Record the protocol's
`calibration.reference`, `calibration.frozenAt` and `calibration.minimumQualifiedCompletions`.
The reference identifies the protocol and its calibration results for the reviewer. Freeze
the qualification criteria, timing protocol and minimum sample before starting any attempt.

For each run record a unique `id`, an anonymous `player` ID, `cohort` (`first-play` or
`qualified`), `status` (`won`, `lost`, `draw` or `unfinished`), `entry: "ordinary"`
and `startedAt` as an ISO 8601 timestamp. Record `wallSeconds` from ordinary entry to
result or stop, and record disjoint `pauseSeconds` and `menuSeconds` within that span.
Active time includes thinking, interaction and forced in-level waits. Include all starts
in the distribution, including losses, draws, retries and incomplete attempts. Take the
first qualifying win from each anonymous player for the median and completed range.
Older elapsed-only version 1 records still display their recorded counts and timing as uncalibrated.
Model estimates stay in `routes[].estimatedSeconds`.

A `paced` result requires a current calibrated sample and a median of 900–1,200 active
seconds inclusive. The combined campaign requires both fills to be paced, both causal
replays to pass, and a common seed/phase/slot whose transfer branches produce different live
effects across topics. Each branch already tries the earlier successful action and shows why
it fails at transfer. Changing names or renderers alone gives no changed transfer effect.
Review the two ordinary suite runs, the timing protocol and the actual play evidence before
accepting a template.

### Calibration on both sides

1. Nominate existing playable games in several loop families. Review completed informed traces, a qualified player sample, meaningful first attempts and normal losses on a pinned healthy build before accepting it as a positive control. Use their current authored level budgets to calibrate the timing method and phase normalization. Short existing games can establish timing and witness error rates before any of the proposed campaigns ships. The first campaigns that are actually designed for 15–20 minutes supply the whole-game comparators for that duration.
2. Use controlled variants or fixtures from each healthy build and predeclare the failure they should expose. On the fast side, remove the relevant interaction, allow an early clear or let the new element be skipped. On the slow side, add a mandatory wait or increase the work until a qualified completion overruns the authored time. For outcome evidence, add an optional label-only rule, a rule-independent winning path and a mislabeled/reversed decision. Add a genuine strong-effect case as a positive control and a fake strong-effect case where the ablation also disables an unrelated action. This tests both equivalent outcomes and a spurious large difference.
3. Fit separate lower and upper bands on measured-to-target time by stage, using the healthy spread and the fast and slow controls. Choose cutoffs on the development controls by reporting false rejection of healthy builds and false acceptance of fast and slow builds separately. For outcome evidence, choose a minimum real paired effect and valid witness rate by stage and loop family where supported. Exercise the unrelated-action control against any abnormally large effect. Freeze cutoffs and minimum denominators before testing held-out builds, scenario families and seeds. Publish the held-out confusion counts by failure side, paired intervals bootstrapped by seed or scenario, and coverage including failed and censored runs. Overlap or inadequate support leaves the gate uncalibrated.
4. Keep the authored 8–12 required levels and 15–20-minute whole-session target as fixed bounds for the structure contract. Once timing and evidence cutoffs are supported by the held-out controls, fail on out-of-band time or absent causal witnesses and report each affected level, seed, rule and stage. Until then, report proposed metrics with raw counts and uncertainty inside difficulty diagnostics. An inconclusive diagnostic cannot certify structure compliance.
