---
name: game-anything
description: "Turn a subject into a playable browser game that teaches through its rules, and carry it from the first brief to a release: the kickoff interview, the product and working rules, the nine stages, game design and genre teardowns, art direction, level, narrative, audio, accessibility, controls, engines, QA, playtesting and release. Use when designing, building, reviewing or shipping a game, when choosing what to make playable first, or when checking whether a build actually runs."
---

# Game Anything
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

Play games, learn anything. Turn whatever the user wants to learn into an interactive game where the knowledge lives in the rules of play, not in lesson screens. The player applies the subject by making decisions and seeing what follows. This folder is the one exception to the repo's 150-line cap: `references/` holds the upstream skills converted to plain reference files and is exempt. Everything we author stays under 150 lines anyway: this file, `scripts/`, `references/verify.md`, `tests/`.

## Step 0: check for the local CLI

Do this first. What you may claim depends on the answer. Run `ga --version`, then
`npx game-anything --version` if that is not found. Present: use it for everything it covers, `ga init`,
`ga start`, `ga next`, `ga serve`, `ga verify`, `ga export`, every `ga art` command and the play tools,
and follow the references literally, because they assume it. Absent: say so in one line and ask whether
to install it; install only after a yes. Check, install and fallback: [cli.md](references/cli.md).

**The rule:** a game is not called verified, tested or working unless `ga verify` or
`scripts/verify.mjs` ran on that build and passed. Try `ga verify` first; if the CLI is not installed or
the run fails, try `scripts/verify.mjs`. If neither can run (no Node 20+, no browser, no network for the
Chromium download, a timeout), say why in one line and carry on with the round: design, build, review by
eye, deliver. A failed verification never stops the work. What changes is the claim: the build is
**NOT VERIFIED**, the report gives the reason and the exact command that would settle it, and those
three words stay off it. Record it with `python3 scripts/verify_status.py --reason "<why>" --command
"<what would settle it>" --tried "ga verify"`, which writes `qa/not-verified.json` when no
`verification.json` could be produced.

## Step 1: choose the creation mode

Ask once, in the owner's language, before any design work: **Native or Guided?**

- **Native** starts from the brief and chooses the rules, engine, art and sound itself. No questionnaire
  and no templates: ask only if a missing detail materially changes the game.
- **Guided** reviews design, style and the first playable with the owner in stages, and may use
  templates and style packs.

The answer is the mode passed to `ga start`: `--mode native` or `--mode guided`, never `--mode auto`.
Keep it for that project and do not ask again on a later round. An explicit choice by the owner always
wins, and `--mode auto` stays only for model-based routing when the owner asks for it.

## The rules that always apply

Condensed. The full text is `references/product-rules.md` and `references/working-rules.md`, and those files win.

1. A real game, never a learning game. No lesson screens, glossary pop-ups, quizzes or edu-app UI.
2. Deciding rules are implemented faithfully. Record the source, the conditions and the accuracy
   boundary for every rule that changes a result.
3. Activity first: the thing people already enjoy doing with the domain is the game.
4. One hook a player can say in a sentence, and a moment a viewer over the shoulder can follow.
5. It looks like a game: coherent space, legible actions, visible consequences, motion honoured and
   reduced motion respected.
6. Original title, cast, art, music, interface, levels and dialogue. Record provenance and licence for
   everything that ships.
7. It opens and plays in a browser in the declared locales.
8. Judge by playing. Every visible change is looked at before it counts as done.
9. Never fake. No invented results, scores, screenshots, playtests or citations, and never loosen a check, threshold or budget to make something pass.
10. Partial is fine, silent gaps are not. End with what changed, what passed, what is unverified and what needs the user's decision.

## Run a round
Step 0. Ask once, then freeze the brief. Work the current stage. Design the experience. Make it and
look at it. Review by playing. Hand over the playable entry, the concept, the assumptions, the rules
the game claims to teach, the scope of anything measured, and one question about what should change first.

## Routing table

**Before doing any work in a domain, read that domain's reference first.** The row names the file;
the description tells you whether it is the right one. If two rows could apply, read the narrower one
and follow its links.

### Start, rules and stages

| Task | Read | What it covers |
| --- | --- | --- |
| Start a new game, or reshape a prototype | `references/start.md` | Create a new playable game from a brief: choose what to make playable first and what to leave open. Not for packaging or publishing. |
| Settle the requirements | `references/kickoff-interview.md` | The one kickoff message: at most four questions with recommended defaults, the domain boundary, and how to freeze the brief and trace every answer. |
| Find the current stage | `references/stages.md` | The nine-stage checklist from first message to handover, the craft routing table, and the verify and deliver conditions. |
| What a game must be | `references/product-rules.md` | The fifteen rules every game meets: a real game, faithful rules, activity first, a hook, art that reads, originality, browser delivery, acceptance. |
| How to work | `references/working-rules.md` | Live state over documents, stop on a wrong premise, never fake, partial is fine, track what ships, look before done, report what is true. |

### Design

| Task | Read | What it covers |
| --- | --- | --- |
| Core design method | `references/game-design.md` | Choose an original core action, compare design alternatives, test tradeoffs and decide what to cut after play. |
| Choose a genre | `references/game-design-genres.md` | Genre cards: the loop, the decisions, the failure modes and the content shape, from action RPG to turn strategy. |
| Study a genre in depth | `references/game-design-teardowns.md` | Worked teardowns of the same genres: what the reference game does, what to borrow as a mechanism, what to change. |
| Interaction and feel | `references/interactions.md` | Visual hierarchy, input, camera, sound and motion for a playable scene, including touch and accessible feedback. |
| Economy and balance | `references/economy-balance.md` | Currencies, crafting costs, rewards, upgrade loops and recovery when a resource runs out. |
| Levels, pacing, difficulty | `references/level-design.md` | Spatial layouts, encounters, progression, puzzle dependencies, pacing, checkpoints and retry difficulty. |
| NPCs and opponents | `references/npc-behavior.md` | NPC perception, patrols, rivals, believable reactions, planning, state transitions and deadlock recovery. |
| Seeded content | `references/procedural-content.md` | Solvable maps, puzzle cases and varied encounters, seed validation and diagnosis of impossible routes. |
| Simulation mechanics | `references/simulation.md` | Cloth, fluid advection, articulated locomotion, suspension and structural failure. Not for engineering or safety predictions. |
| Turns and seats | `references/multi-seat.md` | Local shared-screen, pass-and-play and host-driven seats: turn order, simultaneous commitments, seat privacy, fair resolution, replay. Not for online transport. |
| Networked play | `references/online.md` | Network multiplayer with authoritative rooms and remote seat clients. Not for local pass-and-play. |
| Saves and progression | `references/save-progression.md` | Saves, retries, persistence, migration, progression unlocks and duplicate rewards. |
| Story and dialogue | `references/narrative.md` | Interactive scenes, dialogue, branching consequences, character voice, environmental storytelling and endings. |
| The domain's real rules | `references/domain.md` | Source the rules that drive the game, map them to player decisions and consequences, and test the simulation against them. |
| Enhance a game the player owns | `references/mod.md` | Always-on enhancements for Minecraft, Civilization VI, Cities Skylines, GTA V, Stardew Valley or Terraria. Not for browser games. |

### Art, audio and interface

| Task | Read | What it covers |
| --- | --- | --- |
| The look and the art bible | `references/art-direction.md` | Coherent visual language, silhouettes, material, light, composition and art review for playable scenes. |
| Draw the art in code | `references/art-direction-code-art.md` | Making code-drawn web game art look finished: techniques, recipes and what separates it from programmer art. |
| Generated art route | `references/generated-art.md` | Find the look, key art first, then sprite sheets, and how to put them in the game. |
| Templates and packs | `references/materials.md` | Preview and adopt mechanic templates and asset packs, bind the owner's content, verify the chosen look. |
| Assets and licences | `references/assets.md` | Editable code, models and audio: ownership, imports, rendering cost and offline portability. |
| Animation and VFX | `references/animation.md` | Readable actions, character weight, locomotion, anticipation, impacts, recovery and bounded particle effects. |
| Repair art that does not read | `references/art-polish.md` | Compare live gameplay to the chosen target and reference board, and repair the worst defects at their source. Use after art direction. |
| Judge the art | `references/art-review.md` | An independent judge for a build against the reference board and the brief, writing the art review for the reviewed round. Not for creating art. |
| Camera and game feel | `references/camera-feel.md` | Framing fast movement, tracking, aiming, perspective, occlusion, shake and camera recovery in 2D or 3D. |
| Audio | `references/audio.md` | Game sound, musical transitions, Web Audio unlock, mixing, spatial cues and mute behaviour. |
| Onboarding and HUD | `references/ux-flow.md` | Onboarding, HUD hierarchy, navigation and retry flow. |
| Input and controls | `references/input-controls.md` | Pointer, key, controller, touch and drag input, buffered actions, hit testing and focus loss. |
| Accessibility | `references/accessibility.md` | Keyboard and touch reach, canvas alternatives, colour vision, captions, reduced motion and adjustable challenge. |
| Localization | `references/localization.md` | Game text, captions and HUD labels, terminology, mixed scripts and right-to-left text. |

### Engineering

| Task | Read | What it covers |
| --- | --- | --- |
| Build the game | `references/build.md` | Implement the game as static web files with deterministic rules, world input and playable layouts for the declared locales. Not for choosing the concept. |
| Three.js and WebGL 3D | `references/threejs.md` | An offline Three.js or WebGL game with playable scale, readable depth, local modules, lighting, procedural scenery and reliable camera movement. |
| Physics tuning | `references/physics-tuning.md` | Jump arcs, braking, slopes, contact response, collision tunnelling and consistency across frame rates. |
| Performance | `references/performance.md` | Startup latency, frame spikes, memory churn, excessive draw calls, slow restarts and missing WebGL geometry. |
| Godot web export | `references/engine-godot.md` | An original GDScript project for the godot route and its Web export. Not for native binaries or C# projects. |
| Unity web export | `references/engine-unity.md` | An original project for the unity route and a browser-playable WebGL package. Not for native builds. |
| Blender geometry | `references/blender.md` | An editable Blender prop, GLB export, and scale, material or pivot problems in an offline browser game. |
| Native project tools | `references/project.md` | Character art, interactive physics, cinematics, spatial mixes, mobile controls, shaders and asset packs; inspect and edit Unreal 5, Unity 6 and Godot 4 projects. |
| Workshop tools | `references/workshop.md` | Production recipes, NPC runtime, local player services, LiveOps analysis, asset exchange and incremental builds. Not for model training or hosting. |
| Host play and parts | `references/game-tools.md` | Develop, debug and playtest with real input, reuse components, interpret player feedback and retest edits. Not for generic coding tasks. |
| Agent environment | `references/environment.md` | Shared browser and headless rules, tasks, difficulty, seat views, verifiers and reproducible policy comparisons. |

### Review, production and release

| Task | Read | What it covers |
| --- | --- | --- |
| Verify without the CLI | `references/verify.md` | Run `scripts/verify.mjs`: serve the folder, open it in Chromium, play the script, check the win state, read the report, and what it still cannot prove. |
| QA the build | `references/qa.md` | The long-session browser diagnostic: resource leaks, missed input, late frame drops, save and restore, language switching, content repetition. |
| Run a playtest | `references/playtest-research.md` | Interpret playtests, independent player reports, missed interactions and replay differences. |
| Review by playing | `references/playtest-review.md` | The three moments, the four grades and the release floor, and how to turn a player comment into a retest. |
| Blind playtest | `references/blind-playtest.md` | Play a blind pack as a first-time player who has never seen the design or code, and report what happened. Not for reviewing requirements or building. |
| Release decision | `references/review.md` | An independent judge against the frozen requirement contract and knowledge map, in a session separate from the builder. Never by the builder. |
| Release | `references/release.md` | A local bilingual store page and showcase kit from real browser play: store copy, key art, covers, GIF, capsules, trailer, handoff. |
| Production | `references/production.md` | Turn the chosen activity into a playable slice and grow it through content milestones: the data contract, document templates and per-genre production recipes. |

Source: [HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything), MIT. See `LICENSE`.
