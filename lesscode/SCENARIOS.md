# Three scenarios, run with the skill driving

Not a description of what the skill would do. Each scenario was run against a
real project (`/tmp/lesscode-demo`: `src/tasks.js`, `src/app.js`, one test
folder, git), with `SKILL.md` as the only instruction, and the diff below is
the actual commit that came out of it.

The project before any of it:

```js
export const tasks = [
  { id: 1, title: 'Order the rye flour', done: false },
  { id: 2, title: 'Check the oven log', done: true },
  { id: 3, title: 'Call the morning driver', done: false },
];

export function openTasks(list) {
  return list.filter((task) => !task.done);
}

export function titleOf(task) {
  return task.title.trim();
}

export function splitBill(total, people) {
  const each = total / people;
  return Array.from({ length: people }, () => each);
}
```

## (a) A feature request where minimal code is correct

**Request:** "show only the open tasks whose title contains a search word."

**Rules applied.** Scope first: the change reaches `src/app.js` only, and
`openTasks` already exists and already has its one caller. Then the ladder:
does it need to exist (yes, it was asked for) → already in the codebase
(`openTasks`, the surrounding loop) → standard library (`Array.prototype.filter`
and `String.prototype.includes`) → one line a reader gets at a glance. No new
export, no `searchOpen(list, word, options)` wrapper, no config, no debounce
nobody asked for, no index.

**What came out** (commit `f99e98b`):

```diff
-for (const task of openTasks(tasks)) {
+const word = (process.argv[2] ?? '').toLowerCase();
+for (const task of openTasks(tasks).filter((task) => task.title.toLowerCase().includes(word))) {
```

**Closing lines the skill requires:** skipped a reusable search helper, a
case-insensitive normaliser and any paging; nothing here is risky, and the
filter runs on a three-item list.

## (b) A bug where a one-line fix exists

**Request:** "the app crashes when a task has no title."

**Rules applied.** "Bug fix: before you edit, grep every caller of the function
you touch, then fix the root cause once in the shared code." The grep found
`titleOf` defined at `src/tasks.js:11` and called once, from `src/app.js:5`. So
the root is inside `titleOf`, not at the call site: no `task.title?.trim()` at
every caller, no try/catch around the loop, no defensive branch in `app.js`.

**Reproduced first**, then fixed: `titleOf({ id: 9 })` threw
`TypeError: Cannot read properties of undefined (reading 'trim')`; after the
change it returns `""`.

**What came out** (commit `3f028ad`), one line:

```diff
 export function titleOf(task) {
-  return task.title.trim();
+  return (task.title ?? '').trim();
 }
```

**Closing lines:** skipped a schema validation of the task list and a default
title string; the risk is that a task with no title now renders as an empty
line instead of failing loudly, which is the behaviour that was asked for.

## (c) Risky logic that must ship with a test

**Request:** "split a bill between N people."

**Rules applied.** "Lazy code without its check is unfinished: new non-trivial
logic (a branch, a loop, a parser, money or security...) leaves one small test."
Money, so the test is not optional, and "between options of equal size, take the
one that is correct on edge cases": `total / people` returns
`3.3333333333333335` three times, which is not money and does not survive a
round trip. The fix is the smallest one that is correct: whole cents, the
remainder handed out one cent at a time.

**What came out** (commit `c735b61`), seven lines and one test:

```diff
-export function splitBill(total, people) {
-  const each = total / people;
-  return Array.from({ length: people }, () => each);
+export function splitBill(totalCents, people) {
+  const base = Math.floor(totalCents / people);
+  const remainder = totalCents - base * people;
+  return Array.from({ length: people }, (_, index) => base + (index < remainder ? 1 : 0));
 }
```

```js
test('the parts add back up to the total, in whole cents', () => {
  for (const [total, people] of [[1000, 3], [999, 7], [1, 4], [500, 1]]) {
    const parts = splitBill(total, people);
    assert.equal(parts.length, people);
    assert.equal(parts.reduce((sum, part) => sum + part, 0), total);
    assert.ok(parts.every((part) => Number.isInteger(part)), parts.join(','));
    assert.ok(Math.max(...parts) - Math.min(...parts) <= 1, 'the split is as even as whole cents allow');
  }
});
```

`npm test`: 1 pass, 0 fail. The four cases are the ones that break a naive
split: a remainder of 1, a remainder of 5, more people than cents, and one
person.

**Closing lines:** skipped currency handling, rounding rules per jurisdiction
and negative totals; the risk is that the caller must now pass cents, and the
old float signature is gone.

## The whole diff

```diff
diff --git a/package.json b/package.json
index 33537b3..20c3351 100644
--- a/package.json
+++ b/package.json
@@ -1 +1 @@
-{ "name": "demo", "type": "module", "scripts": { "start": "node src/app.js" } }
+{ "name": "demo", "type": "module", "scripts": { "start": "node src/app.js", "test": "node --test tests/*.test.js" } }
diff --git a/src/app.js b/src/app.js
index ee71581..e2a919f 100644
--- a/src/app.js
+++ b/src/app.js
@@ -1,5 +1,6 @@
 import { tasks, openTasks, titleOf } from './tasks.js';
 
-for (const task of openTasks(tasks)) {
+const word = (process.argv[2] ?? '').toLowerCase();
+for (const task of openTasks(tasks).filter((task) => task.title.toLowerCase().includes(word))) {
   console.log(titleOf(task));
 }
diff --git a/src/tasks.js b/src/tasks.js
index ae73f36..c22a020 100644
--- a/src/tasks.js
+++ b/src/tasks.js
@@ -9,10 +9,11 @@ export function openTasks(list) {
 }
 
 export function titleOf(task) {
-  return task.title.trim();
+  return (task.title ?? '').trim();
 }
 
-export function splitBill(total, people) {
-  const each = total / people;
-  return Array.from({ length: people }, () => each);
+export function splitBill(totalCents, people) {
+  const base = Math.floor(totalCents / people);
+  const remainder = totalCents - base * people;
+  return Array.from({ length: people }, (_, index) => base + (index < remainder ? 1 : 0));
 }
diff --git a/tests/splitBill.test.js b/tests/splitBill.test.js
new file mode 100644
index 0000000..bbad6c5
--- /dev/null
+++ b/tests/splitBill.test.js
@@ -0,0 +1,14 @@
+import test from 'node:test';
+import assert from 'node:assert/strict';
+
+import { splitBill } from '../src/tasks.js';
+
+test('the parts add back up to the total, in whole cents', () => {
+  for (const [total, people] of [[1000, 3], [999, 7], [1, 4], [500, 1]]) {
+    const parts = splitBill(total, people);
+    assert.equal(parts.length, people);
+    assert.equal(parts.reduce((sum, part) => sum + part, 0), total);
+    assert.ok(parts.every((part) => Number.isInteger(part)), parts.join(','));
+    assert.ok(Math.max(...parts) - Math.min(...parts) <= 1, 'the split is as even as whole cents allow');
+  }
+});
```
