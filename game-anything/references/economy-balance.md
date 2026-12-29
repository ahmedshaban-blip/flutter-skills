# Economy and balance

## When does a purchase change the next move?

Follow the scarce unit through actual transitions. Reconcile closing stock = opening stock + gains − spending − overflow. If a full tank receives fuel before a mandatory burn, reversing those operations changes the effective price. Log both moments. Check one below cost, exact cost, cap and cap plus one.

For a tool costing 14 that saves two units per job, break-even is seven jobs before financing, maintenance or risk. With six jobs left, ask who would still buy it. A safety margin during a storm could justify it. Compare immediate spending, saving and recovering from one failed job under the same opportunities. Inspect when choices become unaffordable or permanently obvious. A rising balance alone can conceal a locked route.

If the rich always snowball, compare a recurring expense with diminishing marginal output. Check how each affects the poorest viable start. Keep a recovery action reachable when scarcity is meant to create tension rather than end the run.

An upgrade never pays off or one strategy runs away

### Further reading

[Compare interruption and waiting under scarce capacity](assets.md#scarce-capacity)

balance and economy

Economy and balance


## Economy and balance

Start with a choice from the playable loop. Name what the player gives up today, when the payoff arrives,
and the world condition that would make the other option better. Use this skill at greybox and again when
content adds a source, a sink, or a new way to win. The economy role
hands tuning data and paired traces to systems design and environment engineering.

### 1. Make a ledger from actual transitions

Keep the ledger with the game's design and put shipped constants in the shared rules or their compiled
data. For each scarce resource, name the unit, the turn or clock interval, the initial amount, every
source and sink, and the timing and cap on each. A transfer should debit one owner and credit the other
by the same amount unless the rules specify a fee or loss.

| Beat | Resource and unit | Start | In | Out | Cap loss | End | Choice limited |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Cold morning | Clay, kg | 12 | 8 | 9 | 1 | 10 | Fill a large mould now or reserve clay for repairs |

For each logged turn, reconcile `end = start + in − out − cap loss`. Record minimum, median and maximum
balances at early, middle and late checkpoints. Count how often an option is unaffordable, how often
the player reaches the cap, and whether the player can recover after one plausible mistake. Check zero,
exact purchase cost, one below it and one above the cap. For interacting resources, trace the production
and sale cycle until it closes. A free cycle with a net surplus deserves an explicit rule and a playtest.

Separate domain constants and rule boundaries from authored knobs such as starting stock, demand mix and
opportunity frequency. Look up a deciding rule with [domain sourcing](domain.md) before
changing any transition that uses it.

### 2. Find where a choice disappears

Compare options on the same reachable state. For a delayed payoff, show the turn it arrives and the
chance the run will reach that turn. For a random payoff, log its downside and the count of runs it
decides. For counter-based balance, write a small strategy × situation table and play one reachable
case in which each intended strategy has an advantage. Name the cue that lets a player spot each case.

| Symptom from a replay | Probe | First knob to inspect |
| --- | --- | --- |
| One move is taken in every market | Run a policy that picks it whenever legal | The scenario mix or an omitted opportunity cost |
| A lead determines the match halfway through | Replay one forgone investment from the same early state | Time between reinvestment and payoff |
| The player cannot recover from one mistake | Use the same route with one ordinary early error | A recovery opportunity that still costs time or resources |
| An upgrade is always skipped | Compare its payback turn with the remaining playable horizon | Earliest availability, cost or payoff timing |

### 3. Run a paired tuning pass

1. Save a before build and pick one authored knob. Write a prediction with a measurable result and a
   possible downside. Try the change on 12–20 fixed train seeds first, including failed runs.
2. Use random, informed and one restricted policy relevant to the problem. For a stockpiling exploit,
   always buy storage when legal. For a suspected dead option, remove it from the informed policy's
   choices and inspect the cases where the unrestricted policy used it. Keep seed, tier, scenario and
   policy conditions paired. Keep the public observations and legal moves contract.
3. Open traces at the first divergence. Log outcome, resource trajectories, turns to payoff, choice
   frequency and when a loss became effectively irreversible. Try 64 or more fresh held-out seeds for
   the selected revision if practical. Report the paired difference with seed count and uncertainty,
   and preserve losses with their causes. Keep held-out evaluation out of tuning. Use rotated seats for
   competitive play and look at opening bias as well as overall win rates.
4. Watch a player face the choice once. Ask why they chose it after the outcome. A sound numerical
   trade-off still fails its purpose when the trade-off is invisible at the point of decision.

### Checks

```sh
ga playtest "$game" --only outcome,difficulty,dominance --json
ga arena "$game" --split heldout --n 64 --policies informed,random
ga window "$game" --n 64
```

Set `game` to the package directory. Repeat the arena run for the relevant declared tiers and scenarios.
The playtest suites probe outcomes, difficulty and repeated-action dominance. The arena reports policy
outcomes and the window reports tested tiers against the harness band. Read [the level balance reference](level-design.md)
for design diagnostics and use current CLI results for gate verdicts. Keep the ledger, paired traces and
player observation alongside the tuning delta. Sample counts here are starting points for investigation.


## Balance and economy

Balance is what a systems designer owns: the numbers and flows that decide whether the
interesting choices really are choices. **Account for how the long-run returns depend on
the domain rules and quantify the cost of shortcuts.**

### 1. Internal economy: sources, sinks, converters

Do this for every game with a resource:

1. List every resource the player can see (money, cash, confidence, time, health, actions per
   turn, cards).
2. For each one, list its sources, sinks and converters, with the rate per turn or day at the
   start, middle and end of the game.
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
a single random outcome as one draw from a visible range.

### A purchase with no possible return

A supplier charges 18 tokens for a faster workstation. It saves one turn per delivery. A saved turn can earn at most 4 tokens, and only when another order is waiting. With four orders left the upper bound is 16, so a score-only purchase is dominated. With six orders the upper bound is 24. Now check the queue, storage and closing time before assuming a benefit.

Compare skipping, buying early and buying just before congestion on the same arrivals. Record idle time, lost orders and leftover stock alongside money. If the upgrade never helps, lower its price only after checking whether the bottleneck is actually storage. If it always helps, make the competing use of cash visible before purchase. A player may still prefer a quieter station over maximum profit.


## Price progression in actions

Plot what one action buys at the first encounter, first upgrade and final encounter. For 12, 18 and 24 HP, damage of 4, 6 and 8 gives three hits at every stage. Delay the middle upgrade and the same enemy takes five hits. Try one missed reward. If five hits exceed the safe attack windows, offer a recovery fight or move the upgrade earlier. If improvement should feel powerful, revisit a 12 HP enemy after the upgrade so the player can feel the two-hit kill.

Test a threshold on both sides. Raising damage from 6 to 7 against 18 HP still takes three hits. A jump to 9 saves a turn. Compare the saved turns over remaining fights against the turns spent earning the upgrade. Include overkill, downtime and the defensive option those resources could buy.

For short runs enumerate legal routes. In Heron Tide, Spring EWWEEWWW reaches 4, 6, 7, 10 after pairs of casts in Early and 4, 10, 15, 21 in Tuned. The gap opens on the first repeat. Lowering the target to ten would leave the streak broken. Change the trigger instead, then test mindless alternation and camping. Both EWEWEWEW and WWWWWWWW still miss 18 by one in Tuned.

For large spaces sample several openings with the same strategies and report the range. A best-known route is a lower bound on attainable score. A failed search alone cannot prove impossibility.

Use the [route comparison](game-design.md) to reproduce these values. For your own game, read the active difficulty settings, upgrade order and live damage or reward calculation. Compare observed values with the brief's targets. Label an invented target as a hypothesis. If a table predicts three hits but play takes four, trace armor, rounding and temporary effects before editing the table.
