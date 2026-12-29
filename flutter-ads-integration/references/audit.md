# Audit mode

Read this when: Step 0 answered audit mode.

## What it is

- It inspects an integration that already exists and verifies it. It never becomes an integration on its own, and the project must already have ads: run Discover first, and if there is no ad code, say so and stop.
- Scope is his: one named screen, several, or every screen. Audit only what he named, and say what you did not look at.
- **Per platform**: every case carries the platforms it applies to, and a case tagged `ios` is not run on a web project or reported as a failure there; the same goes for `android` and `web`. **It never edits code.** It reports, then asks whether to fix, and a fix is integration work with its own plan and approval.

## The cases
An ad that never shows is its own case list: `no-show.md`, ids A to G, with the pre-flight script beside it. Each case below is reported on its own line, once per platform, and case ids are stable so a report can be compared with the next audit.

### 1. Formats

| Id | Platform | Case | How to check |
|---|---|---|---|
| F1 | all | Present in code | the format exists in the adapter and is reachable from a screen |
| F2 | all | Loads | a load call with a test unit, and the load callback fires |
| F3 | all | Shows | the show call for that format, from its real trigger |
| F4 | all | Reloads after dismissal | a fresh load starts in the dismiss callback |

Formats to check: banner, interstitial, rewarded, rewarded interstitial, native, app open. Only the ones the app uses, plus any the app claims to have.
### 2. Placement

| Id | Platform | Case | How to check |
|---|---|---|---|
| P1 | all | Not over a button | no ad overlaps a tappable control |
| P2 | all | Not covering content | the ad does not sit on top of text or an input |
| P3 | all | No accidental-click risk | no ad inside a scroll where a swipe lands on it, no ad under a close button |
| P4 | all | No dead-end screen | no screen whose only control is a close button, with an ad on it |
| P5 | all | Sign-up and sign-in banners | not over the fields or the submit button, and not moved or covered when the keyboard opens |
### 3. Timing

| Id | Platform | Case | How to check |
|---|---|---|---|
| T1 | all | No ad before the first frame | no show call before the first frame is rendered |
| T2 | all | No interstitial on every tap | the trigger is a chosen action, not a common control |
| T3 | all | Never two ads at once | one show in flight, a second is refused |
| T4 | android, ios | App open respects a quick return | a return within seconds of leaving shows nothing |
### 4. Rewarded

| Id | Platform | Case | How to check |
|---|---|---|---|
| R1 | android, ios | Reward granted exactly once | one callback, and a guard against a double grant |
| R2 | android, ios | Cannot close before the reward | the ad is not dismissible in a way that skips the reward |
| R3 | android, ios | Defined behaviour when the ad fails after the wait | a stated path when the load fails after the user agreed to wait |
### 5. Failure

| Id | Platform | Case | How to check |
|---|---|---|---|
| X1 | all | No network | the request is skipped or fails quietly, and the action still runs |
| X2 | all | No fill | handled, logged, and retried on the next trigger |
| X3 | all | Timeout | a load that never returns does not block the screen |
| X4 | all | Retry with backoff | a bounded retry with a growing delay, not a loop |
| X5 | all | No endless spinner | no loading state that waits on an ad |
| X6 | all | No crash | every error path returns, none throws into the widget tree |
### 6. State and memory

| Id | Platform | Case | How to check |
|---|---|---|---|
| S1 | all | No show before load | `isReady` is checked before every show |
| S2 | all | Ad objects disposed | each handle disposes, and the dismiss path disposes |
| S3 | all | Listeners removed | lifecycle and stream listeners are cancelled |
| S4 | all | No setState after dispose | `mounted` is checked, or the callback is cancelled |
| S5 | all | No leak | leave and return to the screen a few times and watch the log |
### 7. Privacy and consent

| Id | Platform | Case | How to check |
|---|---|---|---|
| C1 | ios | ATT before any ad request (iOS) | the ATT prompt runs before the first request |
| C2 | all | Consent form | UMP asks on each launch, and shows only required forms |
| C3 | all | No ad before consent resolves | the request waits for `canRequestAds` |
| C4 | all | Child-directed handling | age treatment set on the request when the app targets children |
| C5 | ios | Privacy manifest (iOS) | `PrivacyInfo.xcprivacy` declares what the ad SDKs collect |
### 8. Configuration and versions

| Id | Platform | Case | How to check |
|---|---|---|---|
| V1 | all | Single initialize | one initialization path, after consent |
| V2 | all | Package versions, classified | each ad package's current version, from that network's own source at audit time, and every update classified as material or routine |
| V3 | android, ios | APPLICATION_ID / GADApplicationIdentifier | present, correct, and the app ID with `~` |
| V4 | ios | Complete SKAdNetwork list (iOS) | the full list from Google's page, plus each mediation partner's |
| V5 | android | app-ads.txt | published at the developer website root, or a stated decision not to |
| V6 | android | Permissions and minSdk | INTERNET present, minSdk supported by the plugin, and the advertising ID permission not stripped from the merged manifest |
### 9. Development safety

| Id | Platform | Case | How to check |
|---|---|---|---|
| D1 | all | Test device IDs | registered, and removed from release |
| D2 | all | Test ad units | debug builds use sample units |
| D3 | all | No production unit in debug | the debug path never reaches a live unit |
| D4 | all | No invalid-traffic risk | nothing invites clicks on a live ad, including test instructions |
### 10. Networks

| Id | Platform | Case | How to check |
|---|---|---|---|
| N1 | all | Which networks are actually live | what serves, from the response info, not from the plan |
| N2 | all | Adapters exist for what is claimed | every claimed network has an adapter or a mediator entry |
| N3 | all | A network with no fill | the app carries on, and the next network or format gets its chance |
| N4 | all | The shape is named | the report says which of the three shapes it is: one network, one controller, or direct SDKs behind a waterfall, read from the code, not the plan |
| N5 | all | One controller | two mediator SDKs in one app is a problem, and a waterfall that pretends to be an auction is reported with what it really does |
| N6 | all | Swapping a network is not a rewrite | that network's types, IDs and callbacks stay inside its own adapter file, and the core and the screens know none of them |
| N7 | all | Account state | a suspended, rejected or unusable account is reported as an account problem, never patched in code |
### 11. Policy

| Id | Platform | Case | How to check |
|---|---|---|---|
| Y1 | android, ios | AdMob policy | placement and content rules from `policy-gates.md` |
| Y2 | android | Play data safety | the store declaration matches what the SDKs collect |
| Y3 | all | Accidental clicks | no layout that invites a mis-tap |
| Y4 | android, ios | Families | family apps use the family treatment, not the default |
### 12. Web

| Id | Platform | Case | How to check |
|---|---|---|---|
| W1 | web | Consent handling | a consent platform for the regions served, and no ad before it resolves |
| W2 | web | ads.txt | present at the site root with the publisher ID, and status clean in the network's console |
| W3 | web | Layout shift | the slot's height is reserved before the ad fills |
| W4 | web | Refresh behaviour | the network refreshes its own slots, with no timer added by the app |
| W5 | web | Blocked ads | an ad blocker leaves a collapsed box, not a gap |
| W6 | web | AdSense policy | placement, content and accidental-click rules from the publisher policies |

## Version updates

Case V2 is not a number comparison, and it is not about AdMob only: whatever network the project uses, fetch each ad package's current version from that network's own official source at audit time, then read the changelog and classify the update:
- **Material**: a breaking API change, a security or policy fix, a new SDK or store requirement, or a required migration.
- **Routine**: no material effect on this project. Say plainly that it is not material, and offer it as an ordinary choice. **Material**: understand the change and put it inside the choice itself: what changes, and what happens if he skips it. "There is a newer version" is not an acceptable choice.
- The decision is always his, and an audit never performs an update on its own.

## The report

One line per case, in the order above:

```text
F2 banner | PROBLEM | High | lib/ads/admob_adapter.dart:88 | load callback never fires on iOS
P1 | PASS
C1 | PASS | ios, not run on web
```

- `PASS` or `PROBLEM`, then the case id and the format where one applies, then a severity for a problem, then `file:line`, then one sentence.
- Severity: **Critical** means a crash, no ad ever, invalid traffic, or a policy breach. **High** means a format that does not work or a leak. **Medium** means it works with a visible defect or a wrong placement. **Low** means style, naming or a missing note.
- End with the counts, the cases not run and why (including every case for a platform the project does not target), and one question: fix these now? A yes starts integration work with a plan and approval. A no closes the audit.

## What an audit does not do

- It does not fix, refactor, reformat or "while I was there" anything.
- It does not ask for an ad intensity level: it reads which level the project behaves like and reports it, with the evidence (`intensity.md`).
- It does not audit a project with no ads.
- It does not claim a case passed from reading alone when the case needs a device or a browser: say "not run, needs a device" or "not run, needs a browser". It does not run an iOS case on a web project, or an Android case on iOS, and does not report those as failures.
