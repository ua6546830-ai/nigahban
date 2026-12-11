/* Render every .stage on a page to its own PNG.
 *
 *   node cards.js carousel-02.html out/carousel-02
 *
 * Each stage's id becomes the file name, prefixed with its position, so the
 * folder sorts into posting order on its own.
 */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const [page_file, outdir, dsfArg] = process.argv.slice(2);
const dsf = Number(dsfArg || 1);

(async () => {
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: dsf });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('requestfailed', r => errs.push('404 ' + r.url().split('/').pop()));
  await p.goto('file://' + path.resolve(page_file), { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);

  const stages = await p.$$('.stage');
  let i = 0;
  for (const s of stages) {
    const id = await s.evaluate(e => e.id);
    const box = await s.boundingBox();
    await s.screenshot({ path: path.join(outdir, `${String(++i).padStart(2, '0')}-${id}.png`) });
    console.log(`  ${String(i).padStart(2, '0')}-${id}  ${Math.round(box.width)}x${Math.round(box.height)}`);
  }
  // a fit check: nothing may be taller than its stage
  const over = await p.evaluate(() => {
    const bad = [];
    for (const s of document.querySelectorAll('.stage')) {
      const inner = s.querySelector('.card-body');
      if (!inner) continue;
      const r = inner.getBoundingClientRect(), sr = s.getBoundingClientRect();
      const ft = s.querySelector('.card-foot');
      const floor = ft ? ft.getBoundingClientRect().top - 16 : sr.bottom - 86;
      const spare = Math.round(floor - r.bottom);
      if (spare < 0) bad.push(s.id + ' overflows by ' + (-spare) + 'px');
      else bad.push(s.id + ' spare ' + spare + 'px');
    }
    return bad;
  });
  console.log(over.join('\n'));
  if (errs.length) console.log('ERRORS:\n' + [...new Set(errs)].join('\n'));
  await b.close();
})();
