---
name: flutter-ads-integration
description: "Integrate ads into a Flutter app, or audit an integration that already exists. Use when the user wants to add, configure or monetize ads: AdMob with mediation, AppLovin MAX, Unity LevelPlay, Unity Ads or Start.io on Android and iOS, AdSense or Ad Manager on web, banner, interstitial, rewarded, native and app open formats, ad unit IDs, mediation groups, test devices, consent (GDPR, CCPA, UMP, ATT), frequency caps, an ad-free tier, app-ads.txt and store policy gates. It opens with a mode gate (integration, or an audit of an existing integration), then a platform choice, then a network choice, then an ad intensity level. Every network it names ships an adapter or a mediation entry, and it pins no versions: each package version is read from its own page at run time."
---

# Flutter Ads Integration
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

A mode gate, a platform choice, a network choice, an intensity level, then the work. Never skip a gate, never skip a step, and check each completion criterion before moving on.

**First principle: the network is an adapter, never the app.** The core defines the contract, and every network is one adapter file behind it. Swapping a network, adding a second one, or moving off AdMob is one new file plus its entry in `prerequisites.md`, never a change to the core or a screen. That is the shape this skill exists to produce, and an agent extending it should follow it: no network type, ID or callback reaches the core or a screen. **Second principle: read, do not remember.** Every fact about a package or a network is read on the day, from that package's own page and that network's own documentation: the version, the API, the console steps, the policy. Nothing written in this skill is a substitute for that read, and a package whose page shows it is stale or unmaintained is reported as such, never quietly recommended.

## Step 0 - Mode, before anything else

Nothing comes before this question. Ask it first, before Discover, before the interview, before reading a single file.

**Integration mode, or audit mode?**

- **Integration mode** builds the integration end to end. Continue at Step 1.
- **Audit mode** inspects an existing ad integration and verifies it: one named screen, several screens, or every screen. It operates on a project that **already has ads**; if Discover finds no ad code, say so and stop, because an audit of an empty project is an integration he did not ask for. Ask the scope next and audit only what he named.
- Audit mode's cases, report and rules are in `references/audit.md`; read it before the first check. It **never edits code**: it reports, then asks whether to fix. **Done when**: he has named one mode, and in audit mode the scope too.

## Step 1 - Platform, before the rest

Ask this before Discover, and take one or several answers: **Android, iOS, Web.** Nothing starts until he answers; the list decides which adapter, which references and which audit cases apply.

- **Android or iOS**: the mobile adapters, `platform-setup.md`, and the mobile audit cases. **Web**: the web adapter and `web.md`, with no mobile SDK call in that build. **Both**: two adapters behind one core, and the plan says so; it is not one adapter with a flag.
- **Desktop is out of scope.** Say it once, plainly, do not offer a workaround, and put the platform list in the plan. No Windows, macOS or Linux ad code is written here.

## Step 2 - Network, before the level

Ask which network he wants, and whether one or several. Five routes across four networks, every one of them shipping working code:

- **AdMob with mediation.** One SDK (`google_mobile_ads`), the AdMob network, and the official Google adapters carrying Unity Ads, AppLovin and Meta: one code path, several networks. The default when his AdMob account is healthy. `mediation.md`.
- **AppLovin MAX.** One SDK that is itself a mediator: it aggregates other networks through MAX's own adapters, configured in the MAX dashboard, and it needs no AdMob at all. Its adapter here carries all five formats. `networks.md`.
- **Unity LevelPlay.** Unity's own mediator, through `unity_levelplay_mediation`, and the only route that carries Unity's native format. `networks.md`.
- **Unity Ads standalone.** One network, one SDK, through `unity_ads_plugin`: banner, interstitial and rewarded, and no native. `networks.md`.
- **Start.io.** One network through `startapp_sdk`, a third-party package, labelled as such everywhere it appears, with native implemented. Formats differ per route and per package: the matrix, with the page behind each cell, is in `networks.md`. Never report a package's limit as the network's limit.

Do not ask whether AdMob is available: a publisher without an account cannot answer that, and the checklist in `prerequisites.md` is what creates the account, the app and the IDs. When he wants several networks, the answer space is exactly three shapes: one network; several with one mediator controlling, which is the shape to recommend; or several direct SDKs with a code-level waterfall, where his own code tries one and falls back to the next. Name which shape you are building before building it, and never two mediators in one app. `networks.md` has each shape with its cost in SDKs, init and app size, and `examples/waterfall_adapter.dart` is the waterfall. **Done when**: the route and the shape are named, one controller and any direct SDKs are written down, and any account problem he raised is resolved into a route or the run has stopped. If he says the AdMob account is suspended, rejected or unusable, the run switches to a standalone route and stops to read Google's current policy and appeal pages.


## Step 3 - Ad intensity, before placement discovery

Ask which level he wants, and say what each one costs him, not just its name:

- **Intensive**: the highest revenue, ads in as many places as possible, and the user experience is the price. **Normal**: revenue and user experience balanced. **Light**: less revenue, a comfortable user experience.

**Invariant at every level**: no ads on first run, or on any screen with an operation in progress. Sign-up, sign-in, settings and data-entry screens may carry a banner at Intensive and Normal, never over the fields or the submit button and never shifting when the keyboard opens; Light keeps them ad-free. A level raises frequency and never lifts a rule.

The level changes frequency, never the safety rules (`intensity.md`). Asked here because it decides how deep discovery goes and what the plan proposes; asking afterwards means analysing the same screens twice. Done when he has named one level and it is written into the plan.

## Step 4 - Discover

1. `pubspec.yaml`: existing ad packages, the `environment:` constraint, the platforms, and `web/` for an existing ad script, consent platform or ads.txt route.
2. `AndroidManifest.xml`: an existing `APPLICATION_ID` meta-data, and `Info.plist`: `GADApplicationIdentifier`, `NSUserTrackingUsageDescription`, `SKAdNetworkItems`.
3. The screen inventory from the tree and the routes only, plus `lib/main.dart` and `lib/services/` for existing ad code.

### 4b. Placement discovery, before any code
Run `python3 scripts/screen_map.py --root lib --out .ads/screen_map.json` for the inventory: one call, compact JSON, screens and routes, candidates marked. Do not grep for screens, and open only the candidates it returns.

For a project with no ads yet, propose where they go: `placement.md`. Build the inventory from the tree and the routes only, open just the candidates once, and print the three column table (screen, ad type, when it shows) with the trigger as the user action, and one line naming the screens left without ads and why, scaled by the level he chose. **Wait for approval**; no ad code before it.

Write what you find into one scratch file, `.ads/run.json`: the screen map, the values he gave you, the versions you read, and each decision with its reason. Every later step reads that file instead of going back to the code, so each file is read once in the whole run.

**Done when**: the screen list, installed ad packages, Flutter constraint, platform list, a flag for existing ad code, the scratch file, and an approved placement proposal.

## Step 5 - Interview

Ask all questions **before writing any code**, in this order. Skip a question only when the prompt or Discover already answers it, and say in one line which question you skipped and why.

### 5a. One network, or a mediator
Already answered in Step 2 when he picked a route. Confirm it here in one line, and say what it means for the code: one adapter, or one adapter plus partner entries. `decisions.md` has the decision test.

### 5b. Formats, placement, trigger and caps
Which formats: banner, interstitial, rewarded, rewarded interstitial, native, app open, named from the route table in `networks.md`; on web, banner and native-style units. For each: which screens, where, and which action triggers it. The frequency cap is **his choice**: ask for the number and do not propose a default.

### 5d. IDs, from the checklist
Print `prerequisites.md` for the platforms and the route he chose, and walk it in order. It says what each value is, the exact page to open, and what to paste back. A missing value stops the step; never invent one or leave a placeholder.

### 5e. Consent, ATT, ad-free tier, app open
Consent through the mobile consent tool on Android and iOS, and a consent platform on web. ATT on iOS. Whether an ad-free tier exists, and how it is stored. App open: **Cold start only, or also on resume**, with cold start only as the default.

### 5g. Policy gates
Run the gates in `policy-gates.md` now, before the plan. On web, the publisher policies and ads.txt come first. Then ask the ad-block question once, never silently: which of the four policies, which action is gated, the notice frequency and the retry, each with the default and the reason in `ad-block-detection.md`. **Done when**: route, controller, formats, placements, triggers, caps, IDs, consent and ATT answers, premium source, app open mode, the ad-block answers, and the policy gates all have answers.

## Step 6 - Plan

Write a plan artifact listing every file to create or modify, with what changes and why, and the versions you read today with the date. Present it and **wait for explicit approval** before writing code; state which platforms, formats and networks are implemented and which are only planned. Done when it exists and he approved it.

## Step 7 - Execute

In this order, from the approved plan.

1. **Dependencies.** Read the current version and its API first (`versions.md`), then add only what the plan needs: one SDK, plus the mediation adapters when that is the route. Never remove an existing dependency.
2. **Platform setup.** Manifest, `Info.plist`, SKAdNetwork list, test devices, or the web page's script and ads.txt. `platform-setup.md` and `web.md`.
3. **The core.** `lib/ads/` from `examples/`: `ad_types.dart` (formats and contracts), `ad_gate.dart` (the queue and the reason), `ad_block_detect.dart` (the two-signal ad-block gate, only when the plan chose a policy that acts), `ad_core.dart` (registry, one initialization, retry, dispose), `ad_calls.dart` (one method per format), `ad_slot.dart` (what a screen puts in its tree), `ads.dart` (the one import).
4. **The adapter.** One per network in `lib/ads/adapters/`, with one file per format beside it: `examples/mobile_ads.dart` for AdMob, `applovin_adapter.dart` for MAX, `unity_ads_adapter.dart` for Unity through `unity_ads_plugin`, `levelplay_adapter.dart` for Unity LevelPlay, `startio_adapter.dart` for Start.io, `web_ads.dart` for web, plus `waterfall_adapter.dart` for a waterfall. One method per format.
5. **The slots and screens**, then **initialization**: screens use `AdSlot` and the per-format methods and import no ad package; consent runs first, then one initialization, then preload (`consent.md`).

A rewarded trigger calls `showRewarded` and nothing else: never routed through the interstitial method, because then the ad does not show and the reward callback never fires. The per-format table is in `formats.md`. **The preventions are code, not advice.** The core ships the request queue and the gate (`ad_gate.dart`), the slot that rebuilds when an ad lands (`ad_slot.dart`), one method per format (`ad_calls.dart`), a fresh load after every full-screen show, and the dispose that cancels retries. `no-show.md` maps every known cause to the file that prevents it. **Done when**: every file in the approved plan exists, and every call site matches its format.

## Step 8 - Verify and summarize

- Run on a device or in a browser with test ads, read the log or the console (`verification.md` has what a fill and a failed fill look like), then write `report.md`'s template. Done when every line of the template has an answer. **Ceilings**: placement plan one line per screen, audit report one line per case, walkthrough one page.
- Run `python3 scripts/preflight.py --root <project> --base <the commit before the ad work>` before you call it done, in both modes. A `MISSING` line is unfinished work, whatever the plan says, and every `MANUAL` line is answered in the walkthrough or the report (`no-show.md` says what each id means).

## Hard rules

- **Reply in his language.** This skill and its references stay in English so they cost less to load.
- **A request is never dropped, and a block is never silent**: before consent, before initialization or while offline it waits in the queue and is replayed, and the log says which of those held it. Every cause of an ad that does not show is prevented in code, in `no-show.md`, and the pre-flight proves it in his project.
- **The mode gate comes first**, then the platform choice, then the network choice, then the intensity level. No step, question or file read precedes them, and nothing starts until each is answered.
- **No version is pinned anywhere.** Not in prose, not in a snippet, not a table. Read the package and the network's own docs today, per network, and report a stale or unmaintained package instead of recommending it.
- **Every named network ships code**: an adapter file, or a mediation entry with its official adapter package. A route with neither is not offered. One network is one adapter file, one file per format beside it, plus one prerequisites entry; if a change makes the core or a screen network-aware, the change is wrong.
- **AdMob is one implementer, not the base**: a run whose AdMob account is unusable switches to a standalone route and says so in the plan. **One shape, named before it is built**: one network, one controller with several inside it, or direct SDKs behind a code-level waterfall. Two mediators is a defect, not a preference.
- **Audit mode never runs on a project with no ads**, never edits code on its own, and asks no level: it reads which level the project behaves like and reports it.
- **Test IDs never ship in release**, and **one show method per format**: no format borrows another's, and the switch lives in the adapter.
- **Initialization happens once**, in the core, after consent. The consent helper never initializes.
- **Ads are additive: never change app logic.** One connection point, and the ad object is reached the way the app already reaches its services: a singleton stays a singleton, and a provider the app already has is used as it is. Never introduce a provider, a locator, an inherited widget or a dependency the app does not have, never swap a call that works for one that can throw, and never refactor, rename or reorder anything outside the ad surface: report it instead. An ad that is not ready or fails never changes behaviour, and a test proves the flow with ads off. `core-interface.md` has the case that broke a page and its ad at once, and `scripts/app_surface.py` fails a diff outside the ad surface.
- **App open honours the mode he chose.** A resume listener that always shows is a defect.
- **Frequency caps are his numbers**, with no default and no recommendation. **No invented ID and no real-looking placeholder.** A missing value stops the plan.
- **No code before plan approval**, no ad code before the placement proposal is approved, **no dependency is ever removed**, and the screen inventory comes from the tree and the routes, not from reading every file.
- **Fill is not promised**: the code is guaranteed to work, the network decides whether an ad is served. Say it in the plan and in the walkthrough.
- **Each rule lives in one file**, the others point at it, and an unknown value is asked, not inferred from the project. **No ad while a screen is loading**, and no ad that covers a control.

## References

| File | Read this when | Cost |
|---|---|---|
| [networks.md](references/networks.md) | Step 2: the routes, the three shapes, the formats, and what to do when his AdMob account is unusable | about 2.5k |
| [mediation.md](references/mediation.md) | Step 2 chose AdMob with mediation: the adapters, the groups, the consent lists, the test modes | about 1.0k |
| [decisions.md](references/decisions.md) | Step 5a: one network or a mediator, and what each route really covers | about 1.2k |
| [core-interface.md](references/core-interface.md) | Step 6: planning the core, the files it ships, the adapter contract, and the adapters that ship | about 1.4k |
| [formats.md](references/formats.md) | Step 7: per-format wiring, retry, disposal, caps, app open, and what each network has | about 1.1k |
| [consent.md](references/consent.md) | Step 7: consent, ATT, regions, the single initialization, and each network's own consent call | about 1.1k |
| [platform-setup.md](references/platform-setup.md) | Step 7: manifest, plist, SKAdNetwork, app-ads.txt, test devices, per network | about 1.1k |
| [web.md](references/web.md) | Step 1 and Step 7 when Web is chosen: AdSense, Ad Manager, ads.txt | about 0.7k |
| [policy-gates.md](references/policy-gates.md) | Step 5g: gates that stop a plan before any ad code | about 0.6k |
| [no-show.md](references/no-show.md) | Step 7, Step 8 and audit mode: the causes that live in the code, with the prevention and its source | about 3.7k |
| [ad-block-detection.md](references/ad-block-detection.md) | Step 5g and Step 7: what a failed load proves, the three signals and the two that decide, the four policies, and the policy reading | about 1.4k |
| [no-show-networks.md](references/no-show-networks.md) | the same, for Start.io, the platform files, and LevelPlay | about 1.4k |
| [verification.md](references/verification.md) | Step 8: proving ads serve on each route, and what a failed fill looks like | about 0.9k |
| [versions.md](references/versions.md) | any step that touches a dependency or an API: read it today | about 0.7k |
| [report.md](references/report.md) | Step 8: the walkthrough template | about 0.3k |
| [audit.md](references/audit.md) | Step 0 audit mode: the cases, the report, and the no-edit rule | about 2.7k |
| [prerequisites.md](references/prerequisites.md) | Step 5d: every ID, the exact page, and what to paste back, per network | about 2.6k |
| [placement.md](references/placement.md) | Step 4b: which screen carries which format, cheaply | about 0.8k |
| [intensity.md](references/intensity.md) | Step 3: what each level changes, and what it never changes | about 0.8k |

All nineteen are about 26.3k tokens. A typical run loads SKILL.md, `networks.md`, `core-interface.md`, `formats.md` and `report.md`, about 9.5k tokens. `consent.md` and `platform-setup.md` are added when they apply, `mediation.md` only on the mediation route, `web.md` only for a web target, `audit.md` only in audit mode, and `placement.md` plus `intensity.md` only when a placement plan is built.
