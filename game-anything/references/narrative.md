# Narrative

## Let the world remember a choice

A consequence can be immediate, deferred or witnessed by someone else. Mark what the player can infer beforehand, what the character knows and what remains after the scene. A closed repair shop is ambiguous. Its usual tools now working on the damaged ferry connect yesterday’s promise to today’s loss of service.

For a dialogue fork, play both replies and compare who knows what, what becomes possible and which detail the player can recognize later. Converging paths can preserve tone or relationships. Two differently worded buttons promising opposite outcomes need more than a shared acknowledgement.

Test skipping, revisiting and failing. Keep the essential clue available after a skipped line. Let a loss reveal a cause and leave room for a different attempt. Read a returning character without their name tag to test voice.

### Further reading

chinese ui copy · dialogue production · environmental storytelling · failure and endings · worldbuilding · writing for games

Narrative


## Narrative

Inputs: `brief.md`, `requirements.json`, `design/knowledge.json`, `design/concept.md`,
`design/design.md`. Output: `design/narrative.md` (format in
`references/narrative-md-template.md`), then localized player-facing copy in `game/i18n/`.
Outline the world and voice after the concept pick. Write the lines for the live first move at style review. Expand dialogue, captions and causal endings during the first playable, once the rules and action event map exist.

Start with what the player does in the world. Give people something they want from that activity
and put the domain's rules between them and the result. Let the bowl, rope or lamp show what their
choices cost. Use a line when it gives a person a voice or helps the player act on what they see.
[Activity first](game-design.md)

For a template slice, start with the cast and dialogue kit. It has named
casts, mood-based reactions and playable exchanges for Corner Bakery, Trail Rescue and Light the
Park. Read the lines over the action in each shipped locale before writing more.

### 1. Build the world from the rules

For every rule in `knowledge.json`, write one **world law** row (method and worked example in
`references/worldbuilding.md`):

`rule | world law (in-fiction wording) | who enforces or embodies it | how it is seen | what ignoring it costs, in the world`

- The law is *true inside the fiction exactly as far as the rule's `boundary` allows*. A
  `simplified` rule gets a world where the simplification holds. Document fictionalised or
  contested claims in the design and credits as appropriate. Characters can disagree through
  what they do and what it costs them.
- Every skill rule must be visible before it is tested (a queue, a crack, a ledger), and its
  violation must have a consequence the world shows, not a narrator explains.
- Prefer a lightly fictional setting at an "allegorical distance" from the real one (a town
  bank, not a named real bank) when real institutions, nations or living people would carry
  political or legal weight (`references/accuracy-and-culture.md`).

### 2. Premise, role, stakes

One sentence each, in `narrative.md`:
- **Premise**: *In [place, time], [pressure] threatens [what matters]; the rules of [domain]
  decide whether it survives.*
- **Role**: who the player is, with **authority over the variables the rules govern** (the
  banker sets the reserve; the clerk who only watches is the wrong role).
- **Stakes**: personal (a face the player knows) + systemic (the town, the river) + a clock.
  Stakes are shown in the first screen, not explained.

### 3. Cast

Start with three to five named characters. Give each a **want** they could say aloud, a **need**
(what would actually help), a **flaw** or habit in the way, a job in play and a verbal tic.
A tic can be a rhythm or a way of addressing people. Try a waiting line and a failure line with
the names covered. The reader should still hear who is speaking. Give one person a motive that
expresses the main misconception. Show what the shortcut buys them and what it costs.
A short bark can express their intent when the scene needs it. Silhouette, palette and name must read the role at a glance
(TF2's classes were validated in pure silhouette). Rules and examples:
`references/characters.md`.

#### Characters in play

Write what each person is trying to get done, which world object they use, what makes them
leave their usual route, and how they react when another character gets in the way or helps.
Record where they look, which pose answers the event, and what they will say if a short line
adds intent, urgency or personality. Use the character's current knowledge and commitments
when writing the line. Stage a small exchange between NPCs and a player exchange where the
player can act on what they hear. Show the reply in that character's movement or later
choice so the conversation has a place in play.

Keep a scene's facts, what each person knows, and what the player has encountered explicit
in the writer's notes. A line can reveal a character's mistake through its immediate cost
in the scene. Put the outcome in the rules and the performance in the view. Keep exchanges
skippable, and use the life kit for anchored portrait
bubbles, quick barks and a spoken turn from the addressee.

#### Dialogue production

Start with what each speaker wants the other person to do. Put the conflict on a prop,
deadline or action the player can see. Give the character who voices the misconception
a credible reason to risk it, then let the world show the result. Give each response the
speaker's own rhythm. Let a look, gesture or withheld reply carry the subtext. If the
player can choose a response, give it a real cost, commitment or next move.

For a short exchange, start with a request and a reply, let an existing world action resolve it,
then write one reaction for each materially different outcome. Return to normal play after the
reaction. Keep a promise, changed relationship or prop assignment only when a later scene uses it.
Keep the key, speaker and addressee stable across locales. Save Ink for dialogue whose choices
need their own actions or recurring story state. Use the same compiled script in the browser and
headless rules when Ink drives those choices. Render through a world-anchored bubble
with an expression and subtitle per line. Cast the speaking roles in each supported
locale and audition one exchange in the scene before producing the whole script.
Dialogue production covers the scene pass, format,
rules integration, casting sheet and verification.

### 4. Environmental storytelling

The world records what the player did. For each knowledge consequence, design a before/after
state of the environment (shelves empty, queue reaches the door, cracked levee) drawn from the
game state, plus small "what happened here" vignettes that let players see a rule at work before they act under pressure. Method (Carson's cause-and-effect vignettes, Jenkins' four kinds, Smith & Worch):
`references/environmental-storytelling.md`.

### 5. Ludonarrative consonance

The design essay named the failure mode "ludonarrative dissonance" (2007): the rules reward one
thing while the story asks for another. Aim for **consonance**: what the mechanics reward is
what the story honours, and what the misconception does in play is what the story grieves.
Check every `K:violate`-tagged action: does any text, reward or animation praise it? Does any
`K:follow` action get mocked or punished by the narration? Either is a defect. Test table in
`references/worldbuilding.md#consonance-audit`.

### 6. Words on screen

Write less than you think. Players scan (Nielsen: 79 % of web users scanned rather than read
word by word); adults read English silently at about 238 words per minute (Brysbaert 2019) and
Chinese at about 260 words per minute, i.e. roughly 390 characters, per Brysbaert's 1.5
characters-per-word conversion. Budgets (derivations in `references/writing-for-games.md`):

| Text | Chinese | English | Rule |
|---|---|---|---|
| Bark / toast / ticker | ≤ 16 characters, 1 line | ≤ 40 characters, 1 line | readable in under 2 s |
| Consequence line ("why that happened") | ≤ 40 characters | ≤ 25 words | world cause + rule + lever |
| Beat intro card | ≤ 60 characters | ≤ 40 words | about 10 s; dismissed by the player |
| Text before the first action | ≤ 40 characters | ≤ 25 words | the player acts within 30 s |
| Button / verb label | 2–6 characters | 1–3 words, verb first | names the action, not the outcome |
| Auto-dismissing text | shown ≥ max(1.5 s, n ÷ 6 characters per second) | ≥ max(1.5 s, words ÷ 3.3 words per second) | or player-paced (preferred) |

Barks are short contextual lines. Choose the most specific rule that matches the current game state. Give each voice a reaction to success, a setback, waiting and
danger. The first two follow the outcome, waiting fits a lull, and danger names something the
player can already see. Use one speaker at a time. Give a specific reaction room to land before
the same person speaks again. Let silence carry the next instance if it has nothing to add.
Write UI copy in the player's role voice for the world and in
plain, consistent words for controls. A collection can preserve caught fish, found evidence or
working designs through the objects the player earned. Keep glossary and lesson popups out of play.
Use matching stable keys in `game/i18n/zh-CN.json` and `game/i18n/en.json` for every displayed or
spoken line, caption, goal, status and accessible name. Review each locale as voiced dialogue and
laid-out UI, including the transitions, results and retry. Declare the locale block in `ga.json`. Chinese style (full-width punctuation, half-width digits, spacing
with Latin text, no stacked `！！`, `……` and `——` take two character widths and never break):
`references/chinese-ui-copy.md`.

#### Name the activity in the player's words

The main title says what the player does and what they do it with. “Guide a Cargo Boat Through
a Canal” / “开闸送货船” sets up the job. The subtitle can set the mood in a few words. Use the
same names on the title, the goal, the objects and the controls. Prefer a physical verb and its
object for a control (“Raise the gate” / “升起水闸”). Use an observable result for the goal
(“Get the cargo boat past the gate” / “让货船通过水闸”).

Use at most three invented or specialist terms per game. To introduce one, show the object
doing its job and name it in a short line beside it. Let the player use it before asking them
to remember its name. Declare those terms in `ga.json.copy.terms` as an array per locale. The
rendered introduction lives on a `[data-ga-world-object][data-ga-introduces="<localized term>"]`
element and includes the name in visible text. Check the title, controls, goals, warnings and
result lines with people who have never heard the project's vocabulary.

Add top-level `title` and `subtitle` strings to each locale table. Display both on the opening
scene with `data-ga-copy="title"` and `data-ga-copy="subtitle"`. Run
`npx --no-install ga validate <dir> --only copy` to check each shipped locale for length, reading difficulty, known or
declared jargon and early uses before their introduction. The automated vocabulary is finite.
Read each localized opening aloud and check actual comprehension in the
[first-look test](ux-flow.md#first-look-test).

#### Say what is happening in the HUD banner

Write **who or what + what is happening or just changed**, with a world object or person the
player recognizes. “The park lamp lights up.” / “园路上的灯亮了。” ties the banner to something
visible. When a result needs a reason, put it next to the affected thing. “Wire failed at a red
joint.” / “红接点没通过测试。” Use the state that produced the event. For example, when an order
advances the queue, use the finished customer's name from before the action. Keep the banner
short enough to read at a glance and give safety-critical cues their own clear wording.

### 7. Readable failure and recovery

Show the event and its cause at the affected object as it happens. If a short line helps the
player choose a next action, name the lever they controlled in the world's terms. Stage the
two or three decisive moments on the result screen from actual state. Give the player a short
path back to a meaningful decision. See `references/failure-and-endings.md`.

### 8. Endings that reflect actual choices

Endings are **computed from tracked state** (rule-following counts, key decisions, who was
helped), never from a single last choice. Write an ending matrix plus per-variable epilogue
lines so the epilogue lists what *this* player did. A win reached by luck while repeatedly
acting out the misconception must not read as wisdom. Same reference file.

### 9. Accuracy and cultural care

Every factual sentence in the game traces to a `knowledge.json` source or is marked fiction.
Record simplifications and corrections in the design and make source notes accessible in the credits. Check names, symbols,
maps, religion, history and ethnicity against Kate Edwards' culturalization risk areas; no
stereotyped villains; dialect and humour reviewed by a native reader of the target language.
`references/accuracy-and-culture.md`.

### 10. Review

Use the [Narrative Designer & Writer pass](#narrative-designer--writer-pass)
over a playable scene in each shipped locale. Run `references/checklist.md` and the
automatable text checks: `node integrations/skills/ga-narrative/probe/text-audit.mjs games/<id>` measures
T1 per-block budget, T2 text per screen, T3 auto-dismiss timing against the reading budget and
T4 Chinese punctuation lint in a headless browser. On the bank-run prototype (since archived) it reported T1 FAIL (end
recap blocks of 79 and 67 Han characters), T2 WARN (533 on the end screen), T3 and T4 PASS.
The short version of the review, all must be yes:

1. Each world law is a knowledge rule; the ablation test applies to the story too.
2. The player's role controls the rule variables; stakes are visible in the first screen.
3. A character embodies the tempting shortcut and the world shows its cost.
4. No text praises a `K:violate` action; no text mocks a `K:follow` one.
5. Every screen is within its reading budget; nothing important auto-dismisses faster than
   the budget; all narrative can be replayed.
6. Every loss shows its world cause and lever within one second of happening.
7. The ending names what this player actually did.
8. Every factual claim is sourced, and the copy has been reviewed in each shipped locale.

### Anti-patterns

Lore dumps before play; a narrator explaining the rule the mechanics should show; a quiz in
costume; "Wrong!" or a buzzer on failure; ending chosen by the last click; villains who are the
misconception's straw man; real banks, parties or ethnic groups as villains; names that
don't fit the setting; every character speaking in the same voice; text baked into images;
English punctuation in Chinese copy; tickers that vanish before they can be read
(the archived bank-run prototype had a 49-character `say()` line on a ticker that starts fading after 5 s;
6 characters per second needs about 8 s).

### Sources

Full list with what each supports at the end of each reference. Key: the design essay,
"Ludonarrative Dissonance in Bioshock", Click Nothing, 2007-10-07; the environmental storytelling essay, "Environmental
Storytelling", 2000-03-01; the spatial narrative essay, "Game Design as Narrative
Architecture" (in *First Person*, the academic publisher 2004); Harvey Smith & Matthias Worch, "What Happened
Here? Environmental Storytelling", GDC 2010; Mitchell, Francke & Eng, character silhouette study, 2007; Elan Ruskin, "AI-driven Dynamic Dialog through Fuzzy Pattern Matching",
GDC 2012; Marc Brysbaert, "How many words do we read per
minute?", *the language research journal* 109, 2019; Jakob Nielsen, "How Users Read on the
Web", 1997; timed-caption style guidance (English USA, Simplified Chinese); game-platform
Accessibility Guideline 104; game accessibility guidance; web standards documentation web accessibility standard version 2.2.1; GB/T
15834-2011 §5 (via web standards documentation translation); sparanoid, Chinese Copywriting Guidelines; Kate Edwards,
"Culturalization: the cited article on culturalization", *TRANS*, 2011;
Robert McKee, *Story* (1997); Jesper Juul, *the study of failure in games* (the academic publisher 2013).


## Cast and dialogue kit

| Template | Line set | Cast around the player's work |
| --- | --- | --- |
| Room management | Corner Bakery | Nell the baker, Mia with the first ticket, Ben in a hurry |
| Card roguelite | Trail Rescue | Mara scouting ahead, Kit with the rope, Sol with the lantern |
| Builder sandbox | Light the Park | Jo at the wire reel, Bea by the lamp, Len minding the spares |

Start with the person whose work the player does, the person who feels the result, and someone
with a good reason to take a shortcut. Give each a prop, something they want today and a way of
speaking you can hear with the nameplate covered. When re-theming, pick the people and props
again. A bike workshop needs characters who care about its jobs and can see its mistakes.
The three packs here are written for the default settings shown above.

### Put the lines into the game

1. Merge `kit.locales[lang]` into the theme's `locales[lang]` for `en` and `zh-CN`. The
   template materializer merges that object with shared
   copy to make `game/i18n/<lang>.json`. Check for key collisions before merging. Keep `cast`,
   `barks`, `hud` and `exchange` in a view-side cue table. Names are locale keys too. Resolve
   them through the active locale each time the scene redraws.
2. In `game/shell.js`, use the kernel's `step` notification to read the finished transition.
   The templates publish the final event as `S.notice` and as the single entry in `S.events`.
   Use `kit.hud[S.notice]` when present, with `kit.hud.opening` for the reset state. Feed the
   selected flat key to the existing `t(key, values)` at draw time. Keep current notice text as
   the fallback. Leave the first-action confirmation, accessible controls and terminal summary
   in place. Snapshot any needed pre-step facts on reset/restore and refresh the snapshot after
   every step, including timer-driven `wait`. See the parameter notes below.
3. In `game/scene.js`, resolve each `speaker` and `to` via `kit.cast[id].actor`. A turn's `line`
   is a flat locale key. Anchor the portrait bubble to the speaker's projected head and have
   the other person look or react. Keep one bubble open and the world controls active. Allow
   the player to skip a turn and resolve the current line key again on a language switch.
   Use these line sets as view data. The existing world action takes the turn and applies the
   cost. The subtitle controls neither take turns nor add policy observations.

The life kit accepts turns with `key`, `speaker` and `to`.
Pass `line` as `key` and the two projected actor IDs as `speaker` and `to`. Queue the opening
pair together so the speech witness sees the exchange. Give player-paced controls localized
labels such as `life.skip` (“Skip dialogue” / “跳过对话”) and `dialogue.next`
(“Next line” / “下一句”). If barks disappear on a timer, apply the
[reading budget](#6-words-on-screen) to the active locale.

The room template already projects `crew`, `guest-0`, `guest-1` and `guest-2`. Keep the
existing guest-name list for order lookup, including June in slot 2. Use the cast keys for
portraits and Nell's nameplate. Point the reciprocal opening at `guest-1` and `crew`, with
their actual addressee IDs on the two bubbles. The card and builder templates need visible cast
for their declared actor IDs. Start with Kit at the existing crew position and place Mara and
Sol on the same trail. Put Jo, Bea and Len beside their props outside the piece controls. Use
the visible cast and speech contract
when wiring their projection. Speak only while the character is visible and the line fits.

### Pick the bark for the moment

| Mood | Success | Failure | Waiting | Danger |
| --- | --- | --- | --- | --- |
| Dry | Brief acknowledgment or the next job | Checks the object or incident | Keeps a hand on the work | Names one thing to check now |
| Warm | Notices who benefits | Offers practical help | Checks in with someone | Keeps someone close or warns them |
| Brisk | Gets people moving | Owns the bad call | Tries to hurry an exchange | Gets the warning out in one breath |

`kit.barks[mood]` gives the speaker and four line keys. Choose by what the speaker can see
and what matters to them. A specific exchange reply takes the speech slot ahead of a stock
bark. Urgent feedback can interrupt waiting chatter. On consecutive repeats, let the world
reaction stand on its own or use another eligible speaker; keep a short cooldown in the view.
Keep critical warnings visible independently of speech. Waiting is a lull before a decision
or between rounds. A `wait` action can spend time, take a hit or start a new job, so use the
event it actually produced.

| Setting | When the barks fit |
| --- | --- |
| Bakery | Success on `ticketDone`, matched to the guest who was served. Nell's success line fits when another ticket is up. Use the missed guest's failure after `roundLate`, or Nell's ticket check after `wrongStation`. Wait while the active ticket stays put. Danger fits when the clock is low and that guest is still in line. |
| Trail | Success as the crew clears a hazard (`fightWon`). Failure on `fightLost` or a costly `hit`. Mara admits going too soon only when that is what the scene showed. Wait on the route or reward screen. Use danger when the next displayed hazard warrants the line, with body and prop cues to match. |
| Park | Success when the lamp lights (`networkLive`). Failure on `notConnected`, `tooWeak`, `overBudget` or `crewMovedOn` while the lamp stays dark. Wait while the player weighs pieces. Match danger to a reachable red joint, a dark bend, or visible low remaining budget, depending on the speaker. |

### Play the short exchanges

Play the two opening lines in order, with the second person answering a request beside its
prop. Run one world action and use at most one `exchange.replies[S.notice]` line when the
scene matches the opening below. The branches meet when the player is back at the same kind
of decision with the actual order, trail or route state intact. Keep hurrying, waiting and
reciprocal speech out of the action mask. If a later game makes a spoken promise matter,
carry that commitment with the action that made it and check it at the next scene.

| Setting and cue | Practiced move | Tempting move and recovery |
| --- | --- | --- |
| Bakery. At `turn === 0`, Ben sees the hot oven and wants to start there. Nell points to the bowl. | `station-0` emits `workDone`. Show the dough and let Nell reply. The oven is next. | `station-1` emits `wrongStation`. The ticket stays and the clock drops. Let Ben concede when he sees the bowl. The mixer is still available. |
| Trail. At `turn === 0`, Mara wants to cross before dark. Kit holds out the rope against the opening gust. | `card-0` emits `countered`. Show the line take the strain before Mara speaks. The crew faces the next hazard. | `card-1` emits `hit`. Show the stumble before Mara agrees to follow Kit. The next card still answers the current hazard. |
| Park. After the opening `place-1-0`, Len offers a piece of regular wire at the red middle joint. Jo points to the mark. | `place-1-1` emits `placed`. Show the heavy wire at the joint before Len answers. Keep building toward Test. | `place-1-0` emits `weakPlaced`. Mark the weak joint before Len offers to fetch heavy wire. The player can undo and try again or test the route. |

For the bakery and trail replies, use only those first moves. For the park reply, match the
second move and the middle row. Other placements can emit the same notices where these lines
would make no sense. The park models a marked stretch at its own tolerance. Let the actual
test light the lamp or keep it dark. A marked joint alone does not determine the whole result.

#### HUD banner

Say what is happening with a familiar person or object and a present action or visible result.
“The park lamp lights up.” / “园路上的灯亮了。” can accompany the glow. “The wire stops before
the lamp.” / “电线还没接到灯上。” points to the gap on an early test. Keep the active goal and
warning legible when the banner changes. Never narrate a possible result as an observed one.

Pass `{name}` from `locale.names` using the current guest at the bakery opening and the
**pre-step** guest for `workDone` and `ticketDone`. A completed order advances `S.guest`, and a
round rollover can reset it to zero. The park's `overBudget` line uses the cost of the finished
attempt from `S.lastGrade.cost` and that job's `S.budget`. A final transition can overwrite an
earlier notice within the same turn. Use the published result for the banner and show terminal
outcome copy from the actual game status.

After wiring the kit, try these exchanges at `?seed=1&lang=en` and `?seed=1&lang=zh-CN`,
then follow the [writer's review](#narrative-designer--writer-pass).


## Accuracy and cultural care

### Accuracy: every sentence is either sourced or declared fiction

1. **Trace**: each factual statement in the game (a character's explanation, a headline, the end
   note) maps to a rule id in `design/knowledge.json` and its `source`. Keep the mapping in
   `narrative.md` (the "Claims" table).
2. **Boundary carried into fiction**: the rule's `boundary` decides how the text may speak:
   `exact` may be stated as true in general; `simplified` is stated as true *here* ("in this
   town…"); `fictionalised` only as part of the fiction; `contested` only through characters
   who disagree, never through the narrator.
3. **End note** ("In this game … / In reality …"): one line per simplified or fictionalised
   rule, with the source. Reachable from the end screen and the menu; optional to read.
4. **No invented statistics**, dates, quotes or institutions presented as real. A fictional
   central bank has a fictional name.
5. **Jurisdiction and date** for law and finance (as `ga-domain` requires) also bound
   the fiction: a story set in a place where the rule does not apply is a defect.
6. **Characters may be wrong** (the voice of the misconception) but the game must show them
   wrong through consequences, and the end note must not leave the misconception standing.
7. **Independent check**: the `ga-review` session's `accuracy` audit reads the strings, not only
   the rules.

### Cultural care

Kate Edwards distinguishes localisation (translation late in development) from
**culturalization**: reviewing a game's content choices for global and local reception from the
concept stage onward. Her risk areas, with examples from shipped games, are religious and sacred
content, historical sensitivity, ethnic and intercultural stereotyping, and geopolitical claims
over maps, borders and territory. She notes backlash often comes from non-players (parents,
officials, clergy) who meet the content without its game context, and that a documented
rationale for keeping sensitive content is more persuasive than appeals to free expression
(Edwards 2011).

Checklist for each game:

| Area | Ask | Default |
|---|---|---|
| Religion and the sacred | Any sacred text, symbol, music or place used as decoration or in a joke? | Do not use. |
| History | Does a real atrocity, war or disaster appear? Is a side made a villain? | Fictionalise the event or treat it with sources and care; no villainised real groups. |
| Ethnicity and stereotype | Do traits, accents, clothes or names map villainy, greed or stupidity onto a group? Does the voice of the misconception belong to a marked group? | Spread roles across the cast; misconceptions are human, not ethnic. |
| Maps and borders | Any real map, border, flag or disputed name? | Avoid real maps; invented geography. If unavoidable, follow the target market's official usage and document it. |
| Living people and real organisations | Any real person, company, bank, party, brand? | Invent them. |
| Gestures, colours, numbers | Do colour codes (red = loss in the West, red = gain in Chinese stock tickers) or numbers (4, 13) carry unintended meaning for the audience? | Pick per audience; pair colour with shape or text. |
| Age and audience | Is the content right for the intended audience in `brief.md`? | Match the stated age and audience; no gore, no gambling framing for minors. |

Process: note risks in `narrative.md`; for anything kept, write the rationale; have a native
reader of the target language and culture review the copy before release (record who and when).

The red-for-rising convention in Chinese stock displays is a widely held design caution, not
verified against a source here; cite one if the game relies on it.

### Sources

- Kate Edwards, "Culturalization: the cited article on culturalization",
  *TRANS. Revista de Traductología*, 2011 (revistas.uma.es; article read: culturalization vs
  localization, four risk areas with examples, unintended audiences, documented rationale).
- `integrations/skills/ga-domain/SKILL.md` (boundary values; jurisdiction and date for law and
  finance) and `integrations/skills/ga-review/SKILL.md` (accuracy audit).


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

### Sources

- Robert McKee, *Story: Substance, Structure, Style and the Principles of Screenwriting*
  (1997), on the protagonist's conscious and unconscious desire (book; chapter 7 "The Substance
  of Story" from memory, chapter number unverified).
- A 2007 character-rendering paper documents silhouette testing at concept time
  (DOI 10.1145/1281500.1281666, §4.1).
- Elan Ruskin, "AI-driven Dynamic Dialog through Fuzzy Pattern Matching", GDC 2012
  (gdcvault.com/play/1015528): most specific rule wins, fallbacks, interruptions.
- Names and dialogue lines above are illustrative, written for this skill.


## Narrative review checklist

For the Narrative Designer & Writer, the builder, and the independent `ga-review` session.
Record the line key and replay step for each issue, plus a frame when placement or gesture matters.

### Narrative Designer & Writer pass

- [ ] Read the opening, one ordinary turn and a result aloud in each locale. Can a newcomer name
  who wants what and what they can touch? Can the reviewer recognize the speaker with names covered?
- [ ] Play the tempting move and the practiced move from the same starting state. The prop and
  outcome make the difference visible. The character wants something in both versions and speaks
  from what they saw. The player can retry with the same world controls.
- [ ] Play success, failure, waiting and danger. Each line fits the person and the moment. Repeat
  the event several times and watch for chatter, overlapping lines or a bark covering a warning.
- [ ] Compare the banner to the world event, including consecutive outcomes and ending screens.
  It names what just changed in plain words. Names and numbers belong to the correct event.
- [ ] Walk both replies through their return to play. Look for a promise, object, pose or line from
  a path the player never took. Skip the exchange and switch languages mid-line. The world action
  and its result still make sense.
- [ ] Watch the scene at desktop and phone size. The portrait stays with its visible speaker, words
  stay clear of the prop and the next action, and the longest lines fit. Include bilingual opening,
  mid-play and result evidence for visual review when the lines are shipped in a playable build.

### World and premise
- [ ] Every skill rule has a world law; every world law is a rule (`narrative.md` World laws table).
- [ ] Story ablation: replacing the domain's laws with arbitrary ones would break the story's logic, not just its nouns.
- [ ] Each rule is visible in the world before the beat that tests it (`dependsOn` order kept).
- [ ] Boundaries respected: simplified rules hold "here"; fictionalised ones are declared; contested ones are voiced by two characters.
- [ ] The role controls the skill-rule variables; the first screen shows face, system and clock without a paragraph.

### Cast
- [ ] 3–5 characters, each with function, want, need, flaw, and a distinct three-line voice sample.
- [ ] One character embodies the tempting shortcut and the world shows its cost.
- [ ] Silhouette test passed at play size (black shapes, every character identifiable); props tie to function.
- [ ] Names fit place and period, differ at a glance, are short, and are not real people or institutions.

### Consonance
- [ ] No text, sound, animation or reward praises a `K:violate` action (seeded run inspected).
- [ ] No `K:follow` action is mocked or punished by narration.
- [ ] Objectives never ask for what the rules punish.
- [ ] Named stakes move with real state variables.

### Words
- [ ] Every text block within budget (T1); required text per screen within budget or player-paced (T2).
- [ ] Auto-dismissing text shown long enough (T3); important moments replayable from the history or replay.
- [ ] Buttons are verbs; consistent terms for objects and actions; disabled states say why.
- [ ] Chinese copy passes lint (T4) and a native reader's review; English copy reviewed by a fluent reader.
- [ ] Both locale tables cover all player-facing strings. Text stays readable in the DOM and out of images.

### Failure and endings
- [ ] Each loss shows its world cause within ~1 s, then a consequence line (what → why → lever).
- [ ] No "Wrong!", no mocking sound or text; luck is distinguished from error.
- [ ] End recap shows the 2–3 decisive moments with real values; the player closes it.
- [ ] Ending computed from tracked variables; the four cells of the ending matrix exist; epilogue quotes this player's numbers and people.

### Accuracy and culture
- [ ] Claims table covers every factual sentence; each traces to a rule and source.
- [ ] Design records each simplification and fictionalised rule. Credits carry the source notes.
- [ ] Culturalization pass done (religion, history, ethnicity, maps, real entities, colours/numbers); rationale written for anything kept.

### Anti-patterns (any one is a defect)
- Opening lore dump; tutorial page; narrator lectures the rule that play should show.
- Quiz in costume (a character asks a question to unlock progress).
- The misconception as a cartoon villain or a marked group.
- Ending decided by the last click; a "wise" ending after a lucky win built on violations.
- Repeating barks; every character in the same voice; jokes in critical text.
- Text that vanishes before it can be read; walls of numbers on the end screen.
- Half-width punctuation, `!!`, `...` in Chinese; mixed terms for the same concept.

### Automatable checks

Implemented in `probe/text-audit.mjs` (runs the game with `__GA__`, `?seed=1`, cycling
non-idle actions with an idle every fourth step, snapshotting visible DOM text 120 ms after
each step):

| Id | Measure | PASS when |
|---|---|---|
| T1 block budget | for every unique visible text block that is not a control: Han characters (if mostly Chinese) or words | ≤ 60 Han / ≤ 40 words |
| T2 screen budget (advisory) | sum of visible non-control text per state | ≤ 200 Han / ≤ 120 words, else WARN (HUDs and logs inflate it; read the screen) |
| T3 auto-dismiss | for blocks with a running CSS animation whose last keyframe hides them: animation delay vs required time `max(1.5 s, Han ÷ 6)` or `max(1.5 s, words ÷ 3.3)` | delay ≥ required for all |
| T4 Chinese lint | regexes on every unique string: half-width `,.!?;:` adjacent to Han; `！！`/`？？`/`!?`; `...` or a single `…` after Han; full-width digits; single `—` after Han; Han directly touching Latin/digits (house-style warning) | no findings except the warning class |

Run: `node integrations/skills/ga-narrative/probe/text-audit.mjs games/<id> --steps 60` from the repo root.

**Evidence, bank-run prototype (since archived), 2026-11-30 (16 steps to game end):** T1 FAIL: two end-screen
recap blocks of 79 and 67 Han characters; T2 WARN: 533 Han characters visible on the end
screen; T3 PASS (25 timed blocks, the ticker's 5 s delay covered the lines that appeared in this
run; the 49-character central-bank line did not occur); T4 PASS (no punctuation findings). The
recap does what `failure-and-endings.md` asks (it quotes this player's numbers per rule); it is
just too long per block. Regexes were mutation-tested on known-bad strings.

Proposed further checks (not implemented):
- **Consonance scan**: during the seeded informed and misconception-agent runs that `ga validate <dir> --only learning` performs, capture text that appears within 1 s after each `K:violate`
  action and flag praise words (好 / 棒 / 漂亮 / 成功 / great / nice / well done) for human
  review. WARN only: word lists are a screen, not a judge.
- **Doc lints**: `narrative.md` World laws table has one row per skill rule id in
  `knowledge.json`; Cast table has a row whose function names the misconception; ending matrix
  has four non-empty cells; every Claims row's rule id exists.
- **Replayability**: a log, history or in-game reference exists and contains the last N barks and
  consequence lines after a run.

### Sources

Budgets and their derivations: `writing-for-games.md`. Lint rules: `chinese-ui-copy.md`.
Consonance: `worldbuilding.md`. Failure and endings: `failure-and-endings.md`.


## 中文界面文案 (Chinese UI copy)

Most Game-Anything players so far read Chinese. This page sets the house style for Simplified
Chinese UI, barks and narrative text. Where sources differ, the choice is stated.

### Punctuation

| Rule | Example ✓ | ✗ | Basis |
|---|---|---|---|
| Full-width punctuation inside Chinese sentences, no spaces around it | 金库空了，门外的人更多了。 | 金库空了, 门外的人更多了. | sparanoid guidelines; GB/T 15834-2011 |
| No stacked marks | 关门了！ | 关门了！！ / 真的？！ | caption style guide (no `!?`, `??`, `!!`); sparanoid |
| Ellipsis is `……` (two U+2026), two character widths, never split across lines | 我的钱……还在吗？ | 我的钱...还在吗 / 我的钱…还在吗 | GB/T 15834-2011 §5 (web standards documentation translation) |
| Dash is `——` (two U+2014), two widths, never split | 信心——这才是银行的本钱 | 信心--这才是 / 信心—这才是 | GB/T 15834-2011 §5 |
| Quotes `“”`, nested `‘’`; titles `《》` | 他说：“先留够现金。” | 他说:"先留够现金." | caption style guide; GB/T 15834 |
| Line-start / line-end prohibitions: `。，、；：？！”）》` never start a line; `“（《` never end one | (layout) | | GB/T 15834-2011 §5 (web standards documentation translation); CSS `line-break: strict` helps |
| Subtitles and captions may drop `，。` and use a space (subtitle convention); **UI and narrative text keep them** | caption: 老周 没取到钱 | — | caption style guide (subtitles only) |

### Numbers, units, Latin text

- **Half-width Arabic digits** (1, 2, 3), never full-width (１２３); do not mix Arabic and
  Chinese numerals in one expression (caption style guide). Small counts in prose may be
  Chinese numerals (三个人), game quantities are Arabic (金库 12 枚).
- **No thousands commas in four-digit numbers** in prose (caption style guide); for large game numbers use
  万 (3.2 万) rather than 32,000.
- **Spacing between Chinese and Latin letters or digits**: the sparanoid guidelines put a space
  between Chinese and English words, between Chinese and numerals, and between a number and its
  unit (`10 Gbps`) but not before `%` or `°`. The caption style guide does not specify. House
  choice: **use the space** in UI and narrative (`利率 5%`, `第 3 天`, `向 Central Bank 借款`),
  apply it consistently, and prefer letting CSS handle it where supported (unverified across
  browsers; do not rely on it).
- **Units**: 枚、位、天、晚 as measure words; percentages `5%` with half-width `%`.
- **Foreign names** use the interpunct `·` (威廉·莎士比亚) (caption style guide).
- Brand or real institution names: avoid (see `accuracy-and-culture.md`).

### Voice and register

- **Short sentences**, one idea each; break at the comma rather than piling clauses. Chinese
  packs more per character, so the 16-character line is about one clause.
- **Verb-first buttons**, two to four characters: 放贷、拒绝、收回、结束今天、向央行借款.
- **Avoid translationese**: no 「进行……操作」「对……进行……」「被……所……」 chains; no 「您」
  in a game world voice unless a character would say it; controls may use 「你」 consistently.
- **One term per concept** (金库 not alternating with 保险库; 信心 not alternating with 信任),
  recorded in the glossary.
- **Period flavour sparingly**: one or two marked words per character (掌柜、账房) are enough;
  half-classical prose is hard to scan and fails the reading budget.
- **Dialect and slang** only with a native reader's review; it reads as caricature quickly.
- **Numbers with meaning first**: 「门外又多了三个人（信心 −10）」, world first, number second.

### Typography in the browser

- System font stack with CJK fallbacks, for example
  `"PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif`. Self-host a subset only if the art bible needs a
  specific face (missing glyphs fall back silently, see `ga-build`).
- Body text ≥ 18 px at 1080p (the `ga` readability gate); CJK text needs more line height than
  Latin: 1.6–1.8 is common practice (unverified as a standard).
- `lang="zh-CN"` on the root so fonts and line breaking pick Chinese rules.
- Never letter-space Chinese for emphasis; use weight or colour.

### Lint (automatable)

`checklist.md` lists the regular expressions and how to run them over every visible string:
half-width `,.!?;:` adjacent to a Han character, stacked `！！ ？？ ？！`, `...` or a single `…`
inside Chinese text, full-width digits, missing space between Han and Latin/digits (warning
only, house style).

### Sources

- sparanoid, *中文文案排版指北 (Chinese Copywriting Guidelines)*,
  Chinese copywriting conventions.
- the caption style guide Partner Help Center, "Simplified Chinese the timed caption guide".
- GB/T 15834-2011 《标点符号用法》, §5 punctuation positioning, via web standards documentation's Chinese translation news
  item (w3.org/zh-hans/news/2013/translation-of-gb-t-15834-2011-part-5/). The full standard was
  not opened (other sections unverified first-hand).
- web standards documentation, *Requirements for Chinese Text Layout 中文排版需求* (clreq), Group Note Draft 2026-11-04:
  ellipses and two-em dashes are not split across lines.


## Dialogue production

### Write the scene around a decision

Play two responses to a station worker's report. A short wait can let a late passenger board,
while an immediate dispatch protects the timetable. Show the passenger and ready signal before
the choice. Keep the two resulting obligations in the rule state after the conversation rejoins.
Run both branches in each locale and verify the scheduler outcomes with the same action IDs.

1. Start from an activity in the world. Record the object in reach, the immediate pressure,
   and what each person stands to gain. Separate the actual situation, what each character
   knows or believes, and what the player can observe. Show a useful clue before the decision.
2. Give each speaking turn a purpose, such as hurry, stall, bargain or cover a mistake.
   Mark what the speaker avoids saying. Give that subtext to an expression, a glance
   at a prop, a withheld reply or a change of address. Cut explanations of visible events.
3. Give each voice a rhythm, vocabulary, form of address and tell under pressure.
   Read each character's greeting, demand and admission of failure with names covered.
   Rewrite any lines that could swap speakers without changing the scene.
4. Let a character express the tempting misconception in their own words. In *Slack Water*,
   Jun wants to be first and says, “Current or no current, I’m going first.” Mei looks at the
   float. Casting into the pull loses the net. Taking shelter costs a turn and changes where
   the player can set the net. The float and net show why the two actions play differently.
5. Name choices as actions a person could take now. For each, record the state predicate,
   accepted action ID, immediate consequence, visible reaction and later callback. At a
   branch join, check promises, props and what each character witnessed. Carry the facts
   the next scene will read.

Use one physical focal point and a small set of options beside the speaker or their
object. A short player-paced subtitle is enough for most turns. Keep barks within the
[skill's reading budgets](#6-words-on-screen). Let the player discover
the underlying rules through what happens in the scene.

### Author in Ink

Use the pinned dialogue compiler and `inkjs@2.4.0` runtime. The pinned package provides a JavaScript
compiler and a runtime that fits the classic `rules.js` in the browser and headless runner. An alternative dialogue compiler offers a permissively licensed core and built-in line IDs
for localization. Its official C# compiler and runtime would add a separate
toolchain and integration. The compiler includes the runtime licence in each game it produces.
[Ink](https://github.com/inkle/ink) · [the dialogue runtime](https://github.com/y-lohse/inkjs) · [Yarn Spinner core](https://github.com/YarnSpinnerTool/YarnSpinner)

Keep the source in `game/data/dialogue.ink`. Use one named knot per playable scene,
one stable locale key per line or choice and tags in the positions below.

```ink
VAR powered = false
-> DONE

=== sound_check ===
dialogue.line.jun_ready # speaker:jun # to:mei # expression:grin
{ not powered:
    dialogue.line.mei_plug # speaker:mei # to:jun # expression:watchful
}
* [dialogue.choice.start_test # action:start-test] -> DONE
* {not powered} [dialogue.choice.check-cable # action:check-cable] -> DONE
```

The project profile supports knots, boolean and integer inputs, multiline
conditional blocks, inline choice conditions and `-> DONE` exits. Use full-line
`//` notes and add `to` for a named addressee. Every spoken line names an expression
defined in the casting file. Treat Ink as a read-only projection here. The game's
state selects the knot and supplies every declared variable. Conditions and choices
are re-evaluated from that state whenever the scene is read.

Use flat keys in the existing `game/i18n/<locale>.json` tables, with `zh-CN` and `en`
in `ga.json.i18n`. Translate spoken lines, choice captions and accessibility labels.
Give translators the speaker, addressee, object, intent and available space. Review
each voice and its subtext in each language. Keep stage directions in the cue sheet.
The compiler checks all branches and declared locales, plus `life.skip` and
`dialogue.next`.

### Use one rules path

Write editable rules in `game/data/rules.source.js`. The build exposes
`dialogue(knot, variables)` to that source. It returns `{ lines, choices }`, and
each choice is `{ id, key }`. In `actions(state)` offer those IDs alongside
ordinary rules actions and the required idle action. Map each ID to an implemented
action and apply costs, commitments and scene transitions in `apply(state, action)`.
Use the existing `tags(state, action)` hook for knowledge tags. For example,
`start-test` follows the rule with the equipment powered and violates it when the signal path is open.

Base choice conditions on information the player could have discovered. Use the
ordinary public observation and legal-action interfaces, train and held-out task
splits, and verifier. Keep writer notes, private task data and tags out of public
observations. Subtitle navigation and voice belong in the view.

```sh
node integrations/skills/ga-narrative/tools/compile-dialogue.mjs games/<id>
node integrations/skills/ga-narrative/tools/compile-dialogue.mjs games/<id> --check
node harness/cli/ga.mjs verify games/<id> --only env,i18n,life
```

The build embeds the runtime and writes `game/vendor/inkjs-LICENSE.md`. List
`rules.js` under `reuse` in `game/assets/manifest.json` with version `2.4.0`, the
the upstream repository and the exact author and licence fields from the bundled notice
as author. Ship the compiled rules and licence with the game.

### Stage the exchange with H2

Copy `dialogue.js` and H2's `stage.js` from `integrations/skills/ga-build/kit/life/` into the
package's `game/life/`. Use `makeDialogueBubble(element, { t, portrait, voice })`
with the H2 markup, a canvas, a `[data-ga-life-line]` text node and
`aria-live="polite"`. Give the first button `data-ga-dialogue-skip` and the
second `data-ga-dialogue-next`. The portrait callback receives
`(canvas, speaker, expression)`. Draw the matching expression from the game's cast.

On scene changes call `say(lines)`. On every frame call
`draw(anchor, viewport, locale, { voiced })` with the current speaker's projected
head (read `bubble.active.speaker`). This uses H2's speech witness. Use `clear()` on
interruption and reconcile the scene on reset or restore. Keep H2's timed queue for
barks. Call `showDialogueChoices(element, choices, { t, dispatch })` when the legal
options or language change. Mount the controls by the relevant actor or prop and use
the normal action dispatcher. Keep legal choices available after the player skips
speech. Check the anchor and text fit on phone and desktop.

### Cast and produce voice

Keep stable roles in `game/data/dialogue-casting.json` as a map from speaker ID to
`{ expressions, voices }`. The `voices` map is keyed by locale, with
`{ language, name, rate, pitch }` profiles for browser TTS. Keep an audition
and cue sheet with the narrative.

| Speaker | Locale | Voice or model ID | Timbre and rhythm | Audition keys | Expressions |
|---|---|---|---|---|---|
| jun | en | Samantha (browser preview) | Quick, bright, swallows an admission | `jun_ready`, `jun_snagged` | grin, sheepish |
| jun | zh-CN | Tingting (browser preview) | 抢半拍，认栽时收声 | `jun_ready`, `jun_snagged` | grin, sheepish |

| Locale / line key | Speaker → addressee | Intent and delivery | Expression | Approved take / duration | Subtitle check |
|---|---|---|---|---|---|
| en / `dialogue.line.jun_ready` | Jun → Mei | Dares Mei to race, checks her reaction | grin | Fill after in-scene audition | Same locale key |

For browser TTS, use `makeDialogueVoice({ casting })` and expose a voice toggle.
Available speech voices vary by device. For fixed production takes, give the host's
voice tool the exact locale string, a locked voice ID and separate direction.
Audition the same character in several moods, then listen to the exchange with the
game's effects and music. Export one approved take per line to
`game/assets/voice/<locale>/<line-id>.ogg` or another supported audio format.
Record provider, voice ID, duration, usage rights and asset provenance. Regenerate
the take when its localized text changes.

Load approved files with `clips: { [locale]: { [lineKey]: 'assets/voice/…' } }`.
Playback prefers the clip and can fall back to browser TTS. The anchored subtitle
displays the same locale string when voice is muted or unavailable. Advancing,
skipping, changing locale or replacing the scene stops its speech.

### Verify the scene

- Compile with `--check` and replay both sides of every condition. Check each ending
  and recovery branch through the browser's controls and the headless environment.
  Restore a snapshot before a choice and compare state on each step.
- In each locale, check subtitle pace, expressions, clip-to-line match, layout and
  click targets. Try muted, voiced and skipping. Check that the action remains
  reachable when speech is hidden.
- Ask a reviewer what each person wanted and what changed in the world. If the
  answer depends on an explanation in the dialogue, revise the staging and acting.

In the source checkout, the dock fixture `harness/cli/test/fixtures/dialogue-dock/` and
`harness/cli/test/dialogue.test.mjs` exercise the compiled script, H2's display
and the same trace in the browser and headless runner.

### Player knowledge

Base choices on discoverable evidence. Keep private author notes separate from visible text.


## Environmental storytelling

Let the environment show a rule at work, reveal its consequences and remember what the player did.

### Four kinds of environmental storytelling (Jenkins)

The spatial narrative essay describes four ways space carries story (Jenkins 2004):

| Kind | Meaning | Use in the world |
|---|---|---|
| **Evoked** | the space borrows a story the player already knows (a backstage dressing room, a crowded ticket hall) | instant role and stakes without exposition; pick a setting whose familiar story *is* the rule's story |
| **Enacted** | the player performs events as they move through the space | the core loop; beats as places or days |
| **Embedded** | clues placed in the space for the player to reconstruct the past | show a past outcome through a boarded-up ticket window or worn steps leading to a closed platform |
| **Emergent** | spaces rich enough that players make their own stories | consequences of the player's own choices left in the world |

### Techniques (Carson; Smith & Worch)

- **Cause-and-effect vignettes**: arrange the aftermath so the player infers what happened
  (Carson 2000). For a rule: show its violation having happened to someone else before the
  player is tested on it.
- **Following in footsteps**: a trail that leads the eye and implies a previous actor.
- **Familiar anchors in strange places, contrast and focal points** to direct attention
  (Carson).
- **Props, scripted events, texture, lighting and composition**, and environments that react
  to the player's actions with dynamic systems (Smith & Worch, GDC 2010).

### The state-driven world (how to build it in code)

Every environmental change must be **drawn from the game state**, so the story never disagrees
with the rules and the seeded replays show the same world:

| State variable | World signal (drawn every frame) | Knowledge it shows |
|---|---|---|
| vault coins | stack height, the vault door's gap of light | K1 liquidity |
| defaulted loans | red cards pinned on the ledger wall, a "for sale" sign on a borrower's shop | K2 risk |
| deposit rate vs loan rate | the night ledger's two coin streams, one thicker | K3 spread |
| confidence | crowd outside: count, posture, noise; newspaper headline size | K4 panic |

Design rules:
- **Before/after pairs** for each consequence: a screenshot before and after the event must
  differ visibly in the world, not only in a number (the art shot set should include them).
- **Persistence**: marks of past choices stay for the rest of the episode (scars, empty shops,
  a thank-you note on the wall) so the ending can point at them.
- **One embedded vignette per skill rule**, placed before the beat that tests it.
- **No contradiction**: an environmental cue never implies a rule the game does not implement
  (a "safe" sign that does nothing is misinformation).
- **Readable at play size**: vignettes must survive the silhouette and value tests of the art
  bible; if it needs a caption, it is not environmental yet.

### Text in the world

Signs, headlines, notes and ledgers are diegetic text: short, in the world's voice, rendered as
DOM or canvas labels also available in the DOM (`ga-build`), never baked into images, and within
the bark budget (≤ 16 Chinese characters, ≤ 40 Latin characters per line). A headline that
grows with the crowd teaches more than a paragraph about confidence.

### Sources

- the spatial narrative essay, "Game Design as Narrative Architecture", in Wardrip-Fruin & Harrigan (eds.),
  *First Person: New Media as Story, Performance, and Game*, the academic publisher 2004 (text read at
  web.mit.edu/~21fms/People/henry3/games&narrative.html; the four kinds). The page itself does
  not print the book details; they are from memory.
- the environmental storytelling essay, "Environmental Storytelling: Creating Immersive 3D Worlds Using Lessons Learned
  from the Theme Park Industry", 2000-03-01.
- Harvey Smith & Matthias Worch, "What Happened Here? Environmental Storytelling", GDC 2010
  (gdcvault.com/play/1012647, session summary read; slides not read).


## Readable failure and earned endings

### Show why the situation turned

In a Game-Anything game the misconception is supposed to lose. That moment is the most
valuable one in the session, so the narrative's job is to make the loss **legible, fair and
cheap**, and to point at the lever. Jesper Juul's *the study of failure in games* (the academic publisher 2013) examines
why players choose activities in which they fail and how failing makes them rethink their
approach (summary from memory, unverified against the text). After a failed run, check
what happened and select a short authored event that responds to that attempt. Advance the
characters’ story so returning feels like part of the run.

#### The three layers of a failure

| When | What | Budget |
|---|---|---|
| **At the moment** (within ~1 s) | the world shows the cause: the empty till, the red ledger card; a bark from someone affected | world signal + ≤ 16-character bark |
| **Right after** | the consequence line: what happened → why (the rule in world words) → the lever | ≤ 40 Chinese characters / ≤ 25 English words |
| **At the end of the beat or game** | a recap of the two or three decisive moments, each with the state values that caused it and a link to replay from before it if possible | ≤ 3 lines, each ≤ 40 characters |

#### Templates

- Event: 「〈谁〉〈发生了什么〉。〈原因：规则的世界说法〉。」
  「陈掌柜的布庄关门了，那笔贷款只收回四成。他给的利息高，是因为风险高。」
- Threshold: 「〈征兆〉——〈还剩多少〉。」 「门外排到街角了——金库只够付四个人。」
- Recap line: 「第 4 天：放出 3 笔贷款，金库剩 6 枚 → 第 5 天早上付不出钱。」

#### Rules

- **The world explains, the narrator does not lecture.** A character who was affected says it;
  the ledger shows it; the explanation is one line.
- **Name the lever the player controls**, never fate, bad luck or "the market".
- **No shame.** No "Wrong!", no laughing, no mocking sound; a character who took the shortcut may change what they do next.
- **Separate luck from error.** If randomness contributed, say so ("the last shipment came late, and the
  vault was already thin"). Do not claim the rule caused a loss it did not; the recap reads the
  actual state, not a script.
- **Retry is part of the fiction** where it fits (a new morning, a new season, a new branch),
  with one character line acknowledging the last attempt.
- **Never auto-dismiss the recap.** The player closes it.

### Endings computed from choices

#### Track the right variables

From day one, record in state (rules layer, deterministic) the variables the ending will read:

| Kind | Examples | Why |
|---|---|---|
| Rule adherence | count of `K1:follow` vs `K1:violate` actions; worst reserve ratio reached | the ending reflects how the player *played*, not where they ended |
| Key decisions | paid during the run vs closed doors; borrowed from the central bank | named moments the epilogue can quote |
| People | who was helped, who was refused, who defaulted | faces for the epilogue |
| Outcome | won / lost, margin | the headline |

Use recorded values to decide which epilogue lines are eligible, then choose the line that best
reflects the player's current outcome. This lets the same ending cover several routes through play.

#### Ending matrix

Write a small matrix of outcome × how it was achieved, for example:

| | Mostly followed the rules | Mostly acted out the misconception |
|---|---|---|
| **Won** | earned ending: the town credits specific choices | lucky ending: survived, but the epilogue names the risks that did not fire ("the spare lift never broke") |
| **Lost** | honourable loss: names the one decision that tipped it, invites retry | costly ending: shows the choice and what it cost in the world |

Then an **epilogue list**: one short line per tracked variable, each chosen from 2–3 variants by
threshold, so two players who did different things read different endings:

```
老周：拿到了每一分钱，现在逢人就说你的好。        (paid all depositors during the run)
陈掌柜的布庄：贷款没还上，铺子盘给了别人。          (a high-rate loan defaulted)
金库：最薄的一天只剩 4 枚，那一天差点关门。          (minimum vault, day)
```

#### Rules for endings

- The ending **never contradicts the play**: no "you were a wise banker" after a lucky win built
  on violations; no "disaster" text for a loss by one unlucky draw after careful play.
- **No single last choice decides everything**; final choices may colour, not override.
- **Quote the player's actual numbers and names**, read from state.
- **Close the knowledge loop**: the last screen states the rules learned in one line each, in
  world words, and the end note says where the world simplified reality
  (`accuracy-and-culture.md`).
- **Offer a replay hook**: a different role, a harder town, or "try the other path".

### Sources

- Jesper Juul, *the study of failure in games: An Essay on the Pain of Playing Video Games*, the academic publisher,
  2013 (book; general argument, chapter not cited).
- Chinese example lines are illustrative, written for this skill.


## `design/narrative.md` format

Written after `design/concept.md`, before the build; updated when strings change. Sections in
this order. Tables keep these first columns so the proposed doc lints can parse them.

````markdown
# Narrative — <game title>

## Premise, role, stakes
- **Premise:** In <place, time>, <pressure> threatens <what matters>; the rules of <domain> decide whether it survives.
- **Role:** <who the player is>; controls <the variables the skill rules govern>.
- **Stakes:** face <who> · system <what> · clock <how long>. First screen shows all three: <how>.
- **Allegorical distance:** <real mechanism, invented names/places; why this distance>.

## World laws
| Rule | World law | Embodied by | Seen as | Cost when broken | Boundary handling |
|---|---|---|---|---|---|
| K1 | "Only coins in the vault pay people at the counter." | vault, teller | coin stack | depositor sent home, crowd sees | simplified: only vault cash is liquid in this town |

## Cast
| Name | Function | Want | Need | Flaw | Silhouette / prop | Voice (3 lines: greet / success / failure) |
|---|---|---|---|---|---|---|
| 李木 (Li Mu) | voice of K1 misconception | lend every idle coin | a safe reserve | believes idle coins are waste | tall, narrow, ledger under arm | 「金库堆这么多，太浪费了。」/「看，利息进来了！」/「……是我算错了。」 |

## Environment
| State variable | World signal | Before / after shots | Vignette (prior consequence) |
|---|---|---|---|
| vault | stack height, door light | s-vault-full / s-vault-thin | boarded-up bank across the river (K1) |

## Script
### First screen (≤ 40 characters before the first action)
### Beats
| Beat | Intro card (≤ 60 characters / 40 words) | Barks | Consequence lines |
|---|---|---|---|
### Barks
| Id | Who | Condition | Text | Cooldown / once |
|---|---|---|---|---|
### Consequence lines
| Event | Text (what → why → lever) | Length |
|---|---|---|
### Playable exchanges
| Knot / trigger | Speaker wants and what they leave unsaid | World cue | Action IDs and state consequences | Later witness |
|---|---|---|---|---|

Record the cast's allowed expressions and voice profiles in
`game/data/dialogue-casting.json`. Link the localized cue sheet and the branch playtest.
See dialogue production.

### Consequential characters (when claimed)

| Seed / setup actions | Scene and shared prop | Public actor / intent key | Private facts held back |
|---|---|---|---|
| <seed / legal route to fork> | <scene / prop ID> | <actor ID / locale key> | <private variable and when it can be revealed> |

| First choice / approach actions | Promise / due turn | Legal handoff | Block reason key / re-choice turn | Resolution actions / recap key |
|---|---|---|---|---|
| <route A> | <actor, subject, due> | <handoff A> | <reason and recovery if present> | <actions and key A> |
| <route B> | <actor, subject, due> | <handoff B> | <reason and recovery if present> | <actions and key B> |

Play both routes from the same reached state. At their next shared scene, each route's handoff should
be legal only on that route. Include a blocked promise and play its recovery on the scheduled turn.
Save while blocked, restore, and finish the handoff. The actual outcome supplies the recap key.
Follow the [life witness contract](npc-behavior.md#verify-the-character-fork) to replay
both routes with `ga verify <dir> --only life`. Keep character IDs and localized lines in content,
settle their action events in shared rules, and use those events to drive expressions and sound.

## Failure and endings
- **Tracked variables:** <list with state paths>
- **Ending matrix:** won/lost × followed/violated, one line each.
- **Epilogue lines:** per variable, 2–3 threshold variants.
- **Recap:** which decisive moments are shown and how they are chosen.

## Consonance audit
| Action tag | Text / sound / animation fired | Praises or punishes? | OK |
|---|---|---|---|

## Claims and end note
| Claim in game | Rule | Source | Boundary | End-note line |
|---|---|---|---|---|

## Glossary (one term per concept)
| Concept | 中文 | English | Never use |
|---|---|---|---|
| liquid reserve | 金库 | vault | 保险库, safe |

## Culture and review
- Risks considered (religion, history, ethnicity, maps, real entities, colours/numbers): <notes, rationale for anything kept>.
- Native reader review: <who, date, findings>.

## Verification
<paste `text-audit.mjs` output with date and command>
````

### What a reviewer looks for

- World laws map one-to-one onto skill rules; no law without a rule, no skill rule without a law.
- The voice of the misconception exists, is sympathetic, and is right about something.
- Every consequence line has the three parts and fits its budget (lengths filled in).
- The ending matrix has four non-empty cells and the epilogue reads state, not a script.
- Claims table covers every factual sentence; the end note lists every simplification.


## Worldbuilding from the knowledge rules

### The principle

A game world is a set of laws the player can learn by acting. In Game-Anything those laws are
the knowledge rules. The fiction supplies *why the law holds here*, *who lives by it*, and
*what it looks like when someone breaks it*. If you can delete the domain and keep the story,
the story is decoration; if you can delete the story and keep the learning, the story is not
pulling its weight either. Both are revised, not shipped.

The environmental storytelling essay's rule from theme-park design applies directly: build a single set of world rules
first, make every texture, sound and layout follow them, and never break them, because players
feel cheated when the world contradicts itself (Carson 2000). Here, "never break them" means
the fiction never lets the player escape a knowledge rule through a story exception
(a miracle donor, a lucky inspector) unless that exception is itself part of the knowledge.

### Method

1. **Copy the rules.** Paste each rule's `statement`, `misconception` and `boundary` from
   `design/knowledge.json`.
2. **Translate each rule into a world law**, one sentence, in the voice of someone who lives
   there. Keep the causal structure; change only the nouns.
3. **Give the law a body.** Who enforces it, who suffers from it, who profits from ignoring it,
   and which object on screen carries it (a vault, a queue, a ledger, a levee gauge).
4. **Show the cost.** What the world visibly does when the law is broken, matching the
   "feedback" column of the knowledge → mechanic table in `design/design.md`.
5. **Respect the boundary.** The world law is exactly as true as the rule:
   - `exact`: state it plainly.
   - `simplified`: make the simplification a property of the setting (one town, one vault, no
     securities market) so it is true *here*; name what was dropped in the end note.
   - `fictionalised`: the world bends it on purpose; declare the bend in the end note and never
     in a way that would teach the wrong real-world rule.
   - `contested`: put the disagreement in two characters' mouths and let play show trade-offs;
     never let the narrator pick a side the sources do not.
6. **Order.** Laws appear in the world in the `dependsOn` order: a law is visible (taught)
   before a beat tests it.

### Worked example: the bank-run prototype (illustrative, since archived)

| Rule | World law (in-fiction) | Embodied by | Seen as | Cost when broken |
|---|---|---|---|---|
| K1 liquidity ≠ solvency | "Only coins in the vault pay people at the counter; a loan is a promise, not cash." | the vault, the teller | coin stack height in the vault; coins flying out on each loan | a depositor at the counter is told "come back tomorrow"; the crowd sees it |
| K2 price by risk | "A borrower who offers more interest is usually telling you something about the risk." | borrowers with visible clues (job, collateral) | clue icons and their history | the ledger card turns red at maturity and only part is recovered |
| K3 the spread | "Every coin we pay savers comes out of what borrowers pay us." | the deposit-rate dial; the night ledger | nightly interest flows in both directions | capital shrinks every night even as the queue of savers grows |
| K4 lender of last resort | "When everyone wants their money at once, paying calmly is what stops the panic." | the central-bank phone; the crowd outside | crowd size outside the window | closing the doors grows the crowd; paying shrinks it |

The boundary notes become the end note: "In this town the only liquid asset is vault cash; real
banks also hold securities and follow liquidity rules such as Basel III."

### Premise, role, stakes: formulas and tests

- **Premise**: *In [place, time], [pressure] threatens [what matters]; the rules of [domain]
  decide whether it survives.* Test: the premise names the pressure that the hardest rule
  answers.
- **Role**: the player's job title must own the decision variables of the skill rules. Test:
  for each skill rule, the role can plausibly make the decision in the mechanic table.
- **Stakes**: three layers on the first screen: a face (someone the player will disappoint or
  save), a system (the town, the river, the company), a clock (days, turns, a season). Test: a
  screenshot of the first screen shows all three without any paragraph of text.

### Allegorical distance

Fiction close to a real place, party or company invites real-world readings and legal or
political risk; fiction far from it can stop transferring to reality. Choose the distance per
rule: the *mechanism* stays real (reserves, risk, panic), the *names, flags and logos* are
invented. Record the choice in `narrative.md`. (The phrase "allegorical distance" is attributed
to Kate Edwards in interviews; the article read for this skill does not use it, so treat the
attribution as unverified.)

### Consonance audit

Hocking's 2007 critique of BioShock: the mechanics rewarded self-interest (harvesting yields the
most resource) while the story asked the player to help others, and because the story forced
the choice, the two "contracts" clashed (Hocking 2007). The opposite, where mechanics reinforce
the narrative, is commonly called ludonarrative consonance or harmony (Wikipedia, article on
the term). Run this audit on the design and again on the build:

| Question | How to check | Defect if |
|---|---|---|
| Does any text, sound, animation or score praise an action tagged `K:violate`? | list strings and effects fired after each violate-tagged action in a seeded run | any celebration, "Great!", coins rain, upbeat stinger |
| Does the story punish or mock `K:follow`? | same, for follow-tagged actions | sarcasm, a character scolding the right move without consequence |
| Does the story demand an action the rules punish (or forbid one they reward)? | read every objective line against the mechanic table | the objective conflicts with the rule |
| Do the stakes the story names actually move with the rule variables? | for each named stake, find the state variable that drives it | a stake no variable touches |
| Does the character arc follow the player's choices? | a tempting shortcut early and later consequences that change behaviour | the plot resolves without the player facing the decision |

### Sources

- the design essay, "Ludonarrative Dissonance in Bioshock", *Click Nothing*, 2007-10-07,
  clicknothing.com/2007/10/07/ludonarrative-d/ (opened; summary in own words).
- Wikipedia, "Ludonarrative dissonance" (coinage, date; "consistency, consonance or harmony"
  as the opposite term).
- the environmental storytelling essay, "Environmental Storytelling: Creating Immersive 3D Worlds Using Lessons Learned
  from the Theme Park Industry", 2000-03-01.
- Kate Edwards, "Culturalization: the cited article on culturalization",
  *TRANS. Revista de Traductología*, 2011 (revistas.uma.es).
- The bank-run prototype's `design/knowledge.json` (rules K1–K4, boundaries and sources; archived outside this repo).


## Writing for games: brevity, barks, UI copy, reading budgets

### Why so short

- People scan. In Nielsen's 1997 web studies, 79 % of test users always scanned a new page and
  16 % read word by word; rewriting the same content to be concise improved measured usability
  by 58 %, scannable layout by 47 %, objective language by 27 %, all three by 124 %.
- A player is also watching the world, holding a plan and moving a pointer. Reading time is
  spent reading. Give each sentence a job in the next decision.
- Game accessibility guidance asks for simple clear language, simple text formatting, letting
  players progress through text at their own pace, and the ability to replay all narrative and
  instructions (game accessibility guidance).

### Measured reading rates (the inputs)

| Source | Measure | Value |
|---|---|---|
| Brysbaert 2019 (190 studies, 18 573 adults) | silent reading, English non-fiction / fiction | 238 / 260 words per minute (most adults 175–300 non-fiction) |
| Brysbaert 2019 | reading aloud, English | 183 wpm |
| Brysbaert 2019 (26 Chinese studies) | silent reading, Chinese | 260 wpm, words estimated at 1.5 characters each → about 390 characters per minute (6.5 per second) |
| the caption style guide, English (USA) timed text guide | subtitle maximum, adult / children | 20 / 17 characters per second; 42 characters per line; 2 lines |
| the caption style guide, Simplified Chinese timed text guide | subtitle maximum, adult / children | 9 / 7 characters per second; 16 characters per line; 2 lines |
| game-platform accessibility guidance 104 | subtitles | avoid lines over 40 characters; at most 2 lines (3 in exceptional cases) |
| web accessibility standard version 2.2.1 | time limits | users can turn off, adjust (≥ 10×), or extend (≥ 20 s warning) a time limit |

Subtitle maxima are ceilings for viewers who do nothing else; players do something else. So the
house budgets below use the **silent-reading averages** (6.5 Chinese characters/s, ~4 English
words/s), rounded down, and the subtitle line lengths for layout.

### House budgets (derived)

| Text | Chinese | English | Derivation |
|---|---|---|---|
| Bark, toast, ticker, sign | ≤ 16 characters, 1 line | ≤ 40 characters | one short Chinese or English caption line; ≤ 2.5 s at 6.5 char/s |
| Consequence line | ≤ 40 characters (2 short sentences) | ≤ 25 words | ≤ 6–7 s silent reading; fits 2–3 lines in a caption strip |
| Beat intro / briefing | ≤ 60 characters | ≤ 40 words | ≈ 10 s; player dismisses |
| Before the first action | ≤ 40 characters | ≤ 25 words | `ga-game-design` asks for an action within 30 s; reading must leave room to look and decide |
| Button label | 2–6 characters, verb first | 1–3 words, verb first | scanned, not read |
| Whole session | ≤ ~10 % of play time spent reading: a 15 min game ≤ 90 s ≈ 580 Chinese characters ≈ 350 English words of *required* text | | house rule, not from a standard (unverified as industry norm) |
| Auto-dismissing text | visible ≥ max(1.5 s, characters ÷ 6) for Chinese, ≥ max(1.5 s, words ÷ 3.3) for English; prefer player-paced | | 6 char/s and 3.3 words/s (200 wpm) sit just under the silent-reading averages; the 1.5 s floor is a house choice |

A collection should show the objects the player earned, with concise details for each entry. Keep source notes in the credits.

Audit example: the bank-run prototype's ticker (since archived) shows a line for 5 s, then fades over 0.6 s
(`style.css`). Its longest event line, about the central-bank loan, is 49 characters including
digits (41 Han), which needs about 8 s at 6 char/s. Fix: split it into the world signal (the
phone rings, coins arrive) plus a 16-character bark, with the rest in a player-paced log.

### The consequence line formula

**What happened (in the world) → why (the rule, in the world's words) → the lever.**

- 中文: 「老周没取到钱，大厅里都看见了。金库太薄，不是贷款太多。」 (27 characters: event, cause.
  The lever, the vault, is named by implication; add 「先留够现金」 if players miss it.)
- English: "Mr Zhou left empty-handed and the whole lobby saw it. The vault ran thin; lending was not the
  problem." (19 words.)

Never: "Wrong!", "Incorrect decision", a score penalty with no world cause, or a multi-paragraph
lecture. Name the lever the player controls, not a moral.

### Barks

- One line, in character, reacting to *this* state, ≤ 16 Chinese characters / 40 Latin.
- Selected by the most specific matching condition with a cooldown and a once flag
  (`characters.md`); never repeat within a few turns.
- Never the only carrier of information; the world shows it too.
- The voice of the misconception barks *before* the tempting choice. The voice of the rule
  speaks *after* the player has felt the consequence.

### UI copy

- **Verbs on buttons**, in the action's own terms: 放贷 / 拒绝 / 结束今天 · Approve / Decline /
  End day. The label says what the player does, not what will happen ("Get rich").
- **One word per concept** across the whole game: if it is 金库 once, it is never 保险库 later;
  if "confidence", never "trust" elsewhere. Keep a glossary in `narrative.md`.
- **Numbers with units and meaning**: 「信心 −10」 is a number; 「门外又多了三个人」 is a
  consequence. Show both: world first, number second.
- **Disabled states explain themselves**: 「金库不足：先收回一笔贷款」 instead of a grey button.
- **Tone split**: the world's voice may be warm and period-flavoured; controls and settings are
  plain and literal.
- **No idioms that do not translate** if the game may be localised; no puns in critical text.
- **Text is DOM text** (searchable, translatable, readable by screen readers, meets `ga`
  readability), never baked into images.

### Walls of text: what to do instead

| Instead of | Do |
|---|---|
| an intro paragraph on the domain | an evoked setting plus one line of stakes; the first action shows the world responding |
| a tutorial page | the first beat with one control; a 10-word prompt that disappears when the action is done |
| an explanation after each loss | the consequence line (≤ 40 characters) plus the visual cause highlighted |
| a lore screen | environmental vignettes and objects discovered through play |
| a long ending text | an epilogue list of short lines, one per tracked variable (`failure-and-endings.md`) |

### Sources

- Marc Brysbaert, "How many words do we read per minute? A review and meta-analysis of reading
  rate", *the language research journal* 109 (2019) 104047 (PDF read: abstract; Chinese
  section and the 1.5 characters-per-word conversion).
- The usability study, "How Users Read on the Web", the usability study publisher, 1997-09-30.
- the caption style guide Partner Help Center, "English (USA) the timed caption guide" and "Simplified Chinese
  the timed caption guide" (partnerhelp.netflixstudios.com).
- Game-platform accessibility guidance 104 (updated 2026-11-13).
- game accessibility guidance, full list (gameaccessibilityguidelines.com).
- web standards documentation, Understanding web accessibility standard version 2.2.1 Timing Adjustable.
- The bank-run prototype's `game/main.js` (`say()` strings) and `style.css` (`.ticker.fade`: 5 s delay,
  0.6 s fade), counted 2026-11-30.
