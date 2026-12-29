#!/usr/bin/env node
// verify.mjs - local verifier for a browser game: serve the folder, open it in headless Chromium,
// record console and page errors, play a script of interactions, check the win state, write
// screenshots and verification.json. Node 20+ and Playwright: npm install --no-save playwright &&
// npx playwright install chromium (about 150 MB). Usage: node scripts/verify.mjs <game-dir>
// [--play play.json] [--entry index.html] [--out qa] [--timeout 10000] [--json] [--headed]
// Exit: 0 all checks passed, 1 a check failed, 2 the verifier could not run.

import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { FINGERPRINT, digestOf, loadPlaywright, oneLine, parseArgs, problems, serve, short } from './verify-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
async function main() {
  const args = parseArgs(process.argv.slice(2));
  const dir = path.resolve(args._[0] || '.');
  const entry = args.entry || (fs.existsSync(path.join(dir, 'index.html')) ? 'index.html' : 'game/index.html');
  const outDir = path.resolve(args.out || path.join(dir, 'qa'));
  const shotDir = path.join(outDir, 'screenshots'); await fsp.mkdir(shotDir, { recursive: true });
  const timeout = Number(args.timeout || 10000); const checks = []; const shots = []; const build = await digestOf(dir);
  const check = (id, suite, status, summary, details = {}) => { checks.push({ id, suite, status, summary, details, evidence: [] }); return checks.at(-1); };
  const verdict = (id, suite, ok, good, bad, details = {}) => check(id, suite, ok ? 'PASS' : 'FAIL', ok ? good : bad, details);

  const playFile = args.play ? path.resolve(args.play) : [path.join(dir, 'play.json'), path.resolve('play.json')].find((p) => fs.existsSync(p)); let play = null;
  verdict('entry', 'packageSafety', fs.existsSync(path.join(dir, entry)), `Entry page: ${entry}`, `No entry page at ${entry}`);
  if (playFile) {
    try { play = JSON.parse(await fsp.readFile(playFile, 'utf8')); check('play-script', 'packageSafety', 'PASS', `Play script: ${(play.steps || []).length} steps`); }
    catch (error) { check('play-script', 'packageSafety', 'FAIL', `Play script is not valid JSON: ${oneLine(error)}`); }
  } else check('play-script', 'packageSafety', 'BLOCKED', 'No play.json: write the interactions that reach the win state and the probes that show the taught rule works.');
  const pw = loadPlaywright([dir, process.cwd(), HERE]);
  if (!pw) { check('playwright', 'launch', 'BLOCKED', 'Playwright missing. Run: npm install --no-save playwright && npx playwright install chromium'); return finish(2); }
  const server = await serve(dir).catch((error) => { check('serve', 'launch', 'FAIL', `Cannot serve ${dir}: ${oneLine(error)}`); return null; });
  if (!server) return finish(2);
  const origin = `http://127.0.0.1:${server.address().port}`; const url = `${origin}/${entry}`;
  const browser = await pw.module.chromium.launch({ headless: !args.headed }).catch((error) => { check('browser', 'launch', 'BLOCKED', `Chromium did not launch: ${oneLine(error)}`); return null; });
  if (!browser) { server.close(); return finish(2); }
  const context = await browser.newContext({ viewport: play?.viewport || { width: 1280, height: 800 }, locale: play?.locale || 'en-US' });
  const page = await context.newPage();
  const consoleErrors = []; const pageErrors = []; const failed = []; const external = [];
  page.on('console', (msg) => msg.type() === 'error' && consoleErrors.push(msg.text()));
  page.on('pageerror', (error) => pageErrors.push(error.message));
  page.on('requestfailed', (request) => failed.push(request.url()));
  page.on('request', (request) => { const target = request.url(); if (!target.startsWith(origin) && !/^(data|blob):/.test(target)) external.push(target); });
  const print = async () => short(await page.evaluate(FINGERPRINT).catch(() => 'error'));
  const shoot = async (id) => {
    const file = path.join(shotDir, `${String(shots.length + 1).padStart(2, '0')}-${id.replace(/[^a-z0-9-]+/gi, '-').toLowerCase()}.png`);
    await page.screenshot({ path: file });
    shots.push({ id, path: path.relative(outDir, file).split(path.sep).join('/'), bytes: (await fsp.stat(file)).size });
    return shots.at(-1).path;
  };  const act = async (step) => {
    if (step.click) await page.click(step.click, { timeout: step.timeout || timeout });
    else if (step.clickText) await page.getByText(step.clickText).first().click({ timeout: step.timeout || timeout });
    else if (step.key || step.press) { const key = step.key || step.press; if (step.holdMs) { await page.keyboard.down(key); await page.waitForTimeout(Number(step.holdMs)); await page.keyboard.up(key); } else await page.keyboard.press(key); }
    else if (step.type) await page.fill(step.type.selector, step.type.text, { timeout: step.timeout || timeout });
    else if (step.wait) await page.waitForTimeout(Number(step.wait));
    else if (step.eval) return page.evaluate(step.eval);
    else if (step.reload) await page.reload({ waitUntil: 'load' });
    return undefined;
  };
  const started = Date.now();
  try { await page.goto(url, { waitUntil: 'load', timeout: timeout * 3 }); check('page-load', 'launch', 'PASS', `Loaded in ${Date.now() - started} ms`); }
  catch (error) { check('page-load', 'launch', 'FAIL', `Did not load: ${oneLine(error)}`); }
  if (play?.ready) {
    try { await page.waitForFunction(play.ready, null, { timeout: timeout * 3 }); check('ready', 'launch', 'PASS', `Ready: ${play.ready}`); }
    catch { check('ready', 'launch', 'FAIL', `Never ready: ${play.ready}`); }
  }  await page.waitForTimeout(Number(play?.settleMs ?? 400));
  check('render-start', 'render', 'PASS', 'Opening frame captured').evidence.push(await shoot('start'));
  const seen = await page.evaluate(`(() => { const text = document.body ? document.body.innerText.trim() : ''; return { text: text.length, canvas: !!document.querySelector('canvas'), nodes: document.querySelectorAll('*').length }; })()`).catch(() => null);
  verdict('render-content', 'render', seen && (seen.text >= 2 || seen.canvas), `Opening frame: ${seen?.text} characters of text, canvas ${seen?.canvas}`, seen ? 'The opening frame is blank: no text and no canvas' : 'The page could not be read', seen || {});
  check('render-loaded', 'render', 'PASS', 'Loaded frame captured').evidence.push(await shoot('loaded'));
  for (const [index, step] of (play?.steps || []).entries()) {
    const id = `play/${step.id || index + 1}`;
    const before = await print();
    let value;
    try { value = await act(step); } catch (error) { check(id, 'input', 'FAIL', `Action failed: ${oneLine(error)}`); continue; }
    const moved = Boolean(step.click || step.clickText || step.key || step.press || step.type);
    const after = moved ? await print() : before;
    const actual = step.expect?.eval ? await page.evaluate(step.expect.eval).catch((error) => `error: ${oneLine(error)}`) : value;
    const wrong = step.expect ? problems(actual, step.expect) : [];
    const record = step.expect
      ? verdict(id, 'input', !wrong.length, `${step.id} answered: ${JSON.stringify(actual)}`, wrong.join('; '), { actual })
      : verdict(id, 'input', !moved || after !== before, !moved ? `${step.id || 'step'} ran` : `Visible change after ${step.id}`, `No visible change after ${step.id}: the page looks identical before and after`, { before, after });
    if (step.screenshot !== false && moved) record.evidence.push(await shoot(step.id || `step-${index + 1}`));
  }
  if (!(play?.steps || []).length) check('input', 'input', 'BLOCKED', 'No interaction steps, so no input was exercised.');

  if (play?.win?.expression) {
    const limit = Number(play.win.timeoutMs || 60000); const deadline = Date.now() + limit;
    let last; let won = false;
    while (Date.now() < deadline) {
      last = await page.evaluate(play.win.expression).catch((error) => `error: ${oneLine(error)}`);
      if (last) { won = true; break; }
      await page.waitForTimeout(250);
    }
    verdict('win', 'play', won, `Win reached: ${play.win.expression}`, `Win not reached in ${limit} ms: ${play.win.expression}, last value ${JSON.stringify(last)}`, { last }).evidence.push(await shoot('win'));
  } else check('win', 'play', 'BLOCKED', 'No win condition in the play script, so reachability was not tested.');

  for (const probe of play?.mechanic || []) {
    const id = `mechanic/${probe.id || 'probe'}`;
    try {
      for (const action of probe.do || []) await act(action);
      const actual = await page.evaluate(probe.expect.eval || 'undefined');
      const wrong = problems(actual, probe.expect);
      verdict(id, 'mechanic', !wrong.length, `${probe.id} behaved as designed: ${JSON.stringify(actual)}`, wrong.join('; '), { actual, why: probe.why || null }).evidence.push(await shoot(probe.id || 'mechanic'));
    } catch (error) { check(id, 'mechanic', 'FAIL', `Probe failed: ${oneLine(error)}`); }
  }
  if (!(play?.mechanic || []).length) check('mechanic', 'mechanic', 'BLOCKED', 'No mechanic probes: the taught rule was not checked in play.');

  verdict('console-errors', 'console', !consoleErrors.length, 'No console errors', `${consoleErrors.length} console error(s): ${consoleErrors.slice(0, 2).join(' | ')}`, { errors: consoleErrors.slice(0, 20) });
  verdict('page-errors', 'console', !pageErrors.length, 'No uncaught page errors', `${pageErrors.length} uncaught error(s): ${pageErrors.slice(0, 2).join(' | ')}`, { errors: pageErrors.slice(0, 20) });
  verdict('failed-requests', 'network', !failed.length, 'Every request resolved', `${failed.length} request(s) failed: ${failed.slice(0, 2).join(' | ')}`, { failed: failed.slice(0, 20) });
  verdict('offline-assets', 'network', !external.length, 'No external requests: the game is self-contained', `Left the folder: ${[...new Set(external)].slice(0, 3).join(' | ')}`, { external: [...new Set(external)].slice(0, 20) });

  await context.close();
  await browser.close();
  server.close();
  return finish(checks.some((c) => c.status === 'FAIL') ? 1 : 0);

  function finish(code) {
    const bad = checks.filter((c) => c.status === 'FAIL'); const blocked = checks.filter((c) => c.status === 'BLOCKED');
    const suites = {};
    for (const name of [...new Set(checks.map((c) => c.suite))]) {
      const inside = checks.filter((c) => c.suite === name);
      const first = inside.find((c) => c.status !== 'PASS');
      const status = inside.some((c) => c.status === 'FAIL') ? 'FAIL' : inside.some((c) => c.status === 'BLOCKED') ? 'BLOCKED' : 'PASS';
      suites[name] = { status, summary: first ? first.summary : inside.map((c) => c.summary).join('; '), details: { checks: inside.map(({ id, status: s, summary, details }) => ({ id, status: s, summary, details })) } };
    }
    const report = {
      version: 1, game: path.basename(dir), at: new Date().toISOString(), scope: 'local', profile: 'local',
      status: bad.length ? 'FAIL' : blocked.length ? 'BLOCKED' : 'PASS',
      verifier: { name: 'game-anything/scripts/verify.mjs', node: process.version, playwright: pw?.name || null }, entry,
      buildDigest: build.digest, package: { files: build.files, bytes: build.bytes }, suites, checks, screenshots: shots,
      qualifications: { safety: checks.some((c) => c.suite === 'packageSafety' && c.status === 'FAIL') ? 'FAIL' : 'PASS', playability: suites.play ? suites.play.status : 'PENDING', review: 'PENDING', capabilities: { agents: 'NOT_APPLICABLE', environment: 'NOT_APPLICABLE', determinism: 'NOT_APPLICABLE', teaching: 'NOT_APPLICABLE', audio: 'NOT_APPLICABLE' } },
      notVerified: blocked.length ? 'Not verified\n' + blocked.map((c) => `- ${c.id} (BLOCKED) - ${c.summary}`).join('\n') : 'Not verified\n- fun, fairness, teachability, art quality, real devices, audio, long sessions, and anything the play script did not exercise.',
    };
    const file = path.join(outDir, 'verification.json');
    fs.writeFileSync(file, JSON.stringify(report, null, 1) + '\n');
    console.log(`\n${report.status}  ${report.game}  ${entry}  (${checks.length} checks)`);
    for (const c of checks) console.log(`  ${c.status.padEnd(7)} ${c.id.padEnd(26)} ${c.summary}`);
    console.log(`\nscreenshots: ${shots.length} in ${path.relative(process.cwd(), shotDir)}\nreport: ${path.relative(process.cwd(), file)}`);
    if (report.status !== 'PASS') console.log('\n' + report.notVerified);
    if (args.json) console.log(JSON.stringify(report, null, 1));
    process.exit(code);
  }
}

main().catch((error) => { console.error(error?.stack || String(error)); process.exit(2); });
