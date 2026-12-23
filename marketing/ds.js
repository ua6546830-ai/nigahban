/* =====================================================================
   Nigahban social design system — motion primitives
   Dr Uzair Ahmad, Pharm.D

   Every piece in this folder is a pure function of t: given a time in
   seconds it paints exactly one frame, and painting the same t twice
   gives the same pixels. That rule is the whole architecture. It means
   the browser preview, the PNG still and the MP4 frame are the same
   thing, and it means a render can be resumed, parallelised or re-cut
   without re-recording anything.

   So: no CSS animation, no requestAnimationFrame loop, no Date.now().
   Only these helpers, called from a render(t) the page defines.
   ===================================================================== */

/* ---- easing ------------------------------------------------------- */
const E = {
  lin:  t => t,
  out:  t => 1 - Math.pow(1 - t, 3),         // settle
  out4: t => 1 - Math.pow(1 - t, 4),         // settle harder
  in:   t => t * t * t,
  io:   t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2,
  // a 5% overshoot — used once per scene, on the thing the eye should land on
  back: t => { const c = 1.70158, s = c + 1;
               return 1 + s * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
};

/** progress of t through [a,b], clamped to 0..1, optionally eased */
function seg(t, a, b, ease) {
  if (b <= a) return t >= b ? 1 : 0;
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return ease ? ease(u) : u;
}

/** 1 while t is inside [a,b] with a fade of `f` seconds at each end */
function hold(t, a, b, f = .34) {
  return Math.min(seg(t, a, a + f, E.out), 1 - seg(t, b - f, b, E.in));
}

const lerp  = (a, b, u) => a + (b - a) * u;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/* ---- writing to the DOM ------------------------------------------- */
const $  = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];

/** opacity + a vertical rise, the house entrance */
function rise(el, t, a, b, px = 46) {
  const u = seg(t, a, b, E.out);
  el.style.opacity = u;
  el.style.transform = `translateY(${(1 - u) * px}px)`;
  return u;
}

/** opacity + scale, for a thing that should feel placed rather than slid */
function pop(el, t, a, b, from = .9) {
  const u = seg(t, a, b, E.back);
  el.style.opacity = seg(t, a, a + (b - a) * .55, E.out);
  el.style.transform = `scale(${lerp(from, 1, u)})`;
  return u;
}

/** reveal a line word by word across [a,b] */
function words(el, t, a, b) {
  if (!el.dataset.split) {
    el.dataset.split = '1';
    el.innerHTML = el.textContent.trim().split(/\s+/)
      .map(w => `<span class="w" style="display:inline-block">${w}</span>`).join(' ');
  }
  const ws = el.querySelectorAll('.w');
  ws.forEach((w, i) => {
    const s = a + (b - a) * (i / Math.max(1, ws.length));
    const u = seg(t, s, s + .26, E.out);
    w.style.opacity = u;
    w.style.transform = `translateY(${(1 - u) * 16}px)`;
  });
}

/** a number that counts up, formatted with thousands separators */
function countUp(el, t, a, b, to, { prefix = '', suffix = '', dp = 0, group = true } = {}) {
  const u = seg(t, a, b, E.out4);
  let v = to * u;
  let s = dp ? v.toFixed(dp) : String(Math.round(v));
  if (group) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  el.textContent = prefix + s + suffix;
  return u;
}

/** draw an SVG path on, by shortening its dash offset */
function draw(path, t, a, b, ease = E.io) {
  const L = path.getTotalLength();
  path.style.strokeDasharray = L;
  path.style.strokeDashoffset = L * (1 - seg(t, a, b, ease));
}

/** sweep the scan line down a frame of height h, n times across [a,b] */
function scan(line, veil, t, a, b, h, n = 1) {
  const u = seg(t, a, b);
  const y = ((u * n) % 1) * h;
  const on = (t >= a && t <= b) ? 1 : 0;
  line.style.transform = `translateY(${y}px)`;
  line.style.opacity = on;
  if (veil) { veil.style.height = y + 'px'; veil.style.opacity = on * .9; }
  return u;
}

/** a soft idle float — the only motion allowed to run under static text */
const float = (t, amp = 7, period = 3.4, phase = 0) =>
  Math.sin((t / period + phase) * Math.PI * 2) * amp;

/** fill the progress ticks at the top of a reel */
function ticks(root, t, bounds) {
  const bars = root.querySelectorAll('i > b');
  bounds.forEach(([a, b], i) => {
    if (bars[i]) bars[i].style.width = (seg(t, a, b) * 100) + '%';
  });
}

/* make them global for the page's own render(t) */
Object.assign(window, { E, seg, hold, lerp, clamp, $, $$, rise, pop, words,
                        countUp, draw, scan, float, ticks });
