# The optional hillclimb

Read this when the council has passed a screen and the work is big enough to be worth a measured before and after.

After the council signs off, offer `flutter-hillclimb` as an optional last stage. It is not part of delivery: the screen is already deliverable when the offer is made, and a hillclimb that goes badly cannot block it.

## What it is

`flutter-hillclimb` captures the real running screen through `adb`, and a separate chat session does blind before and after comparisons over the images. It keeps a change that wins and reverts one that loses, in reversible rounds. Entry point: `python3 <skill-dir>/scripts/hillclimb.py`, with `start` and `finish` as the subcommands that matter here.

## Ask first, and say what it needs

Ask the user before starting it. It needs the app running on a device or emulator with `adb` on PATH, and it spends his time in rounds. One message: what it would measure, how many rounds, and that it needs the app running.

- **Rounds:** ask him for the number. Default 3.
- **Criteria:** taken from the council's weakest item, never a generic list. If the Accessibility Auditor failed contrast, the criteria are contrast and the layout around it. If the Design Critic found a template tell, they are that tell. The criteria are written down before the first capture, so the blind comparison has a fixed brief.

## Skip it, and say why

Say plainly that it would be overkill, and skip it, when:

- the screen is small, or the work was a trivial edit to an existing screen;
- there is no device or emulator, or no `adb` available;
- the user does not want it. That is a complete answer, not a gap to fill.

## A revert is a proposal, never an execution

The hillclimb prints keep or revert. A revert it prints is a **proposal**: a change the council already approved is not reverted on the strength of one blind comparison. Put the proposal to the Design Lead, or to the user, with the two options, and let one of them decide.

The same holds for a keep: it does not re-open the council and it does not change a verdict.

## Reporting it

One line per round: the round number, the blind pick, and the named regressions. Then the final state and what was kept. Never report a score the script did not produce.
