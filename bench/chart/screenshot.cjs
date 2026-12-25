// Saves chart/index.html as benchmarks.png. Needs Playwright with Chromium.
const { chromium } = require('playwright')
const path = require('node:path')

async function main() {
  // The bars are WebGL, which a headless browser draws in software. Modules load from files only with the first flag.
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
  const page = await browser.newPage({ viewport: { width: 1296, height: 900 }, deviceScaleFactor: 2 })
  await page.goto('file://' + path.join(__dirname, 'index.html'))
  await page.waitForSelector('body[data-ready]', { state: 'attached' })
  await page.evaluate(() => document.fonts.ready)
  await page.waitForTimeout(400)
  await page.screenshot({ path: path.join(__dirname, '..', 'benchmarks.png'), fullPage: true })
  await browser.close()
}
main()
