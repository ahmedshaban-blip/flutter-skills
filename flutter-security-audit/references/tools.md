# Tools

The bundled scanner needs nothing. Every external tool is optional, and a check that needs one is `blocked` until it is installed with a yes.

## Step 1, detection

```bash
python3 scripts/scan.py tools --root .
```

It reports, per tool: whether it is on `PATH`, which checks it serves, what it adds, and the install command. It never installs anything. Print the missing list, ask once, and stop.

## What each tool adds, and what it cannot see

| Tool | Serves | Adds | Cannot see | Needs |
| --- | --- | --- | --- | --- |
| bundled `scripts/scan.py` | all 12 Phase 1 checks | Deterministic facts from files: manifest, plist, gradle, proguard, pubspec, CI commands, Dart patterns | Reachability, runtime behaviour, anything inside a built binary | Nothing. Standard library, no network |
| `flutter analyze` | ST-01, ST-06, as a second opinion | Lints the project already configures, unused code, `avoid_print` when enabled | Security intent. It reports a lint, not a defect | The Flutter SDK and a resolved lockfile. Run with `--no-pub` so nothing is fetched |
| `gitleaks` | ST-01, ST-02 | Entropy and pattern scanning across the working tree, including files the Dart scan skips | Whether the secret is live, or whether it is publishable | The binary, and a config if the project has one. Offline when run with `--no-git` |
| `osv-scanner` | Phase 2 dependency checks | Known advisories for the resolved versions in `pubspec.lock` | Whether the vulnerable path is reachable | The binary, and network to reach OSV |
| `apkleaks` | Phase 2 artifact checks | Strings and secrets inside a built APK | Anything not in the artifact it is given | Python, a built APK, and the tool's own dependencies |
| `semgrep` | Phase 2 native and config rules | Rules over Kotlin, Swift and config files | Dart: Semgrep's Dart support is experimental, so it is never presented as Dart coverage | The binary, and network unless the rules are local |

## Install commands

Print these, do not run them. The tool's own page is the authority, and the agent checks it before running anything.

| Tool | Command | Page |
| --- | --- | --- |
| `flutter` | Install the Flutter SDK, then `flutter --version` | `https://docs.flutter.dev/get-started/install` |
| `gitleaks` | `brew install gitleaks`, or a release binary on `PATH` | `https://github.com/gitleaks/gitleaks` |
| `osv-scanner` | `brew install osv-scanner`, or `go install github.com/google/osv-scanner/v2/cmd/osv-scanner@latest` | `https://google.github.io/osv-scanner/` |
| `apkleaks` | `pipx install apkleaks` | `https://github.com/dwisiswant0/apkleaks` |
| `semgrep` | `pipx install semgrep` | `https://semgrep.dev/docs/getting-started/` |

## Rules

1. **Ask once, then wait.** "These three are missing: gitleaks, osv-scanner, apkleaks. Install them?" Nothing is installed before the answer.
2. **Per run, not permanent.** An install is for this audit. Do not add a tool to the project's dependencies, its CI, or its docs.
3. **Blocked, never pass.** A check whose tool is absent is `blocked` with the tool named. The report says the check did not run, and the verdict cannot be `PASS`.
4. **Network is a fact to state.** OSV needs network. gitleaks does not. When a run has no network, say which checks were affected and why.
5. **A tool is a second opinion, not the verdict.** `flutter analyze` passing says the lints passed. It says nothing about a hardcoded key.

## What the agent must never do with a tool

- Run `flutter pub get` or any install that changes the project's lockfile.
- Run a build that uploads, signs, or publishes.
- Run a tool against a production endpoint, a real credential, or a device it was not given.
- Paste a tool's raw output into the report. The report cites `file:line` and the pattern, never the secret.
