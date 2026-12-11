/* Ask the film for exact timestamps and save each as a PNG. */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const DIR = path.join(__dirname, 'frames');
const ONLY = process.argv.slice(2).map(Number);   // optional: specific times to preview

(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--allow-file-access-from-files'] });
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const pg = await ctx.newPage();
  const errs = [];
  pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(`file://${__dirname}/film.html`);
  await pg.waitForFunction(() => document.title === 'ready', null, { timeout: 40000 });
  const { total, fps } = await pg.evaluate(() => ({ total: window.__film.total, fps: window.__film.fps }));

  if (ONLY.length) {
    for (const t of ONLY) {
      await pg.evaluate(tt => window.__film.render(tt), t);
      await pg.waitForTimeout(90);
      await pg.screenshot({ path: `/tmp/claude-0/s/453496263570/scratchpad/f-${String(t).replace('.', '_')}.png` });
    }
    console.log('preview frames at', ONLY.join(', '), errs.length ? 'ERRORS ' + errs.slice(0, 3) : 'no errors');
    await b.close(); return;
  }

  fs.rmSync(DIR, { recursive: true, force: true });
  fs.mkdirSync(DIR, { recursive: true });
  const n = Math.round(total * fps);
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await pg.evaluate(t => window.__film.render(t), i / fps);
    await pg.screenshot({ path: `${DIR}/${String(i).padStart(5, '0')}.png` });
    if (i % 100 === 0) process.stdout.write(`${i}/${n} (${((Date.now() - t0) / 1000).toFixed(0)}s) `);
  }
  console.log(`\n${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`, errs.length ? 'ERRORS ' + errs.slice(0, 3) : 'no errors');
  await ctx.close(); await b.close();
})();
