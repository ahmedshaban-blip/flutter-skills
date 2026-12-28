# Images and files

Read this when the screen shows network images, avatars, thumbnails, PDFs, audio or video, or when the user wants only the images cached.

## Two caches, and they are different

| Cache | Where | Lifetime | Default size |
| --- | --- | --- | --- |
| Flutter `ImageCache` | memory, decoded bitmaps | dies with the process | a fixed entry count and byte ceiling the framework sets, LRU, adjustable with `maximumSize` and `maximumSizeBytes` |
| `flutter_cache_manager` | disk, raw bytes | until stale or evicted | set by `stalePeriod` and `maxNrOfCacheObjects` |

The memory cache makes scrolling smooth. The disk cache makes the second open instant, and is the only one that survives a restart. A screen that "still flashes" usually has a disk cache and no warm memory cache, or a URL that changes on every load.

## Images

Use `cached_network_image` (4.1.2). It is disk-backed through `flutter_cache_manager` (3.6.0), and it is what the rest of the ecosystem expects.

```dart
CachedNetworkImage(
  imageUrl: url,
  cacheKey: stableKey,        // see below
  memCacheWidth: tileWidth,   // the width the tile draws at, not the original's
  placeholder: (_, __) => const Skeleton(),
  errorWidget: (_, __, ___) => const BrokenImage(),
)
```

- `cacheKey` matters whenever the URL changes but the image does not: signed URLs, token params, resize params. Key it on the storage path or the image id.
- `memCacheWidth` (or `maxWidth` on the provider) keeps a full-resolution photo from becoming a full-resolution bitmap in every tile.
- Web: `cached_network_image` has minimal web support and does not cache there. Say that instead of promising offline images on web.
- Show the user the package and the version before adding it. A custom manager is one `CacheManager(Config(key, stalePeriod:, maxNrOfCacheObjects:, repo:, fileSystem:, fileService:))` per app, created once. Two managers with the same key fight over the same folder.
- Files land in the app's temporary directory by default, and the OS may delete them. For an image the offline promise depends on, copy it into the app's support directory with `path_provider` and serve it from there.

## Freshness

The manager reads the response's `Cache-Control` and `ETag`, returns the cached file immediately, and revalidates in the background when it is stale. `stalePeriod` is the age at which a file is dropped, `maxNrOfCacheObjects` the count at which the least recently used go. Set both explicitly when the budget matters; do not rely on whatever the package ships.

## Files

- One-off files (a PDF, an audio clip): `DefaultCacheManager().getSingleFile(url)`, then hand the path to the viewer. Do not put bytes in Hive.
- Large files: the app's support directory, with the size cap applied by you, not by the cache manager's temp folder.
- Store the path, not the file, in the widget state. Rebuilds must not re-download.

## Budget

- Measure what the screen actually loads: how many images, at what pixel size, how heavy the whole set is. Sum the cache directory and print it in debug.
- Then ask two things with those numbers attached: where the ceiling sits, and what goes first when it is reached (the oldest images, the biggest, or everything not opened this week). LRU is the mechanism; the order and the ceiling are the user's.
- Decode at display size (`memCacheWidth`, `maxWidth`). A thumbnail does not need the original's pixels, whatever the ceiling is.
- User-specific images (a profile photo, a document scan) are user data: clear them on sign-out with `emptyCache()`, or keep them in a per-user folder.

## Prefetch

`precacheImage(CachedNetworkImageProvider(url), context)` on tap of a list item, for the first two or three images of the next screen. Not for the whole list.

## Done when

- The list scrolls without decoding full-size images.
- A second open shows images with no network request.
- The URL that changes per session has a stable `cacheKey`.
- Sign-out clears user-specific images.
- The report states the disk budget and where the cache lives.
