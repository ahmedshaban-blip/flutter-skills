# Input and controls

## Track ownership through release

Distinguish a new press from a hold and a release. Retain a brief tap between simulation ticks. Consume a buffered action once and test the last permitted tick, one tick later and just after pause. A key held while closing a menu can accidentally confirm the first choice in play.

Map client coordinates through the current canvas rectangle into the backing buffer, then invert the camera transform. Test corners after resize and zoom. Capture a drag by pointer ID. On cancellation, blur or capture loss, clear the gesture without committing a drop. Release held directions on focus loss.

Try alternating keyboard and touch. Both should reach the same rule transition. One tap producing a pointer action and a synthetic click can charge twice. Count commits, including when UI overlaps the play surface.

Drag ownership through cancellation

A hit feels late or a cast seems to disappear

Controls and mobile play


## Controls and mobile play

Start with the first action a player must make, the busiest moment and the fastest recovery. Write a
binding sheet before wiring devices. For each action record the rule ID and parameters, the mode where
it works, the trigger edge or repeat rule, supported bindings and the displayed prompt. In an original
sorting game, moving a tray takes `move-tray` and a destination ID. A tap on a shelf, a keyboard selection
and a drag release can all submit that destination. Name the selected tray and show where it will land.

### 1. Route gestures through one action boundary

1. Keep menu, pause and play contexts explicit. For each active input, track which source owns it.
   Distinguish pressed this tick, held and released. Repeat only declared continuous or menu actions.
   Test a fast tap between simulation ticks and a held key when a menu opens. Clear held and queued
   input on blur, lost pointer capture, device disconnect, seat change, reset and restore. Treat
   pointer cancellation as cancellation of the gesture. Keep default browser shortcuts and navigation
   outside the play surface operational. For an action with a buffer, set its lifetime in simulation
   ticks. At expiry, at the final valid tick, and after pause, assert whether it fires and count at
   most one commit per buffered press.
2. Send discrete actions through the same normal dispatch for all devices, with the same legality
   test and feedback. Use tick-stamped inputs when timing decides outcomes. Convert pointer coordinates
   from the current canvas bounds and camera into the actual world target. Test at both edges after
   resize. For a twin-stick or virtual-stick action, a radial dead zone of 0.15 of full scale is an
   initial trial. Measure drift on released hardware, rescale the usable range, and check diagonals
   and near-threshold input. Declare any parameter quantization used by the rules.
3. For remapping, group conflicts by active context and local seat. Offer cancel, swap or restore
   defaults as appropriate. Update every prompt from the resolved binding and reload to check that the
   map persisted. Make an essential action reachable without precision drag or a simultaneous chord.
   Use the [accessibility controls and pause checklist](accessibility.md#operate-the-world).

### 2. Adapt the play surface

Play the opening, one busy section, the result and retry at 1280×800 and 390×844 or the declared
smallest phone viewport. Test every shipped locale. Catalogue review includes English and Simplified Chinese. Keep phone controls in
reach with actual touch targets of at least 44×44 CSS px as the harness design target. Reserve space
for system safe areas and the longest caption. Move the HUD off the active object before shrinking
the world. Use device pixels for canvas sharpness and CSS pixels for hit areas. Recompute hot spots
on orientation or viewport change. Limit gesture overrides to the play regions that use them. When
an element can receive both pointer-up and the subsequent click, use one commit path. Check a real
phone with browser chrome expanding and collapsing, and the soft keyboard if text entry belongs in
play.

| Gesture or interruption | Observe in normal play |
| --- | --- |
| Tap twice rapidly | Exactly the two intended actions, or one if the second is already illegal |
| Drag away then cancel | Selection clears or returns to its prior state and the action is uncommitted |
| Hold through blur or pause | Play returns with neutral controls and a fresh press works |
| Switch locale or rotate | The same legal targets stay reachable and focus/selection remains coherent |
| Rebind then reload | The current prompt matches the new binding and the old one behaves according to the new map |

### Checks

```sh
ga validate "$game" --only input,i18n,a11y
ga record "$game" --serial --trusted-input
```

Set `game` to the package directory. Use `data-ga-action` for ordinary clickable actions. For timed
keys, drag, pointer lock or text entry, declare a version 2 live input witness.
Use a case with real browser gestures and an observable state field that changes as expected.
Run `ga verify <dir> --only input,controls` from a fresh profile in the shipped default language.
Touch Start if needed, then touch the named first world action. If the game can pause, try the
same input while paused, compare rule state, then resume. Reach an ending and Retry on the
declared primary touch profile. Keep the viewport, input method, before and after state and
feedback from the same run. For an
analog drag, the current `axis` driver dispatches mouse movement. Test native touch and supported
gamepads separately on real hardware. Record device, viewport, locale, seed, input, submitted action
and observed state. Compare an equivalent normalized action trace with the headless run. Give the
visual reviewer openings for the shipped locales and layouts, mid-play and result, including any changed touch layout.


## Drag ownership through cancellation

A dragged item can cross its destination and then lose capture when a system gesture takes over. Moving the item during every pointermove makes it hard to undo a canceled drop. Keep a transient pose and commit once on release.

```js
let drag;
surface.addEventListener('pointerdown', e => {
  if (drag || e.button !== 0) return;
  const item = hit(point(e));
  if (item == null) return;
  surface.setPointerCapture(e.pointerId);
  drag = {item, id:e.pointerId};
});
function finish(e) {
  if (drag?.id !== e.pointerId) return;
  const {item} = drag;
  drag = null;
  clearPreview();
  if (e.type === 'pointerup') tryDrop(item, point(e));
}
for (const type of ['pointerup','pointercancel','lostpointercapture'])
  surface.addEventListener(type, finish);
function point(e) {
  const r = surface.getBoundingClientRect();
  return [(e.clientX-r.left)*surface.width/r.width,
          (e.clientY-r.top)*surface.height/r.height];
}
```

This assumes a borderless canvas displayed without cropping or rotation. Apply the inverse view transform after the rectangle mapping. On a zoomed board preserve the original grab offset so the item never jumps under the finger. Limit touch-action changes to the interactive region.

Try a second finger while dragging, cancel just before release, and move outside the board before dropping. Check source count, destination count and action cost. An invalid drop should restore the prior pose. Provide an equivalent select-then-place route when dragging is optional.


## Separate acceptance, contact and consequence

Record a short attempt with input, simulation ticks and visible frames. For one missed strike, find the press, first anticipation pose, active hitbox, target reaction and return of control. A pose at tick 1 and contact at tick 9 can communicate weight. Eight silent ticks before the pose feel like lost input. Move anticipation first while keeping damage on tick 9. Retest a deliberate dodge against the same attack.

If contact reads weakly, synchronize the target recoil and sound with the hit. Try a brief visual hold on heavy contact only. Check rapid light hits and play muted with shake disabled. If a hold swallows the next command, separate visual freeze from input sampling or remove it.

### Tune one missed jump

At a fixed 60 Hz simulation, a tap arriving four ticks before landing is about 67 ms early. Log the press tick, landing tick, first upward velocity and first visible displacement. If the press was sampled but discarded, try retaining it for four ticks. Consume it once on landing. Test three, four and five ticks early. A deliberate hold through the next landing must not fire another jump unless the game promises auto-jump.

If velocity changes immediately but the sprite stays planted, look for an animation transition waiting on the run cycle. Start the rising pose on launch. If the sprite moves but the jump feels floaty, measure time to apex and descent separately. Try stronger gravity on descent while preserving launch height. Replay a short hop under a ceiling and a long gap with the camera following.

For a drag, keep the grabbed point under the finger. Put the destination preview beside the finger and show why an invalid drop returns. Compare a fast release at the edge with a slow placement. A larger hit region helps near misses but can steal a drop from an adjacent target. Test the shared boundary from both directions.
