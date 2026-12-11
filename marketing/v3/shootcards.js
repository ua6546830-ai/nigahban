/* Shoots the carousel: one 1080x1350 PNG a board, plus a fit report that
   says how much air each board has at the head and the foot. If a board is
   tight the report says so before it goes out, not after. */
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const HERE = __dirname;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2' };
function serve() { return new Promise(res => { const s = http.createServer((q, p) => {
  const f = path.resolve(HERE, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, ''));
  if (!f.startsWith(HERE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return p.writeHead(404).end('no');
  p.writeHead(200, { 'content-type': (MIME[path.extname(f)] || 'application/octet-stream') + '; charset=utf-8' });
  fs.createReadStream(f).pipe(p); }); s.listen(0, '127.0.0.1', () => res({ s, port: s.address().port })); }); }
(async () => {
  const { s, port } = await serve();
  const br = await chromium.launch({ args: ['--force-device-scale-factor=1', '--hide-scrollbars', '--font-render-hinting=none'] });
  const pg = await br.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(`http://127.0.0.1:${port}/carousel.html`, { waitUntil: 'load' });
  await pg.waitForFunction('window.__ready === true', { timeout: 60000 });
  const n = await pg.evaluate('window.BOARDS');
  const dir = path.join(HERE, 'out', 'carousel'); fs.mkdirSync(dir, { recursive: true });
  const stage = await pg.$('#stage');
  for (let i = 0; i < n; i++) {
    await pg.evaluate(`window.showBoard(${i})`);
    const fit = await pg.evaluate(`(() => {
      const b = document.querySelectorAll('.board')[${i}];
      const hd = b.querySelector('.hd').getBoundingClientRect();
      const ft = b.querySelector('.ft').getBoundingClientRect();
      let top = 1e9, bot = -1e9;
      b.querySelectorAll('.body *, canvas').forEach(e => {
        const r = e.getBoundingClientRect(); if (!r.height) return;
        top = Math.min(top, r.top); bot = Math.max(bot, r.bottom); });
      return { head: Math.round(top - hd.bottom), foot: Math.round(ft.top - bot) };
    })()`);
    await stage.screenshot({ path: path.join(dir, `${String(i + 1).padStart(2, '0')}.png`) });
    const ok = fit.head >= 20 && fit.foot >= 12;
    console.log(`  ${String(i + 1).padStart(2, '0')}  head ${String(fit.head).padStart(4)}px  foot ${String(fit.foot).padStart(4)}px  ${ok ? 'clear' : '** TIGHT **'}`);
  }
  if (errs.length) { console.log('--- page errors ---'); errs.slice(0, 10).forEach(e => console.log(e)); }
  await br.close(); s.close(); process.exit(errs.length ? 1 : 0);
})();
