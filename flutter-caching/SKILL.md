---
name: flutter-caching
description: Cache one Flutter screen's data and media so it paints instantly, stops refetching, or opens with no network. Opens by asking which cache types the screen gets, traces where the data actually comes from (REST, Firestore, Supabase, GraphQL) from pubspec entries and call sites, names the file and line of every source, decides whether the screen should be cached at all, then proposes the types that fit with evidence and implements exactly the ones picked. Use when a screen is slow to open, refetches what it already showed, flashes images, or has to work offline.
---

# Flutter caching

A method for caching one Flutter screen without inventing an architecture around it. Ask what kind of cache the screen gets, find where the data comes from, decide whether it should be cached at all, then propose what fits and build only that.

## When to use

- A screen spins on every open although it showed the same thing a minute ago.
- Images flash, or download again, when the user comes back to a list.
- The screen has to open with no network: a ticket, a saved order, a field app.
- The user says "cache this screen", "cache the images", "make it open faster".

Not for choosing a state library, designing a backend schema, or making a slow API fast: a cache hides latency, it does not remove it. Queued offline writes are a sync layer, not a cache ([strategies.md](references/strategies.md), last section).

## Non-negotiables

1. **Open with the menu.** On any invocation, before the trace, ask which cache types the screen gets and wait for the pick.
2. **Trace before you propose.** No cache code until you can name the file and line where this screen's data enters, and the backend behind it.
3. **Say whether the screen should be cached at all,** with the reason. "Do not cache" is a complete answer.
4. **Name every source.** A Firestore list and a REST image host on one screen is two sources. Say both.
5. **Implement exactly the picks.** Never a type he did not pick, and never silently drop one he did.
6. **No Repository requirement.** Use what the project has ([decisions.md](references/decisions.md)).
7. **No second cache.** Look for one the project already has (a store, an interceptor, a persistence flag) before adding anything, and if the SDK caches (Firestore), enable that instead of mirroring it.
8. **Every key carries the user id and a schema version,** and sign-out clears that user's entries in a named file.
9. **No number of your own.** No default TTL, no default size cap. Measure, then ask.
10. **Sensitive data is encrypted, always,** and you list what you classified as sensitive so the user can correct it. Tokens, one-time codes and expiring signed URLs are not cached at all.
11. **No package without approval.** Present the exact list, version and reason, and wait before touching `pubspec.yaml`.
12. **Tests are part of the change:** hit, miss, network failure with a cache, network failure without.

## Workflow

**0. Ask which cache types this screen gets.** Present the menu, multi-select, and wait. Before the trace, mark nothing as recommended and say the recommendation comes after it.

| Type | One line |
| --- | --- |
| offline | the screen works with no network, and the last copy is normal state |
| online for speed | the network is required, and the cache only removes the wait |
| prefetch | warm the next screen or page before it is asked for |
| single flight | many widgets on one key share one request |
| negative cache | remember "not found" so a missing id stops hitting the server |
| pagination | each page is its own key, so going back does not reload |
| shared entity | one copy of a user or order, reused by every screen showing it |
| computed | cache a derived value, a total or a filtered list, instead of refetching |

Single flight and prefetch prevent real bugs and real traffic, so they belong on almost every screen. The offline write queue is out of scope here: it is a sync layer and gets scoped on its own.

**1. Scope and trace.** Name the screen and the request. "Cache the orders screen" and "make it work offline" are different jobs; if the user was vague, state your reading in one line and continue. Then read `pubspec.yaml` for the project facts and find the call sites with `rg` instead of opening files:

```
rg -n "class .*Cubit|class .*Repository|class .*Service" lib/features/orders
rg -n "dio|http\.|supabase|firestore|graphql|Image\.network" lib/features/orders
```

Write the project facts block and the screen trace to `.agent/caching/<screen>.md`, in the two shapes [decisions.md](references/decisions.md) gives, and reuse them: a second screen in the same project starts from that file. Signals: `dio`, `http`, `retrofit`, `chopper` are REST; `cloud_firestore`, `firebase_database`, `firebase_storage` are Firebase; `supabase_flutter` is Supabase; `graphql_flutter`, `graphql`, `ferry` are GraphQL. A package is not proof, the call site decides, and one screen can have more than one source. Two rounds of `rg` without a decision means stop and ask the user; digging further costs more than the question.

**2. Should this screen be cached at all?** Three questions about the data the trace found:

| Question | If yes |
| --- | --- |
| Would a stale value make the user take a wrong action? (balance, price, stock, order state, ETA, roles) | cache for speed only |
| Does it change faster than a session? (chat, live tracking, co-editing, trading) | do not cache |
| Is it user-specific and sensitive? (tokens, OTP, payment data, health) | do not cache |

State one verdict and why: **cache it**, **cache for speed only** (revalidate on open, no action on cached data until it is fresh), or **do not cache**. The reasoning, the outright no cases and what to offer instead are in [decisions.md](references/decisions.md). Do not invent a workaround for a no.

**3. Propose what fits, with evidence.** One line per type you recommend, carrying what the trace actually found: "12 images in a scrolling list, so prefetch", "3 widgets reading the same endpoint, so single flight", "a paged list, so pagination", "detail screens refetching the same order, so shared entity". Name anything that looks sensitive in the same message. He picks one, two or all. The watch-outs, the two that belong on almost every screen, and the no-adding-no-dropping rule are in [strategies.md](references/strategies.md).

**4. Ask the numbers.** With the measured sizes in hand: the freshness number per content type, the ceiling and what gets evicted first, and the sensitive list for confirmation. Wait for the answers; one word is enough. A question the code can answer is not asked.

**5. Route.** One row for the source, then the policy files you actually need.

| What you found | Read | Cost |
| --- | --- | --- |
| REST: `dio`, `http`, `retrofit`, `chopper` | [api.md](references/api.md) | ≈0.8k |
| Firestore, Realtime Database, Firebase Storage | [firebase.md](references/firebase.md) | ≈0.7k |
| Supabase (`supabase_flutter`) | [supabase.md](references/supabase.md) | ≈0.7k |
| GraphQL (`graphql_flutter`, `graphql`, `ferry`) | [graphql.md](references/graphql.md) | ≈0.7k |
| Network images, avatars, thumbnails, files | [media.md](references/media.md) | ≈0.9k |
| Web, desktop, or more than one platform | [platforms.md](references/platforms.md) | ≈1.0k |
| Cache types, strategy, freshness, eviction, keys, isolation, encryption, tests | [strategies.md](references/strategies.md) | ≈2.2k |
| Gate reasoning, promises, placement, sign-out, report, done when | [decisions.md](references/decisions.md) | ≈1.6k |

A normal task is the source row plus `strategies.md`: about 3.0k tokens. All eight are about 8.6k tokens, so they are never all opened. When the shape itself is the question, [examples/orders_cache_screen.dart](examples/orders_cache_screen.dart) is one full screen end to end, about 0.6k tokens, opened only then.

**6. Build at the nearest owner.** The place that already owns the read and the write, from the table in [decisions.md](references/decisions.md). Match the project's layout and file size; new cache code goes in the feature that owns the screen. Before adding a package, show the list with versions and why, and wait for a yes.

**7. Wire the states.** A cache hit paints with no spinner, a refresh is silent, and an error appears only when there is nothing to show. A stale marker belongs to offline screens only.

**8. Write the tests.** In the project's own setup, with the transport faked: hit, miss, failure with a cache, failure without ([strategies.md](references/strategies.md)).

**9. Verify, then report.** Airplane mode on a cold start for an offline screen; a second open for an online one; switch accounts and confirm the second account sees nothing of the first. Close the self-check in [decisions.md](references/decisions.md): the four tests pass, the offline check ran, no second cache exists, the key carries the user id and a version, sign-out clears it, and the types in the code are exactly the ones he picked. Then the report, exactly the template there: fifteen lines, decisions and `file:line`, no code blocks.

## Cheap by design

1. `SKILL.md` is short, and the routing table shows what each reference costs before it is opened.
2. Project facts and the trace are written once to `.agent/caching/<screen>.md` and read from there after that. Nothing is re-derived.
3. Read targeted: `rg` for call sites, not whole files.
4. One snippet per reference, about fifteen lines, no variants. The rest is prose and `file:line`.
5. No restating: never re-quote the screen's code or re-describe the project.
6. Output is decisions and `file:line`, and the report is the template, not a diff.
7. Never ask what the code can answer.
