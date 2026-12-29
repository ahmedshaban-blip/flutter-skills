# Security

Read this when: secrets, storage, network, authentication, webview, logging, permissions or privacy is in scope.

Every security finding carries an OWASP category on its line, from the mobile list below, or from the API and web list when the app has a backend or a web target. The category goes after the severity: `| High | verified | OWASP M9`. The category never replaces the evidence.

## OWASP mapping

| Tag | Category | What it looks like here |
| --- | --- | --- |
| M1 | Improper credential usage | A key, token or password embedded in the app, a service credential in the client, a signing secret in the repository. |
| M2 | Inadequate supply chain security | An unpinned git or path dependency, a fork of a package, a dependency with a known advisory, a licence that blocks distribution. |
| M3 | Insecure authentication and authorization | Token refresh or logout that leaves a session alive, a client-side check standing in for a server one, a deep link that grants access. |
| M4 | Insufficient input and output validation | Deep link, URL, WebView, intent or file parameters trusted, an injected string rendered as markup. |
| M5 | Insecure communication | Plain HTTP allowed, a certificate check disabled, a pinning claim with no pin, an error mapped to a silent fallback. |
| M6 | Inadequate privacy controls | Analytics or crash payloads with personal data, ad identifiers, an ATT or consent path that does not match what is collected. |
| M7 | Insufficient binary protections | Debuggable release, symbols shipped, a release built from a debug config, secrets recoverable from the artifact. |
| M8 | Security misconfiguration | Exported components, a permissive backup rule, a debug provider, a test ad ID or a dev endpoint in a release build. |
| M9 | Insecure data storage | Tokens or personal data in plain preferences, an unencrypted database or file, a log that writes them. |
| M10 | Insufficient cryptography | A hand-rolled cipher, ECB, a fixed IV, a password hashed with a fast hash, a key derived from a constant. |

For a backend or a web target, use the OWASP API Top 10 or web Top 10 tag instead, for example `OWASP A01` for broken access control.

## Secrets, systematically

Start from `secret_candidates` in the detection output. It reports file, line and pattern, never the value. For each candidate, open the line and decide:

- A privileged credential that ships (a service key, a private key, a signing secret): Critical, and it must be rotated, not only removed.
- A public identifier that is meant to be in the client (a Firebase client config, a project id, a public analytics key): not a finding. Say so once in the coverage list so the reader knows it was seen.
- A test value in a test or example file: Info, and name the file.
- A candidate inside a lockfile, a generated file or a build output: skip it, and say which paths were skipped.

Then look for what a pattern cannot see: a key assembled from parts, a key in an asset or a JSON config, a key in a platform manifest, a secret in CI configuration, a `.env` committed, a keystore or a `google-services.json` in the tree. Use `rg -n` for the value's own shape and for the file names, and check `.gitignore` for the files that should never be committed.

## Storage

- Tokens, refresh tokens and personal data in `shared_preferences` or a plain file rather than the platform keystore.
- `flutter_secure_storage` configured with the wrong accessibility on iOS, or without a keychain group it needs.
- A database with personal data and no encryption, or encrypted with a key stored beside it.
- A log, a crash report or an analytics event carrying a token, a phone number, an email, a national id or a payment field.
- A cached response written to disk with its authorization header.

## Network

- Plain HTTP in a manifest, a network security config that allows cleartext, an ATS exception on iOS.
- A certificate or hostname check disabled, a `badCertificateCallback` that returns true.
- Certificate pinning claimed in prose with no pin in the code, or a pin that fails closed with no update path.
- Timeouts absent, so a hung request holds a screen.
- An error path that shows a raw server message or a stack trace.
- A retry that replays a non-idempotent write.

## Authentication and authorization

- A logout that clears the UI but not the token, the cache or the push registration.
- A token that expires with no refresh, or refreshes with no single-flight guard, so parallel requests each refresh.
- A session that survives a background restore, a reinstall, or a second account on the same device.
- A client check standing in for a server rule: a hidden button is not authorization.
- Biometric or device-credential gates that only hide a screen.
- A deep link or an intent that reaches an authenticated screen without a session check.

## WebView and platform surface

- `JavaScriptMode.unrestricted` with a navigation delegate that allows any host.
- A JavaScript channel that hands native capability to page content.
- A file, content or intent URI loaded into a WebView.
- Exported Android components with no permission, an activity that accepts a deep link and acts on it.
- iOS URL schemes and associated domains that are broader than the flows need.
- `allowBackup` or a backup rule that includes tokens; a data extraction rule that misses the sensitive files.

## Reporting rules

- A finding needs a source, a sink and an impact. A pattern with no reachable path is Info, and says what would make it real.
- Redact the value, keep the location. Never paste a token into the report, not even a truncated one.
- Client obfuscation and certificate pinning are not proof of security; do not present them as a fix for a server-side defect.
- A backend rule you cannot read is `unverified`, with the request that would prove it, never a guess.
