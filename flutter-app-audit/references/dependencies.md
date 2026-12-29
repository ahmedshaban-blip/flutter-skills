# Dependencies

Read this when: dependency security, outdated packages, licences, or git and path dependencies are in scope.

Start from `dependencies` in the detection output: every direct dependency with the constraint the manifest declares, whether it is a dev dependency, and whether it comes from pub, git or a path. Then read `pubspec.lock` for the resolved version, which is what actually ships.

## Advisories

For each direct dependency, and for each transitive package that handles parsing, crypto, auth, images or a network protocol, check the resolved version against a public advisory source: the GitHub Advisory Database for the package's repository, or OSV. A finding carries:

- the package and resolved version,
- the advisory identifier and its affected range,
- the version that fixes it, if one exists,
- whether the vulnerable code is reachable from this app, and the path that reaches it.

An advisory in a package the app imports but whose vulnerable function is never called is Medium at most, and says so. A reachable remote-code or auth advisory is High or Critical.

## Outdated and abandoned

- A dependency pinned to a major version several releases behind, where the newer major fixes a defect the app hits.
- A package whose last publish is years old, with open issues on the code path used here.
- A dependency declared but never imported: `rg -n "package:<name>/" lib`.
- Two packages that do the same job (two HTTP clients, two storage layers, two state managers), which doubles the surface for no gain.
- An SDK constraint that blocks a security fix in the Flutter SDK.

`flutter pub outdated` resolves dependencies and can rewrite tool state. Run it only when the project already resolves and the audit is allowed to run it; otherwise mark it `unverified` and read the constraints instead.

## Sources that need review

- A `git:` dependency with no tag or commit, so the build is not reproducible.
- A `path:` dependency pointing outside the repository, or at a folder that is not in the workspace.
- A fork of a popular package, with no note of what it changes.
- A `dependency_overrides` entry, which hides a conflict rather than resolving it.
- A package with a native component that brings its own permissions or SDK requirements.

## Licences

- A copyleft licence (GPL, AGPL, LGPL in a static link) in a closed-source app: a legal blocker, and the report says which package and which licence.
- A package with no licence file, or a licence that contradicts its pub.dev metadata.
- An attribution requirement the app does not meet: a notices screen that is missing or empty.
- A font or an asset with a licence that forbids embedding or requires a credit.

Quote the licence file's own line, and name the package. Do not give legal advice; state the requirement and the risk.

## Evidence to quote

The `pubspec.yaml` line and the `pubspec.lock` entry for one package, the advisory's identifier and range, the licence file's first line. One line each is enough.
