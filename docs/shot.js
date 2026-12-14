const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:794,height:1123}, deviceScaleFactor:2 });
  await p.goto('file://' + path.join(__dirname, (process.argv[2]||'brief')+'.html'), { waitUntil:'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const ps = await p.$$('.page');
  for (const i of (process.argv[3]||'0,5').split(',').map(Number))
    await ps[i].screenshot({ path: `/tmp/claude-0/s/453496263570/scratchpad/brief-p${i}.png` });
  await b.close(); console.log('ok');
})();
