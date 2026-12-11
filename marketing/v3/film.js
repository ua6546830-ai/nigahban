/* =====================================================================
   The engine.

   A film here is a CUT LIST, not a camera move. Every shot owns one idea,
   lives 0.9 to 2.2 seconds, and is replaced by a hard cut. There is no
   dissolve anywhere in either reel and no frame where two shots overlap.

   What crosses a cut is motion, not pixels. Every shot leaves moving LEFT
   and the next one arrives already moving LEFT, entered mid-flight — the
   eye's momentum is handed over, so twenty-six cuts read as one take.
   Three vectors are in use and they mean different things:

     x   the current. Ordinary progress to the next beat. Used for most cuts.
     up  elevation. A conclusion rising above what came before.
     z   arrival. Something larger lands: the shot settles back out of a
         push, never grows in from small.

   The caption rail is the one element that does not cut. It is word-synced
   off the voiceover's own timestamps, so a word lands on the frame its
   syllable is spoken rather than on a guess.

     window.render(t)   deterministic. No rAF, no Date.now, no CSS keyframes.
   ===================================================================== */
(() => {
const S = document.getElementById('stage');
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const c01 = v => clamp(v, 0, 1);
const eOut = p => 1 - Math.pow(2, -10 * c01(p));          // expo out: fast then settle
const eIO  = p => (p = c01(p)) < .5 ? 4*p*p*p : 1 - Math.pow(-2*p+2, 3)/2;
const eBack = p => { p = c01(p); const c = 1.42; return 1 + (c+1)*Math.pow(p-1,3) + c*Math.pow(p-1,2); };
const seg = (t, a, b) => c01((t - a) / Math.max(1e-6, b - a));

const IN = 0.24;     // how long an arriving shot takes to settle
const OUTD = 0.20;   // how long the leaving shot drifts before the cut
const PUSH = 112;    // px of travel on the current

function el(tag, cls, html) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (html != null) n.innerHTML = html;
  return n;
}

// ---------------------------------------------------------------- shot kinds
const KINDS = {};

/* Giant display type. Lines cascade in on the current, one 55ms behind the
   last — the waterfall entry, so the group reads as one object in flight. */
KINDS.big = (o, sh) => {
  const box = el('div', 'big');
  if (o.fs) box.style.fontSize = o.fs + 'px';
  const lns = (o.lines || [o.text]).map(txt => { const n = el('div', 'ln', txt); box.appendChild(n); return n; });
  if (o.sub) { const s = el('div', 'sub', o.sub); sh.body.appendChild(box); sh.body.appendChild(s); }
  else sh.body.appendChild(box);
  return (L) => lns.forEach((n, i) => {
    const p = eOut(seg(L, i * .055, i * .055 + .34));
    n.style.transform = `translate3d(${(1 - p) * 54}px,${(1 - p) * 26}px,0)`;
    n.style.filter = `blur(${(1 - p) * 13}px)`;
    n.style.opacity = p;
  });
};

/* A counter. Runs to its value on an ease-out so it lands, not drifts. */
KINDS.count = (o, sh) => {
  const n = el('div', 'num', `<span>0</span>${o.unit ? `<u>${o.unit}</u>` : ''}`);
  if (o.fs) n.style.fontSize = o.fs + 'px';
  const d = n.firstElementChild;
  sh.body.appendChild(n);
  if (o.sub) sh.body.appendChild(el('div', 'sub', o.sub));
  return (L) => {
    const p = eOut(seg(L, .05, o.run || .62));
    const v = o.to * p;
    d.textContent = o.dec ? v.toFixed(o.dec)
      : o.plain ? String(Math.round(v)) : Math.round(v).toLocaleString('en-US');
    const q = eOut(seg(L, 0, .3));
    n.style.transform = `translate3d(${(1 - q) * 46}px,0,0) scale(${.94 + q * .06})`;
    n.style.filter = `blur(${(1 - q) * 11}px)`;
    n.style.opacity = q;
  };
};

/* The ratio you can count: ten dots, seven of them filled, one per frame
   step so the fill is a sequence rather than a state. */
KINDS.grid = (o, sh) => {
  const g = el('div', 'grid');
  const dots = [];
  for (let i = 0; i < (o.n || 10); i++) { const d = el('i'); g.appendChild(d); dots.push(d); }
  sh.body.appendChild(g);
  if (o.sub) sh.body.appendChild(el('div', 'sub', o.sub));
  return (L) => dots.forEach((d, i) => {
    const q = eOut(seg(L, i * .022, i * .022 + .24));
    d.style.transform = `scale(${.6 + q * .4})`; d.style.opacity = q;
    const on = i < o.hit && L > .3 + i * .05;
    d.classList.toggle('hit', on);
  });
};

/* Two bars that make a shortfall physical. */
KINDS.bars = (o, sh) => {
  const b = el('div', 'bars');
  const rows = o.rows.map(r => {
    const n = el('div', 'bar', `<span>${r.k}</span><div class="${r.dim ? 'dim' : ''}"></div><u>${r.v}</u>`);
    b.appendChild(n); return n;
  });
  sh.body.appendChild(b);
  return (L) => rows.forEach((n, i) => {
    const q = eOut(seg(L, i * .09, i * .09 + .34));
    n.style.opacity = q; n.style.transform = `translate3d(${(1 - q) * 40}px,0,0)`;
    n.children[1].style.width = (o.rows[i].w * eIO(seg(L, .1 + i * .09, .1 + i * .09 + .5))) + 'px';
  });
};

/* A product card. Rows arrive one at a time so the frame keeps gaining
   information for its whole life instead of sitting still. */
KINDS.card = (o, sh) => {
  const c = el('div', 'card');
  if (o.eyebrow) c.appendChild(el('div', 'eb', o.eyebrow));
  if (o.title) c.appendChild(el('h3', null, o.title));
  const rows = (o.rows || []).map(r => {
    const n = el('dl', 'row', `<dt>${r.k}</dt><dd class="${r.c || ''}">${r.v}</dd>`);
    c.appendChild(n); return n;
  });
  sh.body.appendChild(c);
  return (L) => {
    const q = eOut(seg(L, 0, .3));
    c.style.transform = `translate3d(${(1 - q) * PUSH}px,0,0) scale(${.97 + q * .03})`;
    c.style.filter = `blur(${(1 - q) * 12}px)`; c.style.opacity = q;
    rows.forEach((n, i) => {
      const p = eOut(seg(L, .16 + i * .11, .16 + i * .11 + .3));
      n.style.opacity = p; n.style.transform = `translate3d(0,${(1 - p) * 20}px,0)`;
    });
  };
};

/* Typing, then a click. Characters are revealed by toggling spans, the
   cursor is the last inline child, and the pointer's click ignites the
   next thing on the same frame it lands — never a few frames after. */
KINDS.type = (o, sh) => {
  const wrap = el('div', null, '');
  wrap.style.cssText = 'display:flex;flex-direction:column;align-items:center';
  const bar = el('div', 'tbar');
  if (o.eyebrow) bar.appendChild(el('em', null, o.eyebrow));
  const txt = el('span'); bar.appendChild(txt);
  const chars = [...o.text].map(ch => { const s = el('span', null, ch === ' ' ? '&nbsp;' : ch); txt.appendChild(s); return s; });
  const cur = el('span', 'cur'); bar.appendChild(cur);
  wrap.appendChild(bar);
  let btn = null, ptr = null, ring = null;
  if (o.btn) {
    btn = el('div', 'btn', o.btn); wrap.appendChild(btn);
    ptr = el('div', 'ptr', '<svg viewBox="0 0 24 24" fill="#fff" stroke="#0b0d14" stroke-width="1.4"><path d="M4 2 L4 19 L8.6 14.8 L11.6 21.6 L14.6 20.3 L11.6 13.6 L18 13.2 Z"/></svg>');
    ring = el('div', 'ring'); wrap.appendChild(ptr); wrap.appendChild(ring);
  }
  sh.body.appendChild(wrap);
  const CPS = o.cps || 26, tEnd = o.text.length / CPS;
  return (L) => {
    const q = eOut(seg(L, 0, .26));
    bar.style.transform = `translate3d(${(1 - q) * PUSH}px,0,0)`;
    bar.style.filter = `blur(${(1 - q) * 12}px)`; bar.style.opacity = q;
    const nShown = Math.floor(c01((L - .18) / tEnd) * o.text.length + .0001);
    chars.forEach((s, i) => s.style.display = i < nShown ? 'inline' : 'none');
    cur.style.opacity = (L > .18 + tEnd + .1 && Math.floor((L - .18) * 2.4) % 2) ? 0 : 1;
    if (btn) {
      const tb = .22 + tEnd, p = eBack(seg(L, tb, tb + .3));
      btn.style.opacity = c01(p * 2); btn.style.transform = `scale(${.86 + p * .14})`;
      // the button's own centre, measured — the pointer lands on it, not near it
      const bx = btn.offsetLeft + btn.offsetWidth / 2, by2 = btn.offsetTop + btn.offsetHeight / 2;
      const tc = o.click || tb + .62, m = eIO(seg(L, tb + .08, tc));
      ptr.style.opacity = m > 0 ? 1 : 0;
      ptr.style.left = (bx + 186 - m * 192) + 'px'; ptr.style.top = (by2 + 196 - m * 204) + 'px';
      const hit = seg(L, tc, tc + .3);
      btn.style.transform = `scale(${(.86 + p * .14) * (1 - .07 * Math.sin(hit * Math.PI))})`;
      ring.style.opacity = hit > 0 && hit < 1 ? (1 - hit) : 0;
      ring.style.left = bx + 'px'; ring.style.top = by2 + 'px';
      ring.style.transform = `translate(-50%,-50%) scale(${.3 + hit * 2.8})`;
    }
  };
};

/* Chips, one per beat. */
KINDS.chips = (o, sh) => {
  const w = el('div', 'chips');
  const cs = o.items.map(s => { const n = el('div', 'chip' + (s[0] === '*' ? ' hot' : ''), s.replace(/^\*/, '')); w.appendChild(n); return n; });
  sh.body.appendChild(w);
  return (L) => cs.forEach((n, i) => {
    const p = eBack(seg(L, i * .085, i * .085 + .3));
    n.style.opacity = c01(p * 2); n.style.transform = `scale(${.72 + p * .28})`;
  });
};

/* His own character art, exactly as drawn. Enters on a pop from below,
   holds, and leaves on the current with everything else. */
KINDS.mascot = (o, sh) => {
  const im = el('img', 'mas'); im.src = `mascot/${o.pose}.webp`;
  im.style.height = (o.h || 980) + 'px';
  if (o.side === 'left') im.style.left = '40px'; else im.style.right = '30px';
  sh.root.appendChild(im);
  const inner = o.lines ? KINDS.big({ lines: o.lines, fs: o.fs || 96 }, sh) : null;
  return (L) => {
    const p = eBack(seg(L, .02, .42));
    im.style.opacity = c01(p * 2.2);
    im.style.transform = `translate3d(0,${(1 - p) * 120}px,0) scale(${.9 + p * .1})`;
    if (inner) inner(L);
  };
};

/* A canvas slab drawn by ui.js — the phone screen, the retina, the slip. */
KINDS.draw = (o, sh) => {
  const cv = el('canvas', o.cls || 'slab');
  cv.width = o.w; cv.height = o.h;
  cv.style.width = (o.cw || o.w) + 'px'; cv.style.height = (o.ch || o.h) + 'px';
  sh.body.appendChild(cv);
  if (o.sub) sh.body.appendChild(el('div', 'sub', o.sub));
  return (L) => {
    const q = eOut(seg(L, 0, .3));
    cv.style.transform = `translate3d(${(1 - q) * (o.vec === 'z' ? 0 : PUSH)}px,0,0) scale(${o.vec === 'z' ? 1.1 - q * .1 : .98 + q * .02})`;
    cv.style.filter = `blur(${(1 - q) * 12}px)`; cv.style.opacity = q;
    window.UI[o.fn](cv, L, o);
  };
};

// -------------------------------------------------------------------- boot
window.FILM = { boot };

async function boot(spec) {
  const vo = await (await fetch(`vo/${spec.name}.vo.json`)).json();
  const L = vo.lines;

  const H = {
    lines: L,
    L0: i => L[i].t0, L1: i => L[i].t1,
    w: (i, j) => L[i].words[j < 0 ? L[i].words.length + j : j].t0,
    we: (i, j) => L[i].words[j < 0 ? L[i].words.length + j : j].t1,
    find: (i, s) => { const w = L[i].words.find(x => x.w.toLowerCase().replace(/[^a-z0-9']/g, '') === s); return w ? w.t0 : L[i].t0; },
  };

  // ---- the caption rail, chunked so no card is longer than a glance
  const rail = document.getElementById('rail');
  const chunks = [];
  L.forEach((ln, li) => {
    const ws = ln.words;
    const size = ws.length <= 4 ? ws.length : ws.length <= 8 ? Math.ceil(ws.length / 2) : 4;
    for (let a = 0; a < ws.length; a += size) {
      const g = ws.slice(a, a + size);
      const node = el('div', 'railrow');
      node.style.cssText = 'display:flex;flex-wrap:wrap;gap:0 16px;justify-content:center;width:100%';
      const spans = g.map(w => { const s = el('span', 'cw' + (w.punch ? ' key' : ''), w.w); node.appendChild(s); return s; });
      rail.appendChild(node);
      chunks.push({ li, t0: g[0].t0, t1: a + size >= ws.length ? ln.t1 + .1 : ws[a + size].t0, g, spans, node });
    }
  });

  // ---- the cut list
  const stage = S;
  const shots = spec.shots(H).slice().sort((a, b) => a.t - b.t);
  const endAt = spec.endAt(H);
  shots.forEach((s, i) => { s.t1 = i + 1 < shots.length ? shots[i + 1].t : endAt; });

  shots.forEach(s => {
    const root = el('div', 'shot' + (s.paper ? ' paper' : ''));
    const bg = el('div', 'bg' + (s.paper ? ' paper' : s.blue ? ' blue' : ''));
    root.appendChild(bg);
    if (!s.paper && s.glow !== false) root.appendChild(el('div', 'glow'));
    const body = el('div', 'body' + (s.left ? ' left' : ''));
    if (s.top) body.style.top = s.top + 'px';
    if (s.bottom) body.style.bottom = s.bottom + 'px';
    root.appendChild(body);
    s.root = root; s.body = body;
    s._up = KINDS[s.kind](s, s) || (() => {});
    if (s.label) root.appendChild(el('div', 'k', `<i></i>${s.label.replace(/\|/g, '<s>/</s>')}`));
    if (s.kick) { s._kick = el('div', 'kick', s.kick); root.appendChild(s._kick); }
    stage.insertBefore(root, rail);
  });

  const flash = document.getElementById('flash');
  const vig = document.getElementById('vig');
  const end = document.getElementById('end');
  const TOTAL = endAt + (spec.endHold || 2.6);

  window.render = function (t) {
    // ---- rail
    let active = -1;
    chunks.forEach((c, i) => {
      const live = t >= c.t0 - .06 && t < c.t1;
      c.node.style.display = live ? 'flex' : 'none';
      if (live) {
        active = i;
        c.spans.forEach((s, j) => {
          const said = t >= c.g[j].t0 - .02;
          s.classList.toggle('said', said);
          const p = eOut(seg(t, c.g[j].t0 - .02, c.g[j].t0 + .2));
          s.style.transform = said ? `translate3d(0,${(1 - p) * 9}px,0) scale(${.95 + p * .05})` : 'none';
        });
      }
    });
    rail.style.opacity = (active >= 0 && t < endAt) ? 1 : 0;

    // ---- shots
    let cur = -1;
    for (let i = 0; i < shots.length; i++) if (t >= shots[i].t && t < shots[i].t1) { cur = i; break; }
    const over = t >= endAt;
    shots.forEach((s, i) => {
      const live = i === cur && !over;
      s.root.classList.toggle('live', live);
      if (!live) return;
      const local = t - s.t, left = s.t1 - t;
      let x = 0, y = 0, sc = 1, bl = 0;
      const v = s.v || 'x';
      if (local < IN) {                             // arriving, already in flight
        const p = eOut(local / IN);
        if (v === 'up') { y = (1 - p) * 96; bl = (1 - p) * 12; }
        else if (v === 'z') { sc = 1.09 - p * .09; bl = (1 - p) * 10; }
        else { x = (1 - p) * PUSH; bl = (1 - p) * 12; }
      }
      if (left < OUTD) {                            // leaving, still moving
        const p = 1 - eIO(left / OUTD);
        if (v === 'up') { y -= p * 70; bl += p * 9; }
        else if (v === 'z') { sc -= p * .05; bl += p * 8; }
        else { x -= p * 78; bl += p * 9; }
      }
      const prog = local / Math.max(.2, s.t1 - s.t);
      if (v === 'z') sc *= 1.014 - prog * .014;
      else if (v === 'up') y += (.5 - prog) * 20;
      else x += (.5 - prog) * 24;
      s.root.style.transform = `translate3d(${x}px,${y}px,0) scale(${sc})`;
      s.root.style.filter = bl > .05 ? `blur(${bl.toFixed(2)}px)` : 'none';
      if (s._kick) {
        const kp = eOut(seg(local, .22, .62));
        s._kick.style.opacity = kp;
        s._kick.style.transform = `translate3d(0,${(1 - kp) * 14}px,0)`;
        s._kick.style.letterSpacing = (.13 + (1 - kp) * .07).toFixed(3) + 'em';
      }
      s._up(local, t);
      rail.classList.toggle('on-paper', !!s.paper);
      vig.classList.toggle('paper', !!s.paper);
    });

    // ---- flash: only on the frames something is struck
    let f = 0;
    (spec.flash || []).forEach(([ft, amp]) => { f = Math.max(f, (amp || .5) * (1 - c01((t - ft) / .1)) * (t >= ft ? 1 : 0)); });
    flash.style.opacity = f;

    // ---- end card
    end.classList.toggle('live', over);
    if (over) {
      const L0 = t - endAt;
      const q = eOut(seg(L0, 0, .42));
      end.querySelector('.wrap').style.transform = `translate3d(0,-50%,0) scale(${.95 + q * .05})`;
      end.querySelector('.wrap').style.opacity = q;
      end.querySelector('.wrap').style.filter = `blur(${(1 - q) * 11}px)`;
      const b = eOut(seg(L0, .5, .9));
      end.querySelector('.by').style.opacity = b;
      end.querySelector('.by').style.transform = `translate3d(0,${(1 - b) * 16}px,0)`;
      const c = eBack(seg(L0, .16, .66));
      end.querySelector('.cr').style.opacity = c01(c * 2);
      end.querySelector('.cr').style.transform = `scale(${.5 + c * .5}) rotate(${(1 - c) * -28}deg)`;
      rail.style.opacity = 0;
    }
  };

  window.TOTAL = TOTAL;
  await document.fonts.ready;
  if (window.UI && UI.preload) await UI.preload();
  await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
  window.render(0);
  window.__cuts = shots.map(s => +s.t.toFixed(3));
  // The edit decision list, handed to the mixer. Every sound in the film is
  // placed off this, so a cut can never exist without a sound on it.
  window.__edl = {
    name: spec.name, endAt, total: TOTAL, flash: spec.flash || [],
    shots: shots.map(s => ({
      t: +s.t.toFixed(3), t1: +s.t1.toFixed(3), kind: s.kind, v: s.v || 'x',
      paper: !!s.paper, blue: !!s.blue, label: s.label || '',
      n: s.n | 0, hit: s.hit | 0, rows: (s.rows || []).length, items: (s.items || []).length,
      chars: (s.text || '').length, cps: s.cps || 26, click: s.click || 0,
      run: s.run || 0.62, to: s.to, grade: s.grade, result: s.result,
      marks: (s.marks || []).length, marks_at: s.marks_at,
    })),
    lines: L.map(l => ({ i: l.i, t0: l.t0, t1: l.t1 })),
  };
  window.__ready = true;
};
})();
