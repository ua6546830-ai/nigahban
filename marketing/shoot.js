/* Frame renderer for the marketing pieces.
 *
 *   node shoot.js reel-01.html frames/reel01 30            # every frame
 *   node shoot.js reel-01.html /tmp/pv 30 --at 1,5,9,13,19 # a contact sheet
 *
 * The page owns the clock: it exposes render(t) and TOTAL, and this script
 * only decides which t values to ask for. That split is why a render can be
 * stopped and resumed, and why a still and a video frame are the same pixels.
 */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const [page_file, outdir, fpsArg, ...rest] = process.argv.slice(2);
const fps = Number(fpsArg || 30);
const atIdx = rest.indexOf('--at');
const AT = atIdx >= 0 ? rest[atIdx + 1].split(',').map(Number) : null;
const dsf = Number((rest.find(a => a.startsWith('--dsf=')) || '--dsf=1').slice(6));

(async () => {
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: dsf });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(page_file), { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);

  const { total, w, h } = await p.evaluate(() => {
    const s = document.querySelector('.stage');
    return { total: window.TOTAL, w: s.offsetWidth, h: s.offsetHeight };
  });
  await p.setViewportSize({ width: w, height: h });
  const stage = await p.$('.stage');

  const times = AT || Array.from({ length: Math.round(total * fps) }, (_, i) => i / fps);
  let n = 0;
  for (const t of times) {
    await p.evaluate(tt => window.render(tt), t);
    const name = AT ? `at-${String(t).replace('.', '_')}.png`
                    : String(n).padStart(5, '0') + '.png';
    await stage.screenshot({ path: path.join(outdir, name) });
    n++;
    if (!AT && n % 120 === 0) process.stdout.write(`  ${n}/${times.length}\n`);
  }
  if (errs.length) console.log('PAGE ERRORS:\n' + [...new Set(errs)].join('\n'));
  console.log(`${n} frames  ${w}x${h}  ${total}s @ ${fps}fps  ->  ${outdir}`);
  await b.close();
})();
