# Data safety: backup, restore and migration

Read this when: backup, restore, migration or an upgrade path is in scope. This is the area where a shipped mistake is unrecoverable for the user, so it gets evidence, not confidence.

## Backup

- Android: `allowBackup` and the backup rules. What is included, what is excluded, and whether tokens or a session are in the included set. A backup that carries an auth token restores a session into a different install.
- iOS: what is in the app's Documents and Application Support directories, which of it is excluded from iCloud backup, and whether a large cache is being backed up.
- A backup that is written but never rotated, or that grows with the media the user records.
- An exported file with no version field, so a later release cannot read it.

## Restore

- The restore path actually reachable in the shipped build, not only in a test.
- A restore that merges into existing data with no conflict rule: which side wins, and whether the user is told.
- A corrupt, truncated or foreign file: the error the user sees, and whether the app is left with half the data.
- A restore that runs before the app has a writable directory, or after the first screen already read an empty store.
- A restore of data from a newer version, which the current build must refuse rather than half-apply.
- Media files referenced by the restored metadata but missing from the archive.

## Migration

- The local store's schema version and where it is read. A migration that runs on open, once, and records that it ran.
- A destructive fallback: the store is dropped and recreated on a version it does not know. Name what the user loses, and whether they are warned.
- An upgrade that skips a version: v1 to v3 with no v2 step. Trace it, and say whether the code path exists.
- A column added with no default, or a renamed key with no read of the old one.
- A migration that is not idempotent, so a crash mid-way leaves the store between versions.
- A migration with no test: this is the highest-value test in the app, because the user cannot undo it.
- Server-side schema compatibility: a client that sends a field the server dropped, or reads a field the server renamed.

## What to report

One line per risk, with the file and line where the version is read, where the fallback drops data, or where the restore writes. Name the version pair it breaks on. A migration path you could not trace is `unverified`, with the exact path you would need to read.

## Evidence to quote

The `onUpgrade`, `onCreate` or `schemaVersion` line, the backup rule XML, the restore's error branch. One line each.
