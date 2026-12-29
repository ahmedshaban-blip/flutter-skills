# Testing

Read this when: test adequacy is in scope, or a gate failed and needs reading.

Start from `tests` in the detection output: the files, and how many are unit, widget, golden and integration. That is the map; the judgement is which behavior has no test at its level.

## What needs a test

Map each behavior to the lowest level that can prove it:

- **Unit**: validation, a domain rule, a mapper, a Cubit transition, a formatter, a retry policy.
- **Widget**: a screen's loading, empty, error, success, disabled and long-content states, and the interaction that changes them.
- **Golden**: a visual contract worth freezing: RTL, a large text scale, both themes, a dense list row.
- **Integration**: a flow that crosses layers: login, onboarding, checkout, a deep link, a permission, a restore.

A behavior with no test at any level is a gap only when you can name the regression it would catch. Write that sentence; without it the finding is Info.

## What makes a test weak

- Asserting on a widget's internals rather than what the user sees.
- A test that passes with the feature deleted: no assertion, or an assertion on a mock's call.
- `pumpAndSettle` over a real network or a real timer, or `sleep`.
- A dependency on the wall clock, `Random` without a seed, the machine's locale or fonts.
- Order dependence: a test that only passes after another one ran.
- Golden files that were regenerated to make the suite pass, with no review of the image.
- A mock that returns what the code expects rather than what the server sends, so a mapping bug cannot fail.
- Coverage claimed from a percentage, with the critical path untested.

## Running them

Only after the lockfile resolves; `--no-pub` everywhere.

```text
flutter test --no-pub <file>       # the one that covers the change
flutter test --no-pub              # the full non-integration suite
```

Integration tests only when the flow is critical, a device is available and the target is not production. A suite that fails to compile is a gate failure, not a test result, and the report says which.

## Reading a failure

- Whether it is the change or the baseline: a failure that also fails at the recorded revision is pre-existing, and the report says so with the revision.
- A skipped test, a `@Skip`, or a platform guard: name what is skipped.
- A test that only runs on CI, or only locally.
- Flakiness: the same test failing twice in three runs is a finding about the suite, not about the feature.

## Coverage gaps that matter most

- The failure path of a payment, an auth flow or a destructive action.
- The migration path ([data.md](data.md)).
- The permission-denied and offline branches.
- A parse of a malformed or an empty response.
- The state restore after the process is killed.

## Evidence to quote

The test file that is missing and the source line it would cover, or the weak assertion itself. "No tests" without a named regression is not a finding.
