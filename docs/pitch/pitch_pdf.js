const { chromium } = require('playwright'), path = require('path');
(async () => { const b = await chromium.launch(), p = await b.newPage(), bad = [];
  p.on('requestfailed', r => bad.push(r.url())); await p.goto('file://' + path.join(__dirname, 'pitch.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  const f = 'font:7.5pt Arial,sans-serif;width:100%;padding:0 18mm;color:#4d5468;display:flex;justify-content:space-between';
  await p.pdf({ path: path.join(__dirname, 'nigahban-pitch-document.pdf'), printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true, tagged: true, outline: true,
    headerTemplate: '<span></span>', footerTemplate: `<div style="${f}"><span>Nigahban · Dr Uzair Ahmad, Pharm.D</span><span class="pageNumber"></span></div>` });
  await b.close(); if (bad.length) { console.log(bad); process.exit(1); } })();
