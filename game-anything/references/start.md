# Start

Start from [what the player came to do](game-design.md). Which uncertain moment could make the rest of the design unnecessary? Make it possible to try that moment with real input and readable feedback. A small scene can answer whether aiming feels expressive. A menu describing the aiming system cannot.

For a game about conducting, a missed beat might change the next entrance or simply sound wrong. Try a late cue and listen for a reason to adjust. If the pleasure comes from shaping a phrase, scoring every tap might get in the way. Choose what fits this brief.

Ask which detail could change the cost of a mistake. Braking before a blind corner depends on [sight lines](camera-feel.md) as well as [traction](physics-tuning.md). A promise that matters later depends on [what the character remembers](npc-behavior.md).

When a decision fails in play, match the observed problem to [sound and mute](audio.md), [interactive simulation](simulation.md), [3D staging](threejs.md), [Blender geometry](blender.md) or [first-play research](playtest-research.md). Search for optional parts only when a concrete problem calls for them.

## Start a Game-Anything Game

Run `ga start <dir> "<request>" --mode native` or `--mode guided`, the mode the owner chose in
SKILL.md step 1, with the exact active model via `--model` when known. Never pass `--mode auto` unless
the owner asked for model-based routing. For an existing project run `ga next <dir>`; an explicit mode
the owner names wins over any stored one. For Native use Native creation and its optional craft guides.
For a new Guided creation (flow version 9), follow Guided creation
and choose [craft guidance](game-design.md), the [interaction skill](interactions.md) or game tools as needed. Use your own host to search. Start with the playable decision. A UI game
can use the browser play route directly. Use the agent and policy interfaces
when requested or when preserving an existing game contract.
For older staged Guided projects continue with [the Game-Anything workflow](stages.md#what-i-need-now).

Once the main action works in `game/index.html`, check the host's `play_game` feedback. An authorized first player may already be playing. Use MCP `player_report` to review the opening and first action by attempt. If needed, invite the first player with `fresh_player` through the host. Without these tools, label your own attempt as author play.

Follow [first-play research](playtest-research.md). Find a concrete mismatch, change the game itself and call `replay_guest` on the relevant input. When a second invitation is authorized, call `fresh_player` on the edit and compare reports. Keep the original player, author replay and new player separate. Leave missing checks pending.

For a change after delivery use `ga start <existing-dir> "<change>"`.

## The first loop, and the delivery

Aim for a playable first loop in 3-5 minutes. Run `ga serve --json` in a live session and share the
unverified URL as soon as the loop is playable, then keep building the remaining requested content.
Restart the frozen preview after edits. Skip screenshots and verification for local play unless the
owner asks for them; `ga next <dir> --all` is the formal delivery and keeps its checks. Respect
explicit checkpoints and older project workflows. Resolve paths from `npx --no-install ga where`.

## Command routes for host tools and engines

These routes need the local `ga` CLI and the host's play tools. They are here for completeness; the design guidance above does not depend on them.

For a requested WebGL2 effect,
use the effects builder. Match the brief to creation.choices under effects
or pass its exact folio ID. For existing Web games preview and apply the
managed binding yourself when the entry is safe. Check the actual overlay,
game input and frame cost. Keep the MIT notice and avoid double mounting.

For recipes, NPCs, backend saves, LiveOps or collaboration, check the
shared creation workflow.
Use the current creationKit or run `ga project compose --dir PROJECT --brief "<request>" --out FRESH --json`
for an existing game. Inspect defaults and replace sample settings. When the
project is trusted and NPCs are requested, exercise the controller with
`--trusted-package` on a fresh compose or the next creation turn. Check both
replay and gameplay outcome. Only use `--informed` for a separately reviewed
advisor. Keep simulation data separate from live accounts and events.

For new or existing Godot 4, Unity or Unreal projects, once gameplay code
exists, preview `ga project bind <engine-root> --brief "<requested changes>" --preview --json`.
Inspect candidates against the active scene and owner, then select --source
yourself and preview again with any --input tuning JSON. Apply the same
arguments without --preview and with --expect <revision> from that preview.
Check unmatched tools. Exercise the ordinary entry and report engine evidence
separately from source edits. Never wire the adapter from a test. Undo before
switching scripts.

For Web gameplay changes, read creationKit.callbacks on start and next.
When ready, run `ga project bind <dir> --json` yourself. New adoptions link
automatically. For another public game object use --api with its global name.
For private Web engines, preview `ga project bind <dir> --preview --json`.
Read callbacks.engine.sites and the referenced source lines for the world,
renderer, camera and actor. Apply the derived modules, then play the normal
entry and verify document.documentElement.gaEngine alongside visible results.
Detach before editing original scripts and rebind after changes.
If missing or pending, inspect the actual input, state and render functions
and implement the smallest adapter in the game itself. Never rely on a test
script to connect it. Preserve conflicts. Play the served entry with real
input, verify the state, visible feedback and reset. Check for double steps.
Use `ga project bind <dir> --undo` to detach a managed link.

Read `creationKit` from the current creation result. Use
`ga project capabilities --all --brief "<request>" --json` for available
tools and specialist routes. Follow the integration guide.
Replace defaults with project content, connect the relevant runtime exports
and test the player's action. Preserve edited outputs. Do not count staged
files as gameplay or launch an engine just to discover tools.
