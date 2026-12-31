# Decisions before code

Read this when the trace is done and before any cache code: it holds the gate's reasoning, the two promises, where the cache goes, the file the trace lives in, the report template and the finish line.

## Project facts, once per project

Six lines, derived once and reused by every screen in the project:

```
state:   cubit (flutter_bloc 9.x)          di: get_it, registrations in core/di
layout:  lib/features/<feature>/{data,logic,presentation}
errors:  sealed Failure in core/error      http: dio 5.12.0 via ApiClient
storage: hive_ce 2.28.0, no sqflite        tests: flutter_test + mocktail
```

Read `pubspec.yaml` and one feature folder for this. Never re-derive it for a second screen; read the block instead.

## The trace file

Write the project facts block and the screen trace to `<project>/.agent/caching/<screen>.md`, one file per screen, the project block at the top of the first.

- Add `.agent/` to `.gitignore` unless the user wants it in the repo. It is a working note, not a deliverable.
- If the project already keeps agent notes (`.agent/`, `docs/`, `notes/`), use that folder instead of adding one.
- Coming back to the same screen later starts from this file, and only what changed is re-explored.

## The trace block

```
screen: lib/features/orders/presentation/orders_screen.dart:24   BlocBuilder<OrdersCubit, OrdersState>
cubit:  lib/features/orders/logic/orders_cubit.dart:31            getOrders()
data:   lib/features/orders/data/orders_repository.dart:44        dio.get('/orders')
http:   dio 5.12.0, pubspec.yaml:31
media:  order_tile.dart:18 Image.network(cdnUrl) - same payload, REST CDN
```

## Should this screen be cached at all?

Three questions about the data the trace found:

| Question | Yes means | Why |
| --- | --- | --- |
| Would a stale value make the user take a wrong action? | balance, price, stock or availability, order state, ETA, roles and permissions | the user acts on the number, so a minute-old number is a wrong answer |
| Does it change faster than a session? | chat, live tracking, collaborative editing, trading | the cached copy is out of date before it is painted |
| Is it user-specific and sensitive? | tokens, OTPs, payment data, health records | a copy on disk is a second copy of a secret |

One verdict, with its reason:

- **Cache it.** Either promise is available, subject to [strategies.md](strategies.md).
- **Cache for speed only.** Revalidate on open, and keep every action that depends on the value blocked until the fresh result arrives: pay, confirm order, transfer, book. The cached value may paint the screen; it may not authorise anything.
- **Do not cache.** Say so, and say what you would do instead: fetch on open with a loading state, or fix the real problem (a slow query, a missing index, too much payload) instead of hiding it behind a cache.

Outright no, with no workaround invented:

- Live or collaborative screens: chat, presence, live tracking, co-editing, trading.
- Anything carrying a one-time token: OTP, payment intent, signed URL, password reset link.
- Balances, payments, stock and prices, unless it is the speed-only verdict with the actions blocked until fresh.
- Heavy media with no reuse: a video played once, a document opened once. The cache costs space and buys nothing.
- Write-heavy forms and editors: the problem there is offline writes and conflict resolution, which is the sync layer at the end of [strategies.md](strategies.md), not a read cache.

A "do not cache" answer is a complete result. Report it with the reason and the alternative. A screen that should not be cached is a finding, not a failed task.

## The two promises

| | Offline screen | Online with cache |
| --- | --- | --- |
| What the cache is for | the screen must work with no network | speed only |
| When the network fails | show the last known version as normal state, with an "as of" line | the normal error state; never a marked stale copy |
| What gets cached | everything the screen needs to render | often images only, or the first page |
| Freshness | the user's number, or "never" for a static screen | the user's number, and the refresh is silent |
| Test | airplane mode, cold start | second open, cache hit |

A screen can mix: text offline, images speed only, or the reverse. Ask per content type after the first answer, then state the mix in one line and continue.

## Where the cache goes

| Project shape | Put the cache |
| --- | --- |
| repository or data source | inside it; the screen keeps calling the same method |
| service or client the cubit calls | inside that class, one method per read |
| cubit calls the SDK directly | a small cache class the cubit owns, injected, so the cubit stays about state |
| no data layer at all (calls inside `build`) | pull the read into a class first, then cache there |

Same logic repeated in a third screen? Say so, and suggest one shared class with whatever name the project uses. Do not require the name Repository, and do not move code the user did not ask you to move.

## Sign-out contract

A cache that outlives a session shows one account's data to the next. Write the contract down before the code, and name the file that owns it:

- What is cleared: every key carrying the user id, the images that belong to that user, any in-flight entry, and the memory `ImageCache` when the images are private.
- Where: the file that already owns sign-out or account switching (the auth cubit, the session service), in the same block as the session clear and before the navigation away.
- How it is proven: a test that writes as user A, signs out, and asserts that user B reads nothing of A.
- The report names that file and line.

## Changing a cache that already exists

When the project already caches this data, do not build a second one. In order:

- Read what exists: the store, the key shape, who writes it, who clears it, and whether another screen reads it. Name the files.
- Decide between extending it (a field, a version, a clear path) and replacing it. Extend when the store and the shape fit this screen; replace when the key or the shape is wrong.
- Move or drop: if the old entries can be read into the new shape, migrate them once on the first read; if not, bump the key's version and let the old entries age out or delete them.
- Switch in one step: write the new store behind the same call site, ship it, then remove the old writer, and only then the old data. Never two writers on one key.
- Prove it: a test that starts from an old entry and ends with the new one read correctly, and one that shows the old store is no longer written.

## Report

Fifteen lines at most, no code blocks, decisions and `file:line` only:

```
caching: <screen>   verdict: cache it | speed only | do not cache (reason in one clause)
sources: <backend> <file:line>, <backend> <file:line>
promise: offline | online with cache    mix: <text offline, images speed only | none>
types: <the types he picked, and nothing else>
freshness: <the user's number, per content type>
ceiling: <the user's number>   evict first: <the user's order>
sensitive: <classes found | none>   encrypted: <where | n/a>
cache at: <file:line> (<repository | service | cubit-owned class>)
key: <schema version | backend | resource | params | user id>
packages: <name version>, approved | none
tests: hit, miss, failure with cache, failure without <file:line>
offline check: <airplane-mode result | n/a>
left out: <what and why>
```

Anything longer is a diff, not a report.

## Done when

- The project facts and the trace are in `.agent/caching/<screen>.md`.
- The gate verdict and the promise are stated, with reasons, and the numbers came from the user.
- The sensitive list was shown, corrected if needed, and encrypted.
- No second cache exists on the screen: the project's own store, interceptor or persistence flag was checked first.
- The types in the code are exactly the ones he picked, none added and none dropped, and a screen that already had a cache was reviewed against "Changing a cache that already exists" rather than rebuilt.
- The cache sits at one owner of the read and write, the four tests pass, and sign-out clears the user's entries; in an app with no accounts, the store clear is the substitute and the report says so.
- The report fits the template above.
