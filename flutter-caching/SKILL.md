---
name: flutter-caching
description: Cache one Flutter screen's data and media so it paints instantly, stops refetching, or opens with no network. Traces where the screen's data actually comes from (REST, Firestore, Supabase, GraphQL) from pubspec entries and call sites, names the file and line of every source before proposing anything, asks whether this screen must work offline or only paint from cache, then puts the cache at the nearest owner of the read and write. Use when a screen is slow to open, refetches what it already showed, flashes images, or has to work offline.
---

# Flutter caching

A method for caching one Flutter screen without inventing an architecture around it. Find where the data comes from, settle what offline means for this screen, put the cache where the read and write already happen.

## When to use

- A screen spins on every open although it showed the same thing a minute ago.
- Images flash, or download again, when the user comes back to a list.
- The screen has to open with no network: a ticket, a saved order, a field app.
- The user says "cache this screen", "cache the images", "make it open faster".

Not for: choosing a state-management library, designing a backend schema, or making a slow API fast. A cache hides latency, it does not remove it. Queued offline writes with conflict rules are a sync layer, not a cache ([references/strategies.md](references/strategies.md), last section).

## Non-negotiables

1. **Trace before you propose.** No cache code until you can name the file and line where this screen's data enters, and the backend behind it.
2. **Say whether the screen should be cached at all,** with the reason, before anything else. "Do not cache" is a complete answer.
3. **Name every source.** A screen with a Firestore list and a REST image host has two sources. Say both instead of picking the easy one.
4. **One promise per screen:** offline, or online with cache. Ask, with your reading attached.
5. **No Repository requirement.** Use what the project has (see "Where the cache goes").
6. **No second cache.** If the SDK already caches (Firestore), enable that instead of mirroring it.
7. **Every key carries the user id,** and sign-out clears that user's entries.
8. **No number of your own.** No default TTL, no default size cap. Measure, then ask ([references/strategies.md](references/strategies.md)).
9. **Sensitive data is encrypted, always,** and you list what you classified as sensitive so the user can correct it. Tokens, one-time codes and expiring signed URLs are not cached at all.
10. **No package without approval.** Present the exact list, version and reason, and wait before touching `pubspec.yaml`.
11. **Tests are part of the change:** hit, miss, network failure with a cache, network failure without.

## The two promises

| | Offline screen | Online with cache |
| --- | --- | --- |
| What the cache is for | the screen must work with no network | speed only |
| When the network fails | show the last known version as normal state, with an "as of" line | the normal error state; never a marked stale copy |
| What gets cached | everything the screen needs to render | often images only, or the first page |
| Freshness | the user's number, or "never" for a static screen | the user's number, and the refresh is silent |
| Test | airplane mode, cold start | second open, cache hit |

A screen can mix: text offline, images speed only, or the reverse. Ask per content type after the first answer, then state the mix in one line and continue.

## Workflow

**0. Scope.** Name the screen and the request. "Cache the orders screen" and "make the orders screen work offline" are different jobs. If the user was vague, state your reading in one line and continue.

**1. Trace the source.** Read `pubspec.yaml`, then find the call sites with `rg` instead of opening whole files:

```
rg -n "class .*Cubit|class .*Repository|class .*Service" lib/features/orders
rg -n "dio|http\.|supabase|firestore|graphql|Image\.network" lib/features/orders
```

Write the result once, as one block, and reuse it for the rest of the task:

```
screen: lib/features/orders/presentation/orders_screen.dart:24   BlocBuilder<OrdersCubit, OrdersState>
cubit:  lib/features/orders/logic/orders_cubit.dart:31            getOrders()
data:   lib/features/orders/data/orders_repository.dart:44        dio.get('/orders')
http:   dio 5.12.0, pubspec.yaml:31
media:  order_tile.dart:18 Image.network(cdnUrl) - same payload, REST CDN
```

Signals: `dio`, `http`, `retrofit`, `chopper` mean REST; `cloud_firestore`, `firebase_database`, `firebase_storage` mean Firebase; `supabase_flutter` means Supabase; `graphql_flutter`, `graphql`, `ferry` mean GraphQL. A package is not proof: projects can depend on two and use one per screen. The call site decides, and one screen can have more than one.

**2. Should this screen be cached at all?** Three questions about the data the trace found:

| Question | If yes |
| --- | --- |
| Would a stale value make the user take a wrong action? (balance, price, stock, order state, ETA, roles) | cache for speed only |
| Does it change faster than a session? (chat, live tracking, co-editing, trading) | do not cache |
| Is it user-specific and sensitive? (tokens, OTP, payment data, health) | do not cache |

Then state one verdict and why: **cache it**, **cache for speed only** (revalidate on open, and no action on cached data until it is fresh), or **do not cache**. The reasoning, the outright no cases and what to offer instead are in [references/strategies.md](references/strategies.md). Do not invent a workaround for a no.

**3. Inventory the content.** List what the screen shows, by kind: network images, text and JSON, lists (paginated?), files (PDF, audio, video), data that belongs to one user. Say what you found. If a class looks sensitive, name it now; the list goes to the user for confirmation ([references/strategies.md](references/strategies.md)).

**4. Ask, from the inventory.** Two short messages, not a form. First the promise: offline, or online with cache, plus the per-content mix if the content differs. Then, once you know the sizes and the sensitive list: the freshness number per content type ("the order list refreshes how often: on open, every minute, or only on pull?"), the eviction order when the cache fills, and the sensitive list for confirmation.

Wait for the answers. One-word answers are enough, and a question the code can answer is not asked.

**5. Route.** Take the backend row, then the strategy row.

| What you found | Read |
| --- | --- |
| REST: `dio`, `http`, `retrofit`, `chopper` | [references/api.md](references/api.md) |
| Firestore, Realtime Database, Firebase Storage | [references/firebase.md](references/firebase.md) |
| Supabase (`supabase_flutter`) | [references/supabase.md](references/supabase.md) |
| GraphQL (`graphql_flutter`, `graphql`, `ferry`) | [references/graphql.md](references/graphql.md) |
| Network images, avatars, thumbnails, files | [references/media.md](references/media.md) |
| Strategy, freshness, invalidation, eviction, keys, ETag, encryption, tests | [references/strategies.md](references/strategies.md) |

One reference for the source, plus `strategies.md` when the policy is not already settled there. Two sources means two references.

**6. Build at the nearest owner.** The place that already owns the read and the write, from the table below. Match the project's layout and file size; new cache code goes in the feature that owns the screen, not in a new global layer. Before adding anything to `pubspec.yaml`, show the list with versions and why, and wait for a yes.

**7. Wire the states.** A cache hit paints with no spinner. A refresh is silent. An error appears only when there is nothing to show, and on an online screen it is the app's ordinary error state. A stale marker belongs to offline screens only: a timestamp from the cache, not a second request.

**8. Write the tests.** In the project's own setup, with the transport faked: hit, miss, failure with a cache, failure without ([references/strategies.md](references/strategies.md)).

**9. Verify and report.** Offline screen: airplane mode, cold start, renders with its timestamp. Online screen: second open paints, offline open shows the normal error. Both: switch accounts and confirm the second account sees none of the first account's data. Then report what is cached, where, what happens offline, what you left out, and the packages the user approved.

## Where the cache goes

| Project shape | Put the cache |
| --- | --- |
| repository or data source | inside it; the screen keeps calling the same method |
| service or client the cubit calls | inside that class, one method per read |
| cubit calls the SDK directly | a small cache class the cubit owns, injected, so the cubit stays about state |
| no data layer at all (calls inside `build`) | pull the read into a class first, then cache there |

Same logic repeated in a third screen? Say so, and suggest one shared class with whatever name the project uses. Do not require the name Repository, and do not move code the user did not ask you to move.

## Cheap by design

1. `SKILL.md` stays short; a reference opens only after the source is identified, never all six.
2. Read targeted: `rg` for call sites and class names, not whole files.
3. The trace is derived once, written once, and reused. Never re-derive it at a later step.
4. No restating: do not re-quote the screen's code or re-describe the project.
5. Output decisions and `file:line`, not diffs and not prose.
6. Never ask what the code can answer. Ask only for the promise, the numbers, the eviction order, the sensitive list and the packages.

## Done when

- The evidence block exists, with a file and line per source, and both sources named when there are two.
- The gate verdict is stated with its reason, then one promise for the screen, plus the per-content mix if there is one.
- The freshness number and the eviction order came from the user, not from this file.
- The sensitive list was shown, corrected if needed, and encrypted.
- The cache lives at one owner of the read and write, with the key from [references/strategies.md](references/strategies.md).
- The four tests exist and pass in the project's own test setup.
- Sign-out clears that user's entries.
- The report names what is cached, what is not, and the packages the user approved.
