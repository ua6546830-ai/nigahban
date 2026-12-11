/* Render the idle loop frame by frame. The rig is a pure function of time, so
   each frame is asked for by its exact timestamp rather than captured as fast
   as the machine happens to run -- the loop comes out the same length whether
   the box is idle or busy training a CNN. */
const { chromium } = require('playwright');
const path = require('path');

const POSE = process.argv[2] || 'present';
const FPS  = +(process.argv[3] || 30);
const LOOP = +(process.argv[4] || 4);
const DSF  = +(process.argv[5] || 2);
const DIR  = path.join(__dirname, 'out', 'frames-' + POSE);

(async () => {
  require('fs').mkdirSync(DIR, { recursive: true });
  const b = await chromium.launch({ args: ['--no-sandbox', '--allow-file-access-from-files'] });
  const ctx = await b.newContext({ viewport: { width: 420, height: 580 }, deviceScaleFactor: DSF });
  const pg = await ctx.newPage();
  await pg.goto(`file://${__dirname}/rig.html?pose=${POSE}&loop=${LOOP}`);
  await pg.waitForFunction(() => document.title === 'ready', null, { timeout: 20000 });
  const n = Math.round(FPS * LOOP);
  const fig = pg.locator('#fig');
  for (let i = 0; i < n; i++) {
    await pg.evaluate(t => window.__rig.apply(t), i / FPS);
    await fig.screenshot({ path: `${DIR}/${String(i).padStart(4, '0')}.png`, omitBackground: true });
    if (i % 20 === 0) process.stdout.write(`${i}/${n} `);
  }
  console.log('\n' + n + ' frames -> ' + DIR);
  await ctx.close(); await b.close();
})();
