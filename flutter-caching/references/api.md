# REST and HTTP sources

Read this when the trace ends at an HTTP call: `dio`, `http`, `retrofit`, `chopper`, or a hand-written `http.get` inside a service, client or cubit.

## What to use

- `dio_cache_interceptor` (4.1.0) when the project uses Dio. It honours the directives the server already sends: `ETag`, `Last-Modified`, `Date`, `Age`, `Expires`, `max-age`, `max-stale`, `min-fresh`, `must-revalidate`, `no-cache`, `no-store`.
- `http_cache_client` (1.1.0) when the project uses the `http` package. Same directives, same stores.
- Neither, and hand-rolled ETag and TTL handling, only when the project cannot take a dependency. Then keep it in one place.

Do not present `dio_cache_plus` as the default. Mention it only when the project already depends on it.

## Stores

| Store | Use when |
| --- | --- |
| `HiveCacheStore` | the project already has `hive_ce` |
| `DriftCacheStore` | the project already has `drift` |
| `FileCacheStore` | nothing else fits; it does nothing on web |
| `MemCacheStore` | this session only, gone with the process |

One store per app, built where the Dio instance is built. Each store's own page has its constructor; the options object is the same for all of them. Show the user the package, the version and the store you intend to add, and wait for a yes before touching `pubspec.yaml`.

## Setup

```dart
final options = CacheOptions(
  store: store,
  policy: CachePolicy.request,
  hitCacheOnNetworkFailure: true,        // this is what makes an offline promise real
  hitCacheOnErrorCodes: const [500, 502, 503],
  maxStale: staleFromUser,               // only when the server sends no caching headers
  keyBuilder: (request) =>
      '${CacheOptions.defaultCacheKeyBuilder(request)}|$userId',
);

dio.interceptors.add(DioCacheInterceptor(options: options));
```

- Add it to the Dio instance the project already uses, behind the same DI registration. Not a second client for cached calls.
- `hitCacheOnNetworkFailure: true` is the difference between "cached for speed" and "works offline". Set it only when the screen's promise is offline.
- Revalidate on demand with `options.copyWith(policy: CachePolicy.refresh).toOptions()`: pull to refresh, retry buttons, and the first open after a write.
- The enum also carries force-cache and no-cache policies for the cases in between.

## What gets stored

- GET responses, body and headers. A `304` reaches the caller as the cached `200`.
- POST is not cached unless `allowPostMethod: true` and the `keyBuilder` includes the body. Do not switch it on to make a mutation feel faster.
- Sensitive payloads: set `cipher` and encrypt with the app's own scheme. Do not invent a second storage layer for them.

## Errors

- `401` and `403` are not network failures. Never serve stale for them, and clear the user's entries on sign-out.
- Keep `hitCacheOnErrorCodes` to server-side failures. Caching a 404 body under the same key as a 200 is how a screen gets stuck on "not found".
- A timeout that the interceptor reads as a network error returns the cache. Correct for an offline screen, wrong for a balance screen, so the promise decides.

## Pagination

Each page is its own key. A "load more" chain is N keys, and the merged list is not one of them unless you own the merge and its invalidation. A write drops all of them.

## Where it goes

The interceptor belongs to the transport, not the screen: one place, next to the Dio construction. The screen-level decisions stay with the screen's owner: which key, which policy, and whether a stale answer is acceptable.

## Done when

- One Dio, one interceptor, one store, registered where the project already builds its client.
- The key includes the user id and every param that changes the response.
- `hitCacheOnNetworkFailure` and `maxStale` match the screen's promise.
- The user has a path that bypasses the cache: pull to refresh, or retry.
