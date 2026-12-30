# The 14 standards

Read this when checking a screen against the fourteen standards.

Every screen is checked against all fourteen. Each row is a check with a pass
condition, not a slogan. A screen that misses one is not delivered.

## 1. Understanding

Say what the screen is for in one sentence before drawing anything, and what the
user should be able to do when they leave it.

**Pass:** the sentence exists, and the wireframe serves it.

## 2. Information architecture and navigation

Where the screen sits in the app, how it is reached, how the user goes back, and
what the back gesture does.

**Pass:** the route exists in the project's router, the entry point is named, and
back is defined (pop, or an explicit exit when pop would be wrong).

## 3. Layout and rhythm

A 4/8 spacing scale, one alignment grid, consistent margins, and nothing placed
by eye.

**Pass:** every gap is a scale token. Two values that differ by less than a scale
step are a bug.

## 4. Typography

A type scale with roles (display, title, body, label), real weights, and a line
height that suits the Arabic and the Latin script in use. The family is the one
the project's theme configures, read from the theme and used everywhere including
the motion preview; no outside font is ever introduced. If the project configures
no font, Cairo is the default.

**Pass:** no size, weight or height written inline; all four roles exist in the
theme; the family comes from the theme.

## 5. Colour

Semantic tokens only (surface, on-surface, primary, danger, success, outline),
each with a contrast-checked pair. WCAG AA at minimum: 4.5:1 for body text,
3:1 for large text and for UI boundaries.

**Pass:** every colour is a token, and each pair has a measured ratio.

## 6. States

Loading, empty, error, offline, partial and success, designed before the happy
path is finished. A skeleton that mirrors the real layout, not a centred
spinner.

**Pass:** all six states exist as widgets, and the skeleton has the same blocks
in the same places as the loaded screen.

## 7. Forms

Labels that stay visible, inline validation on blur rather than on every
keystroke, the right keyboard and input type, a clear disabled and submitting
state, and an error that says what to do.

**Pass:** each field has a label, an error slot, and an input type.

## 8. Accessibility

Touch targets of at least 48dp, semantics on everything interactive and
everything that conveys meaning, working at 200% text scale without clipping,
and a reduced-motion path.

**Pass:** a screen reader pass over the widget tree, and one build at 200% text.

## 9. Feedback

Something happens within 100ms of every touch: a press state, a ripple, a
skeleton, a progress line. Nothing that takes longer than a second runs without
telling the user.

**Pass:** every interactive element has a pressed state and a result state.

## 10. Content

Real domain content, not lorem and not "Item 1". No hardcoded user-facing
strings in widgets: they live in one place the project can localise. Right-to-left
is the default reading direction here, so alignment, icons and numerals follow it.

**Pass:** zero literal user-facing strings in `presentation/`, and a build in RTL.

## 11. Performance as experience

The screen opens without jank, scrolls at frame rate, and holds no widget or
listener it does not need. Detail in [performance.md](performance.md).

**Pass:** no dropped frames in a profile-mode scroll, and no unbounded list.

## 12. Consistency

Reuse what the project already has: the same component for the same job, the
same spacing, the same wording for the same action. A new component needs a
reason in one line.

**Pass:** every component is either reused from the project or justified as new.

## 13. Edge cases

Long text, a missing image, a very small and a very large screen, one item and a
thousand, no permission, a slow network, and a user who taps twice.

**Pass:** each case named, and either handled or explicitly out of scope.

## 14. Verification

A widget test for the states, the captured matrix from [capture.md](capture.md),
and the audit report from [audit.md](audit.md) with its findings and their
evidence.

**Pass:** `flutter analyze` clean, tests green, the capture matrix complete, and
the report attached.
