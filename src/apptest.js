/* End-to-end check of the deployed app, with nothing behind it.

   Serves app/ with the same COOP/COEP headers vercel.json sets, opens it in
   headless Chromium with no window.claude, and walks a pharmacist's whole
   path: load a held-out eye, screen it on the real graph, read the grade,
   open a case, build the plan from the on-device protocol, save it to the
   local registry and read it back. Every assertion is printed. Exit 1 if
   any of them fails, so this can gate a deploy.

     node src/apptest.js            # headless, writes out/apptest-*.png
*/
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', 'app');
const SHOT = path.resolve(__dirname, '..', 'reports');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png',
  '.webp': 'image/webp', '.wasm': 'application/wasm', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json',
  '.mjs': 'text/javascript', '.ico': 'image/x-icon', '.txt': 'text/plain' };

const pass = []; const fail = [];
const ok = (name, cond, detail = '') => (cond ? pass : fail).push(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? '  — ' + detail : ''}`);

function serve() {
  return new Promise(res => {
    const s = http.createServer((q, p) => {
      const f = path.resolve(ROOT, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, '') || 'index.html');
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return p.writeHead(404).end('no');
      const ct = MIME[path.extname(f)] || 'application/octet-stream';
      p.writeHead(200, {
        // charset only on text: WebAssembly.compileStreaming refuses
        // 'application/wasm; charset=utf-8', which is how Vercel serves it too
        'content-type': ct + (/^(text|application\/(json|javascript|manifest))/.test(ct) ? '; charset=utf-8' : ''),
        'cross-origin-opener-policy': 'same-origin',
        'cross-origin-embedder-policy': 'require-corp',
        'cross-origin-resource-policy': 'cross-origin',
      });
      fs.createReadStream(f).pipe(p);
    });
    s.listen(0, '127.0.0.1', () => res({ s, port: s.address().port }));
  });
}

(async () => {
  const { s, port } = await serve();
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 2 });
  const errs = [];
  pg.on('pageerror', e => errs.push('PAGEERROR ' + e.message + ' @ ' + String(e.stack || '').split('\n').slice(1,3).join(' | ')));
  pg.on('console', m => { if (m.type() === 'error') errs.push('CONSOLE ' + m.text()); });

  await pg.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'load', timeout: 60000 });
  await pg.waitForSelector('#samples button', { timeout: 60000 });
  await pg.waitForFunction('!/checking/i.test(document.querySelector("#astatus").textContent)', { timeout: 60000 });

  // --- 1. it boots with no window.claude and says which half is running
  const status = (await pg.textContent('#astatus')).trim();
  ok('boots with no host agent', /protocol/i.test(status), status);
  const btns = await pg.$$eval('#samples button', b => b.map(x => x.textContent.trim()));
  ok('demo eyes carry their role', btns.includes('A miss') && btns.includes('Ungradable'), btns.join(', '));

  // --- 2. the honesty panel is filled from the shipped evaluation report
  const hg = await pg.$$eval('#howgood tbody tr td:last-child', t => t.map(x => x.textContent.trim()));
  ok('held-out performance panel filled', hg.length >= 6 && hg[0] !== '—', hg.join(' | '));

  // --- 3. screen a real held-out eye on the real graph
  const gi = btns.findIndex(t => t === 'Grade 3');
  await pg.click(`#samples button:nth-child(${gi + 1})`);
  await pg.waitForFunction('document.querySelector("#run") && !document.querySelector("#run").disabled', { timeout: 30000 });
  await pg.click('#run');
  await pg.waitForFunction('document.querySelectorAll("#drbars .bar, #drbars > *").length > 1', { timeout: 120000 });
  const probs = await pg.$$eval('#drbars *', n => n.map(x => x.textContent).join(' '));
  ok('severity bars render', /%/.test(probs));
  const confHidden = await pg.getAttribute('#confset', 'hidden');
  ok('calibrated prediction set shown', confHidden === null, await pg.textContent('#conftext').catch(() => ''));
  const truth = (await pg.textContent('#truth')).trim();
  ok('ground truth and provenance printed', /grade 3/i.test(truth) && /Why this eye is here/i.test(truth));
  const meta = await pg.textContent('#meta');
  ok('quality and timing measured', /ms/.test(meta));
  await pg.screenshot({ path: path.join(SHOT, 'apptest-1-screen.png'), fullPage: true });

  // --- 3b. an unsettled {0, 1} eye is not waved through as routine
  const g1 = btns.findIndex(t => t === 'Grade 1');
  await pg.click(`#samples button:nth-child(${g1 + 1})`);
  await pg.waitForFunction('!document.querySelector("#run").disabled', { timeout: 30000 });
  await pg.click('#run');
  await pg.waitForFunction('/grade 1/i.test(document.querySelector("#truth").textContent)', { timeout: 120000 });
  const v1 = (await pg.textContent('#verdict')).replace(/\s+/g, ' ').trim();
  ok('grades 0 and 1 unseparated: a doctor reads the photo', /doctor reads/i.test(v1) && !/green/i.test(v1), v1.slice(0, 90));
  ok('the performance panel states the counter rule', hg.includes('478') && hg.includes('96.5%'), hg.join(' | '));

  // --- 4. the ungradable eye must be refused, not graded
  const ui = btns.indexOf('Ungradable');
  if (ui >= 0) {
    await pg.click(`#samples button:nth-child(${ui + 1})`);
    await pg.waitForTimeout(1200);
    const warn = (await pg.textContent('body')).toLowerCase();
    ok('capture gate reacts to an ungradable photograph',
      /too dark|blurr|out of focus|retak|quality|cannot be graded|not gradable|ungradable/.test(warn));
  }

  // --- 5. open a case and plan it from the on-device protocol
  const gi2 = btns.findIndex(t => t === 'Grade 3');
  await pg.click(`#samples button:nth-child(${gi2 + 1})`);
  await pg.waitForFunction('!document.querySelector("#run").disabled', { timeout: 30000 });
  await pg.click('#run');
  await pg.waitForFunction('document.querySelector("#toCase") && !document.querySelector("#toCase").disabled', { timeout: 120000 });
  await pg.click('#toCase');
  await pg.fill('#p_ref', 'TEST — 0001');
  await pg.fill('#p_barrier', 'she says her eyes feel fine and she cannot travel alone, and a private clinic is out of reach');
  await pg.waitForFunction('document.querySelector("#plan") && !document.querySelector("#plan").disabled', { timeout: 30000 });
  await pg.click('#plan');
  await pg.waitForFunction('document.querySelector("#planout") && !document.querySelector("#planout").hasAttribute("hidden")', { timeout: 60000 });

  const urg = (await pg.textContent('#plan_urgency')).trim();
  ok('plan carries an urgency', urg.length > 0, urg);
  const clinic = (await pg.textContent('#plan_clinic')).trim();
  ok('plan names a clinic and says where it came from', /protocol|device/i.test(clinic), clinic);
  const script = (await pg.textContent('#scriptbox')).trim();
  ok('patient script written', script.length > 120, script.slice(0, 70) + '…');
  ok('script is in the patient\'s language', /[؀-ۿ]/.test(script), 'Urdu present');
  const letter = (await pg.textContent('#letterbox')).trim();
  ok('referral letter written, with its limits',
    /not a registered medical device/i.test(letter) && /validated/i.test(letter), letter.slice(0, 70) + '…');
  const steps = (await pg.textContent('#stepsbox')).trim();
  ok('follow-up schedule written', /day/i.test(steps), steps.slice(0, 70).replace(/\s+/g, ' ') + '…');
  const steps_n = await pg.$$eval('#agentlog > *', n => n.length);
  ok('every step it took is printed', steps_n >= 3, steps_n + ' steps logged');
  await pg.screenshot({ path: path.join(SHOT, 'apptest-2-plan.png'), fullPage: true });

  // --- 5b. the phone crosses the counter: the tool goes away, the words stay
  await pg.click('#tab-screen').catch(() => pg.click('[aria-controls="screen"]'));
  await pg.click('#handover');
  await pg.waitForSelector('#patient .pa', { timeout: 10000 });
  const handed = (await pg.textContent('#pbody')).trim();
  const toolGone = await pg.evaluate(() => {
    const p = document.getElementById('patient').getBoundingClientRect();
    return p.width >= innerWidth - 1 && p.height >= innerHeight - 1 && getComputedStyle(document.body).overflow === 'hidden';
  });
  ok('the patient screen covers the tool', toolGone);
  ok('it carries the plain words', handed.length > 120, handed.slice(0, 60).replace(/\s+/g, ' '));
  await pg.click('#patient .pl[data-plang="ur"]');
  await pg.waitForTimeout(250);
  const urdu = (await pg.textContent('#pbody')).trim();
  ok('and switches to the patient\'s language', /[\u0600-\u06FF]/.test(urdu), 'Urdu present');
  const bigEnough = await pg.evaluate(() => parseFloat(getComputedStyle(document.querySelector('#patient .pa')).fontSize));
  ok('at a size somebody can read at arm\'s length', bigEnough >= 22, bigEnough + 'px');
  await pg.screenshot({ path: path.join(SHOT, 'apptest-5-handover.png') });
  await pg.click('#pclose');
  await pg.waitForFunction('document.getElementById("patient").hidden', { timeout: 5000 });
  ok('and hands back to the pharmacist', await pg.isVisible('#drop'));
  await pg.click('#tab-case').catch(() => pg.click('[aria-controls="case"]'));
  await pg.waitForSelector('#savecase', { state: 'visible', timeout: 10000 });

  // --- 6. save it, and read it back out of the registry on this device
  await pg.click('#savecase');
  await pg.waitForTimeout(900);
  await pg.click('#tab-registry').catch(() => pg.click('[aria-controls="registry"]'));
  await pg.waitForTimeout(900);
  const reg = (await pg.textContent('#reglist')).trim();
  ok('case saved to the on-device registry', /TEST/.test(reg), reg.slice(0, 90).replace(/\s+/g, ' '));
  const kpis = (await pg.textContent('#regkpis')).trim();
  ok('registry counts the case', /\d/.test(kpis), kpis.replace(/\s+/g, ' ').slice(0, 80));
  await pg.screenshot({ path: path.join(SHOT, 'apptest-3-registry.png'), fullPage: true });

  // --- 7. the registry is a call sheet, not an archive: age the case by ten
  //         days and it should surface as overdue, with the day-5 call next
  await pg.evaluate(() => {
    const k = 'nigahban.cases.v1', all = JSON.parse(localStorage.getItem(k));
    const id = Object.keys(all.cases)[0];
    all.cases[id].created = new Date(Date.now() - 10 * 86400000).toISOString();
    localStorage.setItem(k, JSON.stringify(all));
  });
  await pg.reload({ waitUntil: 'load' });   // the hash keeps it on the registry
  await pg.waitForSelector('#samples button', { state: 'attached' });
  await pg.waitForFunction('/overdue|Call today/.test(document.querySelector("#reglist").textContent)', { timeout: 20000 }).catch(() => {});
  const due = (await pg.textContent('#reglist')).trim();
  ok('an old case surfaces as overdue', /overdue/.test(due), (due.match(/\d+ days? overdue/) || ['no due line'])[0]);
  const hot = (await pg.textContent('#regkpis')).trim();
  ok('the day starts with a number to call', /1\s*to call today/.test(hot.replace(/\s+/g, ' ')), hot.replace(/\s+/g, ' ').slice(0, 40));
  await pg.click('.case .outrow button[data-act="called"]');
  await pg.waitForTimeout(600);
  const after = (await pg.textContent('#reglist')).trim();
  ok('recording a call advances the schedule', /Due in|overdue/.test(after),
     (after.match(/(Due in \d+ days?|\d+ days? overdue)/) || ['nothing'])[0]);
  await pg.screenshot({ path: path.join(SHOT, 'apptest-4-callsheet.png'), fullPage: true });

  ok('no uncaught page errors', errs.length === 0, errs.slice(0, 3).join(' | '));

  console.log('\n' + [...pass, ...fail].join('\n'));
  console.log(`\n${pass.length} passed, ${fail.length} failed`);
  await br.close(); s.close();
  process.exit(fail.length ? 1 : 0);
})();
