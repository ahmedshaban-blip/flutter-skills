# GraphQL sources

Read this when the trace ends at `graphql_flutter`, `graphql`, or `ferry`.

## The client already has a cache

A GraphQL client normalizes responses into a cache keyed by `__typename` and `id`, in memory. So the job is not to add a cache, it is to set the policy and decide whether that cache survives a restart.

## Policies

| Policy | Behaviour | Use for |
| --- | --- | --- |
| `cacheFirst` | cache if present, network only when it is missing | screens where a stale answer is fine and a spinner is not |
| `cacheAndNetwork` | cache first, then the network result | stale-while-revalidate: the default for `watchQuery` |
| `cacheOnly` | cache or fail | an offline screen reading what it already has |
| `networkOnly` | network, then write to cache | money, order state, anything that must be current |
| `noCache` | network, nothing stored | one-off or sensitive queries |

Defaults in `graphql`: `watchQuery` and `watchMutation` are `cacheAndNetwork`, `query` is `cacheFirst`, `mutation` and `subscribe` are `networkOnly`. Override per call, not globally, unless the whole app shares one promise.

## Surviving a restart

An in-memory cache is empty on a cold start, so an offline screen with `cacheFirst` still shows nothing. Persist it:

- keep the normalized cache in a `hive_ce` box, loaded at client construction and written on change, or
- if the project has no persistent cache, store the query result keyed by operation name plus variables, and read that first.

Pick one. Two caches with two stories is worse than a slow first open.

## Keys and isolation

- The normalized cache is keyed by type and id, so per-user isolation comes from clearing it, not from the key.
- Clear the cache and the persisted box on sign-out. A normalized cache that outlives a session shows the previous account's objects under the same ids.
- A user id inside the query variables is not isolation if the cache is shared; the id in the response is what the cache keys on.

## Mutations

- After a mutation, update the cache instead of clearing it: `refetchQueries` for the lists that changed, or a cache write for the object the mutation returned.
- Optimistic responses make the write feel instant; roll them back on error, and say in the report that they are optimistic.
- Do not clear the whole cache after a mutation. That is the cache off.

## Subscriptions

Subscriptions are a separate transport: split the link on `isSubscription` to a `WebSocketLink`. An event updates the cache; it is not a cache itself.

## Telling the screen where the data came from

The result says whether it came from the cache, the network, or an optimistic write. Use that for the stale marker instead of firing a second request to find out.

## ferry

Same reasoning, different names: its store package is the cache. Do not put a second one next to it.

## Done when

- One cache, one policy decision per screen, documented in the report.
- The cache survives a restart when the screen is offline, or the report says it does not.
- Sign-out clears the cache and its persisted store.
- Mutations update the cache rather than clearing it.
