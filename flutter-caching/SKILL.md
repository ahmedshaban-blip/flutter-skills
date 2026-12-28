---
name: flutter-caching
description: Cache one Flutter screen's data and media so it paints instantly, stops refetching, or opens with no network. Traces where the screen's data actually comes from (REST, Firestore, Supabase, GraphQL) from pubspec entries and call sites, names the file and line of every source, decides whether the screen should be cached at all, asks whether it must work offline or only paint from cache, then puts the cache at the nearest owner of the read and write. Use when a screen is slow to open, refetches what it already showed, flashes images, or has to work offline.
---

# Flutter caching

A method for caching one Flutter screen without inventing an architecture around it. Find where the data comes from, decide whether it should be cached at all, settle what offline means, and put the cache where the read and write already happen.

## When to use

- A screen spins on every open although it showed the same thing a minute ago.
- Images flash, or download again, when the user comes back to a list.
- The screen has to open with no network: a ticket, a saved order, a field app.
- The user says "cache this screen", "cache the images", "make it open faster".

Not for choosing a state library, designing a backend schema, or making a slow API fast: a cache hides latency, it does not remove it. Queued offline writes are a sync layer, not a cache ([strategies.md](references/strategies.md), last section).

## Non-negotiables

1. **Trace before you propose.** No cache code until you can name the file and line where this screen's data enters, and the backend behind it.
2. **Say whether the screen should be cached at all,** with the reason, before anything else. "Do not cache" is a complete answer.
3. **Name every source.** A Firestore list and a REST image host on one screen is two sources. Say both.
4. **One promise per screen:** offline, or online with cache. Ask, with your reading attached.
5. **No Repository requirement.** Use what the project has ([decisions.md](references/decisions.md)).
6. **No second cache.** Look for one the project already has (a store, an interceptor, a persistence flag) before adding anything, and if the SDK caches (Firestore), enable that instead of mirroring it.
7. **Every key carries the user id and a schema version,** and sign-out clears that user's entries in a named file.
8. **No number of your own.** No default TTL, no default size cap. Measure, then ask.
9. **Sensitive data is encrypted, always,** and you list what you classified as sensitive so the user can correct it. Tokens, one-time codes and expiring signed URLs are not cached at all.
10. **No package without approval.** Present the exact list, version and reason, and wait before touching `pubspec.yaml`.
11. **Tests are part of the change:** hit, miss, network failure with a cache, network failure without.

## Workflow

**0. Scope.** Name the screen and the request. "Cache the orders screen" and "make it work offline" are different jobs. If the user was vague, state your reading in one line and continue.

**1. Trace once, and keep it.** Read `pubspec.yaml` for the project facts, then find the call sites with `rg` instead of opening files:

```
rg -n "class .*Cubit|class .*Repository|class .*Service" lib/features/orders
rg -n "dio|http\.|supabase|firestore|graphql|Image\.network" lib/features/orders
```

Write the project facts block and the screen trace to `.agent/caching/<screen>.md`, in the two shapes [decisions.md](references/decisions.md) gives, and reuse them: a second screen in the same project starts from that file instead of re-reading anything. Signals: `dio`, `http`, `retrofit`, `chopper` are REST; `cloud_firestore`, `firebase_database`, `firebase_storage` are Firebase; `supabase_flutter` is Supabase; `graphql_flutter`, `graphql`, `ferry` are GraphQL. A package is not proof, the call site decides, and one screen can have more than one source. Two rounds of `rg` without a decision means stop and ask the user; digging further costs more than the question.

**2. Should this screen be cached at all?** Three questions about the data the trace found:

| Question | If yes |
| --- | --- |
| Would a stale value make the user take a wrong action? (balance, price, stock, order state, ETA, roles) | cache for speed only |
| Does it change faster than a session? (chat, live tracking, co-editing, trading) | do not cache |
| Is it user-specific and sensitive? (tokens, OTP, payment data, health) | do not cache |

State one verdict and why: **cache it**, **cache for speed only** (revalidate on open, no action on cached data until it is fresh), or **do not cache**. The reasoning, the outright no cases and what to offer instead are in [decisions.md](references/decisions.md). Do not invent a workaround for a no.

**3. Inventory the content.** List what the screen shows: network images, text and JSON, lists (paginated?), files, data that belongs to one user. Name anything that looks sensitive; the list goes to the user for confirmation.

**4. Ask, from the inventory.** Two short messages, not a form. First the promise: offline, or online with cache, plus the per-content mix. Then, with the measured sizes in hand: the freshness number per content type, the ceiling and what gets evicted first, and the sensitive list for confirmation. Wait for the answers; one word is enough. A question the code can answer is not asked.

**5. Route.** One row for the source, then the policy files you actually need.

| What you found | Read | Cost |
| --- | --- | --- |
| REST: `dio`, `http`, `retrofit`, `chopper` | [api.md](references/api.md) | ≈0.8k |
| Firestore, Realtime Database, Firebase Storage | [firebase.md](references/firebase.md) | ≈0.7k |
| Supabase (`supabase_flutter`) | [supabase.md](references/supabase.md) | ≈0.7k |
| GraphQL (`graphql_flutter`, `graphql`, `ferry`) | [graphql.md](references/graphql.md) | ≈0.7k |
| Network images, avatars, thumbnails, files | [media.md](references/media.md) | ≈0.9k |
| Web, desktop, or more than one platform | [platforms.md](references/platforms.md) | ≈1.0k |
| Strategy, freshness, eviction, keys, isolation, encryption, tests | [strategies.md](references/strategies.md) | ≈1.8k |
| Gate reasoning, promises, placement, sign-out, report, done when | [decisions.md](references/decisions.md) | ≈1.6k |

A normal task is the source row plus `strategies.md`: about 2.6k tokens. All eight are about 8.2k tokens, so they are never all opened. When the shape itself is the question, [examples/orders_cache_screen.dart](examples/orders_cache_screen.dart) is one full screen end to end, about 0.6k tokens, opened only then.

**6. Build at the nearest owner.** The place that already owns the read and the write, from the table in [decisions.md](references/decisions.md). Match the project's layout and file size; new cache code goes in the feature that owns the screen. Before adding a package, show the list with versions and why, and wait for a yes.

**7. Wire the states.** A cache hit paints with no spinner, a refresh is silent, and an error appears only when there is nothing to show. A stale marker belongs to offline screens only.

**8. Write the tests.** In the project's own setup, with the transport faked: hit, miss, failure with a cache, failure without ([strategies.md](references/strategies.md)).

**9. Verify, then report.** Airplane mode on a cold start for an offline screen; a second open for an online one; switch accounts and confirm the second account sees nothing of the first. Close the self-check in [decisions.md](references/decisions.md): the four tests pass, the offline check ran, no second cache exists, the key carries the user id and a version, and sign-out clears it. Then the report, exactly the template there: fifteen lines, decisions and `file:line`, no code blocks.

## Cheap by design

1. `SKILL.md` is short, and the routing table shows what each reference costs before it is opened.
2. Project facts and the trace are written once to `.agent/caching/<screen>.md` and read from there after that. Nothing is re-derived.
3. Read targeted: `rg` for call sites, not whole files.
4. One snippet per reference, about fifteen lines, no variants. The rest is prose and `file:line`.
5. No restating: never re-quote the screen's code or re-describe the project.
6. Output is decisions and `file:line`, and the report is the template, not a diff.
7. Never ask what the code can answer.
