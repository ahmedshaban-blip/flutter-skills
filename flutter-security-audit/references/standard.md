# Standard

The audit cites OWASP MASVS v2.1.0 (released 18 January 2024), the current release. Source: `https://github.com/OWASP/masvs`, file `OWASP_MASVS.yaml`. The control statements below are that file's wording, shortened where a clause repeats the title.

## The 24 controls

| Control | Statement |
| --- | --- |
| MASVS-STORAGE-1 | The app securely stores sensitive data. |
| MASVS-STORAGE-2 | The app prevents leakage of sensitive data. |
| MASVS-CRYPTO-1 | The app employs current strong cryptography and uses it according to industry best practices. |
| MASVS-CRYPTO-2 | The app performs key management according to industry best practices. |
| MASVS-AUTH-1 | The app uses secure authentication and authorization protocols and follows the relevant best practices. |
| MASVS-AUTH-2 | The app performs local authentication securely according to the platform best practices. |
| MASVS-AUTH-3 | The app secures sensitive operations with additional authentication. |
| MASVS-NETWORK-1 | The app secures all network traffic according to the current best practices. |
| MASVS-NETWORK-2 | The app performs identity pinning for all remote endpoints under the developer's control. |
| MASVS-PLATFORM-1 | The app uses IPC mechanisms securely. |
| MASVS-PLATFORM-2 | The app uses WebViews securely. |
| MASVS-PLATFORM-3 | The app uses the user interface securely. |
| MASVS-CODE-1 | The app requires an up-to-date platform version. |
| MASVS-CODE-2 | The app has a mechanism for enforcing app updates. |
| MASVS-CODE-3 | The app only uses software components without known vulnerabilities. |
| MASVS-CODE-4 | The app validates and sanitizes all untrusted inputs. |
| MASVS-RESILIENCE-1 | The app validates the integrity of the platform. |
| MASVS-RESILIENCE-2 | The app implements anti-tampering mechanisms. |
| MASVS-RESILIENCE-3 | The app implements anti-static analysis mechanisms. |
| MASVS-RESILIENCE-4 | The app implements anti-dynamic analysis techniques. |
| MASVS-PRIVACY-1 | The app minimizes access to sensitive data and resources. |
| MASVS-PRIVACY-2 | The app prevents identification of the user. |
| MASVS-PRIVACY-3 | The app is transparent about data collection and usage. |
| MASVS-PRIVACY-4 | The app offers user control over their data. |

Eight groups: STORAGE 2, CRYPTO 2, AUTH 3, NETWORK 2, PLATFORM 3, CODE 4, RESILIENCE 4, PRIVACY 4.

## Profiles

MASVS has no levels of its own. The old L1, L2 and R moved into the MASTG as testing profiles, so the profile belongs to the weakness, not to the control. The audit takes a profile list and judges each check under one of these.

| Profile | Name | Attacker model | What it means here |
| --- | --- | --- | --- |
| MAS-L1 | Essential security | Other apps on the device are the adversary | A defect is real when another app, or a curious user with a file manager, can reach it |
| MAS-L2 | Advanced security | The OS cannot be trusted, and an attacker may hold the device | Plaintext at rest, weak key handling and screenshot leaks are findings |
| MAS-R | Resilient security | The user is the adversary, including reverse engineers | Obfuscation, debug artifacts, tamper signals: cost, not proof |
| MAS-P | Baseline privacy | Not attacker centric | Permissions, tracking, consent, declarations |

All four are on by default. `--profiles MAS-L1,MAS-L2` narrows the run and every check outside the list is reported as `skipped`, with the profile that would have judged it.

## Where the IDs come from

The chain is MASVS, then MASWE, then MASTG. Each MASWE entry is one concrete weakness and names the single control it breaks, for example MASWE-0004 "Sensitive Data Hardcoded in the App Package" under MASVS-STORAGE-1. Each MASTG test names its weakness. MASWE says plainly that some weaknesses have no MASTG test yet, MASWE-0004 among them, so the audit assesses them anyway and the finding says no test backs it.

The audit cites the control, the weakness, and the profile. A MASTG test ID is added where the test exists and was actually applied.

## OWASP Mobile Top 10 2024 tags

Every finding also carries one tag from the 2024 list, so a reader who thinks in that taxonomy can compare this audit with `flutter-app-audit`, which tags against the same list.

| Tag | Category |
| --- | --- |
| M1 | Improper Credential Usage |
| M2 | Inadequate Supply Chain Security |
| M3 | Insecure Authentication/Authorization |
| M4 | Insufficient Input/Output Validation |
| M5 | Insecure Communication |
| M6 | Inadequate Privacy Controls |
| M7 | Insufficient Binary Protections |
| M8 | Security Misconfiguration |
| M9 | Insecure Data Storage |
| M10 | Insufficient Cryptography |

The tag is a reading aid, never the evidence. Where the two lists point at different places for one finding, the finding says both, and the disagreement is the interesting part: it means the control and the risk list weight the defect differently.

## Reading the standard, not remembering it

The pinned copy above is what the audit cites. When a control's wording decides a judgement, read the control again from the source rather than from memory: `https://raw.githubusercontent.com/OWASP/masvs/master/OWASP_MASVS.yaml`. When that read shows a control renamed or added, the audit says so in the report and still cites the version it audited against, v2.1.0, so a later reader knows which standard was applied.

Same for the profile a weakness belongs to: read the MASWE entry at `https://mas.owasp.org/MASWE/` when the profile changes a severity. The catalogue in this skill states the profile it used, and a disagreement between that and the live page is a bug to fix, not a judgement call.
