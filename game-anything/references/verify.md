# Verify a build without the CLI

`scripts/verify.mjs` is our own verification layer for the case where the local `ga` CLI is not
installed. It does what the first honest question needs: it opens the game in a real browser, plays
it, and says what happened. It is not a replacement for `ga verify`.

## The rule

A game is not called verified, tested or working unless `ga verify` or `scripts/verify.mjs` ran on
that build and passed. Nothing else counts: not a careful reading, not "it should work", not a
screenshot of a chat. If neither ran, say **Not verified** and name the command that would settle it.

## When to run it

- Before handing a playable to anyone.
- After any change to the game's rules, its input handling or its win condition.
- When a build "works" on the author's word and nobody has opened it.
- Not instead of `ga verify` when the CLI is present. Then run `ga verify`.

## Install

Node 20 or newer, then one Playwright Chromium build (about 150 MB). Ask before downloading.

```sh
npm install --no-save playwright && npx playwright install chromium
```

## Run

```sh
node scripts/verify.mjs <game-dir> [--play play.json] [--entry index.html] [--out qa] [--json] [--headed]
```

It serves the folder on a loopback port, opens `<entry>` in headless Chromium at 1280x800, records
console errors, page errors, failed requests and any request that leaves the folder, runs the play
script, then writes `qa/verification.json` and `qa/screenshots/`.

Exit codes: `0` every check passed, `1` a check failed, `2` the verifier could not run.

## The play script

Write `play.json` from the game's own rules, not from its code. It is the part that makes the run
mean something: the steps that reach the win state, and the probes that show the taught rule is
really in the game.

```json
{
  "version": 1,
  "viewport": { "width": 1280, "height": 800 },
  "ready": "window.game && window.game.ready === true",
  "steps": [
    { "id": "pick-first", "key": " ", "expect": { "eval": "window.game.score", "equals": 1 } },
    { "id": "move-right", "key": "ArrowRight" },
    { "id": "pick-second", "key": " ", "expect": { "eval": "window.game.score", "equals": 2 } }
  ],
  "win": { "expression": "window.game.state === 'won'", "timeoutMs": 60000 },
  "mechanic": [
    {
      "id": "out-of-order-pick-costs-a-life",
      "why": "picking out of order must cost a life, or the taught rule is not in the game",
      "do": [{ "reload": true }, { "key": "ArrowRight" }, { "key": " " }],
      "expect": { "eval": "window.game.lives", "equals": 2 }
    }
  ]
}
```

Actions: `click` (CSS selector), `clickText`, `key` or `press` with optional `holdMs`, `type`
(`{selector, text}`), `wait` (ms), `eval`, `reload`. A step's `expect` compares the `eval` result or
the action's return value; `equals`, `notEquals`, `includes`, `matches`, `truthy`, `gt`, `gte`, `lt`,
`lte`.

An interactive step with no `expect` passes only if the page visibly changed. Text or canvas pixels
moving between the two frames is the signal; identical frames fail the step.

Order: steps, then the win check, then the mechanic probes. A probe that needs a fresh game starts
with `{ "reload": true }`.

## How to read the report

`qa/verification.json` uses the CLI's shape: `version`, `game`, `at`, `scope`, `status`, `suites`,
`notVerified`, `qualifications`, plus `checks`, `screenshots` and `buildDigest`.

- `status`: `PASS` only when every check passed. `FAIL` if any failed. `BLOCKED` if something needed
  was missing (no play script, no win condition, no Playwright).
- `suites`: `packageSafety`, `launch`, `render`, `input`, `play`, `mechanic`, `console`, `network`.
- `checks`: one entry per check with `id`, `status` (`PASS`, `FAIL`, `BLOCKED`), a one-line `summary`,
  `details` and the `evidence` screenshot paths.
- `screenshots`: every capture, in order, with its path and size.
- `notVerified`: what this run did not establish. Keep it in the hand-over.

Screenshots: `01-start` at first paint, `02-loaded` after load and settle, then one per interaction,
plus the win frame and each probe frame. Open them. A green report over a blank or broken-looking
screen is still a broken game.

## What it proves

- The entry loads and the page runs without console or page errors.
- Nothing is requested from outside the folder, so the game is self-contained.
- The declared input produces a visible change.
- The win state is reachable by the scripted route.
- The named rule probes answer as designed.

## What it cannot prove

- Fun, fairness, difficulty, pacing, or whether a newcomer understands it.
- That the game teaches anything. Rule behaviour is not learning; that needs measured play.
- Art quality, layout on real devices, touch behaviour, audio, long sessions, memory, frame rate.
- Any route the script did not take, and any state it did not assert. A passing script is a floor.
- That the win condition is the right one, or that the probes test the concept rather than a
  coincidence.

Say which of these were not checked. Never upgrade "the checks passed" into "the game works".

## When neither can run

The ladder is `ga verify`, then this script, then an honest record. If the CLI is not installed or its
run fails, run `scripts/verify.mjs`. If this cannot run either, because Node 20+ is missing, no browser
is available, the Chromium download has no network, or it times out, do not stop the round: design,
build, review by eye and deliver as normal.

The claim changes. The build is **NOT VERIFIED**, never verified, tested or working, and the final
report carries one line with the reason and the exact command that would settle it. Record it so the
next round inherits it:

```sh
python3 scripts/verify_status.py --reason "no browser in this environment" \
  --command "node scripts/verify.mjs game" --tried "ga verify" --tried "scripts/verify.mjs"
```

It writes `qa/not-verified.json` with `status`, `reason`, `would_settle_it` and `tried`, and it refuses
to write without a reason and a command. A run that leaves neither `verification.json` nor this file has
no record that verification was attempted, which is the one outcome that is not allowed.
