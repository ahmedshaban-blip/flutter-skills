# Report

Two layers, one run. The readable layer is what a person reads. The JSON is what CI reads. Both come from the same findings, so they can never disagree.

## Verdict

| Verdict | When |
| --- | --- |
| `PASS` | No finding at any severity, and no blocked check |
| `PASS WITH NON-BLOCKING ISSUES` | Only Medium, Low and Info findings, and no blocked check |
| `BLOCKED` | No Critical or High finding, and at least one check could not run |
| `FAIL` | At least one Critical or High finding |

Blocked outranks nothing: a run with a blocked check and a Critical finding is `FAIL`, because the Critical is real and the blocked check is only unknown.

## Severity

Severity is set at the line, not by the check. The same check is Critical in one project and Info in another.

| Severity | Rule |
| --- | --- |
| Critical | A credential that grants access ships in the package, or a release build accepts plain HTTP, skips certificate validation, is debuggable, or exports a component that exposes sensitive data |
| High | A credential or personal data is stored or logged so that another app, a backup or a log reader can reach it, or a trust boundary is crossed with no check |
| Medium | The same class of defect behind a condition that makes it harder to reach, or a defence missing where the data is protected another way |
| Low | Hygiene: an unused permission, a weak setting on data that is not sensitive, a debug banner |
| Info | Context worth one line: a publishable key, a dev endpoint in a debug flavor, a defence the app does not need |

Two labels sit beside severity and are not severity: `confidence` (`verified` or `suspected`) and `reach` (`release`, `debug-only`, `unknown`). A suspected finding never counts toward the gate.

## The readable layer

In this order, and short:

1. **Verdict**, one line, plus the count of Critical, High, Medium, Low, Info and blocked.
2. **What was audited**: commit, branch, dirty state, profiles, checks run, tools present and absent, and the coverage line ("12 of about 50 checks in this version").
3. **The few things that matter**: at most seven findings. Each is four lines: what it is with severity and `file:line`; the impact in one sentence; the fix in one sentence; the three IDs (control, weakness, Top 10 tag) and the profile.
4. **Coverage**: one row per check, `pass`, `finding`, `blocked` or `skipped`, with one clause of reason. `blocked` means a tool was missing; `skipped` means an input was missing or the profile was off. `pass` means the check found nothing, which is not the same as the area being safe.
5. **Appendix**: the full finding table, then what the audit did not do, then the token cost of the run.

## JSON

Schema `flutter-security-audit/1`. Written by `scripts/scan.py`, then the agent may only change `confidence`, `severity`, `status` and `note` on a finding, and must record that it did.

```json
{
  "schema": "flutter-security-audit/1",
  "generated_at": "2026-12-29T14:00:00Z",
  "standard": {"masvs": "2.1.0", "profiles": ["MAS-L1", "MAS-L2", "MAS-R", "MAS-P"]},
  "project": {"root": ".", "commit": "abc1234", "branch": "main", "dirty": false},
  "tools": {"flutter": "absent", "gitleaks": "absent"},
  "coverage": {"checks_run": 12, "checks_total": 12, "catalogue": "partial", "missing_groups": ["crypto", "auth", "privacy"]},
  "verdict": "FAIL",
  "summary": {"critical": 1, "high": 2, "medium": 0, "low": 1, "info": 2, "blocked": 0, "skipped": 0},
  "checks": [{"id": "ST-01", "status": "finding", "reason": null}],
  "findings": [
    {
      "id": "F-001",
      "check": "ST-01",
      "title": "Service credential in Dart source",
      "severity": "Critical",
      "confidence": "verified",
      "reach": "release",
      "control": "MASVS-STORAGE-1",
      "maswe": "MASWE-0004",
      "top10": "M1",
      "profile": "MAS-L1",
      "impact": "Anyone who unpacks the APK can call the paid API on the app's account.",
      "fix": "Remove the key from the app, rotate it, and proxy the call through your backend.",
      "evidence": [{"file": "lib/core/api.dart", "line": 7, "redacted": "const apiKey = '***';"}]
    }
  ],
  "not_done": ["dynamic analysis", "traffic interception", "backend review"]
}
```

Rules the JSON keeps: `evidence` is never empty, `redacted` never holds a secret value, `checks` has one row per catalogue check, and `not_done` is always present.

## Gate

`--fail-on critical` is the default for gate mode. Exit codes:

| Code | Meaning |
| --- | --- |
| 0 | Nothing at or above the threshold |
| 1 | Threshold met |
| 2 | The audit could not run: no project, unreadable manifest, a required tool missing |
| 3 | Bad arguments |

A suspected finding never trips the gate. A blocked check with `--fail-on any` trips it, because an unknown is not a pass.

## What the appendix always says

The audit did not run the app, instrument it, intercept traffic, or test the backend. It read the project. Passing it means the 12 checks passed, not that the app is secure, and the report says that in those words rather than leaving the reader to infer it.
