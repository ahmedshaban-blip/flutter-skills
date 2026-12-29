# Accessibility

## Preserve the decision across channels

Identify the cue, action and result for a consequential moment. A colored light can also change shape and announce a short label. A directional sound may need a persistent edge marker. A label that names the correct answer removes an inference that a sighted player still makes.

Canvas controls need focusable equivalents with the same legal actions and enough scene context to choose. Keep focus visible and restore it after closing a panel. Announce meaningful changes without narrating every frame. Check keyboard-only entry, pause, retry and exit.

Try muted audio, grayscale, magnification and reduced motion. Watch for a missing countdown, covered target or essential shake cue. For a game about planning, slowing execution can preserve the problem. For a rhythm task, separate a practice tempo from a scored attempt.

### Further reading

canvas equivalents · palettes

Accessibility by default


## Accessibility by default

Use this toolkit with the accessibility reviewer role. The findings support **A newcomer knows what to do** and **Looks good in the chosen style**. Run the loop on the current build and give the designer the first barrier the player hits.

| Stage | Play or inspect |
| --- | --- |
| Approve the style | Check the goal, first action, current selection and warning at 1280×800 and 390×844 in zh-CN and en. Inspect the pack's color simulations. Identify each essential cue by shape, text or pattern as well as color. |
| Greybox | Complete a run and retry using only the keyboard, then with one thumb on the phone. Remap an action in play. Pause during the busiest moment and resume. Repeat the important warning with sound off. |
| Slice and release | Replay the same seed with normal and reduced motion, at default and 200% text size, and with each supported control preset. Check win and loss, the loudest cue with sound off, and the hardest screen to read. Compare each assist and difficulty with the rules evidence below. |

### Read the scene

| Layout | Essential text floor | Contrast for text | Targets |
| --- | --- | --- | --- |
| Desktop at 1280×800 | 16 CSS px | 4.5:1 | Visible keyboard focus and a clear pointer activation area |
| Full HD at 1920×1080 | 18 CSS px | 4.5:1 | Visible keyboard focus and a clear pointer activation area |
| Phone at 390×844 or declared supported portrait size | 16 CSS px | 4.5:1 | 44×44 CSS px for primary and auxiliary touch controls |
| Supported landscape | 16 CSS px | 4.5:1 | 44×44 CSS px for primary and auxiliary touch controls |

Apply 3:1 to essential non-text control boundaries, focus indicators, icon marks and their adjacent surfaces. The text floors and 44 px touch area are Game-Anything design targets. Use responsive layouts and allow 200% text enlargement without covering the main action, controls or results. Check the longest prompt, caption and button in each locale at the narrowest supported size. Give text that crosses busy art a solid backing in its own pack. Review canvas text and foreground effects directly in the rendered frame. [web accessibility criteria 2.2](https://www.w3.org/TR/WCAG22/)

Use the pack palette guide to check the source colors and rendered screenshots in protan, deutan and tritan simulations. Use an outline and distinct symbol for an urgent state, and a different silhouette or pattern for success or selection. Carry those marks to map pins, world objects, meters and the end screen. Test whether a player can still answer “what changed?” at a glance when colors are close.

### Operate the world

- Bind devices to stable game action IDs. Make every essential action remappable, including pause, confirm and back. Surface conflicts before applying a change. Support cancel, restore defaults and reload persistence. Update every prompt when the active device or binding changes.
- Use focusable native controls for browser overlays, and map canvas/world targets to equivalent focusable controls with localized names. Keep focus visible above the scene, limit tab order to the active dialog while it is open, and restore focus to the control that opened it. Try Tab, Shift+Tab, Enter, Space and Escape along the complete path.
- Offer left- and right-hand layouts. Put frequent controls within one thumb's reach, respect safe areas, and mirror the controls without mirroring the world or labels. Provide single-input or sequential alternatives to simultaneous keys, multitouch chords, precision dragging, rapid taps and long holds. Test after a rotation and when a pointer or key is released during an interruption.
- Make pause reachable throughout single-player play by the remappable key and a visible control, including during dialogue, countdowns, transitions and ceremonies. Stop simulation time, countdowns, delayed transitions and any input buffers that could fire while paused. Resume explicitly, clear held inputs, and reset the frame-time baseline so the paused interval never advances the world. Check by pausing through a deadline and comparing state and legal actions. In synchronous shared play, show the actual pause agreement or safe suspension behavior and explain what continues for other seats.

### Hear it, see it

- Map each consequential audio event to a localized caption and, where useful, a visible world cue. Name the source and location when they matter (for example, “Hissing valve on the left”). Keep captions independent of mute and volume. Leave them visible long enough to read, keep them clear of the action, and let the player set size and backing. Review dialogue, off-screen alarms and the result with sound off.
- Respect `prefers-reduced-motion` on launch and when it changes. Provide an in-game preference that starts at system settings. Replace shake, parallax, bursts and sweeping transitions with a steady local mark and clear feedback timing. Keep traversal and contacts legible. Replay the same seed and action IDs and compare rules snapshots and results. Run the existing `anim` diagnostic for its action and idle probes. [Animation verification](animation.md)

### Make the challenge adjustable

Allow text scaling, one-hand layouts, captioning, timing accommodations and slower presentation where feasible. Give the player an opportunity to use the same information and make the same decisions. Show settings in every shipped locale and preserve them on retry. Keep ordinary presentation and input settings out of the agent observations and rules state.

Use difficulty to change scenario conditions a practitioner could actually encounter. A fishing assist can make the same bite visible for longer while habitat, bait, depth and fish behavior still decide the catch. An easier retail scenario can start with more cash or predictable demand while costs, spoilage and stock still apply. For presentation-only options, compare the same seed and action sequence through the verifier. When settings change scenario parameters, record them in the replay/task and compare each level against the same rule invariants, including a plausible bad choice with the assist active. Report assisted and unassisted runs against their own conditions and keep the verifier shared.

### Gather evidence

- Regular `ga verify` includes `a11y` under **Opens and plays**. To inspect it on its own, run `npx --no-install ga verify <package> --only a11y --json`. Layout samples cover visible DOM text and 44 px touch targets, including auxiliary controls, at opening and after a rules action on each sampled profile. The report identifies each issue and each text sample whose contrast needs review.
- On a separate fresh load at normal speed, the suite uses browser keys on the desktop profile (or first supported profile). For each shipped locale it records key and focus targets, rules-state changes after a legal DOM action and a newly available follow-up when present, both directions of Tab in Pause, focus return on resume, and retry. Use the run-control markers in the UX DOM contract and keep focus visible after play changes the controls. The route samples up to twelve choices. If the game has not ended, a keyboard reset from Pause can witness a new run and result-screen retry remains pending.
- Read `details.manual` even when the measurements pass. It tracks actual assistive technology, 200% enlargement, composited contrast, captions, and equivalents for Canvas content. Canvas-only packages report the DOM check as inapplicable and retain the manual review. Play the complete route yourself, including alternate input modes, reduced motion and assist settings.
- Record each repro with its input, locale, viewport, seed, action or step, affected player, observed behavior and evidence path. Retest the same step after repair. Mark manual evidence still pending in the role hand-off.
- Give the visual reviewer current first screens for the shipped locales and supported layouts, a mid-play frame and a result frame. For catalogue review include English and Simplified Chinese at desktop and phone sizes. For a pack review, put the sample beside the cited reference and keep the simulated frames with the originals.

Paired replay checks


## Native controls for a Canvas game

Give each essential scene action a native browser control, and give the player
access to the scene information needed to choose it. In **Kiln Bell**, the kiln
stays visible while the player cools a batch and calls the attendant. A second
pull can chill a batch that was already ready. The vent, bell and gauge are in
the drawn scene. The bench has native buttons, a heat readout and a caption
for the latest event.

### Give the scene an operable counterpart

1. **Share the action and the rule.** Pointing at the scene, activating a
   native button with Enter or Space, and tapping it with one thumb must call
   the same handler with the same stable action ID. Check legality in the
   rules. Keep symbols, labels, input coordinates and preferences in the view.
   Use `data-ga-action` on the active controls. Place the actual world hit
   target on the object and tag its DOM representation `data-ga-world-object`
   when it is visually anchored there. The
   canvas target adapters
   show how to project a moving target into CSS pixels.
2. **Synchronize focus, name and value.** Update the native control in place
   while its action still exists. Name it with the translated verb and object.
   Expose the deciding quantities and relationships, such as current heat,
   release range and moves left, as readable text. Give a focused world target
   a visible outline and keep it clear of the HUD. If a choice disappears,
   move focus to the next useful control, such as Retry, and let the player
   read the outcome. Skip decoration in the accessibility tree. Keep essential
   indicators available in text before marking a canvas `aria-hidden`.
3. **Put the same controls in one-thumb reach.** Offer both hands, keep the
   world and physical arrow meanings steady, and accommodate safe areas and
   orientation. Use the 44×44 CSS px harness target and space adjacent taps.
   When an object needs a drag, a chord or simultaneous contacts, supply a
   sequential way of making the same decision, such as select then place. Use
   a release or ordinary click to commit. Cancel interrupted gestures and
   verify the result matches the corresponding pointer action.
4. **Pause through the difficult beat.** Provide a reachable control and a
   keyboard route. A modal dialog can constrain focus while the game is paused.
   Resume explicitly and return focus to the opener or another useful control
   if the opener disappeared. Freeze elapsed simulation time, in-game cues,
   deadlines and delayed state updates. Clear held inputs and reset the time
   baseline before resuming. In a turn-based game, verify that no move queued
   behind the pause can commit. For a realtime game, pause just before a
   deadline and wait past it in wall time.
5. **Caption the information that changes the next move.** Localize the
   speaker or source, direction when meaningful, and consequence. Keep
   caption display independent of mute. Announce a committed event once on a
   status region and give the player a stable last-event line to reread.
   Keep high-frequency meters readable on demand and out of that live region.
   Play past a warning with sound off and compare the choice and result.
6. **Scale text and reflow the controls.** Leave browser zoom enabled. Test it
   separately from the game's text-size control. At 200% and the narrowest
   supported size, allow wrapping or vertical scroll, with focus scrolling
   the control into view. Recompute projected hit boxes after zoom or resize.
   Set text and tap sizes in CSS pixels, independently of the canvas
   backing-buffer resolution. Review labels, mirroring, mixed scripts and long values with
   the [complex text recipe](localization.md).

### Match the manifest to the rendered UI

- **Canvas world with visible native UI.** Use the DOM presentation when the
  ready-state screen renders DOM text. A labelled button at a projected target
  or on a reachable bench can serve keyboard, pointer and touch. Its native
  `click` handler covers keyboard activation, so avoid also applying the move
  on the button's Enter/Space keydown. When using a separate canvas pointer
  handler, have it call that same commit function.
- **Canvas-only export.** The ready-state surface must have a visible canvas
  and empty rendered `document.body.innerText`. Use native focusable overlays
  with translated accessible names for equivalent actions, with an observable
  focus mark. Test essential state and focus directly with assistive
  technology. Use DOM presentation if you add rendered DOM prompts or captions.
  Reserve a version 2 `inputWitness` for the actual canvas and keyboard routes
  in the export. Web export contract

For example, the following witness focuses the real vent button, activates it
and checks an observable rule transition from 90 to 72. The pointer case can
use a `click` on the same button or a `click` on the actual canvas with the
vent projected relative to the canvas element at the verifier's viewport.
The Kiln Bell manifest uses that canvas route at 1280×720. A targeted keyboard
witness supplies focus itself, so exercise the real Tab path separately.

```json
{
  "version": 2,
  "cases": [{
    "id": "keyboard-vent",
    "seed": 17,
    "events": [{"kind": "key", "target": "[data-ga-action=vent]", "key": "Space"}],
    "expect": {"source": "state", "path": ["heat"], "equals": 72}
  }]
}
document.querySelector('#vent').addEventListener('click', cool);
</script>
```

Store the object under `ga.json.inputWitness`. Preserve `?lang=`, the in-game
language picker and the current run when switching. Translating an action
label leaves the action ID and its results the same. Game API

### Play and compare

To reproduce the recipe in any workspace, place a heat readout and three
native buttons beside a simple cutaway of the kiln. Start the seed-17 case
at 90 heat. Vent lowers heat by 18, Wait lowers it by 3, and the shift ends
at three moves. Ring succeeds at 55–72 heat, inclusive. Use the stage paint
only to show the current heat, the active objects and the result.

Set the package path and run the following command from the repository root. Open the printed entry with
`?seed=17&lang=zh-CN` and `?seed=17&lang=en`.

```sh
copy=./path/to/kiln-package
node harness/cli/ga.mjs serve "$copy"
```

| Seed 17 route | Expected rule result |
| --- | --- |
| `vent`, `ring` | `won`, heat 72, two moves, batch packed |
| `ring` | `lost`, heat 90, one move, batch too hot |
| `vent`, `vent`, `ring` | `lost`, heat 54, three moves, batch too cold |
| `wait`, `wait`, `wait` | `lost`, heat 81, three moves, shift closed |

Repeat the informed and poor routes using Tab/Shift+Tab and Enter/Space,
canvas pointer where applicable, and the left- and right-hand touch layouts.
After the first Vent, pause, switch or change presentation settings in separate
trials. Open and close the pause without making a move. The same state, status,
phase and legal IDs should remain, then the matching action should produce the
same ending. Keep the same seed on Retry. If an assist intentionally changes a
scenario parameter, record it in the replay and test both a good and a poor
choice under that configuration. Paired replay checks

```sh
copy=./path/to/kiln-package
node harness/cli/ga.mjs verify "$copy" --only input,i18n,a11y --json
```

| Evidence | What to observe |
| --- | --- |
| `input` | Live browser events reach a normal control and change the declared game-state field. Physical touch and full keyboard traversal each need a play run. |
| `i18n` | Replay state, phase, legal IDs and result match across declared locales. DOM mode samples layout and visible copy and probes recognized live switches on the informed route when applicable. Canvas-only mode skips DOM script/layout diagnostics and the live switch probe. Verify the rendered words and all switch directions by playing. |
| `a11y` | DOM mode samples text size, measurable contrast and touch target sizes at opening and after one API-driven action. Canvas-only mode returns `NOT_APPLICABLE`. Pixel contrast, focus order, actual announcements, pause, captions and zoom need direct review. |
| Viewport simulation | On 1280×800 desktop and 390×844 phone, check both original locales. Capture opening, a decision with focus and visible caption, and the result. Repeat narrow and at 200%, including browser zoom, and inspect glare or backdrop contrast directly on the rendered pixels. |
| Actual assistive technology and devices | Record device, OS, browser, assistive technology and versions separately. Read the goal and current heat, activate Vent, hear the changed heat or read the updated readout, pause and resume, ring the bell, then retry. Record the actual spoken strings, accessible names, focus positions and action IDs. Repeat on a physical phone with one thumb, including an interrupted input, and with caption-only play. |

For each barrier, record the build, viewport or device, locale, seed, action,
expected behavior, exact observation and local evidence path. Repeat the same
case after repair and retain both results. Record browser, device and visual observations for the package you test.

Reference for keyboard, focus, resize, drag alternatives and status messages.
[Web Content Accessibility Guidelines 2.2, Recommendation of 12 December 2024](https://www.w3.org/TR/2024/REC-WCAG22-20241212/)
· [Document License, 2015](https://www.w3.org/copyright/document-license-2015/)

### One action, several surfaces

```html
<button id="vent">Cool batch</button>
<output id="event" aria-live="polite"></output>
<script>
let heat = 90;
function cool() {
  heat = Math.max(0, heat - 18);
  document.querySelector('#event').textContent = 'Heat ' + heat;
}
document.querySelector('#vent').addEventListener('click', cool);
</script>
```

Connect a canvas hit to the same function. If the native button sits over the vent, the canvas listener should ignore clicks that started on the button. A held Space key must not turn one activation into many. Do not announce the thermometer on every animation frame.

Tab from the preceding control and activate once with Space. Expect 72, then 54 after a second deliberate press. Repeat with touch at the projected vent after a resize. A heat of 54 on the first tap is evidence to inspect the event path. A heat of 90 is evidence to inspect targeting or eligibility.

For a moving target, freeze a congested frame and compare focus order with the current world position. If a timed prompt is only present for one frame, offer a lasting equivalent or a longer decision window. Test with a screen reader before claiming that speech and focus work.


## Style-pack colors

Use the pack's `ink` on `surface` and `on-accent` on `accent` for text. These pairings reach 4.5:1 across the current eight packs in normal, protan, deutan and tritan projections. The suggested overrides here are for state marks on `surface` and for situations where warning and success appear together. Use `ink` or `on-accent` as appropriate for the accompanying label. The override file contains a diff against each pack's roles.

| Pack | Warning mark | Success mark | Pair it with the pack's visual language |
| --- | --- | --- | --- |
| Bold Comic | `#481719` | `#568078` | Notched impact callout and a rounded stamp |
| Cozy Pixel | `#361319` | `#517767` | Two-pixel zigzag and a stacked checkmark |
| Flat Vector | `#5c2217` | `#609183` | Triangle and circle, with short labels |
| Ink and Paper | `#541f17` | `#738470` | Diagonal strike and solid maker's seal |
| Low-Poly Diorama | `#56231b` | `#5f8e77` | Upright sign and a circular floor marker |
| Monochrome Dither | `#4b222a` (existing) | `#70837d` | Coarse diagonal hatch and a solid inset shape |
| Textured Wash | `#601f28` | `#7a8c79` | Hard-edged broken contour and a closed outline |
| Toon 3D | `#541a31` | `#5a8980` | Notched outline and a solid ring |

Use the pack's palette override input when initializing a game. Save the selected pack's object from `palette-overrides.json` as a standalone file, for example `bold-comic-a11y.json`, with the contents `{"danger":"#481719","success":"#568078"}`. Pass `--style bold-comic --style-overrides bold-comic-a11y.json` to `ga init`. Apply the roles to the actual marks the player reads. Canvas, sprite and mesh colors need their own check because a CSS role update may leave those colors untouched.

For a pack audit, build the current gallery with `node harness/cli/ga.mjs styles --serve --json`. Save the printed JSON as the gallery receipt and open the actual samples. Capture `first-desktop-en.png`, `first-desktop-zh-CN.png`, `first-phone-en.png`, `first-phone-zh-CN.png`, `mid-play.png` and `result.png` under `<captures>/<pack-id>/`. Use 1280×800 and 390×844 screenshot pixels. Verify play through a result before recording the capture. Pass an optional directory with the cited reference files as `<pack-id>.jpg` to make side-by-side boards.

```sh
node integrations/skills/ga-accessibility/palette-review.mjs <captures> <gallery.json> <new-output-dir> [reference-jpegs]
```

The report records normal and simulated contrast for the current and proposed roles, and writes three simulated versions of each original frame. The three simulations use the authors' published severity-1 matrices in linear sRGB. Look for merged silhouettes, disappearing focus rings and indistinguishable state marks. A palette ratio measures its assigned swatch pair. Judge the meaning and visibility of the full cue in play, and test with affected players when available. [Machado, Oliveira and Fernandes simulation data](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html)

### Check the smallest signal

Warning and success can have similar apparent brightness. Give each a characteristic silhouette as well as a hue. These examples describe marks, not text colors.

Treat these as starting swatches. On the real background, compare warning and success in grayscale and with color simulation, at the smallest size. A different shape only helps if it remains legible when it overlaps the actor. Check text contrast again on the composite image.


## Accessibility on paired runs

Pick the rule decision that ends the first playable slice. In a station game, try the same
delayed dispatch with a keyboard and with one thumb. Record the action ID sent, what the
traveller could see and the result. Try a conflicting binding and reload once after saving
the repaired binding. For captions, pause on the warning and compare sound off with sound on.
Replay a matched trace in reduced motion and confirm the result and verifier agree.

If a preset changes scenario timing, save it with the task. Stage one legal but poor move as
well as the informed move. Both must keep their consequences. Review errors against the six
[player checks](product-rules.md#acceptance).
