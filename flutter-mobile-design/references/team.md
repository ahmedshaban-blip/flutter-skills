# The team

Read this when a screen starts, to see who does what and in which order.

Six roles, one pipeline, one screen at a time. This is not six models working in
parallel: each role finishes, writes a short output, and the next role reads it.
That is what keeps the token cost down and the decisions traceable.

Every role writes its output into `.agent/design/<screen>.md`, one section each,
in the order below. A later role reads the file, not the chat.

## 1. Design Lead

Decides what the screen says in one sentence, and guarantees the screen could
not belong to another app. Takes the final call at the council.

**Output:** one line of concept, plus the single signature element that comes
from this domain and nowhere else.

## 2. UX / IA

The job the user came to do, the steps to do it, what is above the fold, what is
progressive, and what does not belong on this screen at all.

**Output:** the task in one line, the step list, the hierarchy as an indented
list, and an explicit "not on this screen" list.

## 3. UI Designer

The visual system: type scale and families, semantic colours, the 4/8 spacing
scale, radii, borders, elevation, and the components the screen needs.

**Output:** the token set (named, with values), the type roles, and one ASCII
wireframe showing alignment and thumb reach.

## 4. Motion Designer

Decides what actually needs motion: a single element, a group, or the whole
screen, and why. Never motion for its own sake, and never a motion proposal
without a reason in one line.

**Output:** a short list, each row naming the element, its kind (element, group,
whole screen), and the reason. Then the motion gate: ask whether he wants motion
at all, and route the accepted rows to `flutter-motion-design`.

## 5. Accessibility

Contrast, touch targets, semantics, focus order, text scaling, and whether any
meaning is carried by colour alone.

**Output:** pass or fail per item, with the measured value where there is one.

## 6. Flutter Lead

Structure, tokens, responsive approach, files, and tests. Enforces the one
widget per file rule and the 150-line cap.

**Output:** the file list to create or change, the token mapping, and the test
list.

## Handoff rules

- A role never starts before the previous output exists in the file.
- A role never repeats what the previous role decided; it reads and moves on.
- If a role finds the previous decision wrong, it says so in one line and the
  Design Lead resolves it, rather than silently redesigning.
- The whole team runs once per screen. A second pass happens only after the
  council rejects something, and then only for the rejected item.

## On an edit to an existing screen

Gate 0's edit path does not run the whole team as if the screen were new. It runs
the delta, and each role is scoped to what the edit actually touches.

| Role | Runs | Scoped to |
|---|---|---|
| Design Lead | always | whether the edit fits the concept, and what it changes about it |
| UX / IA | always | what is being added, what is removed, and how the page's hierarchy re-orders because of it |
| UI Designer | when the change touches the visual system or adds a component | the tokens it changes and the component it adds |
| Motion Designer | when the change involves motion | the motion the change introduces |
| Accessibility | always | the edit and what sits next to it, not the whole screen again |
| Flutter Lead | always | the files the edit touches, and the skeleton |

All five council members still review the result, as [council.md](council.md)
says. A narrow role list is not a smaller review.
