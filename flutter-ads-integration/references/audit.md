# Audit mode

Read this when: Step 0 answered audit mode.

## What it is

- It inspects an integration that already exists and verifies it. It is not an integration and never becomes one on its own.
- The project must already have ads. Run Discover first; if there is no ad code, say so and stop.
- Scope is his: one named screen, several screens, or every screen. Audit only what he named, and say what you did not look at.
- **Per platform**: when the project targets both Android and iOS, every case below runs twice, once per platform, and both results go in the report. A case that only applies to one platform says so.
- **It never edits code.** It reports, then asks whether to fix. A fix is integration work: its own plan, its own approval, and the five steps.

## The cases

Each case is reported on its own line, once per platform. Case ids are stable, so a report can be compared with the next audit.

### 1. Formats

| Id | Case | How to check |
|---|---|---|
| F1 | Present in code | the format exists in the adapter and is reachable from a screen |
| F2 | Loads | a load call with a test unit, and the load callback fires |
| F3 | Shows | the show call for that format, from its real trigger |
| F4 | Reloads after dismissal | a fresh load starts in the dismiss callback |

Formats to check: banner, interstitial, rewarded, rewarded interstitial, native, app open. Only the ones the app uses, plus any the app claims to have.

### 2. Placement

| Id | Case | How to check |
|---|---|---|
| P1 | Not over a button | no ad overlaps a tappable control |
| P2 | Not covering content | the ad does not sit on top of text or an input |
| P3 | No accidental-click risk | no ad inside a scroll where a swipe lands on it, no ad under a close button |
| P4 | No dead-end screen | no screen whose only control is a close button, with an ad on it |

### 3. Timing

| Id | Case | How to check |
|---|---|---|
| T1 | No ad before the first frame | no show call before the first frame is rendered |
| T2 | No interstitial on every tap | the trigger is a chosen action, not a common control |
| T3 | Never two ads at once | one show in flight, a second is refused |
| T4 | App open respects a quick return | a return within seconds of leaving shows nothing |

### 4. Rewarded

| Id | Case | How to check |
|---|---|---|
| R1 | Reward granted exactly once | one callback, and a guard against a double grant |
| R2 | Cannot close before the reward | the ad is not dismissible in a way that skips the reward |
| R3 | Defined behaviour when the ad fails after the wait | a stated path when the load fails after the user agreed to wait |

### 5. Failure

| Id | Case | How to check |
|---|---|---|
| X1 | No network | the request is skipped or fails quietly, and the action still runs |
| X2 | No fill | handled, logged, and retried on the next trigger |
| X3 | Timeout | a load that never returns does not block the screen |
| X4 | Retry with backoff | a bounded retry with a growing delay, not a loop |
| X5 | No endless spinner | no loading state that waits on an ad |
| X6 | No crash | every error path returns, none throws into the widget tree |

### 6. State and memory

| Id | Case | How to check |
|---|---|---|
| S1 | No show before load | `isReady` is checked before every show |
| S2 | Ad objects disposed | each handle disposes, and the dismiss path disposes |
| S3 | Listeners removed | lifecycle and stream listeners are cancelled |
| S4 | No setState after dispose | `mounted` is checked, or the callback is cancelled |
| S5 | No leak | leave and return to the screen a few times and watch the log |

### 7. Privacy and consent

| Id | Case | How to check |
|---|---|---|
| C1 | ATT before any ad request (iOS) | the ATT prompt runs before the first request |
| C2 | Consent form | UMP asks on each launch, and shows only required forms |
| C3 | No ad before consent resolves | the request waits for `canRequestAds` |
| C4 | Child-directed handling | age treatment set on the request when the app targets children |
| C5 | Privacy manifest (iOS) | `PrivacyInfo.xcprivacy` declares what the ad SDKs collect |

### 8. Configuration and versions

| Id | Case | How to check |
|---|---|---|
| V1 | Single initialize | one initialization path, after consent |
| V2 | Correct package versions | each ad package matches its current major, read today |
| V3 | APPLICATION_ID / GADApplicationIdentifier | present, correct, and the app ID with `~` |
| V4 | Complete SKAdNetwork list (iOS) | the full list from Google's page, plus each mediation partner's |
| V5 | app-ads.txt | published at the developer website root, or a stated decision not to |
| V6 | Permissions and minSdk | INTERNET present, minSdk supported by the plugin |

### 9. Development safety

| Id | Case | How to check |
|---|---|---|
| D1 | Test device IDs | registered, and removed from release |
| D2 | Test ad units | debug builds use sample units |
| D3 | No production unit in debug | the debug path never reaches a live unit |
| D4 | No invalid-traffic risk | nothing invites clicks on a live ad, including test instructions |

### 10. Networks

| Id | Case | How to check |
|---|---|---|
| N1 | Which networks are actually live | what serves, from the response info, not from the plan |
| N2 | Adapters exist for what is claimed | every claimed network has an adapter or a mediator entry |
| N3 | A network with no fill | the app carries on, and the next network or format gets its chance |

### 11. Policy

| Id | Case | How to check |
|---|---|---|
| Y1 | AdMob policy | placement and content rules from `policy-gates.md` |
| Y2 | Play data safety | the store declaration matches what the SDKs collect |
| Y3 | Accidental clicks | no layout that invites a mis-tap |
| Y4 | Families | family apps use the family treatment, not the default |

## The report

One line per case, in the order above:

```text
F2 banner | PROBLEM | High | lib/ads/admob_adapter.dart:88 | load callback never fires on iOS
P1 | PASS
C1 | PASS | iOS only
```

- `PASS` or `PROBLEM`, then the case id and the format where one applies, then a severity for a problem, then `file:line`, then one sentence.
- Severity: **Critical** means a crash, no ad ever, invalid traffic, or a policy breach. **High** means a format that does not work or a leak. **Medium** means it works with a visible defect or a wrong placement. **Low** means style, naming or a missing note.
- End with the counts, the cases not run and why, and one question: fix these now? A yes starts integration work with a plan and approval. A no closes the audit.

## What an audit does not do

- It does not fix, refactor, reformat or "while I was there" anything.
- It does not audit a project with no ads.
- It does not claim a case passed from reading alone when the case needs a device. Say "not run, needs a device" instead of guessing.
