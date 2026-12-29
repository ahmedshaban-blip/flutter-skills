---
name: flutter-ads-integration
description: Integrate ads into a Flutter app, or audit an integration that already exists. Use when the user wants to add, configure or monetize ads: AdMob on Android and iOS, AdSense or Ad Manager on web, a mediation setup, or another network behind an adapter. Covers banner, interstitial, rewarded, native and app open ads, ad unit IDs, test devices, consent (GDPR, CCPA, UMP, ATT), frequency caps, an ad-free tier, app-ads.txt, ads.txt and store policy gates. It opens with a mode gate (integration, or an audit of an existing integration), then a platform choice, then an ad intensity level. It pins no versions: every package version is read from the package's own page at run time.
---

# Flutter Ads Integration

A mode gate, a platform choice, an intensity level, then the work. Never skip a gate, never skip a step, and check each completion criterion before moving on.

## Step 0 - Mode, before anything else

Nothing comes before this question. Ask it first, before Discover, before the interview, before reading a single file.

**Integration mode, or audit mode?**

- **Integration mode** builds the integration end to end. Continue at Step 1.
- **Audit mode** inspects an existing ad integration and verifies it: one named screen, several screens, or every screen. It operates on a project that **already has ads**; if Discover finds no ad code, say so and stop, because an audit of an empty project is an integration he did not ask for. Ask the scope next and audit only what he named.
- Audit mode's cases, report and rules are in `references/audit.md`; read it before the first check. It **never edits code**: it reports, then asks whether to fix.

**Done when**: he has named one mode, and in audit mode the scope too.

## Scope, said plainly

- **Google AdMob** on Android and iOS is implemented end to end here: core, adapter, screens, consent, verification.
- **Web** is its own path, not a variant: a separate adapter for AdSense and Ad Manager, served through the page. The `google_adsense` package is aimed at web games, is beta and invitation-only, and is not the route. `web.md` has the detail. **Desktop is out of scope**: no Windows, macOS or Linux ad code, and no promise of one.
- **Unity Ads**, **AppLovin MAX** and **Meta** are planned, not implemented: the first two get an adapter plan with **no implementation ships**, and Meta has no usable Flutter SDK so it goes through a mediator. `decisions.md` says what each route really covers.
- **No version is pinned here**: read the current one, and that version's API, from the package's own page every time (`versions.md`).

## Step 1 - Platform, before the rest

Ask this before Discover, and take one or several answers: **Android, iOS, Web.** Nothing starts until he answers; the list decides which adapter, which references and which audit cases apply.

- **Android or iOS**: the mobile adapter, `platform-setup.md`, and the mobile audit cases. **Web**: the web adapter and `web.md`, with no mobile SDK call in that build.
- **Both**: two adapters behind one core, and the plan says so. It is not one adapter with a flag.
- **Desktop**: out of scope. Say it once, plainly, do not offer a workaround, and put the platform list in the plan.

## Step 2 - Ad intensity, before placement discovery

Ask which level he wants, and say what each one costs him, not just its name:

- **Intensive**: the highest revenue, ads in as many places as possible, and the user experience is the price.
- **Normal**: revenue and user experience balanced.
- **Light**: less revenue, a comfortable user experience.

The level changes frequency, never the safety rules; `intensity.md` has the per-format table for each one.

**Invariant at every level**: no ads on first run, on a data-entry screen, or on any screen with an operation in progress. Sign-up, sign-in and settings may carry a banner at Intensive and Normal, never over the fields or the submit button and never shifting when the keyboard opens; Light keeps them ad-free. A level raises frequency and never lifts a rule.

Asked here because it decides how deep discovery goes and what the plan proposes; asking afterwards means analysing the same screens twice. Done when he has named one level and it is written into the plan.

## Step 3 - Discover

1. `pubspec.yaml`: existing ad packages, the `environment:` constraint, the platforms, and `web/` for an existing ad script, consent platform or ads.txt route.
2. `AndroidManifest.xml`: an existing `APPLICATION_ID` meta-data, and `Info.plist`: `GADApplicationIdentifier`, `NSUserTrackingUsageDescription`, `SKAdNetworkItems`.
3. The screen inventory from the tree and the routes only, plus `lib/main.dart` and `lib/services/` for existing ad code.

### 3b. Placement discovery, before any code
Run `python3 scripts/screen_map.py --root lib --out .ads/screen_map.json` for the inventory: one call, compact JSON, screens and routes, candidates marked. Do not grep for screens, and open only the candidates it returns.

For a project with no ads yet, propose where they go: `placement.md`. Build the inventory from the tree and the routes only, open just the candidates once, and print the three column table (screen, ad type, when it shows) with the trigger as the user action, and one line naming the screens left without ads and why, scaled by the level he chose. **Wait for approval**; no ad code before it.

Write what you find into one scratch file, `.ads/run.json`: the screen map, the values he gave you, the versions you read, and each decision with its reason. Every later step reads that file instead of going back to the code, so each file is read once in the whole run.

**Done when**: the screen list, installed ad packages, Flutter constraint, platform list, a flag for existing ad code, the scratch file, and an approved placement proposal.

## Step 4 - Interview

Ask all questions **before writing any code**, in this order. Skip a question only when the prompt or Discover already answers it, and say in one line which question you skipped and why.

### 4a. One network, or a mediator
Ask it before the network list. `decisions.md` has the decision test. The answer decides whether the app integrates one SDK or four.

### 4b. Network and formats
Which network, and which formats: banner, interstitial, rewarded, rewarded interstitial, native, app open. Name the formats the route really has; on web, banner and native-style units.

### 4c. Placement, trigger and caps
For each format: which screens, where, and which action triggers it. The frequency cap is **his choice**: ask for the number and do not propose a default.

### 4d. IDs, from the checklist
Print `prerequisites.md` for the platforms he chose and walk it in order. It says what each value is, the exact page to open, and what to paste back. A missing value stops the step; never invent one or leave a placeholder.

### 4e. Consent, ATT, ad-free tier, app open
Consent through the mobile consent tool on Android and iOS, and a consent platform on web. ATT on iOS. Whether an ad-free tier exists, and how it is stored. App open: **Cold start only, or also on resume**, with cold start only as the default.

### 4g. Policy gates
Run the gates in `policy-gates.md` now, before the plan. On web, the publisher policies and ads.txt come first.

**Done when**: network, mediator decision, formats, placements, triggers, caps, IDs, consent and ATT answers, premium source, app open mode, and the policy gates all have answers.

## Step 5 - Plan

Write a plan artifact listing every file to create or modify, with what changes and why, and the versions you read today with the date. Present it and **wait for explicit approval** before writing code; state which platforms, formats and networks are implemented and which are only planned. Done when it exists and he approved it.

## Step 6 - Execute

In this order, from the approved plan.

1. **Dependencies.** Read the current version and its API first (`versions.md`), then add only what the plan needs. Never remove an existing dependency.
2. **Platform setup.** Manifest, `Info.plist`, SKAdNetwork list, test devices, or the web page's script and ads.txt. `platform-setup.md` and `web.md`.
3. **The core.** `lib/ads/ad_core.dart` from `examples/ad_core.dart`: the formats, the handle interface, the gate, and the one initialization.
4. **The adapter.** One per platform: `examples/mobile_ads.dart` and `examples/web_ads.dart`, both over `examples/ad_core.dart`. One method per format.
5. **The slots and screens**, then **initialization**: screens use `AdCore.instance.slot(...)` and the per-format methods and import no ad package; consent runs first, then one initialization, then preload (`consent.md`).

A rewarded trigger calls `showRewarded` and nothing else: never routed through the interstitial method, because then the ad does not show and the reward callback never fires. The per-format table is in `formats.md`.

**Done when**: every file in the approved plan exists, and every call site matches its format.

## Step 7 - Verify and summarize

- Run on a device or in a browser with test ads, read the log or the console (`verification.md` has what a fill and a failed fill look like), then write `report.md`'s template. Done when every line of the template has an answer.
- **Ceilings, always**: placement plan one line per screen, audit report one line per case, walkthrough one page. No prose reports anywhere.

## Hard rules

- **The mode gate comes first**, then the platform choice, then the intensity level. No step, question or file read precedes them, and nothing starts until each is answered.
- **No version is pinned anywhere.** Not in prose, not in a snippet, not a table. Read it today.
- **Audit mode never runs on a project with no ads**, never edits code on its own, and asks no level: it reads which level the project behaves like and reports it.
- **Test IDs never ship in release**, and **one show method per format**: no format borrows another's, and the switch lives in the adapter.
- **Initialization happens once**, in the core, after consent. The consent helper never initializes.
- **App open honours the mode he chose.** A resume listener that always shows is a defect.
- **Frequency caps are his numbers.** No default, no recommendation.
- **No invented ID and no real-looking placeholder.** A missing value stops the plan.
- **No code before plan approval**, and no ad code before the placement proposal is approved.
- **Never remove an existing dependency**, and take the screen inventory from the tree and the routes, not from reading every file.
- **A network with no adapter is labelled as planned**, in the plan and in the walkthrough.
- **Each rule lives in one file**, the others point at it, and when a value is unknown you ask him rather than searching the project to infer it.
- **No ad while a screen is loading**, and no ad that covers a control.

## References

Open one when its row says so. Costs are approximate.

| File | Read this when | Cost |
|---|---|---|
| [decisions.md](references/decisions.md) | Step 4a: one network or a mediator, and what each route really covers | about 0.8k |
| [core-interface.md](references/core-interface.md) | Step 5: planning the core and the adapter contract | about 0.6k |
| [formats.md](references/formats.md) | Step 6: per-format wiring, retry, disposal, caps, app open | about 0.9k |
| [consent.md](references/consent.md) | Step 6: consent, ATT, regions, and the single initialization | about 0.8k |
| [platform-setup.md](references/platform-setup.md) | Step 6: manifest, plist, SKAdNetwork, app-ads.txt, test devices | about 0.8k |
| [web.md](references/web.md) | Step 1 and Step 6 when Web is chosen: AdSense, Ad Manager, ads.txt | about 0.7k |
| [policy-gates.md](references/policy-gates.md) | Step 4g: gates that stop a plan before any ad code | about 0.6k |
| [verification.md](references/verification.md) | Step 7: proving ads serve, and what a failed fill looks like | about 0.6k |
| [versions.md](references/versions.md) | any step that touches a dependency or an API: read it today | about 0.5k |
| [report.md](references/report.md) | Step 7: the walkthrough template | about 0.3k |
| [audit.md](references/audit.md) | Step 0 audit mode: the cases, the report, and the no-edit rule | about 2.3k |
| [prerequisites.md](references/prerequisites.md) | Step 4d: every ID, the exact page, and what to paste back | about 1.1k |
| [placement.md](references/placement.md) | Step 3b: which screen carries which format, cheaply | about 0.8k |
| [intensity.md](references/intensity.md) | Step 2: what each level changes, and what it never changes | about 0.8k |

All fourteen are about 11.7k tokens. A typical run loads SKILL.md, `core-interface.md`, `formats.md` and `report.md`, about 4.5k tokens. `consent.md` and `platform-setup.md` are added when they apply, `web.md` only for a web target, `audit.md` only in audit mode, and `placement.md` plus `intensity.md` only when a placement plan is built.
