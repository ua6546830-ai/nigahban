/* Does the app in a browser give the same answer as the Python pipeline that
   produced the reported results?

     python src/parity_export.py test_probs.npz parquet_dir out_dir [n]
     node src/paritytest.js out_dir

   Runs the app's own cropRetina and readEye on original held-out photographs
   and compares the set of possible grades with the pipeline's. */
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const APP = path.join(__dirname, '..', 'app'), DIR = path.resolve(process.argv[2]);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const u = q.url.split('?')[0]; let f = u.startsWith('/par/') ? path.join(DIR, u.slice(5)) : path.join(APP, u);
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cross-origin-opener-policy': 'same-origin', 'cross-origin-embedder-policy': 'require-corp' });
  fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const eyes = JSON.parse(fs.readFileSync(path.join(DIR, 'm.json'))), b = await chromium.launch(), out = [], N = 4;
  await Promise.all([...Array(N).keys()].map(async k => {
    const g = await b.newPage(); await g.goto(`http://127.0.0.1:${srv.address().port}/index.html`); await g.waitForFunction('drSession');
    for (const e of eyes.filter((_, i) => i % N === k)) out.push({ ...e, ...await g.evaluate(async i => {
      const im = new Image(); im.src = `/par/${i}.jpg`; await im.decode(); const c = cropRetina(im);
      return { web: (await readEye(drSession, c)).probs, gradable: quality(c).gradable };
    }, e.i) });
  }));
  await b.close(); srv.close();
  const cut = 1 - JSON.parse(fs.readFileSync(path.join(APP, 'model_meta.json'))).qhat, set = p => p.map((v, i) => v >= cut ? i : -1).filter(i => i >= 0);
  const home = p => { const s = set(p); return s.length === 1 && s[0] < 2; }, n = out.length, share = f => out.filter(f).length / n;
  const res = { eyes: n, same_set: share(e => set(e.p).join() === set(e.web).join()), home_pipeline: share(e => home(e.p)), home_app: share(e => home(e.web)),
    coverage_app: share(e => set(e.web).includes(e.y)), missed_pipeline: out.filter(e => home(e.p) && e.y > 1).length, missed_app: out.filter(e => home(e.web) && e.y > 1).length,
    referable: out.filter(e => e.y > 1).length, sent_severe_app: out.filter(e => e.y > 2 && !home(e.web)).length, severe: out.filter(e => e.y > 2).length, gradable: share(e => e.gradable) };
  for (const k in res) if (!Number.isInteger(res[k])) res[k] = +res[k].toFixed(4);
  fs.writeFileSync(path.join(__dirname, '..', 'reports', 'app_parity.json'), JSON.stringify(res, null, 1) + '\n');
  console.log(res); process.exit(res.same_set >= 0.95 ? 0 : 1);
});
