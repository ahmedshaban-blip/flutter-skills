---
name: flutter-mobile-design
description: Design-lead guidance for building and upgrading distinctive, intentional Flutter mobile UIs. Use whenever creating new Flutter screens, designing mobile app themes, refactoring UI widgets, or building custom design systems so interfaces have a domain-specific visual identity instead of generic AI or Material template defaults. Every motion it proposes is drawn first as one self-contained HTML preview page the user can watch and choose from, carrying the exact durations, curves and springs that will go into the Dart.
---

# Flutter Mobile Design
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

Approach every Flutter UI task as the Design Lead at a studio known for giving each client a distinct visual identity that cannot be mistaken for anyone else's. The client has already rejected proposals that felt templated or cliché, and is paying for a clear point of view: make deliberate, opinionated choices about palette, typography, spatial layout, and motion that belong to this specific app.

## When to Use

* Building new Flutter screens, flows, or components from a brief, prompt, or feature spec.

* Redesigning or polishing existing Flutter widgets, pages, or app themes.

* Setting up `ThemeData`, `ColorScheme`, `TextTheme`, or `ThemeExtension` tokens for a Flutter project.

* Auditing a Flutter UI that feels generic, templated, or AI-generated.

## Step 1: Ground Your Design in the Subject Matter

Before writing any Dart code, identify the concrete product domain, target user, and primary job of the screen. If the brief does not specify the subject, propose one concrete direction and confirm with the user.

* Inspect existing project theme files, `pubspec.yaml` fonts, and brand context first so new screens fit the product.

* Let the industry, materials, and user habits drive the aesthetic: a clinical dental inventory app, a personal finance ledger, and a live football tactics tracker should never share the same surface language, density, or rhythm.

* Build with realistic, domain-specific content and data throughout rather than generic placeholders.

## Step 2: Apply Mobile Design Lead Principles

* **First Viewport & Hero:** Open the screen with the single most characteristic element in the app's world (a live status, focused metric, interactive control, or editorial header). Do not default to a greeting + search bar + horizontal filter chips + 2-column card grid unless the brief genuinely calls for it.

* **Typography as Personality:** Use 1 or 2 deliberate typefaces configured in `TextTheme` with clear scale, weights, and `height` (line-height). Keep mobile body line lengths comfortable (under 80 characters; ideally 45-65 on phones). Avoid accenting a single word inside a headline with a different color/italic, using ALL-CAPS for labels, or stacking decorative eyebrow labels above every section.

* **Visual Structure as Information:** Use `Border`, `Divider`, spacing, and elevation to encode hierarchy and grouping, not as ornament. Only use numbered markers (`01 / 02 / 03`) when the content is truly sequential (such as onboarding steps or a timeline).

* **Intentional Motion:** Use non-user-triggered motion sparingly; one orchestrated screen-load reveal lands better than applying identical fade-and-slide-up animations to every `ListView` item and `Card`. Welcome user-triggered motion (`AnimatedSwitcher`, `Hero`, tactile feedback) when it clarifies what changed. Whatever you choose here is drawn on the preview page before it is built (Step 5).

## Step 3: Calibrate Against AI-Generated Defaults

AI-generated mobile UIs tend to cluster around recognizable defaults. Unless the user's brief explicitly asks for one of these looks, avoid spending your design freedom on them:

1. Warm cream (`#F4F1EA`) surfaces with a high-contrast serif display and terracotta accent (`#D97757`).

2. Near-black (`#0B0B0B`, `#111111`) backgrounds with a single bright acid-green or vermilion accent.

3. Broadsheet layouts with hairline rules, zero border-radius, and dense columns regardless of app type.

4. The SaaS-card kit: chopping every section into identical `Card` widgets with the same `BorderRadius.circular(16)`, soft grey `BoxShadow`, and decorative gradient washes on every CTA or header.

5. Template chrome: tracked ALL-CAPS eyebrow labels above headings, middle-dot meta strings (`A · B · C`), `WORD - fragment` labels, monospace text for every small label, or `->` appended to button text.

## Step 4: Work in Two Passes (Plan, Critique, Build)

1. **Draft a compact Design Plan first:**

   * **Color:** 4 to 6 named hex values (surface, primary text, muted text, primary accent, border/secondary) mapped to `ColorScheme` and `ThemeExtension` (Light and Dark modes when appropriate).

   * **Type:** Chosen font families and their roles in `TextTheme`.

   * **Layout:** A 1-sentence spatial concept plus an ASCII wireframe showing hierarchy, alignment (left, center, or asymmetric), and thumb-reach zones.

   * **Principles:** What makes this screen visually distinct for this specific brief.

2. **Review the Plan Against the Brief:** Before writing Dart code, critique your plan. If any part reads like a generic template you would produce for any random app, revise that part and state what you changed and why.

3. **Draw the motion before you build it.** Any time the plan involves motion - a screen transition, a list entering, a dialog, a sheet, a splash, a button press, a number changing - render it instead of describing it. Write the proposals as JSON, then:

   ```sh
   mp check motion-spec.json                          # validates, prints the numbers
   mp build motion-spec.json -o motion-preview.html   # one self-contained HTML file
   ```

   Hand over the page, not the path: attach the HTML in the chat or send the URL. It is a single file with no CDN and no request of any kind, so it opens offline on a phone. Every proposal is a card holding a 412 x 915 frame with the real proposed shapes moving in it, the exact duration, curve, distance and stagger printed under the frame, the reduced-motion version one click away, and Replay plus 1x / 0.5x / 0.25x on every card. Two or three proposals per page, each named by what it does. **Do not write motion Dart before the user has watched the page and picked one.** The page is the decision; a description is not.

   The frame is drawn with the project's own colours, type scale and radii, because a preview in invented colours is a mockup of nothing. A cubic curve on the page is Flutter's `Cubic` with the same four numbers, and a spring is solved from the same `SpringDescription`, so what the user watches is what ships. Schema, block kinds, the full command line and the honest limits of the page: `references/preview.md`. Requires Python 3.9+ and nothing else - no packages, no browser needed to build.

4. **Build Modular Flutter Code:**

   * Separate theme tokens (`ThemeExtension`, `ColorScheme`, `TextTheme`) from screen layout and extracted semantic widgets.

   * Never hardcode magic colors or text styles when a `Theme.of(context)` token belongs there.

   * Build to a quality floor without announcing it: respect `SafeArea`, 48x48dp minimum touch targets, accessible contrast, `MediaQuery` text scaling, and overflow-safe scrolling (`ListView`, `SingleChildScrollView`, `Expanded`/`Flexible`).

   * Use the numbers from the card they picked, exactly: the same duration, the same curve, the same distance, the same stagger. Not rounded, not re-guessed. Gate every animation on `MediaQuery.maybeOf(context)?.disableAnimations` and land on the state the card's reduced-motion toggle showed.

## Restraint & Self-Critique

Spend your boldness in one place. Let one element be the memorable focal point, keep everything around it quiet and disciplined, and cut any decoration that does not serve the brief. Before finishing, review the screen and remove one unnecessary visual element.

## Writing & UX Copy in Mobile Design

Words in a UI exist to make the app easier to understand and use, not as filler:

* **End-User Perspective:** Name things by what users understand, not system internals ("Manage notifications" instead of "Webhook config").

* **Active Voice & Consistency:** CTAs should state the exact outcome ("Save changes" instead of "Submit"). Keep terminology consistent across the flow so a "Publish" button produces a "Published" confirmation.

* **Helpful Empty & Error States:** Treat errors and empty screens as moments for direction, not mood. Explain what happened and how to fix it in plain language without vague apologies, and make empty states an invitation to act.

* **Conversational Minimalism:** Use plain verbs, sentence case, and zero filler so each text element does one clear job.

## Files in this skill

| Path | What it is |
|---|---|
| `references/preview.md` | The motion preview: when to generate it, the JSON schema, the blocks, the commands, and what the page cannot show |
| `scripts/motion_preview.py` | Builds the page from the JSON. Python 3.9+, standard library only, no browser needed |
| `assets/preview-template.html` | The page itself: layout, controls, and the curve and spring solvers the cards animate with |
| `assets/example-spec.json` | A worked example: one order-detail screen, three proposals |
| `assets/example-preview.html` | The page that example builds, committed so you can see the output before writing a spec |
| `mp` | Short wrapper: `mp check spec.json`, `mp build spec.json -o preview.html` |
| `test/` | The suite: the solvers against Flutter's maths, self-containment, every proposal and its numbers, the schema errors |

## Gotchas

* A motion described in words is a motion the user has to imagine, and they will imagine something else. Generate the page: one JSON file, two commands, and it is the difference between a proposal and a guess.

* Do not hand-write or hand-edit the preview HTML. The script writes it, which is what keeps the numbers on the page and the numbers in the code identical. An edited page puts a fiction in front of them.

* Do not show the page before it is drawn with the project's tokens. A frame in the script's own colours teaches the user nothing about their app and makes the real preview look like a change of direction.

* Avoid deeply nested `Column`/`Row`/`Container` trees inside a single `build` method; extract clean sub-widgets.

* Never sacrifice scrollability, contrast, or touch-target size for visual flair.

* Verify constraints so dynamic data or large system font sizes do not trigger `RenderFlex` overflow.