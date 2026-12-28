# Platforms

Read this when the app ships on web or desktop, or on more than one platform. The package that caches on Android and iOS is not the same story on the other two, and the difference is a promise the skill must not get wrong.

## The three targets

| Target | Images | What actually caches |
| --- | --- | --- |
| Android, iOS, macOS | `cached_network_image` on `flutter_cache_manager` | real disk cache: files plus metadata (sqflite on mobile, JSON on desktop) |
| Web | `cached_network_image` has minimal support and no caching; `flutter_cache_manager`'s default metadata store on web is a no-op | the browser's own HTTP cache, a service worker if the app is a PWA, or an IndexedDB store |
| Windows, Linux | the same packages as mobile | real disk cache, once the directory exists and is writable |

Never promise a disk cache on web, because there is none the app controls. Say which of the three web routes below the screen gets.

## Web

Offer them in this order:

1. **The browser cache.** No package. Ask the server for `Cache-Control` with a long `max-age` and hashed, immutable URLs. It survives reloads, not a cleared browser, and the user's browser decides when to evict.
2. **A service worker** if the app is a PWA. It caches the shell and the responses the app names, needs HTTPS and a manifest, and it is app-level work rather than a per-image API.
3. **`cached_network_image_ce`** (4.14.0), the maintained fork on `hive_ce`, which states that it caches images persistently on web through IndexedDB. It is a different package from the one the project probably has, so it needs the user's yes.
4. **Hand-rolled**: fetch the bytes, keep them in an IndexedDB box through `hive_ce`, render with `Image.memory`. Last, because it is code the project now owns.

Two web details that decide the story: `ImageRenderMethodForWeb.HttpGet` is what makes request headers work (an `Authorization` header on a private image), and it turns off the browser's own image caching, so one image gets one cache. The default `HtmlImage` route ignores headers and leans on the browser.

Data on web: `dio_cache_interceptor`'s `FileCacheStore` does nothing there. Use a Hive store (IndexedDB) or the memory store, and say which one the screen got.

## Desktop

- `flutter_cache_manager` works on Windows, Linux and macOS, but it needs a directory it can write to. `path_provider`'s `getTemporaryDirectory()` (the OS may evict it) or `getApplicationSupportDirectory()` (the app manages it) has to be resolved before the first cache read.
- The usual failure is a path that is empty, read-only, or inside the install folder. Resolve the directory explicitly per platform when the manager is built, instead of relying on the package's default.
- Check writability once at startup: create the folder, write a byte, read it back, delete it. Fail loudly in debug and fall back to memory in release.
- macOS runs sandboxed by default, so only the app's own container is writable without an entitlement. Downloads and arbitrary paths are not.

## Packages

Do not swap the default package silently. If a platform needs the community fork or a hand-rolled IndexedDB cache, say which platform, why, and what it costs, and ask, the same rule as any other package.

## Done when

- The report names the platforms that were checked, and what caches on each.
- No screen promises a disk cache on web.
- On desktop, the cache directory is resolved and its writability checked.
