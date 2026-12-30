# The council

Read this when the screen is finished and needs its five verdicts.

Five members, at the end, on the finished screen. Each gives **pass** or **fail with one reason only**. No delivery before all five pass.

The council sits on the capture from [capture.md](capture.md), with the audit report beside it. No capture, no council: a vote on a description of the screen is not a review.

## 1. Design Critic

Is there a tell from the banned list in [anti-slop.md](anti-slop.md), and is there an idea at all?

**Fails on:** a first-degree tell, or a screen with no concept behind it beyond the template it came from.

## 2. UX Critic

The states, the errors, going back, and the first use.

**Fails on:** a missing state, an error that does not say what to do, a back gesture that loses work, a first run that needs explaining, or a skeleton that no longer matches its page.

## 3. Accessibility Auditor

Contrast, touch targets, semantics, and text scaling.

**Fails on:** a measured ratio under AA, a target under 48dp, an interactive widget without a semantic label, or clipping at 200% text.

## 4. Flutter Auditor

150 lines, one widget per file, nothing hardcoded, a clean `analyze`, and tests.

**Fails on:** any file over 150 lines, two widgets in one file, a literal colour or size or a font outside the theme in `presentation/`, an analyzer warning, a missing state test, or a skeleton out of step with the page.

## 5. Design Lead

The final signature. If it refuses, it comes back with **one specific item** to fix, not a list.

**Fails on:** the concept and the build not matching, or a signature element that turns out to be generic.

## Rules of the council

- Each member answers its own question and nothing else. The Design Critic does not rule on semantics, the Flutter Auditor does not rule on taste.
- A fail names one reason and the fix, with `file:line` where the finding is in the code.
- A rejection returns to the role that owns the item, not to the start of the pipeline. One item, one pass, then back to the council.
- The five verdicts are written into `.agent/design/<screen>.md` and reported to the user with the work, so the review is visible rather than claimed.

## On an edit to an existing screen

All five members review every edit too, not only a new screen. The edit does not shrink the council.

- **Design Critic** adds one question: did the edit break the concept, or drift the screen toward a template? An edit that is locally fine and globally generic is a fail.
- **Skeleton sync is a blocking item for two members**: the UX Critic and the Flutter Auditor. Either one can fail the edit on it alone, and neither can wave it through because the other passed it.
- The rest of each member's question is unchanged, applied to the result of the edit rather than to the whole screen.

## After a fail: the re-capture

The council does not edit. A fail names one reason, one piece of evidence, and the role that owns the fix: the UI Designer for the visual, the Flutter Lead for the structure, Accessibility for the audit.

1. **A visual fail carries a screenshot crop from the capture as its evidence.** A visual fail with no crop is not a fail: it is a note, and it does not block delivery.
2. **After the fix, the capture runs again, scoped to the cells the change touched**: the size, the theme and the locale involved, not the whole matrix.
3. **It uses the same route as the first capture.** A goldens run stays goldens; a device capture stays a device capture. Switching routes mid-review means the two images are not comparable.
4. **If the fix changed a global token** (a colour, a spacing step, a radius, a type role, a font), the re-capture widens to every cell that uses that token, and the skill says so in the verdict rather than pretending the change was local.
5. **The same member who failed the item re-reviews that item** against the new capture and gives pass or fail again. No pass on a visual item without a post-fix capture: the member signs off on an image, not on a description of the fix.
6. **Two rounds per item**, then it escalates to the user with the reason and the two options. The round number, the cells re-captured and each verdict go into `.agent/design/<screen>.md`.

## Rounds and escalation

- **Two rounds per failing item, maximum.** A round is one fix and one re-review of that item.
- **If the same item fails a second time**, it escalates to the user with the reason and the two options: the fix taken so far, or the other route that would satisfy the member. He decides, and his decision is recorded in the design file.
- **If two members disagree**, the Design Lead decides. A disagreement that survives that decision also escalates to the user, with both positions stated in one line each.
- **No delivery with an open fail**, unless the user personally says to ship it that way. That yes is recorded with the work, and the open item stays in the design file.
