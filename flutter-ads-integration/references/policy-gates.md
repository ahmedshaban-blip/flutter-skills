# Policy gates before monetizing

Read this when: the interview starts, or an app targets children or a sensitive category.

These are gates, not advice. A gate that fails means the plan stops and he hears why, before any ad code is written.

## Gate 1: audience

- Does the app target children, or is it in a store family program? A child-directed app must follow Google Play's Families policy and AdMob's family treatment. That changes the ad content rating, the consent path and the formats allowed.
- Set the age treatment on the ad request: `ageRestrictedTreatment`, and `maxAdContentRating` where it applies. Do not leave it to the SDK default for a family app.
- A mixed audience needs the treatment per user, not per app.

## Gate 2: placement

- No ad that covers content, a control, or navigation the user needs.
- No ad on a loading or splash screen, except an app open ad in the place Google documents for it.
- No ad that looks like app UI, a button, or a system dialog.
- No ad on a screen where the user is waiting for a result they asked for.
- No incentivized clicks. A reward is for watching, never for clicking.

## Gate 3: invalid traffic

- Never click a live ad, and never ask anyone to. He should test with sample units or a registered test device, and with each mediation partner's test mode on.
- A build with production units in a debug run is how accounts get flagged. This is why the test-ID rule is hard, not stylistic.

## Gate 4: consent and privacy

- Consent before ads in the markets that require it. See `consent.md`.
- The store listing's data safety and privacy answers must match what the ad SDKs actually collect. Adding four SDKs changes that answer.
- A privacy policy that names the ad networks in use.

## Gate 5: readiness

- `app-ads.txt` published, or a stated decision not to.
- Ad units created in the network's console, with the real app ID and the real package or bundle ID.
- New ad units can take up to 24 hours before they serve, so a fresh unit that returns no fill is not a code bug.

## What to do with a failed gate

Say which gate failed, what it would take to pass, and stop. Do not implement around a policy gate, and do not soften the wording to keep the task moving.
