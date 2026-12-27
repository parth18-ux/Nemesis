// Browser journeys on the production build against the real FastAPI backend, with nothing mocked except the
// failure cases. Needs `npm run build`, the repo venv and Playwright (global install is fine):
//   npm run e2e            all journeys
//   npm run e2e -- sem     only journeys whose name contains "sem"
//   E2E_URL=https://…      run against a deployment instead of starting a server (a Vercel share link works too)
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = dirname(fileURLToPath(import.meta.url)), repo = join(here, '../..');
const axe = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const only = process.argv.slice(2).filter(a => !a.startsWith('--')), port = 8031;
const target = new URL(process.env.E2E_URL ?? `http://127.0.0.1:${port}`), base = target.origin;

let server, tmp;
if (!process.env.E2E_URL) {
  tmp = mkdtempSync(join(tmpdir(), 'nemesis-e2e-'));
  server = spawn(join(repo, 'venv/bin/python'), ['-m', 'uvicorn', 'di3.api.app:app', '--port', String(port), '--log-level', 'warning'], { cwd: repo, env: { ...process.env, DI3_VAR: tmp }, stdio: ['ignore', 'ignore', 'inherit'] });
  for (let i = 0; ; i++) { try { if ((await fetch(`${base}/api/health`)).ok) break } catch { /* starting */ } if (i > 120) throw Error('API did not start'); await new Promise(r => setTimeout(r, 500)) }
}
const browser = await chromium.launch(process.env.E2E_URL && process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {});
// one visit first: a share link of a protected preview sets the cookie that every later request needs
const door = await browser.newContext(); await (await door.newPage()).goto(target.href); const storageState = await door.storageState();
const get = async path => (await door.request.get(base + '/api' + path)).json();
const post = (path, body) => door.request.post(base + '/api' + path, { data: body });
const water = { D_mm: 2.5, V: 1.2, rho: 997.2375, mu: 0.000943923, sigma: 0.07246 };
const PAGES = ['/', '/physics', '/predict', '/validation', '/validation?split=losfo', '/validation?split=external&model=biroun', '/dashboard', '/compare', '/wettability', '/design', '/design?tab=inverse', '/design?tab=design', '/design?tab=recommend', '/design?tab=catalogue', '/sem', '/data', '/research', '/research?tab=studies', '/research?tab=methods', '/phenomena', '/cfd', '/video', '/runs'];
const button = (p, name) => p.getByRole('button', { name }).first();
const predict = async p => { await button(p, /^Predict β/).click(); await p.getByTestId('beta').waitFor() };

const T = {
  async 'prediction: named surface shows the API answer, curve and run'(p) {
    await p.goto(base + '/predict'); await predict(p);
    const a = await (await post('/predict', { ...water, surface: 'D200', model: 'baseline' })).json();
    assert.equal(await p.getByTestId('beta').textContent(), a.beta_max.toFixed(3));
    assert.equal(await p.getByTestId('interval').textContent(), `${a.interval.lower.toFixed(3)} to ${a.interval.upper.toFixed(3)}`);
    await p.getByRole('img', { name: /against impact velocity/ }).waitFor();
    const run = p.getByText('Stored as run').first().getByRole('link'); await run.click();
    await p.getByRole('heading', { name: /^Prediction / }).waitFor(); assert.equal(await p.getByTestId('beta').textContent(), a.beta_max.toFixed(3));
    await button(p, 'Open in prediction lab').click(); await p.waitForURL(/\/predict$/); assert.equal(await p.getByLabel(/^D₀/).inputValue(), '2.5');
  },
  async 'prediction: custom surface and out of domain warning'(p) {
    await p.goto(base + '/predict'); await p.getByRole('combobox', { name: 'Model', exact: true }).selectOption('unified_laan'); await p.getByRole('combobox', { name: 'Surface', exact: true }).selectOption('custom');
    await p.getByLabel(/^V /).fill('5'); await predict(p);
    await p.getByText('Outside validated domain').first().waitFor(); await p.getByText('Why the reliability check flags this').waitFor();
  },
  async 'prediction: invalid input never leaves the page'(p) {
    const sent = []; p.on('request', r => r.method() === 'POST' && sent.push(r.url())); await p.goto(base + '/predict');
    for (const v of ['0', '-2', '', '21']) { await p.getByLabel(/^D₀/).fill(v); assert.ok(await button(p, /^Predict β/).isDisabled(), `D0 = "${v}"`) }
    assert.deepEqual(sent, []);
  },
  async 'prediction: server error, unreachable server, then recovery'(p) {
    await p.goto(base + '/predict'); let mode = 500;
    await p.route('**/api/predict', r => mode === 500 ? r.fulfill({ status: 500, body: '<pre>Traceback File "x.py"</pre>' }) : mode === 0 ? r.abort() : r.continue());
    await button(p, /^Predict β/).click(); await p.getByText('the server failed to answer').waitFor(); assert.equal(await p.getByText('Traceback').count(), 0);
    mode = 0; await button(p, /^Predict β/).click(); await p.getByText(/could not reach the API/).waitFor(); assert.equal(await p.getByTestId('beta').count(), 0);
    mode = 1; await button(p, 'Try again').click(); await p.getByTestId('beta').waitFor();
  },
  async 'compare: every model against the baseline'(p) {
    await p.goto(base + '/compare'); await button(p, 'Compare 6 models').click(); await p.locator('.tbl tbody tr').nth(5).waitFor();
    const a = await (await post('/compare', { ...water, surface: 'D200', models: ['matern52'] })).json();
    assert.ok((await p.locator('.tbl tbody tr', { hasText: 'Matérn 5/2' }).textContent()).includes(a[0].beta_max.toFixed(3)));
  },
  async 'wettability: contact angle changes the answer'(p) {
    await p.goto(base + '/wettability'); const beta = async th => { await p.getByLabel(/^Advancing contact angle θ/).fill(th); const r = p.waitForResponse('**/wettability/predict'); await button(p, /^Predict on/).click(); const j = await (await r).json(); await p.getByText(j.beta_max.toFixed(3), { exact: true }).first().waitFor(); return j.beta_max };
    assert.notEqual(await beta('60'), await beta('150'));
  },
  async 'design: rank, spread to surface, search and recommend'(p) {
    await p.goto(base + '/design'); await button(p, /^Rank all/).click(); await p.getByRole('img', { name: /Surfaces ranked/ }).waitFor();
    await p.getByRole('tab', { name: 'Spread to surface' }).click(); await button(p, /^Find/).click(); await p.getByText(/surfaces reach the target/).waitFor();
    await p.getByLabel(/^Target β/).fill('9'); await button(p, /^Find/).click(); await p.getByText('No measured surface reaches this target').waitFor();
    await p.getByRole('tab', { name: 'Design across fluids' }).click(); await button(p, /Water/).click(); await button(p, /91 wt%/).click(); await button(p, 'Search designs').click(); await p.getByText(/^Best:/).waitFor({ timeout: 60000 });
    await p.getByRole('tab', { name: 'Next experiment' }).click(); await button(p, 'Recommend experiments').click(); await p.locator('ol li').first().waitFor({ timeout: 60000 });
  },
  async 'sem: sample is measured, mask shown, φ handed to the prediction lab'(p) {
    await p.goto(base + '/sem'); await button(p, 'D200 textured').click(); await p.locator('figure img').first().waitFor(); await button(p, 'Measure φ').click();
    await p.getByRole('img', { name: /Texture mask/ }).waitFor({ timeout: 60000 }); const phi = +(await p.getByTestId('phi').textContent()); assert.ok(phi > 0 && phi < 1);
    await button(p, 'Predict with this φ').click(); await p.waitForURL(/predict/); assert.ok(Math.abs(+(await p.getByLabel(/^Plateau fraction φ/).inputValue()) - phi) < 0.001);
  },
  async 'sem: bad files are refused with a reason'(p) {
    await p.goto(base + '/sem'); const f = p.getByLabel('SEM image file');
    await f.setInputFiles({ name: 'a.svg', mimeType: 'image/svg+xml', buffer: Buffer.from('<svg/>') }); await p.getByText(/Only TIFF, PNG or JPEG/).waitFor();
    await f.setInputFiles({ name: 'fake.png', mimeType: 'image/png', buffer: Buffer.from('not an image') }); await p.getByText('Cannot preview this file').waitFor();
    await button(p, 'Measure φ').click(); await p.getByText('Measurement failed').waitFor(); assert.equal(await p.getByTestId('phi').count(), 0);
  },
  async 'data: filter, page and export'(p) {
    await p.goto(base + '/data'); await p.getByRole('combobox', { name: 'Surface', exact: true }).selectOption('D200'); await p.getByRole('combobox', { name: 'Fluid', exact: true }).selectOption('0');
    const n = (await get('/data?surface=D200&glycerol=0&per_page=1')).total; await p.getByRole('button', { name: `CSV (${n})` }).waitFor();
    const [d] = await Promise.all([p.waitForEvent('download'), p.getByRole('button', { name: `CSV (${n})` }).click()]);
    assert.equal(readFileSync(await d.path(), 'utf8').trim().split('\n').length, n + 1);
    await p.getByRole('button', { name: /CFD sweep/ }).click(); await p.getByText('Simulated data').waitFor(); await p.getByRole('img', { name: /Simulated beta max/ }).waitFor();
  },
  async 'research: every result file loads'(p) {
    for (const t of ['evidence', 'studies', 'methods']) { await p.goto(`${base}/research?tab=${t}`); await p.waitForLoadState('networkidle'); assert.equal(await p.locator('.alert.bad').count(), 0, t) }
    assert.ok(await p.locator('.katex').count() > 5);
  },
  async 'phenomena: an unsupported fluid is refused with the reason'(p) {
    await p.goto(base + '/phenomena'); await p.getByRole('combobox', { name: 'Fluid behaviour', exact: true }).selectOption('viscoelastic'); await button(p, 'Check').click(); await p.getByText('Refused').waitFor();
    await p.getByRole('combobox', { name: 'Fluid behaviour', exact: true }).selectOption('newtonian'); await button(p, 'Check').click(); await p.getByText(/^Accepted/).waitFor();
  },
  async 'cfd: says when no solver is installed and shows the saved sweep'(p) {
    const { services } = await get('/health'); await p.goto(base + '/cfd'); await p.getByTestId('cfd-beta').waitFor(); await p.getByText('Precomputed simulation').waitFor();
    if (services.cfd.available) return console.log('    (a solver is installed here: the unavailable state was not exercised)');
    await p.getByText('Live simulation is not available on this server').waitFor(); assert.ok(await button(p, 'Solver not installed here').isDisabled());
    assert.equal((await post('/cfd/jobs', { ...water, theta: 160 })).status(), 503);
  },
  async 'runs: compare two predictions, open a missing one'(p) {
    for (const V of ['0.8', '1.4']) { await p.goto(base + '/predict'); await p.getByLabel(/^V /).fill(V); await predict(p) }
    await p.goto(base + '/runs'); await p.getByRole('combobox', { name: 'Run type', exact: true }).selectOption('predict'); const c = p.getByRole('checkbox'); await c.nth(1).waitFor(); await c.nth(0).check(); await c.nth(1).check();
    await p.getByText('Comparing 2 runs').waitFor();
    await p.goto(base + '/runs?open=000000000000'); await p.getByText('This run is no longer stored').waitFor();
  },
  async 'video: the synthetic clip gives its known answer'(p) {
    await p.goto(base + '/video'); await button(p, /^Try the/).click(); const v = p.getByTestId('video-V'); await v.waitFor({ timeout: 60000 }); assert.ok(Math.abs(parseFloat(await v.textContent()) - 1.2) < 0.05);
  },
  async 'video: a device that skips frames is noticed, and the answer is still right'(p) {
    await p.goto(base + '/video'); await p.evaluate(() => { const end = performance.now() + 5000, jam = () => { const t = performance.now(); while (performance.now() - t < 150); if (t < end) setTimeout(jam, 20) }; jam() });
    await button(p, /^Try the/).click(); const v = p.getByTestId('video-V'); await v.waitFor({ timeout: 90000 }); assert.ok(Math.abs(parseFloat(await v.textContent()) - 1.2) < 0.05, `V ${await v.textContent()}`); await p.getByText('54', { exact: true }).waitFor();
  },
  async 'labs: physics scenario uses the API answer, plays, and refuses unsupported fluids'(p) {
    await p.goto(base + '/physics'); await button(p, 'Run scenario').click(); await p.getByTestId('scenario-beta').waitFor();
    const a = await (await post('/predict', { ...water, surface: 'D200', model: 'baseline' })).json(); assert.equal(await p.getByTestId('scenario-beta').textContent(), a.beta_max.toFixed(3));
    await button(p, /Maximum spread/).click(); await p.getByText(`= ${a.beta_max.toFixed(3)} D₀`).waitFor(); await p.getByText('Schematic motion').waitFor(); await p.getByRole('table', { name: /Closest measured/ }).waitFor();
    await p.getByRole('combobox', { name: 'Fluid behaviour', exact: true }).selectOption('viscoelastic'); await p.getByText('No supported model for this fluid').waitFor(); assert.ok(await button(p, 'Run scenario').isDisabled());
  },
  async 'labs: every validation split shows the API metrics, record and export'(p) {
    for (const s of ['loso', 'lofo', 'losfo', 'refh', 'external']) {
      await p.goto(`${base}/validation?split=${s}`); const a = await get(`/validation/${s}`); await p.getByTestId('v-rmse').waitFor(); assert.equal(await p.getByTestId('v-rmse').textContent(), a.metrics.rmse.toFixed(4), s);
      await p.getByRole('img', { name: /identity line/ }).waitFor(); await p.getByText(a.record.file, { exact: true }).waitFor();
    }
    const [d] = await Promise.all([p.waitForEvent('download'), button(p, 'Export CSV').click()]); assert.match(d.suggestedFilename(), /^external_/);
  },
  async 'labs: dashboard lists leaderboard, datasets, experiments, tests and roadmap'(p) {
    const [a, l] = await Promise.all([get('/programme'), get('/leaderboard')]); await p.goto(base + '/dashboard'); await p.getByRole('heading', { name: 'Research roadmap' }).waitFor();
    const best = l.rows.filter(r => r.target === 'beta' && r.split === 'LOSO').sort((x, y) => x.rmse - y.rmse)[0]; await p.getByRole('cell', { name: best.rmse.toFixed(4) }).first().waitFor();
    assert.equal(await p.locator('#datasets tbody tr').count(), a.datasets.length); await p.getByLabel('Filter experiments').fill('losfo'); assert.equal(await p.locator('#experiments tbody tr').count(), 3);
    await button(p, 'p5_unified_laan__losfo').click(); await p.getByText('python -m di3.run p5_unified_laan__losfo').waitFor(); assert.equal(await p.locator('.lane li').count(), a.roadmap.length); assert.ok(a.checks.every(c => c.ok || c.key === 'tags'), JSON.stringify(a.checks.filter(c => !c.ok)));
  },
  async 'mobile: menu, Escape and navigation at 390 px, no sideways scroll on any page'(p) {
    await p.setViewportSize({ width: 390, height: 844 }); await p.goto(base + '/'); const nav = p.getByRole('navigation', { name: 'Main' });
    assert.equal(await nav.count(), 0, 'closed menu must be hidden from keyboard and screen readers');
    await button(p, 'Open navigation').click(); await nav.waitFor(); await p.keyboard.press('Escape'); await nav.waitFor({ state: 'hidden' });
    await button(p, 'Open navigation').click(); await nav.getByRole('link', { name: 'Data explorer' }).click(); await p.waitForURL(/data$/); await nav.waitFor({ state: 'hidden' });
    for (const u of PAGES) { await p.goto(base + u); await p.waitForLoadState('networkidle'); assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `sideways scroll on ${u}`) }
  },
  async 'tablet: no sideways scroll on any page at 820 px'(p) {
    await p.setViewportSize({ width: 820, height: 1180 });
    for (const u of PAGES) { await p.goto(base + u); await p.waitForLoadState('networkidle'); assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `sideways scroll on ${u}`) }
  },
  async 'keyboard: skip link and tab arrows'(p) {
    await p.goto(base + '/design'); await p.getByRole('tab').first().waitFor(); await p.evaluate(() => document.activeElement.blur()); await p.keyboard.press('Tab');
    await p.getByRole('tab', { name: 'Rank measured surfaces' }).focus(); await p.keyboard.press('ArrowRight'); await p.waitForURL(/tab=inverse/);
    assert.equal(await p.evaluate(() => document.activeElement.textContent), 'Spread to surface');
  },
  ...Object.fromEntries(['dark', 'light'].map(theme => [`accessibility: axe WCAG A and AA on every page, ${theme}`, async p => {
    await p.addInitScript(t => localStorage.setItem('di-theme', t), theme); await p.emulateMedia({ reducedMotion: 'reduce' }); /* no fades: contrast is judged at full opacity */ const bad = new Set();
    for (const u of PAGES) {
      await p.goto(base + u); await p.waitForLoadState('networkidle'); await p.evaluate(axe);
      const r = await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }));
      for (const v of r.violations) for (const n of v.nodes) bad.add(`${v.id}: ${n.any[0]?.message ?? v.help} (${u} ${n.target})`);
    }
    assert.equal(bad.size, 0, `${bad.size} problems\n${[...bad].join('\n')}`);
  }])),
};

const todo = Object.entries(T).filter(([n]) => !only.length || only.some(o => n.includes(o))); let failed = 0; const results = [];
async function worker() {
  for (let t; (t = todo.shift());) {
    const ctx = await browser.newContext({ storageState, viewport: { width: 1360, height: 900 }, acceptDownloads: true }), p = await ctx.newPage(), start = Date.now(), errs = [];
    p.setDefaultTimeout(20000); p.on('pageerror', e => errs.push(e.message));
    try { await t[1](p); assert.deepEqual(errs, [], 'uncaught page errors'); console.log(`ok   ${t[0]} (${Date.now() - start} ms)`); results.push({ name: t[0], state: 'pass', reason: null }) }
    catch (e) { failed++; results.push({ name: t[0], state: 'fail', reason: String(e.message).split('\n')[0] }); console.log(`FAIL ${t[0]}\n     ${String(e.message).split('\n').slice(0, 60).join('\n     ')}`) }
    await ctx.close();
  }
}
const total = todo.length; await Promise.all([worker(), worker(), worker()]);
await browser.close(); server?.kill(); if (tmp) rmSync(tmp, { recursive: true, force: true });
const out = process.argv.find(a => a.startsWith('--json='))?.slice(7); if (out) writeFileSync(out, JSON.stringify(results, null, 1)); // read by di3/status.py
console.log(`${total - failed} of ${total} journeys passed`); process.exit(failed ? 1 : 0);
