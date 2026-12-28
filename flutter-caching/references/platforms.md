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

Never promise a disk cache on web, because there is none the app controls. So the first move is a question, not a package: ask the user which of these three the screen gets, with the cost of each attached, before writing any image code.

| Option | What it costs | What he gives up |
| --- | --- | --- |
| 1. `cached_network_image_ce` (4.14.0) | one dependency, and it replaces the image package the project already has: almost fully API compatible, `hive_ce` instead of `sqflite`, and it states persistent IndexedDB caching on web | the current image package, and control of the roadmap to a third party |
| 2. Store the bytes yourself: fetch them, keep them in an IndexedDB box through `hive_ce`, draw with `Image.memory` | no new image package, and you own the fetch, the decode, the eviction and the clear on sign-out | convenience: every part of it is code the project maintains |
| 3. The browser cache: `Cache-Control` with a long `max-age` and hashed, immutable URLs, plus a service worker if the app is a PWA | no package, no code | any app-side control: the browser decides eviction, and sign-out cannot clear it |

A recommendation, not a decision, in one line with its reason, then wait: option 1 when the screen shows many images and the project can take the fork; option 3 when the images are public and the server can send headers; option 2 only when the project refuses both, because it is the most code to own.

Whatever the answer, record it in the report: which option, and why.

Two details decide the story inside options 1 and 3: `ImageRenderMethodForWeb.HttpGet` is what makes request headers work (an `Authorization` header on a private image), and it turns off the browser's own image caching, so one image gets one cache. The default `HtmlImage` route ignores headers and leans on the browser.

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
