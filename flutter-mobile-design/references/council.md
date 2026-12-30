# The council

Read this when the screen is finished and needs its five verdicts.

Five members, at the end, on the finished screen. Each gives **pass** or **fail
with one reason only**. No delivery before all five pass.

## 1. Design Critic

Is there a tell from the banned list in [anti-slop.md](anti-slop.md), and is
there an idea at all?

**Fails on:** a first-degree tell, or a screen with no concept behind it beyond
the template it came from.

## 2. UX Critic

The states, the errors, going back, and the first use.

**Fails on:** a missing state, an error that does not say what to do, a back
gesture that loses work, or a first run that needs explaining.

## 3. Accessibility Auditor

Contrast, touch targets, semantics, and text scaling.

**Fails on:** a measured ratio under AA, a target under 48dp, an interactive
widget without a semantic label, or clipping at 200% text.

## 4. Flutter Auditor

150 lines, one widget per file, nothing hardcoded, a clean `analyze`, and tests.

**Fails on:** any file over 150 lines, two widgets in one file, a literal colour
or size in `presentation/`, an analyzer warning, or a missing state test.

## 5. Design Lead

The final signature. If it refuses, it comes back with **one specific item** to
fix, not a list.

**Fails on:** the concept and the build not matching, or a signature element
that turns out to be generic.

## Rules of the council

- Each member answers its own question and nothing else. The Design Critic does
  not rule on semantics, the Flutter Auditor does not rule on taste.
- A fail names one reason and the fix, with `file:line` where the finding is in
  the code.
- A rejection returns to the role that owns the item, not to the start of the
  pipeline. One item, one pass, then back to the council.
- The five verdicts are written into `.agent/design/<screen>.md` and reported to
  the user with the work, so the review is visible rather than claimed.
