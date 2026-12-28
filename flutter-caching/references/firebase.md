# Firebase sources

Read this when the trace ends at `cloud_firestore`, `firebase_database` or `firebase_storage`.

## Firestore already has the cache

Offline persistence is on by default on Android and Apple, and off by default on web, where it has to be turned on: `FirebaseFirestore.instance.settings = Settings(persistenceEnabled: true)` on the Flutter side, or `persistentLocalCache` through the modular web API. The SDK keeps the documents the app uses, serves reads from that copy, queues writes while offline and syncs them when the network returns. Multiple writes to the same document resolve last-write-wins.

So the work is to use it, not to build beside it:

- Read with `snapshots()`. The first emission comes from the cache, which is the instant paint; later ones come from the server. `includeMetadataChanges: true` gives you the metadata changes too.
- `snapshot.metadata.isFromCache` tells the screen whether it is showing cached data. Use it for the "as of" line on an offline screen, and to stay quiet on an online one.
- One-shot reads that must not hit the network use `Source.cache`; reads that must be current use `Source.server`.
- Writes go through the same API. Do not add a write queue on top: the SDK already has one, and a second queue creates two truths.

Do not mirror Firestore documents into Hive, sqflite or shared_preferences. Two caches with two freshness stories is the most common way this goes wrong.

## Web specifics

- Persistence is opt-in, and the cache is not cleared between sessions. If the app can hold sensitive data, ask before enabling it on a shared device.
- The persistent cache has a size setting; check the SDK's current option name in the version the project uses rather than assuming it.

## Realtime Database

`onValue` emits the cached value first when the node is kept synced: call `keepSynced(true)` on the paths the screen reads, and let the SDK do the rest.

## Storage

`firebase_storage` has no offline cache. Images and files from it are a [media.md](media.md) job: pass the download URL to `cached_network_image` with a `cacheKey` of the storage path, so a rotated token does not refetch the same bytes.

## Sign-out

Rules and security rules protect the server, not the disk. On sign-out, call `terminate()` and then `clearPersistence()` so the next account on the device cannot read the previous one's documents. Do it once, at sign-out, not on every launch.

## When a storage package is still needed

- A value the SDK does not hold: a total computed in a Cloud Function, or an aggregate the screen calculates.
- A payload fetched over HTTP, including a callable function's REST endpoint. That is `api.md`, not Firebase.
- A document the app must keep after the user signs out. Rare, and a privacy decision before it is a caching one.

## Done when

- No new cache sits next to Firestore's own persistence.
- The screen can tell a cached emission from a live one.
- Sign-out clears persistence.
- Anything from Storage goes through `media.md`.
