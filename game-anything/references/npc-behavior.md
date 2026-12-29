# NPC behaviour

## Make intent observable

Track sensed information, memory lifetime, goal and current commitment separately. When a guard loses sight, remember a location for a bounded interval. Change the hidden player's path while preserving the guard's observations and random state. A different next turn may reveal accidental omniscience.

For two workers heading to one station, distinguish intent from a claim. Show the glance or gesture that precedes a commitment. Resolve simultaneous claims once. Release on cancellation, timeout or loss of access. A short commitment window can prevent oscillation when scores are nearly tied.

Block the route after intent is visible. Watch for a legible change of plan and check the abandoned resource can be claimed again. If surprise is intended, preserve a cue the player can recognize on a later encounter.

The enemy seems to cheat or forces a single response

### Further reading

characters

Perception, hysteresis and blocked plans

NPCs and opponents


## NPCs and opponents

Choose a character who can change one playable decision. In a workshop scheduling game, a rival calls
for a free press, walks over and commits to a job. The player sees the call and can take a different
press, race for this one under the same booking rules, or help finish the job faster. Give the character
an observable purpose, a commitment and a recovery when blocked. Use [narrative](narrative.md)
for voice and scene writing and [environment](environment.md) for arena policies.

### 1. Prototype the decision with one character

Record what this character can sense, remember, attempt and announce. Competitors with the same role
use the same information boundary and legal moves as the player. Write intentional asymmetries in the
design and give the player a cue. A patroller may know their own route. A rival choosing from a face-up
queue can use that queue and its own order. Keep the next unrevealed order outside its input. Give memory
an expiry in turns or ticks. Record its last known location when a target leaves sight.

| State | Entry condition | Visible cue | Exit and fallback |
| --- | --- | --- | --- |
| Looking | Free to work | Looks from empty bench to queue | Candidate station found → Calling |
| Calling | Station reachable and job still useful | Raises ticket toward chosen station | After one turn → Commit if available, otherwise Looking |
| Committed | Claim accepted by shared rules | Walks to station with ticket visible | Arrival → Work, two blocked turns → release and replan |
| Working | At station with an active claim | Operates the press | Shared rules settle work → Looking |

Start with 3–5 states and a single interruption. Give each state an exit, including lost target, empty
route and invalidated action. Use an ordered priority list when one intent always wins. Use a scored
choice when several valid actions trade off. Log component scores and use a stable ID on ties. Start
with a minimum commitment of two decisions for nonurgent goals if scores flicker on successive ticks.
Make changes of mind visible. For crowded paths, test one choke point with two characters arriving on
the same tick. Define yielding, who holds a reservation and when it expires.

Route along the level's legal connections using the same clearance and one-way conditions as movement.
Breadth-first search works for equal-cost steps. Use a cost-aware search when terrain or crowding
changes travel cost. Invalidate a route on a closed edge, a moved destination or a blocking timeout.
Keep the current intent through a brief detour and release it if the destination stays unreachable.
Include a closed route that is still geometrically close to the goal in the regression.

### 2. Put the behavior in the right clock

Store intent that can affect play, memory, commitments and timers in shared state. On a turn or due
tick, derive the character's input, choose from valid candidates, and resolve the move in shared rules.
When actors decide together, read the same pre-step state and apply a deterministic resolution rule.
Use stable actor ordering for any iteration that affects outcomes. Any intentional randomness uses the
rules RNG with a recorded draw order. Keep pose, glance interpolation, audio and captions downstream
of rule events so they also agree after replay. Clear queued view effects on reset or restore.

Tune a ladder with reaction cadence, imperfect but plausible memory, planning depth or a different
strategy mix. For a 30 Hz prototype, try 12, 9 and 6 ticks of visible preparation (400, 300 and 200 ms)
against the same approach. Check whether a human can still read the hardest cue. These values are
starting points. Respect the domain and give every consequential move a readable counter or an
opportunity to plan around it.

### Verify the character fork

If the game claims that a character can change later play, add `life.decisions` to `ga.json`.
Use `seed` and optional `setup` action IDs to reach the fork. List two `forks`, each with `approach`
and `resolve` action arrays. From the same state, both first moves must be legal. Both approaches
must reach the same later scene with a promise about the same subject. The last action in each
`resolve` array is its handoff. It must be legal at the end of its own approach and unavailable
at the end of the other. Include moves through a block and timed re-choice in at least one `resolve`.

For a relevant hidden fact, give `privateFact` a `path` array in the shared snapshot and an
`alternate` scalar of the same type. Verification changes only that fact and compares the opening
and each first response for changes to public intent, legal actions or rule events. Pick a fact
that should still be hidden at those moments. Exercise other reveal points in the scene review.

Store `lifeDecisions` in shared state with `intent` (`{ actor, key }` or `null`), `events`, and
`outcomeKey` at the ending. Keep events in order through save and restore. `at` uses the shared
state's `turn` after accepting the action.

| Event `type` | Required fields | When to record it |
|---|---|---|
| `promise` | `actor`, `subject`, `at`, `due` | The character commits to a specific prop, job or obligation by a future turn. |
| `block` | `actor`, `subject`, `at`, `action`, `key`, `due` | That promise hits its deadline or a previously legal action becomes unavailable. `key` explains the block and `due` schedules the next choice. |
| `rechoice` | `actor`, `subject`, `at`, `action` | The game accepts a different action on the block's scheduled turn. |

On the visible localized text, mark intent with `data-ga-decision-intent="<key>"` and
`data-ga-actor="<actor>"`, the block reason with `data-ga-decision-block="<key>"`, and the
result recap with `data-ga-decision-outcome="<key>"`. Keep the strings under those flat keys in the
locale tables. Both routes must settle in shared rules and show different recap keys and text.
Verification uses the shipped entry and default locale and replays after restoring the handoff
and blocked states. Stage and review the cues at normal speed in every shipped locale.
For incidental cast, omit `life.decisions` and use the scene or cast witness that fits the game.

### Checks

```sh
ga validate "$game" --only env,determinism
ga validate "$game" --only life
ga arena "$game" --split heldout --n 64 --policies informed,random
```

Set `game` to the package directory. `life` samples scene motion or visible reactions and exchanges.
It also replays the character fork when the game declares one. The arena measures the playable rivalry only when its
scenario and policies actually exercise that rivalry. Use the declared rival scenario if needed.

- Save three traces for ordinary action, contradicted intent and a blocked path. For each, record tick,
  visible inputs, previous and next intent, chosen action and outcome.
- Vary hidden facts while preserving the NPC's inputs and RNG state. Its next choice should stay the
  same. Also use the environment's `counterfactual` to check what player and agent seats can infer
  through observations and legal masks. These checks address different observers.
- Save just before a commitment, replay after restore and compare the following move and state.
- In normal-speed play, ask a new observer what the character will do next. Keep a clip of the cue,
  result and recovery for the visual reviewer.


## Characters

### How many and what for

Use three to five named characters as a starting point for a representative slice. Each must have a **function in play**;
a character who neither changes a decision nor shows a consequence is cut. Typical functions:

| Function | What they do in play | Bank-run illustration |
|---|---|---|
| **Stake** | the face of what can be lost; reacts to the player's results | the old depositor who comes every morning |
| **Shortcut taker** | takes a tempting shortcut and shows what it buys and costs | the eager loan officer: "Idle coins earn nothing. Lend them!" |
| **Experienced practitioner** | uses a reliable strategy the player can see at work | the retired banker keeps cash on hand and pays the first rush |
| **Pressure** | brings the clock or the test | the newspaper boy whose headlines rise with the crowd |
| **Mirror** (optional) | a rival who follows the other path and shows its end | the bank across the river that closed its doors |

Give the character a reason that makes the shortcut tempting. Show the situation where it
works and the later cost under pressure.

### Want, need, flaw

Screenwriting distinguishes what a character consciously pursues from what they actually need
(McKee, *Story*). For each character write:

- **Want**: the concrete goal they say out loud ("open more branches").
- **Need**: what would actually serve them; for the main cast this is usually the knowledge rule
  ("keep enough in the vault").
- **Flaw**: the belief or habit that blocks the need; for the shortcut taker this
  *is* the misconception.
- **Change or not**: whether play can change them (a character who updates after watching the
  player succeed is a strong reward and a recap of the rule).
- **Voice**: one habit a player can hear in both locales. Write a greeting and a reaction
  to success and failure. Read them with the names covered. If the lines could swap speakers,
  change the words or rhythm.

### Silhouette, palette and pose

Characters are read before they are heard. For a roster of nine roles, use body proportions, held tools, headwear, footwear and
clothing folds to make each figure identifiable in silhouette. Run the check during concept work
and again with code-drawn characters (with `ga-art-direction`).

- Render every character as a flat black shape at play size; each must be identifiable.
- Differentiate by **proportion** first (tall/narrow, short/wide, stooped), then **head and
  hat**, then **the prop of their function** (ledger, cane, newspaper bundle), colour last.
- The voice of the misconception and the voice of the rule should not look like hero and
  villain; give them equal warmth.
- A recoloured body template for different roles is the art bible's "never" for a reason.

### Names

- **Fit the setting**: names come from the place and period of the fiction (a Chinese river
  town: 老周, 陈掌柜, 阿梅; a 1920s English mill town: Mrs Hale, Tom Archer). Check a name
  list for the period rather than inventing near-misses.
- **Fit the role, gently**: one readable cue (a title, a nickname tied to the prop: 账房先生,
  "Ledger Li"), never a pun that tells the player the answer ("Mr Overlend").
- **Distinct at a glance**: different first characters/letters and lengths; no two names that
  differ by one stroke or letter.
- **Short**: one to three Chinese characters, or one to two English words, for barks.
- **Not real**: search the name with the setting; avoid living public figures and real
  institutions (`accuracy-and-culture.md`).

### Barks: characters in one line

Barks are short lines people say when something happens near them. Match the visible event and
the person who cares about it, with the most specific fit first. Keep the event and speaker in
the cue table and the words behind a locale key. The cast kit gives
dry, warm and brisk versions of success, failure, waiting and danger for each setting.

Keep one bark on screen, with a cooldown before the same person can repeat it. If nobody has
something timely to say, let the prop or gesture carry the moment. A character can suggest a
shortcut before the action. After it costs them, give them a look at the affected object and
room to admit the mistake in their own words.

- Robert McKee, *Story: Substance, Structure, Style and the Principles of Screenwriting*
  (1997), on the protagonist's conscious and unconscious desire (book; chapter 7 "The Substance
  of Story" from memory, chapter number unverified).
- A 2007 character-rendering paper documents silhouette testing at concept time
  (DOI 10.1145/1281500.1281666, §4.1).
- Elan Ruskin, "AI-driven Dynamic Dialog through Fuzzy Pattern Matching", GDC 2012
  (gdcvault.com/play/1015528): most specific rule wins, fallbacks, interruptions.
- Names and dialogue lines above are illustrative, written for this skill.


## Give the opponent a commitment

Build one opponent whose intention a player can learn. Decide what it senses, when it commits, how to interrupt it and what opportunity follows a miss.

### A charging rival

| State | What the player can read | Exit and memory |
| --- | --- | --- |
| Observe | Head turns toward visible movement | When the path is clear, store a target point |
| Wind up | Feet brace and a lane appears | Freeze the lane when it appears. A stun clears it |
| Charge | Body follows the lane | Stop on the first wall or target, apply contact once |
| Recover | Guard drops | Release the attack slot and reacquire after recovery |

Start with the player's actual escape time. If it takes 90 pixels to clear the lane at 300 px/s, movement alone costs 0.30 s. A 0.25 s warning cannot work from rest without another escape. Add time for recognition and acceleration, then test at the narrowest legal approach. Move just before and just after the cue. If the telegraph follows the second move, inspect target updates during windup.

Run straight into a wall, stun at commitment and lure two rivals into the same corridor. A blocked charge should leave an opening. A cancelled attack must release its slot. If simultaneous attacks cover every legal escape, stagger commitments before reducing damage.

### When a state machine is too predictable

Vary the decision before commitment. A guard can investigate noise or protect a door. Score both from perceived events, then require a meaningful advantage to abandon the current plan. Replay two nearly equal noises and check for turning in place. Move the hidden player while preserving the noises. A guard that follows the unseen route is reading information it should lack. Keep its last heard location until it searches or the memory expires.


## Perception, hysteresis and blocked plans

A rival can be both predictable and responsive if it reacts to information that the player can see it receive. Freeze two histories before the rival loses sight of the player. Move the hidden player in opposite directions. With identical memories and randomness, the rival should make the same initial search decision unless another sense provides evidence.

```js
function pursuit(memory, sight, now) {
  if (sight) return {goal:'follow', last:[...sight], seen:now};
  if (memory.last && now - memory.seen < 2.5)
    return {...memory, goal:'search'};
  return {goal:'patrol'};
}
```

The caller supplies simulation seconds and a position only when visible. Copy coordinates. Keeping a reference to a moving position leaks future motion. A searching actor might look toward a doorway before moving, giving the player time to exploit uncertainty.

For competing tasks, let a worker keep a valid current task until another exceeds its utility by a margin. Immediately release impossible tasks. Simulate two equal claims on one station, close the preferred route, then reopen it. Check that both workers eventually act, the claim clears exactly once, and a waiting worker has a readable reason to wait.
