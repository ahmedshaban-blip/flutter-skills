# Placement discovery

Read this when: Step 3, integration mode, on a project that has no ads yet.

## Cheap by design

This phase is where a token budget disappears. Keep it to one pass:

- **Inventory from the tree and the routes, never from file contents.** `rg --files lib`, the router file, `MaterialApp.routes`, go_router or auto_route declarations. A screen's name and its route are enough to classify it.
- **Skip**: tests, generated files (`*.g.dart`, `*.freezed.dart`), models, l10n, non-screen widgets, and anything outside `lib/`.
- **Open only the candidates**, at most about 40 lines each: the header, the title, and the main list or button area. **Once.** No second pass to confirm.
- **Produce the proposal from that one read.** If a screen is still ambiguous, mark it "unknown, ask" instead of reading more.
- No full-file reads, no summarising the codebase, no re-reading to double-check.

## What each screen can carry

| Screen kind | Format | Why |
|---|---|---|
| list or detail with stable space | banner | a fixed strip, out of the way of controls |
| feed or long list | native | the layout can absorb an ad-shaped item |
| end of a level, task or flow | interstitial | a natural break |
| a real thing to pay for: extra use, extra feature, a hint | rewarded | the user gets something back |
| the app entry point | app open | cold start only |

**Never on**: first run, any data-entry screen, or any screen with an operation in progress.

**Sign-up, sign-in and settings** depend on the level: a banner is allowed at Intensive and Normal when the screen has room, never over the fields or the submit button, and it must not move or get covered when the keyboard opens. At Light all three stay ad-free.

## The rules behind the table

- **Rewarded** only where there is something real to pay for. Never on a screen with nothing to unlock.
- **Interstitial** at a natural break: end of a level, after a task completes. Never at app launch, never on every tap.
- **Banner** on list or detail screens with stable space, and never over content or a control.
- **Native** in feeds and lists whose layout can absorb an ad-shaped item.
- **App open** on cold start only, with its conditions stated, and not after a quick return to the app.
- One format per screen unless there is a reason for two, and then the reason is written down.

## The proposal

A three column table, then wait:

```text
| Screen | Ad type | When it shows |
|---|---|---|
| Settings | banner | fixed at the bottom of the screen |
| Level end | interstitial | after the user finishes the level and taps Next |
| Hint | rewarded | when the user taps the hint button after running out of attempts, and the reward is the hint itself |
```

- The third column carries the real trigger for anything that is not a static banner: the user action that comes before it.
- A rewarded row names the reward, not only the format.
- Under the table, one line: the screens deliberately left without ads and the reason, so he sees they were a decision and not an omission.
- Terse on purpose. This is the approval artifact and has to read in one glance, not a report.
- **Wait for approval.** No ad code is written before he approves it, and the implementation plan in Step 5 builds on it.
