/* Render the carousel: one page, eight stills at 1080x1350.
   Also reports, per board, how much clear space is left between the last
   line of copy and the footer — a board with a negative figure is a board
   where the type has landed on the credit line.           node shootcards.js */
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };

function serve() {
  return new Promise(res => {
    const s = http.createServer((req, rep) => {
      const f = path.resolve(HERE, decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, ''));
      if (!f.startsWith(HERE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { rep.writeHead(404).end('no'); return; }
      rep.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' });
      fs.createReadStream(f).pipe(rep);
    });
    s.listen(0, '127.0.0.1', () => res({ s, port: s.address().port }));
  });
}

(async () => {
  const { s, port } = await serve();
  const browser = await chromium.launch({ args: [
    '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist', '--force-device-scale-factor=1', '--font-render-hinting=none'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('CONSOLE ' + m.text()); });

  await page.goto(`http://127.0.0.1:${port}/carousel.html`, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction('window.__ready === true', { timeout: 120000 });
  const n = await page.evaluate('window.CARDS');

  const dir = path.join(HERE, 'out', 'carousel');
  fs.mkdirSync(dir, { recursive: true });

  for (let i = 0; i < n; i++) {
    await page.evaluate(`window.renderCard(${i})`);
    const fit = await page.evaluate(`(() => {
      const b = document.getElementById('body').getBoundingClientRect();
      const f = document.getElementById('foot2').getBoundingClientRect();
      const h = document.getElementById('head').getBoundingClientRect();
      return { top: Math.round(b.top - h.bottom), bottom: Math.round(f.top - b.bottom),
               left: Math.round(b.left), right: Math.round(1080 - b.right) };
    })()`);
    await page.locator('#board').screenshot({ path: path.join(dir, `${String(i + 1).padStart(2, '0')}.png`) });
    const bad = fit.top < 16 || fit.bottom < 16;
    console.log(`  ${String(i + 1).padStart(2, '0')}  head-gap ${String(fit.top).padStart(5)}  ` +
                `foot-gap ${String(fit.bottom).padStart(5)}  ${bad ? 'COLLIDES' : 'clear'}`);
  }

  if (errs.length) { console.log('--- page errors ---'); errs.slice(0, 10).forEach(e => console.log(e)); }
  await browser.close();
  s.close();
  process.exit(errs.length ? 1 : 0);
})();
