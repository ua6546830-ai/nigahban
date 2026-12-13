/* Does it actually work with no network?

   The app claims "offline" twice: in its pitch and on its own status chip.
   This proves it rather than asserting it. Load the page once, let the
   service worker finish copying itself and both 17 MB graphs into the
   browser, then kill the network at the browser level — not at the server,
   so nothing can be served by accident — reload, and screen an eye.

     node src/offlinetest.js

   Exit 1 if anything about that fails.
*/
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', 'app');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png',
  '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.webmanifest': 'application/manifest+json', '.mjs': 'text/javascript', '.txt': 'text/plain' };

const out = []; let bad = 0;
const ok = (n, c, d = '') => { const l = `${c ? 'PASS' : 'FAIL'}  ${n}${d ? '  — ' + d : ''}`; console.log(l); out.push(l); if (!c) bad++; };

const asked = [];
function serve() {
  return new Promise(res => {
    const s = http.createServer((q, p) => {
      asked.push(q.url);
      const f = path.resolve(ROOT, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, '') || 'index.html');
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return p.writeHead(404).end('no');
      const ct = MIME[path.extname(f)] || 'application/octet-stream';
      p.writeHead(200, {
        'content-type': ct + (/^(text|application\/(json|javascript|manifest))/.test(ct) ? '; charset=utf-8' : ''),
        'cross-origin-opener-policy': 'same-origin',
        'cross-origin-embedder-policy': 'require-corp',
        'cross-origin-resource-policy': 'cross-origin',
        'service-worker-allowed': '/',
      });
      fs.createReadStream(f).pipe(p);
    });
    s.listen(0, '127.0.0.1', () => res({ s, port: s.address().port }));
  });
}

(async () => {
  const { s, port } = await serve();
  const br = await chromium.launch();
  const ctx = await br.newContext({ viewport: { width: 430, height: 932 } });
  const pg = await ctx.newPage();
  const url = `http://127.0.0.1:${port}/index.html`;

  // --- visit one: online, and let the worker finish copying everything
  await pg.goto(url, { waitUntil: 'load', timeout: 60000 });
  await pg.waitForSelector('#samples button', { timeout: 60000 });
  const reg = await pg.evaluate(() => navigator.serviceWorker.getRegistration().then(r => !!r));
  ok('a service worker registers', reg);

  await pg.waitForFunction(() => {
    const c = document.getElementById('cstatus');
    return c && !c.hidden && /Saved to this device/.test(c.textContent);
  }, null, { timeout: 180000 }).catch(() => {});
  const chip = (await pg.textContent('#cstatus')).trim();
  ok('the device copy reports itself complete', /Saved to this device/.test(chip), chip);

  const counted = await pg.evaluate(async () => {
    const k = (await caches.keys())[0];
    return (await (await caches.open(k)).keys()).length;
  });
  ok('every file is in the cache', counted >= 30, counted + ' entries');

  // --- a second online visit: the page itself must come from the server, or
  //     a deploy would be invisible to everyone who already opened the app
  const before = asked.filter(u => /index\.html|^\/$/.test(u)).length;
  const modelsBefore = asked.filter(u => /dr-model/.test(u)).length;
  await pg.reload({ waitUntil: 'load', timeout: 60000 });
  await pg.waitForSelector('#samples button', { timeout: 60000 });
  const after = asked.filter(u => /index\.html|^\/$/.test(u)).length;
  const modelsAfter = asked.filter(u => /dr-model/.test(u)).length;
  ok('a new deploy is not hidden by the cache', after > before, `page re-fetched ${after - before}x`);
  ok('but the 17 MB graph is never re-fetched', modelsAfter === modelsBefore, `${modelsAfter - modelsBefore} refetches`);

  // --- visit two: network off at the browser, which the server cannot bypass
  await ctx.setOffline(true);
  const refused = [];
  pg.on('requestfailed', r => refused.push(r.url()));
  await pg.reload({ waitUntil: 'load', timeout: 60000 });
  ok('the page opens with the network off', await pg.isVisible('#drop'));

  await pg.waitForFunction('/ready/i.test(document.querySelector("#mstatus").textContent)', null, { timeout: 90000 })
    .catch(() => {});
  const m = (await pg.textContent('#mstatus')).trim();
  ok('both models load with the network off', /Two models ready/.test(m), m);

  // --- and it still grades an eye
  await pg.click('#samples button');
  await pg.waitForFunction('!document.querySelector("#run").disabled', null, { timeout: 60000 });
  await pg.click('#run');
  await pg.waitForFunction('!/Waiting for an eye/.test(document.querySelector("#verdict").textContent)', null, { timeout: 60000 });
  const head = (await pg.textContent('#verdict .headline')).trim();
  ok('it grades an eye with the network off', /Grade|Ungradable|Grey/i.test(head), head);

  const fontOK = await pg.evaluate(() => document.fonts.check('700 16px Poppins'));
  ok('the typefaces are local too', fontOK);
  ok('nothing reached for the network and failed', refused.length === 0, refused.slice(0, 3).join(' '));

  await pg.screenshot({ path: path.resolve(__dirname, '..', 'reports', 'offline-screen.png'), fullPage: true });
  await br.close(); s.close();

  console.log(`\n${out.length - bad} passed, ${bad} failed`);
  process.exit(bad ? 1 : 0);
})();
