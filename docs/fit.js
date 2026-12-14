const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:900,height:1200} });
  await p.goto('file://' + path.join(__dirname, (process.argv[2]||'brief') + '.html'), { waitUntil:'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const r = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s,i) => {
    const pad = parseFloat(getComputedStyle(s).paddingBottom);
    let low = 0, el = null;
    for (const c of s.children) { const b = c.getBoundingClientRect(), sb = s.getBoundingClientRect();
      if (c.classList.contains('rf') || c.classList.contains('rh')) continue;
      if (b.bottom - sb.top > low) { low = b.bottom - sb.top; el = c.className || c.tagName; } }
    return { i, h: Math.round(s.getBoundingClientRect().height), content: Math.round(low),
             slack: Math.round(s.getBoundingClientRect().height - pad - low), last: el };
  }));
  r.forEach(x => console.log(`page ${x.i}  box ${x.h}  content ends ${x.content}  slack ${x.slack}px  (${x.last})`));
  await b.close();
})();
