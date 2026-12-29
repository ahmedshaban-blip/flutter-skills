# Ad intensity: three levels

Read this when: Step 3, before placement discovery.

## Why the level comes first

The level decides how deep placement discovery goes and what the plan proposes. Asking after discovery forces a second analysis of the same screens and costs the tokens twice. So it is asked before the inventory is read.

## The three levels, and what each one costs

| Level | Revenue | User experience | Say it to him like this |
|---|---|---|---|
| Intensive | highest | the price is paid here | "more ads, in more places, and the app feels like it" |
| Normal | balanced | balanced | "ads where they fit, without crowding the app" |
| Light | less | comfortable | "a couple of ads at most, and the app stays calm" |

State the tradeoff, not just the name. A level he picked without hearing the cost is a level he will ask to change after the first build.

## What the level changes

Frequency, and nothing else.

| | Banner | Interstitial | App open | Native | Rewarded |
|---|---|---|---|---|---|
| Intensive | most screens | more break points | every cold start | every list | wherever it can fit |
| Normal | primary screens | natural breaks only | under conditions | main feeds | where there is something to unlock |
| Light | one or two screens at most | rare | once, or not at all | none | only if he asks |

## What no level changes

These hold at Intensive, Normal and Light, and are not negotiable:

- No ads on first run.
- No ads on any screen with an operation in progress.
- No ad over a control, and no ad that invites a mis-tap.
- Test IDs in debug, production IDs in release, and consent before any request.

A level raises frequency. It never lifts a safety rule.

## What "first run" means

First run is the first launch after install, before the user has seen the product: the splash, the welcome and onboarding screens, the permission requests, and the initial load.

No ads there at any level, for two reasons:

1. The user has not seen the product yet, so there is nothing to interrupt.
2. No consent has been collected yet, so nothing may be served before consent resolves.

## Sign-up, sign-in, settings and data entry

Intensive and Normal may carry a banner on the sign-up, sign-in, settings and data-entry screens, and only when the screen has room for one. A data-entry screen means an editor or a form the user types into. The permission comes with conditions:

- Never over the fields.
- Never over the submit button.
- Never covering content.
- **It must not move, jump or get covered when the keyboard opens.** Handle the keyboard explicitly: hide the banner while the keyboard is up, or pin it above the inset, and say which one you did. Never assume it stays put.

Light keeps all of them ad-free, consistent with its one-or-two-screens rule.

## In an audit

Audit mode does not ask for a level. It reads what the project already does, names the level that behaviour matches, and reports it as an observation, with the evidence: which screens carry a banner, where interstitials fire, whether app open shows on every cold start, how many lists carry native. If the behaviour sits between two levels, say which parts match which.
