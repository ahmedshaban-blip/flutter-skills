---
name: flutter-caching
description: Cache one Flutter screen's data and media so it paints instantly, stops refetching, or opens with no network. Opens with one question, offline or online for speed, unless the prompt already says which, then traces where the data actually comes from (REST, Firestore, Supabase, GraphQL) from pubspec entries and call sites, names the file and line of every source, inventories what the screen shows with a count and a size per item, decides whether the screen should be cached at all, then proposes the types that fit with evidence and implements exactly the ones picked. Use when a screen is slow to open, refetches what it already showed, flashes images, or has to work offline.
---

# Flutter caching
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

A method for caching one Flutter screen without inventing an architecture around it. Ask what kind of cache the screen gets, find where the data comes from, decide whether it should be cached at all, then propose what fits and build only that.

## When to use

- A screen spins on every open although it showed the same thing a minute ago.
- Images flash, or download again, when the user comes back to a list.
- The screen has to open with no network: a ticket, a saved order, a field app.
- The user says "cache this screen", "cache the images", "make it open faster".

Not for choosing a state library, designing a backend schema, or making a slow API fast: a cache hides latency, it does not remove it. Queued offline writes are a sync layer, not a cache ([strategies.md](references/strategies.md), last section).

## Non-negotiables

1. **Open with the promise question.** Offline, or online for speed? Skip it when the prompt already says which, and state what you read. The project answers it too: a README that promises the screen works with no network, or a repository that already falls back to a stored copy, is the answer, and the report says what it read.
2. **Trace, then inventory, before you propose.** No cache code until you can name the file and line where this screen's data enters, the backend behind it, and every item the screen shows with a count and a size.
3. **Say whether the screen should be cached at all,** with the reason. "Do not cache" is a complete answer.
4. **Name every source.** A Firestore list and a REST image host on one screen is two sources. Say both.
5. **Implement exactly the picks.** Never a type he did not pick, and never silently drop one he did.
6. **No Repository requirement.** Use what the project has ([decisions.md](references/decisions.md)).
7. **No second cache.** Look for one the project already has (a store, an interceptor, a persistence flag) before adding anything, and if the SDK caches (Firestore), enable that instead of mirroring it.
8. **Every key carries the user id and a schema version,** and sign-out clears that user's entries in a named file. An app with no accounts has no user id: say so in one line, key on the schema version alone, and name what would have to change the day sign-in is added.
9. **No number of your own.** No default TTL, no default size cap. Measure, then ask. When there is no device to measure on, do not invent a number: say in one line that it cannot be measured here, ship with no expiry and the entry overwritten on every successful load, and record that the TTL is still owed. When the key carries the period the data belongs to, a date or a month or a schema version, freshness is structural: an entry can never answer for another period, so there is no TTL to owe and the report says that instead of recording a debt.
10. **Sensitive data is encrypted, always,** and you list what you classified as sensitive so the user can correct it. Tokens, one-time codes and expiring signed URLs are not cached at all.
11. **No package without approval.** Present the exact list, version and reason, and wait before touching `pubspec.yaml`.
12. **Tests are part of the change:** hit, miss, network failure with a cache, network failure without.

## Workflow

**0. Ask the promise, once.** One question, before anything else: does this screen have to work with no network, or is the cache only there to remove the wait? Skip it when the prompt already answers it ("make this screen work offline", "cache it so it opens fast"), or when the project itself answers it in a README, a doc comment or a repository that already falls back to a stored copy: say in one line what you read and continue. When nobody can answer and the project does not say, take offline for a screen whose data is a fixed period and speed only for one that changes within a session, and say that the answer was the skill's own. Everything else is your recommendation later, not a menu now. The offline write queue stays out of scope: it is a sync layer and gets scoped on its own.

**1. Scope and trace.** Read the project's own rules first when it has them (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/architecture.md`, or a rules section in `README`) and keep the ones that touch this work: where state lives, the file cap, the layering, what may not be hardcoded. Name the screen and the request. "Cache the orders screen" and "make it work offline" are different jobs; if the user was vague, state your reading in one line and continue. Then read `pubspec.yaml` for the project facts and find the call sites with `rg` instead of opening files:

```
rg -n "class .*Cubit|class .*Repository|class .*Service" lib/features/orders
rg -n "dio|http\.|supabase|firestore|graphql|Image\.network" lib/features/orders
```

Write the project facts block and the screen trace to `.agent/caching/<screen>.md`, in the two shapes [decisions.md](references/decisions.md) gives, and reuse them: a second screen in the same project starts from that file. Add `.agent/` to the project's `.gitignore` before the first write when it is not there. When the trace finds a store, a persistence flag or an interceptor that already holds this screen's data, the job is a review of that cache, not a new one: read "Changing a cache that already exists" in [decisions.md](references/decisions.md), report what exists and what it misses, and only then propose a type. A screen that is already cached is a normal result, not a failed task. Signals: `dio`, `http`, `retrofit`, `chopper` are REST; `cloud_firestore`, `firebase_database`, `firebase_storage` are Firebase; `supabase_flutter` is Supabase; `graphql_flutter`, `graphql`, `ferry` are GraphQL. A package is not proof, the call site decides, and one screen can have more than one source. Two rounds of `rg` without a decision means stop and ask the user; digging further costs more than the question.

**2. Inventory what the screen shows.** Before any caching decision, list what is actually on it: one row per item, read from the widgets and the trace, never from memory.

| Kind | What you look for | What the row records |
| --- | --- | --- |
| Network image | `Image.network`, `CachedNetworkImage`, an avatar URL | how many, average bytes |
| Text or JSON | a model or map rendered as fields | how many records, payload bytes |
| List | `ListView`, `SliverList`, `GridView` | items per page, total if known |
| File or download | a PDF, a video, an attachment | how many, bytes each |
| User-specific data | anything keyed to the signed-in user | which fields, and whether sensitive |

Measure from what the project already gives you: a logged response size, the asset's byte count, a devtools network entry, a fixture the tests already carry, or the response shape the endpoint documents. Name which one you used. Write "unknown" when it cannot be measured; a guess is not an inventory. Append the table to `.agent/caching/<screen>.md` beside the trace, and answer step 3 from it: a screen with no network bytes and nothing user-specific has nothing to cache.

When `.agent/app-audit/` or `.agent/page-doctor/` already holds a report on this screen, read it first: one finding per cause, and cite the other report instead of filing the same `file:line` under a second symptom.

**3. Should this screen be cached at all?** Three questions about the data the inventory found:

| Question | If yes |
| --- | --- |
| Would a stale value make the user take a wrong action? (balance, price, stock, order state, ETA, roles) | cache for speed only |
| Does it change faster than a session? (chat, live tracking, co-editing, trading) | do not cache |
| Is it user-specific and sensitive? (tokens, OTP, payment data, health) | do not cache |

State one verdict and why: **cache it**, **cache for speed only** (revalidate on open, no action on cached data until it is fresh), or **do not cache**. The reasoning, the outright no cases and what to offer instead are in [decisions.md](references/decisions.md). Do not invent a workaround for a no.

**4. Propose the types that fit, with evidence.** From the eight types (offline, online for speed, prefetch, single flight, negative cache, pagination, shared entity, computed), recommend only the ones this screen needs, one line each, carrying what the trace actually found: "12 images in a scrolling list, so prefetch", "3 widgets reading the same endpoint, so single flight", "a paged list, so pagination", "detail screens refetching the same order, so shared entity". Name anything that looks sensitive in the same message. He picks one, two or all. The watch-outs, the two that belong on almost every screen, and the no-adding-no-dropping rule are in [strategies.md](references/strategies.md).

**5. Ask the numbers.** With the measured sizes in hand: the freshness number per content type, the ceiling and what gets evicted first, and the sensitive list for confirmation. Wait for the answers; one word is enough. A question the code can answer is not asked.

**6. Route.** One row for the source, then the policy files you actually need.

| What you found | Read | Cost |
| --- | --- | --- |
| REST: `dio`, `http`, `retrofit`, `chopper` | [api.md](references/api.md) | ≈0.8k |
| Firestore, Realtime Database, Firebase Storage | [firebase.md](references/firebase.md) | ≈0.7k |
| Supabase (`supabase_flutter`) | [supabase.md](references/supabase.md) | ≈0.7k |
| GraphQL (`graphql_flutter`, `graphql`, `ferry`) | [graphql.md](references/graphql.md) | ≈0.7k |
| Network images, avatars, thumbnails, files | [media.md](references/media.md) | ≈0.9k |
| Web, desktop, or more than one platform | [platforms.md](references/platforms.md) | ≈1.0k |
| Cache types, strategy, freshness, eviction, keys, isolation, encryption, tests | [strategies.md](references/strategies.md) | ≈2.2k |
| Gate reasoning, promises, placement, migration, sign-out, report, done when | [decisions.md](references/decisions.md) | ≈1.9k |

A normal task is the source row plus `strategies.md`: about 3.0k tokens. All eight are about 8.9k tokens, so they are never all opened. When the shape itself is the question, [examples/orders_cache_screen.dart](examples/orders_cache_screen.dart) is one full screen end to end, about 0.6k tokens, opened only then.

**7. Build at the nearest owner.** The place that already owns the read and the write, from the table in [decisions.md](references/decisions.md), and if the project already caches this data, the migration path there instead of a second store. Match the project's layout and file size; new cache code goes in the feature that owns the screen. Before adding a package, show the list with versions and why, and wait for a yes.

**8. Wire the states.** A cache hit paints with no spinner, a refresh is silent, and an error appears only when there is nothing to show. A stale marker belongs to offline screens only.

**9. Write the tests.** In the project's own setup, with the transport faked: hit, miss, failure with a cache, failure without ([strategies.md](references/strategies.md)).

**10. Verify, then report.** Airplane mode on a cold start for an offline screen; a second open for an online one; switch accounts and confirm the second account sees nothing of the first, or, in an app with no accounts, clear the store and confirm the next cold start fetches again. Close the self-check in [decisions.md](references/decisions.md): the four tests pass, the offline check ran, no second cache exists, the key carries the user id and a version, sign-out clears it, and the types in the code are exactly the ones he picked. Then the report, exactly the template there: fifteen lines, decisions and `file:line`, no code blocks.

## Cheap by design

1. `SKILL.md` is short, and the routing table shows what each reference costs before it is opened.
2. Project facts and the trace are written once to `.agent/caching/<screen>.md` and read from there after that. Nothing is re-derived.
3. Read targeted: `rg` for call sites, not whole files.
4. One snippet per reference, about fifteen lines, no variants. The rest is prose and `file:line`.
5. No restating: never re-quote the screen's code or re-describe the project.
6. Output is decisions and `file:line`, and the report is the template, not a diff.
7. Never ask what the code can answer.
