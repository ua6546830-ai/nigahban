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
  const flow = await page.evaluate(() => document.body.classList.contains('flow'));
  const pages = await page.evaluate(() => document.querySelectorAll('.page').length);
  const out = path.join(__dirname, `nigahban-${which === 'brief' ? 'briefing' : which}.pdf`);
  // A fixed-page document carries its own running head; a flowed one lets
  // Chromium draw head and foot in the margin, because the page count is
  // not known until it has been laid out.
  const f = 'font:400 7pt/1 -apple-system,Segoe UI,sans-serif;letter-spacing:.08em;'
          + 'width:100%;padding:0 17mm;color:#8a90a0;';
  await page.pdf(flow
    ? { path: out, printBackground: true, preferCSSPageSize: true,
        displayHeaderFooter: true,
        headerTemplate: `<div style="${f}text-transform:uppercase;color:#3f6dff;`
          + `display:flex;justify-content:space-between"><span>Nigahban &mdash; `
          + `HealthaCon 2027 submission</span><span>Dr Uzair Ahmad, Pharm.D</span></div>`,
        footerTemplate: `<div style="${f}display:flex;justify-content:space-between">`
          + `<span>github.com/ua6546830-ai/nigahban</span>`
          + `<span class="pageNumber"></span> / <span class="totalPages"></span></div>` }
    : { path: out, printBackground: true, preferCSSPageSize: true });
  await browser.close();
  if (errs.length) { errs.slice(0, 10).forEach(e => console.log(e)); process.exitCode = 1; }
  console.log(`${pages} pages -> ${out}`);
})();
