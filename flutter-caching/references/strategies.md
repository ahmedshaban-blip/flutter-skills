# Cache strategies

Read this when the verdict and the promise are settled (see [decisions.md](decisions.md)) and you need the policy behind them: which strategy, how fresh, how it is invalidated, how big it may grow, what the key looks like, what must be encrypted, and which tests prove it.

## The four strategies

| Strategy | First paint | Refresh | Fits | What it costs |
| --- | --- | --- | --- | --- |
| Cache-first, revalidate in background (stale-while-revalidate) | cached copy, no spinner | silent, after paint | feeds, catalogues, profiles, detail screens | the screen can show a value that is a minute old |
| Network-first with cache fallback | network, spinner while it waits | on every open | balances, order status, availability, anything where an old number is a lie | slow first paint on a bad network |
| Cache-only, writes queued | cached copy | never, until a write syncs | work apps, tickets, boarding passes, notes | it is a sync layer, not a cache: conflict rules, ids, retries |
| Network-only with prefetch | network | prefetch ahead of the user | search, live prices | no offline at all |

Default to cache-first with background revalidation. Move to network-first only when showing yesterday's number as if it were today's would be wrong. Offer cache-only only when the user says the screen must work offline, and say plainly that queued writes are a separate job.

On an online screen the cache is speed, nothing else: the cached copy paints, the network result replaces it when it arrives, and a failure shows the app's ordinary error state. No marked stale copy, no "showing old data" banner.

## Cache types to offer

The vocabulary you recommend from, once the trace is done. The first two are the promise, asked in step 0; the rest ride on top of it.

| Type | Watch out |
| --- | --- |
| offline | the last copy is normal state; edits need the write queue, which is out of scope here |
| online for speed | never a stale marker and never a fallback copy: a failure is the ordinary error |
| prefetch | cap it: one screen ahead, a handful of images |
| single flight | drop the in-flight entry on error, so a retry can start |
| negative cache | anything that can appear later must invalidate it, or the user sees "not found" for a row that now exists |
| pagination | a write invalidates every page, not one |
| shared entity | invalidation has to reach every screen reading it |
| computed | invalidate on any source change, or it drifts silently |

- Single flight and prefetch go on almost every screen: one stops two requests racing on the same key, the other stops the same bytes being fetched twice. Say that when you offer them.
- Implement exactly the picks. A type he did not pick is not added because it was easy, and one he picked is not dropped because it looked hard.
- The offline write queue is not in this pass. If a pick needs it, say so and scope it on its own.

## Freshness

There is no default, and this file does not carry one. The number comes from the user, per screen, and per content type when the screen mixes.

Ask with the content in hand, and offer two or three concrete choices: "the order list: refresh on every open, every minute, or only when the user pulls?" The answer is the TTL. If the user says "never", the entry lives until it is evicted or invalidated by a write.

The number cannot override either of these:
- A validator the server already sends (`ETag`, `Cache-Control`, `Expires`) beats a number you invented. If the user wants a longer life than the server allows, that is a deliberate exception; say so.
- Money, order state and availability get revalidated on open whatever the TTL says, because a stale answer there is a wrong answer.

## Invalidation on write

- After a successful write, drop or rewrite the keys it touched: the item key, and every list key that contained that item.
- If the write returns the new object, write it into the item key instead of deleting it. One less request.
- Bump a schema version in the key when the model changes (`v2|...`), so a new build never reads old JSON into a new type.
- Do not clear everything on every write. That is the cache switched off with extra steps.
- Collapse bursts: a bulk edit is one invalidation, not one per row.

## Eviction and size

- LRU is the mechanism. The budget and the eviction order are the user's.
- Measure first, then ask two questions with those numbers attached: where the ceiling sits ("at the current rate this reaches about N entries or M bytes; where should it stop?"), and what goes first when it is reached ("the oldest screens, the biggest images, or everything not opened this week?").
- Never quote a cap from memory. A round number you picked is a decision you took from him.
- Clear user-scoped entries on sign-out regardless of the budget, and add a "clear cache" action if the app has a settings screen.
- Print the measured size in debug, so the budget stays a number rather than a hope.

## Keys

```
<schemaVersion>|<backend>|<resource>|<normalized params>|<userId>
```

- Sort the params, and drop the volatile ones: timestamps, request ids, cache busters.
- Include the locale when the payload is localized, and the page or offset for paginated lists. One key per page.
- Include the user id even when the backend already scopes the query with RLS or security rules. The server is scoped, the disk is not.

## Per-user isolation

- The key carries the user, sign-out clears the user's entries, and the store is rebuilt for the next account.
- Never share one store between two accounts on the same device, and never keep a session's cache after logout "to save a request".
- A cache that survives a sign-out is a data leak with a performance benefit.

## Sensitive data

Classify first, encrypt always, and let the user correct the classification. Signals to look for:

| Class | What to look for |
| --- | --- |
| Credentials | token, refresh token, session, cookie, api key, password |
| Payment | card, iban, cvv, invoice, transaction, a price tied to a buyer |
| Personal records | name with email, phone or address in one object; profile, KYC, ID document |
| Messages | chat, thread, message body, attachments |
| Health | diagnosis, medication, appointment, vitals |
| Location | coordinates, address history, trips |

Say what you classified and why, in one short list, and ask the user to confirm or correct it. Then encrypt all of it. This is not a per-screen choice, and there is no "leave it unencrypted for speed" option.

- `hive_ce`: `HiveAesCipher` with a 32-byte key held in `flutter_secure_storage`, not in the box.
- `sqflite` / `drift`: no encryption built in; use the encrypted variant the project can take, or encrypt the payload before it is written.
- `shared_preferences`: not encrypted. A sensitive small value belongs in secure storage, not here.
- REST: `dio_cache_interceptor` encrypts body and headers through its `cipher` option.
- Firestore: its local cache is the SDK's. Do not copy sensitive documents into a second store, and clear persistence on sign-out.
- Supabase: the cache is yours, so the encryption is yours.

The list the user corrected is the one that holds. Keep it in the report.

## ETag and If-None-Match

- For REST, this is the interceptor's job; do not hand-roll it (see [api.md](api.md)).
- For anything else: store the validator beside the body, send it back as `If-None-Match`, and treat `304` as "keep the body, refresh the timestamp". `Last-Modified` works the same way.

## Single flight

Two widgets opening the same key must share one request.

```dart
final _inFlight = <String, Future<Feed>>{};

Future<Feed> load(String key) =>
    _inFlight[key] ??= _fetch(key).whenComplete(() => _inFlight.remove(key));
```

Ignore the result when the owner is disposed, and drop the in-flight entry on error so a retry is possible.

## Compare before you write

If the new payload equals the cached one, skip the write and skip the second emit. The rebuild is the cost, not the write. Compare a hash of the encoded JSON rather than deep equality of models.

## Tests

Write them in the project's own setup and naming, with the transport faked rather than the cache:

1. Hit: a stored payload renders with no request.
2. Miss: an empty cache fetches, renders, and stores.
3. Failure with a cache: an offline screen renders the last copy with its timestamp; an online screen shows the ordinary error state.
4. Failure without a cache: the error state, and no hang.

Fake the data source or the HTTP adapter and a fixed clock, not the class under test. A cache test that needs a network is a flaky test.

## Seeing it work

- One line per cache read, no package: `debugPrint('cache ${hit ? 'hit' : 'miss'} $key')` behind `kDebugMode` or an `assert`, so a debug run shows what happened and release ships no noise.
- TTL tests never sleep. Use the project's own time control (fake_async, a clock interface, or an injected `DateTime Function() now`), advance it, and assert that the entry expires.

## Offline writes are not a cache

Queued writes need stable client ids, a conflict rule (server wins, client wins, or merge), retries with backoff, and a screen that shows what is pending. If the user asks for that, say it is a sync layer, scope it on its own, and do not smuggle it into this task.
