/* Renders the briefing to PDF with the same Chromium that renders the films.
   Playwright's pdf() honours @page size, so A4 comes from brief.css. */
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const which = process.argv[2] || 'brief';
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  await page.goto('file://' + path.join(__dirname, which + '.html'),
                  { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const pages = await page.evaluate(() => document.querySelectorAll('.page').length);
  const out = path.join(__dirname, `nigahban-${which === 'brief' ? 'briefing' : which}.pdf`);
  await page.pdf({ path: out, printBackground: true, preferCSSPageSize: true });
  await browser.close();
  if (errs.length) { errs.slice(0, 10).forEach(e => console.log(e)); process.exitCode = 1; }
  console.log(`${pages} pages -> ${out}`);
})();
