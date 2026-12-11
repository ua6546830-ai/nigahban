/* =====================================================================
   The composition engine.

   Reads the voiceover's word timestamps, builds one DOM element per word,
   and at any time t decides where every word and every cube in the world
   is. The film has no timeline object and no tweens in flight: render(t)
   is the whole runtime, so seeking to 19.4 s twice gives identical pixels.

   The motion rule it enforces, from the doctrine: ONE current. Everything
   enters from the right travelling LEFT and leaves to the left still
   travelling LEFT, so the eye's momentum survives each cut. Entry begins
   before its word is spoken and exit begins before the line is over —
   nothing is ever at rest across a seam.
   ===================================================================== */
import { makeWorld } from './world.js';

export const eOut = t => 1 - Math.pow(1 - t, 3);
export const eOut4 = t => 1 - Math.pow(1 - t, 4);
export const eIn = t => t * t * t;
export const eIn4 = t => t * t * t * t;
export const eIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const back = t => { const c = 1.62, s = c + 1; return 1 + s * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
export const clamp01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
export const seg = (t, a, b, e) => { const u = clamp01((t - a) / Math.max(1e-6, b - a)); return e ? e(u) : u; };
export const lerp = (a, b, u) => a + (b - a) * u;
export const EASE = { eOut, eOut4, eIn, eIn4, eIO, back, clamp01, seg, lerp };

const SMALL = new Set(['is', 'the', 'a', 'an', 'of', 'on', 'in', 'to', 'and', 'that', 'it',
  'at', 'for', 'with', 'was', 'are', 'has', 'have', 'you', 'your', 'its', 'this', 'what',
  'where', 'how', 'per', 'still', 'so', 'i', 'we', 'they', 'there', 'then', 'every', 'my',
  'those', 'did', 'but', 'by', 'from', 'out', 'up', 'who']);

function classify(word, punch, over) {
  const bare = word.replace(/[^A-Za-z0-9']/g, '');
  const key = bare.toLowerCase();
  if (over && over[key]) return over[key];
  if (/^\d/.test(bare)) return 'num';
  if (punch) return 'hit';
  if (SMALL.has(key)) return 'sm';
  return '';
}

export async function boot(spec0) {
  // fonts must be resident before the first frame, because the canvas
  // textures draw with them too and a fallback face changes every metric
  if (document.fonts && document.fonts.ready) await document.fonts.ready;
  await Promise.all([...document.images].map(im => im.complete ? 0 :
    new Promise(r => { im.onload = im.onerror = r; })));

  const vo = await (await fetch(spec0.vo)).json();

  /* line-time helpers, so a spec is written in beats and not in guessed
     seconds — re-render the voiceover and the whole film re-times itself */
  const T  = i => vo.lines[i].words[0] ? vo.lines[i].words[0].t0 : vo.lines[i].t0;
  const TE = i => vo.lines[i].t1;
  const TW = (i, j) => { const w = vo.lines[i].words[j]; return w ? w.t0 : T(i); };
  const spec = Object.assign({}, spec0,
    spec0.build ? spec0.build({ vo, T, TE, TW, E: EASE }) : {});

  const world = makeWorld(document.getElementById('gl'), spec.world);

  /* ---- build the caption DOM once ---------------------------------- */
  const cap = document.getElementById('cap');
  const lines = vo.lines.map((L, i) => {
    const conf = (spec.lines && spec.lines[i]) || {};
    const el = document.createElement('div');
    el.className = 'line ' + (conf.at || 'low') +
      (conf.style ? ' ' + conf.style : '') + (conf.center ? ' center' : '');
    const words = L.words.map(w => {
      const s = document.createElement('span');
      s.className = 'w ' + classify(w.w, w.punch, conf.over);
      s.textContent = w.w;
      el.appendChild(s);
      return { el: s, t0: w.t0, t1: w.t1, hit: w.punch };
    });
    cap.appendChild(el);
    // the line owns the screen from just before its first word until the
    // next line claims it; the exit starts before that, so the cut lands
    // mid-flight on both sides and never on a settled frame
    const next = vo.lines[i + 1];
    const lead = conf.lead ?? 0.26;
    const in0 = Math.max(0, (words[0] ? words[0].t0 : L.t0) - lead);
    const hand = next
      ? next.words[0].t0 - ((spec.lines && spec.lines[i + 1] && spec.lines[i + 1].lead) ?? 0.26)
      : L.t1 + 0.95;
    const out0 = hand - 0.30;
    return { el, words, conf, lead, t0: L.t0, t1: L.t1, in0, out0, out1: out0 + 0.34 };
  });

  const ticks   = [...document.querySelectorAll('#ticks i > b')];
  const badges  = [...document.querySelectorAll('.badge')];
  const endCard = document.getElementById('end');
  const mascot  = document.getElementById('mascot');
  const flash   = document.getElementById('flash');
  const chip    = document.getElementById('chip');
  const hud     = document.getElementById('hud');
  const foot    = document.getElementById('foot');

  function render(t) {
    /* --- captions --- */
    for (const L of lines) {
      const live = t >= L.in0 && t < L.out1;
      L.el.classList.toggle('on', live);
      if (!live) continue;

      // the whole line rides the current: in from the right, out to the left
      const outU = seg(t, L.out0, L.out1, eIn);
      L.el.style.transform = `translateX(${-outU * 96}px)`;
      L.el.style.opacity = 1 - outU;

      const pull = L.lead > .4 ? L.lead - .26 : 0;  // a long lead pulls its words in early too
      for (const w of L.words) {
        const u = seg(t, w.t0 - 0.12 - pull, w.t0 + 0.17 - pull * .5, eOut);
        const s = w.hit ? lerp(0.82, 1, back(clamp01(u * 1.08))) : lerp(0.97, 1, u);
        w.el.style.opacity = u;
        w.el.style.transform = `translate(${(1 - u) * 54}px, ${(1 - u) * 14}px) scale(${s})`;
        if (w.el.classList.contains('strike')) {
          w.el.style.setProperty('--sx', seg(t, w.t1 + 0.05, w.t1 + 0.32, eOut));
        }
      }
    }

    /* --- furniture --- */
    const chrome = seg(t, 0.25, 0.9, eOut) * (1 - seg(t, spec.endAt - 0.25, spec.endAt + 0.45, eIn));
    chip.style.opacity = chrome;
    hud.style.opacity  = chrome;
    foot.style.opacity = chrome * (spec.footFade ? (1 - seg(t, spec.footFade[0], spec.footFade[1], eIn)) : 1);
    if (spec.beats) spec.beats.forEach(([a, b], i) => {
      if (ticks[i]) ticks[i].style.width = (seg(t, a, b) * 100) + '%';
    });

    /* --- badges, end card, mascot, flash --- */
    if (spec.badges) spec.badges.forEach((b, i) => {
      if (!badges[i]) return;
      const u = seg(t, b.in, b.in + 0.42, eOut) * (1 - seg(t, b.out, b.out + 0.3, eIn));
      badges[i].style.opacity = u;
      badges[i].style.transform = `translate(${(1 - u) * 46}px,0) scale(${lerp(.96, 1, u)})`;
    });
    endCard.style.opacity = seg(t, spec.endAt, spec.endAt + 0.5, eOut);
    if (spec.end) spec.end(t, endCard, EASE);
    if (spec.mascotAt != null) {
      const out = spec.mascotOut ?? 1e9;
      const m = seg(t, spec.mascotAt, spec.mascotAt + 0.6, eOut) * (1 - seg(t, out, out + 0.4, eIn));
      mascot.style.opacity = m;
      mascot.style.transform = `translate(${(1 - m) * 90}px, ${(1 - m) * 40}px)`;
    }
    flash.style.opacity = spec.flash ? spec.flash(t, EASE) : 0;

    /* --- the world --- */
    world.set(t, ctx => spec.world.onFrame && spec.world.onFrame(ctx, t, EASE));
  }

  window.render = render;
  window.TOTAL = spec.total;
  window.__ready = true;
  render(0);
  return { render, world, lines, spec, vo };
}
