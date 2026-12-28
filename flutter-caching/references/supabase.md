# Supabase sources

Read this when the trace ends at `supabase_flutter`: `.from(...).select()`, `.rpc(...)`, `.storage`, or a realtime channel.

## There is no data cache to enable

`supabase_flutter` persists the session, not the rows. Every `.select()` is a request. So this is the one backend where you build the cache yourself, and it is a small, ordinary read-through cache.

## What to cache

The query result, as JSON, keyed by the query that produced it:

```
v1|supabase|<table>|<select>|<filters>|<order>|<range>|<userId>
```

- Normalize the filters (sorted keys) and include the range for paginated reads.
- The user id is not optional. Row level security scopes the server; it does nothing for a file on the device.
- Bump the version when the row shape or the select changes.

## Store

`hive_ce` if the project has it, `sqflite` or `drift` if the project has that. One box or table for the cache, one row per key holding the JSON and the time it was fetched. Do not add a second storage package to a project that already has one.

## Read-through flow

```dart
enum Screen { offline, onlineWithCache }

Future<void> orders(Screen promise) async {
  final key = cacheKey('orders', userId: uid, page: 0);
  final hit = await store.read(key);              // {json, at}
  if (hit != null) emit(OrdersLoaded(parse(hit.json), at: hit.at, fromCache: true));

  try {
    final rows = await supabase.from('orders').select().order('created_at');
    if (hit == null || hash(rows) != hash(hit.json)) {
      await store.write(key, rows);
      emit(OrdersLoaded(parse(rows), at: now, fromCache: false));
    }
  } catch (e) {
    if (hit != null && promise == Screen.offline) {
      emit(OrdersLoaded(parse(hit.json), at: hit.at, fromCache: true));  // normal state
    } else {
      emit(OrdersFailed(e));                    // online with cache: the ordinary error
    }
  }
}
```

The cached emit comes first and without a spinner. The second emit only happens when the payload actually changed. On an online screen the cached copy is there for speed, so a failure is the screen's normal error state, not a stale copy with a banner.

## Realtime is a stream, not a cache

`channel().onPostgresChanges(...)` delivers row changes as events. Treat an event as an update to what you already have:

- patch or remove the affected row in the cached JSON, or drop the query key and let the screen re-read,
- never re-request the whole list for every event,
- one channel per screen, unsubscribed in `dispose`,
- a stream that dies with the app is not a cache; the cache is still the stored JSON.

## Auth and sign-out

- Key on `currentUser?.id`.
- Listen to `onAuthStateChange` and clear the user-scoped keys when the session ends or the user changes.
- Do not store the session or the tokens yourself; `supabase_flutter` already does that, and duplicating it creates a second place to leak.

## Storage

- Public URLs are stable, so they cache like any other image ([media.md](media.md)).
- Signed URLs expire, so never cache the URL. Cache the bytes with a `cacheKey` of the storage path.
- A private bucket's bytes are user data: clear them on sign-out like any other user-scoped entry.

## Done when

- Every cached read carries the user id and the query shape in its key.
- The screen paints from the cache before the request finishes.
- Realtime events patch or invalidate, they do not refetch everything.
- Sign-out clears what that user cached.
