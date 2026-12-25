/* Nigahban — screening + referral agent.
   Two CNNs run offline in WebAssembly; an LLM case manager turns a positive
   screen into a plan the patient can actually act on, and re-plans when they
   do not. Nothing about the patient leaves this device except what the
   pharmacist chooses to send to the agent. */

/* ---------------------------------------------------------------- state */
const DR_GRADES = [
  { n: "No retinopathy",             tri: "Green — routine", col: "g", act: "Log and rescreen in 12 months." },
  { n: "Mild non-proliferative",     tri: "Green — routine", col: "g", act: "Log and rescreen in 12 months." },
  { n: "Moderate non-proliferative", tri: "Amber — referable", col: "a", act: "Ophthalmology within 4–8 weeks." },
  { n: "Severe non-proliferative",   tri: "Red — urgent",    col: "r", act: "Ophthalmology within 2 weeks." },
  { n: "Proliferative",              tri: "Red — urgent",    col: "r", act: "Ophthalmology within 2 weeks." },
];
/* Grades 0 and 1 both mean "come back in a year", so a set of {0, 1} looks
   routine. It is not settled: the rule is that an eye goes home only when one
   grade is left and it is 0 or 1. Here an ophthalmologist reads the photo. */
const PHOTO_READ = { tri: "Amber — a doctor reads this photo", col: "a",
  act: "Show this photograph to an ophthalmologist before the patient is reassured. If they agree, rescreen in 12 months." };
const needsRead = r => r.worstGrade < 2 && r.drSet.length !== 1;
const MEAN = [0.485, 0.456, 0.406], STD = [0.229, 0.224, 0.225];

/* Real Pakistani eye-care institutions. Contact details are deliberately
   absent rather than invented: a pilot loads the verified directory. */
const CLINICS = [
  { id: "lrbt-khi",  name: "LRBT Free Base Eye Hospital, Korangi", city: "Karachi",    cost: "free",       note: "Layton Rahmatulla Benevolent Trust — free eye care, no means test." },
  { id: "lrbt-lhr",  name: "LRBT Free Base Eye Hospital, Township", city: "Lahore",    cost: "free",       note: "Free eye care including laser and surgery." },
  { id: "lrbt-mul",  name: "LRBT Free Base Eye Hospital",          city: "Multan",     cost: "free",       note: "Free eye care." },
  { id: "lrbt-qta",  name: "LRBT Free Base Eye Hospital",          city: "Quetta",     cost: "free",       note: "Free eye care." },
  { id: "alshifa-rwp", name: "Al-Shifa Trust Eye Hospital",        city: "Rawalpindi", cost: "subsidised", note: "Tertiary eye hospital; subsidised or free for those unable to pay." },
  { id: "alshifa-suk", name: "Al-Shifa Trust Eye Hospital",        city: "Sukkur",     cost: "subsidised", note: "Subsidised tertiary eye care." },
  { id: "alibrahim-khi", name: "Al-Ibrahim Eye Hospital (Isra Postgraduate Institute of Ophthalmology)", city: "Karachi", cost: "subsidised", note: "Charitable tertiary eye hospital in Malir." },
  { id: "siovs-hyd", name: "Sindh Institute of Ophthalmology & Visual Sciences", city: "Hyderabad", cost: "public", note: "Public tertiary eye institute." },
  { id: "hmc-pew",   name: "Hayatabad Medical Complex, Ophthalmology", city: "Peshawar", cost: "public",   note: "Public tertiary hospital." },
  { id: "mayo-lhr",  name: "Mayo Hospital / King Edward Medical University, Eye Unit", city: "Lahore", cost: "public", note: "Public tertiary hospital." },
  { id: "akuh-khi",  name: "Aga Khan University Hospital, Ophthalmology", city: "Karachi", cost: "private", note: "Private; retina service with anti-VEGF and laser." },
];

let drSession = null, ocSession = null, META = {}, OCMETA = {};
let sample = null, db = null, tts = null, dictation = null;
let lastCanvas = null, lastCam = null, heatOn = false, truthGrade = null;
let SAMPLES = null, SAMPLE = null;   // the demo eyes and which one is loaded
let screening = null, currentPlan = null;

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/* ------------------------------------------------- preprocessing (= python) */
function cropRetina(img) {
  const w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, w, h).data;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const o = (j * w + i) * 4;
    if (((19595 * d[o] + 38470 * d[o + 1] + 7471 * d[o + 2] + 32768) >> 16) > 12) {
      if (i < x0) x0 = i; if (i > x1) x1 = i; if (j < y0) y0 = j; if (j > y1) y1 = j;
    }
  }
  if (x1 < 0 || x1 - x0 < 32 || y1 - y0 < 32) { x0 = 0; y0 = 0; x1 = w - 1; y1 = h - 1; }
  const cw = x1 - x0 + 1, ch = y1 - y0 + 1, s = Math.max(cw, ch);
  const sq = document.createElement("canvas"); sq.width = sq.height = s;
  const sx = sq.getContext("2d", { willReadFrequently: true }); sx.fillStyle = "#000"; sx.fillRect(0, 0, s, s);
  sx.drawImage(c, x0, y0, cw, ch, Math.floor((s - cw) / 2), Math.floor((s - ch) / 2), cw, ch);
  const small = resample(resample(sx.getImageData(0, 0, s, s), 256), 224);
  const b = document.createElement("canvas"); b.width = b.height = 224;
  b.getContext("2d").putImageData(small, 0, 0);
  return b;
}
/* Shrink a square picture the way Pillow and torchvision do: a triangle filter
   as wide as the shrink factor, across then down, rounded to bytes after each.
   Canvas drawImage skips source pixels when it shrinks this far. That was enough
   to change the possible grades on 15 eyes in 100, so the app did not behave
   like the system that was tested. */
function resample(src, n) {
  const w = src.width, scale = Math.max(w / n, 1), from = [], weights = [];
  for (let i = 0; i < n; i++) {
    const mid = (i + 0.5) * w / n;
    const lo = Math.max(0, Math.floor(mid - scale + 0.5)), hi = Math.min(w, Math.floor(mid + scale + 0.5));
    const k = []; let sum = 0;
    for (let j = lo; j < hi; j++) { const v = Math.max(0, 1 - Math.abs((j + 0.5 - mid) / scale)); k.push(v); sum += v; }
    from.push(lo); weights.push(k.map(v => v / sum));
  }
  const across = new Uint8ClampedArray(n * w * 4), out = new ImageData(n, n);
  for (let y = 0; y < w; y++) for (let x = 0; x < n; x++) for (let c = 0; c < 3; c++) {
    let v = 0; const k = weights[x]; let o = (y * w + from[x]) * 4 + c;
    for (let j = 0; j < k.length; j++, o += 4) v += k[j] * src.data[o];
    across[(y * n + x) * 4 + c] = v;
  }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const k = weights[y], to = (y * n + x) * 4;
    for (let c = 0; c < 3; c++) {
      let v = 0, o = (from[y] * n + x) * 4 + c;
      for (let j = 0; j < k.length; j++, o += n * 4) v += k[j] * across[o];
      out.data[to + c] = v;
    }
    out.data[to + 3] = 255;
  }
  return out;
}
/* flip: 0 none, 1 horizontal, 2 vertical, 3 both.

   The eye is read four times — as photographed, and flipped each way — and
   the four sets of probabilities are averaged. A fundus photograph has no
   canonical orientation (the training transform flips and rotates freely),
   so these are four honest readings of the same eye.

   This is not a flourish. On the held-out set it moves the share of eyes left
   with a single possible grade from 49.3% to 55.5% at the same accuracy on
   those eyes, and the referable AUC from 0.903 to 0.911
   (src/tta.py has the experiment). It also has to be done here: the
   conformal threshold shipped in model_meta.json was calibrated on the
   average of four views, and the 90% guarantee only holds for a system that
   reads four. */
function toTensor(canvas, flip) {
  const d = canvas.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, 224, 224).data;
  const W = 224, N = W * W, t = new Float32Array(3 * N);
  for (let y = 0; y < W; y++) {
    const sy = (flip & 2) ? W - 1 - y : y;
    for (let x = 0; x < W; x++) {
      const sx = (flip & 1) ? W - 1 - x : x;
      const o = (y * W + x), s = (sy * W + sx) * 4;
      t[o] = (d[s] / 255 - MEAN[0]) / STD[0];
      t[N + o] = (d[s + 1] / 255 - MEAN[1]) / STD[1];
      t[2 * N + o] = (d[s + 2] / 255 - MEAN[2]) / STD[2];
    }
  }
  return new ort.Tensor("float32", t, [1, 3, 224, 224]);
}
const VIEWS = [0, 1, 2, 3];

/* Average the softmax over the four views. The class activation map is taken
   from the unflipped pass only — a mean of four maps in four orientations
   would be a blur, and the pharmacist is looking at where the model looked
   in the photograph in front of them. */
async function readEye(session, canvas) {
  let sum = null, cam = null;
  for (const v of VIEWS) {
    const r = await session.run({ image: toTensor(canvas, v) });
    const p = softmax(Array.from(r.logits.data));
    if (v === 0 && r.cam) cam = r.cam.data;
    sum = sum ? sum.map((s, i) => s + p[i]) : p;
  }
  return { probs: sum.map(s => s / VIEWS.length), cam };
}
function quality(canvas) {
  const d = canvas.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, 224, 224).data;
  const g = new Float32Array(224 * 224); let lit = 0, sum = 0;
  for (let i = 0; i < 224 * 224; i++) {
    g[i] = 0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2];
    if (g[i] > 12) { lit++; sum += g[i]; }
  }
  const coverage = lit / (224 * 224), brightness = lit ? sum / lit : 0;
  let n = 0, m = 0, m2 = 0;
  for (let j = 1; j < 223; j++) for (let i = 1; i < 223; i++) {
    const o = j * 224 + i; if (g[o] <= 12) continue;
    const lap = g[o - 224] + g[o - 1] - 4 * g[o] + g[o + 1] + g[o + 224];
    n++; const dl = lap - m; m += dl / n; m2 += dl * (lap - m);
  }
  const focus = n > 1 ? m2 / (n - 1) : 0;
  /* Gate thresholds are read off the EyePACS validation split (1,500 images,
     measured through this exact pipeline), not guessed. Percentiles there:
       brightness  p0.5 25.0  p1 30.1  p50 96.3  p99.5 195.8  max 204.6
       coverage    p1 0.50    p50 0.70  max 0.80
       focus       p0.5 7.7   p1 10.4  p50 63.5  p99.5 298.1
     The old focus gate of 30 threw out 14% of perfectly gradable eyes, which
     on a counter means fourteen patients in a hundred told to come back for
     no reason. 12 sits just under the 1st percentile and rejects ~1.5%. */
  const reasons = [];
  if (coverage < 0.25) reasons.push("the retina fills too little of the frame");
  if (focus < 12) reasons.push("the image is out of focus");
  if (brightness < 28) reasons.push("the image is too dark");
  if (brightness > 235) reasons.push("the image is over-exposed");
  return { coverage, brightness, focus, gradable: !reasons.length, reasons };
}
const ocProbsPresent = r => !!(r && r.ocProbs);
const softmax = lg => { const m = Math.max(...lg), e = lg.map(v => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); return e.map(v => v / s); };
const conformalSet = (probs, qhat) => probs.map((p, i) => [i, p]).filter(([, p]) => p >= 1 - qhat).map(([i]) => i);

/* ------------------------------------------------------------- rendering */
function drawTo(canvas) {
  const host = $("#drop"); host.innerHTML = ""; host.appendChild(canvas);
  canvas.style.width = "100%"; canvas.style.height = "auto";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "The retina photograph being screened" + (heatOn ? ", with the model's attention overlaid" : ""));
  host.setAttribute("aria-label", "Retina photograph loaded. Activate to choose a different one.");
  host.removeAttribute("aria-describedby");
}
function renderHeat() {
  if (!lastCanvas) return;
  const out = document.createElement("canvas"); out.width = out.height = 448;
  const c = out.getContext("2d"); c.imageSmoothingEnabled = true; c.drawImage(lastCanvas, 0, 0, 448, 448);
  if (heatOn && lastCam) {
    const S = 7, img = c.getImageData(0, 0, 448, 448), px = img.data;
    let lo = Infinity, hi = -Infinity;
    for (const v of lastCam) { if (v < lo) lo = v; if (v > hi) hi = v; }
    const rng = (hi - lo) || 1;
    const at = (y, x) => (lastCam[Math.min(S - 1, Math.max(0, y)) * S + Math.min(S - 1, Math.max(0, x))] - lo) / rng;
    for (let y = 0; y < 448; y++) for (let x = 0; x < 448; x++) {
      const fy = y / 448 * S - 0.5, fx = x / 448 * S - 0.5;
      const y0 = Math.floor(fy), x0 = Math.floor(fx), ty = fy - y0, tx = fx - x0;
      const v = at(y0, x0) * (1 - tx) * (1 - ty) + at(y0, x0 + 1) * tx * (1 - ty)
              + at(y0 + 1, x0) * (1 - tx) * ty + at(y0 + 1, x0 + 1) * tx * ty;
      const t = Math.max(0, v - 0.5) / 0.5, a = Math.pow(t, 1.4) * 0.72;
      if (a <= 0.004) continue;
      const o = (y * 448 + x) * 4;
      px[o] = px[o] * (1 - a) + 255 * a;
      px[o + 1] = px[o + 1] * (1 - a) + (214 - 156 * t) * a;
      px[o + 2] = px[o + 2] * (1 - a) + (66 - 54 * t) * a;
    }
    c.putImageData(img, 0, 0);
  }
  drawTo(out);
}
function bars(el, labels, probs, hit) {
  el.innerHTML = labels.map((l, i) => `
    <div class="bar${hit.includes(i) ? " hit" : ""}">
      <div class="t">${esc(l)}</div>
      <div class="v">${(probs[i] * 100).toFixed(1)}%</div>
      <div class="track" aria-hidden="true"><div class="fill" data-p="${probs[i].toFixed(4)}" style="transform:scaleX(0)"></div></div>
    </div>`).join("");
  /* one frame late, so the transform has something to transition from */
  const fills = el.querySelectorAll(".fill");
  requestAnimationFrame(() => fills.forEach(f => { f.style.transform = `scaleX(${f.dataset.p})`; }));
}

function showScreening(r) {
  const v = $("#verdict");
  if (!r.quality.gradable) {
    v.style.borderTopColor = "var(--n)";
    v.innerHTML = `<div class="tri" style="color:var(--n)">Grey — retake</div>
      <div class="headline">Image not gradable</div>
      <div class="act">No grade issued because ${esc(r.quality.reasons.join(", and "))}. Recapture; if it stays unreadable, refer anyway.</div>`;
  } else {
    const G = needsRead(r) ? PHOTO_READ : DR_GRADES[r.worstGrade];
    v.style.borderTopColor = `var(--${G.col})`;
    const spread = r.drSet.length > 1
      ? ` The model cannot separate grade ${r.drSet[0]} from grade ${r.drSet[r.drSet.length - 1]}${needsRead(r) ? "." : ", so this is planned at the worse one."}` : "";
    v.innerHTML = `<div class="tri" style="color:var(--${G.col})">${esc(G.tri)}</div>
      <div class="headline">${needsRead(r) ? "Grade 0 or 1 — not settled" : `Grade ${r.grade} — ${esc(DR_GRADES[r.grade].n)}`}</div>
      <div class="act">${esc(G.act)}${esc(spread)}</div>`;
  }
  renderLay(r);
  bars($("#drbars"), DR_GRADES.map((g, i) => `${i} · ${g.n}`), r.drProbs, r.drSet);

  const cs = $("#confset"); cs.hidden = false;
  $("#confvals").innerHTML = DR_GRADES.map((g, i) =>
    `<span class="cv${r.drSet.includes(i) ? " in" : ""}">${i}</span>`).join("");
  $("#conftext").textContent = r.drSet.length === 1
    ? `A single grade at ${Math.round((META.coverage_target || 0.9) * 100)}% target coverage. ${r.worstGrade < 2
        ? "It is grade 0 or 1, so this eye can go home with a yearly recall."
        : "It is grade 2 or above, so this patient needs an ophthalmologist."}`
    : `${r.drSet.length} grades cannot be separated at ${Math.round((META.coverage_target || 0.9) * 100)}% target coverage. Conformal prediction flags this as one for a human to read.`;

  if (r.ocProbs) {
    bars($("#ocbars"), OCMETA.classes || [], r.ocProbs, r.ocSet || []);
  }
  const refer = (r.drProbs[2] + r.drProbs[3] + r.drProbs[4]) * 100;
  $("#meta tbody").innerHTML = `
    <tr><td>Probability of referable retinopathy (grade ≥ 2)</td><td>${refer.toFixed(1)}%</td></tr>
    <tr><td>Ordinal expected grade</td><td>${r.ev.toFixed(2)}</td></tr>
    <tr><td>Focus (Laplacian variance)</td><td>${r.quality.focus.toFixed(0)}</td></tr>
    <tr><td>Retina coverage of frame</td><td>${(r.quality.coverage * 100).toFixed(0)}%</td></tr>
    <tr><td>Mean brightness</td><td>${r.quality.brightness.toFixed(0)}</td></tr>
    <tr><td>Both models, four views each, this device</td><td>${r.ms} ms</td></tr>
    <tr><td>Forward passes</td><td>${VIEWS.length * (ocProbsPresent(r) ? 2 : 1)}</td></tr>`;
  $("#truth").innerHTML = truthGrade === null ? ""
    : `Ground truth for this sample, from the held-out test set: <b>grade ${truthGrade} — ${esc(DR_GRADES[truthGrade].n)}</b>.`
      + (SAMPLE && SAMPLE.note ? `<br><span class="muted small">Why this eye is here: ${esc(SAMPLE.note)}</span>` : "");
  $("#heat").disabled = false;
  $("#toCase").disabled = false;
  const canPlan = !!(sample || window.NigahbanOffline);
  $("#plan").disabled = !canPlan;
  $("#planhint").textContent = sample
    ? "The case manager will read this screening result directly."
    : canPlan
      ? "No model here, so the plan is built from the written protocol, on this device. Every step it takes is printed beside it."
      : "Planning is unavailable: offline.js did not load.";
}

/* ------------------------------------------------- the patient's own words
   Everything above this line is written for a pharmacist. This is written for
   the person in the chair, who may not read, may not speak English, and has
   almost certainly been told "your eyes are fine" by their own eyes, because
   retinopathy does not hurt until it is late.

   It is a lookup table rather than a call to the agent on purpose: the
   screening layer works with no network, and the one thing a patient must
   always get is the explanation of their own result. */
const LAY = [
  { // 0
    en: ["The back of your eye looks clear today. Diabetes has not left marks on it yet.",
         "This is good news. It does not mean diabetes can never harm your eyes — it means it has not started.",
         "Come back for another photograph in one year. Keeping your sugar and blood pressure down is what keeps it this way."],
    ur: ["آج آپ کی آنکھ کا پچھلا حصہ صاف دکھائی دے رہا ہے۔ ذیابیطس نے ابھی تک اس پر نشان نہیں چھوڑے۔",
         "یہ اچھی خبر ہے۔ اس کا مطلب یہ نہیں کہ آگے چل کر نقصان نہیں ہو سکتا — مطلب یہ ہے کہ ابھی شروع نہیں ہوا۔",
         "ایک سال بعد دوبارہ تصویر بنوائیں۔ شوگر اور بلڈ پریشر قابو میں رکھنا ہی اسے ایسا رکھے گا۔"],
  },
  { // 1
    en: ["There are a few very small marks at the back of your eye.",
         "This is the earliest change diabetes makes. It is not harming your sight and it needs no treatment today.",
         "Another photograph in one year. What you do about your sugar now is what stops this growing."],
    ur: ["آپ کی آنکھ کے پچھلے حصے میں چند بہت چھوٹے نشان ہیں۔",
         "یہ وہ سب سے پہلی تبدیلی ہے جو ذیابیطس کرتی ہے۔ اس سے آپ کی نظر کو ابھی نقصان نہیں ہو رہا اور آج کسی علاج کی ضرورت نہیں۔",
         "ایک سال بعد دوبارہ تصویر۔ آج آپ شوگر کا جو خیال رکھیں گے، وہی اسے بڑھنے سے روکے گا۔"],
  },
  { // 2
    en: ["There are clear marks at the back of your eye — more than the earliest stage.",
         "Your sight is probably still fine, because this stage usually has no symptoms at all. But it can move on quietly. That is why we looked with a camera instead of waiting for you to notice something.",
         "See an eye doctor within four to eight weeks. Take the letter with you."],
    ur: ["آپ کی آنکھ کے پچھلے حصے میں واضح نشان ہیں — پہلے درجے سے زیادہ۔",
         "غالباً آپ کی نظر ابھی ٹھیک ہے، کیونکہ اس درجے میں عموماً کوئی علامت نہیں ہوتی۔ لیکن یہ خاموشی سے بڑھ سکتا ہے۔ اسی لیے ہم نے کیمرے سے دیکھا، آپ کے کچھ محسوس کرنے کا انتظار نہیں کیا۔",
         "چار سے آٹھ ہفتوں کے اندر آنکھوں کے ڈاکٹر کو دکھائیں۔ یہ خط ساتھ لے جائیں۔"],
  },
  { // 3
    en: ["There are many marks at the back of your eye, and some of them are the kind that come before bleeding.",
         "You may still be seeing perfectly. At this stage that is normal, and it is not a reason to wait. Treatment now is far easier than treatment after a bleed.",
         "See an eye doctor within two weeks. Take the letter, and take somebody with you."],
    ur: ["آپ کی آنکھ کے پچھلے حصے میں کئی نشان ہیں، اور ان میں سے کچھ وہ ہیں جو خون بہنے سے پہلے آتے ہیں۔",
         "ہو سکتا ہے آپ کو اب بھی بالکل صاف نظر آ رہا ہو۔ اس درجے میں یہ عام بات ہے، اور یہ انتظار کرنے کی وجہ نہیں۔ ابھی علاج کرانا خون بہنے کے بعد علاج کرانے سے کہیں آسان ہے۔",
         "دو ہفتوں کے اندر آنکھوں کے ڈاکٹر کو دکھائیں۔ خط ساتھ لے جائیں اور کسی کو ساتھ لے کر جائیں۔"],
  },
  { // 4
    en: ["New, fragile blood vessels have grown at the back of your eye.",
         "These can bleed. This is the stage that takes sight away suddenly — and it can be treated, but it is treated before the bleed, not after it.",
         "See an eye doctor within two weeks, sooner if you can. Take the letter with you."],
    ur: ["آپ کی آنکھ کے پچھلے حصے میں نئی، کمزور خون کی نالیاں بن گئی ہیں۔",
         "ان سے خون بہہ سکتا ہے۔ یہی وہ درجہ ہے جس سے اچانک نظر چلی جاتی ہے — اور اس کا علاج موجود ہے، لیکن علاج خون بہنے سے پہلے ہوتا ہے، بعد میں نہیں۔",
         "دو ہفتوں کے اندر، اور جتنا جلد ہو سکے، آنکھوں کے ڈاکٹر کو دکھائیں۔ خط ساتھ لے جائیں۔"],
  },
];
const LAY_LABELS = {
  en: ["What the photograph shows", "What that means for you", "What to do"],
  ur: ["تصویر میں کیا نظر آیا", "آپ کے لیے اس کا کیا مطلب ہے", "اب کیا کرنا ہے"],
};
const LAY_UNSURE = {
  en: (a, b) => `The computer could not decide between stage ${a} and stage ${b}, so we are acting on the more serious one. A doctor needs to look at this photograph with their own eyes.`,
  ur: (a, b) => `کمپیوٹر درجہ ${a} اور درجہ ${b} کے درمیان فیصلہ نہیں کر سکا، اس لیے ہم زیادہ سنگین درجے کے حساب سے چل رہے ہیں۔ یہ تصویر ڈاکٹر کو اپنی آنکھ سے دیکھنی ہوگی۔`,
};
const LAY_READ_FIRST = {
  en: "Let a doctor look at this photograph first. If they agree, come back for another one in a year.",
  ur: "پہلے ڈاکٹر کو یہ تصویر دیکھنے دیں۔ اگر وہ بھی یہی کہیں تو ایک سال بعد دوبارہ تصویر بنوائیں۔",
};
const LAY_UNGRADED = {
  en: ["The photograph did not come out clear enough to read, so no result was given.",
       "This is a problem with the picture, not with your eye. Nothing has been found and nothing has been ruled out.",
       "Let us take another photograph now. If it will not come out, see an eye doctor anyway."],
  ur: ["تصویر اتنی صاف نہیں بنی کہ اسے پڑھا جا سکے، اس لیے کوئی نتیجہ نہیں دیا گیا۔",
       "یہ تصویر کا مسئلہ ہے، آپ کی آنکھ کا نہیں۔ نہ کچھ پایا گیا ہے، نہ کچھ خارج کیا گیا ہے۔",
       "آئیے ابھی دوبارہ تصویر بناتے ہیں۔ اگر صاف نہ بنے تو پھر بھی آنکھوں کے ڈاکٹر کو دکھائیں۔"],
};
const LAY_FOOT = {
  en: "A computer read this photograph, not a doctor. It can be wrong. Its job is to work out who needs a doctor quickly — not to tell you what is wrong with you.",
  ur: "یہ تصویر کمپیوٹر نے پڑھی ہے، ڈاکٹر نے نہیں۔ یہ غلط بھی ہو سکتا ہے۔ اس کا کام یہ طے کرنا ہے کہ کسے جلدی ڈاکٹر کی ضرورت ہے — یہ بتانا نہیں کہ آپ کو کیا بیماری ہے۔"
};

let layLang = "en";

function layLines(r, L) {
  if (!r.quality.gradable) return LAY_UNGRADED[L].slice();
  const lines = LAY[r.worstGrade][L].slice();
  if (r.drSet.length > 1) {
    lines.splice(2, 0, LAY_UNSURE[L](r.drSet[0], r.drSet[r.drSet.length - 1]));
    if (needsRead(r)) lines[lines.length - 1] = LAY_READ_FIRST[L];
  }
  return lines;
}

function renderLay(r) {
  const box = $("#lay");
  box.hidden = false;
  const L = layLang, rtl = L === "ur";
  const lines = layLines(r, L);
  const labels = LAY_LABELS[L];
  const body = $("#laybody");
  body.lang = L;
  body.dir = rtl ? "rtl" : "ltr";
  body.classList.toggle("ur", rtl);
  body.innerHTML = lines.map((t, i) => {
    /* the inserted uncertainty line borrows the label of the one before it */
    const li = i < labels.length ? i : labels.length - 1;
    const lab = (lines.length > labels.length && i === 2) ? "" : esc(labels[li]);
    return `<div class="lq">${lab ? `<p class="k">${lab}</p>` : ""}<p class="a">${esc(t)}</p></div>`;
  }).join("") + `<p class="foot">${esc(LAY_FOOT[L])}</p>`;
  $("#layspeak").hidden = !tts;
}

/* ------------------------------------------------------------ the agent */
function logStep(icon, html) {
  const l = $("#agentlog");
  if (l.querySelector(".muted")) l.innerHTML = "";
  const d = document.createElement("div");
  d.className = "step";
  d.innerHTML = `<span class="ic">${esc(icon)}</span><span class="sx">${html}</span>`;
  l.appendChild(d); l.scrollTop = l.scrollHeight;
}
function patientContext() {
  return {
    ref: $("#p_ref").value || "unnamed case",
    age: +$("#p_age").value, sex: $("#p_sex").value,
    city: $("#p_city").value, years_with_diabetes: +$("#p_dur").value,
    language: $("#p_lang").value, can_read: $("#p_lit").value === "yes",
    stated_barriers: $("#p_barrier").value || "(none stated)",
  };
}

const SYSTEM = `You are the case manager for Nigahban, a retinal screening service run from pharmacy counters in Pakistan.

A pharmacist has just screened a patient's retina. Your goal is NOT to issue a referral. Your goal is that a patient who needs treatment actually receives it. A referral nobody acts on is a failure.

Rules you must follow:
- Call get_screening_result first, before anything else.
- The calibrated prediction set, not the single grade, is the clinical truth. If the set spans several grades, plan for the WORST grade in it and say plainly that you did. If photo_must_be_read_by_ophthalmologist is true, an ophthalmologist must read the photograph even when the urgency is routine: say so in the script and make it the first follow-up.
- Call search_clinics before naming any clinic, and name only clinics it returns. Never invent a clinic, an address, a phone number or an appointment time.
- Choose somewhere the patient can actually reach and afford. Free and charitable hospitals come first unless the patient can clearly pay.
- Treat the stated barrier as the real problem to solve. Do not restate the referral louder. If she cannot travel alone, the plan involves an escort. If cost is the barrier, the plan is a free hospital. If the patient feels fine, the plan addresses that retinopathy is painless.
- Finish by calling save_care_plan exactly once.

The patient script is spoken aloud by the pharmacist, usually to someone who cannot read. Short sentences, no jargon, in the patient's own language. Say what will happen, what it costs, what to bring, who should come along, and what happens if they do not go — honestly, without frightening them into doing nothing.

The referral letter is for the receiving ophthalmologist. Clinical and brief. State the output as an AI screening result, never a diagnosis; include the prediction set, the image-quality figures, and that the model is not locally validated.`;

function agentTools() {
  return [
    {
      name: "get_screening_result",
      description: "The screening output for the patient in front of the pharmacist: severity grade, calibrated prediction set, other eye disease probabilities, and image quality.",
      inputSchema: { type: "object", properties: {} },
      execute: async () => {
        logStep("→", "read the <b>screening result</b>");
        if (!screening) throw new Error("no screening has been run");
        return {
          dr_grade: screening.grade,
          dr_grade_meaning: DR_GRADES[screening.grade].n,
          dr_prediction_set: screening.drSet,
          dr_prediction_set_meaning: screening.drSet.map(i => `${i}: ${DR_GRADES[i].n}`),
          worst_grade_in_set: screening.worstGrade,
          photo_must_be_read_by_ophthalmologist: screening.drSet.length !== 1,
          coverage_guarantee: META.coverage_target || 0.9,
          probability_referable: +(screening.drProbs.slice(2).reduce((a, b) => a + b, 0)).toFixed(3),
          other_disease_top: screening.ocTop || null,
          image_gradable: screening.quality.gradable,
          image_quality_notes: screening.quality.reasons,
          focus_laplacian_variance: Math.round(screening.quality.focus),
        };
      },
    },
    {
      name: "search_clinics",
      description: "The directory of real eye-care institutions. Filter by city and whether the patient needs free care.",
      inputSchema: {
        type: "object",
        properties: {
          city: { type: "string", description: "City or district to search near" },
          free_only: { type: "boolean", description: "Only free or subsidised institutions" },
        },
      },
      execute: async ({ city, free_only }) => {
        logStep("→", `searched clinics in <b>${esc(city || "all cities")}</b>${free_only ? " (free only)" : ""}`);
        let r = CLINICS;
        if (city) {
          const near = r.filter(c => c.city.toLowerCase().includes(String(city).toLowerCase()));
          r = near.length ? near : r;
        }
        if (free_only) r = r.filter(c => c.cost === "free" || c.cost === "subsidised" || c.cost === "public");
        return {
          note: "Contact details are intentionally absent — they are unverified in this prototype. Do not invent them.",
          clinics: r.map(({ id, name, city, cost, note }) => ({ id, name, city, cost, note })),
        };
      },
    },
    {
      name: "save_care_plan",
      description: "Store the finished plan. Call once, last.",
      inputSchema: {
        type: "object",
        required: ["urgency", "clinic_id", "reasoning", "barrier_strategy", "patient_script_native", "patient_script_english", "referral_letter", "followups"],
        properties: {
          urgency: { type: "string", enum: ["routine", "referable", "urgent"] },
          clinic_id: { type: "string", description: "id from search_clinics" },
          reasoning: { type: "string", description: "Two or three sentences: why this urgency and this clinic." },
          barrier_strategy: { type: "string", description: "How this plan defeats the specific barrier stated." },
          patient_script_native: { type: "string", description: "Spoken script in the patient's language." },
          patient_script_english: { type: "string", description: "The same script in English, for the record." },
          referral_letter: { type: "string", description: "Letter to the receiving ophthalmologist." },
          followups: {
            type: "array",
            description: "Follow-up contacts, soonest first.",
            items: {
              type: "object",
              required: ["day", "channel", "message"],
              properties: {
                day: { type: "integer", description: "Days after today" },
                channel: { type: "string", description: "e.g. phone call, SMS, counter visit" },
                message: { type: "string" },
              },
            },
          },
        },
      },
      execute: async (plan) => {
        logStep("✓", `wrote the <b>care plan</b> — ${esc(plan.urgency)}, ${plan.followups.length} follow-ups`);
        currentPlan = plan;
        renderPlan(plan);
        return { saved: true };
      },
    },
  ];
}

async function runAgent(extra) {
  if (!sample) return runProtocol(extra);
  $("#plan").disabled = true;
  $("#plan").textContent = "Thinking…";
  $("#plan").setAttribute("aria-busy", "true");
  $("#agentlog").innerHTML = "";
  logStep("•", "case manager started");
  const ctx = patientContext();
  const msg = `${SYSTEM}

PATIENT CONTEXT (from the counter)
${JSON.stringify(ctx, null, 2)}

${extra || ""}

Work through it now. Call get_screening_result, then search_clinics, then save_care_plan.`;
  try {
    await sample(msg, {
      tools: agentTools(),
      modelTier: "complex",
      onText: ({ text }) => { /* reasoning streams; the plan arrives via the tool */ },
    });
    if (!currentPlan) logStep("!", "the agent finished without writing a plan — try again");
  } catch (e) {
    logStep("!", `agent error: ${esc(e && e.message ? e.message : e)}`);
  }
  $("#plan").disabled = false;
  $("#plan").removeAttribute("aria-busy");
  $("#plan").textContent = currentPlan ? "Re-run the plan" : "Build the care plan";
}

/* The same plan, derived rather than generated. It runs in a few
   milliseconds, needs no network, and every branch it takes is printed in
   the log beside it. */
async function runProtocol(extra) {
  const OFF = window.NigahbanOffline;
  if (!OFF || !screening) return;
  const btn = $("#plan");
  btn.disabled = true; btn.setAttribute("aria-busy", "true");
  $("#agentlog").innerHTML = "";
  logStep("•", "<b>on-device protocol</b> — no model, no network");
  try {
    currentPlan = OFF.plan({
      screening, ctx: patientContext(), clinics: CLINICS,
      gradeNames: DR_GRADES.map(g => g.n),
      coverage: META.coverage_target || 0.9,
      onStep: logStep,
    });
    renderPlan(currentPlan);
    if (extra) logStep("•", esc(extra));
  } catch (e) {
    logStep("!", `the protocol could not finish: ${esc(e && e.message ? e.message : e)}`);
  }
  btn.disabled = false; btn.removeAttribute("aria-busy");
  btn.textContent = currentPlan ? "Re-run the plan" : "Build the care plan";
}

function renderPlan(p) {
  $("#planout").hidden = false;
  const cls = p.urgency === "urgent" ? "r" : p.urgency === "referable" ? "a" : "g";
  const pill = $("#plan_urgency"); pill.className = `pill ${cls}`; pill.textContent = p.urgency;
  const clinic = CLINICS.find(c => c.id === p.clinic_id);
  $("#plan_clinic").textContent = (clinic ? `${clinic.name} — ${clinic.city} (${clinic.cost})` : p.clinic_id) +
    (p.source === "protocol" ? " · written on this device from the protocol" : "");
  const sb = $("#scriptbox");
  sb.textContent = p.patient_script_native + "\n\n— — —\n\n" + p.patient_script_english;
  sb.className = /[؀-ۿ]/.test(p.patient_script_native) ? "urdu" : "";
  $("#letterbox").textContent = p.referral_letter;
  $("#stepsbox").innerHTML =
    `<p class="muted small"><b>Why:</b> ${esc(p.reasoning)}</p>
     <p class="muted small"><b>Working around the barrier:</b> ${esc(p.barrier_strategy)}</p>` +
    p.followups.map(f => `<div class="case" style="margin-top:8px">
      <div class="top"><span class="ref">Day ${esc(f.day)} · ${esc(f.channel)}</span></div>
      <div class="sub">${esc(f.message)}</div></div>`).join("");
  $("#speak").hidden = !tts;
}

/* ------------------------------------------------------------- registry */

/* Which follow-up is next for this case, and is it late?
   Day numbers are counted from the screening, which is the only date a
   pharmacy counter reliably has. A case the patient has attended, or one
   that was closed, drops off the sheet; everything else keeps its place in
   the queue until somebody actually rings. */
function withDue(r) {
  r.due = null;
  if (r.outcome === "attended" || r.outcome === "closed") return r;
  const sched = (r.followups || []).slice().sort((a, b) => a.day - b.day);
  if (!sched.length || !r.created) return r;
  const started = new Date(r.created).getTime();
  if (!isFinite(started)) return r;
  const elapsed = Math.floor((Date.now() - started) / 86400000);
  const done = r.calls_made || 0;
  const next = sched[Math.min(done, sched.length - 1)];
  const days = elapsed - next.day;                 // >0 late, 0 today, <0 ahead
  r.due = {
    day: next.day, channel: next.channel, message: next.message, days,
    label: days > 0 ? `${days} day${days === 1 ? "" : "s"} overdue`
         : days === 0 ? "Call today"
         : `Due in ${-days} day${days === -1 ? "" : "s"}`,
  };
  return r;
}

/* Sort key: overdue urgent cases at the top, settled cases at the bottom. */
function rank(r) {
  if (!r.due) return -1e6 + new Date(r.created || 0).getTime() / 1e9;
  const weight = r.urgency === "urgent" ? 3 : r.urgency === "referable" ? 2 : 1;
  return r.due.days * 10 + weight;
}

async function loadRegistry() {
  const list = $("#reglist"), kp = $("#regkpis");
  list.setAttribute("aria-busy", "true");
  if (!db) { list.innerHTML = '<p class="muted small">The registry could not start: offline.js did not load and there is no hosted store.</p>'; list.setAttribute("aria-busy", "false"); return; }
  let snap;
  try { snap = await db.collection("cases").orderBy("created", "desc").limit(100).get(); }
  catch (e) { list.innerHTML = '<p class="muted small">Could not read the registry. Check the connection and open this tab again.</p>'; list.setAttribute("aria-busy", "false"); return; }
  const rows = snap.docs.map(d => ({ id: d.id, ...d.data() })).map(withDue);
  const flagged = rows.filter(r => r.urgency !== "routine");
  const attended = flagged.filter(r => r.outcome === "attended");
  const pct = flagged.length ? Math.round(100 * attended.length / flagged.length) : 0;
  const callable = rows.filter(r => r.due && r.due.days >= 0);
  kp.innerHTML = [
    [callable.length, "to call today", callable.length ? "r" : ""],
    [rows.length, "screens recorded", ""],
    [flagged.length, "referred (amber or red)", ""],
    [attended.length, "confirmed treated", ""],
    [pct + "%", "referral completion", ""],
  ].map(([f, c, k]) => `<div class="kpi${k ? " hot" : ""}"><div class="v">${esc(f)}</div><div class="t">${esc(c)}</div></div>`).join("");
  /* Most overdue first. A list in the order things were entered is an
     archive; a list in the order people need ringing is a shift's work. */
  rows.sort((a, b) => rank(b) - rank(a));
  if (!rows.length) { list.innerHTML = '<p class="muted small">No cases saved yet.</p>'; list.setAttribute("aria-busy", "false"); return; }
  list.innerHTML = rows.map(r => {
    const who = esc(r.ref || "this case");
    return `<div class="case${r.due && r.due.days >= 0 ? " due" : ""}" data-id="${esc(r.id)}" data-ref="${who}" data-calls="${esc(r.calls_made || 0)}">
      <div class="top"><span class="ref">${who} · grade ${esc(r.grade)} · ${esc(r.clinic || "—")}</span>
      <span class="pill ${r.urgency === "urgent" ? "r" : r.urgency === "referable" ? "a" : "g"}">${esc(r.urgency)}</span></div>
      ${r.due ? `<p class="duerow"><b>${esc(r.due.label)}</b> — ${esc(r.due.channel)}: ${esc(r.due.message)}</p>` : ""}
      <p class="sub">${esc(r.age)} / ${esc(r.sex)} · ${esc(r.city)} · screened ${esc(when(r.created))} · outcome: <b>${esc(r.outcome || "pending")}</b>${r.outcome_reason ? " — " + esc(r.outcome_reason) : ""}</p>
      <div class="outrow">
        ${r.due ? `<button type="button" data-act="called" aria-label="Record that ${who} was called today">Called them</button>` : ""}
        <button type="button" data-act="attended" aria-label="Mark ${who} as attended">Attended</button>
        <button type="button" data-act="not-yet" aria-label="Record that ${who} did not attend">Did not attend</button>
        <button type="button" data-act="replan" aria-label="Ask the agent to re-plan ${who}">Ask the agent to re-plan</button>
      </div></div>`;
  }).join("");
  list.setAttribute("aria-busy", "false");
}

/* A registry that lives in one browser is only trustworthy if the person
   can see it, take it away and wipe it. Three buttons, no settings screen. */
function showLocalRegistryTools() {
  if (document.getElementById("regtools")) return;
  const host = document.getElementById("registry").querySelector(".panel");
  const d = document.createElement("div");
  d.id = "regtools";
  d.innerHTML =
    `<p class="muted small" style="margin-top:18px">These cases are stored in <b>this browser on this device</b> and have
     never been sent anywhere. Clearing the browser's site data deletes them, so export before you do.</p>
     <div class="row"><button class="btn ghost" id="regexport" type="button">Export as JSON</button>
     <button class="btn ghost" id="regcsv" type="button">Export as CSV</button>
     <button class="btn ghost" id="regclear" type="button">Erase the registry</button></div>`;
  host.appendChild(d);
  const dl = (name, text, type) => {
    const u = URL.createObjectURL(new Blob([text], { type }));
    const a = document.createElement("a");
    a.href = u; a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(u), 4000);
  };
  const stamp = () => new Date().toISOString().slice(0, 10);
  document.getElementById("regexport").addEventListener("click", () =>
    dl(`nigahban-registry-${stamp()}.json`, db.exportJson(), "application/json"));
  document.getElementById("regcsv").addEventListener("click", async () => {
    const snap = await db.collection("cases").orderBy("created", "desc").limit(5000).get();
    const cols = ["ref", "age", "sex", "city", "grade", "urgency", "clinic", "outcome", "outcome_reason", "created"];
    const q = v => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
    const body = snap.docs.map(d2 => cols.map(c => q(d2.data()[c])).join(",")).join("\n");
    dl(`nigahban-registry-${stamp()}.csv`, cols.join(",") + "\n" + body, "text/csv");
  });
  document.getElementById("regclear").addEventListener("click", () => {
    if (!confirm("Erase every case stored in this browser? This cannot be undone. Export first if you need them.")) return;
    db.clear(); loadRegistry();
  });
}

/* The pharmacist's own locale formats the date, not ours. */
function when(iso) {
  if (!iso) return "date unknown";
  const d = new Date(iso);
  if (isNaN(d)) return "date unknown";
  try { return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(d); }
  catch (e) { return d.toDateString(); }
}

async function saveCase() {
  if (!db || !currentPlan || !screening) return;
  const ctx = patientContext();
  const clinic = CLINICS.find(c => c.id === currentPlan.clinic_id);
  const id = "c" + Date.now().toString(36);
  await db.doc("cases/" + id).set({
    ref: ctx.ref, age: ctx.age, sex: ctx.sex, city: ctx.city,
    grade: screening.grade, set: screening.drSet, urgency: currentPlan.urgency,
    clinic: clinic ? clinic.name : currentPlan.clinic_id,
    barriers: ctx.stated_barriers, outcome: "pending",
    /* The schedule travels with the case. Without it the registry is a list
       of things that happened; with it, it is tomorrow's call sheet. */
    followups: (currentPlan.followups || []).map(f => ({ day: f.day, channel: f.channel, message: f.message })),
    created: new Date().toISOString(),
  });
  $("#savecase").textContent = "Saved to the registry";
  setTimeout(() => ($("#savecase").textContent = "Save to registry"), 1800);
  loadRegistry();
}

/* ------------------------------------------------------------------ wire */
function handleImage(img, truth, rec) {
  truthGrade = truth === undefined ? null : truth;
  SAMPLE = rec || null;
  lastCanvas = cropRetina(img); lastCam = null; heatOn = false;
  $("#heat").textContent = "Heat map: off";
  renderHeat();
  $("#run").disabled = !drSession;
  $("#truth").textContent = truthGrade === null ? "" : "Sample loaded. Ground truth is revealed after screening.";
}
function loadFile(f) {
  const r = new FileReader();
  r.onload = e => { const im = new Image(); im.onload = () => handleImage(im); im.src = e.target.result; };
  r.readAsDataURL(f);
}

/* One tab implementation for both tab strips: the main stages and the three
   panes of a care plan. Roving tabindex and arrow keys, because a tablist that
   you cannot cross with the arrow keys is a row of buttons wearing a costume. */
function tabStrip(tabSel, panelSel, onShow) {
  const tabs = [...document.querySelectorAll(tabSel)];
  if (!tabs.length) return { show: () => {} };
  const panels = [...document.querySelectorAll(panelSel)];
  const key = t => t.dataset.tab || t.dataset.pane;
  const show = (t, focus) => {
    tabs.forEach(x => {
      const on = x === t;
      x.classList.toggle("active", on);
      x.setAttribute("aria-selected", on ? "true" : "false");
      x.tabIndex = on ? 0 : -1;
    });
    panels.forEach(p => p.classList.toggle("active", p.id === key(t)));
    if (focus) t.focus();
    if (onShow) onShow(key(t));
  };
  tabs.forEach(t => t.addEventListener("click", () => show(t)));
  tabs.forEach(t => t.addEventListener("keydown", e => {
    const i = tabs.indexOf(t);
    let j = -1;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") j = (i + 1) % tabs.length;
    if (e.key === "ArrowLeft" || e.key === "ArrowUp") j = (i - 1 + tabs.length) % tabs.length;
    if (e.key === "Home") j = 0;
    if (e.key === "End") j = tabs.length - 1;
    if (j < 0) return;
    e.preventDefault(); show(tabs[j], true);
  }));
  return { show, byKey: k => tabs.find(t => key(t) === k) };
}

const stages = tabStrip(".tab", ".view", k => {
  if (k === "registry") loadRegistry();
  if (location.hash.slice(1) !== k) history.replaceState(null, "", "#" + k);
});
tabStrip(".mini", ".pane");

/* Deep link: #case or #registry opens that stage, on load and on back. */
function fromHash() {
  const t = stages.byKey && stages.byKey(location.hash.slice(1));
  if (t) stages.show(t);
}
window.addEventListener("hashchange", fromHash);
fromHash();

$("#drop").addEventListener("click", () => $("#file").click());
$("#file").addEventListener("change", e => e.target.files[0] && loadFile(e.target.files[0]));
["dragenter", "dragover"].forEach(ev => $("#drop").addEventListener(ev, e => { e.preventDefault(); $("#drop").classList.add("over"); }));
["dragleave", "drop"].forEach(ev => $("#drop").addEventListener(ev, e => { e.preventDefault(); $("#drop").classList.remove("over"); }));
$("#drop").addEventListener("drop", e => { const f = e.dataTransfer.files[0]; if (f) loadFile(f); });
$("#heat").addEventListener("click", () => {
  if (!lastCam) return;
  heatOn = !heatOn;
  $("#heat").textContent = `Heat map: ${heatOn ? "on" : "off"}`;
  $("#heat").setAttribute("aria-pressed", heatOn ? "true" : "false");
  renderHeat();
});
$("#toCase").addEventListener("click", () => {
  document.querySelector('.tab[data-tab="case"]').click();
  $("#p_ref").focus();
});
$("#plan").addEventListener("click", () => runAgent());
$("#savecase").addEventListener("click", saveCase);
function copyFrom(srcSel, btnSel, label) {
  const b = $(btnSel);
  b.addEventListener("click", async () => {
    const was = b.textContent;
    try {
      await navigator.clipboard.writeText($(srcSel).textContent);
      b.textContent = "Copied";
    } catch (e) {
      b.textContent = "Press and hold to copy";
    }
    setTimeout(() => { b.textContent = was; }, 1900);
  });
}
copyFrom("#scriptbox", "#copyscript");
copyFrom("#letterbox", "#copyletter");
document.querySelectorAll("#lay .lb").forEach(b => b.addEventListener("click", () => {
  layLang = b.dataset.lang;
  document.querySelectorAll("#lay .lb").forEach(x => {
    const on = x === b;
    x.classList.toggle("active", on);
    x.setAttribute("aria-pressed", on ? "true" : "false");
  });
  if (screening) renderLay(screening);
}));
/* ------------------------------------------------- the patient's screen

   The panel above is for the pharmacist: it sits inside a tool, surrounded by
   confidence sets and capture metrics. The moment the phone crosses the
   counter none of that should be on it. This is the same words, at the size
   somebody reads at arm's length with an eye problem, in their language,
   with the tool put away — and it closes with a button a patient would not
   press by accident.                                                        */
let patientLang = "en";

function renderPatient() {
  if (!screening) return;
  const L = patientLang, rtl = L === "ur";
  const lines = layLines(screening, L), labels = LAY_LABELS[L];
  const b = $("#pbody");
  b.lang = L; b.dir = rtl ? "rtl" : "ltr";
  b.classList.toggle("ur", rtl);
  b.innerHTML = lines.map((t, i) => {
    const li = i < labels.length ? i : labels.length - 1;
    const lab = (lines.length > labels.length && i === 2) ? "" : esc(labels[li]);
    return `<div class="pq">${lab ? `<p class="pk">${lab}</p>` : ""}<p class="pa">${esc(t)}</p></div>`;
  }).join("") + `<p class="pfootnote">${esc(LAY_FOOT[L])}</p>`;
  $$("#patient .pl").forEach(x => {
    const on = x.dataset.plang === L;
    x.classList.toggle("active", on);
    x.setAttribute("aria-pressed", on ? "true" : "false");
  });
  $("#pspeak").hidden = !tts;
  $("#pspeak").innerHTML = rtl ? "&#9654;&nbsp; سنیں" : "&#9654;&nbsp; Listen";
  $("#pclose").textContent = rtl ? "واپس" : "Done";
}

function openPatient() {
  if (!screening) return;
  patientLang = layLang;
  renderPatient();
  const p = $("#patient");
  p.hidden = false;
  document.body.classList.add("handed");
  /* The tool is not merely covered: it is taken out of the tab order and out
     of the screen reader, so nothing behind this screen can be reached by a
     patient prodding at the phone. */
  document.querySelector(".shell").inert = true;
  if (p.requestFullscreen) p.requestFullscreen().catch(() => {});
  $("#pclose").focus();
}
function closePatient() {
  $("#patient").hidden = true;
  document.body.classList.remove("handed");
  document.querySelector(".shell").inert = false;
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  $("#handover").focus();
}
$("#handover").addEventListener("click", openPatient);
$("#pclose").addEventListener("click", closePatient);
document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("#patient").hidden) closePatient(); });
$$("#patient .pl").forEach(b => b.addEventListener("click", () => {
  patientLang = b.dataset.plang; renderPatient();
}));
$("#pspeak").addEventListener("click", async () => {
  if (!tts || !screening) return;
  const b = $("#pspeak"), was = b.innerHTML;
  b.disabled = true; b.textContent = patientLang === "ur" ? "…پڑھا جا رہا ہے" : "Reading…";
  try { await tts.speak(layLines(screening, patientLang).join(" ") + " " + LAY_FOOT[patientLang], { language: patientLang }); }
  catch (e) {}
  b.disabled = false; b.innerHTML = was;
});

$("#layspeak").addEventListener("click", async () => {
  if (!tts || !screening) return;
  const b = $("#layspeak"), was = b.textContent;
  b.disabled = true; b.textContent = "Reading…";
  try { await tts.speak(layLines(screening, layLang).join(" ") + " " + LAY_FOOT[layLang], { language: layLang }); }
  catch (e) { /* the pharmacist reads it off the screen instead */ }
  b.disabled = false; b.textContent = was;
});

const LANG = { Urdu: "ur", Sindhi: "sd", Punjabi: "pa", Pashto: "ps", English: "en" };
$("#speak").addEventListener("click", async () => {
  if (!tts || !currentPlan) return;
  const code = LANG[$("#p_lang").value] || "en";
  try {
    await tts.speak(currentPlan.patient_script_native.slice(0, 1900), { language: code });
  } catch (e) {
    try { await tts.speak(currentPlan.patient_script_english.slice(0, 1900), { language: "en" }); }
    catch (e2) {}
  }
});
$("#reglist").addEventListener("click", async e => {
  const b = e.target.closest("button[data-act]"); if (!b || !db) return;
  const id = b.closest(".case").dataset.id, act = b.dataset.act;
  if (act === "attended") { await db.doc("cases/" + id).update({ outcome: "attended" }); loadRegistry(); }
  /* A call made is the only way the sheet moves on. The case drops to the
     next step of its own schedule rather than disappearing. */
  if (act === "called") {
    const made = Number(b.closest(".case").dataset.calls || 0) + 1;
    await db.doc("cases/" + id).update({ calls_made: made, last_call: new Date().toISOString() });
    loadRegistry();
  }
  if (act === "not-yet") {
    const row = b.closest(".outrow");
    if (!row.querySelector("input")) {
      const i = document.createElement("input");
      i.type = "text";
      i.placeholder = "Why not? Then press Enter…";
      i.setAttribute("aria-label", "Why " + (b.closest(".case").dataset.ref || "this patient") + " did not attend");
      i.addEventListener("keydown", async ev => {
        if (ev.key !== "Enter") return;
        await db.doc("cases/" + id).update({ outcome: "did not attend", outcome_reason: i.value });
        loadRegistry();
      });
      row.appendChild(i); i.focus();
    }
  }
  if (act === "replan") {
    document.querySelector('.tab[data-tab="case"]').click();
    if (!sample) {
      // the protocol's second pass: say plainly that the first lever failed
      // and that the pharmacist must change the input, because a rule set
      // re-run on the same facts returns the same plan
      runProtocol("this patient did not attend — change what you recorded as the barrier, or pick a different clinic, then run it again. A protocol given the same facts returns the same plan.");
      return;
    }
    runAgent(`IMPORTANT — THIS IS A RE-PLAN. The patient did NOT attend after the previous plan. The previous plan sent them to "${currentPlan ? currentPlan.clinic_id : "a clinic"}" with this strategy: "${currentPlan ? currentPlan.barrier_strategy : "unknown"}". It failed. Do not repeat it. Work out what else could be blocking them, choose a different lever — a different hospital, a different day, involving a family member, a shorter first visit — and write a genuinely different plan.`);
  }
});

$("#run").addEventListener("click", async () => {
  if (!drSession || !lastCanvas) return;
  $("#run").disabled = true; $("#run").textContent = "Screening…";
  $("#run").setAttribute("aria-busy", "true");
  try {
    const q = quality(lastCanvas), t0 = performance.now();
    const dr = await readEye(drSession, lastCanvas);
    let ocProbs = null, ocSet = null, ocTop = null;
    if (ocSession) {
      ocProbs = (await readEye(ocSession, lastCanvas)).probs;
      ocSet = conformalSet(ocProbs, OCMETA.qhat != null ? OCMETA.qhat : 0.9);
      const order = ocProbs.map((p, i) => [i, p]).sort((a, b) => b[1] - a[1]);
      ocTop = order.slice(0, 3).map(([i, p]) => ({ condition: (OCMETA.classes || [])[i], probability: +p.toFixed(3) }));
    }
    const ms = Math.round(performance.now() - t0);
    const drProbs = dr.probs;
    const ev = drProbs.reduce((s, p, i) => s + p * i, 0);
    let grade = 0; for (const t of (META.thresholds || [0.5, 1.5, 2.5, 3.5])) if (ev > t) grade++;
    const drSet = conformalSet(drProbs, META.qhat != null ? META.qhat : 0.9);
    const cam = dr.cam, S = 7;
    lastCam = new Float32Array(S * S);
    for (let k = 2; k < 5; k++) for (let i = 0; i < S * S; i++) lastCam[i] += cam[k * S * S + i];
    screening = { drProbs, drSet, grade, worstGrade: drSet.length ? Math.max(grade, ...drSet) : grade,
                  ev, quality: q, ocProbs, ocSet, ocTop, ms };
    showScreening(screening);
    renderHeat();
  } catch (err) {
    $("#verdict").innerHTML = `<div class="tri" style="color:var(--r)">Error</div>
      <div class="headline">Could not screen this image</div><div class="act">${esc(err)}</div>`;
  }
  $("#run").disabled = false; $("#run").textContent = "Screen this eye";
  $("#run").removeAttribute("aria-busy");
});

/* ---------------------------------------------------------------- boot */
(async () => {
  // The demo eyes are chosen by src/pick_samples.py against a written rule:
  // the median correct eye per grade, one deliberate miss, one the capture
  // gate refuses. Picking the five the model happens to nail is a bad way to
  // demo a model and a worse way to trust one.
  const sm = $("#samples");
  try { SAMPLES = await (await fetch("samples.json")).json(); } catch (e) { SAMPLES = null; }
  const list = (SAMPLES && SAMPLES.samples) ||
    [0, 1, 2, 3, 4].map(i => ({ file: `sample${i}.jpg`, truth: i, role: "typical" }));
  const LABEL = { miss: "A miss", ungradable: "Ungradable" };
  sm.innerHTML = list.map((x, i) => {
    const lab = LABEL[x.role] || `Grade ${x.truth}`;
    const aria = x.role === "miss" ? "Load the sample eye this model gets wrong"
      : x.role === "ungradable" ? "Load the sample photograph the capture check refuses"
      : `Load a held-out eye with ground-truth grade ${x.truth}`;
    return `<button type="button" data-i="${i}" aria-label="${aria}"${x.role !== "typical" ? ' class="alt"' : ""}>${lab}</button>`;
  }).join("");
  sm.addEventListener("click", e => {
    const b = e.target.closest("button[data-i]"); if (!b) return;
    const x = list[+b.dataset.i], im = new Image();
    im.onload = () => handleImage(im, x.truth, x); im.src = x.file;
  });

  // How good is it, in the page, not in a README.
  try {
    const ev = await (await fetch("evaluation.json")).json();
    const d = ev.dr, o = ev.ocular;
    const pc = v => (v * 100).toFixed(1) + "%";
    const f3 = v => (v == null ? "&mdash;" : v.toFixed(3));
    const row = (k, v) => `<tr><td>${k}</td><td>${v}</td></tr>`;
    $("#howgood tbody").innerHTML = [
      row("Referable retinopathy (grade &ge; 2), AUC", f3(d.referable_auc)),
      d.sight_threatening_auc != null ? row("Sight-threatening disease, AUC", f3(d.sight_threatening_auc)) : "",
      row("Agreement with the grader (quadratic kappa)", f3(d.qwk)),
      row(`Prediction sets: coverage against a ${pc(ev.coverage_target)} target`, pc(d.empirical_coverage)),
      row("Sight-threatening eyes sent to an ophthalmologist", pc(d.workload.sensitivity_sight_threatening)),
      row("Referable eyes sent to an ophthalmologist", pc(d.workload.sensitivity_referable)),
      row("Eyes sent home, per 1,000", String(d.workload.sent_home)),
      row("Of those, referable disease missed", String(d.workload.sent_home_missed_referable)),
      row("Eight ocular findings, macro AUC", f3(o.macro_auc)),
    ].join("");
    $("#howgoodnote").textContent =
      `Measured on ${d.n_test.toLocaleString()} held-out retinas and ${o.n_test.toLocaleString()} held-out ocular `
      + `studies, neither seen in training or calibration. Of every 1,000 eyes, `
      + `${d.workload.sent_to_ophthalmologist} go to an ophthalmologist. An eye goes home only when one grade is left and it is 0 or 1. `
      + `This is a triage aid, not a diagnosis: it has never been validated in a clinic and it is not an `
      + `approved medical device.`;
  } catch (e) {
    $("#howgood tbody").innerHTML = '<tr><td>No evaluation report shipped with this build</td><td>&mdash;</td></tr>';
  }

  try {
    ort.env.wasm.wasmPaths = "./"; ort.env.wasm.numThreads = 1; ort.env.logLevel = "error";
    META = await (await fetch("model_meta.json")).json();
    try { OCMETA = await (await fetch("ocular_meta.json")).json(); } catch (e) { OCMETA = {}; }
    // The host serves a fixed set of extensions and .onnx is not one of them, so the
    // graphs ship as .wasm and are handed to the runtime as bytes rather than a URL.
    const bytes = async (u) => new Uint8Array(await (await fetch(u)).arrayBuffer());
    const t0 = performance.now();
    drSession = await ort.InferenceSession.create(await bytes("dr-model.wasm"), { executionProviders: ["wasm"] });
    try { ocSession = await ort.InferenceSession.create(await bytes("ocular-model.wasm"), { executionProviders: ["wasm"] }); }
    catch (e) { ocSession = null; }
    const mb = (META.size_mb || 0) + (OCMETA.size_mb || 0);
    $("#mstatus").innerHTML = `<b><i aria-hidden="true">●</i> ${ocSession ? "Two models" : "Model"} ready</b> — ${mb.toFixed(1)} MB, offline in ${Math.round(performance.now() - t0)} ms`;
    if (lastCanvas) $("#run").disabled = false;
  } catch (e) {
    $("#mstatus").textContent = "Models failed to load: " + e;
  }

  const use = (n) => (window.claude && window.claude.use)
    ? Promise.resolve(window.claude.use(n)).catch(() => null) : Promise.resolve(null);
  [sample, db, tts] = await Promise.all([use("sample"), use("db"), use("tts")]);

  /* Outside Claude there is no language model and no hosted registry. The
     product does not lose three features over that: the plan comes from the
     protocol in offline.js, the registry lives in this browser, and the
     voice is the browser's own. Which one is running is stated, not hidden. */
  const OFF = window.NigahbanOffline;
  if (!db && OFF) db = OFF.db;
  if (!tts && OFF && OFF.tts.has("en")) tts = OFF.tts;

  $("#astatus").innerHTML = sample
    ? `<b><i aria-hidden="true">●</i> Case manager: AI</b>${db ? (db.local ? " · registry on this device" : " · registry on") : ""}`
    : `<b><i aria-hidden="true">●</i> Case manager: on-device protocol</b>${db && db.local ? " · registry on this device" : ""}`;
  $("#astatus").classList.toggle("warn", !sample && !OFF);
  $("#astatus").title = sample
    ? "A language model plans the referral, with the clinic directory as a tool."
    : "No model here, so the plan is built from the written protocol in the browser. Same plan object, fully auditable.";
  if (screening) $("#plan").disabled = !(sample || OFF);
  if (db) loadRegistry();
  if (db && db.local) showLocalRegistryTools();
})();
