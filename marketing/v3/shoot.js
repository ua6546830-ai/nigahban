/* =====================================================================
   The renderer.

   Serves the folder, opens one headless Chromium with WebGL turned on via
   SwiftShader, seeks render(t) frame by frame and pipes every screenshot
   straight into ffmpeg's stdin. Nothing touches the disk between the
   browser and the H.264 stream, which is the difference between 500 MB of
   PNGs per reel and none.

     node shoot3.js reel-a                 # the whole film
     node shoot3.js reel-a --probe 0,4,12  # just those seconds, as stills
   ===================================================================== */
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const HERE = __dirname;
const FPS = 30;
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2', '.wav': 'audio/wav', '.svg': 'image/svg+xml',
};

function serve() {
  return new Promise(res => {
    const s = http.createServer((req, rep) => {
      const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '');
      const f = path.resolve(HERE, rel);
      if (!f.startsWith(HERE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) {
        rep.writeHead(404).end('no'); return;
      }
      rep.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' });
      fs.createReadStream(f).pipe(rep);
    });
    s.listen(0, '127.0.0.1', () => res({ s, port: s.address().port }));
  });
}

(async () => {
  const name = process.argv[2] || 'reel-a';
  const probeArg = (process.argv.find(a => a.startsWith('--probe=')) || '').split('=')[1]
    || (process.argv[process.argv.indexOf('--probe') + 1] !== undefined &&
        process.argv.includes('--probe') ? process.argv[process.argv.indexOf('--probe') + 1] : null);
  const probe = probeArg ? probeArg.split(',').map(Number) : null;

  const { s, port } = await serve();
  const browser = await chromium.launch({
    args: [
      
      '--force-color-profile=srgb',
      '--disable-lcd-text', '--force-device-scale-factor=1',
      '--hide-scrollbars', '--mute-audio', '--font-render-hinting=none',
    ],
  });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('CONSOLE ' + m.text()); });

  await page.goto(`http://127.0.0.1:${port}/${name}.html`, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction('window.__ready === true', { timeout: 120000 });
  const total = await page.evaluate('window.TOTAL');
  const cuts = await page.evaluate('window.__cuts');
  const gaps = cuts.slice(1).map((c, i) => +(c - cuts[i]).toFixed(2));
  console.log(`${name}: ${total.toFixed(2)}s  ${cuts.length} shots  ` +
    `cut every ${(gaps.reduce((a, b) => a + b, 0) / gaps.length).toFixed(2)}s ` +
    `(min ${Math.min(...gaps)}s, max ${Math.max(...gaps)}s)`);

  fs.mkdirSync(path.join(HERE, 'out'), { recursive: true });
  fs.writeFileSync(path.join(HERE, 'out', `${name}.edl.json`),
    JSON.stringify(await page.evaluate('window.__edl'), null, 1));

  const stage = await page.$('#stage');

  if (probe) {
    const dir = path.join(HERE, 'out', `probe-${name}`);
    fs.mkdirSync(dir, { recursive: true });
    for (const t of probe) {
      await page.evaluate(`window.render(${t})`);
      await stage.screenshot({ path: path.join(dir, `t${String(t).replace('.', '_')}.png`) });
      console.log(`  probe ${t}s`);
    }
  } else {
    const frames = Math.round(total * FPS);
    fs.mkdirSync(path.join(HERE, 'out'), { recursive: true });
    const mute = path.join(HERE, 'out', `${name}.mute.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error',
      '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', 'pipe:0',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
      '-movflags', '+faststart', mute]);
    ff.stderr.on('data', d => process.stderr.write(d));
    const done = new Promise((res, rej) => {
      ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)));
    });

    const t0 = Date.now();
    for (let i = 0; i < frames; i++) {
      await page.evaluate(`window.render(${(i / FPS).toFixed(4)})`);
      const buf = await stage.screenshot({ type: 'png' });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 120 === 0 || i === frames - 1) {
        const el = (Date.now() - t0) / 1000;
        console.log(`  ${i + 1}/${frames}  ${el.toFixed(0)}s  ${((i + 1) / el).toFixed(1)} fps`);
      }
    }
    ff.stdin.end();
    await done;
    console.log(`  wrote ${mute}`);
  }

  if (errs.length) { console.log('--- page errors ---'); errs.slice(0, 20).forEach(e => console.log(e)); }
  await browser.close();
  s.close();
  process.exit(errs.length ? 1 : 0);
})();
