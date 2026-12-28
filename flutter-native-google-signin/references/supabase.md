# Supabase Reference — Native Google Sign-In (`google_sign_in` v7+)

## Token exchange
Exchange both Google tokens using `gotrue`'s `signInWithIdToken`:

```dart
final res = await _client.auth.signInWithIdToken(
  provider: OAuthProvider.google,
  idToken: idToken,
  accessToken: accessToken,
);
```

- Always pass `accessToken` alongside `idToken` so tokens containing an `at_hash` claim pass validation.
- Keep `OAuthProvider.google` identical to any prior browser OAuth flow so existing users resolve via `(provider = 'google', provider_id = Google sub)` in `auth.identities` with their original `auth.users.id` UUID.
- Logout: `_client.auth.signOut()` defaults to `SignOutScope.local` (current device only — safe for multi-device sessions).

## Supabase Dashboard configuration (manual)
Path: **Authentication → Providers → Google**
1. Enable **Google**.
2. **Client IDs**: add the exact **Web OAuth 2.0 Client ID** used as `serverClientId` (and the iOS Client ID when targeting iOS).
3. **Client Secret (for OAuth)**: put the **Web Client Secret** here only (never in Flutter code).
4. **Skip nonce check**:
   - In `google_sign_in_android` v7.2+, `params.nonce` is omitted unless passed to `initialize(nonce: ...)`. Test with **Skip nonce check OFF** on Android first.
   - Enable **Skip nonce check** only if Supabase returns `400: Passed nonce and nonce in id_token should either both exist or not.` (common on iOS when the SDK embeds a nonce not exposed in plaintext), and document the relaxed replay-protection trade-off.
5. **Save**.

## Deep-link note
- Native Google Sign-In no longer depends on `nassy://login-callback/` (or equivalent custom scheme). Keep existing URL schemes untouched until confirmed no other auth provider or email link relies on them.

## `google-services.json` note
- `google_sign_in` v7+ does **not** require `google-services.json` on Android; it uses `serverClientId` directly. Only FCM / Firebase plugins read `google-services.json`.

## Existing user UUID verification (manual)
1. Record an existing Google user's `id` (UUID) and row count in Supabase **Authentication → Users**.
2. Sign out and sign in with that same Google account via Native Google Sign-In.
3. Confirm total user count did not increase, `id` UUID matches exactly, and owned records load.
