# Localization

## Translate an action in context

Pair the label with the scene before and after the action. A switch labeled Open may break a circuit while an open valve starts flow. Keep object, verb and result distinct. Reuse a term when the player needs to connect a clue to a later control.

Stretch a translation and test maximum counters at the smallest viewport. Treat shapes and line breaks as font-dependent. Measure after fonts load. Keep numbers and key names grouped in mixed-direction strings. Mirror navigation where appropriate while preserving a physical left-turn cue.

Change language mid-choice. Check the selected option and elapsed time survive. Keep authored prose separate from identifiers used for save data and play rules.

### Further reading

complex text · native reader review

Game localization


## Game localization

Use the locale and device promises declared in `ga.json`. Catalogue releases require `zh-CN` and `en`. At the style review, write the title, goal and first action in every shipped
language. At greybox, play each opening through a result and retry. At the
slice and after material copy changes, hand the current build to an independent
reviewer using Native-reader review.

### Write from the scene

Give each line a stable key and a short note covering who says it, when it
appears, what the player can see, what they need to do, and which variables it
uses. Write each locale from that note. Check that the versions promise the same timing,
cost, choice and consequence. Put the prompt on the object or at the moment
where it helps. Show the rest through the world and its reactions.

- **简体中文。** 先想玩家这会儿在做什么。按钮写「收线」，浮漂一沉再说
  「咬钩了，收线！」。主语清楚时可以省略。对白让人听得出是谁在说话，
  失败提示说清眼前发生了什么。少用「进行」「已成功」「请您」和凭空造出来的名词。
- **English.** Put the action first. Use “Reel in” on the control and “Fish on! Reel in.” when the float
  actually dips. Use contractions in speech where the character would. Give a
  real cause in a loss line when the player can act on it, as in “The line went slack.”
- **Names and titles.** Name objects after what players point at. Choose names a
  character can say out loud and keep them tied to the setting. For example, one
  neighborhood grocer could be called 「周叔」 in a speech tag and “Mr. Zhou” in
  English. A game about late shop hours could be 「夜班便利店」 and “Corner Shop After Dark”.
  Read the title alone and see whether a newcomer can guess the place or activity.
  Keep a shared spelling for a recognized brand, model or name where it helps players.

### Voice and fit

Take the voice from the approved art and play. Choose a short line for each
speaker at a routine moment and under pressure. Use these as starting points.

| Style pack | Voice | 简体中文 | English |
| --- | --- | --- | --- |
| Cozy Pixel | Familiar, small acts of care | 「留两颗给奶奶。」 | “Save two for Gran.” |
| Ink and Paper | Spare, measured, tied to the scene | 「水静了。抛吧。」 | “The water’s still. Cast now.” |
| Textured Wash | Close observation, gentle timing | 「再等等，快放晴了。」 | “Give it a moment. The sky’s clearing.” |
| Low-poly Diorama | Practical calls from people at work | 「把梯子靠这儿。」 | “Rest the ladder here.” |
| Flat Vector | Direct, brisk, easy to scan | 「下单：6 箱」 | “Order 6 cases” |
| Bold Comic | Strong verbs, short bursts at impact | 「抓稳！要撞了！」 | “Hang on! We’re going to hit!” |
| Monochrome Dither | Brief, precise equipment feedback | 「断路。换根线。」 | “Open circuit. Swap the wire.” |
| Toon 3D | Playful barks timed to physical action | 「看脚下，桃子滚了！」 | “Watch your step! Peach on the loose!” |

Start with these copy budgets, then measure with the actual font and smallest
shipped view. The first screen also follows the existing `copy` checks.

| Surface | 简体中文 target | English target | Fit to prove |
| --- | --- | --- | --- |
| Title | Up to 14 characters | Up to 8 words | Clear in the title treatment |
| Action, meter label | 2–6 characters | 1–3 words | Fits with icon, number and focus ring |
| Prompt, anchored bark | 8–18 characters | 4–10 words | One thought, up to two short lines |
| Result cause or next move | 12–26 characters | 6–14 words | Reads above the retry control |

Set a budget for each tight box in actual pixels or lines. Test the largest
substitution, the longest approved name and the crowded state. Give the text
room or edit the line if it clips. Preserve readable type and accessible labels.

### Keep terms and tables aligned

Assign one concept ID to each name or term that needs to stay consistent. Keep
its meaning, context, approved forms, permitted variants and the keys where it
must appear in the game glossary. When a name is inserted with a variable,
check the name's own table key and read the assembled line in play.
Register the words a player must understand to decide. Bind each deciding
concept to its dictionary key and the first affected object. Keep the full
accessible name when a later label uses a short form, and show the localized
unit beside each deciding quantity.
See Glossary, pseudo-locale and extra locales for a
working example, exact command and integration steps.

Run `npx --no-install ga verify <dir> --only i18n --json` for table coverage and
matched browser replays. Use `--only copy` for the plain-language opening and
live term introductions. Follow candidate findings into the scene and decide
which need a copy, layout or rendering fix.


## CJK, Latin and bidirectional game text

Use this recipe when adding a script or revising the HUD, captions or dialogue
around long player-facing values. Start on a game copy and keep the original
languages available. Use the locale toolkit for table shape,
terminology and pseudo-locales.

### Keep the decision the same in every locale

1. Declare the shipped tags and default in `ga.json.i18n`. Keep `en` and
   `zh-CN` and add the new table with the same keys, placeholder names and leaf
   types. Use the exact supported tag from `?lang=` or the manifest default.
2. Render a whole message from a translated template. Give each placeholder a
   meaning and bounds, such as a model code, up to 99 deliveries or the longest
   accepted berth name. Let the translator order the slots. Format numbers and
   units from the same raw values with the active locale where appropriate.
3. Keep the original in-game picker available. Mark the live control with
   `data-ga-locale-switch`. Change `html.lang`, set `html.dir` from the loaded
   locale's direction and redraw the current run. Refresh text, captions and
   accessible names. Keep the active control and focus usable without moving
   the game to a different rule state.
4. For each language in scope, replay a fixed seed and the same action IDs
   through the result and retry. Compare observable state, phase, status and
   legal IDs after each move. When a mid-run switch is supported, compare these
   values immediately before and after the switch and continue that trace.

### Let text shape and wrap

| Text | Layout recipe | Check in play |
| --- | --- | --- |
| CJK | Let the text engine break at the language's normal opportunities. Use the relevant `lang` on mixed-script passages and allow the box to grow. | Check a long line without spaces, opening brackets at line ends, closing punctuation at line starts, embedded Latin tokens and the line's final cue. |
| Latin | Wrap at words first. Allow a truly long unbroken value to wrap using `overflow-wrap: anywhere` where it can safely be read across lines. Allow flex and grid children to shrink and rows to grow. | Check long compounds, accents and a line with the widest plausible substitutions, at the actual font and UI size. |
| Arabic or other RTL text with Latin runs | Set base direction on the container and use logical layout properties, such as `padding-inline` and `text-align: start`. Isolate interpolated values in DOM text with `<bdi dir="auto">` for names or `<bdi dir="ltr">` for a known LTR code. Insert values as text nodes. | Read joining and marks, brackets, decimal separators, signs, units, codes and sentence punctuation around slots. Tab through the resulting layout and check physical map directions. |

Leave a real arrow or compass direction tied to the map. A reading-order
affordance, such as going to the next dialogue page, can change direction
with the interface. Keep sequence and focus order in the markup as layout
reflows. Test both when a narrow column stacks the controls.

For text drawn into canvas, use the active locale's base direction on the
drawing context and shape each line as a whole using a renderer with script
support. Keep logical text order. Use a text layout path that understands
line breaks, bidi isolates and the font's shaping. Where only plain text
is available, wrap a known LTR value in LRI/PDI and an unknown-direction
value in FSI/PDI, keeping the pair inside one logical text span. Drawing
each character separately can break letter joining, marks and visual order.
Check glyph fallback and line metrics after the actual fonts are ready.
Put essential text and controls in DOM when the renderer cannot supply a
legible, operable equivalent. [Canvas equivalents](accessibility.md)

### Handle the longest values

Exercise the longest permitted localized name, largest number, narrowest
viewport and largest supported text size together. Reserve lines for action
labels, hazards, amounts and the reason for the result. Reflow, expand the
panel or shorten the surrounding phrase while retaining the decision cues.

Use a compact representation for secondary information when the player can
open the full value. A cargo log can show the last two digits as an explicit
suffix and expose the full identifier in a native disclosure. For an arbitrary
label with a constrained width, measure against the loaded font and cut on
grapheme boundaries, for example using `Intl.Segmenter(locale, { granularity:
'grapheme' })`. Measure the candidate with its ellipsis and applicable text
direction. Keep abbreviations outside translated action IDs and never cut in
the middle of an isolate. Make the full value available to pointer, keyboard
and touch users and check that assistive technology reads it in context.

### Play the harbor copy

Two language choices switch in-page. Arabic adds a
right-to-left HUD while the fixed map retains its route. Sail moves the boat
to the next stop and Wait counts a move without advancing it. Four sails
deliver the parcel. The cargo record shows the suffix `…-07`; its disclosure
shows the full code and long destination in each script.

To apply the same layout in a different checkout, put the following mixed
record into an existing playable copy and keep its rules module unchanged.
Place the code in a `bdi` with `dir="ltr"` and the destination in a `bdi`
with `dir="auto"`. Insert the literals and slots in the order in the table.

| Locale | Record template | Destination sample |
| --- | --- | --- |
| `zh-CN` | `货号 {code}，送往「{dockName}」。` | 旧钟楼下的夜班交货泊位（西段） |
| `en` | `Parcel {code} is bound for {dockName}.` | The Night Dispatch Berth beneath the Old Western Clock Tower |
| `ar` | `الطرد ({code}) متجه إلى {dockName}.` | مَرْسى التسليم الليلي تحت برج الساعة القديم في الجهة الغربية |

Try `RX-0123456789-SPRING-ESTUARY-NIGHT-DISPATCH-07` in the code slot. Set the package path and serve it locally.

```sh
copy=./path/to/harbor-package
node harness/cli/ga.mjs serve "$copy"
```

At the printed address, open `?seed=1001&lang=en`, `?seed=1001&lang=zh-CN`
and `?seed=1001&lang=ar`. Open the cargo record, Sail once and change
language. The run stays at port 1, move 1, phase `outbound`, with
`sail` and `wait` available. Continue with Wait, Sail, Sail, Sail.
The result is `won` at port 4, move 5, phase `arrival`, with no
legal game actions. Retry returns the boat to port 0 and keeps the
selected locale. Repeat with other switch directions, including switching
back to both original locales. The original harbor rules have one terminal
outcome. In a game with several endings, run the poor and informed
choices through their respective results.

### Record automated and player evidence

```sh
copy=./path/to/harbor-package
node harness/cli/ga.mjs verify "$copy" --only input,i18n,a11y --json
```

- **Automated browser replays.** The live input witness operates the declared
  pointer and keyboard cases in the default locale. The `i18n` diagnostic
  checks table shape, sampled DOM layout and script, and replay parity. Its
  recognized picker probe can choose one alternate locale from a given
  starting locale. Exercise every required switch direction in play. In
  canvas-only mode, check the rendered words and switches manually. The DOM
  scanner skips `a11y` for a canvas-only manifest and samples DOM text, touch
  targets and one API-driven action for a DOM package.
- **Viewport simulation.** Inspect the opening at desktop 1280×800 and phone
  390×844 in every locale, the open cargo record after Sail, and the result
  and Retry control. Include the narrowest supported width and 200% text
  size. Record zoom, viewport, fonts, locale, seed, action and the string
  as rendered. Have a fluent reader check Arabic letters, number order and
  meaning in the scene. Native-reader review
- **Physical device and assistive technology.** Record the actual device,
  OS, browser, assistive technology and versions. Use keyboard and one
  thumb on the relevant devices. With a screen reader, find the language
  picker, pick Arabic, play the same trace, open the full record, read the
  delivered status and retry. Record what was announced, focus changes and
  any mismatch with the text or action. A viewport report covers layout;
  the device record covers the input surface and the assistive technology.

Keep the browser replays, visual samples and physical-device findings with the package. Record defects and matched retests with the same seed, action and layout.

### References

- Bidirectional order and isolates. [Standard Annex #9, version 17.0.0, revision 51](https://www.unicode.org/reports/tr9/tr9-51.html)
- Line-break opportunities. [Standard Annex #14, version 17.0.0, revision 55](https://www.unicode.org/reports/tr14/tr14-55.html)
- Grapheme boundaries. [Standard Annex #29, version 17.0.0, revision 47](https://www.unicode.org/reports/tr29/tr29-47.html)

The annexes are copyrighted publications cited under the [standards publisher’s terms of use](https://www.unicode.org/copyright.html).

### Check names and saved games

Try a name mixing Latin letters, digits and Arabic inside a right-to-left sentence. Use a separate bdi element for the name. Check that the sign and unit stay attached to a negative amount. Re-open the same offer in a narrow viewport with the longest supported translation. The amount, risk and confirmation should remain readable together. Confirm keyboard focus moves in reading order.

Load a saved session in another language. Restore stable IDs and quantities and format labels again. If a choice changes because a translated label was used as a key, separate the displayed string from the rule ID. Compare the outcome of the same choice in each locale.


## Native-reader review

Use a fresh session with the strongest model available on the chosen host.
Give the reviewer the build revision, the two direct play URLs, supported
devices, approved style and the intended audience. Give the checklist below
and the location for its report. Keep the builder's conversation and earlier
verdicts out of the session. If the host lacks a browser or the reviewer cannot
read a locale fluently, record the gap and keep that locale's judgment pending.
Mark model findings as model observations.

### First play in each language

Open independent runs of `?lang=zh-CN` and `?lang=en` with normal text and
prompts. Use the same seed through opening, one consequential decision, a
result and retry. Start by reading each language on its own. After each run,
write what you thought the game was, what you tried first, and what caused the
result, in that language. Then compare the two runs and consult the tables,
meaning notes and glossary to locate defects.

- **第一眼。** 看标题、场景和第一句提示，能说出自己是谁、要动什么吗？
  把最难懂的一句原样抄下来，改成眼前这个人会说的话。
- **中文语感。** 把按钮和对白念一遍。动作是否够明白，称呼和断句是否顺口，
  语气是否像这个角色？看输赢提示时，玩家能不能说出刚才发生了什么？
- **English voice.** Say the buttons, prompts and barks aloud. Do they sound
  like this speaker in this situation? Flag translated syntax, vague verbs,
  invented jargon and jokes that change the stakes.
- **Same promise.** Check action, quantity, unit, timing and consequence against
  the replay. For each deciding term, compare two runs at the same seed and
  decision. Point to the first object it affects and record the cost, when it
  applies and what changes after the action. Read the full accessible name in
  the same frame as any shortened label. Check the longest real variable value
  and its unit at the cue where a player uses it.
- **Fit and switching.** Inspect opening desktop 1280×800 and phone 390×844 in
  both locales, plus any smaller supported view, a mid-play frame and a result
  frame. Read the end of the longest line. Look at glyphs, punctuation, button
  focus, canvas or text in assets, captions and accessible names. If there is
  a live picker, switch in the middle of a run and verify progress, current
  goal, legal actions and visible text.

### Record the decision

Return `role` (`localization-lead`), `phase`, `revision`, `verdict`
(`APPROVE`, `CONCERNS` or `REJECT`), `checked`, `findings` and `missing`.
Record the review model and the runs it played. For each issue give the locale,
original text, suggested native line, why it helps, and its UI location or
glossary key. Cite the seed and step or a
screenshot path. Include the observed wording and action evidence when it
changes a player's decision. Give the builder one concrete retest per issue.
Review again after material fixes on the new revision. The review contributes
to the existing playability and newcomer checks.


## Localization toolkit

### The words players need to act

Capture the opening and final decision in each locale. If a circuit action says “open”, include
the switch, wiring and affected lamp in the translator's context. An instruction and the result
can use different words even when they refer to the same switch. Keep the underlying action ID
and rule stable. Play the same trace and compare the localized decision cues at the actual size.

### A glossary the game can check

Set `"glossary": "game/glossary.json"` inside `ga.json.i18n`. Store the glossary
with the game. For each concept include the context and the string keys where
its form must appear. Use JSON Pointers, such as `/dialogue/0/line` for an array
item. Escape a literal slash as `~1` and a tilde as `~0`.

```json
{
  "terms": {
    "float": {
      "meaning": "The piece on the line that dips when a fish bites.",
      "keys": ["/gear/float", "/prompt/watchFloat"],
      "locales": {
        "zh-CN": { "preferred": "浮漂", "avoid": ["鱼漂"] },
        "en": { "preferred": "float", "variants": ["floats"], "avoid": ["bobber"] }
      }
    }
  },
  "shared": {
    "/gear/reelModel": {
      "locales": ["zh-CN", "en"],
      "reason": "Identical model designation printed on the reel."
    }
  }
}
```

Use each preferred term or one listed variant at each listed key. Put a form in
`avoid` if its appearance at those keys would make the concept inconsistent.
The check looks for whole Latin terms and literal phrases in scripts such as
Chinese, and ignores case, full-width variants and repeat spaces. Keep key lists
focused on direct references where a word must appear. `shared` applies at one
key across its listed locales. Use it for things like a named brand or model.
If the strings diverge, update the entry.

#### Register the terms that decide play

Add the concept IDs to `ga.json.i18n.decidingTerms`. A package with one shipped
locale supplies one set of forms. For example, this package introduces carbon
dioxide on the scrubber and later abbreviates it on the meter.

```json
{
  "i18n": {
    "locales": ["zh-CN"],
    "default": "zh-CN",
    "glossary": "game/glossary.json",
    "decidingTerms": ["co2"]
  }
}
```

```json
{
  "terms": {
    "co2": {
      "keys": ["/scrubberGas"],
      "replay": { "object": "scrubber", "variable": "level" },
      "locales": {
        "zh-CN": {
          "preferred": "二氧化碳",
          "short": ["气"],
          "avoid": ["氧气"],
          "units": ["ppm"]
        }
      }
    }
  }
}
```

- Put `data-ga-world-object="scrubber"` and `data-ga-term="co2"` on the affected
  object’s introduction. Use the registered dictionary key to give the full
  name there. Use `data-ga-term="co2"` on each later reading of the same concept.
- Introduce the term before the first frame that uses a short form. Give a
  shortened meter an accessible role and a full name through `aria-label` or
  `aria-labelledby`. The optional `accessible` list adds approved full forms
  for that name. A named accessible object can introduce a term itself.
- When the concept uses a deciding quantity, wrap just the rendered number
  and its unit in `data-ga-term-value="level"` inside the term. Format the
  actual number for the locale. List the unit spellings each locale uses,
  including any singular and plural forms. Unit symbols are case-sensitive.
  Omit `variable` and `units` for a concept without a quantity.
- List a shared symbol such as `½` as the preferred form in each shipped locale
  when it means the same thing in play.

Every informed replay should reach the introduction and any registered
quantity. Both `i18n` and `copy` fail on a missing binding, a blocked or
forbidden marked term, an early or unnamed short form, or a marked quantity
that drops its unit. Read each seed, route, viewport, locale and step under
`details.decidingTerms`. Unselected glossary entries remain advisory.

Read these fields under `suites.i18n.details.diagnostics`.

- `untranslated` marks same-key copy identical across different languages,
  Latin-only multiword lines in Chinese, and any extra locale that exactly
  replays a base locale's sampled visible text. Review names and borrowed words
  in context. Numeric text and standalone named variables need no copy report.
- `glossary` gives the locale, string pointer and concept for each terminology
  finding. The existing `copy.terms` list continues to track unfamiliar
  opening words. Use the shared glossary for deciding terms.
- `reading` gives the longest sentence and lines to reread per locale. English
  has an estimated grade and Simplified Chinese has a density hint based on
  segmented words with four or more Han characters. A short phrase has too
  little text to grade. Other locales get a word count. A dense line merits a
  read in context with the actual speaker and timing.

For a table-only pass, use `localizationDiagnostics(loadPackage(gameDir))`
from `harness/cli/lib/i18n.mjs` and `harness/core/runtime.mjs` in Node. Use the browser
replays for layout and fallback evidence.

### Stress the layout with a pseudo-locale

Use a QA copy of the package. Generate the table from English, using the path
in `i18n.dir` if the game sets one. Run this command from the source checkout
with `qa_game` set to the copy's directory.

```sh
node integrations/skills/ga-localization/scripts/pseudo.mjs "$qa_game/game/i18n/en.json" > "$qa_game/game/i18n/en-XA.json"
```

In an installed workspace the script is also under
`node_modules/game-anything/integrations/skills/ga-localization/scripts/`.
The generator accents text, adds width inside words and wraps each text string
in visible brackets. It preserves object keys, arrays, numeric leaves, markup
tags and entities, and named tokens such as `{fish}` and `{{fish.count}}`.
If the game uses another message syntax, protect that syntax in its generator
and verify each rendered variable. Keep formatting and interpolated values
as functional as they are in English.

In the QA build, let `?lang=en-XA` load the generated table through the same UI
path as English and set `<html lang="en-XA">`. Keep `en-XA` out of
`i18n.locales` and the shipped picker. Temporarily set `"pseudo": true` in
`ga.json.i18n` and run `node harness/cli/ga.mjs verify <qa-copy> --only i18n --json`.
Look in `suites.i18n.details.diagnostics.pseudo` for status, per-viewport
samples and screenshot paths. Compare the same seed and decision at desktop,
the smallest shipped phone and landscape when supported. Check the opening,
the longest label or caption mid-play, both results and retry. An unexpanded
label is a lead to inspect for hard-coded copy. Check canvas text, embedded art,
screen-reader labels, live announcements and scrollable panels directly.
Ship the release tables and runtime without the QA-only switch or table.

### Add a third release locale

1. Agree on an audience and a language tag such as `fr`, and add it to
   `i18n.locales`. Keep Simplified Chinese and English. Add a matching JSON table
   under `i18n.dir` and the new locale's glossary forms. Write from the same
   intent and decision. Keep stable string and action IDs, then check
   interpolation, plural forms, names, fonts and script coverage.
2. Let the runtime's exact supported-tag lookup load the table. A template that
   chooses between English and Chinese with a ternary needs a supported-tag
   list with the manifest's default as fallback. Set the document's `lang`
   and appropriate `dir`. Use the real locale for number, unit and date format.
   Localize the picker, the page title, accessibility text, notifications,
   subtitles and results. If the picker switches in play, save and restore or
   redraw the current run. Keep both base choices directly selectable.
3. For right-to-left scripts, check inline direction, focus order, controls,
   numbers in mixed text, and canvas text alignment. Arrange directional icons
   by what they mean in play. Try the new locale at all shipped viewports.
4. Run the i18n verifier. Confirm the extra locale has browser samples with its
   own document language and the same state and endings as the base locales.
   Exercise all required live switches, longest strings and the correct
   glyphs in the browser. Extend the native-reader review
   with a reviewer who can read the added locale in context.
