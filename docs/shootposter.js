/* Shoots both poster frames at 1:1. No scaling — Instagram wants the pixels. */
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1240, height: 1400 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  await p.goto('file://' + path.join(__dirname, 'poster.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  for (const [id, name] of [['feed', 'nigahban-poster-feed-1080x1350'],
                            ['story', 'nigahban-poster-story-1080x1920']]) {
    const el = await p.$('#' + id);
    const out = path.join(__dirname, name + '.png');
    await el.screenshot({ path: out });
    const box = await el.boundingBox();
    console.log(`${name}.png  ${box.width}x${box.height}`);
  }
  await b.close();
  if (errs.length) { errs.forEach(e => console.log(e)); process.exitCode = 1; }
})();
