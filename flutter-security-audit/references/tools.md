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
| bundled `scripts/scan.py` | all 50 checks | Deterministic facts from files: manifest, plist, entitlements, gradle, proguard, pubspec, CI commands, Dart patterns | Reachability, runtime behaviour, anything inside a built binary | Nothing. Standard library, no network |
| bundled artifact scan | ST-01, ST-02 | File names and strings inside a built APK or IPA, read as a zip | Anything the compiler removed, anything encrypted | `--artifact <path>` and nothing else |
| `flutter analyze` | ST-01, ST-06, as a second opinion | Lints the project already configures, unused code, `avoid_print` when enabled | Security intent. It reports a lint, not a defect | The Flutter SDK and a resolved lockfile. Run with `--no-pub` so nothing is fetched |
| `gitleaks` | ST-01, ST-02 | Entropy and pattern scanning across the working tree, including files the Dart scan skips | Whether the secret is live, or whether it is publishable | The binary. Offline with `--no-git` |
| `osv-scanner` | CD-03 | Known advisories for the resolved versions in `pubspec.lock` | Whether the vulnerable path is reachable | The binary, and network to reach OSV |
| `apkleaks` | ST-01, on the artifact | Strings and secrets inside a built APK | Anything not in the artifact it is given | Python, a built APK, and `--artifact` |
| `semgrep` | NW-01, PL-03, ST-06 in native code | The bundled rules in `scripts/data/semgrep-native.yml` over Kotlin, Java and Swift | Dart: Semgrep's Dart support is experimental, so it never covers Dart | The binary, and the rules file which ships with the skill |

Only `osv-scanner` can block a run. The other tools add a second opinion to a check that already ran, so their absence is reported in `tools` and nothing more. The artifact scan needs no tool at all: it is the standard library reading a zip.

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
3. **Blocked, never pass.** Every check a missing tool serves is `blocked` with the tool named, not only CD-03: gitleaks, semgrep, apkleaks and `flutter analyze` too. A finding already made by the bundled scanner keeps its finding and records the missing second opinion beside it. The verdict cannot be `PASS` while anything is blocked.
4. **Check again after an install.** Run `python3 scripts/scan.py tools --root .` after every install and say what is now present and what is not. A failed install leaves its checks blocked.
5. **Network is a fact to state.** OSV needs network. gitleaks does not. When a run has no network, say which checks were affected and why.
6. **A tool is a second opinion, not the verdict.** `flutter analyze` passing says the lints passed. It says nothing about a hardcoded key.

## What the agent must never do with a tool

- Run `flutter pub get` or any install that changes the project's lockfile.
- Run a build that uploads, signs, or publishes.
- Run a tool against a production endpoint, a real credential, or a device it was not given.
- Paste a tool's raw output into the report. The report cites `file:line` and the pattern, never the secret.
