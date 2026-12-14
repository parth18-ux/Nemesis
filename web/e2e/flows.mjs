// End-to-end checks against a running server (default http://127.0.0.1:8012). Usage: node e2e/flows.mjs [url] [shotDir]
// Each flow drives the real UI and asserts on visible text; screenshots are saved for review. Exit code 1 on any failure.
import puppeteer from 'puppeteer-core'

const url = process.argv[2] ?? 'http://127.0.0.1:8012/'
const dir = process.argv[3] ?? '/tmp'
const TIF = new URL('../../data_external/sem_tif/D200_100.tif', import.meta.url).pathname
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'], defaultViewport: { width: 1280, height: 900 } })
let failed = 0

async function flow(name, fn) {
  const p = await b.newPage(); const errs = []
  p.on('pageerror', e => errs.push(String(e)))
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()) })
  await p.goto(url, { waitUntil: 'networkidle0' })
  try {
    await fn(p)
    if (errs.length) throw new Error('console errors: ' + errs.join(' | '))
    console.log('PASS', name)
  } catch (e) { failed++; console.log('FAIL', name, '-', e.message) }
  await p.screenshot({ path: `${dir}/e2e_${name}.png`, fullPage: true }); await p.close()
}
const click = async (p, t) => { const [h] = await p.$$(`xpath/.//button[normalize-space()="${t}"]`); if (!h) throw new Error(`no button ${t}`); await h.click() }
const text = (p, t, timeout = 30000) => p.waitForFunction(s => document.body.innerText.includes(s), { timeout }, t)

await flow('predict', async p => {
  await click(p, 'Predict βmax'); await text(p, 'Within the validated domain'); await text(p, '90% interval')
})
await flow('predict_refh_flagged', async p => {
  await p.select('form select:nth-of-type(1)', 'Water'); const sel = (await p.$$('form select'))[1]; await sel.select('REF-H')
  await click(p, 'Predict βmax'); await text(p, 'Outside the validated domain')
})
await flow('sem', async p => {
  await click(p, 'SEM'); const inp = await p.$('input[type=file]'); await inp.uploadFile(TIF)
  const nums = await p.$$('form input[type=number]'); await nums[2].click({ clickCount: 3 }); await nums[2].type('168')
  await click(p, 'Measure surface'); await text(p, '0.295')
})
await flow('compare', async p => {
  await click(p, 'Design'); await click(p, 'Rank surfaces'); await text(p, 'REF-H'); await text(p, 'outside')
})
await flow('design', async p => {
  await click(p, 'Design'); await click(p, 'Design a texture'); await click(p, 'Search designs'); await text(p, 'unmade design')
})
await flow('recommend', async p => {
  await click(p, 'Design'); await click(p, 'Next experiment'); await click(p, 'Suggest next surface'); await text(p, 'family', 60000); await text(p, '%')
})
await flow('data', async p => {
  await click(p, 'Data'); await text(p, 'measured'); await text(p, 'rows shown')
  await p.select('.form select', 'loso'); await text(p, 'perfect prediction')
})
await flow('runs', async p => {
  await click(p, 'Runs'); await p.waitForSelector('tbody tr td code'); const [row] = await p.$$('tbody tr'); await row.click(); await text(p, '"params"')
})
await b.close()
process.exit(failed ? 1 : 0)
