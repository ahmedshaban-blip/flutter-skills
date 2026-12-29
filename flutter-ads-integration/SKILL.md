---
name: flutter-ads-integration
description: Integrate ads into a Flutter app, or audit an integration that already exists. Use when the user wants to add, configure or monetize ads: AdMob on Android and iOS, AdSense or Ad Manager on web, a mediation setup, or another network behind an adapter. Covers banner, interstitial, rewarded, native and app open ads, ad unit IDs, test devices, consent (GDPR, CCPA, UMP, ATT), frequency caps, an ad-free tier, app-ads.txt, ads.txt and store policy gates. It opens with a mode gate (integration, or an audit of an existing integration) and then a mandatory platform choice. It pins no versions: every package version is read from the package's own page at run time.
---

# Flutter Ads Integration

A mode gate, then a platform choice, then the work. Never skip the gate, never skip a step, and check each completion criterion before moving on.

## Step 0 - Mode, before anything else

Nothing comes before this question. Ask it first, before Discover, before the interview, before reading a single file.

**Integration mode, or audit mode?**

- **Integration mode** builds the integration end to end. Continue at Step 1.
- **Audit mode** inspects an existing ad integration and verifies it: one named screen, several screens, or every screen. It operates on a project that **already has ads**; if Discover finds no ad code, say so and stop, because an audit of an empty project is an integration he did not ask for. Ask the scope next and audit only what he named.
- Audit mode's cases, report and rules are in `references/audit.md`. Read it before the first check. It **never edits code**: it reports, then asks whether to fix.

**Done when**: he has named one mode, and in audit mode also the scope.

## Scope, said plainly

- **Google AdMob** on Android and iOS is implemented end to end here: core, adapter, screens, consent, verification.
- **Web** is its own path, not a variant: a separate adapter for AdSense and Ad Manager, served through the page. The `google_adsense` package is aimed at web games, is beta and invitation-only, and is not the route. `web.md` has the detail. **Desktop is out of scope**: no Windows, macOS or Linux ad code, and no promise of one.
- **Unity Ads** and **AppLovin MAX** get an adapter plan and **no implementation ships**. `decisions.md` says what each plugin really covers.
- **Meta Audience Network** has no usable Flutter SDK. Reach it through a mediator, and say so.
- **No version is pinned in this skill.** Read the current version from the package's own page, and the API for that version, every time. `versions.md`.

## Step 1 - Platform, before the rest

Ask this before Discover, and take one or several answers: **Android, iOS, Web.**

- Nothing starts until he answers. The platform list decides which adapter, which reference files and which cases apply.
- **Android or iOS**: the mobile adapter, `platform-setup.md`, and the mobile cases in `audit.md`.
- **Web**: the web adapter and `web.md`. No mobile SDK call belongs in that build.
- **Both**: two adapters behind one core. Say so in the plan; it is not one adapter with a flag.
- **Desktop**: out of scope. Say it once, plainly, and do not offer a workaround.
**Done when**: the platform list is written down, and it appears in the plan.

## Step 2 - Discover

Scan before asking anything else.

1. `pubspec.yaml`: existing ad packages, the `environment:` Flutter constraint, and the platforms declared.
2. `android/app/src/main/AndroidManifest.xml`: an existing `APPLICATION_ID` meta-data.
3. `ios/Runner/Info.plist`: `GADApplicationIdentifier`, `NSUserTrackingUsageDescription`, `SKAdNetworkItems`.
4. `web/index.html` and `web/`: any existing ad script, consent platform or ads.txt route.
5. Every screen file (`*_screen.dart`, `*_page.dart`, or the project's own naming), any existing reward or premium flag, `lib/main.dart` for an existing SDK initialization, and `lib/services/` for an existing ad service.

**Done when**: you have the screen list, the installed ad packages, the Flutter constraint, the platform list, and a flag for existing ad code.

## Step 3 - Interview

Ask all questions **before writing any code**, in this order. Skip a question only when the prompt or Discover already answers it, and say in one line which question you skipped and why.

### 3a. One network, or a mediator
Ask it before the network list. `decisions.md` has the decision test. The answer decides whether the app integrates one SDK or four.

### 3b. Network and formats
Which network, and which formats: banner, interstitial, rewarded, rewarded interstitial, native, app open. Name the formats the chosen route actually has. On web, banner and native-style units are the realistic ones.

### 3c. Placement, trigger and caps
For each format: which screens, where, and which action triggers it. The frequency cap is **his choice**: ask for the number and do not propose a default.

### 3d. IDs, from the checklist
Print `prerequisites.md` for the platforms he chose and walk it in order. It says what each value is, the exact page to open, and what to paste back. A missing value stops the step; never invent one or leave a placeholder.

### 3e. Consent, ATT, ad-free tier
Consent through the mobile consent tool on Android and iOS, and a consent platform on web. ATT on iOS. Whether an ad-free tier exists, and how it is stored.

### 3f. App open behaviour
Cold start only, or also on resume. Record the answer; the default is cold start only.

### 3g. Policy gates
Run the gates in `policy-gates.md` now, before the plan. On web, the publisher policies and ads.txt come first.

**Done when**: network, mediator decision, formats, placements, triggers, caps, IDs, consent and ATT answers, premium source, app open mode, and the policy gates all have answers.

## Step 4 - Plan

Write a plan artifact listing every file to create or modify, with what changes and why, and the versions you read today with the date. Present it and **wait for explicit approval** before writing code. State in it which platforms, formats and networks are implemented and which are only planned.

**Done when**: the plan exists and he approved it.

## Step 5 - Execute

In this order, from the approved plan.

1. **Dependencies.** Read the current version and its API first (`versions.md`), then add only what the plan needs. Never remove an existing dependency.
2. **Platform setup.** Manifest, `Info.plist`, SKAdNetwork list, test devices, or the web page's script and ads.txt. `platform-setup.md` and `web.md`.
3. **The core.** `lib/ads/ad_core.dart` from `examples/ad_core.dart`: the formats, the handle interface, the gate, and the one initialization.
4. **The adapter.** One per platform and network, from `examples/admob_adapter.dart`, `examples/admob_app_open.dart` and `examples/web_adapter.dart`. One method per format.
5. **The slots and screens.** Screens use `AdCore.instance.slot(...)` and the per-format methods, and import no ad package. `examples/screen_usage.dart`.
6. **Initialization.** Consent first, then one initialization, then preload. `consent.md` has the order.

A rewarded trigger calls `showRewarded` and nothing else: never routed through the interstitial method, because then the ad does not show and the reward callback never fires. The per-format table is in `formats.md`.

**Done when**: every file in the approved plan exists, and every call site matches its format.

## Step 6 - Verify and summarize

- Run on a device or in a browser with test ads, read the log or the console (`verification.md` has what a fill and a failed fill look like), then write `report.md`'s template: one page, `file:line`, no code dumps.

**Done when**: the walkthrough is written and every line of its template has an answer.

## Hard rules

- **The mode gate comes first.** No step, question or file read precedes it.
- **The platform choice comes next.** Nothing starts until he names Android, iOS, Web, or several.
- **No version is pinned anywhere.** Not in prose, not in a snippet, not a table. Read it today.
- **Audit mode never runs on a project with no ads**, and never edits code on its own.
- **Test IDs never ship in release.** Debug builds use sample units, release builds use his IDs, and the switch lives in the adapter.
- **One show method per format.** No format borrows another format's method.
- **Initialization happens once**, in the core, after consent. The consent helper never initializes.
- **App open honours the mode he chose.** A resume listener that always shows is a defect.
- **Frequency caps are his numbers.** No default, no recommendation.
- **No code before plan approval**, and never remove an existing dependency or migrate an unrelated file.
- **A network with no adapter is labelled as planned**, in the plan and in the walkthrough.
- **No invented ID and no real-looking placeholder.** A missing value stops the plan.
- **No ad while a screen is loading**, and no ad that covers a control.

## Design-library imports

Before writing a design import, read the project's own Flutter version: the `environment:` constraint, `flutter --version`, or `.fvmrc`.

- If that version ships the design libraries as standalone packages, import `package:material_ui/material_ui.dart` (and `cupertino_ui` for Cupertino widgets).
- If it does not, keep `import 'package:flutter/material.dart';`. The standalone package refuses to resolve there.
- **Never migrate a project unless the user asks.** When they ask, it is `dart fix --apply --code=migrate_design_widgets`.

## References

Open one when its row says so. Costs are approximate.

| File | Read this when | Cost |
|---|---|---|
| [decisions.md](references/decisions.md) | Step 3a: one network or a mediator, and what each route really covers | about 0.8k |
| [core-interface.md](references/core-interface.md) | Step 4: planning the core and the adapter contract | about 0.6k |
| [formats.md](references/formats.md) | Step 5: per-format wiring, retry, disposal, caps, app open | about 0.9k |
| [consent.md](references/consent.md) | Step 5: consent, ATT, regions, and the single initialization | about 0.8k |
| [platform-setup.md](references/platform-setup.md) | Step 5: manifest, plist, SKAdNetwork, app-ads.txt, test devices | about 0.8k |
| [web.md](references/web.md) | Step 1 and Step 5 when Web is chosen: AdSense, Ad Manager, ads.txt | about 0.7k |
| [policy-gates.md](references/policy-gates.md) | Step 3g: gates that stop a plan before any ad code | about 0.6k |
| [verification.md](references/verification.md) | Step 6: proving ads serve, and what a failed fill looks like | about 0.6k |
| [versions.md](references/versions.md) | any step that touches a dependency or an API: read it today | about 0.5k |
| [report.md](references/report.md) | Step 6: the walkthrough template | about 0.3k |
| [audit.md](references/audit.md) | Step 0 audit mode: the cases, the report, and the no-edit rule | about 2.3k |
| [prerequisites.md](references/prerequisites.md) | Step 3d: every ID, the exact page, and what to paste back | about 1.2k |

All twelve are about 10k tokens. A typical run loads SKILL.md, `core-interface.md`, `formats.md` and `report.md`, about 4k tokens. `consent.md` and `platform-setup.md` are added when they apply, `web.md` only for a web target, and `audit.md` only in audit mode.
