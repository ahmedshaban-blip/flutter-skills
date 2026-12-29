# The walkthrough

Read this when: Step 8 writes the summary he reads.

## Rules

- One page. `file:line` for anything he may want to open. No code blocks except a single call he has to type himself.
- Short sentences. No score, no praise, no restating the plan.
- Anything not implemented is listed as not implemented, in its own line.

## The template

```markdown
## Ads: what changed
Network: <id> (<package> <version>, checked <date>). Controller: <admob mediation | max | levelplay | none>. Direct SDKs: <names, or none>.
Implemented: <formats>. Not implemented: <formats or networks, with why>.

| Format | Placement | Trigger | Cap |
|---|---|---|---|
| banner | home | always | none |

Files: <path:line> each, one line.
Consent: <UMP yes/no, ATT yes/no, privacy options entry point: where>.
App open: <cold start only | also on resume>.
Caps: <file:line>.
Verification: <device, what served, error codes seen>.
Pre-flight: <every check PASS, and the answer for each MANUAL line>.
Outside the ad surface: <none, or what looked wrong and was reported instead of changed>.
Left for you: <ad units, app-ads.txt, store data answers>.
```

## Lines he always gets

- A new ad unit can take up to 24 hours before it serves. A first-day no-fill is not a bug.
- `app-ads.txt` at the developer website root is how buyers verify the inventory.
- Test IDs and test device IDs are gone from the build, or still in it and why.
- Which networks are only planned here, so he is not surprised later.
