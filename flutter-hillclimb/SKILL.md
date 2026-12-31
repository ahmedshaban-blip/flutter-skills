---
name: flutter-hillclimb
description: Improve one Flutter screen in reversible rounds, using screenshots judged by a separate chat session and tallied by a small local script. Use when the user wants to improve or polish a Flutter screen's design with screenshot-based reviews, compare before/after captures, or run a design hillclimb on a mobile app. Do not use for ordinary code refactors or backend work.
---

# Flutter UI hillclimb
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

A small loop, no council, no delegation, no extra model accounts:

1. You capture the screen (automatically scrolling full scrollable pages with exact 0px overlap — Pillow is what makes that exact, see Requirements — plus any configured BottomSheets, Dialogs, or inline interactive states) from the emulator or a real phone.
2. A **separate chat session** — the user's other model window — sees only the images plus a brief: it scores the screen once at the baseline and, in each later round, makes one blind before/after comparison.
3. The local script `scripts/hillclimb.py` tallies the reply, compares before/after blindly, gates on named regressions, and prints keep or revert.
4. You keep the change or revert the commits. Never patch a losing change forward.

You do the building. You never produce a score.

## Requirements

- **Python 3.9+**, standard library only (the script compiles and runs on 3.9, 3.10, 3.11 and 3.12).
- **`adb` on PATH** to capture from Android. Not needed when the images come from golden/widget tests.
- **Pillow for exact scroll capture.** It is what produces the seamless 0px-overlap pages and the stitched preview. Without it the climb still runs, but scroll capture is **approximate**: pages are sliced at fixed offsets, so they may overlap or leave a gap, and the script prints `APPROXIMATE_SCROLL` at capture time. Install with `python3 -m pip install Pillow`. Pillow also powers the upload downscale (`hc size`), the diff heatmap, the light/dark duplicate check and the motion filmstrip/GIF/APNG; without it those degrade instead of failing. `--motion video` needs no Pillow and no ffmpeg — `adb screenrecord` writes the mp4 on the device.

## Setup (ask once, then work)

Ask for these together and wait for the answers before capturing or editing.

### Send the gate exactly as written

The block below is the gate. Paste it as it is: every option on its own line, every option
carrying its number, nothing merged, nothing reworded, nothing reordered. Fill nothing in
and paraphrase nothing; a `Need from you:` line appears only where the thing is the user's
to supply.

```text
Setup — answer these together, and nothing is captured or edited until they are answered

1. The screen and the route that opens it.
   Need from you: the screen and its route.
2. Exclusions.
   Need from you: what must not change.
3. The complaint in your own words.
   Need from you: the complaint, in your words.
4. Languages and target sizes.
   Need from you: the languages and the target sizes.
5. Which states matter (empty, loading, error, long text, RTL if the app ships Arabic, plus any BottomSheets, Dialogs, or expandable widgets inside the screen).
   Need from you: which of those states matter.
6. Reviewer Mode — choose one of three:
   6.1 `manual` (default) — user pastes into a fresh external chat window (strongest independence).
       Need from you: paste each brief into a fresh external chat and send the reply back.
   6.2 `api` — automated vision API call. The provider is inferred from whichever key is in the environment (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`); `--api gemini|openai|openrouter` names one explicitly. With no key and no `--api`, the run stops with an actionable message instead of waiting for a manual paste.
       Need from you: only when no key is set in the environment.
   6.3 `subagent` — orchestrator spawns a **fresh, isolated read-only subagent per pass** (no code, no diff, no git, no round number, images + prompt file only) and lets the user choose a distinct `--subagent-model` (e.g. `pro` vs `flash` to separate judge and builder tiers).
       Need from you: the subagent model, if you want one other than the default.
7. Reload Method (how code edits are recompiled & reloaded between rounds) — choose one:
   7.1 `flutter-run` (recommended on Windows, 100% automatic) — user stops external IDE Run & Debug; orchestrator runs `flutter run -d <device>` as a background daemon and sends `r` (Hot Reload) / `R` (Hot Restart) to its stdin after every edit (full host recompile in <1s, zero manual clicks).
       Need from you: stop the external IDE Run & Debug.
   7.2 `dds` (works with VS Code / Antigravity Run & Debug) — user pastes the session's VM Service URI from Debug Console (`--vm-service-uri <URI>`); `hc reload` calls Flutter Tooling's `s0.reloadSources` / `hotReload` on DDS to trigger real host-side recompilation without stopping Run & Debug. **Self-healing (0 tokens):** whenever `hc reload` fails, it automatically runs `dart analyze --no-fatal-infos` only on `git diff` modified `.dart` files and prints `ANALYZER_PROBLEMS` — fix those exact errors and retry `hc reload` once automatically before asking the user for a new URI or manual reload.
       Need from you: the session's VM Service URI from the Debug Console.
   7.3 `manual` (default) — user presses Hot Reload (`r` / ⚡) in their IDE/terminal after each edit.
       Need from you: press Hot Reload after each edit.
8. Return-to-Screen Mode (optional, 0 tokens between rounds) — choose one:
   8.1 `manual` (default) — user returns to the screen manually.
       Need from you: return to the screen after each reload.
   8.2 `hook` — invokes generic Dart VM Service extensions `ext.hillclimb.navigate` (after Hot Restart) / `ext.hillclimb.resetView` (after Hot Reload) in <50ms at 0 tokens.
       Need from you: one Hot Restart (or full run) if the app was already running when the extensions were added.
   8.3 `nav-steps` — zero-code deterministic `adb` tap/back/scroll macro stored in `config.json` via `hc nav add` (works on **any** Flutter app without editing Dart code).
   8.4 `auto` — tries `hook` first if registered, falls back to `nav-steps` if configured, otherwise pauses for the user.
9. Motion recording (optional, off by default) — choose one:
   9.1 `off` (default) — still screenshots only.
   9.2 `video` — records the screen with `adb screenrecord` (a 5s mp4) beside the stills.
   9.3 `filmstrip` — 8 live frames side by side in one image.
   9.4 `gif` — 8 live frames as an animated GIF.
   9.5 `apng` — 8 live frames as an animated PNG.
   Need from you: which motion record you want, or confirmation of `off`.
10. **Criteria**: propose 3–5 for this screen, each with a one-line meaning of success. Get agreement. Frozen for the whole climb.
   Need from you: agreement on the criteria.
11. **Budget**: 4 rounds by default.
```

### Rules for the gate

- Never merge two options into one line, never reword an option, never change the order,
  never drop the numbering, and never add an option that is not in the template.
- Keep the option names exactly as written: `manual`, `api`, `subagent`, `flutter-run`,
  `dds`, `hook`, `nav-steps`, `auto`, `off`, `video`, `filmstrip`, `gif`, `apng`.
- A `Need from you:` line appears only where the answer is the user's. Anything the agent
  does itself (capturing, linting, wiring hooks, running `hc`, writing the run directory) is
  never put on the user.
- If the user answers some items and not others, ask again only for the missing ones, under
  their original numbers.

### Self-check before sending

All five must hold. If one fails, do not patch the text by hand: paste the template again.

1. Every option sits on its own line.
2. Every option carries its number from the template.
3. No two options share a line.
4. No `Need from you:` line asks for something the agent does itself.
5. The option names match the template exactly.

Then:

```sh
run=".hillclimb/<screen>"
python3 <skill-dir>/scripts/hillclimb.py plan "$run" --screen "<screen>" --criteria "clarity,layout,spacing" --rounds 4 \
  --reviewer-mode subagent --subagent-model pro --reload-method flutter-run --return-mode auto --route "/target-route" --base-tab "0"
# Or with VS Code Run & Debug (DDS):
# ... --reload-method dds --vm-service-uri "http://127.0.0.1:54321/abc=/"
```

If the screen contains interactive elements (a button opening a `BottomSheet`, `Dialog`, `Dropdown`, `Tab`, or inline card) or a **multi-step form** (inputs + `Continue`/`Next`), discover and register them at 0 tokens before the baseline capture:

```sh
hc discover                                        # lists clickable Flutter Semantics nodes, [input] fields + scrollable bounds
hc state add "filter-sheet" --pick 2 --reset back  # registers state #2; captures light/dark and presses BACK
hc state add "details-card" --tap "Details" --reset tap_again
hc state add "footer-sheet" --tap "Terms" --scroll-before 1 --reset back   # for triggers below the fold
hc state add "step-2" --pick 4 --fill "#2=Ahmed Test" --fill "#3=a@b.com" --hide-keyboard --reset back  # multi-step form
hc state add "delete-cv-dialog" --pre-tap "More Options" --tap "Delete CV" --reset back:2  # nested dialog/sheet/drawer/menu/tab
hc state add "save-sheet" --tap "Save|حفظ" --reset back                                     # multi-locale aliases (LTR + RTL)
```

**Interactive state safety & reliability (enforced at 0 tokens):** `--pre-tap` works for **any** nested UI (sheets, dialogs, drawers, popup menus, tabs, sub-screens) and accepts `rel:X,Y`, `X,Y`, `#N`, or multi-locale `|` aliases (`"Save|حفظ"`). Relative coordinates mirror automatically across LTR/RTL locales, frames wait until visually settled (preventing blank async PDF/animation captures), unchanged taps retry once and skip fake captures, `back:N` stops early as soon as the base screen returns, and a failed reset aborts remaining states so wrong screens are never tapped. For buttons whose label matches a destructive keyword (`Delete`, `Logout`, `Sign Out`, `حذف`, `خروج`), `hc state add` **blocks** `--reset none` / `--reset tap_again` and requires a safe dismiss (`--reset back`, `--reset back:2`, or `--reset "tap:Cancel"`). Always confirm the button opens a confirmation dialog/sheet first — never automate a direct delete/logout action.

**Transient / auto-navigating screens (any screen that navigates away on a timer, countdown, or animation completion — e.g. splash, intro, OTP redirect, or success screen):** `hc preflight` flags timed navigation with `[transient-screen]`, and `hc shots --src <lib>` catches it at runtime too. The timer and the navigation usually live in different files (a Cubit arms the timer, the widget navigates on the emitted state), so detection indexes every `.dart` file in the scan, collects the timer sites (`Future.delayed`, `await Future.delayed`, `Timer`, `Timer.periodic`, `addPostFrameCallback`, `.then(`, `AnimationStatus.completed`) and the navigation sites (`pushReplacement`, `pushAndRemoveUntil`, `pushNamedAndRemoveUntil`, `goNamed`, `context.go`, `shouldNavigate`), and connects them through one call hop (a method called in one file and defined in the other, either direction) or a symbol both files share inside one feature folder. Each finding names the timer's `file:line`, the navigation's `file:line`, and the link between them — so a timer in a Cubit and a `context.go` in the widget are reported as one screen, not two unrelated warnings. A spinner turning into content is not transient: nothing navigates. Hold the screen frozen using whichever path fits the active session:
1. **Active normal session (default — zero restart from IDE, works without `--dart-define`):**
   - Temporarily guard the timed navigation callback inside the target screen (with `package:flutter/foundation.dart`):
     ```dart
     if (kDebugMode) return; // hillclimb: temporary hold — remove after climb
     ```
   - Push the change with **`hc reload` first** (`reloadSources`, compiles the new guard into the running session), **then** run **`hc reload --restart`** (`hotRestart`) so the screen restarts into the held state. (Always run both in that order — calling `hotRestart` alone can restart the previously compiled kernel without the guard. If the target screen is not the app's `initialRoute`, navigate back to it via `hook` or `nav-steps` after restart.)
   - Always inspect the captured baseline image before sending it to the reviewer to confirm the held screen (and not the destination route) is actually shown.
   - **Mandatory cleanup:** Immediately after the final round (or if the climb stops early), remove the temporary `if (kDebugMode) return;` line and any unused `foundation.dart` import (`hc hold <run_dir> --revert` removes the ones this run inserted), then run `hc reload` once so timed navigation works normally again.
2. **Fresh `flutter-run` launch (optional zero-revert path):** guard the navigation with a compile-time define that compiles out in release builds:
   ```dart
   if (const bool.fromEnvironment('HILLCLIMB_HOLD')) return;
   ```
   Then launch with `flutter run --dart-define=HILLCLIMB_HOLD=true` during the climb so the screen stays frozen with zero code reverts needed afterward.
3. **Runtime confirmation (automatic, 0 tokens):** after the baseline capture `hc shots` takes a second frame about 1.5s later, compares it with the same status-bar masking the script already uses, and dumps the hierarchy once. A frame that moved but kept the same widget tree, or kept half its labels, is a change inside the screen (a spinner turning into content) and is left alone; a frame whose labels are gone, or whose tree changed after an unlabelled first frame, is a different screen. When that happens the capture holds the screen itself instead of photographing the destination — no human step in between, `--src lib` (or the screen's own folder) tells it where to look:
   - **Find the callback.** It ranks the timed callbacks it can connect to the navigation: same file as the navigation first, then the same class, then a one-hop link. It tries up to three, nearest first.
   - **Hold, restart, come back, re-capture.** For each candidate it inserts `if (kDebugMode) return;`, records it in `<run>/transient_hold.json`, runs `hc reload` then `hc reload --restart`, returns to the screen through `ext.hillclimb.navigate` (or the registered `hc nav` steps), waits for the frame to settle and re-captures the baseline.
   - **Prove it holds.** After the restart it takes the same second frame again. If the screen still navigates, that candidate is reverted and the next one is tried; the run says which candidate won and why.
   - **No safe line to guard** (the navigation sits in an arrow body, a `=>` chain or a continuation): it pauses the Dart isolate through the VM Service for each shot — pause, screencap, resume — so the app stays running while the screen is reached. Scrolling and interactive states keep working: swipe, settle, pause, shot, resume, repeat. Nothing in the source changes. The one condition is timing: the state has to be reached before the timer fires, which is why a short timer is handled differently (next bullet).
   - **A timer shorter than about two seconds** is never paused around: the pause has to be issued, confirmed and screencapped inside that window, so it would lose the race. The run says so plainly and stops rather than half-doing it. Three answers that do work for a splash or a fast redirect: guard the callback by hand (`if (kDebugMode) return;`), launch with `flutter run --vmservice-out-file=<run>/vm_service_uri.txt --dart-define=HILLCLIMB_HOLD=true` so the `HILLCLIMB_HOLD` guard compiles in, or capture it from a golden test pumped to the exact millisecond. A native splash is drawn before Flutter starts, so a plain screencap lands it with no hold at all.
   - **No navigate hook and no nav steps:** it wires `ext.hillclimb.navigate` additively, matched to what the project navigates with: a `GoRouter` instance gets `router.go(route)` (no navigator key needed), an app whose `RouterDelegate` drives navigation gets `routeInformationUpdated`, which the Router hands to `setNewRoutePath`, and only a plain navigator app gets a `navigatorKey` attached — and an app that already sets its own key is left untouched. One helper file, one registration call next to `runApp`, then one restart.
   - **It stops only when it cannot know:** no timer/navigation pair under `--src`, no VM Service to reload through, a timer too short to pause around, or every candidate and the pause path failing. Then it prints the timer's and the navigation's `file:line` and what it tried, and changes nothing.
   - **The reload route is always available.** The VM Service URI comes from `--vm-service-uri` if given, else from `<run>/vm_service_uri.txt` — the file `flutter run --vmservice-out-file=<run>/vm_service_uri.txt` writes, which the skill prints whenever the reload method is manual — and only then from logcat. Whichever one works is saved back to that file for the next round.

   `--no-hold-check` turns the second frame off; `--allow-transient` keeps the capture anyway; `--no-auto-hold` goes back to the step-by-step stop (guard, then `hc reload`, then `hc reload --restart` by hand).
4. **Cleanup is automatic, and still a command:** a capture run reverts every guard and hook edit it made when it ends, including when it stops early, so the project is left exactly as it was found (`transient_hold.json` keeps the record, marked reverted). Run `hc reload` once afterwards so timed navigation works normally again — the next round detects and holds it again. `hc hold <run_dir>` lists anything still pending from a run that was killed outright, and `hc hold <run_dir> --revert` removes it; `hc status` reminds you while any hold is still in the source.

**In-app theme, locale & generic return-to-screen hooks (0 tokens, works on any Flutter app):** `hc start` / `hc nav run` / `hc reload` automatically look for debug-only Dart VM Service extensions:
- `ext.hillclimb.setTheme` (`mode`: `light` | `dark` | `system`) — switches themes inside the running app on any screen (even Login or Splash).
- `ext.hillclimb.setLocale` (`code`: e.g. `en` | `ar`) — activated when `--locales en,ar` is passed to `plan`/`start`/`shots`, capturing LTR + RTL automatically in the same run (silently falls back to the current locale if not registered).
- `ext.hillclimb.navigate` (`route`, optional `tab`) — generic callback wired by the host app to jump straight to `--route` after a **Hot Restart** (0 tokens; for screens needing domain data, the app's callback or zero-code `hc nav add` steps supply it).
- `ext.hillclimb.resetView` (`route`, optional `tab`) — generic callback wired by the host app to pop open modals/dialogs, switch back to `--base-tab`, and scroll to top after a **Hot Reload** (0 tokens; Hot Reload preserves all in-memory app data automatically).

When the user chooses `--return-mode hook` (or `auto`) and `ext.hillclimb.navigate` / `ext.hillclimb.resetView` are not yet registered in the project, **automatically create and wire them right after `plan`**, and also do the same when `hc preflight` flags `[missing-theme-hook]` or `hc start` warns that `dark` matched `light`, following these strict non-destructive rules:
1. **Never overwrite or remove** any existing `kDebugMode` blocks, `registerExtension(...)` calls, or debug setup in the project — always append additively.
2. Create a dedicated standalone helper file (e.g. `lib/app/hillclimb_debug_extensions.dart`) guarded by `if (!kDebugMode) return;` and a `bool _registered = false;` idempotency guard (so Hot Reload never throws an already-registered error).
3. Wire all needed callbacks via a single additive call next to `MaterialApp`:
   - `ext.hillclimb.navigate` & `ext.hillclimb.resetView` (when `--return-mode hook|auto`) wired to the app's existing `NavigatorKey` / router (`go_router`, `onGenerateRoute`, etc.) and bottom-nav tab controller if present.
   - `ext.hillclimb.setTheme` (when `dark` is tested) and `ext.hillclimb.setLocale` (when multiple locales are tested) wired to the repo's existing state manager (`Cubit`/`Bloc`, `Riverpod`, `Provider`/`ChangeNotifier`, `ValueNotifier`, or `GetX`).
4. Note in one line which file was created and remind the user to do one Hot Restart (or full run) once if the app was already running so the new `kDebugMode` extensions register.
```dart
bool _registered = false;
void registerHillclimbDebugExtensions({
  void Function(String mode)? onThemeMode,
  void Function(String code)? onLocale,
  void Function(String route, String? tab)? onNavigate,
  void Function(String route, String? tab)? onResetView,
}) {
  if (!kDebugMode || _registered) return;
  _registered = true;
  if (onThemeMode != null) {
    developer.registerExtension('ext.hillclimb.setTheme', (_, p) async {
      onThemeMode(p['mode'] ?? 'light');
      return developer.ServiceExtensionResponse.result('{"ok":true}');
    });
  }
  if (onLocale != null) {
    developer.registerExtension('ext.hillclimb.setLocale', (_, p) async {
      onLocale(p['code'] ?? 'en');
      return developer.ServiceExtensionResponse.result('{"ok":true}');
    });
  }
  if (onNavigate != null) {
    developer.registerExtension('ext.hillclimb.navigate', (_, p) async {
      onNavigate(p['route'] ?? '/', p['tab']);
      return developer.ServiceExtensionResponse.result('{"ok":true}');
    });
  }
  if (onResetView != null) {
    developer.registerExtension('ext.hillclimb.resetView', (_, p) async {
      onResetView(p['route'] ?? '/', p['tab']);
      return developer.ServiceExtensionResponse.result('{"ok":true}');
    });
  }
}
```
If the extension is not registered in the project, `hc start` silently falls back to Android `cmd uimode night yes/no`. If the app also ignores system `uimode` and `dark` is >98.5% identical to `light` (ignoring OS status/nav bars and edge handles), the duplicate `dark` capture is dropped automatically so reviewer vision tokens are not wasted (pass `--keep-duplicate-dark` to retain).

**Interactive state safety:** Before registering a button whose label suggests a mutating or destructive action (e.g. `Delete`, `Logout`, `Submit`), confirm with the user whether it opens a safe confirmation dialog first. If it does, register it with `--reset back` or `--reset "tap:Cancel"` — never automate tapping the destructive confirm action.

Add `.hillclimb/` to `.gitignore`.

Before the first capture, send the reviewer **one** image and ask what it shows. If it cannot describe it, review is impossible: stop and offer the unscored route ([references/unscored.md](references/unscored.md)).

## The loop is three commands, and only one of them needs the user

Run the script; do not hand-build folders or copy files around. `start` plans (first time only), captures
(with `--scroll auto` by default: automatically detects vertical `scrollable="true"` Flutter containers, locks
their exact `bounds`, and slices seamless 0px-overlap pages up to 5 extra viewports — exact overlap needs
Pillow, without it the slices are approximate and the script says `APPROXIMATE_SCROLL`), writes the prompt, and
prints the single command that comes next.

Preferred: the `hc` wrapper in the skill folder, which knows the python path and the run dir (`hc` on macOS/Linux, `hc.cmd` on Windows).

```sh
hc preflight lib/features/<screen>/        # 0-token static Flutter UI check before capturing (repo-wide: links a timer in a Cubit to a navigation in a widget)
hc hold <run_dir> [--revert]                # list / remove the transient-screen guards a run inserted
hc lint [--path lib] [--strict]            # 0-token design lint; reports before the judge sees anything
hc discover [--emu|--device] [--limit 25]  # 0-token Accessibility XML discovery of interactive widgets
hc state list | add | remove | clear       # register BottomSheet / Dialog / inline UI states
hc nav list | add | remove | clear | run   # 0-token return-to-screen steps (hook or zero-code adb replay)
hc reload [--restart] [--reload-method flutter-run|dds|manual] [--vm-service-uri <URI>] [--emu|--device]  # recompile + Hot Reload + return to screen/tab
hc start --screen "<screen>" --criteria "a,b,c" --themes light,dark   # first time only (auto-scrolls long screens)
hc start --scroll 0                        # disable auto-scroll (capture top viewport only)
hc start --src lib                         # let a self-navigating screen be held instead of captured wrong
hc start --no-auto-hold                    # ...or stop at the first self-navigation and do the steps by hand
hc start --scroll N [--stitch]             # force up to N exact 0px-overlap pages (+ optional stitched preview)
hc start --resume --scroll [N]             # continue scrolling from last saved position
hc start --strict-delta | --all-states     # override default delta filter (changed states + base screen context)
hc start --api gemini                      # optional automated vision API (user-chosen; uses GEMINI_API_KEY)
hc start --reviewer-mode api               # same, but the provider is inferred from the key that is set
hc start --motion gif                      # also record motion: off | video | filmstrip | gif | apng (8 live frames, Pillow only)
hc storage save|apply                      # snapshot the app's SharedPreferences, or write one back before a capture
hc start --storage-state session.json      # start the app in a saved state (a screen behind onboarding or a login)
hc start --golden-from test/goldens        # stage golden/widget-test images into shots/<label>/<theme>/ and judge them
hc start --golden                          # judge images you already staged in shots/<label>/<theme>/
hc start --label final                     # optional final score, reusing the last kept captures
hc finish 0 <reply-file>                   # the baseline score (the only per-round score)
hc finish <round> --compare <reply-file>   # the blind A/B verdict -> keep or revert
hc finish <round> --skeptic <reply-file>   # contested round: one skeptic follow-up, then keep or revert
hc settle "<decision>"                     # record a settled design decision so reviewer stops flagging it
hc next | hc status | hc logs
hc html [round] [--summary] [--embed] [--open]  # Slider + Hold + 2-Color Diff report (auto-summarizes 0 vs final at end)
hc probe [--label 0]                        # settle the frame loop before capturing (debug extension)
hc probe --install --src lib                # write the debug-only probe file and wire it next to runApp(
```

Use `hc logs` before reporting a round: it lists each round's state, the blind pick, the named regressions, and
every finding that is still open. Use `hc html` at the end of a climb to generate `review-summary.html` comparing
the baseline (`round 0`) against the final kept build with the full progression timeline and multi-state gallery;
pass `hc html <round>` to inspect a single round. `--embed` makes one shareable file, `--open` opens it.

**A debug-only probe, for when a screenshot looks stale.** `hc probe` waits for the app's frame loop over the VM
Service before anything is captured:

- **`ext.hillclimb.framesSettled`** waits for the frame loop to go quiet: it pumps frames until no frame is scheduled,
  no transient callback (animation, ticker) is pending and the frame timestamp stops moving, for 500ms
  (`--quiet-ms`) or until the ceiling (`--timeout-ms`, 20s). It prints `frames : settled in 0.4s (3 frame(s))`, and
  `frames : still busy after 20.0s` with a non-zero exit when the app never settles.

The extension is registered in `kDebugMode` only, from `lib/app/hillclimb_debug_probe.dart`, wired additively next
to `runApp(` — the navigate hook file is left untouched. It needs only the VM Service URI, so it works the same
with every reload method: `flutter-run`, `dds` and `manual`. `hc start --probe` runs it before the capture, and
when the extension is not registered the capture runs exactly as before, silently.

Without the wrapper:

```sh
H="python3 <skill-dir>/scripts/hillclimb.py"; run=".hillclimb/<screen>"

# first time only: pass the screen and the agreed criteria, they are remembered after this
$H start "$run" --screen "<screen>" --criteria "clarity,layout,spacing"

# after each design change: capture + prompt again
$H start "$run"
```

Every `start` ends with **one** thing for the user: open a new chat with the listed images, paste the prompt
file, save the reply, then run the single `finish` line it printed. The script advances itself: `start` writes
the round's one brief (a score at the baseline, a blind comparison otherwise), and `finish --compare` prints
keep or revert.

```sh
$H finish "$run" 0 reply-0.txt        # baseline score -> prints the next command
$H finish "$run" 1 --compare reply-1c.txt   # -> PASS (keep) or FAIL (revert)
$H next "$run"                        # stuck? prints the one command that comes next
$H status "$run"                      # where the climb stands
```

Do not ask the user to choose criteria keys per round, edit JSON, or assemble paths. The only questions
they answer are the ones at setup, and the only manual step per pass is carrying the reply back.

Optional automation:
- `--api gemini|openai|openrouter` dispatches the brief to a vision API (keys from `GEMINI_API_KEY` / `OPENAI_API_KEY` / `OPENROUTER_API_KEY`) and saves the reply itself. `--reviewer-mode api` does the same without naming a provider: it uses whichever key is set, and stops with a clear message when none is. The judge must not share the builder's model family: set `HILLCLIMB_ORCHESTRATOR` (e.g. `gemini`, `codex`, `claude-code`) and the script refuses a judge from the same family.
- `--reviewer-mode subagent --subagent-model <model>` (e.g. `pro` vs `flash`) prints a machine-friendly `SUBAGENT REVIEWER DISPATCH` block instead of pausing for clipboard paste. When active, the orchestrator MUST launch a **fresh, isolated read-only subagent per pass** (`invoke_subagent` with `TypeName: "research"` and `Model: <subagent_model>`), giving it **ONLY** the prompt text from `prompt_file` and the resized image paths (`images_dir` or `folder_A` + `folder_B`) — never code, diffs, round numbers, or hints — save its JSON reply to `save_reply_to`, run `hc finish`, apply edits, run `hc reload` (which triggers 0-token Hot Reload + `hc nav run`), and loop automatically until budget or stop condition.

**Keep** only if the reviewer picked the new capture in the blind comparison **and** named no regression in it.
A regression in the new capture is a hard block regardless of the pick. `same` counts as revert, a tie counts as revert.
**Revert** otherwise, never patch a losing change forward.
If separable fixes survive, recapture and judge them once as `<n>r`; if attribution is unclear, revert the round.

To minimize vision tokens without losing theme context when multiple states are configured, `start` / `brief`
automatically stages only the captures that changed relative to the kept round **plus** the base `screen.png`
of any theme where a secondary state changed (so the judge can verify overall theme consistency). Pass
`--strict-delta` for strictly changed images only, or `--all-states` to upload every state.

The blind comparison alternates sides so position cannot carry a preference: odd rounds stage the new capture
as `A` and the kept one as `B`; even rounds do the reverse. The reviewer is never told which is newer. `hc logs`
warns when the last three decided rounds all picked the same folder — a likely position bias in the reviewer.

A contested comparison — the pick is `same`, or the new capture is picked with exactly one named regression in it —
gets one skeptic pass on the same images. The skeptic only confirms or retracts breakage; it never picks a winner.

Capture rules that the script cannot check for you: same device type as the kept round, same content, no
private data, no clock or version clue that gives away which capture is newer, and inspect every image before
spending a reviewer pass. The script refuses a round whose captures are identical to the kept round (`PHANTOM`).
Read [references/capture.md](references/capture.md) when a platform needs a
different command, and [references/troubleshooting.md](references/troubleshooting.md) when a reply is refused.

## Stop, pause, finish

**Stop early** when a round's blind pick is `same` and the skeptic names nothing concrete: the judge is saying there is nothing meaningful left to improve.

**Stop** when the budget is spent (4 rounds by default). Run the optional final score (`hc start --label final`, then `hc finish final <reply-file>`), report what remains, and ask before extending.

**Pause after two consecutive rounds with nothing kept**, even if told to continue automatically. One reviewer holds one repeated opinion; two losses is that opinion settling. Say what you would try differently and wait.

Judge calls per climb: one baseline score, one blind comparison per round, a few skeptic passes only on contested rounds, and one optional final score — at most six plus skeptics for a four-round climb.

Before reporting, run the behavior pass in [references/behavior-pass.md](references/behavior-pass.md): keyboard and focus, 320pt width, font scale 1.3, RTL, long strings, sheet and dialog placement. A still image cannot show any of those.

Report in [references/reporting.md](references/reporting.md) format: the reviewer's sentence first, the score table, the blind pick, the named regressions, what changed, what stays open. Name the reviewer and the device used.

## Rules that do not change

- You never write, guess, average or "sanity-check" a score.
- One reviewer identity for the climb; a different model or window means a fresh directory and a new baseline.
- Run lint (free) before every capture; fix in-scope findings first; the judge only sees what remains.
- The reviewer sees images and the brief only: no code, no diff, no round number, no hint.
- Evidence folders are immutable per round; never overwrite `shots/<label>/`.
- Flutter-specific defaults unless the user says otherwise: Material 3, respect `MediaQuery.textScalerOf`, test at 320dp wide, dark theme is a first-class state not an afterthought.

## Files

| File | Holds |
| --- | --- |
| `scripts/hillclimb.py` | plan, discover, state, capture (auto-scroll + exact 0px overlap), prompt, tally, blind compare, lint, diff. Standard library only; Pillow is required for exact 0px-overlap scroll capture and optional everywhere else. |
| `assets/score.md` | The scoring prompt, used only for the baseline and the optional final. |
| `assets/compare.md` | The blind A/B prompt. |
| `assets/skeptic.md` | The skeptical follow-up prompt for a contested round. |
| `references/capture.md` | Flutter capture per platform: adb, iOS simulator, Flutter tests, golden tests, and the exact staging path `--golden` reads. |
| `references/behavior-pass.md` | What screenshots cannot show. |
| `references/reporting.md` | Report shapes. |
| `references/unscored.md` | The no-reviewer route: a concrete Flutter design checklist. |
