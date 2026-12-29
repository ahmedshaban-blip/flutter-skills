# Audio

## Listen for the player's next cue

A sound can confirm a press, reveal a hidden change or express a result. Reserve a recognisable attack and frequency region for an urgent cue. A low engine rumble can mask a low warning. Audition them together at maximum activity on small speakers. Short attenuation of the bed around the warning may preserve more character than increasing every peak.

Resume a suspended audio context on a trusted gesture. Schedule envelopes on the audio clock. Ramp gain to avoid clicks, limit repeated voices and disconnect finished nodes. A frame condition that stays true for a second should rarely launch sixty identical sounds. Trigger on the transition.

For adaptive music, follow a perceptible signal with separate enter and leave thresholds so it does not chatter. Align musical changes to the pulse where useful. Keep safety cues immediate. Retry twice, switch tabs, toggle mute and confirm there is one music bed. Preserve a visible equivalent for essential timing.

### Audition a missed warning

Start with the actual transition. Capture one input that changes risk, another that leaves it unchanged and a retry. If the risk change went unnoticed, search `find_parts` for “船笛” and use `preview_part` with id `harbor-bells` and steps `["button",90]`. The analyser shows a rendered signal. To listen, call `use_part`, serve the game locally and open its returned example path in a normal browser. Click Dock, Risk, Lost and Mute. Compare timing against the picture at low volume.

```js
import {createHarborBells} from './part-harbor-bells/reuse/community/harbor-bells/index.mjs'
const audio = new AudioContext()
const bells = createHarborBells(audio, {volume: .45})
// Inside the first pointer or keyboard handler
await audio.resume()
if (previousMargin > 0 && margin <= 0) bells.play('risk', -.4)
```

Use one context across retries, call `bells.mute(true)` when muted and `bells.dispose()` on teardown. For a silent graph inspect context state, output routing and the envelope start time. Keep a text or shape cue in the same frame. The independent player receives screenshots and controls only. Compare muted play visually and record listening separately. Never attribute sound perception to a screenshot-only player.

### Further reading

[Compare discrete cues with continuous sound](assets.md#short-cues)

accessibility · adaptive music · genre sfx · mix and loudness · recipes · web audio platform

[Web Audio envelopes, voice limits, unlock and mixing](#source-examples)

Sound design, event maps and mix checks


## Audio direction

Read the chosen style pack, the action list and pacing, and the scene’s voice needs. Keep the
audio brief in local evidence and wire shipped audio to the game’s real input and result
frames. Record provenance in `game/assets/manifest.json`.

Sound lets the player feel the action and read its consequence while looking at the world.
A reel clutch giving under load and a fish breaking the surface should sound as different
as they look. Develop the action from the [activity-first reference](game-design.md).
Every sound a player needs for a decision has an equivalent in the scene or captions. Drive
the mix from public rules state. The same rules, actions and outcome checks run headless for
agent play, and audio neither advances the simulation RNG nor leaks hidden information.

### 0. Choose the mood with the style pack

At concept choice, write down the hook's signature sound event, the main physical action,
the visible pressure signal, the payoff and what the player sees with sound off.
At style, start with the audio packs. Audition the style’s recommended
`audio.moodId` against that event and record the chosen palette in the local brief.
Use the pack's music and single licensed effects family. Give the main physical
action a distinctly audible contact that fits the scene. The game director can choose
another pack where pace or the owner’s taste calls for it.

The sound designer maps cues and speech to impact frames, owns the bus and volume
logic, and checks every important cue against its on-screen equivalent. The composer
owns the motif, pressure layers, intro, loop, outro and stingers. One builder can do both
with the staged pack. Once the first playable has rule changes and motion, record their public action events in `design/audio-events.json`. Hand the gameplay programmer event names, a public pressure input,
caption keys and how the episode resets. Hand QA a representative route and the settings
states to exercise.

| Tool path | Capability | Fallback |
| --- | --- | --- |
| `pack-audio` | Checked-in files or pinned assets with verified licence and checksum | `web-audio` effects when fetch or decode fails |
| `web-audio` | Browser Web Audio and local `Tone.js` 15.1.22 | Existing Web Audio recipes for short cues and adaptive music if `Tone.js` is unavailable |
| `ffmpeg-audio` | `npx --no-install ga doctor` detects `ffmpeg` on this host | Browser offline render and the JS BS.1770 meter |
| Generated or recorded material | An available, verified tool and approved rights and budget | The staged set and original score |
| Review | Fresh reviewer with an audible recording or playable build | Spectrogram and descriptions for structural review, owner listening for hearing-dependent judgments |

Use the three audio lines for a custom score or source.
Audio follows the same event map, mixer and review on every line.

### 1. The event table (write it before any sound)

List every **action kind** from `actions(S)` (ids without their trailing number) and every
**world event** the view consumes (`S.events[].kind`), plus win, lose, beat change and warning
thresholds. For each row: the sound recipe, the bus, its role in the hierarchy, when it fires
(on input, or at the visual impact frame), its caption, and its visual equivalent. Rules:

- Every action kind makes a sound **on input** (a UI tick at minimum), even the idle "end day".
- Each meaningful domain consequence (for example, default, shortfall or collapse) has its own
  sound family, distinct in pitch contour and timbre from success sounds (rising = good, falling
  or dissonant = bad), so a player with eyes elsewhere still knows.
- Sounds that carry information are *also* shown: no information by sound alone.
- At most one stinger at a time; stingers duck the beds.

Template and a worked example: `references/audio-md-template.md`.

### 2. Synthesis recipes

Use SFX sets by genre family to plan contact, pressure, consequence
and ceremony audio around the core verb. Synthesis recipes give
oscillator types, frequencies, envelopes,
filters, durations, and the levels measured through the kit's default buses: UI tick, hover,
confirm, cancel, deny, coin, spend, thud, whoosh, warning heartbeat, success and failure
stingers, ambience bed (room tone, crowd murmur), and the adaptive music layers. Every repeated
ordinary one-shot can vary by ±50 cents of pitch and ±1.5 dB of level per play. The kit
drops repeats of the same recipe within 30 ms. Stingers use a fixed treatment by default. Variation randomness lives in the view (`Math.random`
is fine there); **never call the kernel's `rand` from audio**: it advances the game's RNG and
breaks determinism.

### 3. Music direction and ambience

Write the music brief and cue sheet for the style review, before
choosing tracks or composing. Audition real reference tracks and name the specific pacing,
timbre or orchestration to learn from each. Pick one score family, write an original motif
and plan how it changes from exploration through crisis and resolution. Give title, menu,
explore, tension, crisis, win, loss, every public phase and each staged ceremony a cue.
Keep the score below the sound of the player's actions and the world answering them.

Read the chosen [campaign structure](game-design.md) and make a
row per played level ID. Use `tension` as that beat's starting intensity and
`rest.active` and `rest.activity` to decide when to thin the bed and how long to leave
space for the recovery action. Trigger escalation from visible pressure, such as a
worsening gauge. Return to the sparse arrangement on the actual recovery or rest phase.
Give the opening one recognizable phrase and write distinct win and loss treatments.
Estimate dwell from the structure's `minutes`, then check the arrangement against
the player's actual pace and repeat actions in the slice.

Use a verified open score family, compose with the bundled synthesis kit, or generate
variations of one approved motif with a host audio tool. For distinct cues, crossfade on
the shared audio clock at a bar line. Use the music probe to establish coverage and timing.

Use adaptive music and ceremony cues to wire
`audio.music.update(__GA__.phase(), tension)` into the view. Assign phase floors and tie
tension to a signal the player can see. The score blends in bass, pulse and lead as pressure
rises. The kit supports four synthesized layers and sample-aligned decoded stems on its audio
clock. Build an ambience bed from the actual place, such as ripples at the lake edge or air
moving through the workshop.

At the visual reveal, call `audio.music.ceremony(id, options)` with a stable event ID. The
kit starts the stinger on the audio clock and ducks the beds during its tail. Score changes
can lead into a moment. Save the stinger for the moment that the world resolves.

### 4. Mix and loudness

Targets (sources and method in `references/mix-and-loudness.md`):

| Measure | Target | Basis |
|---|---|---|
| Integrated loudness, 60 s representative session | -17 LUFS, accept -20 to -14 | The cited portable-game range is -18 ±2 LKFS and the mobile range is -16 ±2 LUFS |
| True peak | ≤ -1 dBTP | True-peak meter specified in Annex 2 |
| Hierarchy (momentary max per event) | stinger ≈ coin > whoosh ≈ warn > thud > spend ≈ confirm > tick | kit measurement, tune by ear |
| Beds | ambience ≈ -25 LUFS, music ≈ -24 LUFS alone | kit measurement |
| Ducking on stingers | -8 dB, 30 ms attack, release 0.6 s | practice; tune by ear |

Route `ui, sfx, stinger, voice` into master and `amb, music` through the stinger and voice
duck stages into master. The output uses the existing compressor, makeup, limiter and trim.
Provide master, music, effects, mute and reduced audio. Give speech its own control when used.
Use scene captions for decisions players might otherwise miss.

### 5. Timing

- Input acknowledgement within 0.1 s (Nielsen's limit for "instant"): play the UI tick in the
  input handler, not in the next game tick.
- The consequence sound lands on the **visual impact frame** (coin arrives, wall cracks), not
  at the click. Sound may lag the picture slightly but must not lead it: The cited timing standard puts
  detectability at about +45 ms (sound early) and -125 ms (sound late).
- Schedule on the audio clock (`start(ctx.currentTime + dt)`), use `latencyHint:
  'interactive'`, and keep the click-to-speaker estimate (call delay + scheduling + `baseLatency`
  + `outputLatency`) at or under 100 ms.

### 6. The web platform (traps)

Use `audio.bindUnlock()` to open the audio context after the first trusted click or keydown
has had a chance to paint. Keep gameplay, settings and captions synchronous in the input handler.
Start ambience, score preparation and decoding from the ready callback
(`audio.bindUnlock(document, () => audio.music.start())` for the built-in score).
The kit retains the first ordinary cue during startup and plays it once the context is running.
Use the web audio platform reference for tab visibility,
device behaviour, formats, decoding and provenance.

### 7. Accessibility

`references/accessibility.md`: captions for every sound that carries information, visual
equivalents, separate volume sliders, a mute that silences completely (web accessibility criterion 1.4.2 needs a
pause/stop or an independent volume for audio that plays more than 3 s), a mono option for
panned cues, no loud surprise sounds, and settings available before the first sound.
Show subtitles by default when there is dialogue. Offer voice as an opt-in using approved
files for each voiced locale. On retry, locale change or skip, cancel pending lines and
clear their captions. Keep important cues readable with voice off.

### 8. Diagnose audio on the playable build

Before the playable checkpoint, run `ga verify <dir> --only audio` with the live audio route.
Walk from Start and sound enable through a successful action, a costly move, both endings and Retry. Use the
same seeded actions with mute on and read the outcomes from the scene. Ask the owner to hear the signature cue
and the win and loss treatments in the existing playable checkpoint. Check repeated actions and loop joins on
the declared target devices.

`ga_harness.audio.audio_check` also runs the standalone diagnostics below in a headless
browser. Use its score sheet and A8/A9 routes for scored builds. Run the live route with a
representative 60 s mix across pressure and recovery for A7.

| Check | Passes when |
|---|---|
| A1 unlock | an AudioContext is `running` within 500 ms of the first trusted click |
| A2 no autoplay | nothing runs, plays or is audible before the first trusted input |
| A3 coverage | every action kind clicked starts a source within 250 ms and the output peak exceeds -50 dBFS within 400 ms |
| A4 latency | p95 click → `start()` ≤ 50 ms and p95 click → speaker estimate ≤ 100 ms |
| A5 mute | a focusable mute control silences output to ≤ -60 dBFS (or suspends) and restores it |
| A6 hidden tab | a hidden page suspends its contexts (advisory) |
| A7 loudness | a 60 s scripted session meters -20…-14 LUFS integrated, ≤ -1 dBTP, with explicit diagnostics for silence and clipping |
| A8 ceremonies | the prescribed real clicks reach each event and its expected stinger is present, audible and in sync with the intended impact |
| A9 music | the cue sheet covers every state and public phase, seeded clicks produce the score cues, ceremony IDs have matching A8 evidence, and cue changes use synchronized stems and bar-aligned crossfades |

Run from the repo root after installing the Python tools.

```sh
python -m ga_harness.audio.audio_check games/<id> --steps 30 --loudness 60 \
  --ceremonies games/<id>/qa/audio/ceremonies.json \
  --music games/<id>/qa/audio/music-cues.json --json games/<id>/qa/audio/probe.json
```

Use the probe route format and fixture instructions.

### 9. Package the playable audio

Keep executable mixer code, cue maps, score data and decoded inputs the page actually
loads under `game/`. Keep the brief, rehearsal recordings, authored verification routes,
and probe reports under local `qa/` or the supplied `--evidence-dir`. If the production
workflow asks for `design/audio.md`, keep that deliverable in the making workspace.
For a standalone release, supply the finished playable package and a separate evidence
directory. The [audio sources and packaging guide](#package-the-audio)
describes the ledger, decode and loop checks.

### Review checklist

`references/checklist.md` has the full list. Use these questions during the audio review.
1. The local audio brief has a row for every action kind and every consequence event.
2. A player with eyes closed can tell a good outcome from a costly outcome.
3. Every informative sound has a caption or visual equivalent; the game is playable muted.
4. No sound before the first gesture; mute is one click and silences completely; volume persists.
5. A7 passes; nothing clips; no single sound stands more than ~6 LU above the session.
6. No repeated sound is identical twice in a row; no loop seam is audible in 2 minutes.
7. Ambience and music never mask feedback; stingers duck them.
8. The brief ties the score to the world and the main action. The motif survives its variations,
   and A9 confirms the planned cue changes on a real route.

### Anti-patterns

- Silence on most verbs, or one beep for everything.
- `oscillator.connect(ctx.destination)` with no master bus: no mute, no limiter, no ducking.
- Abrupt gain changes (`gain.value = 0`): audible clicks. Use ramps of 5–30 ms.
- `setTargetAtTime(0, …)` for mute: it never reaches zero; A5 caught residual -58 dBFS.
- Music starting on page load, or a loud stinger on the first frame.
- Mocking sounds on repeatable failures. Give the player an audible cause to act on.
- Audio side effects inside `apply()`. The browser view plays audio for events that the rules resolve.
- Audio that uses the game's seeded RNG, or `Date.now()` for musical timing.
- Shipping WAV, or files without licence and author in the manifest.

### Sources

See the end of each reference. Key: web standards documentation Web Audio API 1.1 (autoplay "allowed to start");
The verification browser’s autoplay policy (media from major version 66, Web Audio from 71); browser API documentation Autoplay guide and Web Audio best practices;
Loudness and true-peak measurement BS.1770-5 (2023); operational guidance BS.2434 (2018); interactive entertainment mix recommendations v03.02 (2015);
Streaming loudness guidance, audiovisual timing (1998), and interface response timing (1993)
ch. 5; Web audio scheduling guidance (web.dev); the 2021 adaptive music talk
series on vertical layering; game accessibility guidance; game-platform accessibility guidance 104;
web accessibility criterion 1.4.2.

### Source examples

Web Audio implementation includes envelopes, voice limits, unlock and mixing. Inspect the recipe before adjusting its attack.


## Audio accessibility

A Game-Anything game must be fully learnable and winnable with the sound off: many players
are d/Deaf or hard of hearing, play in class or on a train, or simply never unmute. Sound
reinforces; it never carries information alone.

### Requirements (each maps to a published guideline)

| # | Requirement | Guideline |
|---|---|---|
| 1 | Every informative sound has a visual equivalent in the world (a coin flies, a meter flashes, the screen shakes) | game guidance "Ensure no essential information is conveyed by sounds alone" (basic) |
| 2 | Significant non-speech sounds get a caption when not already obvious on screen: `[till rings]`, `[crowd grows louder]`, with `<` / `>` when the source is off screen | game guidance "Provide captions or visuals for significant background sounds"; platform criterion 104 (captions for important sounds, spatial indicators) |
| 3 | Separate volume for master, music, effects (and speech, if any), plus mute | game guidance "Provide separate volume controls or mutes for effects, speech and background / music" (basic) |
| 4 | Audio that plays automatically for more than 3 s (music, beds) can be paused/stopped or has a volume control independent of the system, reaching zero | web accessibility criterion 1.4.2 Audio Control (level A) |
| 5 | Captions/subtitles can be on before any sound plays; settings reachable from the first screen | game guidance "Ensure subtitles/captions are or can be turned on before any sound is played"; platform criterion 104 |
| 6 | Sounds for different objects/events are distinct from each other (pitch contour, timbre, rhythm), not one beep reused | game guidance "Ensure sound / music choices for each key objects / events are distinct from each other" |
| 7 | Stereo panning never carries the only cue; offer a mono toggle if pan is used | game guidance "Provide a stereo/mono toggle" (intermediate) |
| 8 | Speech, if any, is subtitled with the speaker named; background kept low under speech | game guidance "Provide subtitles for all important speech", "Keep background noise to minimum during speech"; platform criterion 104 |

### Caption style

- Bracketed, lower case, present tense, describing the meaning, not the waveform: `[vault door
  slams]`, not `[loud bang sound]`. Chinese UI: `【金库门砰地关上】` or `［柜台铃响］`; pick one
  bracket style per game.
- Shown in a fixed caption strip (bottom, above the action bar), solid or semi-opaque backing,
  ≥ the game's body text size, `aria-live="polite"` so screen readers announce it. platform criterion 104 asks
  for a configurable background and opacity, lines under 40 characters, at most two lines.
- Captions last as long as the sound, minimum about 1.5 s for reading (the caption style guide English
  guide's reading-speed limit is 20 characters per second for adults; Chinese 9 per second).
- UI ticks need no caption; their visual equivalent is the button's pressed state.

### Reduced audio

Offer reduced audio alongside mute, with saved preferences. The kit sets music and ambience
to zero, skips effects marked optional, lowers the UI and effects buses and keeps speech at
the player's chosen level. Essential cues retain their timing and on-screen equivalents.
Turning reduced audio off restores the player's original bus volumes and the current score
position. Include a separate voice volume for spoken lines.

### Comfort

- No sudden sound more than ~10 LU above the running session; no high-frequency sustained
  tones (> 8 kHz) in beds; no strobing audio-visual pairs.
- Failure sounds are sober. A learner who loses because of a misconception should feel
  informed, not mocked.
- Respect `prefers-reduced-motion` for screen shake; the sound of an impact stays.

### Sources

- game accessibility guidance, full list (gameaccessibilityguidelines.com/full-list/): the
  guideline titles and levels quoted above.
- Game-platform accessibility guidance 104, Subtitles and captions (
  updated 2026-11-13): captions for all important sounds with spatial indicators, enabled
  before first play, separate toggles, ≤ 40 characters per line, ≤ 2 lines, adjustable
  background and opacity, size ≥ 200 % scalable.
- web standards documentation, Understanding web accessibility criterion 1.4.2 Audio Control (w3.org/WAI/WCAG22/Understanding/
  audio-control.html).
- the caption style guide Partner Help, "English (USA) the timed caption guide" and "Simplified Chinese Timed
  Text Style Guide": 20 / 9 characters per second for adult programmes.
- The ~10 LU comfort ceiling and > 8 kHz advice are practice values (unverified as standards).


## Adaptive music and ceremony cues

Take the same fishing seed through waiting, a sustained fight and the landed result. The world
already exposes the tension in the line. Use that public value to change the mix, and keep the
bite and strain warnings audible at peak intensity. Each phase can define a minimum music
intensity. Use the same public signal for the player and the agent's observation. The audio
scheduler and volume live in the view and have no effect on hashes, rewards or results.

### Wire the vertical slice

Copy `kit/ga-audio.js` into the playable package and load it before the view. In this fishing
example, `lineStrain` is a public normalized value derived from the same state that bends the rod.
Register the score's startup through the audio-ready callback on the first-gesture binding.

```js
const audio = GAAudio.create({
  storageKey: 'my-fishing-game-audio',
  phaseIntensity: { shore: 0, waiting: 0.12, fight: 0.5, landing: 0.35 },
});
audio.bindUnlock(document, () => audio.music.start());

function draw(state) {
  audio.music.update(window.__GA__.phase(), state.lineStrain);
  // Draw the same strain in the rod and line.
}

function onFishBreaksSurface(catchId) {
  audio.music.ceremony(`landed-${catchId}`, { cue: 'success' });
}

function onEpisodeReset() {
  audio.music.resetCeremonies();
}
```

- The combined intensity is `floor + (1 - floor) * tension`. Missing phase IDs use a zero
  floor. The pad stays in, bass fades in over 0–0.25, pulse over 0.25–0.5, and lead over
  0.5–0.75. Once a layer reaches full gain it stays there. Existing sounds stay phase-aligned.
  Gain changes settle in about 2 seconds. Score motion follows sustained pressure while an
  immediate warning SFX still marks an actionable boundary.
- For file stems, first decode using `audio.load(url)`. Start with
  `audio.music.start({ stems: { pad, bass, pulse, lead } })`. Supply at least `pad`; all
  provided stems need the same decoded frame count and sample rate. They start together on
  the audio clock and keep looping underneath the gain changes. If music has distinct sections,
  author each section on the same bar grid and schedule its transition on a bar line.
- Call `music.ceremony(id, { cue, buffer, at, caption })` on the impact frame or schedule
  `at` in context seconds to match a known animation timestamp. `cue` defaults to
  `success`. The stinger goes through its dedicated bus and ducks music and ambience by 8 dB.
  IDs are once per episode. `ceremony` returns false when playback is locked, the cue is
  unknown, the ID already played, or another stinger occupies that time. Space authored
  ceremonies beyond the previous tail. A reset clears event IDs while any already scheduled
  stinger finishes. Keep the visual reveal and captions playable with audio muted.
- Beginning the ceremony with an anticipatory sound is optional. Play that on its own event
  with the matching animation. Keep the stinger on the reveal so a failed action, a small
  reward and a major win have distinct identities.

Review one loop from calm to peak to resolution, then repeat the signature action rapidly.
Listen on a phone speaker and in mono. List which world changes are audible while music is
at its busiest. Meter a representative 60 s pass and verify seeded ceremony routes with
A8.


## Three audio production lines

Choose the line in `design/audio.md` after testing a core verb, a pressure cue and a ceremony in
the vertical slice. The same event map, layer gains, caption/visual equivalents and loudness targets
apply to all three. Keep Web Audio playback in the browser view. A headless worker runs rules and
outcome checks with no audio dependencies. Score intensity and warning cues read the player's available
information, so neither human nor agent receives a cue about unseen future events or hidden state.

| Line | Authoring workflow | Runtime |
|---|---|---|
| Code | Build distinct materials from oscillators, noise, filters and envelopes. Start with the kit, then tune its attack, body and tail in scene. Compose or adapt the kit's four synchronized layers. | Ship the kit and game-specific recipes. Call `audio.play(cue)` and `audio.music.start()`. |
| Open | Pick individually licensed effects and a music bed or stem set. Trim the effects, align any score layers to one grid, and test every loop seam after encoding. | Bundle local audio files. Decode through `audio.load(url)`. Pass `{ buffer }` to `play` for effects and use the same music mixer for aligned stems. |
| Generated | Build an original signature sound or motif in a host audio tool or authoring API. Generate clean takes of each material and separate, compatible stems. Use one composition session or align stems in an editor. | Bundle reviewed exports through the same buffered path. Keep credentials and generation calls in authoring. |

### Open sources checked 2026-11-30

| Role | Author and file | Wording on the asset page |
|---|---|---|
| SFX | qubodup, **7 mechanical clicks and buzzes**, `mechanical.7z` (seven FLAC files). Use for physical latches, relay contacts or short mechanical state changes. | “License(s):” followed by “CC0”. [Original upload](https://opengameart.org/content/7-mechanical-clicks-and-buzzes) |
| Music | A seamless ambient loop. Use it as one pad layer or the entire bed. | “License(s):” followed by “CC0”. [Original upload](https://opengameart.org/content/project-utopia-seamless-loop) |

Both pages link to CC0 1.0 Universal. Keep the file-level author, asset page, licence and edits in
the manifest or source log. Use a stereo master as one sustained bed. Pair it with
compatible layers from its composition session or a pitch- and tempo-matched synthetic pulse.
For CC BY assets, record the version and include the required attribution and modification notice
in the workspace root `THIRD_PARTY_NOTICES.md`. [CC0 1.0 deed](https://creativecommons.org/publicdomain/zero/1.0/)

### Generated authoring

Use a host audio generation tool when it can export SFX or music. For the documented API route, the provider
documents `POST /v1/sound-generation` with `text`, optional `duration_seconds` and `loop`, and
`POST /v1/music` with either a prompt or a composition plan. Send the requests during production
from a trusted shell or authoring tool. Use the configured API credential, save successful audio
responses locally, and audition the actual exports. Confirm that the applicable provider, plan and
model terms permit distribution in the intended game. Record the terms URL and date alongside the
provider, model, prompt, job ID and edits. The music terms distinguish Indie Games from Studio
Games and publish rights by plan. [SFX API](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert) · [Music API](https://elevenlabs.io/docs/api-reference/music/compose) · [General terms](https://elevenlabs.io/terms-of-use) · [Music terms](https://elevenlabs.io/music-terms)

With `ELEVENLABS_API_KEY` configured for authoring, these requests save two editable inputs.

```sh
curl --fail-with-body --silent --show-error https://api.elevenlabs.io/v1/sound-generation \
  -H "xi-api-key: ${ELEVENLABS_API_KEY:?configure the authoring API key}" \
  -H 'Content-Type: application/json' \
  --data '{"text":"Dry fishing reel clutch. Three uneven metal clicks and a tightening nylon rasp.","duration_seconds":0.7}' \
  -o reel-take.mp3

curl --fail-with-body --silent --show-error https://api.elevenlabs.io/v1/music \
  -H "xi-api-key: ${ELEVENLABS_API_KEY:?configure the authoring API key}" \
  -H 'Content-Type: application/json' \
  --data '{"prompt":"Eight bars, 4/4, 120 BPM, D minor. Sparse bowed bass and brushed percussion at a still lake. Clean downbeat, no intro or outro.","music_length_ms":16000,"force_instrumental":true}' \
  -o lake-bed.mp3
```

- **SFX prompt** — “One fishing reel clutch under load, three short uneven metal clicks and a
  tightening nylon rasp, dry close mic, 0.7 seconds, clean tail, no voice or backing track.”
  Generate individual attacks and tails so the game can time the action and its consequence.
- **Music brief** — fix the motif, key, tempo, time signature, bar count and first downbeat for
  pad, bass, pulse and lead. Keep two distinct stingers in the same palette and label their
  visual impact frame. A composed mix is one loop. Use stem export or separation, or edit
  independent takes to an identical decoded length and listen for doubled transients and drift.
- **Export** — retain an editable master. Cut the loops at exact sample boundaries and preserve
  equal frame counts. For a noisy ambience loop, blend an equal-power overlap from the material
  after the cut into the head, then listen through several wraps. Remove any MP3/AAC encoder gap
  or choose a format whose decoded loop is gapless on the target browsers. For a one-shot, trim
  dead air at the front and keep its natural tail.

### Package the audio

Keep the runtime and delivery files under `game/`. Put source masters, editing
sessions, audio briefs, seeded routes, score sheets used only by the probe, and
measurement reports in local evidence. Include licence and attribution files next to
staged dependencies. If an editable source or PCM render is needed for production,
encode a separate delivery copy and record the shipped file in the ledger.

For compressed effects and score files, test the exact packaged bytes with the
browser's `decodeAudioData` on each declared platform. For loops, verify the decoded
frame count, channel count and loop points, and listen through consecutive wraps.
For synchronized stems, check that all decoded downbeats and loop lengths align
before measuring loudness and true peak in the live mix. Route decoded files through
the Web Audio master so the same measurement covers music, effects and voice.

Use `kind: "audio"` in `game/assets/manifest.json`. For open files use
`source: { kind: "pack", url, author, license }`. For generated files use
`source: { kind: "generated", provider, prompt, license }`, plus `anchor: true` on the signature
export or `derivedFrom` pointing to that anchor for its variants. The current asset validator
applies `ga.json.art.line` to audio files too. Record the visual and audio choices separately in
the design documents and check the package against the declared `art.line` using
`node harness/cli/ga.mjs assets check <package>`.


## `design/audio.md` format

One file, written at stage 6 next to `design/art.md`, updated during build and polish. Sections
in this order; tables are parsed by the proposed doc lint, so keep their first columns as shown.
Use the music direction workflow to fill in the score brief and cue sheet.

````markdown
# Audio — <game title>

## Direction
- **Feel in one line:** <e.g. "a small-town bank at closing time: warm wood, a murmuring queue,
  a till that rings true">
- **References:** <describe 2–5 sources by genre or place and cue, such as a stamp thump
  for a ruling, a soft coin pickup or a low murmur behind a bank queue>
- **Production line:** <code / open / gen, why it fits the tested vertical slice>
- **Palette:** <synth families allowed: triangle/sine tones, filtered noise, no FM bells>
- **Signature sound:** <the one sound people will remember, tied to the core rule>
- **Never:** <e.g. buzzers for mistakes, music on the title screen before a click>

## Event table
| Event | Kind | Recipe | Bus | Fires | Caption | Visual | Knowledge |
|---|---|---|---|---|---|---|---|
| approve-* | action | tick → coin | ui → sfx | input → coins land (≈400 ms) | — | coins fly vault → borrower | K2:follow when low risk |
| end-day | action (idle) | tick → whoosh | ui → sfx | input → night fade | — | lobby dims | — |
| default | event | thud | sfx | ledger card turns red | [a loan goes bad] | red card, shake | K2:violate consequence |
| shortfall | event | deny (sfx) | sfx | till opens empty | [the till is empty] | empty till, crowd steps forward | K1:violate consequence |
| won | outcome | success | stinger | end screen | [bank survives] | end card | — |
| lost | outcome | failure | stinger | end screen | [the doors close] | end card | — |

Kinds: `action` (every action kind from `actions(S)`, ids without trailing numbers), `event`
(every `S.events[].kind`), `outcome`, `beat`, `threshold`.

## Beds and music
Link the music brief's real-track board, original motif and cue-by-cue arrangement to
`design/music-cues.json`. Document tempo, meter, key, instrumentation and transitions for
every phase and ceremony.

| Layer | Recipe / source | Driven by | Range |
|---|---|---|---|
| ambience | murmur | always | fixed |
| music pad | kit music | always | — |
| music bass / pulse / lead | kit music or synchronized stems | phase floor and visible queue / vault pressure | bass 0–0.25, pulse 0.25–0.5, lead 0.5–0.75 |

Record one phase floor per public `phase()` ID and a continuously readable tension signal.
List the stable stinger ID and the visual impact frame for each ceremony.

## Mix
- Session target: -17 LUFS integrated (accept -20…-14), ≤ -1 dBTP; measured: <value, date, command>.
- Hierarchy: <stingers ≈ consequence sounds > world > UI > beds>.
- Ducking: stingers duck beds -8 dB, 30 ms / hold / 0.6 s.

## Controls and accessibility
- Mute control: <where; `data-ga-audio="mute"`>; volume sliders: <master / music / effects>.
- Captions: <where shown, style>; muted play tested: <date, result>.

## Sources and provenance
| Asset | Kind | Source | Author | Licence |
|---|---|---|---|---|
| all SFX | code | kit/ga-audio.js | Game-Anything | repo licence |

## Verification
<record the A7–A9 verdicts, the seeded ceremony and score routes, and the date and command>
````

### What a reviewer looks for

- Every action kind and consequence event has a row; the "Knowledge" column ties sounds to the
  knowledge map so misconceptions have an audible signature.
- "Fires" says *when* relative to the visual, not just "on event".
- The measured loudness line holds a real number, the command and the date, not "TBD".


## Automated audio checks

Run `ga verify <dir> --only audio` for the live route and build-bound report.
Use the standalone commands below for generic action diagnostics, explicit unmute and hidden-tab
checks, and authored score transitions.

Install the Python tools, then run from the checkout root.

```
python -m ga_harness.audio.audio_check games/<id> [--steps 30] [--loudness 60] [--ceremonies route.json] [--music design/music-cues.json] [--json qa/audio.json]
```

- `probe/audio-probe.js` is a browser init script. It wraps the
  `AudioContext` constructors (records every context and each state change with timestamps and
  `navigator.userActivation.hasBeenActive`), `AudioScheduledSourceNode.prototype.start` (every
  oscillator / buffer source start, with `when`, `currentTime`, `baseLatency + outputLatency`),
  `HTMLMediaElement.prototype.play`, all `pointerdown / keydown / click / touchend` events with
  `isTrusted` and the `data-ga-action` id, and `AudioNode.prototype.connect` /`disconnect`: every
  connection to a realtime destination is mirrored into a per-context sum feeding per-channel
  analysers (sampled every 20 ms for peak dBFS) and a `ScriptProcessorNode` recorder (only
  stores while `recording`). A8 taps each identified stinger on its own gain and measures
  separate output levels at the destination.
- `ga_harness.audio.audio_check` serves the package, opens it **without `?fast=1`**, drives it with
  real mouse clicks and writes a verdict per check.
- `ga_harness.audio.loudness` is the BS.1770-5 meter (integrated, momentary, short-term, sample peak, true peak).

### Browser audio capture

1. **Default headless browser automation enforces the autoplay policy**: a context created on load is
   `suspended` until a trusted click. Adding `--autoplay-policy=…` switches made it start
   `running`. Use default flags.
2. **browser automation grants user activation on any page-script call.** `page.evaluate`,
   `waitForFunction`, `waitForSelector` and even `locator.boundingBox` flipped
   `navigator.userActivation.hasBeenActive` to true. So the check runs no page script before
   its first click; it finds the first `[data-ga-action]` through the CDP DOM domain
   (`DOM.querySelectorAll` + `DOM.getBoxModel`) and clicks with `page.mouse.click`. The probe
   records when activation first appears; if it precedes the first trusted input, A1/A2 are
   reported `NOT_RUN` ("harness contaminated"), never PASS.
3. **`ga`'s existing `openGame` uses `?fast=1` and `waitForFunction`**, so it cannot host this
   suite; it needs its own page. Games may skip sound in fast mode (bank-run does).
4. **Headless keeps a background tab `visible`**, so A6 overrides `document.hidden` /
   `visibilityState` and dispatches `visibilitychange`.
5. **An `AnalyserNode` that is not connected onward still updates** in the verification browser, so the tap
   adds no audible path. The recorder is connected through a zero gain to keep it pulled.
6. **Sample rate was 48 000 Hz** in a headless browser on macOS. The meter's K-weighting
   coefficients are for 48 kHz; at any other rate A7 reports `NOT_RUN`.

### The checks

| Id | What is measured | PASS when | Notes |
|---|---|---|---|
| A1 unlock | context list and state history after the first trusted `pointerdown` | some context reaches `running` within 500 ms of it | FAIL means the game never resumes / creates on gesture |
| A2 no autoplay | contexts `running`, analyser peaks > -60 dBFS, unmuted `play()` calls, all before the first trusted input | none | under the default policy a FAIL means the game tries audible media before a gesture |
| A3 coverage | for up to `--steps` actions, preferring action kinds not yet covered (id with trailing number stripped): source `start()` or media `play()` within 250 ms of the trusted `click`, and analyser peak > -50 dBFS within 400 ms | every clicked kind made a sound at least once | lists `silentKinds`; kinds never offered in the run are not judged |
| A4 latency | click → first `start()` call; plus `max(0, when - currentTime)` plus `baseLatency + outputLatency` | p95 call ≤ 50 ms and p95 audible estimate ≤ 100 ms | Nielsen's 0.1 s; BT.1359's -125 ms sound-late detectability bounds the visual sync |
| A5 mute | Click the mute control, then unmute it. For each branch, restore the same pre-action snapshot and make a trusted click on the same audible action. | muted peak ≤ -60 dBFS (or every measured context is stopped and no peak was sampled), unmuted peak > -50 dBFS, control focusable (`tabIndex ≥ 0`) | Mark the control with `data-ga-audio="mute"`. There is a fallback for an accessible button, switch or checkbox with a sound or mute label. Missing matched evidence is `NOT_RUN`. |
| A6 hidden tab (advisory) | simulated `visibilitychange` to hidden, then visible | contexts leave `running` when hidden and return | WARN, not FAIL |
| A7 loudness (opt-in, `--loudness N`) | `__GA__.reset(7)`, then N seconds of real clicks (one decision per ~1.5 s, resetting on game end), recorded at the destination | integrated -20 … -14 LUFS and true peak ≤ -1 dBTP | One recorded 48 kHz Web Audio mix. Reports sample peak, true peak, momentary/short-term maxima and distinct reasons for silence or clipping. |
| A8 ceremonies (opt-in, `--ceremonies route.json`) | Seeded resets and real clicks, expected phase/outcome when specified, matched stinger ID with measured PCM, destination sound | A measured cue starts within the impact window (45 ms early to 125 ms late) and the cue and output exceed -50 dBFS | An action tick or continuous score cannot supply the measured stinger. Headless start time estimates context plus reported output latency. |
| A9 music (opt-in, `--music design/music-cues.json`) | Cue coverage, actual stem starts and gain automation, cue PCM, and A8 evidence for the sheet's ceremony IDs | Every listed state and public phase produces its expected audible cue, and each observed cue change starts on the score grid with an overlapping fade | Checks timing and coverage on the supplied routes. Harmony and style need a listening pass. |

Statuses: `PASS`, `FAIL`, `WARN` (advisory), `NOT_RUN` (with a reason). Consistent with the
harness: not run is not passed.

### Music cue sheet and routes

Use the source fixture sheet `harness/cli/test/fixtures/audio-score/design/music-cues.json`
as a format reference and the music direction brief for spotting.
The standalone probe reads the sheet passed to `--music` and compares it with the
package's `design/levels.json`. A9 reports its verdict in JSON.

| Field | Required content |
|---|---|
| `grid` | `bpm`, integer `beatsPerBar` and `fadeBeats` greater than zero and at most one bar |
| `states` | Runtime cue ID for each of `title`, `menu`, `explore`, `tension`, `crisis`, `win` and `loss` |
| `phases` | Default cue ID for every `design/levels.json` beat ID |
| `ceremonies` | Stable ceremony IDs grouped by public phase, with an empty array for a phase without ceremonies |
| `routes` | One or more `{ seed, steps }` objects. Each step has an exact `data-ga-action` ID and an expected `state`, `phase` or both when both map to the same cue. |

Each route opens a fresh page with `?seed=<seed>` and takes trusted clicks. Begin on
the actual sound-unlock action if the title needs a separate gesture. Cover every state
and phase across routes. Include both endings and representative returns to a quieter
state. Give A8 a matching route step with the `ceremony` ID and its expected `phase`
for every ceremony in the sheet. Author enough intervening play for each stinger's tail.

The score kit registers each cue's gain and looping buffer sources with
`__GA_AUDIO_PROBE__.observeMusicCue(id, gainNode, sources)` before scheduling. The
probe intercepts real Web Audio calls and taps individual cue audio. The first cue
establishes the bar origin. Each following cue must start on that grid and at the
corresponding loop offset, within two samples. Its gain must ramp from zero to one as the
previous cue ramps from one to zero over the same fade. Stem starts must be synchronous.
Both the individual cue and live mix must be audible. A custom mixer can use the same
registration and actual Web Audio scheduling contract.

### Ceremony routes and fixture

Create a route with enough actions to reach each key ceremony. Use multiple scenes when
win and loss require different actions. Each scene specifies a seed and an ordered list of
`steps` with an exact `action` from `legalActions()` and its real `data-ga-action` target.
On the ceremony step, include the ID used in `audio.music.ceremony`, the intended delay from
the click to the reveal as `impactMs` (defaults to 0), and any expected `phase` or `status`.
Include at least one expectation per scene and enumerate the game's important outcomes.
The probe starts a fresh state per scene. Schedule routes so the previous stinger can finish.

```json
{
  "scenes": [
    {
      "seed": 42,
      "steps": [
        { "action": "cast", "phase": "fight" },
        { "action": "land", "ceremony": "landed", "impactMs": 160, "status": "won" }
      ]
    }
  ]
}
```

The route is a test expectation supplied by QA. The kit exposes its cue node to the injected
probe only while scheduling a stinger. The probe checks measured audio from that node and
audible output in the expected window. Games that supply their own mixer can call
`window.__GA_AUDIO_PROBE__?.observeStinger(id, cueNode, when, end)` with the actual dedicated
node and audio-context times in seconds. The probe also needs the mixer output routed
through Web Audio. It validates the authored timing and signal in the verification browser. Use a capture of
the actual animation and listen on target devices to verify audiovisual sync and feel.

Run `python -m pytest harness/py/tests/audio -q` and `node --test harness/cli/test/audio*.test.mjs`.
The regression fixture uses the real kit and browser
and plays the same seeded route with normal audio, a muted PCM path, an overdriven output and
a missing stinger. Short captures speed up the fixture. Meter a 60 s representative session
when accepting a game. The CLI writes check verdicts as JSON. Automation should read the
verdicts.

### Static checks (doc lint, proposed for `ga verify`)

- **Event table complete**: every action kind that `legalActions()` returns over the seeded
  winning path (ids stripped of trailing numbers) and every `S.events[].kind` seen in that run
  appears as a row in `design/audio.md`'s event table. Measure: run the path in the existing
  `outcome` harness, collect kinds, parse the Markdown table's first column.
- **Visual equivalent present**: every row whose role is not `ui` has a non-empty "Visual" and
  "Caption" cell (caption may be `—` only when the visual is on screen at the same moment).
- **Provenance**: every audio file under `game/` appears in `game/assets/manifest.json` with
  `licence` (the existing `assets` suite can include audio extensions).
- **No uncompressed audio**: no `.wav` / `.aif` under `game/`.

### Integration sketch for `ga verify`

To integrate the standalone probe, supply a representative replay and a checked-in ceremony
route. Use A1–A5, A7 and A8 as required verdicts with A6 advisory, and keep the JSON in QA
evidence. The production entry point for this task is the standalone command above.


## Audio review checklist

Use in polish rounds and in the independent review. Each line is answerable yes / no with
evidence (a file, a command output, a recording).

### Direction
- [ ] `design/audio.md` exists, with direction, references and a signature sound tied to the core rule.
- [ ] The cues share a family of timbres and distinguish the actions they serve.
- [ ] The code, open or gen line is declared, with recorded rights and provenance for every shipped file.
- [ ] Mood serves the setting named in `design/art.md` and `design/narrative.md`.

### Feedback
- [ ] Every action kind makes a sound on input (A3 PASS).
- [ ] Every knowledge consequence (each `K:violate` outcome in `design/design.md`) has a distinct sound family.
- [ ] Eyes-closed test: a listener can tell gain from loss and right from wrong on 10 random events.
- [ ] Consequence sounds land on the visual impact frame; none leads its picture.
- [ ] Repeated sounds vary; no identical retrigger within 30 ms.
- [ ] A threshold or rising danger is audible before it fails (warning sound or music layer).

### Mix
- [ ] A7 PASS: -20…-14 LUFS integrated over 60 s, ≤ -1 dBTP; value, date and command in `design/audio.md`.
- [ ] No sound jumps more than ~10 LU above the session; success and failure stingers within ~2 LU of each other.
- [ ] The score follows public phase and tension. Aligned layers stay in time through transitions.
- [ ] A8 PASS on seeded ceremony routes. Stingers land on the authored impact and duck the beds.
- [ ] Phone-speaker check: thuds and bass-only cues have a mid/high transient.
- [ ] No clicks at sound starts/ends or on mute/volume changes.
- [ ] No loop seam audible within 2 minutes of play.

### Platform
- [ ] A1 and A2 PASS; the first screen is fully playable before any sound.
- [ ] Context suspends on tab hide and resumes (A6).
- [ ] Nothing in rules (`rules.js`) touches audio; audio never calls the kernel's `rand`.
- [ ] Every audio file is compressed, in the manifest with a licence; total audio bytes reported.

### Accessibility
- [ ] Fully winnable muted (play one game with sound off).
- [ ] Captions for informative sounds; strip readable, `aria-live="polite"`.
- [ ] Mute plus separate master / music / effects volume, persisted, keyboard-operable (A5 PASS).
- [ ] No information carried by stereo position alone.

### Anti-patterns (any one is a defect)
- One beep for everything, or silence on most verbs.
- Direct `connect(ctx.destination)` from sources (no master bus, so no mute, limiter or ducking).
- Music or a stinger before the first gesture; a "click to enable sound" wall.
- Mocking failure sounds; harsh square-wave buzzers for wrong answers.
- `gain.value =` jumps; `setTargetAtTime` used as a mute.
- `setTimeout`-timed music; sound triggered in `apply()`; sound only outside `?fast=1` paths that the suites cannot hear.
- WAV files; unlicensed or "found on the internet" audio; voice lines with no subtitles.


## SFX sets by genre family

Start with one verb, the material it acts on, and the visible consequence. For each signature
action, make a short contact transient, a body that says what moved or changed, and a tail
that suggests scale or space. Build three takes for sounds that repeat constantly. Rotate
takes or vary repeated one-shots slightly in pitch and level. Keep warnings, directional
cues and score motifs recognizable. Use the layered recipes in recipes.md as
synthesis ingredients, or record, source or generate the same components.

| Family | Core feel and minimum SFX set | Pressure and readable failure | Ceremony on screen and in sound |
|---|---|---|---|
| Fishing, foraging, collection | Rod swish → water plip, nibble tick, clutch clicks and a strained line; short clean rustle for a find | Reel pulse accelerates with visible strain, sharp slack snap at break | Fish breaches → splash attack, reel stops, two-note species or rarity motif at the catch reveal |
| 4X, turn tactics, RTS, tower defense, auto-battler | Move/order acknowledgement, distinct terrain or unit contact, deploy latch, hit and block families | Exposed flank or visible wave pressure gets a short warning; a retreat has a different contour from a captured tile | Territory changes hands or the wave clears → banner cloth, short accented brass or percussion motif |
| City builder, management, routes, factory and circuit sandbox | Placement clack with material body, machine start/stop, throughput loop, route connection and delivery tick | Blocked flow rattles locally; overload has a distinct dry crackle; safe operation has a stable hum | District powers on or the production target is met → sequential relays, lower beds, resolved chord |
| Card battler, deckbuilder, logic and physics puzzle | Card lift, paper slap, lock click, combo accent, reset and localized wrong-fit cue | Dry scrape when a piece cannot fit or a resource has run out; combo cadence follows actual resolution order | Room or circuit resolves → last contact plus a clean short chord on the reveal |
| Action RPG, third-person action, FPS, MOBA | Surface footsteps and gear motion, wind-up, distinct hits and blocks, dodge, pickup and reload/ready cues | Threat timbre and direction match the player's observable warning; preserve ability cooldown and objective readability at peak | Boss falls or an objective locks → final impact, duck, short resolution motif at the camera or world beat |
| Roguelike, survival and crafting | Door or room entry, tool contact and material breaks, recipe joint and reward pickup | An approaching survival limit gets a distinctive cadence; failures sound like the actual broken material or exhausted resource | Refuge closes or the descent completes → threshold sound and a rare motif; loss gets a separate quiet fall |
| Platformer, metroidvania, timing arcade | Jump attack, landing and surface variations, wall grab, dash, release and recovery | Buffered or confirmed action gets its own cue; missed timing reads as a light, distinct tap | Checkpoint or new traversal ability → localized world sound and a motif tied to the new move |
| Sports, racing and rhythm | Contact at the ball, grip and engine pitch tied to slip and RPM, beat/cadence cue, clean release | Distinct off-beat or slip sound, clear spatial opponent and crowd cues where observable | Goal, finish or phrase clear → distinct accented hit and crowd swell at the scored event |
| Story RPG, investigation and branching adventure | Object interaction, character reaction, evidence lock, persuasive move or spell contact | A contradiction or failed move has its own grounded response sound; hold room tone under dialogue | Deduction lands, route turns or a companion commits → consequence happens in scene, then a recurring motif |

Keep input acknowledgement short and immediate. Time the body of the consequence to the
same frame as its world effect. Use a different tail or register for a decisive outcome
so turning up volume is unnecessary. Put a visual equivalent on every cue the player
needs for the next decision.


## Verify the live audio route

Write `qa/audio-route.json` in the making workspace or in the directory supplied with
`--evidence-dir`. Install the Python tools
and the browser used by the CLI. Set `GA_PYTHON` if the measurement dependencies are in
a virtual environment. Run `ga verify <dir> --only audio`.

Each scene opens a fresh Chromium page at its seed, at normal speed. The probe clicks
the actual controls and checks the rule status and first visible frame with the new
occurrence. It then matches that occurrence, role and cue ID to the measured cue
signal on its own gain and checks the master output around the reveal. Both endings
are required across scenes. Each scene ends with a real Retry click.

```json
{
  "version": 1,
  "mode": "on-start",
  "scenes": [
    {
      "seed": 1,
      "steps": [
        { "event": "start", "selector": "#start", "impact": "#play", "role": "ack", "cue": "open" },
        { "event": "success", "selector": "#place", "impact": "#board", "role": "contact", "cue": "seat" },
        { "event": "win", "selector": "#submit", "impact": "#result", "role": "win", "cue": "resolved" },
        { "event": "retry", "selector": "#retry", "impact": "#play", "role": "ack", "cue": "retry" }
      ]
    },
    {
      "seed": 2,
      "steps": [
        { "event": "start", "selector": "#start", "impact": "#play", "role": "ack", "cue": "open" },
        { "event": "costly", "selector": "#place", "impact": "#board", "role": "mistake", "cue": "scrape" },
        { "event": "loss", "selector": "#submit", "impact": "#result", "role": "loss", "cue": "unresolved" },
        { "event": "retry", "selector": "#retry", "impact": "#play", "role": "ack", "cue": "retry" }
      ]
    }
  ]
}
```

- For `mode: "opt-in"`, Start is quiet. Add an `enable` step immediately after Start
  with a visible indicator that sound is on, and name its cue.
- For a deliberately silent game, use `mode: "quiet"`. Keep the same clicks and
  visible impacts and omit the cue and role fields.
- Set `mute` to the focusable settings control's CSS selector if it uses a marker
  other than `[data-ga-audio="mute"]`. The suite replays each seed muted after the
  unlock gesture and checks the same visible events and outcomes.
- Add transit clicks as `{ "selector": "..." }`. Use `waitMs` for an authored beat or
  animation that needs additional time after a click. The probe observes the reveal
  directly on a rendered frame. It uses the same 45 ms lead and 125 ms lag limits as
  the ceremony probe. The route does not supply an impact timestamp.
- If the decisive reveal comes before a separate settlement screen, set `"deferred": true`
  on that win or loss step. Include the settlement click if the game requires one. The
  scene must reach the corresponding terminal status before the Retry click.
- For A7, set `loudness: true` and include an active scene that yields at least
  60 elapsed seconds of representative 48 kHz master PCM. Include both the busiest
  pressure beat and recovery. The report checks every active scene's true peak and
  clipping, and checks integrated loudness for representative captures. A9 measures
  score transitions using the [standalone score sheet](#music-cue-sheet-and-routes).

### Instrument the presentation

When the consequence becomes visible, update `data-ga-audio-occurrence` on the element
named by `impact`. Use the element that shows the move, changed gauge, caption or result.
Keep every occurrence ID fresh within a scene and across its Retry, for example
`session/turn/event` with a session counter. Keep the marker on the actual reveal long
enough to paint. The visible status and occurrence must also advance while muted. For
canvas scenes use the visible caption or other on-screen equivalent.

Give the mixer the same occurrence and public role. With the bundled kit, pass
`{ event: { role, occurrence } }` to `audio.play(cue, options)`. For a custom mixer, call
`window.__GA_AUDIO_PROBE__?.observeStinger(cue, cueGain, when, end, { role, occurrence })`
when scheduling the real one-shot. Use the dedicated gain carrying the cue before it
joins the master. Route recorded effects, music and voice through that same master.

The subset report goes to `qa/subsets/audio/verification.json`. A full run includes audio
in `qa/verification.json` and the handover disclosure. The playable build digest and route
checksum pin the measurement to its inputs. A full run identifies packages without an
authored route as skipped. An explicit audio run without a route exits with `NOT_RUN`.


## Mix and loudness

### Why integrated loudness, not peak

Loudness standards measure perceived level with a K-weighted meter (a high shelf and a
high-pass that approximate the ear), mean square over 400 ms blocks with 75 % overlap, an
absolute gate at -70 LKFS and a relative gate 10 LU below the ungated mean. LUFS and LKFS are
the same unit. True peak is measured on a 4× oversampled signal because the waveform between
samples can exceed the highest sample, and lossy encoding or a cheap DAC will clip on it.

`ga_harness.audio.loudness` implements exactly that, with the coefficients printed in the November 2023 edition
(stage 1 shelf and stage 2 high-pass for 48 kHz; the 48-tap, 4-phase interpolating FIR from
Annex 2). Self-test: a 997 Hz sine at -20 dBFS in one channel reads -23.01 LKFS, matching the
standard's note that a full-scale 997 Hz sine reads -3.01 LKFS.

### Targets for a browser game

There is no web-game loudness standard. The nearest published numbers:

| Source | Content | Integrated | True peak |
|---|---|---|---|
| Game audio mixing recommendations v03.02 (2015) | console titles | -24 LUFS ±2 LU | ≤ -1 dBTP |
| Game audio mixing recommendations v03.02 | mobile and handheld titles | -16 LUFS ±2 LU (LRA 10–15 LU) | not stated for mobile |
| 2018 internet loudness report, game hardware measurements | game consoles / portable game devices | -24 ±2 / -18 ±2 LKFS | — |
| EBU R128 | broadcast programmes | -23 LUFS | (not read from the page; see note) |
| Spotify | music, normalisation reference | -14 LUFS (Loud -11, Quiet -19) | ≤ -1 dBTP; ≤ -2 dBTP if master louder than -14 |

A web game is played on laptop speakers, phones and earbuds, often next to other tabs that
stream at about -14 LUFS. So use the **portable** column: target **-17 LUFS**, accept **-20 to
-14 LUFS** (the combined ranges of -18 ±2 and -16 ±2), true peak **≤ -1 dBTP**.
A console-style -24 LUFS mix would sound 7–10 dB quieter than everything else on the device.

Measure over a **representative session**: real play with beds, music and the usual density of
events, at least 60 s (the mixing recommendations do not specify an exact session duration). The suite's A7 drives the game with real clicks
for `--loudness N` seconds and meters a single 48 kHz stereo Web Audio destination mix.
It reports integrated, maximum momentary and maximum short-term loudness, sample peak and
true peak. At or below -60 dBFS sample peak it reports silence. A sample at full scale or a
true peak at or above 0 dBTP is flagged as clipping. A true peak above -1 dBTP fails even
with headroom below full scale. Missing or unsupported captures are `NOT_RUN`.

### Hierarchy inside the mix

Loudness tells you the whole is right; hierarchy tells you the parts are. Measured on the kit
(momentary max of one event, LUFS; beds integrated alone):

```
stinger success/failure  -16.5   |  coin   -17.9   |  whoosh -23.5   |  warn  -23.1
thud                     -26.4   |  spend  -29.1   |  confirm -30.0  |  deny  -32.9
music bed (intensity 1)  -23.6   |  ambience bed -25.4   |  60 s session  -18.8 integrated, -2.2 dBTP
```

Principles behind those numbers:
- **Feedback beats mood.** The world's answer to a decision (coin, thud, deny) must be clearly
  above the beds at the moment it plays; beds sit low and are ducked by stingers.
- **Good and bad are equally audible.** A failure must not be quieter than a success (players
  should notice their misconception's consequence), nor much louder (punishing).
- **UI is quiet.** Ticks confirm input; they are heard because they are immediate and bright,
  not because they are loud.
- **Low frequencies cost headroom** and vanish on phone speakers: give thuds a 1–3 kHz
  transient (noise burst) so they read on small speakers.

### Bus graph and master chain

```
ui ──────┐
sfx ─────┼──► master (user volume / mute) ─► glue comp ─► makeup +4 dB ─► limiter ─► trim -2 dB ─► destination
stinger ─┤                ▲
voice ───┘                │
amb ───► stinger duck ─► voice duck      glue: threshold -12 dB, knee 6, ratio 4, attack 3 ms, release 150 ms
music ─► stinger duck                    limiter: threshold -4 dB, knee 0, ratio 20, attack 1 ms, release 100 ms
```

`DynamicsCompressorNode` is not a brick-wall limiter, and the tested desktop browser adds automatic makeup gain
even below threshold (measured: a -30 dBFS 997 Hz sine comes out at -24.6 dBFS through a
-12 dB / 4:1 compressor and at -27.7 dBFS through -4 dB / 20:1, both knee 0). So these settings
were found by metering, not computed, and the master can still overshoot on dense moments. A7 is the authority: if it fails on true peak, lower `makeupDb` or
the limiter threshold, never remove the check.

### Ducking

The stinger stage ducks ambience and music by 8 dB with a 30 ms attack, holds through the
stinger and releases over 600 ms. The voice stage ducks the same beds by 7 dB with a 40 ms
attack and a 320 ms release. These are starting values for this kit. Dialogue and stingers
can coexist without canceling each other’s envelopes. Audition important speech and result
cues together at representative speaker volume. UI ticks leave the beds alone.

Set the full game’s representative 60 s route to -17 LUFS nominal, within -20 to -14 LUFS
and at or below -1 dBTP. Also meter a busy route with all cues and voice. Check music and
action contrast at real event density. The audio packs come with measured reference gains.
A shipped game’s effects, action rate and speaker treatment determine its final mix.

### Volume controls

- Linear sliders feel wrong because loudness is logarithmic. Map slider `s` in 0..1 to gain
  with `s²` or `10^((s - 1) × 40 / 20)` (a 40 dB range), and make 0 exactly silent.
- Persist in `localStorage` (wrapped in `try`; private windows throw) and restore before the
  first sound.
- Ramp every user change over 30 ms (`linearRampToValueAtTime`). `setTargetAtTime` never
  reaches its target: the probe measured a residual -58 dBFS when the kit used it for mute.

### Sources

- November 2023 standard, *Algorithms to measure audio programme loudness and true-peak
  audio level*: K-weighting tables, gating (400 ms, 75 % overlap, -70 LKFS, -10 LU), the -0.691
  constant and the -3.01 LKFS 997 Hz note, Annex 2 true-peak FIR. [Measurement standard](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en)
- Internet loudness report (10/2018), *Loudness in Internet delivery of broadcast-originated
  soundtracks*: "−24±2 LKFS for game consoles and −18±2 LKFS for portable game devices", citing
  The responsive-loudness specification v1.10 was listed in a published PDF. The specification itself was not opened (unverified
  first-hand).
- Game Audio Network Guild, *IESD Mix Recommendations* v03.02, 2015-03-11: console -24 LUFS
  ±2 LU, ≤ -1 dBTP, meters conforming to the 2012 edition; mobile/handheld -16 LUFS ±2 LU. audiogang.org (PDF read).
- Spotify for Artists, "Loudness normalization" (support.spotify.com): -14 LUFS reference,
  -1 dBTP / -2 dBTP guidance, standardized loudness measurement.
- EBU, R 128 publication page (tech.ebu.ch/publications/r128): -23 LUFS, v5.0 (2023). The
  page read did not state the true-peak figure; the commonly quoted -1 dBTP is unverified here.
- browser API documentation, "Web Audio API best practices" (scheduled `AudioParam` methods override `.value`).


## Music direction

Write the local music brief and its linked `qa/audio/music-cues.json` probe sheet at stage 6.
Spot the vertical slice in play. Mark the opening,
first unhurried action, a sustained pressure change and both endings. Decide where the
score makes room for the world, which moment earns the fullest arrangement, and which
immediate sound should cut through it. In fishing, the reel and line carry the warning.
The score can build with visible strain and leave room for the fish breaking the water.

Take the phase order from `ga-game-design/structures/<genre>.json`. Use each level's
`tension` to spot the opening, escalation and climax, and use `rest.active` and
`rest.activity` to plan audible recovery. Record the source level ID, visible pressure
trigger, arrangement and exit. During a rest, thin the pulse or bass and keep room for
the player's recovery action. As pressure returns, build layers from the same motif.
Measure an authored minute that includes the actual busiest mix and a rest. Walk the
same phase changes in A9 and listen through repeated actions and decoded loop joins.

### Brief and reference board

Write the score's emotional arc, core instruments and accent instruments. Specify the
dynamic range, occupied registers and which action sounds need room. Open and audition
real tracks for the private board. Save each artist, link, timestamp or section and one
craft choice in working notes. In published design material, describe the genre, texture,
density, form and the job the cue performs. Mark material under consideration for reuse
and record its source in the asset ledger if it ships.

Example board for a small fishing game:

| Reference and section | What to take for the game |
|---|---|
| Single melodic voice in the opening phrase | Establish it over a spare bed. Give the title a short phrase the player can recognize on return. |
| Wide melodic restatement at the climax | Reserve the widest register and strongest restatement for the catch reveal and ending. |
| Sustained ambient loop | Use a restrained bed for the long wait and leave attacks free for tackle and water sounds. Record the selected asset and licence in the ledger. |

Write and approve one short original motif before arranging the full sheet. For the worked
example, the pitches are D4–A4–F4–E4 over D, with attacks on beats 1, 1-and, 2 and 2-and.
Record the notes, rhythm and phrase boundary as MIDI or a short demo. Mark which motif
fragment survives in each variation and where the cadence resolves or withholds it.
Keep later areas in the same family through related harmony, a consistent instrument palette
and recurring material. Freeze the theme and the transition grid at the vertical slice, then
add arrangements and routes as content milestones introduce new phases.

### Spot the cues

Start with a shared grid for cues that can overlap. Write each cue's trigger, cue ID, tempo,
meter, key or mode, instruments, loop length or one-shot length, motif variation, entry,
exit and foreground sound. Name each public `__GA__.phase()` from
`design/levels.json` and the default score cue for it. Add rows for scoped pressure changes
and the staged ceremonies in that phase. A cue can serve several phases if it fits each one.

| State / trigger | Example cue ID | Tempo, meter and key | Arrangement and exit |
|---|---|---|---|
| Title after sound unlock | `title` | 120 BPM · 4/4 · D minor | Triangle lead introduces the four-note theme over a quiet pad. Next bar to menu. |
| Menu | `menu` | 120 BPM · 4/4 · D minor | Soft pluck uses only D–A. Leave space for navigation cues. |
| Explore / public phase `water` | `explore` | 120 BPM · 4/4 · D minor | Pad and muted pluck, long gaps around the motif. Let water and reel define the place. |
| Tension / public phase `strike` | `tension` | 120 BPM · 4/4 · D minor | A soft bass and pulse enter. Repeat the opening fifth in shorter notes as the player reacts. |
| Crisis / public phase `run` | `crisis` | 120 BPM · 4/4 · D minor | Raise the motif an octave, add the full pulse and leave room for the strain warning. |
| Ceremony / catch or broken line in `run` | `landed`, `line-broke` | Free one-shot · pitches from D minor | Land the accent on the splash or the snap. Use a resolving lift for the catch, a falling tail for the break. Duck the bed. |
| Win | `win` | 120 BPM · 4/4 · D minor | Widen the voicing and resolve to high D. Enter on the next bar, under the tail of the reveal. |
| Loss | `loss` | 120 BPM · 4/4 · D minor | Low F–E fragment with a sparse pad. Leave room for the retry action. |

Keep stretches of routine play sparse and give state changes different energy without
crowding warnings. Map tension from public, visible information such as the rod bend.
Use hysteresis when selecting between tension states and smooth the stem gains. Queue the
latest requested cue for the next available bar. Let the outgoing cue play through the fade.
Keep overlapping chords compatible at every allowed join. If cues need different meters,
tempos or unrelated keys, arrange a bridge or rework the transition pair onto a shared grid.
Keep the one-shot tied to the visual impact even if the next score bar comes later.

### Pick one production line

#### Open

Shortlist one score family per game. Start with a composer's pack or related arrangements
from the same session. For a chiptune score, choose related loops, jingles and editable session files.
For sparse ambience, start with a sustained bed and arrange related layers around it.

1. Open the original asset page for each exact download. Verify author, filename, rights
   holder and licence version there, including any embedded sample restrictions. Record
   the page, verification date, licence URL and changes. Choose files cleared for editing
   and commercial redistribution, such as CC0 or CC BY, and include the credits and change
   notices for CC BY. A collection listing or a stream alone supplies no distribution grant.
   [CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/) · [CC BY 4.0 deed](https://creativecommons.org/licenses/by/4.0/)
2. Spot the pack against the cue sheet in scene. Keep a consistent palette and harmonic
   language. Check tempo, key, meter, phrase lengths, pickups and loudness. Fill gaps with
   arrangements of the same material, where permitted. Use a stereo master as one `pad` stem.
3. Align first downbeats and decoded sample lengths to the shared grid. Trim tails and codec
   padding in an editor. Export the packaged files, audition several wraps, and check every
   permitted crossfade in both directions where applicable. Record `source.kind: "pack"`
   with author, source URL and licence in `game/assets/manifest.json`.

#### Code

Stage a mood with the audio pack installer to copy the pinned synth library
bundle, runtime and full set of licence files. Add the composer when authoring original stems.
Load the local `Tone.js` and `ga-audio.js` as classic scripts before the view module. The
installer records the bundle and notice files in `game/assets/manifest.json`.

The example composer uses the pinned synth library synthesizers in offline contexts to render four
sample-aligned stems for each motif variation. They are two-bar sketches. Author longer
phrases and rests for a release, and use the approved motif, palette and variation
table. Use game-visible phase and tension to select a cue and set its stem gains.

```js
import { composeScore } from './compose-score.mjs';
import { createScore } from './ga-score.mjs';

const grid = { bpm: 120, beatsPerBar: 4, fadeBeats: 1 };
const audio = GAAudio.create({ storageKey: 'my-game-audio' });
const arrangements = {
  title: 'title', menu: 'menu', explore: 'explore', tension: 'tension',
  crisis: 'crisis', win: 'win', loss: 'loss',
};
let score;

audio.bindUnlock(document, async () => {
  const cues = await composeScore(Tone, grid, arrangements, audio.context().sampleRate);
  score = createScore(audio, { grid, cues });
  updateScore();
});

function updateScore() {
  if (!score) return;
  const phase = __GA__.phase();
  // Both helpers read the view and public state. cueFor also handles the shell and outcomes.
  const tension = visibleTension(__GA__.state());
  const cue = cueFor(phase, tension, __GA__.status());
  score.update(cue, tension);
}
```

Call `updateScore` when public phase, screen or pressure changes. Retain the latest view state
while preparing stems. Call `score.stop()` on teardown. The score uses the kit's music
level, ducking, master and mute. Each cue bank starts together at the playhead's bar offset
and fades in while the outgoing bank fades out. Stem gain changes happen within the bank
and preserve its playhead. Use the same player with decoded `audio.load()` buffers for
open or generated cues. Serve the browser assets locally. Keep this code out of headless
rules, observations and the simulation RNG. [the pinned synth library release](https://github.com/Tonejs/Tone.js/releases/tag/15.1.22)

#### Generated

Use a host music tool that can export audio. Approve a theme anchor, then keep the motif
prompt fixed and vary only the target section. Where the tool accepts an original MIDI or
audio conditioning file, reuse the approved anchor. Request split stems from one
composition or derive them from one session. Example fixed prompt for the brief above:

> Original instrumental fishing score. 120 BPM, 4/4, D minor. On a D pedal,
> D4 A4 F4 E4 at 1, 1-and, 2, 2-and. Keep that opening contour and downbeat grid.
> Quiet felt pluck, warm sine-like pad, soft bass, brushed pulse. Eight bars, clean
> first downbeat. Leave the foreground clear for water and reel transients.

Append a direction such as “crisis section, octave-up answer and a denser pulse” or
“loss section, low F–E echo, bass drops away.” Ask for each cue in the sheet, and render
stingers as isolated one-shots. A prompt alone cannot establish pitch, meter or decoded
length. Listen against the approved anchor, measure the tempo and downbeats, edit into
the shared grid and reject takes whose motif or performance cannot be aligned. Keep the
approved audio, prompt, job ID, model and edits. Open the provider's terms for the intended
release and record the rights and date. Use the [generated manifest workflow](#package-the-audio).
[Example host API](https://elevenlabs.io/docs/api-reference/music/compose) · [Example music terms](https://elevenlabs.io/music-terms)

### Verify in play

The [A9 probe](#music-cue-sheet-and-routes) verifies existence, decoded
alignment and timing with seeded clicks. The live route matches each
registered stinger against the observed visual reveal. A timing pass still needs an audition for clashing harmony, buried action
sounds, jarring mix changes and motifs that disappear in their variations. Listen through
wait → pressure → release, both endings, a quick reversal and several wraps, on headphones
and a phone speaker. Save the scene and transition timestamps alongside the A7–A9 evidence.


## Synthesis recipes

Every recipe below is implemented in `kit/ga-audio.js` (`GAAudio.recipes`). Levels were measured
by rendering each recipe once through the kit's default buses and master chain in an
`OfflineAudioContext` at 48 kHz in a headless browser, then metering with `ga_harness.audio.loudness`
(BS.1770-5). From the repo root, run `python -m ga_harness.audio.measure_kit` to reproduce.
Momentary loudness integrates 400 ms, so very short sounds read low on it; judge them by peak.

Notation: `env(a, peak, hold, d)` = linear attack `a` s to `peak` (dB, pre-bus), hold, then
exponential decay over `d` s to -80 dB. Frequencies in Hz. `p` = per-play pitch factor
(±50 cents random unless `vary: false`).

### Building blocks (why the numbers look like this)

- **Attack ≥ 1 ms, never 0.** A gain step from 0 to full is a click. 1–5 ms for percussive,
  10 ms or more for tonal pads.
- **Exponential decays** sound natural because perceived loudness is logarithmic;
  `exponentialRampToValueAtTime` cannot reach 0, so ramp to `peak × 1e-4` (-80 dB) and `stop()`
  the source just after.
- **Noise** is one 2 s white buffer and one brown buffer per context, looped and started at a
  random offset; filtering shapes it into clicks, whooshes, wind and crowds.
- **Square waves** are bright and old-console; soften with a low-pass at 4–7 kHz. **Triangle**
  is the friendly default for UI tones. **Sine** for sub-bass thumps and pure ticks.
- **Intervals carry meaning.** Rising perfect fifth or major arpeggio = yes/gain; the same
  falling = back/loss; minor second (beating) = wrong; falling minor triad = failure.

### UI family (bus `ui`)

| Recipe | Construction | Duration | Peak / M-max (dBFS / LUFS) | Use |
|---|---|---|---|---|
| `tick` | white noise → band-pass 3500 Hz Q 2, env(1 ms, +3 dB, 0, 30 ms); plus sine 1800·p, env(2 ms, -1 dB, 0, 25 ms) | 40 ms | -24.6 / -46.4 | every button press, including the idle action |
| `hover` | sine 2400·p, env(2 ms, -18 dB, 0, 20 ms) | 30 ms | -44.3 / -64.4 | pointer enters an actionable hotspot; never on touch |
| `confirm` | triangle E5 659.25 then B5 987.77, 70 ms apart, each env(4 ms, -12 dB, 0, 120 ms) | 220 ms | -12.1 / -30.0 | a decision is committed |
| `cancel` | the same notes falling (B5 → E5), -14 dB | 200 ms | -14.1 / -33.3 | back, undo, close |
| `deny` | square G3 196.00 + G#3 207.65 (minor second, ~12 Hz beating) → low-pass 900 Hz, env(5 ms, -15 dB, 30 ms, 140 ms) | 220 ms | -15.7 / -32.9 | illegal action; dull, short, never alarming |

### World family (bus `sfx`)

| Recipe | Construction | Duration | Peak / M-max | Use |
|---|---|---|---|---|
| `coin` | square B5 987.77·p for 70 ms then E6 1318.51·p, low-pass 6 kHz, gain -14 dB held 70 ms then exp. decay to 350 ms | 360 ms | -9.3 / -17.9 | money or resource gained |
| `spend` | sines 2100, 3300, 4700·p (inharmonic "bell"), peaks -10/-13/-16 dB, decays 250/200/150 ms; noise → high-pass 4 kHz, 20 ms tick | 270 ms | -19.5 / -29.1 | money paid out, resource used |
| `thud` | sine 160·p falling exponentially to 45 Hz in 120 ms, env(2 ms, 0 dB, 0, 220 ms); noise → low-pass 800 Hz, env(1 ms, -8 dB, 0, 50 ms) | 250 ms | -15.3 / -26.4 | impact, a door shutting, a default landing |
| `whoosh` | noise → band-pass Q 1.2 sweeping 300 → 2500·p Hz in 280 ms; gain 0 → -9 dB at 120 ms → 0 at 300 ms | 300 ms | -12.4 / -23.5 | transitions, something flying across the screen |
| `warn` | two sine thumps 120 → 50 Hz in 80 ms, 180 ms apart ("lub-dub"), peaks -6 / -10 dB, decay 120 ms | 340 ms | -6.4 / -23.1 | a meter approaching its threshold; repeat faster as it nears |

### Stingers (bus `stinger`, duck beds by -8 dB)

| Recipe | Construction | Duration | Peak / M-max | Use |
|---|---|---|---|---|
| `success` | triangle C5 E5 G5 C6 (523.25, 659.25, 783.99, 1046.50), 90 ms apart, -13 dB, last note 800 ms decay; square one octave up at -27 dB; low-pass 7 kHz | 1.1 s | -6.1 / -16.5 | beat cleared, win |
| `failure` | triangle A4 F4 D4 (440, 349.23, 293.66), 160 ms apart, -12 dB, last note 900 ms; low-pass closing 2400 → 500 Hz over 1 s | 1.3 s | -6.6 / -16.5 | beat lost, game over: sober, not mocking |

### Beds (always on during play)

| Bed | Construction | Level alone (20 s) |
|---|---|---|
| `room` | brown noise → low-pass 500 Hz Q 0.5, cutoff drifting ±150 Hz with a 0.07 Hz LFO, -6 dB; fade in with time constant 0.8 s | (subset of murmur) |
| `murmur` | `room` + white noise → band-pass 700 Hz Q 0.8, amplitude-modulated at 4.3 Hz (syllable rate) depth 0.4, -14 dB | -25.4 LUFS integrated, -13.3 dBTP |
| music (4 layers, intensity 1) | see below | -23.6 LUFS integrated, -12.2 dBTP |

Other beds follow the same pattern: wind = band-pass noise with a slow random cutoff walk; rain =
high-passed noise plus sparse 2 ms clicks; machinery = a low sine pair 0.5–2 Hz apart (beating)
plus band-passed noise; night = sparse filtered "crickets" (4–5 kHz sine pulses at 15–20 Hz
amplitude modulation). Keep any loop at least 20 s, or not a loop at all (generated).

### Adaptive music engine (bus `music`)

Four vertically layered parts on one clock, A minor, Am–F–C–G, 96 BPM, eighth-note scheduler:

| Layer | Fade-in over intensity | Construction |
|---|---|---|
| pad | 0 (always) | triangle triads, 400 ms attack, held 3.4 beats, released by beat 4, low-pass 1200 Hz, -20 dB |
| bass | 0–0.25 | sine root, beats 1 and 3, decay 1.6 beats, -12 dB |
| pulse | 0.25–0.5 | white noise → high-pass 6 kHz, off-beat eighths, 50 ms, -22 dB |
| lead | 0.5–0.75 | triangle motif on eighths 1, 4, 7, -20 dB |

`music.update(phase, tension)` combines the phase floor and an observable pressure signal.
The layer gains settle over about 2 s. A 25 ms lookahead loop schedules notes that fall
within the next 100 ms of `AudioContext.currentTime`. For section changes, author a
transition on a shared bar grid. See adaptive music.

Replace the stock progression per game: a calm management sim wants major-mode, slower
(70–90 BPM), more pad; a timing arcade wants 120–140 BPM and a stronger pulse. Tempo and key
are art direction; the layering mechanism stays.

### Mapping game events to recipes (pattern)

```js
const audio = GAAudio.create({
  storageKey: 'ga-audio-' + GAME_ID,
  phaseIntensity: { opening: 0, rush: 0.5 },
});
audio.bindUnlock();                                   // opens audio after the first gesture can paint
audio.onCaption((text) => captionEl.textContent = text);
document.addEventListener('click', (e) => {          // input acknowledgement: immediate
  if (e.target.closest('[data-ga-action]')) audio.play('tick');
});
function consume(S) {                                 // world answers: on the impact frame
  for (const e of newEvents(S)) {
    if (e.kind === 'deposit') later(COIN_FLIGHT_MS, () => audio.play('coin'));
    if (e.kind === 'default') audio.play('thud', { caption: '[a loan goes bad]' });
    if (e.kind === 'shortfall') audio.play('deny', { bus: 'sfx', caption: '[the till is empty]' });
  }
  audio.music.update(window.__GA__.phase(), clamp01(S.queue.length / S.vaultCapacity));
}
```

### Open-source generators (reuse with provenance)

- A small generated-effects library can render a sound into an `AudioBuffer` from about 20
  numeric parameters. Check the controls for pitch, duration and envelope before using it.
- Use a preset synthesizer for short pickup, laser, explosion, power-up, hit, jump and selection cues.
  Tune duration and pitch around the game's action timing.

Record either in `game/assets/manifest.json` as `{ "kind": "code", "url", "author", "licence" }`
even though no file asset ships.

### Sources

- Measurements from the kit recipe probe on 2026-11-30, headless browser automation (browser automation 1.65.1),
  48 kHz. Numbers vary by about ±0.5 dB between runs because noise buffers are random.
- [Precise web audio scheduling](https://web.dev/articles/audio-scheduling)
  (25 ms timer, ~100 ms lookahead, schedule on `currentTime`).
- Adaptive music talk on pure vertical layering,
  2021-10-20 (synchronised layers, a six-layer system, layers as progress).
- Andy Farnell, *Designing Sound*, the academic publisher 2010 (procedural sound design method; book, not
  re-checked page by page).
- Note frequencies: 12-TET with A4 = 440 Hz.
- The ±50 cents / ±1.5 dB variation and the 30 ms repeat guard are practice values chosen for
  this kit, not taken from a published standard (unverified as industry norms).


## The web audio platform: autoplay, devices, formats, budgets

### Autoplay policy and the unlock

- The Web Audio API 1.1 draft says a new `AudioContext` always begins `suspended`, and the user
  agent may allow it to start only once the page has **sticky activation** (the user has
  interacted).
- In the default verification browser (media from major version 66, Web Audio from 71), a context created
  before a user gesture starts `suspended`; call `resume()` from a gesture handler, or create
  the context inside it. Muted autoplay is always allowed; autoplay with sound needs prior
  interaction (or, on desktop, high Media Engagement Index; on mobile, an installed PWA).
- Browser API documentation: user interaction means clicking, tapping or pressing keys; `play()` on media returns a
  promise that rejects with `NotAllowedError` when blocked; `navigator.getAutoplayPolicy(
  'audiocontext' | 'mediaelement')` returns `allowed`, `allowed-muted` or `disallowed` where
  supported. Feature-detect the method.

**Pattern for the first interaction:**

```js
const audio = GAAudio.create();
audio.bindUnlock(document, () => audio.music.start());
languageButton.addEventListener('click', () => {
  updateLanguageAndDraw();
  audio.play('tick');
});
```

The kit listens for a trusted `click` or `keydown` in capture phase and schedules a timer
from `requestAnimationFrame`. The input handler can update the screen before the browser
creates the context and builds the mixer. The first ordinary cue waits for startup and its
caption is available immediately. Start optional beds and decoding from the ready callback.
For a custom mixer, use the same animation-frame-then-timer pattern and deduplicate pending
startup. Web Audio can use sticky user activation. Check playback on the target device.
[Autoplay policy](https://developer.chrome.com/blog/autoplay#web_audio),
[User activation in an alternate browser engine](https://webkit.org/blog/13862/the-user-activation-api/).

**Measured in the headless browser (browser automation 1.65.1, 2026-11-30):** with the default launch
flags, a context created on load reports `suspended`, and becomes `running` after a trusted
mouse click (`page.mouse.click`). Passing `--autoplay-policy=user-gesture-required` or
`no-user-gesture-required` made the same context start `running` with no gesture, so tests
must use the default flags. The automation calls `page.evaluate`, `waitForFunction`,
`waitForSelector` and `locator.boundingBox` call granted the page user activation (observed
`navigator.userActivation.hasBeenActive` flipping right after the call), so an autoplay test
must not run page script before its first trusted click. See `automated-checks.md`.

### Audio on mobile

- Browser bug reports (237322 and related) describe Web Audio being muted by the iPhone ring /
  silent switch because the default audio session type is ambient, and report that setting
  `navigator.audioSession.type = 'playback'` (mobile browser on system version 17 or newer) makes it play. The Audio
  Session draft (2024-11-13) defines `auto`, `playback`, `transient`, `transient-solo`,
  `ambient`, `play-and-record`. The ambient session mixes with other audio. Keep the default
  to respect the silent switch and make the game fully playable muted. Offer `playback` if sound
  is essential and the person asked. Behaviour on current iOS is
  **unverified first-hand** (bug threads, not documentation).
- Contexts are suspended when the page is backgrounded on iOS (bug reports); resume on
  `visibilitychange` back to visible.
- Older versions of the browser expose `webkitAudioContext` on old versions; `window.AudioContext ||
  window.webkitAudioContext`.

### Tab visibility

Suspend the context when `document.hidden` becomes true and resume when visible (the kit does).
It saves battery, stops music leaking from a background tab, and avoids the beds drifting out
of sync with a paused `requestAnimationFrame` loop. The headless browser does not report a
background tab as hidden (measured: `bringToFront` on another page left `visibilityState`
`visible`), so the A6 check simulates the event.

### Latency

- `latencyHint: 'interactive'` (the default) asks for the lowest latency without glitches.
- `ctx.baseLatency` (context processing) and `ctx.outputLatency` (to the device; Baseline 2025
  per browser API documentation) estimate the delay to the speaker. The headless browser reported 5.3 ms and 24 ms.
  Bluetooth headphones add far more and cannot be fixed by the page; sync visuals to the
  audio clock only for rhythm games, and offer a calibration offset there.
- After startup, trigger sounds in the input handler or schedule with `start(ctx.currentTime + dt)`.
  The deferred task is for initial context and mixer creation.

### Files: when code is not enough

Use recorded or generated files only for what synthesis does poorly (voices, real-world
recordings that the topic needs, a composed theme the person asked for).

| Use | Format | Settings (practice values, tune per project) |
|---|---|---|
| Short SFX | Opus in WebM/Ogg + MP3 or AAC (MP4) fallback | mono, 48 kHz, 64–96 kbps; decode once to `AudioBuffer` |
| Music loops | Opus + MP3/AAC fallback | stereo, 96–160 kbps; stream long tracks with `<audio>` + `MediaElementAudioSourceNode` |
| Never ship | WAV / uncompressed | (only as source material) |

The codec guide reports Opus from `chromium` 33 and `firefox` 15, and the platform browser at version 11 only in a CAF
container. Use AAC in MP4 or MP3 for compatibility, and do not rely on Vorbis in the platform browser. The guide lists at least
100 ms latency for AAC and MP3 versus 5–66.5 ms for Opus, which matters for gapless loops. browser API documentation Web Audio
best practices: stream long tracks via a media element, fetch and decode short sounds into
buffers. Byte budget (practice, unverified as a norm): keep all audio under ~1.5 MB for a
15-minute web game so first play starts fast on mobile; synthesis costs zero bytes.

**Provenance**: every file goes into `game/assets/manifest.json` with `url`, `author`,
`licence` (as stated on the source page: CC0, CC BY with the attribution text, etc.), and
`requested` quoting the person if it is a pack or generated. CC BY-NC and unclear licences are
not shipped.

### Sources

- web standards documentation, *Web Audio API 1.1*, Working Draft 2026-09-22 (initial `suspended` state, "allowed to
  start", sticky activation, `latencyHint` categories). w3.org/TR/webaudio-1.1/
- [Autoplay policy](https://developer.chrome.com/blog/autoplay): versions 66 and 71, gesture + `resume()`, media engagement and test switches.
- browser API documentation, "Autoplay guide for media and Web Audio APIs"; "Web Audio API best practices";
  "AudioContext.outputLatency"; "Web audio codec guide" (developer.mozilla.org).
- web standards documentation, *Audio Session*, Working Draft 2024-11-13. w3.org/TR/audio-session/
- the alternate browser engine Bugzilla 237322 "webaudio api is muted when the iOS ringer is muted" and related
  threads (https://bugs.webkit.org/show_bug.cgi?id=237322); secondary, behaviour unverified on device.
- Local measurements from the audio probe and scratch tests using the default browser and automation package version 1.65.1,
  2026-11-30.


## Physical effects v1.0.0

Use these short synthesized cues to confirm a contact, show which way something moved, or distinguish a machine engaging from a vehicle rolling past. The main cues are level-matched in the dry audition. Every cue has three seeded takes. The game renderer chooses the moment and source position from public scene state. It shows the same foot plant, crossing, mechanism or vehicle motion with audio off.

| Pack | Cue | Layered sound | What the player reads on screen |
| --- | --- | --- | --- |
| Foot and material | `gravel-step` | Grit strike, irregular crunch, scattered grains | The planted sole disturbs loose gravel at that tile |
| Foot and material | `crate-setdown` | Corner knock, hollow wood body, settled thump | The crate meets the surface and stays seated |
| Motion and crossing | `air-sweep` | Brief air edge, broad rush, soft decay | The object path shows direction and relative speed |
| Motion and crossing | `line-cross` | Short bright scrape, sliding body, fading friction | The marker changes state exactly as the object crosses it |
| Machine and traffic | `clutch-seat` | Tooth click, pitched vibration, fading ring | The arm seats and the drive indicator changes |
| Machine and traffic | `wheel-pass` | Tyre edge, rolling pulse, dwindling tread | The visible vehicle or edge arrow shows direction and speed |
| Machine and traffic | `yard-wash` | Soft entrance, broad wash, dissolving tail | Background texture has no gameplay meaning or caption |

Recipes define `contact`, `body` and `tail` as `[offsetMs, durationMs, attackMs, noiseBandHz, resonanceHz, gainDb]`. All offsets start from the visible impact or crossing. A take contains `[noiseSeed, pitchMultiplier, bodyTailLengthMultiplier, levelTrimDb]`. `gainDb` is the per-cue trim applied before the kit. The renderer uses band-shaped seeded noise and two damped partials, with a pulsing body on grit, the clutch and the tyre. It renders stereo PCM at 48 kHz. The play adapter rotates take indexes 0, 1, 2 per cue and suppresses duplicate starts of the same cue within 70 ms. This affects playback only. Use the same `captionFor` call even when the sound is skipped.

### Space and reduced sound

- Project pan relative to the camera from −1 at the left edge to +1 at the right edge. Equal-power gains are `cos((1 + p)π/4)` and `sin((1 + p)π/4)`, with `p = pan × 0.9 × (1 − 0.45 × metres/16)`. Distance uses scene metres, clamped at 16. Set `mono: true` to centre both channels at equal power.
- Distance loss in dB is piecewise linear through `(0 m, 0)`, `(1 m, 0)`, `(4 m, −6)`, `(8 m, −12)` and `(16 m, −20)`. Cover uses `occlusion` between 0 and 1. At 0, 0.5 and 1 the losses are 0, −3 and −9 dB, with low-pass cutoffs of 11,000, 2,500 and 850 Hz. Interpolate between these points and divide the cutoff by `1 + metres/32`.
- A moving source can supply `endPan`, `endDistance` and `endOcclusion` from the visible post-impact path. The pan stays at its starting point for the first 24% of the cue and moves to its endpoint by 58%. Gain and filter coefficients interpolate across the whole cue. Set `speed` from 0 to 1 using the game's public speed range. Faster cues have a higher pitch and a shorter body and tail. `direction` and the displayed speed class come from the same visible movement. For example, `captionFor('wheel-pass', { locale: 'zh-CN', direction: 'right', speed: 0.8 })` yields `车辆驶过 · 向右 · 快速`.
- Reduced audio keeps the contact and short body, lowers the level, caps the cutoff at 2.4 kHz, removes the pulsing body and tail, and suppresses `yard-wash`. Use this alternative wherever a motor, horn-like sound or repeated impacts would be intrusive. Mute suppresses the sounds and preserves the same captions and scene cues. A pulse or lamp can still show the machine engaging when sound and motion are both reduced.

### Import into a game

Copy `recipes.mjs` and `physical-sfx.mjs` to `game/audio/physical-sfx/` together. Use the game's already-staged `GAAudio` kit and one audio instance. Load the kit script before the view module. The extension adds no files to the fetch or decode path. Map only cues that fit the game, and list their action or event, trigger, `sfx` or `amb` bus, localized caption key and visual equivalent in `design/audio.md`. The cue-specific records in `recipes.mjs` include both base captions. Games may localize the returned `audio.physical.<id>` key in their own tables.

```js
import { captionFor, createPhysicalSfx } from './audio/physical-sfx/physical-sfx.mjs';

const audio = GAAudio.create({ storageKey: 'ga-my-game-audio' });
const physical = createPhysicalSfx(audio);
audio.bindUnlock(document, () => audio.ambience('room')); // Omit the bed on a quiet stage.

// In the real input handler, acknowledge the action before painting its outcome.
// audio.play('tick');

// Call from the view on the frame that shows the already resolved crossing.
function showCrossing(event, settings, view) {
  view.showCrossingMark(event);
  if (settings.captions) {
    const cue = captionFor('line-cross', { ...event, locale: settings.locale });
    view.showSoundCaption(cue);
  }
  physical.play('line-cross', { ...event, mono: settings.mono });
}
```

Pass the visible position and normalized motion data as `event`. Commit rules and legality synchronously in the game's existing action handler. Stamp each impact once in the view, including when several simulation ticks render together. Clear pending view impacts on reset or restore, and rebuild the view from the current state. Do not use sound readiness, playback completion or take selection to gate decisions. Caption independently of the audio return value and keep it readable for at least 1.5 s or longer as the localized string needs. For rapid repeats, update the visible event immediately and coalesce identical live announcements without removing the on-screen changes.

The kit's ordinary input tick can acknowledge the first trusted action while audio unlocks. A physical cue whose impact happened before the context ran is skipped. The player still sees the impact and its caption at the scheduled frame. If a device has no Web Audio support or refuses to resume, use that same view path. Call `physical.play('yard-wash', position)` only for occasional visible background activity. It routes to `amb` and receives the kit's existing ceremony and voice ducking. Main effects go to `sfx`. Use the kit's standard settings and keep the bed low enough that ordinary contacts stay legible. Ordinary contacts leave the shared ceremony duck envelope alone.

### Replay and review

Install the Python tools and run from the checkout root.

```sh
python -m ga_harness.audio.physical_audition --out .ga-tmp/physical-sfx-audition
```

The export is an 18.97 s, 48 kHz stereo audition with all 21 takes, mirrored passes, a far pass, an occluded pass and a reduced mono pass. `timeline.json` gives exact start times, variants, scene values and captions. The audition measures the dry output; browser and device reviews use the full game mix. Keep the export local.

After integration, replay a fresh seeded opening through the first meaningful contact, repeat that cue several times and finish the run. Replay the same decisions with mute, reduced, mono and unavailable audio. Match action IDs, outcomes and visible consequences. Run the existing audio probe for trusted unlock, first-input latency, mute proof and the 60 s destination mix. For physical cues, record the actual visible contact timestamp alongside audio scheduling and captured output onset. Use the ceremony probe for genuine ceremony cues, which have their own IDs. Probe commands and thresholds.

Listen at the same device volume on headphones and a phone speaker. Record device, OS, browser, route and sequence, then note whether the material is recognizable, the directions differ, the contact lands on the visible frame, and the cue remains clear under music. Try `Safari` on desktop and a real phone with the ringer both on and off, after backgrounding and after mute toggles. Compare normal and reduced modes and note any audible fatigue on repeats. Platform notes.

See Sources and licence for the import ledger and reference versions.


## Sources and licence

| File or output | Source and version | Licence and role |
| --- | --- | --- |
| `recipes.mjs` | Original physical-effects data, v1.0.0 | `MIT`, Game-Anything contributors |
| `physical-sfx.mjs` | Original renderer and existing kit adapter, v1.0.0 | `MIT`, Game-Anything contributors |
| `ga_harness.audio.physical_audition`, `test_physical_sfx.py` and `physical-sfx.test.mjs` | Original local export and checks, v1.0.0 | `MIT`, Game-Anything contributors |
| `physical-sfx.wav` and `timeline.json` | Local outputs generated entirely by those v1.0.0 recipes and tools | Project-original, release under `MIT` if approved for distribution |
| `README.md` and `SOURCES.md` | Original mapping, review and provenance text, v1.0.0 | `MIT`, Game-Anything contributors |

Repository `MIT` licence. Generated takes contain only mathematical noise and oscillation. There are no recordings, external audio clips or third-party code in this extension. The two runtime modules are the only files needed by a game that already has the audio kit. If distributing copied runtime modules independently, retain the project licence and record their paths, version, source and authorship in the package ledger. If exporting any individual clip for release, record its cue ID, zero-based take, recipe version, export settings, relative asset path and SHA-256 after final encoding. Check every distributed file against that record.

### Technical and design references

- Web Audio API, Recommendation of 17 June 2021, Permissive Document License. The `createBuffer` and buffer-source contracts informed the adapter. [Specification](https://www.w3.org/TR/2021/REC-webaudio-20210617/).
- Each cue records its material, duration, level, attenuation, rolloff and variants.
- Use a bank of prepared takes for frequently repeated effects.


## 双语短语音与字幕 / Bilingual voice barks

《印版边沿》发生在一间手工印坊。梁禾掌印，许青扶纸。墨漫过定位线时，玩家可以先吸墨，也可以直接压印并看到纸边蹭脏。定位线、纸边状态、操作和结果都在场景里。字幕标出是谁发现了什么，并给两个人不同的说话节奏。

### 台词和演出

lines.json 提供 8 个稳定台词 ID、16 份录音稿和对应字幕。每位角色在两种语言里都有常态、紧张、反应和结局各一句。

| ID | 说话人 | 时机 | 画面动作 |
| --- | --- | --- | --- |
| `liang.ready` | 梁禾 / Liang | 常态，纸角对线 | 指尖点定位线，纸角留在画面里 |
| `qing.ready` | 许青 / Qing | 常态，纸张摁稳 | 许青接话，扶纸的手落定 |
| `qing.ink` | 许青 / Qing | 紧张，墨靠近纸边 | 许青看向墨边，墨迹继续漫开 |
| `liang.hold` | 梁禾 / Liang | 紧张，墨越过定位线 | 梁禾抬掌挡住压柄，墨迹盖线 |
| `liang.blotted` | 梁禾 / Liang | 反应，边缘吸干 | 梁禾抬起吸墨纸，露出干净纸边 |
| `qing.guide` | 许青 / Qing | 反应，再次看到定位线 | 许青沿着露出的线扫一眼 |
| `liang.finished` | 梁禾 / Liang | 结局，干净印样揭晓 | 翻起纸角，露出完整边缘 |
| `qing.smudged` | 许青 / Qing | 结局，污边揭晓 | 许青看过污边，转身拿新纸 |

场景采用手势、视线和道具同步。上表每一行在该动作的揭示帧派发一次，字幕和声音使用同一个公开事件 ID。首版没有嘴形轨。之后如果给角色配嘴形，从最终录音标出可听首音、停顿和尾音，再锁同一语言、同一录音版本的演出。快进、取消和切语言时结束旧嘴形。没有可用录音时保留动作和字幕，让嘴部回到静止姿态。

字幕用两地自然说法保留同一事实。英文 `qing.smudged` 的录音稿说 “fresh paper”，短字幕用 “more paper” 缩短读屏，两者都说明要拿新纸再试。其余字幕沿用各语言录音稿。台词文字与说话人分行，正文目标每行最多 40 字符。字幕时长至少 1.5 秒，并按该语言的读速和实际声轨时长调整。正式场景给字号、底色留设置空间，在小屏实测字幕与控件的净空。说话人不在镜头时，用同一字幕条显示名字，避免把文字挂在错误对象上。

### 接入

展示页 是一个轻量试听夹具，包含可操作的好坏两种结果以及静音、跳过、重试和中途换语言。用本地静态 HTTP 服务从仓库根提供文件后，访问 `/integrations/skills/ga-audio/extensions/voice-barks/sample.html?lang=en` 或加 `?lang=zh-CN`。默认字幕开启。测试音由代码生成，界面明确标为无对白。播放测试音需要混音器提供下文的取消接口。

1. 宿主从规则层读取已经揭示的状态，在渲染层把事件映射到稳定台词 ID。为每次实际发生的事件生成 occurrence ID，例如 `episodeIndex + '/' + event.sequence`。重复渲染沿用同一 ID。
2. 先按宿主的可信手势接入 `audio.bindUnlock(document, onReady)`。在 `onReady` 中按台词 ID、locale、录音版本预解码批准的本地短轨。用 `audio.load(url)`，加载完成后缓存 buffer。缺音、解码失败或声音尚未解锁时，本次即时显示字幕，录音准备好后供下次事件用。
3. 在揭示帧提交场景变化并调用 `cue`。字幕渲染用 `textContent`，以名字标记说话人，`aria-live="polite"`。带 Life kit 的游戏可把当前字幕绑定到项目的头像气泡和发言者头部投影，正常播放时仍用实际渲染发布 Life witness。保持一处屏幕朗读输出。
4. 选择始终由场景的玩家输入驱动。跳过走 `cancel('skip')`，离开、读档和重试走 `reset()`。静音或语音音量降到零时调用 `silence()`，字幕继续显示。换语言时更新文档语言和场景文本，再走 `setLocale(locale)`。当前字幕从同一 ID 重译并给足阅读时间，旧声轨停止。下一条使用新语言。
5. 语音独立走已有 `voice` 总线和压低背景的包络。现有 `audio.play(name, { bus: 'voice', buffer })` 只返回字幕字符串。可取消的短句接 `audio.playVoice(name, { buffer, caption: '' })`，该入口是待合入的混音器补丁。接口返回音频时钟上的 `at`、`end` 和可重复调用的 `stop()`。夹具在未带此入口的版本自动用字幕。

```js
import { createBarks, kitVoice } from './voice-barks/barks.mjs';

const key = (lineId, locale, revision) => JSON.stringify([lineId, locale, revision]);
const decoded = new Map();
const barks = createBarks({
  catalog,
  locale: currentLocale,
  render(item) {
    speaker.textContent = item?.speaker ?? '';
    subtitle.textContent = item?.text ?? '';
  },
  playVoice: kitVoice(audio, {
    getBuffer: ({ lineId, locale, recording }) =>
      decoded.get(key(lineId, locale, recording.revision)),
  }),
});

// approvedAssets 来自已核对的资产台账，url 为随包文件。
audio.bindUnlock(document, () => {
  for (const { lineId, locale, revision, url } of approvedAssets) {
    audio.load(url).then((buffer) => decoded.set(key(lineId, locale, revision), buffer))
      .catch((error) => recordAssetLoadError({ lineId, locale, revision, error }));
  }
});

// 由宿主的渲染回调接收刚刚揭示的公开事件。
function onReveal(event) {
  barks.cue(event.lineId, event.occurrenceId);
}
```

同一 occurrence 只消费一次。不同 occurrence 的同句冷却默认 2.2 秒，从首次接受该行起计。当前句内，优先级为常态、紧张、反应、结局，依次递增。高优先级发言抢占，低于或等于当前优先级的发言直接略过。一对需要听完的互答由场景在前句读完后派发第二个事件。缺音和声音关闭时走相同的事件选择，字幕计时和玩家操作各自独立。

正式混音沿用现有语音包络，音乐和环境声同时下降 7 dB，40 ms 进入、320 ms 恢复。语音量与背景包络各自独立。拟议取消接口用最多 12 ms 淡出当前语音，再开始替换句，重排语音压低包络，场景的结果音仍使用既有 stinger 总线和包络。参见 音量与压低背景。

### 重录和许可

1. 以 `lineId + locale + recording.revision` 命名工作稿及导出，保留一份干声母带与无处理台词稿。方向字段给两种语言的演员同一场景意图，`targetMs` 给剪辑起点。录短句时前后留剪辑余量，导出时校对首辅音和尾音。
2. 修改录音稿、表演或嘴形对应关系时递增该语言的 `recording.revision`，清空旧导出引用，重新签收。字幕为了显示宽度而略缩时，保留录音稿，并逐句核对事实、可选动作和语气。
3. 取得真人表演者对录制、编辑和游戏内使用的明确同意，另核对离线副本及可移植包的公开再分发权。逐条填入 `performer`、`consent.status: "approved"`、`consent.recordId`、`licence.id`、`licence.redistributable: true` 与批准文件。凭证留在私有制作档案，随包台账使用可核对的引用和允许公开的署名。没有公开再分发权限时，保留文字分支。
4. 游戏资产台账记录批准的音频文件、版本、来源或自录记录、署名、许可与内容摘要。发布版本优先用宿主实测可解码的压缩格式，归档保留干声母带。见 [资产业务和音频导入](assets.md#audio)。
5. 首版全部 16 份录音为待录，真人声样和可移植声音来源均为空。台词和夹具代码采用仓库 `MIT` 许可。测试音只用于走查混音器，分发包可以直接去掉试听开关并保留字幕路径。

### 试听与打点

见正常播放与手机扬声器路线。置换台词以后，先走静音好坏结果，再检查抢话、失败回退和录音可懂度。

### 上线前复核

- 在同一条时间线上标出台词、字幕和动作，逐个核对三者的触发时机。
- 台词定稿后再录音。逐句核对字幕与演出，静音走完各条分支。
- 为语音单独标记压低背景声的起止点，再用目标设备试听音量恢复。
- 复核对话时，确认说话人清楚可辨，字幕字号可以调整。


## 试听与事件时间线

用同一构建跑正常速度两次。第一遍走日常播放路径和音量设置，第二遍用手机自带扬声器。每遍记录构建、语言、浏览器、设备、扬声器、音量与是否启用背景乐。合成测试音可查出截断、叠声和背景恢复。配音可懂度和嘴形留给批准的真人录音版本。

| 路段 | 操作 | 要核对的事件 |
| --- | --- | --- |
| 常态与重复 | 打开页面，读梁禾的提示，再扶住纸。在调试台调用 `replayVoiceBarkCue()`。冷却后调用 `replayVoiceBarkCue({ fresh: true })` 重播同句。 | 开屏只有字幕。重复渲染不改显示时长，不增加语音启动。独立事件冷却后可重播。 |
| 抢话 | 扶纸后趁许青仍在发言检查定位线，或趁紧张句播着吸墨。 | 道具先发生状态变化，新字幕有正确说话者。前一声轨按淡出停止后再起新轨。背景没有突然冲到前景。 |
| 取消 | 在一句中间跳过。另跑一遍，在句中静音或把语音归零。 | 跳过清掉当句字幕。静音保留字幕。恢复音量后，只有下一个事件会起新句。 |
| 中途换语言 | 在检查定位线后的发言中，把简中切到英文。下一次互换顺序。 | 停住旧声轨，当前字幕用新语言重排，选项和结果状态一致。下个动作展示目标语言并使用对应试音或录音。 |
| 只有字幕 | 关闭测试音和背景，或直接用未加取消接口的混音器。各语言各完成一次吸墨再压印、一次直接压印。 | 即使跳过字幕，纸边提示仍能支持选择。两条分支得到干净印样和污边结果。 |
| 回到开头 | 在结果字幕中换张纸或切到后台再返回。 | 重试进入新纸，旧计时器和声音清掉。后台返回没有延期重播。 |

保存时间线到本地 `qa/voice-barks-normal.json` 与 `qa/voice-barks-phone.json`，可以从展示页的 `readVoiceBarkTimeline()` 导出按时间排列的事件。复核录像或录音后补入观测值。把播放设置、构建和事件都放进同一份记录。

| 字段 | 记录方式 |
| --- | --- |
| `scene-update` | 页面相对时间 ms，包含公开动作、事件 ID、状态和语言。正式游戏用实际呈现帧再记一次 on-screen 时间。 |
| `caption-show` / `caption-clear` | 页面相对时间 ms。对照事件 ID、说话角色、语言和被替换的原因。 |
| `voice-scheduled` / `voice-stop-scheduled` | 同一事件 ID 下记调度请求。用 `audioStart`、`audioEnd` 或 `audioStop` 保留 AudioContext 秒数。 |
| 可听或可见时间 | 试听时在同一份时轴记录音频首音、最后可听点、道具揭示、字幕出现和恢复背景的时刻，缺值写 `null`。分别保留两种时钟的记录。 |
| 手机追加项 | 环境、音量、持机距离、说话人辨识、急句可懂度、压低后背景恢复。记录听到的现象与对应事件 ID。 |

听当前主动作音和结果音是否仍能辨认。手机上重点核对纸边和定位线等词能不能听清，字幕能不能读完，窄屏是否挡住按键。混音器的时间为计划值。可听和可见的时间以实际播放采样为准。
