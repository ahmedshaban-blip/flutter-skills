# Anti-AI-slop

Read this when scanning a screen for the AI-slop defaults, or judging a finding.

Strict, in two stages: prevent, then judge. The list below is banned without
exception unless the user asked for that exact thing himself.

## Banned

**Colours**

1. Cream with terracotta.
2. Black with neon green.
3. Purple gradients, and a gradient on every CTA.

**Templates**

4. A hero in the middle of the text above three cards.
5. Every section a card with the same radius and the same shadow.
6. Eyebrow labels in all caps.
7. Dots between words.
8. Monospace for every small label.
9. An arrow at the end of the button text.

**Defaults**

10. Inter as the default font.
11. Images and emoji standing in for icons.
12. Glassmorphism on everything.

**Substance**

13. Any element that does not serve the task.
14. Any screen where you could put another app's name in place of this one and
    it still works.

## Required

These are the positive condition, and they matter more than the bans:

- One written concept, in one line, before the layout.
- One signature element that belongs to this domain and could not be lifted into
  another app.
- Real content, not lorem.
- Decisions justified by reason, not by taste.

## How to prevent it

Three checks, in this order. Each finding is labelled, and a finding is never
softened by calling it a preference.

**1. Automated scan of the code.** One pass over the files the screen touches,
looking for the known colours, a repeated radius, gradients, the default font,
and the banned patterns above. It reports `file:line`, not a paragraph.

```
rg -n "0xFF|Color\(0x" lib/features/<feature>
rg -n "BorderRadius.circular\((\d+)\)" lib/features/<feature>
rg -n "LinearGradient|RadialGradient|SweepGradient|Shimmer" lib/features/<feature>
rg -n "fontFamily:\s*'Inter'" lib
```

**2. Visual check on a screenshot** at real size, not on a description of the
screen and not on the wireframe. Look at the pixels: rhythm, alignment, contrast,
what draws the eye first.

**3. Review against the brief.** Any part that would suit another app goes back
to the UI Designer.

## How to judge

Every note carries one of two labels:

- **confirmed from the code** - there is a `file:line` behind it.
- **likely from reading** - it is a judgement from the screenshot or the code
  shape, and the reason is stated.

No delivery carries a first-degree tell from the banned list. A second-degree
one (a hint of the pattern without the full template) is reported, with what
would remove it.
