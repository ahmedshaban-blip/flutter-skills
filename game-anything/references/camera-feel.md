# Camera and game feel

## Budget the view in seconds

Measure the useful space ahead after reserving UI and touch controls. A turn visible 18 m ahead at 15 m/s gives 1.2 s to read and act. Subtract braking or steering time. If the sign disappears behind scenery for half that interval, increasing contrast alone will do little.

Start with the frame steady. For a follower, keep a small neutral area and anticipate the useful direction. Smooth by elapsed time with a blend of 1 − exp(−dt / τ). A longer τ delays a reversal. Cut on teleport, clamp against the viewport extent at the current zoom and test backing into a wall.

Compare the same approach at low and high render rates. Pause on the last safe input. Check the target stays visible during impact and in reduced motion. Composition.

For a browser camera, check the [3D scene scale and renderer](threejs.md) before compensating with a wider lens.

### Further reading

[Test a moving frame during aiming](assets.md#framing)

visual

[Follow and exposure implementation](animation.md#source-examples) includes focus blending and bounded shake.

Camera and game feel


## Camera and game feel

Start with the core verb at the actual play size. In a workshop crane game the view must hold the hook,
the receiving shelf and the gap to cross. The camera can follow the hook between shelves, then settle
enough to read the latch and its consequence. Put the test framing in the art bible, using the
[opening and staging procedure](art-direction.md#0-the-playable-scene).

### 1. Frame the decision

Draw a safe rectangle in CSS pixels for each supported aspect ratio after reserving visible HUD, captions
and thumb controls. List the subjects that must fit together at the opening, a crowded decision, contact
and the result. If a subject must leave the frame, use a steady edge cue or a player-controlled reveal.
Check the same moments in both locales. Give fixed framing a trial first when all useful information fits.

For a following view, author a neutral area, a lead in the direction of useful information, limits, and
an explicit cut on reset or teleport. A first pass for continuous side-view movement can reserve a
central 20% of the viewport as the neutral area and lead by up to 10% of its width. Use elapsed seconds
to smooth and measure screen-space lag after a reversal, at low and high frame rates. As a diagnostic,
drive the same 2-second movement at 30, 60 and 120 draws per second. Compare the subject's screen
position at 0.5, 1 and 2 seconds and mark any moment it leaves the safe rectangle. At map limits,
account for viewport extent at the current zoom.

For a 3D following view, test the target-to-eye path against opaque geometry. Establish a minimum
distance and safe near plane, move the eye in promptly on obstruction, and ease it back when clear.
Run into a wall, turn in a corner and go past a doorway twice. Verify the player can still aim or touch
the relevant object. Start with the existing 3D camera kit where it
fits. Project hit targets, nameplates and bubbles from the current drawn camera and pose. View changes
may move the display coordinates. Camera-dependent inputs still submit a stable world action.

### 2. Give the core verb a visible answer

Wire feedback to accepted action and committed outcome events. Measure from normal input to the first
visible acknowledgement. Use the harness's 100 ms design target, then check the same event at its
contact and settled frames. Keep the cause and changed object visible through all three.

| Moment | First pass to try in the crane scene |
| --- | --- |
| Accepted input | Hook outline tightens on the next draw and the requested motion begins |
| Routine contact | Pin and socket meet, one brief local mark appears and the shelf load updates |
| Decisive contact | Hold the contact pose briefly, keep the shelf load legible and play one distinct sound |
| Failed contact | Show the hook pass the socket with a steady gap cue and leave the next attempt available |

For effect timings and reduced alternatives, use the [existing feel budgets](ux-flow.md).
Start with two channels and look for the smallest cue that identifies the result. Keep hit-stop on the
presentation track and keep the simulation and input live. Reserve shake for consequential events.
Keep HUD anchors steady. Play two impacts in quick succession and verify input is retained, effects
settle, and rest position is exact. In reduced motion, use a steady contact mark and stable framing,
with the same actionable information and outcomes.

### Checks

```sh
ga validate "$game" --only render,world,anim,feel,notext
ga record "$game" --serial --trusted-input
```

Set `game` to the package directory. Use `--only env` as well if a camera-relative action changes the
shared input path. The browser diagnostics sample visual feedback and latency. The `feel` latency probe
uses clickable `data-ga-action` targets. For other controls, measure from input timestamp to the first
frame with a visible acknowledgement during normal play. Measure the selected camera route, including
the corner and reversal, and play once with reduced motion and sound off. Record acknowledgement time,
camera mode, viewport, locale, clipping or occlusion and a replay or clip timestamp. Give the visual
reviewer the four bilingual opening views, the decisive mid-play frame and the result frame from this
build. Use a normal-speed clip for motion that a still cannot show.


## Visual and spatial design

A game scene should help the player locate the action, read relevant state and anticipate consequences. Follow the requested visual style, audience and devices. Choose a consistent scale, viewpoint and light direction for reusable art.

### Let the scene support play

Choose a viewpoint, scale and visual direction around the player's activity. Check the playable area from the actual camera with a character or controllable object at its intended size. A surface, route, gap, obstacle or object should communicate how the player can interact with it. Look for depth ambiguity, hidden contact points and important objects that become too small during motion.

In 3D, test approach, turning and interaction from the positions the player can reach. Distinct foreground, playable space and background help maintain orientation. Use lighting and motion to reveal the active area and changes caused by play. In 2D, board or interface games, use layout, grouping and transitions to make the same relationships readable.

An establishing view can invite curiosity, then yield to a camera that supports control. A new sightline or a change caused by the player can make the scene worth exploring. Inspect whether a visual event helps the player perceive what happened and find a next action.

### Compose around the next action

In a rooftop kite game the player needs to see a passing gust and where the line will snag. At the instant the player must release, can they still see the line meeting the chimney? A wider view may reveal the gust but shrink the knot until the moment of release is guesswork. Try shifting the view toward the line under tension and returning it gently when slack.

Approach from behind the chimney, reverse direction quickly, then try at the narrowest supported screen width. Compare the moment a safe opening first becomes readable with the last moment steering can matter. A warning visible for 0.4 seconds cannot support a turn that needs 0.6 seconds unless an earlier cue lets the player anticipate it. Check the timing in motion.

Try the action with a fixed view. If walking around the object reveals nothing, decide whether depth should change the interaction or simply support atmosphere. A fixed camera can be the better tool for precise alignment. Preserve orientation when the camera hands control back.

### Build a small visual vocabulary

Use shape, position and contrast to distinguish interactive objects. A handle can share a consistent shape across machines. Locked objects can retain their identity while showing the obstruction. Hover alone cannot communicate an essential state on a touch device.

Match borrowed assets by silhouette, perspective, outline thickness, texture density and apparent size. A coherent set of simple shapes can support a scene while specific art is being replaced. Place one character, one prop and one environment piece together at gameplay scale before expanding the set. Inspect their actual contact, shadows and overlap.

### Reveal state through the scene

Let a lever point toward the connected route. Let a loaded cart sit lower or visibly hold its cargo. These changes help the player connect an action to the rule. Keep essential counts readable when objects overlap. Use a compact label when the state cannot be conveyed reliably through shape or motion alone.

Stage an important event with a clear focal point. Give the target room to react. Return attention to the next playable cue after the event. A long victory effect on every small action can break the rhythm.

### Check real layouts

Inspect the requested desktop and phone sizes with actual game text and populated scenes. Check the smallest essential label, the longest phrase, full inventory and an error message. Test pointer or touch hit areas through normal use. Reflow panels and reserve scene space before shrinking everything. Keep important cues visible through animation and during recovery.

Screenshots show composition at one moment. Play through movement, overlays and transitions to see whether that composition remains useful.
