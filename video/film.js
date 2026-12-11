/* Nigahban — the patient explainer, 1920x1080, Urdu.
   The whole film is a pure function of t in seconds. Nothing is driven by a
   clock or by requestAnimationFrame during capture, so frame 900 is frame 900
   whether the machine is idle or busy training a network. */

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp  = (a, b, p) => a + (b - a) * p;
/* a window: 0 before t0, 1 after t1, eased between */
const ease  = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const out   = p => 1 - Math.pow(1 - p, 3);
const win   = (t, t0, t1, f = ease) => f(clamp((t - t0) / Math.max(1e-6, t1 - t0)));
const px    = v => v.toFixed(2) + "px";
const $     = s => document.querySelector(s);

let TL = null, SC = {}, MASCOT_RIG = null;

/* ───────────────────────────────────────── one-off scenery */
function buildScenery() {
  /* retinal vessels inside the iris, drawn once */
  const veins = $("#e_veins");
  let d = "";
  for (let i = 0; i < 26; i++) {
    const a = (i / 26) * Math.PI * 2 + (i % 3) * 0.2;
    const r0 = 190 + (i % 4) * 14;
    const x0 = 960 + Math.cos(a) * r0, y0 = 480 + Math.sin(a) * r0 * 0.74;
    const x1 = 960 + Math.cos(a) * 470, y1 = 480 + Math.sin(a) * 470 * 0.74;
    const mx = lerp(x0, x1, .5) + Math.cos(a + 1.6) * 34;
    const my = lerp(y0, y1, .5) + Math.sin(a + 1.6) * 26;
    d += `<path d="M ${x0.toFixed(0)} ${y0.toFixed(0)} Q ${mx.toFixed(0)} ${my.toFixed(0)} ${x1.toFixed(0)} ${y1.toFixed(0)}"
            fill="none" stroke="#C0564A" stroke-width="${(2 + (i % 3)).toFixed(1)}" stroke-linecap="round"/>`;
  }
  veins.innerHTML = d;

  /* the silent damage: microaneurysms, seeded so they land the same every run */
  const dots = $("#e_dots");
  let s = 7, rnd = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
  let dd = "";
  for (let i = 0; i < 22; i++) {
    const a = rnd() * Math.PI * 2, r = 210 + rnd() * 240;
    dd += `<circle class="mdot" cx="${(960 + Math.cos(a) * r).toFixed(0)}"
             cy="${(480 + Math.sin(a) * r * 0.72).toFixed(0)}"
             r="${(5 + rnd() * 7).toFixed(1)}" fill="#C8372C" opacity="0"/>`;
  }
  dots.innerHTML = dd;

  /* pharmacy shelf stock */
  let bx = "";
  for (let i = 0; i < 12; i++) {
    const x = 210 + (i % 6) * 120, y = i < 6 ? 215 : 385;
    const h = 70 + (i * 37 % 40);
    bx += `<rect class="shbox" x="${x}" y="${y + (85 - h)}" width="${74}" height="${h}" rx="9"
             fill="${i % 3 === 0 ? '#3F6DFF' : i % 3 === 1 ? '#C9D6FF' : '#E0E0DC'}" opacity="0"/>`;
  }
  $("#sh_boxes").innerHTML = bx;

  /* the scan grid */
  let g = "";
  for (let i = 1; i < 11; i++) { g += `<path d="M ${i * 60} 0 V 660"/><path d="M 0 ${i * 60} H 660"/>`; }
  $("#p2_grid").innerHTML = g;

  /* the network: three columns of nodes, every node joined to the next column */
  const cols = [[90, 5], [330, 7], [570, 5]];
  const pts = cols.map(([x, n]) => Array.from({ length: n }, (_, i) => [x, 70 + i * (420 / (n - 1))]));
  let net = "";
  for (let c = 0; c < pts.length - 1; c++)
    for (const [x0, y0] of pts[c]) for (const [x1, y1] of pts[c + 1])
      net += `<line class="nl" x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}"
                stroke="#3F6DFF" stroke-width="1.6" opacity="0"/>`;
  pts.flat().forEach(([x, y], i) =>
    net += `<circle class="nn" data-i="${i}" cx="${x}" cy="${y}" r="13" fill="#7EA2FF" opacity="0"/>`);
  net += `<text x="640" y="250" font-family="Poppins" font-weight="800" font-size="54"
            fill="#3F6DFF" opacity=".9">AI</text>`;
  $("#p2_net").innerHTML = net;

  /* the five severity bars, Urdu numerals, right to left */
  const UR = ["۰", "۱", "۲", "۳", "۴"];
  $("#p2_bars").innerHTML = UR.map((n, i) => `
    <div style="display:flex;align-items:center;gap:22px;margin-top:${i ? 20 : 0}px">
      <span style="font-family:var(--ur);font-size:34px;line-height:1.7;width:40px;color:${i === 3 ? '#fff' : 'var(--muteD)'}">${n}</span>
      <div class="bar" style="flex:1"><i data-b="${i}" style="background:${i === 3 ? '#3F6DFF' : 'rgba(126,162,255,.45)'}"></i></div>
    </div>`).join("");
}

/* ───────────────────────────────────────── the mascot, blinking */
function mountMascot(el, pose) {
  const P = MASCOT_RIG.poses[pose];
  const img = el.querySelector("img");
  img.src = `../mascot/${P.file}`;
  const svg = el.querySelector("svg");
  svg.setAttribute("viewBox", `0 0 ${P.size[0]} ${P.size[1]}`);
  svg.innerHTML =
    `<defs>${P.eyes.map((e, i) =>
      `<clipPath id="${pose}c${i}"><ellipse cx="${e.cx}" cy="${e.cy}" rx="${e.rx * .97}" ry="${e.ry * .97}"/></clipPath>`
    ).join("")}</defs>` +
    P.eyes.map((e, i) => {
      const h = e.ry * 2.2, top = e.cy - e.ry - h, lash = e.cy - e.ry * 2.0;
      const w = e.rx * 2.4, x = e.cx - e.rx * 1.2;
      return `<g clip-path="url(#${pose}c${i})"><g class="lid" data-i="${i}">
        <rect x="${x}" y="${top}" width="${w}" height="${h}" fill="${e.lid}"/>
        <path d="M ${x} ${lash} Q ${e.cx} ${lash + e.ry * .62} ${x + w} ${lash}" fill="none"
              stroke="rgba(48,26,15,.72)" stroke-width="${Math.max(1.8, e.ry * .13)}" stroke-linecap="round"/>
      </g></g>`;
    }).join("");
  el._pose = P;
}
function liveMascot(el, t, phase = 0) {
  const P = el._pose; if (!P) return;
  const L = 4, p = ((t + phase) % L) / L;
  let bl = 0;
  for (const b of [0.30, 0.76]) {
    let dd = (p - b) * L; if (dd < 0) dd += L;
    if (dd < .055) bl = Math.max(bl, dd / .055);
    else if (dd < .085) bl = 1;
    else if (dd < .16) bl = Math.max(bl, 1 - (dd - .085) / .075);
  }
  bl *= 0.82;
  el.querySelectorAll(".lid").forEach(g => {
    const e = P.eyes[+g.dataset.i];
    g.setAttribute("transform", `translate(0 ${(bl * e.ry * 2.2).toFixed(3)})`);
  });
  return { lift: -4.5 * Math.sin(p * Math.PI * 2), tilt: 1.1 * Math.sin(p * Math.PI * 2 + .9) };
}

/* ───────────────────────────────────────── captions */
let capKey = null;
function caption(sc, t) {
  const cap = $("#cap"), bar = $("#capbar i");
  if (!sc.key || sc.name === "close") {
    cap.innerHTML = ""; capKey = null; $("#capbar").style.opacity = 0; return;
  }
  if (capKey !== sc.key) {
    capKey = sc.key;
    cap.innerHTML = sc.text.split(" ").map(w => `<span class="w">${w}</span>`).join(" ");
    cap._words = [...cap.querySelectorAll(".w")];
  }
  /* words land across the first 70% of the spoken line, so the caption is
     always a little ahead of the voice rather than chasing it */
  const n = cap._words.length;
  const p = clamp((t - sc.say0) / Math.max(.6, (sc.say1 - sc.say0) * .7));
  cap._words.forEach((w, i) => {
    const a = clamp(p * n - i, 0, 1);
    w.style.opacity = a;
    w.style.transform = `translateY(${px((1 - a) * 14)})`;
  });
  cap.style.color = sc.light ? "#10131C" : "#E8ECF6";
  $("#capbar").style.opacity = 1;
  $("#capbar").style.background = sc.light ? "rgba(16,19,28,.12)" : "rgba(255,255,255,.14)";
  bar.style.width = (100 * clamp((t - sc.say0) / (sc.say1 - sc.say0))) + "%";
}

/* ───────────────────────────────────────── scenes */
const LIGHT = new Set(["shop", "step1", "step3", "step4"]);
const NODE = { open: "#s_open", eye: "#s_eye", silent: "#s_eye", shop: "#s_shop",
               step1: "#s_p1", step2: "#s_p2", step3: "#s_p3", step4: "#s_p4", close: "#s_end" };

function render(t) {
  const scs = TL.scenes;
  const cur = scs.find(s => t >= s.t0 && t < s.t1) || scs[scs.length - 1];
  cur.light = LIGHT.has(cur.name);

  /* backdrop crossfades half a second before a light scene arrives */
  let lightness = 0;
  for (const s of scs) {
    if (!LIGHT.has(s.name)) continue;
    lightness = Math.max(lightness, win(t, s.t0 - .45, s.t0 + .25) * (1 - win(t, s.t1 - .45, s.t1 + .25)));
  }
  $("#paperbg").style.opacity = lightness;

  /* only the live scene is painted */
  for (const s of scs) {
    const el = document.querySelector(NODE[s.name]);
    if (!el) continue;
    const on = (s.name === cur.name) || (s.name === "eye" && cur.name === "silent");
    if (s.name === "eye" || s.name === "silent") continue;
    el.style.opacity = on ? win(t, s.t0 - .3, s.t0 + .35) * (1 - win(t, s.t1 - .35, s.t1 + .2)) : 0;
  }
  const eyeOn = (cur.name === "eye" || cur.name === "silent");
  const eyeS = scs.find(s => s.name === "eye"), silS = scs.find(s => s.name === "silent");
  $("#s_eye").style.opacity = eyeOn
    ? win(t, eyeS.t0 - .3, eyeS.t0 + .5) * (1 - win(t, silS.t1 - .5, silS.t1 + .15)) : 0;

  SC[cur.name] && SC[cur.name](t, cur);
  if (eyeOn) SC.eyeAlways(t, eyeS, silS);

  /* furniture */
  const chip = $("#chip");
  if (cur.num) {
    chip.style.opacity = win(t, cur.t0 + .15, cur.t0 + .6) * (1 - win(t, cur.t1 - .5, cur.t1 - .1));
    chip.querySelector(".n").textContent = cur.num;
    chip.querySelector(".l").textContent = cur.label;
    chip.querySelector(".l").style.color = cur.light ? "#10131C" : "#E8ECF6";
    chip.style.transform = `translateY(${px(lerp(-26, 0, win(t, cur.t0 + .15, cur.t0 + .6)))})`;
  } else chip.style.opacity = 0;

  const mk = $("#mark");
  const mkOn = t > scs.find(s => s.name === "shop").t0 + 1.2 && t < scs.find(s => s.name === "close").t0 - .3;
  mk.style.opacity = mkOn ? .92 : 0;
  mk.querySelector(".t").style.color = cur.light ? "#10131C" : "#E8ECF6";

  caption(cur, t);
  window.__t = t;
}

/* ── 0 cold open */
SC.open = (t, s) => {
  const a = win(t, .05, .75, out);
  $("#o_ring").setAttribute("stroke-dashoffset", 943 * (1 - a));
  const b = win(t, .25, .8);
  $("#o_cross").setAttribute("transform", `translate(960 520) scale(${(0.2 + 0.8 * b).toFixed(3)}) rotate(${((1 - b) * -40).toFixed(2)})`);
  $("#o_word").style.opacity = win(t, .6, 1.05);
  $("#o_word").style.transform = `translateY(${px(lerp(26, 0, win(t, .6, 1.05)))})`;
};

/* ── 1+2 the eye: it opens, then it is quietly damaged */
SC.eyeAlways = (t, eyeS, silS) => {
  const open = win(t, eyeS.t0, eyeS.t0 + 1.1);
  const svg = $("#eyeSvg");
  svg.style.transform = `scale(${(1.08 - .08 * open).toFixed(4)})`;
  $("#e_glow").setAttribute("opacity", (0.65 * open).toFixed(3));
  /* the lids part */
  $("#e_lidtop").setAttribute("d", `M 530 480 Q 960 ${(470 - 320 * open).toFixed(0)} 1390 480`);
  $("#e_lidbot").setAttribute("d", `M 530 480 Q 960 ${(490 + 320 * open).toFixed(0)} 1390 480`);
  /* the pupil breathes, then dilates as the light goes */
  const dim = win(t, silS.t0 + 2.2, silS.t1);
  const br = 1 + .035 * Math.sin(t * 1.9);
  $("#e_pupil").setAttribute("r", (78 * br * (1 + .34 * dim)).toFixed(1));
  $("#e_iris").setAttribute("r", (186 * br).toFixed(1));
  $("#e_vig").setAttribute("opacity", (dim * .78).toFixed(3));
  /* the damage arrives with no announcement at all */
  const dots = document.querySelectorAll(".mdot");
  dots.forEach((d, i) => {
    const t0 = silS.t0 + .5 + i * .14;
    d.setAttribute("opacity", (win(t, t0, t0 + .3) * .95).toFixed(3));
    d.setAttribute("transform", `translate(0 0) scale(${(0.4 + 0.6 * win(t, t0, t0 + .4, out)).toFixed(3)})`);
    d.style.transformOrigin = `${d.getAttribute("cx")}px ${d.getAttribute("cy")}px`;
  });
};
SC.eye = () => {}; SC.silent = () => {};

/* ── 3 the counter */
SC.shop = (t, s) => {
  $("#sh_shelf").setAttribute("opacity", win(t, s.t0 + .2, s.t0 + .9));
  document.querySelectorAll(".shbox").forEach((b, i) => {
    const t0 = s.t0 + .35 + i * .045;
    b.setAttribute("opacity", win(t, t0, t0 + .3));
  });
  $("#sh_counter").setAttribute("opacity", win(t, s.t0 + .1, s.t0 + .7));
  const sg = win(t, s.t0 + .55, s.t0 + 1.2, out);
  $("#sh_sign").setAttribute("opacity", sg);
  $("#sh_sign").setAttribute("transform", `translate(1340 250) scale(${(.3 + .7 * sg).toFixed(3)})`);
  const w = win(t, s.t0 + 1.0, s.t0 + 1.7);
  const wd = $("#sh_word");
  wd.style.opacity = w; wd.style.transform = `translateY(${px(lerp(30, 0, w))})`;

  const m = $("#mascot");
  m.style.display = "block";
  const a = win(t, s.t0 + 1.3, s.t0 + 2.1, out);
  const b = liveMascot(m, t);
  m.style.width = "440px";
  m.style.left = "330px"; m.style.top = "300px";
  m.style.opacity = a * (1 - win(t, s.t1 - .4, s.t1));
  m.style.transform = `translateY(${px(lerp(120, 0, a) + b.lift)}) rotate(${b.tilt.toFixed(2)}deg)`;
};

/* ── 4 photograph the eye */
SC.step1 = (t, s) => {
  $("#mascot").style.opacity = 0;
  $("#p1_eye").style.opacity = win(t, s.t0 + .1, s.t0 + .7);
  const ph = win(t, s.t0 + .35, s.t0 + 1.1, out);
  const P = $("#p1_phone");
  P.style.opacity = ph;
  P.style.transform = `translate(${px(lerp(120, 0, ph))}, ${px(lerp(40, 0, ph))}) rotate(${lerp(7, 0, ph).toFixed(2)}deg)`;
  const br = win(t, s.t0 + 1.2, s.t0 + 1.7);
  $("#p1_br").style.opacity = br;
  $("#p1_br").style.transform = `scale(${(1.12 - .12 * br).toFixed(4)})`;
  $("#p1_br").style.transformOrigin = "430px 455px";
  /* the lens pulses, then the shutter fires once */
  const puls = .5 + .5 * Math.sin((t - s.t0) * 6);
  $("#p1_lens").style.transform = `scale(${(1 + .05 * puls).toFixed(3)})`;
  const fl = s.t0 + 2.9;
  $("#p1_flash").style.opacity = (t > fl && t < fl + .22) ? (1 - (t - fl) / .22) * .85 : 0;
  const shot = win(t, fl + .1, fl + .6, out);
  $("#p1_shot").style.opacity = shot;
  $("#p1_shot").style.transform = `scale(${(.7 + .3 * shot).toFixed(3)})`;
  $("#p1_lens").style.opacity = 1 - shot * .75;
};

/* ── 5 the scan */
SC.step2 = (t, s) => {
  const f = win(t, s.t0 + .1, s.t0 + .8, out);
  const F = $("#p2_frame");
  F.style.opacity = f;
  F.style.transform = `scale(${(.9 + .1 * f).toFixed(4)})`;
  /* two sweeps, the second faster, like a camera confirming itself */
  const sw = clamp((t - s.t0 - .7) / 2.6);
  const cyc = (sw * 2) % 1;
  $("#p2_line").style.transform = `translateY(${px(lerp(-120, 660, cyc))})`;
  $("#p2_line").style.opacity = sw >= 1 ? 0 : 1;

  const n = win(t, s.t0 + 1.1, s.t0 + 1.8);
  $("#p2_net").style.opacity = n;
  const nodes = document.querySelectorAll(".nn"), links = document.querySelectorAll(".nl");
  nodes.forEach((c, i) => {
    const t0 = s.t0 + 1.2 + (i % 17) * .075;
    const a = win(t, t0, t0 + .35);
    c.setAttribute("opacity", (a * (.55 + .45 * (.5 + .5 * Math.sin(t * 5 + i)))).toFixed(3));
    c.setAttribute("r", (10 + 5 * a).toFixed(1));
  });
  links.forEach((l, i) => l.setAttribute("opacity", (win(t, s.t0 + 1.35 + (i % 23) * .035, s.t0 + 1.9) * .2).toFixed(3)));

  const b = win(t, s.t0 + 3.2, s.t0 + 3.8);
  $("#p2_bars").style.opacity = b;
  const target = [.02, .05, .17, .70, .06];
  document.querySelectorAll("#p2_bars i").forEach((el, i) => {
    el.style.width = (100 * target[i] * win(t, s.t0 + 3.4 + i * .08, s.t0 + 4.3 + i * .08, out)).toFixed(1) + "%";
  });
  $("#p2_badge").style.opacity = win(t, s.t0 + 2.4, s.t0 + 3.0);
  const ms = clamp((t - s.t0 - 2.4) / 1.5) * 0.91;
  $("#p2_ms").textContent = ms.toFixed(2) + "s";
};

/* ── 6 the plan */
SC.step3 = (t, s) => {
  const c = win(t, s.t0 + .2, s.t0 + 1.0, out);
  const C = $("#p3_card");
  C.style.opacity = c;
  C.style.transform = `translate(${px(lerp(-90, 0, c))}, ${px(lerp(30, 0, c))})`;
  const l = win(t, s.t0 + 1.5, s.t0 + 2.3, out);
  const L = $("#p3_letter");
  L.style.opacity = l;
  L.style.transform = `translate(${px(lerp(80, 0, l))}, ${px(lerp(40, 0, l))}) rotate(${lerp(-5, -2.2, l).toFixed(2)}deg)`;

  $("#mascot").style.opacity = 0;
};

/* ── 7 the follow-up */
SC.step4 = (t, s) => {
  $("#mascot").style.opacity = 0;
  const c = win(t, s.t0 + .2, s.t0 + .9, out);
  const C = $("#p4_call");
  C.style.opacity = c;
  C.style.transform = `translateY(${px(lerp(40, 0, c))}) scale(${(.94 + .06 * c).toFixed(3)})`;
  const k = win(t, s.t0 + 1.2, s.t0 + 1.9);
  $("#p4_kpi").style.opacity = k;
  const p = win(t, s.t0 + 1.5, s.t0 + 3.6, out);
  $("#p4_pct").textContent = Math.round(p * 68) + "%";
  $("#p4_bar").style.width = (p * 68) + "%";
};

/* ── 8 close */
SC.close = (t, s) => {
  const w = win(t, s.t0 + .25, s.t0 + 1.0, out);
  const W = $("#en_word");
  W.style.opacity = w;
  W.style.transform = `translateY(${px(lerp(34, 0, w))})`;
  const m = $("#mascot2");
  m.style.display = "block";
  const a = win(t, s.t0 + .1, s.t0 + .9, out);
  const b = liveMascot(m, t, 2.1);
  m.style.width = "420px"; m.style.left = "300px"; m.style.top = "330px";
  m.style.opacity = a;
  m.style.transform = `translateY(${px(lerp(110, 0, a) + b.lift)}) rotate(${b.tilt.toFixed(2)}deg)`;
};

/* ───────────────────────────────────────── boot */
(async () => {
  TL = await (await fetch("timeline.json")).json();
  MASCOT_RIG = await (await fetch("../mascot/rig.json")).json();
  buildScenery();
  mountMascot($("#mascot"), "present");
  mountMascot($("#mascot2"), "wave");
  await document.fonts.ready;
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  render(0);
  window.__film = { render, total: TL.total, fps: TL.fps };
  document.title = "ready";
  if (new URLSearchParams(location.search).get("play") === "1") {
    const t0 = performance.now();
    (function f() {
      const t = (performance.now() - t0) / 1000;
      render(t % TL.total);
      requestAnimationFrame(f);
    })();
  }
})();
