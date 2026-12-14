// Screenshot helper for manual review: node e2e/shot.mjs <url> <panel> <out.png> [clickText]
import puppeteer from 'puppeteer-core'

const [url, panel, out, click] = process.argv.slice(2)
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'], defaultViewport: { width: 1280, height: 900 } })
const p = await b.newPage()
const errs = []
p.on('console', m => { if (m.type() === 'error') errs.push(m.text()) })
p.on('pageerror', e => errs.push(String(e)))
await p.goto(url, { waitUntil: 'networkidle0' })
async function btn(t) {
  const [h] = await p.$$(`xpath/.//button[normalize-space()="${t}"]`)
  await h.click()
}
if (panel) await btn(panel)
if (click) { await btn(click); await new Promise(r => setTimeout(r, 2500)) }
await p.screenshot({ path: out, fullPage: true })
console.log(errs.length ? 'ERRORS: ' + errs.join(' | ') : 'no console errors')
await b.close()
