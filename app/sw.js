/* Nigahban service worker — the part that makes "offline" literally true.

   Without this, the app only works offline in the sense that nothing is
   uploaded: close the tab on a dead connection and it will not open again.
   A pharmacy in Lyari with no data on the SIM is the actual deployment, so
   the whole thing — the two 17 MB graphs included — is cached on this device
   and served from there first.

   Cache-first on purpose. These files are content-addressed by the version
   below; a new deploy ships a new VERSION, the old cache is dropped on
   activate, and nothing in between is a stale-model risk.
*/
const VERSION = 'nigahban-v3';

/* The shell: enough to open the app, show the interface and say what is
   happening, even before a single model byte has arrived. */
const SHELL = [
  './', 'app.css', 'app.js', 'offline.js',
  'manifest.webmanifest',
  'model_meta.json', 'ocular_meta.json', 'evaluation.json', 'samples.json',
  'fonts/inter-latin-400-normal.woff2',
  'fonts/inter-latin-500-normal.woff2',
  'fonts/inter-latin-600-normal.woff2',
  'fonts/inter-latin-700-normal.woff2',
  'fonts/poppins-latin-500-normal.woff2',
  'fonts/poppins-latin-600-normal.woff2',
  'fonts/poppins-latin-700-normal.woff2',
  'fonts/jetbrains-mono-latin-400-normal.woff2',
  'fonts/jetbrains-mono-latin-500-normal.woff2',
  'fonts/jetbrains-mono-latin-700-normal.woff2',
  'fonts/noto-nastaliq-urdu-400.woff2',
];

/* The weight: the runtime, the two graphs, and the demo eyes — which belong
   here too, because a pharmacist showing the thing to a colleague on a dead
   connection is exactly the demo that has to survive. Fetched after the
   shell is in, so the first screening is not held up behind 34 MB. */
const HEAVY = [
  'ort.wasm.min.js', 'ort-wasm-simd-threaded.mjs', 'ort-wasm-simd-threaded.wasm',
  'dr-model.wasm', 'ocular-model.wasm',
  'icon.svg', 'icon-maskable.svg',
  'sample0.jpg', 'sample1.jpg', 'sample2.jpg', 'sample3.jpg', 'sample4.jpg',
  'sample-miss.jpg', 'sample-ungradable.jpg',
];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    await c.addAll(SHELL);
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION) await caches.delete(k);
    await self.clients.claim();
  })());
});

/* Which files may go stale, and which never change.

   The graphs, the runtime, the fonts and the demo eyes are content: a new
   build means new bytes under a new name or no change at all, so they are
   served from the cache first and the network is never touched. The page,
   its stylesheet and its scripts are the opposite — they change on every
   deploy, and a pharmacist should not have to clear their browser to get a
   fix. Those are fetched fresh when there is a network and from the cache
   when there is not, which is the whole offline promise with none of the
   staleness. */
const FRESH = /\/(index\.html|app\.css|app\.js|offline\.js|sw\.js|manifest\.webmanifest|evaluation\.json|samples\.json|model_meta\.json|ocular_meta\.json)$|\/$/;

/* Same-origin GET only. Anything else is none of this worker's business —
   and there is nothing else, because the app talks to no server. */
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const fresh = e.request.mode === 'navigate' || FRESH.test(u.pathname);
  e.respondWith((async () => {
    const c = await caches.open(VERSION);
    if (!fresh) {
      const hit = await c.match(e.request, { ignoreSearch: true });
      if (hit) return hit;
    }
    const net = fetch(e.request);
    try {
      /* A short timeout, because a pharmacy's "online" is often a connection
         that accepts the socket and then never answers. Three seconds and we
         stop waiting and use what is on the device. If the device has no copy
         yet (a first visit), there is nothing better to use: keep waiting. */
      const saved = await c.match(e.request, { ignoreSearch: true });
      const res = saved ? await Promise.race([
        net,
        new Promise((_, no) => setTimeout(() => no(new Error('slow')), 3000)),
      ]) : await net;
      if (res && res.status === 200 && res.type === 'basic') c.put(e.request, res.clone());
      return res;
    } catch (err) {
      net.catch(() => {});
      const hit = await c.match(e.request, { ignoreSearch: true });
      if (hit) return hit;
      if (e.request.mode === 'navigate') return (await c.match('./')) || Response.error(); // './', not 'index.html': the host redirects that, and a redirected copy cannot open a page
      throw err;
    }
  })());
});

/* The page asks whether the device is genuinely ready to work with the
   network off, and asks for the heavy files to be pulled down. */
self.addEventListener('message', e => {
  const c = e.data && e.data.cmd;
  if (c === 'warm') {
    e.waitUntil((async () => {
      const cache = await caches.open(VERSION);
      for (const f of HEAVY) {
        if (await cache.match(f)) continue;
        try { await cache.add(f); } catch (err) { /* try again next load */ }
      }
      report();
    })());
  }
  if (c === 'status') report();
});

async function report() {
  const cache = await caches.open(VERSION);
  let have = 0;
  for (const f of SHELL.concat(HEAVY)) if (await cache.match(f)) have++;
  const total = SHELL.length + HEAVY.length;
  const msg = { type: 'cache', have, total, ready: have === total };
  for (const cl of await self.clients.matchAll()) cl.postMessage(msg);
}
