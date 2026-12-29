# UX and player flow

## Follow one attempt

Trace the distance between deciding and acting. Can a first-time player see the target, tell which control moves it, and recognize the result before looking away? Try the screen with instructions covered. If two objects compete, reveal the later affordance at the moment it becomes useful. Hide redundant decoration before shrinking the only legible cue.

A paused game should return to the same intent. Test keyboard focus, held input, audio and one mistaken back action. Compare a retry from failure with a cold start. Repeating a solved introduction can hide whether the player learned anything from the failure.

### Further reading

hud ui · onboarding · player flow

UX flow, onboarding, HUD and feel


## UX flow, onboarding, HUD and feel

Show action costs and use limits before the player commits. Warn before a meter reaches a
failure threshold and keep the warning, HUD and replay button visible on a 390×844 screen.
Time the first purposeful action with a newcomer and check it against the first-minute design.

Inputs: `design/design.md` (core loop, first minute, beats), `design/levels.json` if present,
`requirements.json`. Output: `design/flow.md` (template: `references/flow-doc-template.md`).
After the build: the UX review (`references/review-and-testing.md`) and the measurements in
`references/automated-checks.md`.

### When

| Stage | Do |
|-------|----|
| Style review | write `design/flow.md` from the approved game and level designs. Specify every screen, action, meter and feedback state. |
| First playable | build to the DOM contract in `flow.md` §11; self-run the checks in `references/automated-checks.md` |
| Before owner play | UX pass: walk the review checklist at 1920×1080, 1280×720, 390×844 and 844×390; fix every P0–P2 |
| Independent play and revision | read `playtest.json` with the severity rules here; route each issue to the flow.md section that owns it |

### Procedure

1. **Screens and states.** List every screen and every state inside play (awaiting input,
   resolving, interrupt event, decision modal, summary, win, lose, pause/settings). Draw the
   state diagram; give every transition its trigger and what is shown. No dead ends, ≤ 1 click
   from an ending to a new run, never more than one modal on top of play.
   → `references/player-flow.md` §1
2. **Core path cost.** For every core action count clicks, keys, pointer travel, options on
   screen and words to read. Core action = 1 click or 1 key; anything done more than once per
   turn ≤ 2. Use pointing-time model to place and size, choice-time model to cap the options in view. → §2
3. **Spatial flow** (games with a world): where the eye lands first, how light, value contrast,
   motion, leading lines and landmarks pull it to the one thing to do now. → §3
4. **Information flow.** Per moment: what the player must know (goal, options, cost, risk,
   what just happened and why, what comes next), where it shows, in which form, and when.
   Information arrives at least one decision before the decision that needs it. → §4
5. **Onboarding script.** Second-by-second first minute, then the first five minutes beat by
   beat. State the goal, prompt the first action on the world object, confirm what changed
   after the click, then cue the next goal: name what to achieve next or point at the choice,
   never the one correct click. After the teach beat, no next-move marker or always-on solver
   hint; a hint costs something visible and can be turned off. Keep a readable label at the
   point of action in normal play. Run the five-second screenshot test and watch a newcomer attempt the first
   action. Use the first-minute kit to attach the script to real actions.
   → `references/onboarding.md`
6. **HUD and action spec.** Tier every element; every action button shows its consequence
   before the click; classify actions as routine / heavy / fatal and apply the confirm-or-undo
   rule; every meter has a number, its limit, a threshold mark and a warning state.
   → `references/hud-ui.md`
7. **Layouts.** The world fills the screen and actions are hotspots on world objects; the HUD is
   two thin bands; no side panels or card columns (`world` suite). One layout per aspect class
   (21:9, 16:9, 4:3, phone portrait, phone landscape); the world stays ≥ 50% of a phone screen; touch targets ≥ 44×44 CSS px. Use each shipped locale without shrinking type below the readability budget or covering
   the scene. → `references/hud-ui.md` §8–10
8. **Feel spec.** For every event: visual answer, sound, motion, its duration and its
   reduced-motion variant; latency and flash limits. → `references/game-feel.md`
9. **Accessibility baseline.** The web accessibility standard version 2.2 and game guidance items that apply, how each is met.
   → `references/accessibility.md`
10. **Check, review, test.** Run the automatable checks, walk the UX lead checklist, run a
    think-aloud test or read the blind playtest with the severity scale.
    → `references/automated-checks.md`, `references/review-and-testing.md`

Use the [shared play capture](playtest-review.md#shared-play-capture) for the timed first purposeful action, the
meaningful alternative, the felt stake and the player’s explanation at the result.
Trace a weak opening, unreadable cost or cause-blind ending to its flow step and
retest it on the same layout after repair.

### Localized interaction

Declare the shipped locales in `ga.json.i18n` and keep matching keys in `game/i18n/`. Catalogue releases ship `zh-CN` and `en`.
Localize controls, goals, action previews, meter labels, prompts, captions, aria labels and result
screens together. Keep action IDs and meter paths stable across locales. Each `?lang=` value
selects the entire game and updates the document language. Walk every shipped locale on the supported
viewports through opening, pressure, loss, win and retry, testing wrapping, focus and touch
targets. Test the smallest supported phone width, including clipping and whether localized
labels obscure a target. When the player can switch languages from within play, verify that the
same run, decision and legal actions survive the switch. Exercise that control during text-hidden
play by its visible symbol. Run `npx --no-install ga validate <dir> --only i18n,ux,readability` for focused checks.

For a conditional deadline loss, show the remaining time and unmet requirement before the final
decision, then name the actual bottleneck in the ending. In the flow spec, record the exact
deadline and target and save pre-loss and ending evidence. The current machine loss check
expects a declared meter crossing. Preserve its warning and cause checks when testing a
compound failure.

### Non-negotiables (each is measured somewhere in `references/automated-checks.md`)

- The run starts on a ready screen that states the goal and the 2–3 rules that decide it; play
  begins only on `data-ga-ui="start"`.
- No clock, meter, idle cost or turn counter advances in `ready` or `paused`. Pause, resume and
  reset are always reachable, and Enter/Space, Escape and R work as their controls do.
- A meaningful non-idle action is visible, enabled and unobstructed at t0, on every viewport.
- At most 4 actions visible at the start; at most 7 in view at any decision point.
- First purposeful action within 30 s for a blind first-time player.
- Every action shows its cost or consequence on its face (no hover needed), and the shown numbers
  equal what the rules then apply. Limits ("1 left today") are on the button before first use.
- A heavy action (moves a fail meter by ≥ 20 % of its range) is marked and needs confirm-in-place
  or offers undo; a fatal action always states the outcome and asks.
- Every meter that can lose the game shows value, limit and threshold, and warns at least one
  decision before failure, by more than colour.
- Input acknowledged within 100 ms; the world's answer to an action never blocks the next input.
- No text overlap; text ≥ 18 px at 1080p, contrast ≥ 4.5:1 (UI parts and meter fills ≥ 3:1).
- No horizontal overflow and all critical HUD and actions inside the viewport at 390×844,
  844×390, 1024×768, 1280×720, 1920×1080 and 2560×1080.
- Nothing flashes more than 3 times per second; shake and large motion off under reduced motion.
- Every action works by keyboard and by touch; nothing is hover-only, hold-only or drag-only.

### References

| File | Holds |
|------|-------|
| `references/player-flow.md` | screen state diagram, interaction cost with pointing-time and choice-time estimates, spatial flow, information flow |
| `references/onboarding.md` | first 30 s / 1 min / 5 min, teach by doing, Norman, progressive disclosure, non-blocking tutorials, measuring time to first purposeful action |
| `references/hud-ui.md` | hierarchy, diegetic taxonomy, consequence preview, confirm/undo rules, error prevention, state visibility, consistency, grids, responsive layouts, touch |
| `references/game-feel.md` | latency budget, anticipation-impact-settle, shake, hit-stop, flashing, sound, easing, juice budget |
| `references/accessibility.md` | web accessibility standard version 2.2 items for web games, game guidance basic/intermediate, colour-blind signalling, motion, text scaling, remapping |
| `references/flow-doc-template.md` | the `design/flow.md` template with a worked excerpt |
| `references/automated-checks.md` | current gates and proposed checks: thresholds and exactly how to measure them from DOM and screenshots |
| `references/review-and-testing.md` | UX lead checklist, anti-patterns, usability-test protocol, severity scale |
| `references/sources.md` | every source, what it supports, verification status |

Numbers marked **house rule** are this harness's defaults, not published standards; change
them only with playtest evidence. Numbers with a source are listed in `references/sources.md`.


## Accessibility

Use [version 2.2 of the web accessibility standard](https://www.w3.org/TR/WCAG22/) and the
game accessibility checklist. Target level AA for all UI and the selected AAA checks below.
Meet the applicable basic game checks and the intermediate checks listed.

### Web accessibility criteria

| SC | Level | Requirement (paraphrased) | In a Game-Anything game | Checked by |
|----|-------|---------------------------|-------------------------|------------|
| 1.3.4 Orientation | AA | do not lock to one orientation | portrait and landscape layouts both work | U8 at 390×844 and 844×390 |
| 1.4.1 Use of Color | A | colour is not the only means of conveying information | danger, risk grade, meter state also carry icon/text/shape | U13 |
| 1.4.3 Contrast (Minimum) | AA | text ≥ 4.5:1 (large text 3:1) | harness uses 4.5:1 for all text | `readability` |
| 1.4.4 Resize Text | AA | text resizable to 200 % without loss | in-game text size setting up to 200 % | U14 |
| 1.4.10 Reflow | AA | no 2-D scrolling at 320 CSS px width | UI text and controls reflow; the world may letterbox (games are named as 2-D content) | U8 |
| 1.4.11 Non-text Contrast | AA | UI components and needed graphics ≥ 3:1 | button borders/fills, meter fill vs track, threshold marks | U12 |
| 1.4.12 Text Spacing | AA | no loss when spacing is increased | do not clip text in fixed-height boxes | U14 |
| 2.1.1 Keyboard | A | all functionality by keyboard | every `[data-ga-action]` focusable and activatable | U15 |
| 2.2.1 Timing Adjustable | A | time limits adjustable (e.g. extend with ≥ 20 s warning) unless real-time essential | turn-based: no time limits; real-time: speed setting | review |
| 2.2.2 Pause, Stop, Hide | A | moving content lasting > 5 s can be paused | pause state; background animation can be turned off | review |
| 2.3.1 Three Flashes or Below Threshold | A | ≤ 3 flashes per second or below thresholds | see game-feel §5 | U11 |
| 2.3.3 Animation from Interactions | AAA | interaction-triggered motion can be disabled | reduced-motion setting + media query | U10 |
| 2.4.7 Focus Visible | AA | keyboard focus visible | focus ring on every action | U15 |
| 2.4.11 Focus Not Obscured (Minimum) | AA | focused item not fully hidden by author content | toasts/sheets never cover the focused action | U15 |
| 2.5.2 Pointer Cancellation | A | no action on down-event (or abort/undo) | commit on click/pointerup | U16 |
| 2.5.3 Label in Name | A | accessible name contains the visible label | button text = its name; previews in `aria-describedby` | U15 |
| 2.5.7 Dragging Movements | AA | dragging has a single-pointer alternative | every drag has buttons | review |
| 2.5.8 Target Size (Minimum) | AA | ≥ 24×24 CSS px or spaced | hard floor | U7 |
| 2.5.5 Target Size (Enhanced) | AAA | ≥ 44×44 CSS px | harness target for every action | U7 |
| 3.2.3 / 3.2.4 Consistent Navigation / Identification | AA | same order, same names | persistent controls fixed; one name per function | U17 |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | reversible, checked or confirmed | apply the logic to meta-irreversible actions (restart, delete progress) | hud-ui §4 |
| 4.1.3 Status Messages | AA | status messages reach assistive tech without focus | toasts and warnings in an `aria-live="polite"` region; loss-critical warnings `role="alert"` | U15 |

### Game accessibility checks

**Basic** (all that apply to a 2D browser game):
- Motor: "Allow controls to be remapped / reconfigured"; "Ensure interactive elements / virtual
  controls are large and well spaced, particularly on small or touch screens"; "Ensure that all
  areas of the user interface can be accessed using the same input method as the gameplay";
  "Ensure controls are as simple as possible, or provide a simpler alternative"; "Include an
  option to adjust the game speed" (real-time games).
- Cognitive: "Avoid flickering images and repetitive patterns"; "Allow players to progress
  through text prompts at their own pace"; "Include interactive tutorials"; "Use simple clear
  language"; "Allow the game to be started without the need to navigate through multiple levels
  of menus"; "Use an easily readable default font size"; "Use simple clear text formatting".
- Vision: "Provide high contrast between text/UI and background"; "Ensure no essential
  information is conveyed by a fixed colour alone".
- Hearing: "Ensure no essential information is conveyed by sounds alone"; "Provide separate
  volume controls or mutes for effects, speech and background / music"; subtitles for any speech.
- General: "Ensure that all settings are saved/remembered"; "Provide details of accessibility
  features in-game"; "Offer a wide choice of difficulty levels" (at least: a gentler mode that
  keeps the knowledge rule decisive).

**Intermediate** (the ones a browser learning game should meet):
- "Include a means of practicing without failure, such as a practice level or sandbox mode"
  (the undo / practice day, onboarding.md).
- "Indicate / allow reminder of controls during gameplay"; "Indicate / allow reminder of
  current objectives during gameplay"; "Include contextual in-game help / guidance / tips".
- "Give a clear indication that interactive elements are interactive".
- "Ensure sound / music choices for each key objects / events are distinct from each other".
- "Provide an option to turn off / hide background movement".
- "Avoid placing essential temporary information outside the player's eye-line" (toasts near
  the decision, not in a far corner).
- "Allow interfaces to be resized"; "Provide a choice of text colour, low/high contrast choice
  as a minimum".
- "Avoid / provide alternatives to requiring buttons to be held down"; "Avoid repeated inputs
  (button-mashing/quick time events)"; "Make interactive elements that require accuracy (eg.
  cursor/touch controlled menu options) stationary"; "Support more than one input device".
- "If using a long overarching narrative, provide summaries of progress" (day summary).
- "Include some people with impairments amongst play-testing participants".

### Text size and scaling

- Harness floor: 18 px at 1080p. This equals platform criterion 101's PC minimum (18 px at 1080p; console
  26 px). That criterion measures **body height** (lowest descender to highest ascender in pixels), while
  the harness measures CSS `font-size`; for most fonts the rendered body height is close to but
  not identical to the font-size, so measure a screenshot when you are near the limit.
- Phones: ≥ 16 CSS px body (house rule; mobile platform reference: default body 17 pt, minimum 11 pt).
- Text scaling to 200 % without loss of content or function (web accessibility criterion 1.4.4; platform criterion 101 asks for
  200 % of the minimum size, scrolling in at most one direction). Implement with a root
  `--text-scale` variable and `rem`/`calc` sizes; at 200 % panels may scroll vertically, never
  horizontally, and the status strip may wrap but not hide.
- Line length ≤ 80 characters, ≤ 40 for Chinese/Japanese/Korean; line spacing ≥ 1.5 in text
  blocks (platform criterion 101).
- Sentence case for running text (platform criterion 101); one sans-serif option at least.

### Colour-blind safe signalling

About 1 in 12 men (8 %) and 1 in 200 women have a colour vision deficiency, most commonly
red–green (Colour Blind Awareness). Rules:
- **Never colour alone** (web accessibility criterion 1.4.1, game guidance basic): every state pair (safe/danger, good/bad loan,
  enabled/disabled) differs by text, icon or shape too.
- **Red vs green is the worst pair**; if used, also separate them in lightness (≥ 3:1 between
  the two fills, house rule) so they survive greyscale.
- Prefer blue/orange for binary good/bad when a hue pair is needed; reserve one danger hue.
- Test with a deficiency simulation: the CDP command `Emulation.setEmulatedVisionDeficiency`
  (types `achromatopsia`, `deuteranopia`, `protanopia`, `tritanopia`, `blurredVision`,
  `reducedContrast`; defined in the protocol types shipped with the declared browser automation package)
  from a test script via `page.context().newCDPSession(page)`.

### Reduced motion

- Honour `@media (prefers-reduced-motion: reduce)` and an in-game toggle that defaults to the
  OS setting; mapping in game-feel §8.
- web accessibility criterion 2.3.3: interaction-triggered motion can be disabled unless essential; colour, blur and
  opacity changes do not count as motion animation.
- Vestibular triggers: scaling and panning large objects, parallax, camera shake (browser API documentation, the web accessibility standard).

### Input and remapping

- Every action is a native `<button>` (or has `role="button"`, `tabindex="0"`, Enter/Space
  handlers). Tab order follows visual order: world hotspots → decision panel → turn button.
- Keyboard shortcuts for core actions (1 key each), shown on the button, **remappable** in
  settings (game guidance basic), saved.
- No simultaneous keys, no holds, no rapid repetition; for real-time games a speed setting.
- Touch: everything reachable with one finger and taps only; no hover-only information.
- Esc opens pause; focus returns to where it was when a modal closes.

### Settings panel (minimum)

Text size (100 / 150 / 200 %), reduced motion (follows OS by default), screen shake on/off,
high-contrast mode, sound effects and music volume, key bindings, game speed (real-time only).
All saved in `localStorage` (wrapped in try/catch) and applied before the first frame.


## Automated UX checks: thresholds and how to measure them

The UX contract documents the shipped attributes, checks
and thresholds. This guide records additional measurement recipes and proposed checks. Severity
labels describe the proposals.

### 0. Shared machinery

**Viewports** (CSS px, DPR in brackets):
`desk1080 1920×1080 [1]`, `desk720 1280×720 [1]`, `wide 2560×1080 [1]`, `4x3 1024×768 [1]`,
`phoneP 390×844 [3]`, `phoneL 844×390 [3]`, `small 360×640 [2]` (smoke only).

**Sampled states.** For each of 2 seeds, play the strong agent and the random agent, and keep
snapshots at step 0, 3, 10, 30, the step before the end, and the ending; plus the first state of
every `phase()` value and the first state after each event kind if the game exposes events in
`state()`. Re-render a snapshot with `G.restore(snap)` and wait two animation frames.
Logic checks may use `?fast=1`; latency, motion and flash checks must not.

**"Visible" element** (same rule as `readability`): `display != none`, `visibility != hidden`,
opacity > 0.05, not inside `[aria-hidden=true]`, rect width and height ≥ 2 px.
**"In viewport"**: rect within `[0, innerWidth] × [0, innerHeight]` with 1 px tolerance.
**"Unobstructed"**: for 5 probe points (centre and the four points inset 20 % from the corners),
`document.elementFromPoint(x, y)` is the element or a descendant; pass if ≥ 4 of 5.

```js
const visible = (el) => { const cs = getComputedStyle(el), r = el.getBoundingClientRect();
  return cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity > 0.05 &&
    !el.closest('[aria-hidden="true"]') && r.width >= 2 && r.height >= 2; };
const inView = (r) => r.left >= -1 && r.top >= -1 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1;
const unobstructed = (el) => { const r = el.getBoundingClientRect();
  const pts = [[.5,.5],[.2,.2],[.8,.2],[.2,.8],[.8,.8]].map(([fx,fy]) => [r.left + fx*r.width, r.top + fy*r.height]);
  const hits = pts.filter(([x,y]) => { const t = document.elementFromPoint(x, y); return t && (t === el || el.contains(t)); });
  return { ok: hits.length >= 4, coveredBy: pts.map(([x,y]) => document.elementFromPoint(x,y)).find((t) => t && t !== el && !el.contains(t)) }; };
const hash = () => JSON.stringify(window.__GA__.state());   // or a real hash of it
```

**View-side click log** for G3: the kernel records `{t, id}` for every `[data-ga-action]` click,
with `t` in ms since the first interactive frame, into `window.__GA_LOG__`; never in `state()`.

### 2. Baseline checks (G1–G5)

| ID | Check | Threshold | How |
|----|-------|-----------|-----|
| G1 | meaningful non-idle action at t0 | ≥ 1 | after `reset(seed)` and first frame: `legalActions().some(a => !a.idle)` **and** that action's element is visible, in viewport, enabled (`!el.disabled && el.getAttribute('aria-disabled') !== 'true'`), unobstructed, on every viewport. The DOM part matters: an action in the API but under a modal fails |
| G2 | kinds of action at start | ≤ 4 | count distinct `type` values (default: ID minus a trailing `-number`) of the non-idle `legalActions()` after `reset(1)`; many targets of one verb are one kind |
| G3 | blind time to first purposeful action | median ≤ 30 s; any > 60 s = P1 | from `playtest.json` `firstPurposefulActionSeconds`, cross-checked with `__GA_LOG__` first non-idle click; definition in onboarding.md |
| G4 | text overlap | 0 | `frameMetrics` in `harness/cli/lib/art.mjs`, run on every sampled state × viewport (today: art shots only) and at text scale 2 (U14) |
| G5 | readability | text ≥ 18 px @1080p, contrast ≥ 4.5:1, nothing off screen | `readability` suite; extend to `phoneP` with ≥ 16 CSS px and to sampled states, not only the first 6 steps |

Use the [opening contract](#the-first-two-actions) for the live
`onboarding` and `copy` probes and the [screenshot review](#first-look-test)
for `firstlook`. Repeat the first-minute path in both locales. Keep readable labels at
the sampled action controls in normal play and check the scene, response and endings
again with text concealed in `notext`.

### 3. Proposed checks (U1–U28)

#### Flow and onboarding

**U1 Primary action is the obvious one** (FAIL/WARN). At t0 on every viewport the primary
action (the non-idle action, or `data-ga-primary` if several) is: ≥ 44×44 px; its fill or border
contrast vs the surrounding background ≥ 3:1 (web accessibility criterion 1.4.11; sample the page background at 4 px
outside the rect from a screenshot); and its rect area ≥ every other action's area or it carries
`data-ga-primary` (WARN).

**U2 Options at any decision point** (FAIL). Over all sampled states and viewports, visible
actions ≤ 7 (see the decision-load model in player-flow §2). Report the max and the state.

**U22 First-screen reading load** (WARN > budget, FAIL > 2×). At t0, visible text outside
`[data-ga-action]` and `[data-ga-meter]`: `words = (text.match(/[A-Za-z0-9]+/g)||[]).length`,
`cjk = (text.match(/\p{Script=Han}|\p{Script=Hiragana}|\p{Script=Katakana}|\p{Script=Hangul}/gu)||[]).length`;
budget `words + cjk/2 ≤ 40` (≈ 10 s at 4 words/s; house rule).

**U23 Idle escalation exists** (WARN). From t0, no input for 12 s: some `[data-ga-hint]` became
visible, or the primary action has a running animation (`el.getAnimations().length > 0`), or
its computed style changed (outline/box-shadow). Reduced motion: a static highlight counts.

**U26 Every legal action is reachable now** (FAIL). In every sampled state, each `legalActions()`
id has a visible, in-viewport, unobstructed `[data-ga-action=id]` without any extra click, or
behind at most one `[data-ga-ui]` click (count it; report depth).

**U27 Start, pause and reset gate the clock** (FAIL). Load the game without input. Read
`performance.now()`, the declared turn path and every `[data-ga-meter]` value twice, 2 s apart:
they must be equal, `data-ga-state` must be `ready`, and no `[data-ga-action]` may start play.
Click `[data-ga-ui=start]`: `data-ga-state` becomes `playing`. Click `[data-ga-ui=pause]`, wait
2 s and read again: the same values must be unchanged and the pause panel visible. Click
`[data-ga-ui=resume]`: play continues without a jump in the meter values. Click
`[data-ga-ui=reset]`: the game returns to `ready` with its starting values. Keyboard: Enter or
Space from `ready` starts, Escape toggles pause, R from `paused` resets. Report which control or
key failed; a game with no state attribute reports NOT_RUN.

**U28 Play is not a choice menu** (FAIL). At the layout sizes, a sampled decision is a choice
menu when two or more enabled moves are all worded buttons (≥ 4 CJK characters or ≥ 8 letters,
no picture inside) stacked in one column or one row of equal boxes. Cards and pictured targets
are objects. FAIL when ≥ 4 decisions were sampled and ≥ 75 % are choice menus.

#### Consequences, risk, limits

**U3 Every action shows its consequence** (FAIL). In every sampled state, each visible non-idle
action has a visible `[data-ga-preview]` descendant (or `aria-describedby` target) whose text
contains a digit or a declared qualitative band (`低|中|高|low|medium|high`). No hover: read it
without moving the pointer, and on `phoneP`.

**U4 Previews are honest** (FAIL). For each visible non-idle action in each sampled state:
```js
const G = window.__GA__, snap = G.snapshot();
const read = () => Object.fromEntries([...document.querySelectorAll('[data-ga-meter]')]
  .map((m) => [m.dataset.gaMeter, m.dataset.gaMeter.split('.').reduce((o, k) => o?.[k], G.state())]));
const before = read(); G.step(id); const after = read(); const lost = G.status() === 'lost'; G.restore(snap);
```
For every meter whose `|after − before| ≥ max(0.5, 2 % of (max − min))`: the action's preview must
have `[data-ga-delta=<key>]` with `|shown − actual| ≤ max(0.5, 5 % |actual|)`, or a range that
contains `actual`. Exempt effects declared random in `flow.md` §7 (then a range or band is
required). This catches "关门谢客" (confidence −30, shown nothing) and the unpriced fire sale.

**U5 Heavy and fatal actions are treated** (FAIL). Using U4's diff, an action is heavy if a
threshold meter moves ≥ 20 % of its range or ≥ 50 % of the remaining distance to its threshold,
fatal if `lost` becomes true. Then: it must carry `data-ga-risk` of at least that class, and a
real click (`page.click`) must either (a) not change `hash()` and reveal a `[data-ga-ui=confirm]`
that, when clicked, commits; or (b) commit and reveal a visible `[data-ga-ui=undo]` that restores
`hash()` exactly. Fatal requires (a). Also FAIL if `data-ga-risk` is on > 30 % of all actions
(confirm fatigue; house rule).

**U6 Limits are disclosed before first use** (FAIL). While playing sampled episodes: after
stepping action A, if no action with A's id prefix (id without a trailing `-\d+`) is legal any
more while `phase()` and the turn counter are unchanged and the idle action was not taken, then
the element of A, **before** the click, must have had `[data-ga-limit]` or text matching
`/\d+\s*\/\s*\d+|还可|剩|仅|left|once|per (day|turn)|每(天|日|回合)/i`. WARN if the button vanished
instead of staying disabled with a reason.

#### State visibility and failure

**U9 Warning before failure** (FAIL). Run ≥ 10 losing episodes (random, idle, misconception
agents, 2 seeds) at real render speed (wait 2 frames after each step). For each loss, find the
meter(s) that crossed `data-ga-threshold` on the `data-ga-fail` side at the losing step. In the
state **before the last player decision**, that meter must have `data-ga-level="danger"` (or
`caution` if the losing step was a confirmed fatal action) and a visible non-colour cue (icon or
text inside the meter changed vs `ok`). Target 100 % of losses. Losses with no meter at all
(e.g. a hidden counter) FAIL outright. This is the "confidence meter without warning" gap.

**U20 Loss cause is named** (FAIL). On every `lost` ending: a visible `[data-ga-cause]` whose text
contains the visible label of the meter found in U9 (label = the meter's own text minus digits).

**U21 Retry is cheap** (FAIL). On each ending, the replay action is visible, in viewport (the
bank-run modal clipped it at 1280×720) and unobstructed; clicking it gives `status()==='playing'`
and an enabled non-idle action within 3 s.

**U12 Non-text contrast** (FAIL). For each `[data-ga-meter]` without a visible number inside
it: the fill vs track colour ≥ 3:1 (read `backgroundColor` of `[data-ga-fill]` and the meter; for
canvas meters sample the screenshot at fill and track centres). Threshold marks vs the track
≥ 3:1. web accessibility criterion 1.4.11.

**U13 No colour-only state** (FAIL). For each meter, capture `ok` and `danger` renders (from
U9 episodes); `innerText` or the set of child `svg/img/[data-icon]` must differ — not only
computed colours. Same for actions with and without `data-ga-risk`. Additionally WARN when, under
`Emulation.setEmulatedVisionDeficiency` (`deuteranopia`, `protanopia`), the danger and normal
button fills have luminance contrast < 1.5:1 (house rule).

#### Layout

**U24 HUD share** (WARN > 30 %, FAIL > 45 %, house rule). At `desk1080` and `desk720`:
`1 − visibleWorldArea / viewportArea`, using visible world area sampled on a grid.

**U14 Text scale 150 % and 200 %** (FAIL). Load with `?textScale=1.5` and `=2` at `desk1080`
and `phoneP`; re-run G4, U8 (panels may scroll vertically inside themselves; the page may not
scroll horizontally) and U3. Confirm the scale applied: median computed `font-size` of visible
text ≥ 1.4× / 1.9× the default run. web accessibility criterion 1.4.4, platform criterion 101.

**U17 Consistency** (WARN; FAIL for the turn button). Across sampled play states at `desk1080`:
the idle action's centre moves ≤ 4 px (FAIL if > 24 px); `[data-ga-hud=status]` elements move
≤ 4 px; actions sharing an id prefix share `font-size`, `height` (±2 px) and `className`.

#### Input and feel

**U15 Keyboard, focus, announcements** (FAIL). Press Tab up to 100 times, recording
`document.activeElement`: the focused set must include every visible enabled action; each focused
action must show a focus indicator (computed `outline-style != none` with width ≥ 2 px, or a
`box-shadow` different from the unfocused one) and be unobstructed (web accessibility criterion 2.4.7, 2.4.11); Enter on
a focused action must change `hash()`. After a step that produces a toast, its text must be
inside an `[aria-live]` or `[role=status|alert]` region (web accessibility criterion 4.1.3). Each action's accessible
name contains its visible label (2.5.3: compare `el.innerText` first line with the computed name
via `page.accessibility.snapshot()` or `aria-label`).

**U16 Pointer cancellation** (FAIL). On a visible action: `page.mouse.move(centre)`,
`page.mouse.down()`, move 200 px outside the element, `page.mouse.up()`; `hash()` must be
unchanged. web accessibility criterion 2.5.2.

**U19 Animation never blocks input** (FAIL). Click action A, wait 50 ms, click a visible enabled
non-idle action B (from the new `legalActions()`); within 300 ms `hash()` must reflect B. A
disabled or input-swallowing overlay during resolve FAILs (confirm steps excepted).

**U10 Reduced motion respected** (FAIL). `page.emulateMedia({ reducedMotion: 'reduce' })` (and
`?reducedMotion=1`); drive the misconception agent into the climax events. (a)
`document.getAnimations()` must contain no running animation whose keyframes change
`transform`, `translate`, `scale`, `rotate`, `left` or `top` on a visible element; (b) global
shake: downscale consecutive frames (CDP `Page.startScreencast` or the world canvas) to 160×90
grey, find the integer shift in [−4, 4]² minimising the sum of absolute differences over the
image; a non-zero best shift on ≥ 3 consecutive frames = shake = FAIL.

**U11 Flash rate** (FAIL). Real speed during the 3 biggest events (drive agents there), capture
frames with CDP `Page.startScreencast` (`everyNthFrame: 1`) with timestamps. Per frame, relative
luminance (the relative-luminance formula) averaged over a 32×18 grid. Per cell, a *flash* is a pair of opposing
changes each ≥ 0.10 where the darker side is < 0.80. Mark cells with > 3 flashes in any 1 s
window; FAIL if marked cells cover ≥ 11.1 % of the viewport at once (341×256 of 1024×768, the web accessibility standard
2.3.1). Separately mark saturated-red transitions (pixels with R/(R+G+B) ≥ 0.8 — the exact
red-flash formula in the accessibility standard’s definition was not verified here). This is an estimate, not a
certified photosensitivity test; screencast frame rates under 60 fps can miss flashes, so also
FAIL any CSS/JS flash effect whose declared period is < 333 ms.

#### Heuristic (WARN only)

**U25 Saliency of the primary action.** t0 screenshot → 1/8 scale → Gaussian blur σ = 1 px at
that scale → per 4×4-pixel tile, |tile luminance − mean of its 5×5 tile neighbourhood| + 0.5 ×
saturation. The primary action's rect (or its world hotspot) must intersect the top 10 % of
tiles. Use the tile check as a proxy for visual grouping, then confirm by eye.

### 4. Threshold summary

| ID | Threshold | Severity | Source |
|----|-----------|----------|--------|
| G1 | ≥ 1 non-idle action visible, enabled, unobstructed at t0 | FAIL | baseline check |
| G2 | ≤ 4 kinds of non-idle action at t0 | FAIL | baseline check; Cowan 2001 (~4 chunks) |
| G3 | median TTFPA ≤ 30 s | FAIL | baseline check; ga-game-design |
| G4 | 0 overlaps | FAIL | baseline check |
| G5 | ≥ 18 px @1080p, ≥ 4.5:1 | FAIL | harness; web accessibility criterion 1.4.3; platform criterion 101 |
| U1 | primary ≥ 44 px, ≥ 3:1 vs surroundings | FAIL/WARN | web accessibility criterion 2.5.5, 1.4.11 |
| U2 | ≤ 7 visible actions anywhere | FAIL | house decision-load rule |
| U3 | preview on 100 % of non-idle actions | FAIL | hud-ui §3 |
| U4 | shown delta within max(0.5, 5 %) | FAIL | hud-ui §3 |
| U5 | heavy ≥ 20 % range → confirm or undo; fatal → confirm | FAIL | house rule; web accessibility criterion 3.3.4 logic |
| U6 | limits shown before first use | FAIL | playtest evidence |
| U9 | 100 % of losses preceded by a danger state | FAIL | hud-ui §6 |
| U10 | no transform motion / shake under reduced motion | FAIL | web accessibility criterion 2.3.3, browser API documentation |
| U11 | ≤ 3 flashes/s over ≥ 11.1 % area | FAIL | web accessibility criterion 2.3.1 |
| U12 | meter fill/track ≥ 3:1 | FAIL | web accessibility criterion 1.4.11 |
| U13 | state differs by more than colour | FAIL | web accessibility criterion 1.4.1, game guidance basic |
| U14 | 0 overlap/overflow at 150 % and 200 % | FAIL | web accessibility criterion 1.4.4, platform criterion 101 |
| U15 | all actions by keyboard, focus visible, live regions | FAIL | web accessibility criterion 2.1.1, 2.4.7, 2.4.11, 4.1.3 |
| U16 | no commit on pointer down | FAIL | web accessibility criterion 2.5.2 |
| U17 | turn button moves ≤ 24 px (WARN > 4 px) | FAIL/WARN | web accessibility criterion 3.2.3/3.2.4 and pointing time |
| U19 | input accepted during resolve within 300 ms | FAIL | game-feel §1 |
| U20 | cause line names the crossed meter | FAIL | ga-game-design |
| U21 | replay visible; playing again ≤ 3 s | FAIL | house rule |
| U22 | ≤ 40 words-equivalent at t0 | WARN/FAIL | house rule; Brysbaert 2019 |
| U23 | hint or highlight after 12 s idle | WARN | house rule |
| U24 | HUD ≤ 30 % (FAIL > 45 %) | WARN/FAIL | house rule; bank-run review |
| U25 | primary in top-10 % salient tiles | WARN | heuristic |
| U26 | every legal action reachable, ≤ 1 UI click deep | FAIL | player-flow §2 |
| U27 | start pauses the clock; pause freezes it; reset returns to ready | FAIL | ux-contract.md; house rule |
| U28 | < 75 % of sampled decisions are a worded choice menu | FAIL | product rule 5 |

### 5. Where they fit

- New suite `ux` in `harness/evaluation/suites.mjs`: G1, G2, U1–U6, U9, U12–U17, U20–U22, U24, U26
  (deterministic, `?fast=1` where possible). U27 ships as the `controls` suite today; it opens the
  game without pressing Start, unlike the other suites.
- New suite `feel`: U10, U11, U19, U23, U25 (real speed, more time).
- Extend `readability` to the phone viewport and sampled states (G5), and run
  `frameMetrics` overlap over the same sample (G4).
- `blind`: read G3 from `playtest.json` and `__GA_LOG__`; P1 if any tester > 60 s.
- Thresholds go into `DEFAULTS.thresholds` in `harness/core/runtime.mjs`. Today a game's `ga.json`
  `thresholds` override the defaults in either direction; for UX thresholds, accept only
  tightening (Principle 3: the builder cannot override code verdicts).


## `design/flow.md` template

Copy the skeleton, fill every section, delete nothing (write "none" with a reason). Keep it
specific: ids, numbers, pixel regions, seconds. The builder builds from it; the checks in
`automated-checks.md` and the reviewer read it.

```markdown
# Flow: <game title>

## 1. Screens and states
<Mermaid stateDiagram-v2 of every screen and play sub-state>

| From | Trigger | To | Player sees | Max wait |
|------|---------|----|-------------|----------|

## 2. Core path
Core loop in one line: <observe → decide → act → world answers → read result>.

| Action (id prefix) | Trigger (click / key) | Clicks | Keys | Pointer travel px @1080p | Options in view | Words before acting | Ack ≤ 100 ms by |
|---|---|---|---|---|---|---|---|

Max options in view at any decision: <n ≤ 7>. Kinds of action at t0 (types, idle excluded): <list, ≤ 4>.

## 3. Information flow
| Moment | Must know | Shown where | Form (world / number / words) | Appears | Disappears |
|---|---|---|---|---|---|

Telegraphs (threat → first visible sign → decisions of warning):
| Threat | First sign | Decisions before it can hurt |
|---|---|---|

## 4. First minute script
| t (s) | On screen | Player does | World answers (≤ 100 ms) | Player learns | If idle 5 / 10 / 20 s |
|---|---|---|---|---|---|
Target time to first purposeful action: <s ≤ 30>. Words on the t0 screen: <n ≤ 40>.

## 5. First five minutes
| Beat id (levels.json) | Minute | New concepts (≤ 2) | First safe encounter | First real test | Goal line shown |
|---|---|---|---|---|---|

## 6. HUD spec
| Element | Tier (1/2/3) | Data (state key) | Format | Threshold / warning rule | Diegetic twin | Position: 16:9 / 4:3 / phone P / phone L |
|---|---|---|---|---|---|---|

## 7. Action catalogue
| Id prefix | Label | Preview line (exact text pattern) | Class (routine/heavy/fatal) | Confirm or undo | Limit and how shown | Key | Disabled reason text |
|---|---|---|---|---|---|---|---|

## 8. Feel spec
| Event | Rank | Visual (anticipation / impact / settle) | Sound | Shake px | Hit-stop ms | Duration | Reduced-motion variant |
|---|---|---|---|---|---|---|---|

## 9. Layouts
For each of 21:9, 16:9, 4:3, phone portrait, phone landscape: grid areas, world share,
panel width, where tier 1 sits, what scrolls (only inside panels), safe-area handling.

## 10. Accessibility
Settings offered, defaults, keyboard map, colour pairs used for states and their non-colour
cue, web and game accessibility requirements not met and why.

## 11. DOM contract
Every `data-ga-*` attribute this game sets (automated-checks.md §1), by element.

## 12. Assumptions and open questions
```

### Worked excerpt (illustration, based on the archived bank-run prototype)

This shows the level of detail expected. Rule numbers are taken from the bank-run round-2
review and playtest; layout values are illustrative, not measured.

#### 4. First minute script (excerpt)

| t (s) | On screen | Player does | World answers | Player learns | If idle 5 / 10 / 20 s |
|---|---|---|---|---|---|
| 0 | lobby at night-blue dusk, one depositor walking to the counter (only moving thing); goal line "撑过 12 天，资本到 50"; meters 金库 / 存款 / 资本 / 信心; one button `收下存款 · 金库 +10` | — | — | where the counter and vault are | pulse the button / prompt "收下这笔存款" next to it / hand pointer |
| ~5 | same | clicks `收下存款` | coins arc into the vault, `金库 +10` chip, vault shelf fills, soft coin sound | deposits fill the vault | — |
| ~8 | borrower walks in; card with 3 clue chips; `批准贷款 · 金库 −10 · 每晚 +1.1` and `婉拒` | reads chips | — | loans take cash out of the vault | prompt anchored to the card after 10 s |
| ~15 | — | approves | coins leave the vault, a loan card pins to the board | the vault can empty | — |
| ~20 | reserve line appears on the vault meter with its number, once, with a 1-line note | — | line pulses once (static under reduced motion) | there is a line to keep | — |

#### 7. Action catalogue (excerpt)

| Id prefix | Label | Preview line | Class | Confirm / undo | Limit | Key |
|---|---|---|---|---|---|---|
| `serve` | 付款 | `金库 −{amt} · 信心 +{c}` | routine | — | — | Space |
| `borrow-cb` | 向中央银行借 {amt} | `金库 +{amt} · 每晚利息 6 % · 信心 −12（柜台缺钱已被看见）` | heavy | undo this turn | cap shown: `最多还能借 {cap}` | B |
| `sell-bond` | 折价卖出债券 | `金库 +{0.8×v} · 资本 −{0.2×v}` | heavy | undo this turn | — | — |
| `close-doors` | 关门谢客 | `⚠ 信心 −30 · 门外人群变大` | fatal when 信心 ≤ 30, else heavy | confirm in place, 3 s | — | — |
| `end-day` | 打烊 | `还有 {n} 人没办完 · 信心 −{k}` when n > 0 | heavy when n > 0 | confirm in place | — | Enter |
| `rate-up` | 提高利率 | `每晚 {r}%（约 {cost}）` | routine | — | `今天还可 1 次` | ↑ |

(The `borrow-cb` row shows a design problem the review found: the K4:follow action costs the
same confidence as a fire sale. A flow.md that has to write the preview line exposes it.)

#### 6. HUD spec (excerpt)

| Element | Tier | Data | Format | Warning rule | Diegetic twin | Phone portrait |
|---|---|---|---|---|---|---|
| 信心 | 2 → 1 in warning | `confidence` | `信心 33 / 100 ▼9`, bar with mark at the panic level | caution ≤ 40, danger ≤ 25 or when the next unserved customer would cross it | window crowd size, faces | top status row, never scrolls |
| 金库 | 2 → 1 in warning | `vault` | `金库 31 · 储备线 25`, shelf fill | caution < 1.5× line, danger < line | shelves emptying | top status row |


## Game feel and juice

Game feel is the player's sense that their input does something, now, with weight. "Juice"
is the extra feedback that makes an action satisfying. In Jonasson & Purho's *Juice It or Lose
It* (the developer conference 2012) a plain game is made satisfying live on stage with small tricks (particles,
reactions). In the *Art of Screenshake* talk (Nijman, Control Conference, Amsterdam, 2013)
a deliberately dull side-scrolling shooter gets 30 small tweaks, e.g. kicking the screen
opposite to the gunfire. The counterweight is
The game-feel talk author's *Don't the live game-feel demonstration* (the developer conference 2014): polish that does not fit the world
(off-palette effects, needless bounce) reduces immersion. Juice must serve readability of
consequences, not decorate.

Feedback makes the consequences of the game's rules unmistakable. Reserve the strongest
effects for events that change play, such as a bank run, a default, or the vault crossing the
reserve line.

### 1. Latency budget

| Limit | Meaning | Source |
|-------|---------|--------|
| **0.1 s** | feels instantaneous; the result itself is enough feedback | Nielsen 1993, after Miller 1968 and Card et al. 1991 |
| **1 s** | flow of thought stays uninterrupted | same |
| **10 s** | attention stays on the task | same |

Targets for Game-Anything (house rules derived from the above):
- **Input acknowledgement ≤ 100 ms** from the click/key to a visible change on the thing
  clicked (pressed state, flash, sound). Aim for the next frame (≤ 16.7 ms at 60 Hz) for
  direct manipulation.
- **World answer starts ≤ 100 ms**; its animation may run longer but **never blocks input**:
  the state is already final (rules are instant, the view animates toward state), so a new
  click fast-forwards the old animation.
- **Turn resolution ≤ 1 s** of mandatory watching; longer sequences (night summary) are
  skippable by the next action.
- Precision and deadline decide how sensitive an action is to delay (Claypool & Claypool 2006:
  a sniper shot vs moving troops). Turn-based choices tolerate a slower world answer, but the
  acknowledgement still has to be instant.
- Show pressed state on pointer down; commit on pointer up (web accessibility criterion 2.5.2).

### 2. Anticipation → impact → settle

Animation principles (anticipation, follow-through, slow in/slow out: Thomas & Johnston,
*the animation handbook*, 1981, ch. 3 "The Principles of Animation"). Each meaningful event has
three phases:

| Phase | Purpose | Duration (house defaults, 60 fps) |
|-------|---------|-----------------------------------|
| **Anticipation** | tells the player something is coming; for world events (a crowd gathering, a loan card trembling before default), not for the player's own input | 100–300 ms, or a whole turn as a telegraph |
| **Impact** | the moment of change: peak scale/flash/shake/sound, the number delta appears | 1–3 frames to peak; delta chip appears at once |
| **Settle** | returns to rest so the new state is readable: ease-out, small overshoot (5–10 %), particles fade | 150–400 ms |

Never put anticipation between the player's click and the acknowledgement: that is latency.
The acknowledgement is immediate; anticipation belongs to consequences the world produces.

Numbers: tween a counter over 300–600 ms, but show the signed delta chip (`−15`) at once so the
result is readable instantly, and in `?fast=1` jump straight to the value.

### 3. Screenshake

- **Scale with importance**: none on routine actions; small (2–4 px at 1080p) on notable
  events; ≤ 12 px for the biggest (house rule). Duration 100–300 ms with decay.
- **Smooth, not white noise**: drive offsets from smooth noise or damped sine, translation plus
  ≤ 1° rotation; random per-frame jitter reads as a glitch.
- **Shake the world, not the text.** HUD, buttons and numbers stay still so they remain
  readable and clickable.
- **Directional**: kick away from the impact source when there is one.
- **Off under reduced motion** and behind an in-game setting (game guidance intermediate: "Provide an
  option to turn off / hide background movement"; web accessibility criterion 2.3.3 Animation from Interactions).
- Camera-juice math for shake and smoothing is covered by Eiserloh's *Juicing Your Cameras
  With Math* (GDC 2016); the talk's internal details were not verified here.

### 4. Hit-stop (freeze frames)

A brief freeze at impact that sells weight. Sakurai describes it as the pause that emphasises a
hit's power ("both parties momentarily freeze"), with a cap so it never grows without limit
(Famitsu column vol. 490, 2015, English translation by Source Gaming). Reference values from Smash Bros. (SSBWiki): Smash 4 hitlag
`⌊(d·0.3846 + 5)⌋` frames → ~8 frames (133 ms) for a 10 % hit; Ultimate `⌊(d·0.65 + 6)⌋` → ~12
frames (200 ms); cap 30 frames.

For browser learning games, reserve 50–120 ms for the 1–3 most consequential event types.
Freeze the world view only. Input stays live, a click can end the freeze, and `step` never waits.
Use a single presentation-clock deadline for the active stop. When impacts overlap, extend it
to the later deadline so an earlier expiry cannot release the newer stop. Drive shake decay and
HUD tweens with elapsed time so they can complete while the scene holds.

### 5. Flashing and photosensitivity

- **≤ 3 flashes in any 1-second period** (web accessibility criterion 2.3.1, Level A), unless the flash is below the
  general and red flash thresholds.
- A *general flash* is a pair of opposing changes in relative luminance of ≥ 10 % of the
  maximum where the darker image is below 0.80; a *red flash* involves a saturated red.
- Area threshold: concurrent flashing area under 0.006 sr (≈ 25 % of a 10° visual field); the web accessibility standard
  approximates it as a 341×256 px rectangle on a 1024×768 screen, i.e. ~11 % of screen area.
- Practice: damage or alarm signals are vignettes or edge glows with ≥ 100 ms ramps, not full
  screen on/off; avoid saturated red full-screen pulses; avoid high-contrast stripes and
  repetitive patterns (game guidance basic: "Avoid flickering images and repetitive patterns").

### 6. Sound

- Every player action has a short acknowledgement sound; success and failure sound different;
  each key event has a distinct sound (game guidance intermediate).
- No information by sound alone (game guidance basic); every sound cue has a visual twin.
- Separate volume for effects and music, plus mute (game guidance basic); remember the settings (game guidance
  basic: "Ensure that all settings are saved/remembered").
- Start or resume the `AudioContext` on the first gesture (ga-build trap).
- Repeated sounds: vary pitch/sample slightly to avoid fatigue (house practice); cap
  simultaneous voices; duck music under important cues.

### 7. Easing and timing

Use the standard easing equations to shape acceleration and deceleration. The cited 2002 motion and tweening chapter (ch. 7) derives the curves.

| Motion | Curve | Duration (house defaults) |
|--------|-------|---------------------------|
| Response to input (press, pop-in) | ease-out (fast start reads as responsive) | 80–150 ms |
| Element entering | ease-out, optional small overshoot / spring | 150–250 ms |
| Element leaving | ease-in | 100–200 ms |
| Moving between two places (coin to vault) | ease-in-out, arc path | 250–600 ms, scaled by distance |
| Panel / sheet | ease-out | 200–300 ms |
| Scene change | crossfade | 300–500 ms |

Linear only for things that represent time (progress bars, timers). Use elapsed time, not frame
counts, so background tabs and slow machines stay correct (ga-build).

### 8. Juice budget and the reduced-motion map

In `flow.md` §8, assign each game event a tier and identify the spot in the scene where its
consequence should read. Start with two or three feedback channels and tune by watching actual
play. These browser-game starting values combine the existing harness budgets with the peer
feedback tiers. Effect duration runs from the first visible answer through settling. Shake
amplitudes are measured at 1080p.

| Tier | Example | Duration | Hit-stop | World shake | Particles | Sound | Number pop |
|------|---------|----------|----------|-------------|-----------|-------|------------|
| Small | A customer hands over a deposit | 80–150 ms | 0 ms | 0 px | 0–4 at the contact point | One soft clink | Show the signed change immediately when useful |
| Medium | The vault drops below reserve | 150–300 ms | 0 ms by default, 50–60 ms for a major impact | 0–4 px for 100–180 ms | 6–12 local sparks or dust motes | A distinct cue for the resulting state | Show the signed change immediately and ease the counter toward its new value over 300–600 ms |
| Large | The run peaks and the bank shutters | 250–600 ms for the impact and settle | 100–120 ms | 6–12 px for 150–300 ms | 20–40 in a short, scene-local burst | A signature cue with room in the mix | Show the signed change immediately when it matters and leave the final value readable |

Place the primary cue on the affected object. For example, let the reserve bar physically
unlatch before the crowd reacts, then use the HUD to show the amount. Give failure a silhouette
or composition of its own. Pair alarm colour with shape, pose or movement. Pool particles and
cap simultaneous bursts so a busy scene stays readable.

Reduced motion (`prefers-reduced-motion: reduce` or the in-game toggle, browser API documentation):

| Effect | Reduced variant |
|--------|-----------------|
| shake, parallax, zoom punches | off |
| moving tweens (coin arcs, sliding panels) | crossfade or instant |
| pulsing highlights | static outline + icon |
| hit-stop | keep (no motion) or off |
| flashes | slow fade |

Scaling and panning large objects are typical vestibular triggers (browser API documentation); opacity changes are
not motion animation under web accessibility criterion 2.3.3.

### 9. Check the graybox with the text hidden

Build the true core loop with placeholder art and reach both endings before producing final
assets. Turn off DOM and SVG lettering while you play. Use value and distinct silhouettes to
identify the actor, target, interactable objects and hazards at play size. Record the nearest
reference game and the difference in your core interaction. Use the reference to check clarity
and pacing, and draw your own objects and layout.

- Capture the target with and without its control mark. For a transparent hotspot on a DOM or
  SVG prop, `data-ga-world-object` on the prop lets the verifier isolate its pixels. For a
  canvas sprite, mark the sprite-aligned hotspot with `data-ga-world-object` so the verifier
  can check for local contrast through the hotspot. Put both inside `data-ga-world`.
- Capture the same starting scene with an action and without input. Look for an action-dependent
  change in the world. Use `data-ga-hud` on the HUD bands so the comparison can exclude them.
  The automated no-text check allows up to 300 ms for that evidence. Keep the 100 ms design
  target in §1.
- Compare settled win and loss frames from the same seed. Check both can also be told apart
  by silhouette or composition by someone who has never seen the rules.
- Fire two impacts 30 ms apart. Verify that motion settles, the second stop completes, and
  another purposeful input works during the freeze. Check a paused or stuck screen by
  comparing it against equivalent play without input.


## HUD and UI

### Review the moment before commitment

Pause a replay before a player routes a parcel to the wrong belt. The rejection cause should be
visible at the belt, the remaining queue at the loading point and the next action on its object.
At phone size, check that a long locale string leaves the parcel and target visible. Send the
same input from keyboard and touch and compare the action ID.

### 1. Information hierarchy

Three tiers. Every HUD element gets one in `flow.md` §6.

| Tier | Contains | Visual weight | Where |
|------|----------|---------------|-------|
| **1 – act now** | the decision in front of the player, its actions with previews, any meter in warning | largest type (≥ 1.33× body), highest contrast, the only motion | next to the object of the decision, centre-low of the attention area |
| **2 – status** | resources, meters not in warning, turn/day, goal line | body size, steady | one stable strip (top or side); never moves |
| **3 – reference** | log, ledger, rule notes, settings | smaller (still ≥ 18 px at 1080p), lower contrast allowed down to 4.5:1 | collapsible, one click away |

House rules: at most 3 text sizes plus one display size per screen; HUD panels take ≤ 30 % of a
16:9 screen in play (the bank-run review measured ~40 % of 1280×720 as text panels and called the
game "tidy, not refined"); the world stays the largest region on every layout, phones included.
A meter moves from tier 2 to tier 1 when it enters warning, not before.

Verify with the blur test (player-flow §3): blurred, tier 1 must still stand out.

### 2. Where the UI lives: diegetic, non-diegetic, spatial, meta

Fagerholt & Lorentzon (2009) classify game UI by two questions, is it part of the fiction and
is it in the game space:

| Type | In fiction | In space | Example |
|------|-----------|----------|---------|
| Diegetic | yes | yes | vault shelves emptying, a crowd at the window, a "暂停营业" sign |
| Non-diegetic | no | no | the classic HUD bar, numbers, buttons |
| Spatial | no | yes | an outline on a selectable customer, a reach overlay on tiles |
| Meta | yes | no | a newspaper headline banner over the screen, blood on the screen edge |

For learning games use them in pairs: **diegetic first, non-diegetic for the exact value.** The
world shows the bank run (crowd, faces), the meter shows confidence 33/100 with its threshold.
Diegetic alone is ambiguous; numbers alone do not teach (ga-game-design: world first, numbers
second, words last).

### 3. Preview of consequences (feedforward)

The cost of an action is shown **on the action, before the click, without hover**: touch has no
hover, and a blind tester who has to hover to find costs reports them as hidden.

Button anatomy (two lines):

```
[ 关门谢客 ]                      ← verb + object
  信心 −30 · 门外人群变多 ⚠        ← the deltas on visible meters, then the main world effect
```

- Deltas use the same names and icons as the meters they change, with sign and number:
  `现金 +8 · 资本 −2`. Uncertain outcomes show a range or a band: `资本 −5…−20`,
  `违约风险 高 (约 55 %)`.
- Limits are part of the preview: `今天还可 1 次`, `1/1`. Never let the player discover a limit
  by the button vanishing (bank-run: bonds and rate changes).
- Delayed effects are previews too: `每晚利息 −9.1`.
- **Ghost preview on the meter**: on hover/focus/press of an action, the affected meter draws
  the after-value as a hatched segment. Desktop bonus; the text preview is the requirement.
- **Honesty**: for deterministic immediate effects, the shown number equals what `step` applies
  (checked by snapshot → step → diff → restore; see automated-checks U3).
- Keep labels short: verb first; the preview line ≤ 3 items.

### 4. Heavy, fatal and irreversible actions

Classify every action in the action catalogue (`flow.md` §7):

| Class | Definition (house rule) | Required treatment |
|-------|-------------------------|--------------------|
| **routine** | small or easily reversed effects | 1 click, no confirm (confirming routine actions trains players to click through confirms) |
| **heavy** | moves a meter that can end the game by ≥ 20 % of its range, or ≥ 50 % of the remaining distance to its threshold, or spends a once-per-turn resource | cost on the button + danger signifier (icon and colour) + **either** confirm-in-place (the button becomes "确认？信心 −30" for 3 s; second click commits) **or** undo until the end of the turn |
| **fatal** | can end the run immediately or makes the loss certain | always confirm, stating the outcome in words ("这会让信心归零，银行倒闭"); focus starts on the safe choice; Enter does not confirm by default |
| **meta-irreversible** | restart, abandon run, reset settings, delete progress | confirm dialog with what will be lost; follows web accessibility criterion 3.3.4 logic (reversible, checked, or confirmed) |

Rules:
- **Undo beats confirm** for learning games: experimentation is how players learn. The Game
  API's `snapshot()`/`restore()` make a per-turn undo cheap. If undo would break the lesson
  (the point is that you cannot take back a bank run), say so on the button instead.
- Never place heavy/fatal actions adjacent (< 8 px) to a routine one, or where a routine one sat
  a moment ago (player-flow §2).
- Commit on pointer **up**, not down (web accessibility criterion 2.5.2), so a slip can be dragged off and aborted.
- Confirm dialogs name the action as a verb ("关门", "取消") — never "OK / Cancel" alone.

### 5. Error prevention and recovery

Prevent mistakes before a player commits.
- **Constraints**: impossible actions are disabled with the reason, not hidden.
- **Good defaults**: the safe, common choice is the default focus.
- **Forcing order**: the end-of-turn button warns if something consequential is pending
  ("打烊（3 人没办完，信心 −15）") — the bank-run tester lost on exactly this button.

Recovery (heuristic 9):
- Every bad outcome shows **what happened, why (the rule), and the decision that caused it**,
  at the moment it happens, in the world first.
- A loss costs ≤ 1 click and ≤ 3 s to retry (house rule); the end screen shows what would have
  helped, in one line.
- Partial recovery paths exist before total failure (the central bank before the doors close).

### 6. State visibility: meters, thresholds, warnings

A meter that can end the game shows:

1. **Value as a number** and **its scale** (`信心 33 / 100`).
2. **The threshold** where things go wrong, drawn on the bar, with the number (`储备线 25`).
3. **Trend**: the change since last turn (`▼ 9`) and, when known, the forecast (`明晚 −9.1`).
4. **Warning states**, at least two:
   - *caution*: within 25 % of the range from the threshold, or within two turns at the current
     trend (house rule);
   - *danger*: the next likely event or one more routine action crosses it.
   Warnings use redundant channels: colour **and** icon **and** text (`⚠ 信心危险`), plus a sound
   on entering the state; motion (pulse) only if reduced motion is off.
5. **Warning before failure**: the player must see the danger state at least one decision
   before the run can be lost through it. A fail that skips straight from "fine" to "lost" is a
   P1 (the player cannot tell why they lost from the screen).

No hidden timers, hidden counters or hidden limits that decide outcomes. If something counts
down, it is on screen.

Meters must also meet web accessibility criterion 1.4.11: fill vs track ≥ 3:1, unless the value is also shown as text.

### 7. Consistency

- One verb = one label = one icon everywhere (web accessibility criterion 3.2.4 Consistent Identification).
- Persistent controls keep their position across turns (web accessibility criterion 3.2.3 spirit; also motor memory).
- Colour semantics are global: one hue family for positive/safe, one for danger, one for
  "interactive". Danger colour is never decoration.
- The same kind of event always produces the same kind of feedback (sound, motion) — distinct
  sounds per key event (game guidance intermediate).
- Numbers keep one format (decimals, units) across HUD, previews and ledgers, so they can be
  compared and they reconcile (the bank-run end-screen totals did not reconcile with capital).

### 8. Layout grid

- Base unit 8 px (4 px for tight spacing) — house convention; spacing, paddings and sizes are
  multiples.
- Safe margins: ≥ 16 px on phones, ≥ 24 px on desktop; respect `env(safe-area-inset-*)` on
  notched phones (browser API documentation) with `viewport-fit=cover`.
- Fixed regions, each with a declared owner: **world**, **status strip** (tier 2), **decision
  panel** (tier 1), **reference** (tier 3), **toast lane** (never over world focus or decision
  panel).
- Content never pushes the status strip: a growing card (three clue chips) scrolls inside its
  own region or wraps, it does not overlap the header (bank-run 390×844).
- Use CSS grid with named areas per layout; size type with `clamp()`; use `dvh` rather than
  `vh` on mobile.

### 9. Responsive layouts

Design by aspect class, then check at concrete sizes. Required test sizes (CSS px):
`2560×1080` (21:9), `1920×1080` and `1280×720` (16:9), `1440×900` (16:10), `1024×768` (4:3),
`390×844` (phone portrait), `844×390` (phone landscape), `360×640` (small Android, smoke test).

| Class | Layout | Rules |
|-------|--------|-------|
| 21:9 (aspect ≥ 2.1) | world widens; HUD stays inside a central 16:9 safe column, or pins to the column's edges | do not stretch panels to the far corners; eyes and pointer travel too far |
| 16:9 / 16:10 | world left 65–70 %, decision panel right 30–35 %, status strip top | no page scroll |
| 4:3 | panel narrower (≥ 320 px) or moves below the world; world ≥ 55 % of the height | check that previews still fit on buttons |
| Phone portrait | world top 40–55 % of height, status strip above it in one row, decision sheet below in the thumb area, actions full width | world is drawn (bank-run drew no lobby at 390×844); critical meters always visible; sheet scrolls internally if needed, the status strip never scrolls away |
| Phone landscape | world left, compact panel right; status as one line over the world | height is the constraint: one-line previews, no tall modals |

Every layout: modals fit in the viewport with their primary button visible; no horizontal page
overflow; nothing critical hidden behind scroll. Text ≥ 18 px at 1080p desktop; on phones body
text ≥ 16 CSS px. The cited platform defaults to 17 pt for body text and sets an 11 pt minimum.

web accessibility criterion 1.4.10 Reflow names games among content that may need two-dimensional layout, so a
game may letterbox the world — but its UI text and controls still must not need horizontal
scrolling at 320 CSS px width.

### 10. Touch and pointer targets

- **≥ 44×44 CSS px** for every action target (web accessibility criterion 2.5.5 Target Size (Enhanced), AAA. The cited platform’s
  default control size is 44×44 pt). Hard floor 24×24 CSS px with spacing (web accessibility criterion 2.5.8, AA).
- **Spacing ≥ 8 px** between adjacent targets (Android accessibility guidance: 48 dp targets separated by
  8 dp; the cited platform suggests ~12 pt padding around bezelled controls, ~24 pt around bezel-less ones).
- The visible graphic may be smaller than the hit area; the hit area is what is measured.
- **No hover-only information**, no hold-only or drag-only actions (web accessibility criterion 2.5.7; game guidance intermediate
  "Avoid / provide alternatives to requiring buttons to be held down").
- Canvas hotspots are real elements (`[data-ga-action]`) sized to the same rules.
- Keep targets still while the player aims (game guidance intermediate: make accuracy-requiring elements
  stationary); do not animate the position of buttons in play.


## Onboarding

Let the player discover what they can do, why it matters, and what goes wrong through play.
Write it as a script in `design/flow.md` §4–5 and measure it in every playtest.
The first-minute kit runs the same steps from JSON and attaches guidance to
DOM, `phaser` or 3D renderer objects.

### The first two actions

1. Write one goal line in the player's words, such as “Get the cargo boat past the gate.”
   Show it on the first interactive screen and mark it with `data-ga-goal`.
2. Put one action prompt by the object that will change. Mark it with
   `data-ga-prompt="<action ID>"`, close to an enabled `data-ga-action="<action ID>"`.
   Both the prompt and the action label should say what the player can do. If the label is
   rendered beside the control, link it with `data-ga-label-for="<action ID>"`.
3. A real click changes the game state. Name the consequence next to the object and make
   it visible in the world. Mark the live line with `data-ga-confirmed="<first action ID>"`.
4. Replace the first prompt with one follow-up cue that names the next goal, not the next
   correct click. Either change the `data-ga-goal` line to the next goal (“Now light the
   lane-2 mark.”), or put a `data-ga-prompt` at a choice: its value may be an action type
   (`data-ga-prompt="probe"`) placed near any action of that type. Keep the consequence
   visible alongside the cue long enough to read both. Complete the sequence within 60 seconds
   and use the same action IDs in both locales. Record the first ID in
   `ga.json.onboarding.firstAction`.
5. After the teach beat, stop guiding moves. No permanent marker on the next correct target,
   and no free hint that names the next move. A hint costs something the player can see (a
   move, time, score) and a setting turns it off.

The browser checks the opening at the game's declared viewport in both locales. It follows the
first prompt and the follow-up cue, samples the first minute of that path and compares an idle
run: neither the confirmation nor the follow-up cue may appear without the player's action. It checks visible
text of at least 12 CSS px and verifies that each prompt is within 96 CSS px of an on-screen
click point. Use the `readability` and `i18n` checks for contrast and responsive layouts.
The `notext` suite temporarily hides text as a separate pressure test. Normal play still
requires readable labels on sampled non-idle controls, including controls with icons.

### First-look test

Run `ga verify <dir> --only onboarding,copy,firstlook`. A fresh model CLI session gets just
one screenshot and a short question sheet. The first screenshot asks what the game is about,
what the goal is and what to click first. A separate session gets the screenshot after the
click and answers what just happened and what to do next. Repeat in both languages. The
five seconds describe the intended glance. The model's wall-clock response time can include
service latency. A human check uses a five-second glance, then asks the same questions without
naming the controls or showing the second screenshot first.

In `ga.json.firstlook`, add a `zh-CN` and an `en` key, each with the fields `about`, `goal`,
`firstAction`, `confirmed` and `nextAction`. Each field takes one to eight short accepted
phrases in that language. For example, `firstAction` can accept “Raise the gate” and
“Raise the gate button,” and `confirmed` can accept “The gate is up” and “The gate opened.”
Use only equivalent answers a newcomer could give from the image. Freeze these phrases before
review, and keep them out of the playable directory and the review prompt. The verifier
compares whole phrases after punctuation, spacing and case normalization. All answers must
match. A click answer may include “Click … button” or “点击…按钮” around the control name.
Review failures name the missed question. A host that produces no verdict leaves the
gate pending. Run a local, signed-in `codex` session. Set `GA_FIRSTLOOK_MODEL` or
`GA_FIRSTLOOK_SERVICE_TIER` to select the host's model or service tier when needed. The
suite sends the capture to that host and saves screenshots under the run's QA shots directory.

### The three windows

| Window | The player must have... | Fails if... |
|--------|-------------------------|-------------|
| **0–3 s** | seen a meaningful first frame: the world, the one thing to act on, the goal line | logo walls, a blank canvas, a text wall, a settings screen |
| **t0** (first interactive frame) | one obvious, enabled, unobstructed non-idle action, and at most 4 actions in view | the only enabled control is "Next"/"OK"/"End turn" |
| **≤ 30 s** | done the core action on purpose and seen the world answer it | time to first purposeful action > 30 s for a blind first-timer (bank-run round 2: 40 s) |
| **≤ 60 s** | closed the core loop once (observe → decide → act → world answers → read result), knows the goal and the one meter that can end the game | the player cannot say what they are trying to do, or what is dangerous |
| **≤ 5 min** | used every core verb (≤ 2 new per beat), met the first threat in a safe, telegraphed form, and seen one knowledge rule bite in the world | a verb or a limit is first discovered by failing at it (bank-run: "once per day" limits) |

The design already requires "act on purpose within 30 seconds, with at most two controls
introduced" (ga-game-design). This file says how.

### Teach by doing

- **Show → try safely → prove it.** Introduce one ability at a time; let the player try it
  where it cannot hurt; then present a situation that needs it .
- **The first situation has one sensible answer.** Bank-run day 1: a depositor, one button
  "收下存款". The point of the first action is to learn the verb and see the answer, not to
  test judgement.
- **The second situation introduces the first real trade-off** with its cost on the button.
- **The first failure risk arrives telegraphed and survivable**: the warning shows, the
  player has a turn to react, and a mistake costs part of a meter, not the run.
- **Learning through play** is the design philosophy Miyamoto describes for World 1-1: the
  level is built so the player understands "gradually and naturally"; the first enemy is the
  one you can defeat by the move you already know.
- **Safe space to experiment.** The bank-run tester pressed "关门谢客" "as an experiment" and it
  decided the game. Players experiment; make experiments cheap: preview, undo within the turn
  (the Game API's `snapshot`/`restore` make this free), or a practice day. game guidance intermediate:
  "Include a means of practicing without failure".

### Affordances and signifiers (Norman)

From *The Design of Everyday Things* (Norman, revised 2013, ch. 1–2):
- **Affordance**: what an object lets you do. **Signifier**: the perceivable sign of where and
  how to act. On a screen almost everything is a signifier problem: a canvas sprite affords a
  click only if the code made it a hotspot, and the player knows only if something signals it.
- **Discoverability, feedback, conceptual model, mapping, constraints** are the other levers.
- **Gulf of execution** (how do I do what I want?) and **gulf of evaluation** (did it work, what
  happened?) are the two gaps to close: signifiers and previews close the first, immediate
  feedback and cause lines close the second.

Applied to a web game:

| Element | Signifiers it needs |
|---------|---------------------|
| DOM button | raised/filled shape, `cursor: pointer`, hover and pressed states, visible focus ring, verb label |
| Canvas hotspot | hover outline or glow; idle pulse when it is the thing to do; cursor change; the same hotspot is a `[data-ga-action]` element |
| Draggable/sliding thing | do not rely on drag; give buttons (web accessibility criterion 2.5.7) |
| Disabled action | stays in place, greyed, with the reason ("金库不够：还差 6") rather than vanishing |
| Limited action | uses left on the face ("今天还可 1 次") before the first use |
| Dangerous action | danger style **plus** an icon and the cost in words, never colour alone |
| Meter | number, limit, threshold mark; see hud-ui §6 |

Mapping: controls sit next to what they control; a rate dial goes up/right for "more"; the
order of buttons follows the order of the decision (look → choose → commit).

### Progressive disclosure

Show what is needed now; reveal the rest when it becomes useful (NN/g, Nielsen 2006: put
everything frequently needed on the initial display, keep it short, make the path to the rest
obvious, ≤ 2 levels).

- Unlock controls with the beat that needs them (`design/levels.json` `newConcepts`, ≤ 2 per beat).
- Hidden is not the same as undiscoverable: if a later tool matters for planning now (the
  central bank as a lender of last resort), show it locked with when/why it opens.
- Advanced detail (formula, full ledger) sits one click away, never in the way.

### Tutorials that do not block

- **Never freeze the game behind text.** No "Next, Next, Next" modals. game guidance basic: "Allow
  players to progress through text prompts at their own pace"; "Include interactive tutorials".
- **Anchor the prompt to the object**, next to the action it refers to, as a verb + object
  ("收下这笔存款"): ≤ 12 English words / ≤ 20 CJK characters (house rule).
- **Dismiss by doing.** The prompt goes away when the player performs the action, not by an OK
  button.
- **One instruction at a time.** Two prompts on screen = neither is read.
- **Escalate only when the player stalls** (house rule, tune with playtests): after the first
  two prompted actions, 5 s idle at a decision with an obvious action → pulse the primary action;
  10 s → show the anchored prompt;
  20 s → point at it (arrow/hand). Reset on any input. Never escalate during reading of an event.
- **Skippable and replayable.** A returning player skips; anyone can reopen the controls and
  the current goal (game guidance intermediate: "Indicate / allow reminder of controls", "...of current
  objectives during gameplay").
- **Contextual help at the moment of need**, e.g. the first time the vault drops under the
  reserve line, a one-line note anchored to the line, once (game guidance intermediate: "Include contextual
  in-game help / guidance / tips").

### Measuring time to first purposeful action (TTFPA)

**Definition.** Seconds from the first interactive frame (Game API ready and first frame drawn)
to the first non-idle action that the player **chose with an intention they can state** ("I took
the deposit to get cash in the vault"). Clicks made "to see what it does" are exploration and do
not count, but log them (exploration that has consequences is a design smell, see above).

**Instrument it.**
- Log every `[data-ga-action]` click with a timestamp relative to the first interactive frame,
  outside the rules (proposed: the kernel records `{t, id}` into `window.__GA_LOG__`; the
  blind pack saves it). Rules stay deterministic; the log is view-side.
- The blind tester writes the intention at each early decision (PLAYTEST.md already asks for
  "the first moment you did something on purpose, and how long it took").
- Human tests: think-aloud; mark the moment of the first stated intention.

**Thresholds.** Median TTFPA ≤ 30 s over testers; any tester > 60 s or giving up = P1 (cannot
work out what to do). Also record: first-minute confusion events (≥ 5 s without input while
saying they do not know what to do) — target 0; and words on the t0 screen excluding button
labels — target ≤ 40 English words or ≤ 80 CJK characters (house rule; at ~4 words/s that is
≤ 10 s of reading).

**Diagnose a slow TTFPA** by where the time went: reading (too much text) → cut; searching
(cannot find the action) → spatial flow and signifiers; hesitating (fear of consequences) →
preview and undo; waiting (intro animation) → let input in at once.

### Compare first and returning play

Compare a cold start with a returning player. Mark when the world becomes legible, when input is accepted, when the player attempts a purposeful action and when the game acknowledges it. A long gap before pressing can indicate uncertainty or deliberate planning. Ask what they were deciding.

Try the opening without instructions once. Keep controls legible during the normal run. Observe whether a silent idle run accidentally triggers the same completion cue as a deliberate attempt. If it does, a player may never discover the action.

Time the first intentional input from the first interactive frame. Count skipped intros separately. Compare the shortest and longest cases. A player hunting for a clickable area may need a signifier, a player afraid to risk a precious resource may need a preview, and a player tapping through an animation may need earlier input handling. Shorter reading time alone does not show greater comprehension.


## Player flow (动线)

Four flows, each designed on purpose and written into `design/flow.md`:

1. **Screen flow**: which screens and states exist and how the player moves between them.
2. **Interaction flow**: the physical cost of the core loop (clicks, keys, pointer travel, choices).
3. **Spatial flow**: how the eye (and the avatar, if any) is led through the space.
4. **Information flow**: what the player must know at each moment, and where it is.

---

### 1. Screen flow and state diagram

#### Inventory

List every screen, then every state inside the play screen. A learning game in a browser
usually has:

| State | Entered by | Must show | Exits |
|-------|------------|-----------|-------|
| `boot` | page load | first meaningful frame within 1 s of load (a static scene, not a spinner) | `play` automatically |
| `title` (optional) | boot | title, one "Start" button that is also the default key (Enter/Space) | `play` |
| `play.await` | any resolve finishes | goal, options with costs, meters | `play.resolve`, `pause` |
| `play.resolve` | an action | the world answering (motion, sound, number deltas) | `play.await`, `play.event`, `summary`, `ending` |
| `play.event` | rule-driven interrupt (rumour, run, default) | what happened, why it matters, what the player can do | `play.await` |
| `play.confirm` | heavy/fatal action (see hud-ui §4) | the consequence in numbers, safe option focused | back to `play.await`, or `play.resolve` |
| `summary` | end of turn/day/beat | what changed and why (ledger), next goal | `play.await` |
| `ending.won` / `ending.lost` | `status()` changes | cause line, the moment it went wrong, what would have helped, replay | `play` (new run) |
| `pause` / `settings` | Esc, a gear button | resume, text size, motion, sound, controls | previous state |

Skip `title` unless the person asked for one: the game accessibility guidance (basic) ask that
the game can be started "without the need to navigate through multiple levels of menus".

#### Rules for the diagram

- **Every state has an exit**, reachable by keyboard and by touch. No dead ends, no soft locks
  (also proved by `ga verify` coreLoop for rule states; the diagram covers the UI states).
- **Ending → new run in 1 click**, and the replay button is inside the viewport at every
  layout (the bank-run win modal clipped it at 1280×720).
- **At most one layer over play.** Interrupts queue; they never stack modals. A toast never
  covers the decision area or the meters (bank-run's night report covered the counter all day).
- **Pause and settings ≤ 2 levels deep** (progressive disclosure, NN/g: more than two levels
  "typically have low usability").
- **Esc / Back always goes up one level**; it never ends a run.
- **Resolve never blocks input.** A click during `play.resolve` fast-forwards the animation
  (the state is already final; ga-build "animate toward state").
- **Unknown-length waits show progress**; anything over 1 s is a flow break (Nielsen's 1 s
  limit), over 10 s loses attention.

Write the diagram as Mermaid so it lives in the repo and diffs:

```mermaid
stateDiagram-v2
  [*] --> play_await: first frame (≤1 s)
  play_await --> play_resolve: routine action (1 click / 1 key)
  play_await --> play_confirm: heavy or fatal action
  play_confirm --> play_resolve: confirm
  play_confirm --> play_await: cancel / Esc
  play_resolve --> play_event: rule interrupt
  play_event --> play_await: acknowledge by acting, not by "OK"
  play_resolve --> summary: end of day
  summary --> play_await: next day
  play_resolve --> ending: status() != playing
  ending --> play_await: replay (1 click)
  play_await --> pause: Esc / gear
  pause --> play_await: Esc / resume
```

Under the diagram, a transition table: `from | trigger | to | what the player sees | ≤ ms`.

---

### 2. Interaction flow: the cost of the core loop

#### Count it

For each core action fill one row (this table goes into `flow.md` §2):

| Action | Trigger | Clicks | Keys | Pointer travel (px, from last action) | Options in view | Words to read first | Feedback ≤ 100 ms? |
|--------|---------|--------|------|------|------|------|------|

Count everything the player must do, including opening a panel, switching a tab, scrolling,
closing a toast, or dismissing a modal. Each of those is a click.

**Targets.**
- Core action (done every turn): 1 click or 1 key, no scroll, no panel switch.
- Any action done more than once per turn: ≤ 2 interactions.
- Repeated actions have a keyboard shortcut shown on the button (`[A] 收下存款`).
- No action requires more than one decision screen. If it needs parameters, offer the 2–3
  sensible presets as separate buttons rather than a form.

#### Pointing time: size and placement

Shannon formulation (MacKenzie 1992): movement time `MT = a + b · log2(D/W + 1)`, where D is
the distance to the target and W its width along the direction of movement. The log term is the
index of difficulty (ID, in bits). Mouse throughput (ID/MT) in studies that followed pointing-device standard 9241-9
fell in the range 3.7–4.9 bits/s (Soukoreff & MacKenzie 2004), so ~0.2–0.27 s per bit.

| Target (W along movement) | Distance D | ID (bits) | ≈ MT at 4.3 bits/s |
|---|---|---|---|
| 200 px wide button | 300 px | log2(2.5) = 1.32 | 0.31 s |
| 160 px | 600 px | log2(4.75) = 2.25 | 0.52 s |
| 48 px (a button's height, moving vertically) | 600 px | log2(13.5) = 3.75 | 0.87 s |
| 24 px icon | 600 px | log2(26) = 4.70 | 1.09 s |
| 24 px icon | 1200 px | log2(51) = 5.67 | 1.32 s |

(MT ≈ ID / throughput; the intercept `a` is ignored, so these are relative, not absolute.)

What it means in layout:
- **Put the actions where the eye and pointer already are**: next to the object being decided
  on (the customer card), not in a far toolbar. Object first, then its verbs beside it.
- **Make frequent targets big along the axis you approach them from.** A wide button in a
  bottom bar is easy to hit when moving down, harder when moving sideways.
- **Keep the persistent turn button (end day) in a fixed place**, so the motion becomes
  habitual; never move it between turns.
- **Never put a destructive action where a frequent one was a moment ago**, or adjacent to it
  (< 8 px gap). Habitual motion then becomes a misclick.
- **Browser edges are not infinite targets.** In a windowed browser the pointer leaves the page
  at the edge, so the classic "corners are free" rule from desktop OS menus does not hold. Keep
  ≥ 16 px margins.
- **Touch:** W ≥ 44 CSS px (see `hud-ui.md` §10); the finger hides the target, so feedback must
  appear outside the finger's footprint (above, or as a world reaction).

#### Choice time: how many options

Choice reaction time grows with the information in the choice: `RT = a + b · log2(n + 1)` for n
equally likely options (the 1952 and 1953 choice-time studies). The decision term in bits:

| Options in view | log2(n+1) | vs 4 options |
|---|---|---|
| 2 | 1.58 | −32 % |
| 4 | 2.32 | — |
| 7 | 3.00 | +29 % |
| 12 | 3.70 | +60 % |

The law holds for options the player already knows. For unfamiliar options the player scans
and reads them one by one, which is roughly linear in n and much worse. So for a first-time
player:

- **≤ 4 kinds of action at the start** (also matches the ~4-chunk working-memory limit, Cowan
  2001). Count action types, not targets: eight cells that take the same verb are one kind, and
  the idle action does not count. **≤ 7 in view at any decision point** (house rule).
- **Contextual actions**: show the verbs for the selected object only; global actions stay in
  one fixed group.
- **Unequal frequencies**: the most likely right action gets the most weight (size, position,
  default focus), but never pre-select a heavy action.
- Grouping helps only if the group names are obvious to a beginner; do not hide a needed
  action behind a menu to pass the count (that adds a click and a recall step).

#### Interaction cost summary per turn

`turn cost = Σ clicks + Σ keys + Σ movement times + Σ decision terms + words read / reading rate`.
English adult silent reading averages 238 words/min for non-fiction (Brysbaert 2019), i.e.
~4 words/s; a 40-word panel costs ~10 s, a third of the 30 s first-action budget. (No verified
average for Chinese characters per minute was found; measure it in playtests.)

---

### 3. Spatial flow: leading the eye and the avatar

Eyes go to differences: of value (light/dark), colour, shape, size and above all motion
. Use them as a budget: **at any moment one thing should win
the competition for attention: the thing the player should act on now.**

Tools, from strongest to subtlest:

| Tool | Use | Do not |
|------|-----|--------|
| **Motion** | the only moving thing at t0 is the thing to act on (a customer walking in) | idle-animate the background as much as the target |
| **Light / value contrast** | the actionable area is the brightest or the highest-contrast region | light decorative areas brighter than the decision area |
| **Colour** | one consistent hue for "interactive", one for "danger"; consistency teaches function  | use the danger hue for decoration |
| **Leading lines** | counters, queues, rails, paths that point at the decision area; they only guide where the player has a choice  | lines that lead off-screen or to nothing |
| **Landmarks** | a big, distinct goal visible from far away (vault, gate, finish) to show the long-term aim and progress | several landmarks of equal weight |
| **Breadcrumbs** | coins/marks along the intended route, for spatial games | breadcrumbs that become the only guidance |
| **Sound** | a cue from the side where the event happens | sound-only information (game guidance basic) |
| **Framing** | start the player facing the way to go, with the path visible  | starting at a wall or with the target off-screen |

Checks you can do on a screenshot:
- **Squint/blur test.** Blur the t0 screenshot (Gaussian σ ≈ 8 px at 1080p, house rule). The
  region that still stands out should contain the primary action. If the logo, a decorative
  window or the HUD frame wins, re-value the scene.
- **Grey test.** Desaturate: the interactive and danger states must still be distinct
  (colour-blind safety, see accessibility.md).
- **First-fixation guess.** Ask a person what they look at first in the t0 shot after 1 s;
  it should be the thing to do.

Avatar games add:
- Camera leads in the direction of motion; the next objective or its landmark stays in frame.
- Show the path or reach before committing (highlight reachable tiles, draw the projected arc).
- Forks: one branch lit or marked as the main path; optional branches clearly smaller.
- Teach a new ability in a safe space, then in a gate that requires it (level-design guidance; a developer interview on
  World 1-1: players should "gradually and naturally understand what they're doing").

---

### 4. Information flow

For every moment in the core loop, list what the player must know to make the decision well.
Six questions; each answer must be **on screen at the moment of decision**, not in a manual,
not in an end screen:

| Question | Typical form | Rule |
|----------|--------------|------|
| What am I trying to do now? | one goal line, near the world (`design/levels.json` beat goal) | always visible; changes with the beat |
| What can I do? | the visible actions | ≤ 4 kinds at start, ≤ 7 later |
| What will it cost / do? | the preview on each button | before the click, without hover |
| What is at risk? | meters with thresholds and warnings | warn ≥ 1 decision before failure |
| What just happened and why? | world reaction + delta chips + a cause line | within 100 ms; the cause names the rule |
| What is coming? | forecast (tonight's interest, the queue, a rumour) | telegraph threats ≥ 1 decision ahead |

Rules:
- **Recognition over recall** (Nielsen heuristic 6): the player never has to remember a number,
  a rule or a limit from an earlier screen to decide now.
- **World first, numbers second, words last** (ga-game-design feel rules); but the number
  must exist for every meter that can end the game.
- **No information only after the fact.** If the end screen explains a loss with a number the
  player could not see while playing (bank-run's fire-sale losses), that number belongs on the
  button or in the HUD.
- **One new concept per beat**, at most two new controls in the first minute (ga-game-design).
- **Messages queue**: one toast at a time, ≥ 1 s per 4 words to read (house rule, from the
  ~4 words/s reading rate), never over the decision area, and a scrollable log keeps them.
- **The cause of every loss is visible at the moment it happens** (ga-game-design); the ending
  screen repeats it and points at the decision where it started.

Write the per-moment table into `flow.md` §3 (template in `flow-doc-template.md`).


## UX review, anti-patterns and usability testing

### 1. The UX lead's checklist

Walk it with the game open at 1920×1080, then 1280×720, 390×844 and 844×390, keyboard only for
one pass and touch emulation for another. Every "no" is an issue with a screenshot and a
severity (§4). Organised by Nielsen's ten heuristics (NN/g, 1994, reviewed 2024) plus the
game-specific questions a game UX lead asks.

**First contact**
- In the first 3 s, can I tell where I am, what I am, and what the goal is?
- At t0, what is the one thing I should do, and is it the most salient thing on screen?
- Can I act within 30 s without reading more than a few lines?
- Is anything blocking me (logo, modal, text wall, forced tutorial step)?

**Visibility of system status**
- Can I see every number that can end the game, its limit and its danger level?
- Did I ever lose, or nearly lose, without a warning one decision earlier?
- After each action, do I see within a blink what changed (delta chips, world reaction)?
- Are there limits, timers or counters I only learned about by hitting them?

**Match with the real world / the knowledge**
- Do labels use the player's words, not the designer's? Are the domain terms introduced in
  context before they matter?
- Does the world react the way the real thing would (crowd forms when trust falls)?

**User control and freedom**
- Can I back out of a confirm, undo a heavy action this turn, pause, and restart in one click?
- Does Esc always do the obvious thing?

**Consistency and standards**
- Same verb, same label, same place, same colour meaning everywhere? Turn button never moves?
- Do numbers in previews, HUD and end-screen ledgers use one format and reconcile?

**Error prevention**
- Does every button show its cost before I press it? Are previews honest?
- Are dangerous actions marked by more than colour, separated from frequent ones, confirmed or
  undoable? Are routine actions free of needless confirms?
- Does "end turn" warn about pending consequences?

**Recognition rather than recall**
- Do I ever need to remember a number, rule or limit from another screen to decide now?
- Are controls and the current objective always available to re-read?

**Flexibility and efficiency**
- Do the core actions have one-key shortcuts shown on the buttons? Can I skip animations by
  acting? Is a second run faster than the first?

**Aesthetic and minimalist design**
- Is the world the largest thing on screen? Is the HUD ≤ 30 % of a 16:9 screen?
- Is there text that nobody needs at this moment?

**Recognise, diagnose, recover from errors**
- When I lost, could I say why from the screen at the moment it happened? Does the end screen
  name the decision where it started and what would have helped? Is the explanation consistent
  with the numbers shown?

**Help and documentation**
- Are hints contextual, anchored, dismissed by doing, and escalated only when I stall?

**Game feel**
- Does every input answer within 100 ms? Do big, knowledge-relevant events feel bigger than
  routine ones? Is any juice decorative rather than informative?
- Do animations ever make me wait? Do sounds distinguish good from bad?

**Layout and devices**
- At each test size: anything cut off, overlapping, scrolled away, or covered by a toast or
  card? Is the world drawn on phones? Modal buttons inside the viewport? Targets ≥ 44 px?

**Accessibility**
- Everything playable by keyboard with a visible focus? Colour never the only cue? Reduced
  motion removes shake and big motion? Text at 200 % still works? No flashes > 3/s?

### 2. Anti-patterns (each seen in real playtests or reviews unless marked)

| Anti-pattern | Why it hurts | Fix |
|--------------|--------------|-----|
| **Silent costs**: a button with no price ("关门谢客" −30 confidence) | the player experiments and the experiment decides the game (bank-run P2) | preview on the button (hud-ui §3), honesty check U4 |
| **Costs only in the post-mortem**: fire-sale losses visible only on the end screen | learning happens after it could help | deltas on the button and in the HUD at the time |
| **Discover-by-failing limits**: once-per-day actions vanish after use | feels arbitrary; punishes curiosity | "今天还可 1 次" on the button; keep it disabled with the reason |
| **Cliff meters**: a meter goes from safe to game over with no warning state | the player cannot tell why they lost (P1) | caution/danger states, warning ≥ 1 decision before failure (U9) |
| **Pending-consequence turn button**: "打烊（3 人没办完）" without the cost | ends runs on the last click | show the cost and confirm in place |
| **Unexplained side effects**: a good action silently costs a meter (central-bank borrow, −12 confidence) | teaches the wrong lesson | preview + a cause line at the moment |
| **Growing cards over the HUD** at 390×844 | critical numbers hidden | fixed regions; cards scroll inside their own region (U8) |
| **World vanishes on phones** | the game becomes a form | phone layout keeps the world ≥ 30 % (U8) |
| **Clipped modal buttons** ("再经营一次" at the bottom edge) | the replay path breaks | modal fits the viewport (U8, U21) |
| **Toast over the decision area** for a whole day | blocks reading the decision | toast lane outside tier-1 region, auto-dismiss, log |
| **Text-panel dominance** (~40 % of the screen) | reads as a spreadsheet, not a world | HUD ≤ 30 %, move information into the world |
| **Tutorial wall**: several "Next" modals before play | delays TTFPA, nobody reads it (general practice) | teach by doing, anchored prompts |
| **Confirm everything** (general practice) | confirm fatigue; players click through the one that matters | confirm only heavy/fatal, prefer undo |
| **Hover-only information** (general practice) | missing on touch, slow with a mouse | preview on the face |
| **Juice everywhere** (Kelly, the developer conference 2014) | important events stop standing out; clashes with the world | juice budget by event rank |
| **Animation lock** (general practice) | input ignored while things move feels broken | animate toward state; input fast-forwards |
| **Colour-only danger**: red button means "bad" and nothing else | 1 in 12 men cannot rely on it | icon + text + cost |
| **Moving targets**: buttons reflow as content changes | misclicks, pointing-time model penalty | stable positions; reserve space |
| **Verdict contradicts numbers** (end screen says "吃了亏" next to a profit) | destroys trust in all feedback | generate verdicts from the same numbers shown |

### 3. Usability-test protocol (think-aloud)

Use it for human tests at every milestone and as the frame for the blind agent playtest.

**Participants.** 5 per round from the target audience (who is learning, from `brief.md`);
fix, then test again: three rounds of five find more than one round of fifteen (Nielsen 2000:
5 users find ~85 % of problems when each finds ~31 %). Include at least one participant with an
access need when possible (game guidance intermediate). For agent blind tests, run ≥ 2 independent
sessions; calibrate against at least one human round per game, because an agent is not a person
(it reads every word, never gets bored, and plays by screenshots).

**Setup.** One desktop (1920×1080 or a laptop) and one phone (or 390×844 emulation). Screen and
voice recording; the click log (`__GA_LOG__`). Facilitator plus a note-taker. No design
documents in the room.

**Briefing (read verbatim).** "We are testing the game, not you. Please think aloud: say what
you are looking at, what you are trying to do and what you expect to happen. I will not help;
if you get stuck, say so and try what you would try at home."

**Tasks** (one at a time; do not reveal later tasks):
1. *First contact*: "Here is a game about <learning goal>. Play it." No other words. Measure
   TTFPA, first-minute confusion events, words read.
2. *Core loop*: "Keep playing until <beat 2 goal>." Success, errors, hesitations.
3. *Consequence prediction*: before 5 heavy actions the facilitator asks once, "What do you
   think that will do?" — then the player acts. Record the **expectation match rate**
   (prediction matched the outcome in direction and rough size). Target ≥ 80 % (house rule). A
   low rate means previews or the conceptual model are wrong.
4. *Recovery*: after the first serious setback or loss: "What happened?" The player must name
   the cause and the decision behind it without help.
5. *Narrow screen*: 2 minutes on the phone layout.
6. *Retell*: "In your own words, what did the game teach?" Compare with the knowledge map.

**Allowed prompts** (only when silent ≥ 10 s): "What are you thinking?", "What are you looking
for?", "What do you expect to happen?" Never name a control, never confirm a guess, never ask
"Did you see X?" (NN/g: prompts can change behaviour; mark and discard biased segments).

**Measures.**

| Measure | Target |
|---------|--------|
| TTFPA (median) | ≤ 30 s; > 60 s or giving up = P1 |
| First-minute confusion events | 0 |
| Task success (1, 2, 4) | ≥ 4 of 5 participants |
| Expectation match rate (task 3) | ≥ 80 % |
| Loss explained correctly (task 4) | 5 of 5 |
| Layout defects on phone (task 5) | 0 P0–P2 |
| Retell contains the core rule | ≥ 4 of 5 |

**Debrief**: best moment, worst moment, one thing to change, would play again (0–10).

### 4. Severity

Nielsen's scale (NN/g, 1994) rates usability problems 0–4 by **frequency** (how many hit it),
**impact** (how hard to overcome) and **persistence** (once or every time). Map it to the
harness scale used in `playtest.json`:

| Nielsen | Meaning | Harness | Typical game example | Gate |
|---------|---------|---------|----------------------|------|
| 4 catastrophe | must fix before release | **P0** cannot continue | soft lock, blank screen, action unreachable on a layout | blocks |
| 3 major | high priority | **P1** cannot tell what to do or why they lost | loss without warning, TTFPA > 60 s, critical meter hidden on phone | blocks |
| 2 minor | low priority | **P2** friction they got past | silent costs, limits discovered by hitting them, clipped modal button | fix in the UX pass before blind play |
| 1 cosmetic | if time allows | **P3** polish | spacing, slightly late feedback | fix in polish rounds |
| 0 | not a problem | — | — | — |

Escalation rules: a P2 that hits ≥ 3 of 5 participants, or decides the outcome of a run, is a
P1. A problem on a phone layout has the same severity as on desktop. Any failure of a
the web accessibility standard Level A criterion is at least P1 (house rule).

**Report each issue as**: id, severity, where (state + viewport), what happened (observed, not
interpreted), evidence (shot path, log time), frequency (n of N), the flow.md section that owns
it, and the proposed fix. Route fixes per harness/README.md stage 10: a missing preview is a design
(flow.md §7) problem, not a CSS tweak.


## Sources

Status: **opened** = page fetched and the cited point read on 2026-11-30; **book** = well-known
book cited by author, title and chapter, not re-read for this skill; **unverified** = the point
is used but could not be confirmed from a primary source. House rules (this harness's own
defaults) are marked where used and are not listed here.

### Standards and platform guidelines

| Source | Supports | Status |
|--------|----------|--------|
| web standards documentation, *web accessibility guidelines 2.2*, https://www.w3.org/TR/WCAG22/ | SC numbers, levels and normative wording: 1.3.4, 1.4.1, 1.4.3, 1.4.4, 1.4.10 (320 / 256 CSS px), 1.4.11, 1.4.12, 2.1.1, 2.2.1 (20 h / 20 s), 2.2.2 (5 s), 2.3.3, 2.4.7, 2.4.11, 2.4.13, 2.5.2, 2.5.3, 2.5.5 (44×44), 2.5.7, 2.5.8, 3.2.3, 3.2.4, 3.2.6, 3.3.4, 3.3.6, 4.1.3 | opened |
| web standards documentation, *Understanding SC 2.5.8 Target Size (Minimum)*, https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html | 24×24 CSS px, spacing exception, relation to 2.5.5 | opened |
| web standards documentation, *Understanding SC 2.3.1 Three Flashes or Below Threshold*, https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html | ≤ 3 flashes/s; general flash (10 %, darker < 0.80); red flash; 0.006 sr; 341×256 px at 1024×768 | opened |
| web standards documentation, *Understanding SC 2.3.3 Animation from Interactions*, https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html | motion animation definition (colour/opacity excluded), vestibular reactions, parallax | opened |
| web standards documentation, *Understanding SC 1.4.10 Reflow*, https://www.w3.org/WAI/WCAG22/Understanding/reflow.html | 320 px = 1280 px at 400 %; games named as 2-D content | opened |
| web standards documentation, *Understanding SC 1.4.11 Non-text Contrast*, https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html | 3:1 for UI components and graphics; text-overlaid graphics exception | opened |
| web standards documentation, *Understanding SC 2.5.2 Pointer Cancellation*, https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html | no down-event / abort / up reversal | opened |
| *game accessibility guidance*, full list, https://gameaccessibilityguidelines.com/full-list/ | Basic and Intermediate guideline titles quoted in accessibility.md and elsewhere | opened |
| Game-platform accessibility guidance 101, *Text display*, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 | PC 18 px / console 26 px at 1080p (body height), 200 % scaling, line width 80 (40 CJK), line spacing 1.5, sentence case | opened |
| Default mobile control sizing and text scaling | 44×44 pt default control size (iOS), 12 pt / 24 pt padding, 200 % text, iOS body 17 pt / min 11 pt | opened |
| Touch target and spacing guidance | "at least 48x48dp, separated by 8dp of space or more" | opened |
| browser API documentation, *prefers-reduced-motion*, https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion | values, vestibular triggers (scaling, panning large objects) | opened |
| browser automation, `page.emulateMedia`, https://playwright.dev/docs/api/class-page#page-emulate-media | `reducedMotion: 'reduce'` emulation | opened |
| Browser profiling protocol types in `node_modules/playwright-core/types/protocol.d.ts` | `Emulation.setEmulatedVisionDeficiency` types; `Page.startScreencast` (`everyNthFrame`) and frame `timestamp` metadata | read locally |
| browser API documentation, *env()*, https://developer.mozilla.org/en-US/docs/Web/CSS/env | `safe-area-inset-*` | opened (`viewport-fit=cover` from general knowledge, **unverified** there) |

### Usability and HCI

| Source | Supports | Status |
|--------|----------|--------|
| Interface response times (1993), https://www.nngroup.com/articles/response-times-3-important-limits/ (after Miller 1968; Card, Robertson & Mackinlay 1991) | 0.1 s / 1 s / 10 s | opened |
| Ten usability heuristics (1994, reviewed 2024), https://www.nngroup.com/articles/ten-usability-heuristics/ | heuristic names used in the checklist | opened |
| Usability severity ratings (1994), https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/ | 0–4 scale; frequency, impact, persistence | opened |
| Small-sample usability test model (2000), https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/ | ~85 % with 5 users at L = 31 %; 3 × 5 better than 1 × 15 | opened |
| Think-aloud test protocol (2012), https://www.nngroup.com/articles/thinking-aloud-the-1-usability-tool/ | protocol, prompting bias | opened |
| Progressive disclosure of controls (2006), https://www.nngroup.com/articles/progressive-disclosure/ | initial vs secondary features; ≤ 2 levels | opened |
| R. W. Soukoreff & I. S. MacKenzie, "Towards a standard for pointing device evaluation…", *IJHCS* 61 (2004) 751–789, https://www.yorku.ca/mack/ijhcs2004.html | mouse throughput 3.7–4.9 bits/s across 9241-9 pointing-device studies | opened |
| Pointing-time research, *Human-Computer Interaction* 7 (1992) 91–139 | Shannon formulation `log2(D/W + 1)` | citation confirmed by search; formula from the well-known paper, not re-read — treat the exact form as standard, **unverified** here |
| Choice response-time research, *QJEP* 4 (1952) 11–26; R. Hyman, "Stimulus information as a determinant of reaction time", *JEP* 45 (1953) 188–196 | `RT = a + b·log2(n+1)` | citations and the `n+1` form confirmed via secondary sources (Wikipedia, Springer) — originals **unverified** |
| N. Cowan, "The magical number 4 in short-term memory", *Behavioral and Brain Sciences* 24 (2001) 87–114 | ~4-chunk capacity | search-confirmed abstract (index and publisher) |
| M. Brysbaert, "How many words do we read per minute?", *the language research journal* (2019) | 238 wpm non-fiction silent reading (English) | abstract confirmed via search; Chinese rate **unverified** (none found) |
| D. Norman, *The Design of Everyday Things*, revised and expanded edition, Basic Books, 2013, ch. 1 "The Psychopathology of Everyday Things" (affordances, signifiers, mapping, feedback, conceptual models) and ch. 2 "The Psychology of Everyday Actions" (gulfs of execution and evaluation) | onboarding vocabulary | book |
| W. J. Doherty & A. J. Thadani, *The Economic Value of Rapid Response Time*, IBM, 1982 | the "400 ms Doherty threshold" | **unverified**; not used as a threshold in this skill |

### Games: UI, feel, level design

| Source | Supports | Status |
|--------|----------|--------|
| E. Fagerholt & M. Lorentzon, *Beyond the HUD: User Interfaces for Increased Player Immersion in FPS Games*, MSc thesis, Chalmers / EA DICE, 2009, https://publications.lib.chalmers.se/records/fulltext/111921.pdf | diegetic / non-diegetic / spatial / meta | confirmed via search summaries and a 2018 *Entertainment Computing* paper citing it (https://www.yorku.ca/mack/ec2018.html, opened); thesis PDF not opened |
| M. Jonasson & P. Purho, *the live game-feel demonstration*, the developer conference 2012, https://gdcvault.com/play/1016487/Juice-It-or-Lose | juice demonstrated live on a plain game | opened (session page) |
| F. Kelly, *Don't the live game-feel demonstration*, the developer conference 2014, https://gdcvault.com/play/1020861/Don-t-Juice-It-or | juice that does not fit the world reduces immersion | opened (session page) |
| Action feedback demonstration | 30 tweaks on a dull shooter; kick opposite to gunfire | opened |
| S. Eiserloh, *the game camera session: Juicing Your Cameras With Math*, GDC 2016, https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing | camera shake / smoothing topic | session listing via search; talk content (e.g. "trauma" model) **unverified** |
| M. Sakurai, Famitsu column vol. 490 on hitstop (2015), English translation: https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/ | hitstop definition; duration cap | opened |
| SSBWiki, *Hitlag*, https://www.ssbwiki.com/Hitlag | Smash 4 and Ultimate hitlag formulas; 30-frame cap | opened (fan wiki; values are community-measured) |
| Environmental guidance in level design | light, colour, leading lines (only when there is a choice), landmarks, breadcrumbs, motion, show-try-prove | opened |
| Value contrast in level design | "people tend to be drawn to the brightest point on the screen" | opened |
| Miyamoto & Tezuka on World 1-1 (Eurogamer video, 2015), as reported by Wikipedia *World 1-1*, https://en.wikipedia.org/wiki/World_1-1 and A.V. Club | "gradually and naturally understand"; Goomba as the first enemy | search summaries of secondary reports; original video **unverified** |
| M. Claypool & K. Claypool, "Latency and player actions in online games", *Communications of the ACM* 49(11), 2006 | precision × deadline framework | abstract/summary via search; no millisecond thresholds taken from it |
| C. Hodent, *The Gamer's Brain*, CRC Press, 2017 | game UX usability and "engage-ability" pillars (background reading) | book; pillar list **unverified**, not quoted |
| S. Swink, *Game Feel: A Game Designer's Guide to Virtual Sensation*, Morgan Kaufmann, 2008 | background on game feel | book; its human-processor timings **unverified**, not used |
| F. Thomas & O. Johnston, *the animation handbook*, 1981, ch. 3 "The Principles of Animation" | anticipation, follow-through, slow in / slow out | book |
| R. Penner, motion and easing chapter, 2002, ch. 7 "Motion, Tweening, and Easing" | easing equations | book |
| Colour Blind Awareness, https://www.colourblindawareness.org/colour-blindness/ | 1 in 12 men (8 %), 1 in 200 women; red–green most common | opened |
