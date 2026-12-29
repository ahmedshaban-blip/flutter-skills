# The local CLI

## Check

Run `ga --version`. If that is not found, run `npx game-anything --version`. What you may claim depends
on the answer, so do this before anything else.

## Present

Use it for everything it covers: `ga init`, `ga start`, `ga next`, `ga serve`, `ga verify`, `ga export`,
every `ga art` command and the play tools. The references assume it and are followed literally.

## Install, only after a yes

Say in one line that it is missing, give the install command, and ask whether to install it. Install
only after the answer is yes.

```sh
ga_source=$(mktemp -d) &&
  git clone --depth 1 https://github.com/HKUDS/Game-Anything.git "$ga_source" &&
  bash "$ga_source/scripts/install.sh" "$(pwd -P)"
```

Node.js 20.10 or newer, npm and git are required. With a release archive instead of a clone, run
`npm install --prefix . --ignore-scripts --no-audit --no-fund <archive.tgz>` and then
`bash node_modules/game-anything/scripts/install.sh .`.

## Without it

`scripts/verify.mjs` is the verification layer: it serves the folder, opens it in headless Chromium,
runs a play script, captures screenshots and writes `verification.json`. Read [verify.md](verify.md)
first. Its cost is Node 20+ and one Playwright Chromium download, about 150 MB, installed only with a
yes.
