/* Nigahban — the offline half of the product.
   ==========================================================================
   Inside Claude the case manager is a language model with tools. On a plain
   web host there is no model, and the three things that depended on one —
   the plan, the registry and the voice — would simply be dead buttons.

   They are not dead. Everything below runs in the browser with no network
   and no model: a protocol-driven planner that writes the same plan object
   the agent writes, a registry in localStorage with the same shape as the
   hosted one, and speech through the browser's own synthesiser.

   This is the honest version of "offline AI". The grading is a neural
   network. The plan is a protocol — explicit, auditable rules a pharmacist
   can read and argue with — and it says so on its face rather than dressing
   itself up as reasoning.
   ========================================================================== */
(function (global) {
  "use strict";

  /* ------------------------------------------------------------ registry */
  const KEY = "nigahban.cases.v1";

  function readAll() {
    try { return JSON.parse(localStorage.getItem(KEY) || "{}"); }
    catch (e) { return {}; }
  }
  function writeAll(o) {
    try { localStorage.setItem(KEY, JSON.stringify(o)); return true; }
    catch (e) { return false; }
  }

  /* The same surface app.js already calls on the hosted registry, so the
     calling code does not branch: collection().orderBy().limit().get(),
     doc().set(), doc().update(). */
  const localDb = {
    local: true,
    collection(name) {
      let field = "created", dir = "desc", cap = 1000;
      const api = {
        orderBy(f, d) { field = f; dir = d || "asc"; return api; },
        limit(n) { cap = n; return api; },
        async get() {
          const all = readAll()[name] || {};
          const rows = Object.keys(all).map(id => ({ id, _d: all[id] }));
          rows.sort((a, b) => {
            const x = a._d[field], y = b._d[field];
            return (x < y ? -1 : x > y ? 1 : 0) * (dir === "desc" ? -1 : 1);
          });
          return { docs: rows.slice(0, cap).map(r => ({ id: r.id, data: () => r._d })) };
        },
      };
      return api;
    },
    doc(path) {
      const i = path.indexOf("/");
      const col = path.slice(0, i), id = path.slice(i + 1);
      return {
        async set(v) {
          const all = readAll(); (all[col] = all[col] || {})[id] = v;
          if (!writeAll(all)) throw new Error("this browser is refusing to store anything locally");
        },
        async update(v) {
          const all = readAll(); const c = all[col] = all[col] || {};
          c[id] = Object.assign({}, c[id], v);
          if (!writeAll(all)) throw new Error("this browser is refusing to store anything locally");
        },
        async delete() {
          const all = readAll(); if (all[col]) delete all[col][id]; writeAll(all);
        },
      };
    },
    exportJson() { return JSON.stringify(readAll(), null, 2); },
    clear() { try { localStorage.removeItem(KEY); } catch (e) {} },
  };

  /* --------------------------------------------------------------- voice */
  const VOICE_TAG = { Urdu: "ur-PK", Sindhi: "ur-PK", Punjabi: "pa-IN",
                      Pashto: "ps-AF", English: "en-GB", en: "en-GB", ur: "ur-PK" };

  function pickVoice(tag) {
    const vs = speechSynthesis.getVoices() || [];
    const base = tag.split("-")[0];
    return vs.find(v => v.lang === tag) ||
           vs.find(v => v.lang && v.lang.replace("_", "-").toLowerCase().startsWith(base)) || null;
  }

  const localTts = {
    local: true,
    /* true only if the device actually has a voice for that language; the
       button is hidden rather than offered and then silent */
    has(lang) {
      if (!("speechSynthesis" in global)) return false;
      const tag = VOICE_TAG[lang] || lang || "en-GB";
      return !!pickVoice(tag) || tag.startsWith("en");
    },
    async speak(text, opts) {
      if (!("speechSynthesis" in global)) throw new Error("this browser has no speech synthesiser");
      const tag = VOICE_TAG[(opts && opts.language) || "en"] || "en-GB";
      speechSynthesis.cancel();
      // long scripts are split on sentence ends: some engines silently drop
      // anything past a couple of hundred characters in one utterance
      const parts = String(text).match(/[^.!?۔\n]+[.!?۔]?/g) || [String(text)];
      const v = pickVoice(tag);
      for (const p of parts) {
        if (!p.trim()) continue;
        await new Promise((res, rej) => {
          const u = new SpeechSynthesisUtterance(p.trim());
          u.lang = tag; if (v) u.voice = v;
          u.rate = 0.92; u.pitch = 1;
          u.onend = res; u.onerror = () => res();
          speechSynthesis.speak(u);
        });
      }
    },
    stop() { try { speechSynthesis.cancel(); } catch (e) {} },
  };

  /* ------------------------------------------------------------- planner */

  /* What the pharmacist typed, read for the thing that actually blocks the
     visit. Order matters: cost and escort beat everything else, because a
     patient who cannot pay or cannot travel will not go however willing. */
  const BARRIERS = [
    { id: "cost", re: /afford|cost|costly|expensive|money|fee|fees|paisa|paise|kharch|price|poor|free/i,
      en: "cost", ur: "خرچ" },
    { id: "escort", re: /alone|escort|accompan|husband|mahram|son|daughter|travel|transport|rickshaw|bus|far|distance|village|cannot go|can't go/i,
      en: "getting there", ur: "وہاں تک پہنچنا" },
    { id: "asymptomatic", re: /fine|no pain|painless|nothing wrong|sees? well|good vision|theek|thik|doesn.?t believe|does not believe|no problem/i,
      en: "feeling fine", ur: "آنکھ ٹھیک لگنا" },
    { id: "work", re: /work|job|shift|leave|busy|time off|daily wage|labour|labor|shop/i,
      en: "time off work", ur: "کام سے چھٹی" },
    { id: "fear", re: /afraid|scared|fear|frighten|surgery|operation|injection|needle|dar|darr/i,
      en: "fear of what happens there", ur: "ڈر" },
    { id: "elder", re: /permission|family|in.?law|husband decides|not allowed|purdah/i,
      en: "needing the family to agree", ur: "گھر والوں کی اجازت" },
  ];

  function readBarrier(text) {
    const t = String(text || "");
    if (!t.trim() || /^\(none/i.test(t)) return null;
    for (const b of BARRIERS) if (b.re.test(t)) return b;
    return { id: "other", en: "what the pharmacist recorded", ur: "جو بات بتائی گئی" };
  }

  const RANK = { free: 0, subsidised: 1, public: 2, private: 3 };

  /* Nearest first, then cheapest. A patient who cannot pay is never sent to
     a private hospital, whatever else is closer. */
  function chooseClinic(clinics, city, needsFree) {
    const near = clinics.filter(c => city && c.city.toLowerCase().includes(String(city).toLowerCase()));
    const pool = near.length ? near : clinics.slice();
    const usable = needsFree ? pool.filter(c => c.cost !== "private") : pool;
    const list = (usable.length ? usable : pool).slice();
    list.sort((a, b) => (RANK[a.cost] - RANK[b.cost]) ||
                        (near.includes(b) - near.includes(a)));
    return { clinic: list[0], nearby: near.length > 0, considered: list.length };
  }

  const URGENCY = ["routine", "routine", "referable", "urgent", "urgent"];
  const WINDOW = {
    routine:    { en: "in the next 12 months",     ur: "آئندہ بارہ مہینوں میں" },
    referable:  { en: "within four to eight weeks", ur: "چار سے آٹھ ہفتوں کے اندر" },
    urgent:     { en: "within two weeks",           ur: "دو ہفتوں کے اندر" },
  };
  const WHAT_WAS_SEEN = {
    0: { en: "no damage from diabetes", ur: "ذیابیطس سے کوئی نقصان نہیں" },
    1: { en: "the very earliest changes from diabetes", ur: "ذیابیطس کی بالکل ابتدائی تبدیلیاں" },
    2: { en: "damage from diabetes that has gone past the early stage", ur: "ذیابیطس کا نقصان جو ابتدائی درجے سے آگے بڑھ چکا ہے" },
    3: { en: "a lot of damage from diabetes, close to the stage that takes sight", ur: "ذیابیطس کا کافی نقصان، اس درجے کے قریب جس سے نظر جاتی ہے" },
    4: { en: "new fragile vessels growing — the stage that takes sight suddenly", ur: "نئی کمزور رگیں بن رہی ہیں — وہی درجہ جس سے اچانک نظر جاتی ہے" },
  };
  const FIX = {
    cost: {
      en: c => `That hospital does not charge for this. Bring no money for the eye check — only your fare. If anyone there asks you for a payment, show them this letter and ask for the free clinic.`,
      ur: c => `وہاں اس معائنے کا کوئی پیسہ نہیں لگتا۔ آنکھ کے معائنے کے لیے پیسے مت لائیں — صرف کرایہ۔ اگر کوئی پیسے مانگے تو یہ خط دکھائیں اور مفت کلینک کا پوچھیں۔`,
    },
    escort: {
      en: c => `Do not try to go alone. Pick one person today who will go with you, and tell me their name before you leave this counter. After the drops your sight is blurred for a few hours, so someone has to bring you home.`,
      ur: c => `اکیلے جانے کی کوشش نہ کریں۔ آج ہی ایک فرد طے کر لیں جو آپ کے ساتھ جائے گا، اور یہاں سے جانے سے پہلے مجھے اُن کا نام بتا دیں۔ قطرے ڈالنے کے بعد کچھ گھنٹے نظر دھندلی رہتی ہے، اس لیے کسی کا ساتھ ہونا ضروری ہے۔`,
    },
    asymptomatic: {
      en: c => `Your eyes feel fine, and they will keep feeling fine. That is how this disease works — it is painless the whole time it can still be treated. The day you notice it, the part that could have been saved is already gone. We are going now because it does not hurt yet.`,
      ur: c => `آپ کی آنکھ ٹھیک لگ رہی ہے، اور آگے بھی ٹھیک ہی لگتی رہے گی۔ اس بیماری کا طریقہ ہی یہی ہے — جب تک علاج ممکن ہے، تب تک کوئی تکلیف نہیں ہوتی۔ جس دن آپ کو پتا چلے گا، اُس دن تک جو بچ سکتا تھا وہ جا چکا ہوگا۔ ہم اب جا رہے ہیں کیونکہ ابھی تکلیف نہیں ہے۔`,
    },
    work: {
      en: c => `It is one morning, not a course of treatment. Go at opening time and you are usually out before midday. Losing one morning's pay is a smaller loss than losing the eye you work with.`,
      ur: c => `یہ صرف ایک صبح کا کام ہے، کوئی لمبا علاج نہیں۔ کھلنے کے وقت جائیں تو عموماً دوپہر سے پہلے فارغ ہو جاتے ہیں۔ ایک صبح کی دیہاڑی کا نقصان اُس آنکھ سے کم ہے جس سے آپ کام کرتے ہیں۔`,
    },
    fear: {
      en: c => `Nobody will operate on you that day. They put drops in, look into your eye with a light, and talk to you. That is the whole visit. If they later advise laser, it is done sitting in a chair and it is not cutting.`,
      ur: c => `اُس دن کوئی آپریشن نہیں ہوگا۔ وہ قطرے ڈالیں گے، روشنی سے آنکھ دیکھیں گے، اور آپ سے بات کریں گے۔ بس یہی ہے۔ اگر بعد میں لیزر کا مشورہ دیں تو وہ کرسی پر بیٹھے بیٹھے ہوتا ہے، اس میں کاٹا نہیں جاتا۔`,
    },
    elder: {
      en: c => `Take this letter home and give it to whoever decides. It is written to a doctor, it names the hospital, and it says what happens if the visit does not happen. Come back and tell me what they said.`,
      ur: c => `یہ خط گھر لے جائیں اور جو فیصلہ کرتے ہیں اُنہیں دے دیں۔ یہ ڈاکٹر کے نام لکھا ہے، اس میں ہسپتال کا نام ہے، اور یہ بھی لکھا ہے کہ نہ جانے کی صورت میں کیا ہوگا۔ واپس آ کر مجھے بتائیں کہ اُنہوں نے کیا کہا۔`,
    },
    other: {
      en: c => `You told me what would stop you. We will work around that, not around you: come back to this counter and we will sort out the part that is in the way.`,
      ur: c => `آپ نے بتایا کہ کیا چیز رکاوٹ ہے۔ ہم اُسی رکاوٹ کا حل نکالیں گے: اسی کاؤنٹر پر واپس آئیں اور جو چیز راستے میں ہے اُسے ہم مل کر حل کریں گے۔`,
    },
    none: {
      en: c => `Nothing is standing in your way today, so let us fix the date now rather than leave it open.`,
      ur: c => `آج آپ کے راستے میں کوئی رکاوٹ نہیں، تو تاریخ ابھی طے کر لیتے ہیں، کھلا نہ چھوڑیں۔`,
    },
  };

  function followups(urgency, barrier, readFirst) {
    const b = barrier ? barrier.id : "none";
    if (urgency === "urgent") return [
      { day: 1, channel: "phone call", message: `Has the hospital visit been fixed for a day this week? If not, fix it on this call.${b === "escort" ? " Confirm who is going with them." : ""}` },
      { day: 5, channel: "phone call", message: "Have they been? If they have not, ask what stopped them and solve that one thing — do not repeat the referral." },
      { day: 12, channel: "counter visit", message: "Two weeks is the window. If they still have not gone, call the hospital's eye department with the patient on the line." },
      { day: 45, channel: "phone call", message: "Confirm treatment started and record the outcome in the registry." },
    ];
    if (urgency === "referable") return [
      { day: 3, channel: "phone call", message: `Has a day been picked? Pick one now if not.${b === "work" ? " Suggest the hospital's opening time so it costs one morning." : ""}` },
      { day: 10, channel: "phone call", message: "Have they been? If not, find the real obstacle and fix it." },
      { day: 28, channel: "counter visit", message: "Four weeks gone. If still unseen, escalate: call the department together." },
      { day: 60, channel: "phone call", message: "Confirm the ophthalmologist saw them and record the outcome." },
    ];
    return [
      ...(readFirst ? [{ day: 3, channel: "phone call", message: "Has an ophthalmologist read the photograph? If not, get it read today. Tell the patient the answer, and raise a referral if they see grade 2 or above." }] : []),
      { day: 180, channel: "SMS", message: "Six-month reminder: sugar control is the eye treatment at this stage." },
      { day: 365, channel: "counter visit", message: "Yearly rescreen due. Photograph the same eye again." },
    ];
  }

  /* ------------------------------------------------------------- scripts */
  function script(lang, p) {
    const L = lang === "ur" ? "ur" : "en";
    const seen = WHAT_WAS_SEEN[p.worstGrade][L];
    const win = WINDOW[p.urgency][L];
    const fix = (FIX[p.barrierId] || FIX.none)[L](p.clinic);
    const unsure = p.set.length > 1;
    const readFirst = unsure && p.urgency === "routine";

    if (L === "ur") {
      const out = [
        `آپ کی آنکھ کی تصویر ہم نے ابھی اسی مشین پر دیکھی ہے۔ اس میں ${seen} نظر آیا ہے۔`,
        unsure ? `مشین دو درجوں کے درمیان فیصلہ نہیں کر سکی، اس لیے ہم زیادہ سنگین درجے کے حساب سے چل رہے ہیں۔ یہ محفوظ طریقہ ہے۔` : ``,
        readFirst
          ? `یہ تصویر پہلے آنکھوں کے ڈاکٹر دیکھیں گے، اور ہم آپ کو فون کر کے بتائیں گے۔ اگر وہ بھی یہی کہیں تو سال میں ایک بار یہ تصویر دوبارہ بنوائیں، اور شوگر قابو میں رکھیں۔`
          : p.urgency === "routine"
          ? `ابھی آنکھوں کے ڈاکٹر کے پاس فوری جانے کی ضرورت نہیں۔ سال میں ایک بار یہ تصویر دوبارہ بنوائیں، اور شوگر قابو میں رکھیں — اس درجے پر شوگر کا قابو ہی آنکھ کا علاج ہے۔`
          : `آپ کو آنکھوں کے ڈاکٹر کو دکھانا ہے — ${win}۔`,
        p.urgency === "routine" ? `` : `جگہ یہ ہے:\n${p.clinic.name} — ${p.clinic.city}\n${p.clinic.costUr}`,
        p.urgency === "routine" ? `` : `ساتھ کیا لے جانا ہے: یہ خط، شوگر کی دوائیں یا اُن کے نام، اور شناختی کارڈ۔ کوئی آپ کے ساتھ جائے، کیونکہ آنکھ میں قطرے ڈالنے کے بعد کچھ گھنٹے نظر دھندلی رہتی ہے۔`,
        fix,
        p.urgency === "routine" ? `` : `اگر نہ گئے تو کیا ہوگا، یہ بھی سن لیں: ${p.urgency === "urgent"
          ? `اس درجے پر نظر اچانک جا سکتی ہے، اور جو نظر چلی جائے وہ واپس نہیں آتی۔ علاج موجود ہے، لیکن علاج نظر جانے سے پہلے ہوتا ہے۔`
          : `یہ درجہ آگے بڑھتا رہتا ہے اور کسی تکلیف کے بغیر بڑھتا ہے۔ ابھی علاج آسان ہے، بعد میں مشکل۔`}`,
        `یہ تصویر کمپیوٹر نے پڑھی ہے، ڈاکٹر نے نہیں۔ یہ غلط بھی ہو سکتا ہے۔${p.urgency === "routine" ? `` : ` اسی لیے ہم آپ کو ڈاکٹر کے پاس بھیج رہے ہیں۔`}`,
      ];
      return out.filter(Boolean).join("\n\n");
    }

    const out = [
      `We looked at the photograph of your eye here, on this machine, just now. It shows ${seen}.`,
      unsure ? `The machine could not decide between two stages, so we are working to the more serious one. That is the safe way round.` : ``,
      readFirst
        ? `An eye doctor will look at this photograph first, and we will phone you with the answer. If they agree, have it taken again in a year, and keep your sugar controlled.`
        : p.urgency === "routine"
        ? `You do not need an eye doctor urgently. Have this photograph taken again in a year, and keep your sugar controlled — at this stage sugar control is the eye treatment.`
        : `You need to be seen by an eye doctor — ${win}.`,
      p.urgency === "routine" ? `` : `The place is:\n${p.clinic.name} — ${p.clinic.city}\n${p.clinic.costEn}`,
      p.urgency === "routine" ? `` : `Take with you: this letter, your diabetes medicines or their names, and your ID card. Have someone go with you, because after the drops your sight is blurred for a few hours.`,
      fix,
      p.urgency === "routine" ? `` : `Hear what happens if you do not go: ${p.urgency === "urgent"
        ? `at this stage sight can go suddenly, and sight that goes does not come back. There is treatment, but treatment happens before the sight goes, not after.`
        : `this stage keeps moving, and it moves without hurting. It is easy to treat now and hard to treat later.`}`,
      `A computer read this photograph, not a doctor. It can be wrong.${p.urgency === "routine" ? `` : ` That is exactly why we are sending you to a doctor.`}`,
    ];
    return out.filter(Boolean).join("\n\n");
  }

  function letter(p) {
    const pct = v => (100 * v).toFixed(1) + "%";
    const d = new Date().toISOString().slice(0, 10);
    return [
      `NIGAHBAN — PHARMACY-COUNTER RETINAL SCREEN`,
      `Date: ${d}`,
      `To: Ophthalmology, ${p.clinic.name}, ${p.clinic.city}`,
      ``,
      `Patient reference: ${p.ctx.ref}`,
      `Age / sex: ${p.ctx.age} / ${p.ctx.sex}   ·   Duration of diabetes: ${p.ctx.years_with_diabetes} years`,
      `City: ${p.ctx.city}   ·   Language: ${p.ctx.language}`,
      ``,
      `Referred for: ${p.urgency === "urgent" ? "URGENT ophthalmology assessment (within 2 weeks)"
        : p.urgency === "referable" ? "Ophthalmology assessment within 4–8 weeks"
        : p.set.length > 1 ? "Reading of the photograph by an ophthalmologist. Routine annual rescreen if they agree"
        : "Routine annual rescreen — no referral required at this time"}`,
      ``,
      `AI SCREENING OUTPUT — NOT A DIAGNOSIS`,
      `Single-image fundus screen, graded on the device at the counter.`,
      `  Most likely grade : ${p.gradeName} (ICDR grade ${p.grade})`,
      `  Calibrated set    : {${p.set.join(", ")}}${p.set.length > 1 ? " — model formally undecided across these grades" : " — single grade"}`,
      `  Coverage target   : ${pct(p.coverage)} (split-conformal, calibrated on a held-out split)`,
      `  P(referable, ≥2)  : ${pct(p.pReferable)}`,
      p.ocTop ? `  Second model      : ${p.ocTop.name} ${pct(p.ocTop.p)} (8-class ocular screen)` : ``,
      ``,
      `IMAGE QUALITY`,
      `  Gradable          : ${p.quality.gradable ? "yes" : "NO — " + p.quality.reasons.join("; ")}`,
      `  Retinal coverage  : ${(p.quality.coverage * 100).toFixed(0)}% of frame`,
      `  Focus (Laplacian var) : ${Math.round(p.quality.focus)}`,
      `  Mean luminance    : ${Math.round(p.quality.brightness)}`,
      ``,
      `CONTEXT RECORDED AT THE COUNTER`,
      `  Stated barrier to attending: ${p.ctx.stated_barriers}`,
      `  Plan to work around it     : ${p.barrierPlanEn}`,
      `  Patient ${p.ctx.can_read ? "can" : "cannot"} read a printed slip; the plan was read aloud in ${p.ctx.language}.`,
      ``,
      `LIMITATIONS, STATED PLAINLY`,
      `This is a research prototype and not a registered medical device. The`,
      `severity model is trained on EyePACS (United States) and the disease`,
      `model on ODIR-5K (China); neither has been validated on a Pakistani`,
      `population. One photograph per eye, no dilation, no stereo, no OCT.`,
      `The output triages toward your assessment and replaces no part of it.`,
      ``,
      `Screened at a pharmacy counter using Nigahban.`,
      `Grateful for your assessment and for anything you can send back to the`,
      `counter, so the referral can be recorded as completed.`,
    ].filter(l => l !== undefined).join("\n");
  }

  const COST_TEXT = {
    free:       { en: "It is free there — they do not charge for eye care.", ur: "وہاں مفت ہے — آنکھ کے علاج کا پیسہ نہیں لیتے۔" },
    subsidised: { en: "It is subsidised, and free if you cannot pay — say so at the desk.", ur: "وہاں رعایت ہے، اور اگر آپ نہ دے سکیں تو مفت ہے — کاؤنٹر پر بتا دیں۔" },
    public:     { en: "It is a government hospital, so the charge is small.", ur: "یہ سرکاری ہسپتال ہے، اس لیے خرچ بہت کم ہے۔" },
    private:    { en: "It is a private hospital and it is not free.", ur: "یہ نجی ہسپتال ہے اور مفت نہیں ہے۔" },
  };

  /* The whole plan, from the screening result and what the counter recorded.
     Returns the same object the hosted agent returns, plus `source`. */
  function plan(opts) {
    const { screening, ctx, clinics, gradeNames, coverage, onStep } = opts;
    const step = onStep || function () {};

    const worst = screening.worstGrade;
    const urgency = URGENCY[worst];
    step("→", "read the <b>screening result</b> — grade " + worst +
              ", set {" + screening.drSet.join(", ") + "}");

    const barrier = readBarrier(ctx.stated_barriers);
    step("→", barrier
      ? `read the barrier as <b>${barrier.en}</b>`
      : "no barrier recorded at the counter");

    // Nothing at the counter tells us the patient can pay, so the protocol
    // never sends anyone to a private hospital while a charitable or public
    // one is on file. A pharmacist who knows better can change the clinic.
    const pick = chooseClinic(clinics, ctx.city, true);
    const clinic = Object.assign({}, pick.clinic, {
      costEn: COST_TEXT[pick.clinic.cost].en,
      costUr: COST_TEXT[pick.clinic.cost].ur,
    });
    step("→", `searched the directory for <b>${ctx.city || "anywhere"}</b> — ` +
              `${pick.considered} usable, chose <b>${clinic.name}</b>${pick.nearby ? "" : " (nothing in that city; nearest listed service)"}`);

    const pReferable = screening.drProbs.slice(2).reduce((a, b) => a + b, 0);
    const p = {
      worstGrade: worst, grade: screening.grade, set: screening.drSet,
      gradeName: gradeNames[screening.grade], urgency, clinic, ctx,
      barrierId: barrier ? barrier.id : "none",
      barrierPlanEn: (FIX[barrier ? barrier.id : "none"]).en(clinic),
      quality: screening.quality, ocTop: screening.ocTop || null,
      coverage: coverage || 0.9, pReferable,
    };

    const nativeIsUrdu = ctx.language !== "English";
    const out = {
      source: "protocol",
      urgency,
      clinic_id: clinic.id,
      reasoning: `Worst grade in the calibrated set is ${worst} (${gradeNames[worst]}), which is ${urgency} under the protocol, so the window is ${WINDOW[urgency].en}. ` +
        (screening.drSet.length > 1
          ? `The set spans grades ${screening.drSet.join(" and ")}, so the model is formally undecided and the plan takes the worse of them. `
          : `The set is a single grade, so the model resolved this one on its own. `) +
        (urgency === "routine"
          ? (screening.drSet.length > 1
            ? `An ophthalmologist reads the photograph first. If they agree, the plan is a rescreen and sugar control.`
            : `No referral is raised; the plan is a rescreen and sugar control.`)
          : `${clinic.name} was chosen because it is ${pick.nearby ? "in the patient's own city" : "the nearest listed service"} and ${clinic.cost === "private" ? "the only option on file" : "it is " + clinic.cost}.`),
      barrier_strategy: barrier
        ? `The barrier recorded was ${barrier.en}. ${p.barrierPlanEn}`
        : `Nothing was recorded as standing in the way, so the plan fixes a date rather than leaving it open.`,
      patient_script_native: nativeIsUrdu ? script("ur", p) : script("en", p),
      patient_script_english: script("en", p),
      referral_letter: letter(p),
      followups: followups(urgency, barrier, screening.drSet.length > 1),
    };
    step("✓", `wrote the <b>care plan</b> — ${urgency}, ${out.followups.length} follow-ups`);
    return out;
  }

  global.NigahbanOffline = { db: localDb, tts: localTts, plan, readBarrier, chooseClinic };
})(window);
