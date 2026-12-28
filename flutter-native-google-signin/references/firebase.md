# Firebase Auth Reference — Native Google Sign-In (`google_sign_in` v7+)

## Token exchange
Exchange the Google tokens with `firebase_auth` via `GoogleAuthProvider.credential`:

```dart
final credential = GoogleAuthProvider.credential(
  accessToken: accessToken,
  idToken: idToken,
);
final userCredential = await FirebaseAuth.instance.signInWithCredential(credential);
```

- Pass both `accessToken` and `idToken` from `google_sign_in` v7+ (`authenticate()` + `authorizationClient`).
- Existing Firebase Google users map to the same Firebase `uid` automatically when using the same Firebase project and Google OAuth configuration.
- On logout: call `GoogleSignIn.instance.signOut()` best-effort (never `disconnect()`) followed by `FirebaseAuth.instance.signOut()`.

## Firebase Console & Google Cloud configuration (manual)
1. **Firebase Console → Authentication → Sign-in method → Google**:
   - Enable **Google**.
   - Select a **Project support email** and save.
2. **Firebase Console → Project Settings → Your Android app**:
   - Confirm exact `applicationId`.
   - Add **all** signing fingerprints: **Debug SHA-1 & SHA-256**, **Release SHA-1 & SHA-256**, and **Play App Signing SHA-1 & SHA-256** (if using Play Store).
   - Download the updated `google-services.json` into `android/app/google-services.json`.
   - Firebase automatically creates/updates the corresponding OAuth 2.0 Web and Android clients in the linked Google Cloud project.
3. **Firebase Console → Project Settings → Your iOS app** (when targeting iOS):
   - Confirm exact `PRODUCT_BUNDLE_IDENTIFIER`.
   - Download `GoogleService-Info.plist` into `ios/Runner/`.
   - Add the `REVERSED_CLIENT_ID` from `GoogleService-Info.plist` as a `CFBundleURLSchemes` entry in `ios/Runner/Info.plist` (preserving existing URL schemes).
4. **Web Client ID (`serverClientId`)**:
   - Use the **Web client (auto created by Google Service)** ID from `oauth_client` with `client_type: 3` in `google-services.json` (or from Google Cloud Console → Clients).

## Verification (manual)
1. Test on a physical device with both Debug and Release builds.
2. Confirm the signed-in user appears in **Firebase Console → Authentication → Users** with provider `google.com`.
3. If an existing account exists, confirm the Firebase `uid` is unchanged and no duplicate account is created.
