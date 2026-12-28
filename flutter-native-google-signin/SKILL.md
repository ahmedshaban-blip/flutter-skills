---
name: flutter-native-google-signin
description: Implement or migrate Native Google Sign-In (`google_sign_in` v7+) in Flutter apps. Use when integrating Google login with Supabase (`signInWithIdToken`), integrating Google login with Firebase Auth (`signInWithCredential`), migrating from browser OAuth to native account picker, or troubleshooting Android `[16] Account reauth failed` and SHA-1 mismatches.
---

# Flutter Native Google Sign-In

Implement production-ready Native Google Sign-In using `google_sign_in` v7+ (singleton Credential Manager / GIDSignIn API). Preserve existing auth architecture, user UUIDs, and unrelated auth providers.

## Workflow

### 1. Inspect project first
Collect these facts before editing:
- **Backend**: Supabase (`supabase_flutter`), Firebase (`firebase_auth`), or both.
- **Android**: `applicationId` in `android/app/build.gradle(.kts)`, signing config (`android/key.properties`), `android/app/google-services.json` presence, existing `AndroidManifest.xml` intent filters.
- **iOS**: `PRODUCT_BUNDLE_IDENTIFIER` and `IPHONEOS_DEPLOYMENT_TARGET` in `ios/Runner.xcodeproj/project.pbxproj`, existing `CFBundleURLTypes` in `ios/Runner/Info.plist`.
- **Auth layer**: existing repository, Cubit/Bloc/Notifier, DI wiring, auth-gate navigation listener, `LoginScreen` lifecycle hooks, and any existing `signInWithOAuth` / deep-link redirect.
- **Done when**: backend type, package name, bundle ID, existing auth flow, and any lifecycle redirect hooks are listed.

### 2. Extract SHA-1 & SHA-256 fingerprints
Run `keytool` against the local keystores without printing keystore passwords:
- **Debug keystore**: `%USERPROFILE%\.android\debug.keystore` (Windows) or `~/.android/debug.keystore` (macOS/Linux), alias `androiddebugkey`, pass `android`.
- **Release keystore**: path and alias from `android/key.properties`.
- **Play App Signing**: remind user to copy the **active** Play Store SHA-1 from **Google Play Console → App integrity → App signing** (`توقيع التطبيق`):
  - If there are **no previous keys** (no Key Rotation): copy **Classical key → SHA-1** (`مفتاح كلاسيكي ← الملف المرجعي لشهادة SHA-1`), ignoring the experimental post-quantum cryptography key.
  - If **Previous app signing keys** (`مفاتيح توقيع التطبيق السابقة` / Key Rotation) exists, the top Classical button may show an **older** key. Tell the user this exact 3-step check:
    1. Read the active `sha256_cert_fingerprints` value in **Digital Asset Links JSON** at the bottom of the App signing page.
    2. Click **Copy all certificate fingerprints** (`نسخ جميع الملفات المرجعية للشهادات`) and find which position (1st, 2nd, 3rd…) matches that `SHA-256`.
    3. Take the `SHA-1` at the **same position** from the `SHA-1` line — that is the real active key.
  - **100% fallback after installing from Play Store**: `adb shell pm path <package_name>` → `adb pull <base.apk>` → `apksigner verify --print-certs base.apk` (`Signer #1 certificate SHA-1 digest`).
- **Done when**: Debug and Release SHA-1 (and SHA-256) are extracted and reported.

### 3. Load backend reference
- For **Supabase** projects, read [`references/supabase.md`](references/supabase.md).
- For **Firebase Auth** projects, read [`references/firebase.md`](references/firebase.md).

### 4. Ask user only for missing external values
Request clearly from Google Cloud Console (never invent IDs):
- **Web OAuth 2.0 Client ID** (used as `serverClientId` on Android and iOS).
- **Android OAuth 2.0 Client** confirmation: separate client for **Debug SHA-1**, **Release SHA-1**, and **Play App Signing SHA-1** (all with exact `applicationId`). Note: Android Client ID is NOT passed in Flutter code.
- **iOS OAuth 2.0 Client ID** (only when targeting iOS; also add `GIDClientID` + reversed URL scheme in `ios/Runner/Info.plist`).
- **Security rule**: keep any **Web Client Secret** exclusively in the backend dashboard (Supabase); never add it to Flutter code or git. If pasted in chat, advise rotating it.

### 5. Implement `google_sign_in` v7+ safely
Check the resolved version in `pubspec.lock` after `flutter pub add google_sign_in` before coding. For v7+:
- Initialize **once** (single-flight future) using `GoogleSignIn.instance.initialize(clientId: iosClientIdOrNullOnAndroid, serverClientId: webClientId)`.
- Guard against Web: only pass `clientId` on iOS (`!kIsWeb && defaultTargetPlatform == TargetPlatform.iOS && iosClientId.isNotEmpty`).
- Call `account = await GoogleSignIn.instance.authenticate()`.
- Check `idToken = account.authentication.idToken` (throw explicit typed error if null/empty).
- Fetch `accessToken` via `account.authorizationClient.authorizationForScopes(scopes) ?? await account.authorizationClient.authorizeScopes(scopes)` using `['email', 'profile', 'openid']` (throw explicit typed error if empty).
- Map `GoogleSignInExceptionCode.canceled` in **both** `authenticate()` and `authorizeScopes()` to a clean cancel return (`null`), never an error SnackBar.
- Log `code` and `description` via `debugPrint` in `kDebugMode` only (never log tokens or secrets).
- Prevent duplicate taps in the controller (`if (state is AuthLoading) return;`).
- On logout, call `GoogleSignIn.instance.signOut()` best-effort (never `disconnect()`, which revokes OAuth grants) before backend sign-out.

### 6. Guard against the 3 common pitfalls
1. **Browser redirect lifecycle hook**: remove `WidgetsBindingObserver` / `checkSessionAfterRedirect()` calls on `AppLifecycleState.resumed` in `LoginScreen` — closing the native Google sheet resumes the Activity *before* token exchange completes and wipes `AuthLoading`.
2. **Auth-gate eviction on cancel**: in the root auth listener, run `navigator.popUntil((r) => r.isFirst)` on `AuthUnauthenticated` **only** when transitioning from `AuthAuthenticated` (real logout), never from `AuthLoading` (user canceled Google picker).
3. **`[16] Account reauth failed.` on Android**: almost always means the build's signing **SHA-1** (Debug vs Release) is missing from Google Cloud Console Android OAuth Clients, or the Google account is missing from **Test users** on an unpublished OAuth consent screen, or another Google Cloud project holds a conflicting Android client for the same package + SHA-1.

### 7. Verify & deliver checklist
- Add/update unit tests covering: missing Web Client ID config, success, user cancellation (no failure state), error mapping, duplicate-call guard, and logout fallback.
- Run `dart format <edited-files>`, `flutter analyze <edited-files>`, and focused auth tests.
- Report clearly what was verified in tests vs what still requires physical-device testing (never claim device auth passed without running it on a device).
- For **Google Play Store releases**, remind the user to:
  1. Register a third Android OAuth Client (`<App> Play Store`) using the **Classical key → SHA-1** from Play Console App Signing (`مفتاح كلاسيكي ← الملف المرجعي لشهادة SHA-1`), ignoring the experimental post-quantum key.
  2. Switch **Google Auth Platform → Audience** from **Testing** to **In production** (otherwise only Test users can sign in).
  3. Test sign-in from the **Internal testing** track on a real device 5–15 minutes after adding the Play App Signing SHA-1.
