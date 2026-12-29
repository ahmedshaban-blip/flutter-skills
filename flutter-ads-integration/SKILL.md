---
name: flutter-ads-integration
description: Integrate ads into a Flutter app. Use when the user wants to add, configure or monetize a Flutter app with ads: AdMob, a mediation setup, or another network behind an adapter. Covers banner, interstitial, rewarded, native and app open ads, ad unit IDs, test devices, consent (GDPR, CCPA, UMP, ATT), frequency caps, an ad-free tier, app-ads.txt and store policy gates. Implements Google AdMob end to end; other networks are planned as adapters, and the skill says so. It opens with a mode gate: integration, or an audit of an existing ad integration.
---

# Flutter Ads Integration

A mode gate first, then five steps. Never skip the gate, never skip a step, and check each completion criterion before moving on.

## Step 0 - Mode, before anything else

Nothing comes before this question. Ask it first, before Discover, before the interview, before reading a single file.

**Integration mode, or audit mode?**

- **Integration mode** builds the integration end to end. Continue at Step 1 and follow the five steps in order.
- **Audit mode** inspects an existing ad integration and verifies it is correct: one named screen, several screens, or every screen. It operates on a project that **already has ads**. If Discover finds no ad code, say so and stop: an audit of an empty project is not an audit, it is an integration he did not ask for.
- In audit mode, ask the scope next (one screen, a list, or all), and audit only what he named.
- Audit mode's cases, its report and its rules are in `references/audit.md`. Read it before the first check. It **never edits code**: it reports, then asks whether to fix.
- The five steps below are integration mode's.

**Done when**: he has named one mode, and in audit mode also the scope.

## Scope, said plainly

- **Google AdMob** (`google_mobile_ads`) is implemented end to end here: core, adapter, screens, consent, verification.
- **Unity Ads** and **AppLovin MAX** get an adapter plan and **no implementation ships**. `decisions.md` says what each plugin actually covers.
- **Meta Audience Network** has no usable Flutter SDK today. Reach it through a mediator, and say that out loud.
- **Android and iOS only.** The Google plugin supports neither web nor desktop, so a web build in the same repo gets no ad code.
- Wiring several SDKs by hand is usually the wrong answer. Ask the one architecture question first, and let `decisions.md` decide.

## Step 1 - Discover

Scan before asking anything.

1. `pubspec.yaml`: existing ad packages, the `environment:` Flutter constraint, and the platforms declared.
2. `android/app/src/main/AndroidManifest.xml`: an existing `APPLICATION_ID` meta-data.
3. `ios/Runner/Info.plist`: `GADApplicationIdentifier`, `NSUserTrackingUsageDescription`, `SKAdNetworkItems`.
4. Every screen file (`*_screen.dart`, `*_page.dart`, or the project's own naming) and every place a reward or premium flag already exists.
5. `lib/main.dart`: any existing SDK initialization, and `lib/services/` for an existing ad service.
6. Read `versions.md` and check the package page on pub.dev today.

**Done when**: you have the screen list, the installed ad packages, the Flutter constraint, the platform list, and a flag for existing ad code.

## Step 2 - Interview

Ask all questions **before writing any code**, in this order. Skip a question only when the prompt or the Discover step already answers it, and say in one line which question you skipped and why.

### 2a. One network, or a mediator
Ask it before the network list. `decisions.md` has the decision test. The answer decides whether the app integrates one SDK or four, and it is the cheapest place to save a rewrite.

### 2b. Network and formats
Which network, and which formats: banner, interstitial, rewarded, native, app open. Name the formats the chosen plugin actually has. Do not offer a format the SDK does not implement.

### 2c. Placement, trigger and caps
For each format: which screens, where, and which user action triggers it. The frequency cap is **his choice**: ask for the number and do not propose a default.

### 2d. IDs
The app ID for each platform (the one with `~`), and a production ad unit ID for each format and platform. Say that test unit IDs are used automatically in debug builds.

### 2e. Consent, ATT, ad-free tier
GDPR and CCPA consent through UMP, ATT on iOS, and whether an ad-free tier exists. If premium exists, ask how it is stored, because every show path checks it.

### 2f. App open behaviour
Cold start only, or also on resume. Record the answer; the default is cold start only.

### 2g. Policy gates
Run the gates in `policy-gates.md` now, before the plan. A child-directed app or a forbidden placement changes the plan, not the code.

**Done when**: network, mediator decision, formats, placements, triggers, caps, IDs, consent and ATT answers, premium source, app open mode, and the policy gates all have answers.

## Step 3 - Plan

Write a plan artifact listing every file to create or modify, with what changes and why. Present it and **wait for explicit approval** before writing code. State in it which formats and networks are implemented and which are only planned.

**Done when**: the plan exists and he approved it.

## Step 4 - Execute

In this order, from the approved plan.

1. **Dependencies.** Add only the SDK the plan needs, at the version you read today. Never remove an existing dependency.
2. **Platform setup.** Manifest, `Info.plist`, SKAdNetwork list, test devices. `platform-setup.md` has each one.
3. **The core.** `lib/ads/ad_core.dart` from `examples/ad_core.dart`: the formats, the handle interface, the gate, and the one initialization.
4. **The adapter.** One per network, from `examples/admob_adapter.dart` and `examples/admob_app_open.dart`. One method per format, no shared "show anything".
5. **The slots and screens.** Screens use `AdCore.instance.slot(...)` and the per-format methods, and import no ad package. `examples/screen_usage.dart` has the four call sites.
6. **Initialization.** Consent first, then one initialization, then preload. `consent.md` has the order.

Trigger wiring, per format, is the table in `formats.md`. A rewarded trigger calls `showRewarded` and nothing else: it is never routed through the interstitial method, because then the ad does not show and the reward callback never fires.

**Done when**: every file in the approved plan exists, and every call site matches the format it belongs to.

## Step 5 - Verify and summarize

Prove ads serve, then write the walkthrough.

- Run on a device with test ads and read the log. `verification.md` has what a fill and a failed fill look like, with the error codes.
- Then write `report.md`'s template: one page, `file:line`, no code dumps.

**Done when**: the walkthrough is written and every line of its template has an answer.

## Hard rules

- **Test IDs never ship in release.** Debug builds use the sample unit IDs, release builds use his IDs, and the switch lives in the adapter only.
- **One show method per format.** No format borrows another format's method.
- **Initialization happens once**, in the core, after consent. The consent helper never initializes.
- **App open honours the mode he chose.** A resume listener that always shows is a defect.
- **Frequency caps are his numbers.** No default, no recommendation.
- **No code before plan approval.** No exceptions for "small" changes.
- **Never remove an existing dependency**, and never migrate an unrelated file.
- **A network with no adapter is labelled as planned**, in the plan and in the walkthrough.
- **A version you did not read today is not a version.** See `versions.md`.
- **No ad while a screen is loading**, and no ad that covers a control.
- **The mode gate comes first.** No step, question or file read precedes it.
- **Audit mode never runs on a project with no ads**, and it never edits code on its own. It reports, then asks.

## Design-library imports: read the Flutter version first

`package:flutter/material.dart` and `package:flutter/cupertino.dart` are deprecated from Flutter 3.50; from 3.47 the design libraries are standalone packages. Before writing an import, read the project's version: the `environment:` constraint, `flutter --version`, or `.fvmrc`.

- **3.47 or newer**: `import 'package:material_ui/material_ui.dart';`, and `cupertino_ui` for Cupertino widgets.
- **Older than 3.47**: keep `import 'package:flutter/material.dart';`. `material_ui` refuses to resolve there.
- **Never migrate a project unless the user asks.** When they ask, it is `dart fix --apply --code=migrate_design_widgets`.
- The ad files in `examples/` import only `package:flutter/widgets.dart` and the ad package, so they compile on either side of that line.

## References

Open one when its row says so. Costs are approximate.

| File | Read this when | Cost |
|---|---|---|
| [decisions.md](references/decisions.md) | Step 2a: one network or a mediator, and what each plugin really covers | about 0.7k |
| [core-interface.md](references/core-interface.md) | Step 3: planning the core and the adapter contract | about 0.6k |
| [formats.md](references/formats.md) | Step 4: per-format wiring, retry, disposal, caps, app open | about 0.8k |
| [consent.md](references/consent.md) | Step 4: UMP, ATT, regions, and the single initialization | about 0.8k |
| [platform-setup.md](references/platform-setup.md) | Step 4: manifest, plist, SKAdNetwork, app-ads.txt, test devices | about 0.7k |
| [policy-gates.md](references/policy-gates.md) | Step 2g: gates that stop a plan before any ad code | about 0.6k |
| [verification.md](references/verification.md) | Step 5: proving ads serve, and what a failed fill looks like | about 0.6k |
| [versions.md](references/versions.md) | Step 1 and Step 4: the version check, and signatures that moved | about 0.5k |
| [report.md](references/report.md) | Step 5: the walkthrough template | about 0.3k |
| [audit.md](references/audit.md) | Step 0 audit mode: the 48 cases, the report, and the no-edit rule | about 1.8k |

All ten are about 7.3k tokens. A typical run loads SKILL.md, `core-interface.md`, `formats.md` and `report.md`, about 3.8k tokens. `consent.md` is added when consent is in scope, `platform-setup.md` when a platform file changes, and `verification.md` when he wants proof.
