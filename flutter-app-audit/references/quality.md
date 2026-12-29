# Maintainability and code quality

Read this when: maintainability or code quality is in scope, which is every full audit.

These two dimensions are scored separately. Maintainability is whether the code can be changed safely later. Code quality is whether the code is clean now. Each finding needs a detection method and a number or a location, never an impression.

## Maintainability

- **Modularity**: a feature that reaches into another feature's internals (`rg -n "features/<other>" lib`), a widget that builds a repository, a package boundary with no public surface. Evidence: the import line.
- **Size**: files and classes past the project's own limit, or past a limit the project states. The detection output gives the largest files; name the count over the limit and the worst three.
- **Coupling**: a change that would touch many files. Pick one behavior and count the files that would change; that count is the evidence.
- **Duplication of structure**: the same screen shape built twice with small differences.
- **Naming**: a name that lies (a `Service` that is a widget, a `Manager` with one method), and the cost in one sentence.
- **Documentation**: a public API, a non-obvious migration or a platform workaround with no comment; a README that describes an older structure; a comment that contradicts the code.
- **Testability**: a class that cannot be constructed without a device, a network or a global, so it cannot be tested.
- **Ease of future change**: a value hardcoded in many places that the next feature will need in one (a color, a timeout, a route, a limit), with the count of places.

## Code quality, with a method each

- **Code smells**: long methods and god classes from the detection output's largest files and the analyzer; a method over the project's stated limit, named with its line count.
- **Duplication**: identical blocks across files. Use the detection output's duplicate blocks, which hash consecutive non-trivial lines; confirm each by reading one copy, and report the count of files, not the line count alone.
- **Dead code**: `unused_element`, `unused_field`, `unused_import` from `flutter analyze`; files the detection output lists as unreferenced; a package declared and never imported; a flag that is always true; a commented-out block left in.
- **Inconsistent style**: the format gate's diff, an analyzer rule disabled per file, two patterns for the same job in the same layer (two HTTP clients, two error types, two date formats).
- **Anti-patterns**: `setState` for app state, business logic in a widget's `build`, a `try/catch` that swallows, a `dynamic` at a boundary, a mutable global, a singleton holding user data, string keys instead of a typed route, `print` in library code.
- **Error handling**: a catch that returns a default, an empty catch, an error shown as a generic message where the cause matters.
- **Comments as evidence of a smell**: a comment explaining what a block does rather than why, a TODO older than the release it shipped in, a workaround with no issue reference.

## Rules

- A code-quality finding is at most Medium, and usually Low: it is the dimension where "the user cannot feel it" is the definition of the label. It still needs `file:line`.
- Never recommend a rewrite for style. Recommend the smallest change that removes the risk, and say which risk.
- A pattern the project applies consistently is not a finding, even when you would choose otherwise. Name the project's own convention and judge against it.
- Count, do not estimate: the number of files, the line count, the number of call sites. The score's deductions come from these findings, so an inflated list distorts the number.
