// Builds nigahban-healthacon-2027.pptx. Every model figure comes from numbers.json and levers.json.
//   node docs/pitch/deck.js <pptx skill>/scripts/apply_theme.js
const P = require('pptxgenjs'), path = require('path'), fs = require('fs');
const { applyTheme } = require(process.argv[2]);
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'numbers.json')));
const LV = JSON.parse(fs.readFileSync(path.join(__dirname, 'levers.json')));
const IMG = n => path.join(__dirname, 'img', n + '.png');
const OUT = path.join(__dirname, 'nigahban-healthacon-2027.pptx');
const THEME = { name: 'Nigahban', headFontFace: 'Arial', bodyFontFace: 'Arial',
  colors: { dk1: '0B0D14', lt1: 'FFFFFF', dk2: '1B2133', lt2: 'F1F1EF', accent1: '2F5BF0', accent2: '8FADFF',
            accent3: 'E08A1E', accent4: 'C8281C', accent5: '4D5468', accent6: 'D5D6D3', hlink: '2F5BF0', folHlink: '4D5468' } };
const pres = new P(); pres.layout = 'LAYOUT_WIDE'; pres.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
pres.title = 'Nigahban, HealthaCon 2027'; pres.author = 'Dr Uzair Ahmad, Pharm.D'; pres.company = 'Nigahban';
const C = pres.SchemeColor, INK = C.text1, WHITE = C.background1, PAPER = C.background2, NIGHT = C.text2;
const BLUE = C.accent1, LITE = C.accent2, AMBER = C.accent3, RED = C.accent4, MUTE = C.accent5, LINE = C.accent6;
const m1 = v => (v / 1e6).toFixed(1), n0 = v => Math.round(v).toLocaleString('en-US');

const foot = (c, l) => [
  { text: { text: 'Nigahban · Dr Uzair Ahmad, Pharm.D', options: { x: 0.6, y: 7.02, w: 6, h: 0.25, fontSize: 10, color: c, margin: 0 } } }];
const layout = (title, bg, tc, fc) => pres.defineSlideMaster({ title, background: { color: bg }, objects: [
  ...foot(fc),
  { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.45, w: 12.1, h: 1.15, fontSize: 34, bold: true, color: tc, align: 'left', valign: 'top', margin: 0 }, text: 'Title' } },
  { placeholder: { options: { name: 'source', type: 'body', x: 0.6, y: 6.6, w: 12.1, h: 0.34, fontSize: 11, color: fc, align: 'left', valign: 'top', margin: 0 }, text: 'Source' } }],
  slideNumber: { x: 12.2, y: 7.02, w: 0.5, h: 0.25, fontSize: 10, color: fc, align: 'right', margin: 0 } });
layout('LIGHT', WHITE, INK, MUTE); layout('DARK', INK, WHITE, LITE);
pres.defineSlideMaster({ title: 'COVER', background: { color: INK }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 1.75, w: 7.2, h: 1.1, fontSize: 60, bold: true, color: WHITE, align: 'left', valign: 'top', margin: 0 }, text: 'Title' } },
  { placeholder: { options: { name: 'sub', type: 'body', x: 0.7, y: 3.05, w: 6.6, h: 1.5, fontSize: 24, color: LITE, align: 'left', valign: 'top', margin: 0 }, text: 'Subtitle' } },
  { placeholder: { options: { name: 'meta', type: 'body', x: 0.7, y: 5.7, w: 6.6, h: 0.9, fontSize: 14, color: WHITE, align: 'left', valign: 'top', margin: 0 }, text: 'Presenter' } }] });

let sec;
const slide = (master, title, source, notes) => {
  const s = pres.addSlide({ masterName: master, sectionTitle: sec });
  s.addText(title, { placeholder: 'title' });
  if (master !== 'COVER') s.addText(source || ' ', { placeholder: 'source' });
  s.addNotes(notes); s._n = 0; return s;
};
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, margin: 0, x, y, w, h, fontSize: 16, color: INK, valign: 'top', align: 'left', objectName: `Text ${++s._n}`, ...o });
const card = (s, x, y, w, h, fill = PAPER) => s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { type: 'none' }, objectName: `Card ${++s._n}` });
const dot = (s, t, x, y, d = 0.46, fill = BLUE, c = WHITE) => s.addText(t, { shape: pres.ShapeType.ellipse, x, y, w: d, h: d, fill: { color: fill }, fontSize: 14, bold: true, color: c, align: 'center', valign: 'middle', margin: 0, objectName: `Marker ${++s._n}` });
const pic = (s, n, x, y, w, h, alt) => s.addImage({ path: IMG(n), x, y, w, h, altText: alt, objectName: `Picture ${++s._n}` });
const axis = () => ({ catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
  catAxisLabelColor: MUTE, valAxisLabelColor: MUTE, valGridLine: { color: 'D5D6D3', size: 0.5 }, catGridLine: { style: 'none' },
  legendFontFace: '+mn-lt', legendFontSize: 12, legendColor: MUTE, dataLabelFontFace: '+mn-lt', dataLabelFontSize: 12 });
const cell = (t, o = {}) => ({ text: String(t), options: { fontSize: 14, color: INK, valign: 'middle', margin: [0.05, 0.1, 0.05, 0.1], border: [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt: 0.75, color: LINE }, { type: 'none' }], ...o } });
const hd = (t, o = {}) => cell(t, { bold: true, color: MUTE, fontSize: 12, ...o });

// ------------------------------------------------------------------ opening
sec = 'The problem'; pres.addSection({ title: sec });
{
  const s = pres.addSlide({ masterName: 'COVER', sectionTitle: sec }); s._n = 0;
  s.addText('Nigahban', { placeholder: 'title' });
  s.addText('Diabetic eye screening at the pharmacy counter, and the follow-up that gets patients to a doctor', { placeholder: 'sub' });
  s.addText([{ text: 'Dr Uzair Ahmad, Pharm.D', options: { bold: true, breakLine: true } }, { text: 'HealthaCon 2027 · PharmEvo and ICCBS, University of Karachi' }], { placeholder: 'meta' });
  pic(s, 'retina', 8.05, 1.25, 4.6, 4.6, 'Photograph of a human retina');
  s.addNotes('Assalam o alaikum. I am Dr Uzair Ahmad, a pharmacist from Karachi. Nigahban is an Urdu word for guardian. It checks the eyes of people with diabetes at a pharmacy counter, without internet. Then it does the part other tools leave out: it helps the patient actually reach a doctor. [20 seconds]');
}
{
  const s = slide('LIGHT', 'Pakistan cannot examine this many eyes', 'IDF Diabetes Atlas, 11th edition, 2025. Mumtaz et al., Pak J Med Sci 2018. About 15 ophthalmologists per million people. Worked out for 250 days a year.',
    'Thirty-four and a half million adults in Pakistan have diabetes, about one in three. Every one of them should have their eyes checked every year. We have roughly three and a half thousand ophthalmologists. Sharing the work equally, each would have to do thirty-nine diabetic eye exams a day, every working day, before seeing any other patient. More than a quarter of people with diabetes already have eye damage. Caught early, it can be treated. [40 seconds]');
  T(s, '34.5M', 0.6, 1.75, 5.6, 1.15, { fontSize: 72, bold: true, color: BLUE });
  T(s, 'adults with diabetes. Each needs an eye check every year.', 0.6, 2.95, 5.2, 0.8, { fontSize: 18 });
  T(s, '~3,500', 0.6, 4.1, 5.6, 1.15, { fontSize: 72, bold: true });
  T(s, 'ophthalmologists. That is 39 diabetic eye exams a day for each of them.', 0.6, 5.3, 5.2, 0.8, { fontSize: 18 });
  card(s, 6.7, 1.75, 6.0, 4.5);
  s.addChart(pres.ChartType.bar, [{ name: 'Per 100 people with diabetes', labels: ['Any eye damage', 'Sight at risk'], values: [28.8, 8.6] }], { x: 6.95, y: 1.95, w: 5.5, h: 4.1, barDir: 'col', barGapWidthPct: 70, chartColors: ['2F5BF0'], ...axis(), valAxisHidden: true, valGridLine: { style: 'none' }, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0"%"', dataLabelColor: INK, dataLabelFontSize: 20, dataLabelFontBold: true, showTitle: true, title: 'Share of Pakistanis with diabetes', titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, catAxisLabelFontSize: 14, valAxisMinVal: 0, valAxisMaxVal: 34, altText: 'Bar chart: 28.8% have any diabetic eye damage, 8.6% have sight at risk' });
}
{
  const s = slide('DARK', 'After AI screening, 85% of referred patients did not go', 'Chauhan et al., JMIR Formative Research 2025;9:e67047. Older adults in Indian Punjab, during COVID-19. No Pakistani figure was found.',
    'This is the slide I would like you to remember. In Indian Punjab, researchers ran AI eye screening and referred one hundred and fifty-nine people. The blue dots are everyone who went. Twenty-three. The AI worked, and eighty-five percent of the people it flagged still did not see a doctor within a month. They said cost, travel, and not knowing why it mattered. It was a small study of older adults during COVID, so I do not claim it is our number. I could not find a Pakistani number. Measuring it is our first study. [45 seconds]');
  for (let i = 0; i < 159; i++) { const c = i % 20, r = Math.floor(i / 20);
    s.addShape(pres.ShapeType.ellipse, { x: 0.6 + c * 0.365, y: 2.0 + r * 0.53, w: 0.27, h: 0.27, fill: { color: i < 23 ? LITE : NIGHT }, line: { color: i < 23 ? LITE : MUTE, width: 0.75 }, objectName: `Patient ${i + 1}` }); }
  T(s, '23 of 159', 8.6, 2.0, 4.1, 0.9, { fontSize: 44, bold: true, color: LITE });
  T(s, 'saw a doctor within a month', 8.6, 2.9, 4.1, 0.4, { fontSize: 18, color: WHITE });
  T(s, [{ text: 'Why the others did not', options: { bold: true, breakLine: true } }, { text: 'Cost', options: { breakLine: true } }, { text: 'Travel', options: { breakLine: true } }, { text: 'Not knowing why it mattered' }], 8.6, 3.95, 4.1, 1.9, { fontSize: 18, color: WHITE, paraSpaceAfter: 6 });
}

sec = 'The product'; pres.addSection({ title: sec });
{
  const s = slide('LIGHT', 'Pharmacies see these patients every month', 'Outlets: a contested estimate (Business Recorder). The other points are our reasoning from pharmacy practice, and the pilot tests them.',
    'Hospitals wait for patients to come. A pharmacy does not have to. People with diabetes collect medicine every month, and they already know the person behind the counter. The pharmacist can check their eyes during a visit they were making anyway. And if they miss their eye appointment, they will be standing at that same counter next month. No hospital has that. [35 seconds]');
  const rows = [['They come back', 'Diabetes medicine is collected every month. A missed appointment is noticed.'], ['They trust the person', 'They already ask the pharmacist for advice, in their own language.'], ['It is close', 'Pakistan has an estimated 40,000 to 80,000 pharmacies and medicine outlets.'], ['It costs little to add', 'The pharmacy uses its own phone, with a lens and one day of training.']];
  rows.forEach(([h, b], i) => { const x = 0.6 + (i % 2) * 6.2, y = 1.85 + Math.floor(i / 2) * 2.25; card(s, x, y, 5.9, 1.95); dot(s, String(i + 1), x + 0.3, y + 0.32); T(s, h, x + 1.0, y + 0.33, 4.6, 0.45, { fontSize: 20, bold: true }); T(s, b, x + 1.0, y + 0.85, 4.6, 0.9); });
}
{
  const s = slide('LIGHT', 'One visit, from photo to appointment', 'Screens from the working app. Runs in a phone browser without internet. The retina image is a public test image, not a patient.',
    'This is the working app. The pharmacist photographs the back of each eye. The model grades it on the phone in seconds, with no internet, and refuses a blurred photo. Then the case manager asks what would stop this patient going: money, distance, or someone to go with. It picks a clinic to match, a free one if money is the problem, writes the referral letter, and explains everything in spoken Urdu. Then it reminds the pharmacist to call until the patient has been seen. [50 seconds. If you demo live, do it here. The button called “A miss” is a good one to show: the best guess is wrong, and the app still refers the patient to a doctor.]');
  [['screen', 'Photograph', 'Both eyes, with a lens on the phone'], ['result', 'Grade', 'On the phone, or “retake” if blurred'], ['plan', 'Plan', 'Clinic, cost, letter and spoken Urdu'], ['registry', 'Chase', 'Dated calls until the patient is seen']].forEach(([k, h, b], i) => {
    const x = 0.6 + i * 3.1; card(s, x, 1.55, 2.8, 4.8); pic(s, k, x + 0.2, 1.75, 2.4, 3.43, `${h} screen in the app`);
    T(s, `${i + 1}. ${h}`, x + 0.2, 5.28, 2.4, 0.35, { fontSize: 18, bold: true }); T(s, b, x + 0.2, 5.65, 2.45, 0.6, { fontSize: 14, color: MUTE }); });
}
{
  const s = slide('LIGHT', 'When it is unsure, it says so and asks a doctor', 'Conformal prediction with a 90% target; it measured 89.3% on 7,026 held-out EyePACS eyes.',
    'Most AI gives one answer, even when it is guessing. Nigahban lists every grade it cannot rule out. A patient goes home only if a single grade is left in each eye, and it is zero or one. If two grades are possible, a doctor looks at the photographs. We set the target at ninety percent, meaning the true grade should be in the list nine times in ten. On seven thousand unseen eyes it was in the list eighty-nine point three percent of the time. [40 seconds]');
  [['eye0', 'One grade: 0', 'Home', 'Check again in a year', BLUE], ['eye1', 'Could be 0 or 1', 'Doctor reads the photo', 'Nobody has to travel yet', AMBER], ['eye3', 'Could be 2 or 3', 'See a doctor within 2 weeks', 'Planned for the worse grade', RED]].forEach(([e, g, h, b, c], i) => {
    const x = 0.6 + i * 4.13; card(s, x, 1.6, 3.84, 4.75); pic(s, e, x + 0.87, 1.85, 2.1, 2.1, 'Example retina photograph');
    T(s, g, x + 0.3, 4.15, 3.3, 0.4, { fontSize: 16, color: MUTE }); T(s, h, x + 0.3, 4.55, 3.3, 0.75, { fontSize: 20, bold: true, color: c === AMBER ? INK : c }); T(s, b, x + 0.3, 5.5, 3.3, 0.5); });
}

sec = 'The evidence'; pres.addSection({ title: sec });
{
  const p = D.patients.patients_both_eyes, k = v => Math.round(v * 1000);
  const s = slide('LIGHT', 'Eye doctors could cover 1.5 times as many patients', '719 EyePACS patients with both eyes in the test set, scaled to 1,000 and rounded. US patients: Pakistani results may differ. reports/patients.json',
    'What does this do for a specialist? Take a thousand patients with both eyes checked. Three hundred and twenty-seven go home and need no specialist. Three hundred and twelve need only a doctor to look at their photographs. Three hundred and sixty-two are asked to go in person. So each specialist can cover about one and a half times as many patients. The honest cost is eleven in a thousand who are sent home with disease that needed a referral, which is why everyone is told to come back every year. [45 seconds]');
  s.addChart(pres.ChartType.bar, [{ name: 'Go home', labels: ['Patients'], values: [k(p.home.share)] }, { name: 'Doctor reads the photos', labels: ['Patients'], values: [k(p.photo_read_by_doctor.share)] }, { name: 'See a doctor in person', labels: ['Patients'], values: [k(p.referred_in_person.share)] }],
    { x: 0.4, y: 1.7, w: 12.5, h: 2.3, barDir: 'bar', barGrouping: 'stacked', barGapWidthPct: 30, chartColors: [BLUE, MUTE, INK], layout: { x: 0.016, y: 0.25, w: 0.968, h: 0.7 }, ...axis(), catAxisHidden: true, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1001, valGridLine: { style: 'none' }, showLegend: true, legendPos: 't', legendFontSize: 14, showValue: true, dataLabelPosition: 'ctr', dataLabelColor: WHITE, dataLabelFontSize: 24, dataLabelFontBold: true, altText: 'Of 1,000 patients: 327 go home, 312 have photos read by a doctor, 362 are seen in person' });
  [['95.3%', 'of patients with referable disease were sent to a doctor', `${p.referable_sent.k} of ${p.referable_sent.n}`], ['97.6%', 'of patients with sight at risk were sent to a doctor', `${p.sight_threatening_sent.k} of ${p.sight_threatening_sent.n}, a small group`], ['11', 'in 1,000 went home with disease that needed a referral', `${p.home_missed.k} of ${p.home_missed.n}`]].forEach(([v, t, n], i) => {
    const x = 0.6 + i * 4.13; card(s, x, 4.25, 3.84, 2.1); T(s, v, x + 0.3, 4.4, 3.3, 0.7, { fontSize: 36, bold: true, color: i === 2 ? RED : BLUE }); T(s, t, x + 0.3, 5.1, 3.3, 0.6, { fontSize: 14 }); T(s, n, x + 0.3, 5.82, 3.3, 0.3, { fontSize: 12, color: MUTE }); });
}
{
  const s = slide('LIGHT', 'It finds disease well, but is not yet best in class', '7,026 held-out EyePACS eyes. Other studies tested different patients, so compare with care. Gulshan et al., JAMA 2016. reports/evaluation.json',
    'Zero point nine one one for disease that needs a referral, zero point nine six one for disease that threatens sight. A perfect test scores one. At ninety percent specificity it catches seventy-six percent. The published leaders catch between eighty-seven and ninety-six. So this is not the best detector in the world, and I will not pretend it is. One more thing a careful judge will ask: the public dataset splits by eye, so some test patients had their other eye in training. I checked the one thousand nine hundred and eighty-eight eyes whose patients were never in training. The referral score was the same, zero point nine one one. [55 seconds]');
  const xs = D.roc.ref.map((_, i) => +(i / 60 * 100).toFixed(1));
  s.addChart(pres.ChartType.scatter, [{ name: 'False alarms', values: xs }, { name: 'Sight at risk', values: D.roc.st.map(v => +(v * 100).toFixed(1)) }, { name: 'Needs a referral', values: D.roc.ref.map(v => +(v * 100).toFixed(1)) }, { name: 'Guessing', values: xs }],
    { x: 0.45, y: 1.55, w: 6.5, h: 4.9, lineSize: 2.5, lineDataSymbol: 'none', chartColors: [INK, BLUE, LINE], ...axis(), valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, catAxisMinVal: 0, catAxisMaxVal: 100, catAxisMajorUnit: 25, showLegend: true, legendPos: 'b', showCatAxisTitle: true, catAxisTitle: 'Healthy eyes flagged by mistake, %', catAxisTitleFontFace: '+mn-lt', catAxisTitleFontSize: 12, catAxisTitleColor: MUTE, showValAxisTitle: true, valAxisTitle: 'Diseased eyes caught, %', valAxisTitleFontFace: '+mn-lt', valAxisTitleFontSize: 12, valAxisTitleColor: MUTE, altText: 'ROC curves for sight-threatening and referable disease' });
  const r = (a, b, c, o = {}) => [cell(a, o), cell(b, { align: 'right', bold: true, ...o }), cell(c, { align: 'right', ...o })];
  s.addTable([[hd(''), hd('All test eyes', { align: 'right' }), hd('Patient never in training', { align: 'right' })], r('Eyes', '7,026', '1,988'), r('Needs a referral, AUC', '0.911', '0.911'), r('Sight at risk, AUC', '0.961', '0.942'), r('Caught at 90% specificity', '75.9%', '76.0%'), r('True grade in the list', '89.3%', '89.5%')], { x: 7.3, y: 1.7, w: 5.4, colW: [2.4, 1.35, 1.65], rowH: 0.46, objectName: 'Results table' });
  card(s, 7.3, 4.95, 5.4, 1.4); T(s, [{ text: 'Published leaders catch 87% to 96%.', options: { bold: true, breakLine: true } }, { text: 'Nigahban’s detector is behind them. It can be swapped for a better one without changing the follow-up.' }], 7.55, 5.1, 4.95, 1.15, { fontSize: 14 });
}
{
  const s = slide('LIGHT', 'Many tools detect. We found none that follows up', 'Referable or more-than-mild disease. Different studies and patients, so read across with care. Sources are on the last slide.',
    'I want to be straight about competitors. Remidio in India already runs offline on a phone, and it detects better than my model does today. EyeArt and IDx-DR are FDA cleared. So I am not selling a better detector. I looked for a product that plans the referral around the patient and then chases it, and I did not find one. If you know of one, please tell me, because I would like to learn from it. [40 seconds]');
  const Y = { align: 'center', bold: true, color: BLUE }, N = { align: 'center', color: MUTE };
  const row = (a, b, c, d, e, o = {}) => [cell(a, { bold: true, ...o }), cell(b, o), cell(c, { align: 'center', ...o }), cell(d, { ...(d === 'Yes' ? Y : N), ...o }), cell(e, { ...(e === 'Yes' ? Y : N), ...o })];
  s.addTable([[hd('Tool'), hd('Tested on'), hd('Caught / correctly cleared', { align: 'center' }), hd('Works offline', { align: 'center' }), hd('Plans and chases the referral', { align: 'center' })],
    row('Remidio Medios, India', 'Clinic patients, prospective', '93.0% / 92.5%', 'Yes', 'Not found'), row('EyeArt, USA', 'Multicentre trial, FDA cleared', '95.5% / 85.0%', 'No', 'Not found'), row('IDx-DR, USA', 'Pivotal trial, FDA cleared', '87% / 90%', 'Clinic device', 'Not found'), row('Bajwa et al., Hyderabad', 'Pakistani hospital patients', 'Research study', 'Not stated', 'Not found'),
    row('Nigahban', 'Held-out US images only', '75.9% / 90.0%', 'Yes', 'Yes', { fill: { color: PAPER } })], { x: 0.6, y: 1.75, w: 12.1, colW: [2.9, 3.2, 2.5, 1.5, 2.0], rowH: [0.5, 0.62, 0.62, 0.62, 0.62, 0.72], objectName: 'Competitor table' });
  T(s, 'The detector can be replaced. The follow-up, in Urdu and built for a Pakistani counter, is the product.', 0.6, 5.75, 12.1, 0.6, { fontSize: 18, bold: true });
}
{
  const s = slide('LIGHT', 'What is not proven yet, and how we will prove it', 'Research prototype. It sorts and refers. It does not diagnose, and nobody should be treated on its result alone.',
    'You will be thinking about the weaknesses, so here they are. It has never seen a Pakistani eye. The test photographs came from clinic cameras, and a phone lens is harder. It misses some disease, and a simpler cut-off caught more in our own test, so Phase 1 compares both. It is a prototype, not a registered device. And nobody has shown that our follow-up gets more patients to a doctor. That is what the pilot is for. [45 seconds]');
  const row = (a, b, c) => [cell(a, { bold: true, fontSize: 16 }), cell(b), cell(c)];
  s.addTable([[hd('Open question'), hd('Where we stand'), hd('How we close it')],
    row('Pakistani eyes', 'Trained on US and Chinese photos. Never tested on Pakistani patients.', 'Phase 1: about 5,000 local images with ICCBS'),
    row('Phone photos', 'All tests used clinic-camera images.', 'Phase 1: phone and clinic camera on the same eyes'),
    row('Missed disease', '11 in 1,000 patients went home needing a referral.', 'Phase 1: compare with a plain risk cut-off, which caught 93.5% of referable eyes against our 88.3%'),
    row('Does follow-up work?', 'Built and working. No patient has used it yet.', 'Phase 2: 50 counters, randomised against a paper slip'),
    row('Legal status', 'Not registered with DRAP.', 'Ethics approval first, then registration')], { x: 0.6, y: 1.65, w: 12.1, colW: [2.6, 4.5, 5.0], rowH: [0.42, 0.8, 0.8, 0.86, 0.8, 0.8], objectName: 'Open questions table' });
}

sec = 'The business'; pres.addSection({ title: sec });
{
  const u = D.screen, b = k => Math.abs(u[k][1]);
  const s = slide('LIGHT', 'Each PKR 250 screen leaves about PKR 103', 'Base case after registration, year 1 prices. Planning assumptions, not quotes. Financial model, “One screen” sheet.',
    'Here is one screen at two hundred and fifty rupees. A private eye exam is two to five thousand, a planning figure. The pharmacy keeps seventy-five, so it has a reason to offer it. A doctor reading photographs costs about thirty-one, spread over everyone. Follow-up calls take twenty-four. What is left, about one hundred and three rupees, pays for the team. A sponsor such as a patient-support programme can pay, or the patient can. [40 seconds]');
  const L = ['Pharmacy share', 'Doctor reads photos', 'Calls and SMS', 'Lens wear', 'Fees and tax', 'Left for Nigahban'], K = ['sh', 'rd', 'fu', 'we', 'ft', 'left'];
  let run = u.price[1]; const base = [], val = []; K.forEach(k => { if (k === 'left') { base.push(0); val.push(+b(k).toFixed(1)); } else { run -= b(k); base.push(+run.toFixed(1)); val.push(+b(k).toFixed(1)); } });
  s.addChart(pres.ChartType.bar, [{ name: 'Offset', labels: ['Price', ...L], values: [0, ...base] }, { name: 'PKR', labels: ['Price', ...L], values: [250, ...val] }], { x: 0.45, y: 1.6, w: 8.1, h: 4.85, barDir: 'col', barGrouping: 'stacked', barGapWidthPct: 35, chartColors: [WHITE, BLUE], ...axis(), valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMaxVal: 270, showValue: false, showTitle: true, title: 'PKR per screen', titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, altText: 'Waterfall from a PKR 250 price to about PKR 103 left' });
  card(s, 8.85, 1.7, 3.85, 4.65);
  s.addTable([[hd('PKR per screen'), hd('', {})], ...['Price', ...L].map((n, i) => [cell(n, { bold: i === 0 || i === 6 }), cell(i === 0 ? '250' : i === 6 ? Math.round(b('left')) : `−${Math.round(b(K[i - 1]))}`, { align: 'right', bold: i === 0 || i === 6, color: i === 6 ? BLUE : INK })])], { x: 9.05, y: 1.85, w: 3.45, colW: [2.45, 1.0], rowH: 0.4, objectName: 'Unit economics table' });
  T(s, `A counter costs about PKR ${n0(u.setup[1])} to set up, for the lens and training.`, 9.15, 5.4, 3.3, 0.8, { fontSize: 14, color: MUTE });
}
{
  const s = slide('LIGHT', 'At PKR 250, screens do not cover the team in 3 years', 'Financial model. Funding is not included. Cautious has late registration and no pilot sponsor. Strong has more patients a day and cheaper lenses.',
    `This is the honest picture. In the base case, at two hundred and fifty rupees and one and a half patients a day, we need about seventy-two million rupees over three years, and at the end of year three the screens do not yet pay for the team. They nearly do. In the strong case they do in the eighth quarter. I would rather show you this now than have you find it later. The next slide is what changes it. [40 seconds]`);
  const q = Array.from({ length: 12 }, (_, i) => `Q${i + 1}`);
  s.addChart(pres.ChartType.line, ['Strong', 'Base', 'Cautious'].map(n => ({ name: n, labels: q, values: D.cum[n].map(v => +(v / 1e6).toFixed(2)) })), { x: 0.45, y: 1.55, w: 6.9, h: 4.9, chartColors: [INK, BLUE, AMBER], lineSize: 2.75, lineDataSymbol: 'none', ...axis(), catAxisLabelPos: 'low', valAxisLabelFormatCode: '0', valAxisMinVal: -80, valAxisMaxVal: 0, valAxisMajorUnit: 20, showLegend: true, legendPos: 'b', showTitle: true, title: 'Running total of cash, PKR million', titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, altText: 'Cumulative cash in three scenarios over twelve quarters' });
  const S = D.summary, f = (k, g) => S[k].map(v => g(v)), R = (n, a, o = {}) => [cell(n, o), ...a.map((v, i) => cell(v, { align: 'right', bold: i === 1, ...o }))];
  s.addTable([[hd('PKR million unless stated'), hd('Cautious', { align: 'right' }), hd('Base', { align: 'right' }), hd('Strong', { align: 'right' })],
    R('Funding, three years', f('Funding needed over three years', m1)), R('Funding, Phase 1', f('Funding needed for Phase 1', m1)), R('Counters, month 36', f('Counters live at month 36', n0)), R('Patients, three years', f('Patients screened in three years', n0)), R('Revenue, year 3', f('Revenue in year 3', m1)), R('Result, last quarter', f('Operating result in the last quarter', v => m1(v).replace('-', '−'))), R('Screens cover the team', f('First quarter the operation covers its team', v => v === 'after Q12' ? 'After Q12' : v))],
    { x: 7.6, y: 1.65, w: 5.1, colW: [2.1, 1.0, 1.0, 1.0], rowH: 0.56, objectName: 'Scenario table' });
}
{
  const s = slide('LIGHT', 'Two decisions would halve the money needed', 'Base case with one or two inputs changed, everything else the same. Demand at PKR 400 is untested. docs/pitch/levers.json',
    'Two things change it. First, the price. At four hundred rupees, still a fraction of a private exam, two hundred counters cover the team instead of five hundred. Whether patients or sponsors will pay that is a question for the pilot. Second, the lenses. They are the largest single cost of growing. If a sponsor buys them, and we charge four hundred, the money needed falls from seventy-two million to thirty-four, and the screens pay for the team in the eleventh quarter. That is the conversation I would like to have with PharmEvo. [45 seconds]');
  const pick = [0, 1, 2, 3].map(i => LV[i]);
  s.addChart(pres.ChartType.bar, [{ name: 'Funding needed, PKR million', labels: ['Base case', 'Sponsor buys the lenses', 'Price of PKR 400', 'Both'].reverse(), values: pick.map(l => l[1] / 1e6).reverse() }], { x: 0.45, y: 1.6, w: 6.7, h: 4.8, barDir: 'bar', barGapWidthPct: 45, chartColors: ['2F5BF0'], ...axis(), catAxisLabelFontSize: 14, catAxisLabelColor: INK, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 82, valGridLine: { style: 'none' }, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0', dataLabelColor: INK, dataLabelFontSize: 18, dataLabelFontBold: true, showTitle: true, title: 'Funding needed over three years, PKR million', titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, altText: 'Funding falls from 71.7 to 33.6 million when a sponsor buys lenses and the price is PKR 400' });
  T(s, 'Counters needed to cover the team', 7.5, 1.7, 5.2, 0.35, { fontSize: 16, bold: true });
  const G = D.grid;
  s.addTable([[hd('Price, PKR'), ...['1', '1.5', '2', '3'].map(v => hd(v + ' a day', { align: 'right' }))], ...G.map(g => [cell(g[0], { bold: true }), ...g.slice(1).map(v => cell(typeof v === 'number' ? n0(v) : 'Never', { align: 'right', fill: { color: v <= 200 ? LITE : v <= 550 ? PAPER : WHITE } }))])], { x: 7.5, y: 2.15, w: 5.2, colW: [1.2, 1, 1, 1, 1], rowH: 0.48, objectName: 'Break-even grid' });
  T(s, 'Patients per counter a day runs across. Shaded blue is 200 counters or fewer. The Base plan reaches 542 counters by month 36.', 7.5, 5.25, 5.2, 0.9, { fontSize: 14, color: MUTE });
}
{
  const s = slide('LIGHT', 'Three phases, and each one must earn the next', 'Funding from the Base case, with 10% contingency. Gates are proposed, to be set with the clinical lead. DRAP timing is not ours to control.',
    'The plan has gates. In the first six months we find out whether the model works on Pakistani eyes and through a phone lens, and we count how many referred Pakistanis attend. If it fails, we retrain or use a better detector before touching a pharmacy. In months six to twelve we run fifty counters in Karachi, half with our follow-up and half with a paper slip. Only if follow-up gets more patients seen do we register and grow. [45 seconds]');
  const R = D.rounds; const ph = [['Validate', 'Months 0 to 6', ['5,000 Pakistani images with ICCBS', 'Phone against clinic camera', 'First Pakistani attendance figure'], 'Go on if it catches at least 85% of referable disease on local eyes', R[0][1]], ['Pilot', 'Months 6 to 12', ['50 pharmacy counters in Karachi', 'Randomised against a paper slip', 'Main result: patients seen by a doctor'], 'Go on if more patients are seen than with the slip', R[1][1]], ['Register and scale', 'Months 12 to 36', ['DRAP registration, then patient-paid screens', 'Base plan: 542 counters by month 36', 'Talks with provincial health departments'], 'Keep growing if counters pay their way', R[2][1]]];
  ph.forEach(([h, t, li, gate, f], i) => { const x = 0.6 + i * 4.13; card(s, x, 1.6, 3.84, 4.8);
    dot(s, String(i + 1), x + 0.3, 1.85); T(s, h, x + 0.92, 1.83, 2.8, 0.36, { fontSize: 20, bold: true }); T(s, t, x + 0.92, 2.2, 2.8, 0.3, { fontSize: 14, color: MUTE });
    T(s, li.map((v, j) => ({ text: v, options: { bullet: { indent: 14 }, breakLine: j < li.length - 1 } })), x + 0.3, 2.75, 3.3, 1.5, { fontSize: 14, paraSpaceAfter: 5 });
    T(s, [{ text: 'Gate  ', options: { bold: true, color: BLUE } }, { text: gate }], x + 0.3, 4.4, 3.3, 0.8, { fontSize: 14 });
    T(s, `PKR ${m1(f)}M`, x + 0.3, 5.45, 3.3, 0.6, { fontSize: 28, bold: true, color: BLUE }); });
}

sec = 'Team and ask'; pres.addSection({ title: sec });
{
  const s = slide('LIGHT', 'Built by a pharmacist. Two co-founders wanted', 'uzair-portfolio-murex.vercel.app · github.com/ua6546830-ai/nigahban',
    'I am a pharmacist who builds software. I trained in two Karachi hospitals, worked in the provincial drug testing laboratory, and was a marketing intern in PharmEvo\'s cardio division. I designed, trained, tested and built everything you have seen, alone. I cannot do the next part alone. I am looking for an ophthalmologist to own clinical safety, and a hardware engineer to own the lens. If that is you, please find me today. [35 seconds]');
  card(s, 0.6, 1.6, 6.0, 4.75);
  T(s, 'Dr Uzair Ahmad, Pharm.D', 0.95, 1.85, 5.3, 0.45, { fontSize: 22, bold: true }); T(s, 'Founder', 0.95, 2.3, 5.3, 0.3, { fontSize: 14, color: MUTE });
  const li = ['Pharm.D, FUUAST Karachi, 2026', 'Hospital training: Patel and Naimat Begum, 2023 to 2025', 'Provincial Drug Testing Laboratory, 2025', 'PharmEvo Cardio Division, marketing intern, 2026', 'President, FUUAST Pharmacy Society: 60+ volunteers, 127+ students trained free', '11 products built, 7 in health'];
  T(s, li.map((v, j) => ({ text: v, options: { bullet: { indent: 16 }, breakLine: j < li.length - 1 } })), 0.95, 2.8, 5.35, 3.4, { fontSize: 16, paraSpaceAfter: 7 });
  [['Ophthalmologist', 'Clinical lead. Owns grading, safety rules and the trial.'], ['Hardware engineer', 'Owns the lens, the phone mount and image quality.']].forEach(([h, b], i) => { const y = 1.6 + i * 2.45; card(s, 6.9, y, 5.8, 2.3); dot(s, '+', 7.2, y + 0.35, 0.7); T(s, h, 8.15, y + 0.35, 4.3, 0.45, { fontSize: 20, bold: true }); T(s, 'Co-founder, wanted', 8.15, y + 0.78, 4.3, 0.3, { fontSize: 14, color: BLUE }); T(s, b, 8.15, y + 1.22, 4.3, 0.85); });
}
{
  const f = D.rounds[0][1];
  const s = slide('DARK', 'Help us run the first Pakistani test', 'Planning figures from the Base case. No partner or sponsor has agreed to any of this yet.',
    `I am asking for three things. From ICCBS: retinal images, ethics review and a place in the incubator. From PharmEvo: introductions to fifty counters, and a serious talk about paying for lenses through a patient-support programme. And eight point three million rupees for the first six months. If ICCBS provides the images and I and my co-founders wait for our pay, it can be done for about two million. A first prize would cover a quarter of that. The software is built. Now I would like to find out, with you, whether it saves sight in Karachi. Thank you. [50 seconds]`);
  [['ICCBS', 'Retinal images, graders, ethics review and incubation'], ['PharmEvo', '50 pharmacy counters, and lenses through a patient-support programme'], ['Funding', `PKR ${m1(f)} million for Phase 1. About PKR ${m1(D.small[4][1])} million if ICCBS supplies images and founders defer pay`]].forEach(([h, b], i) => { const y = 1.65 + i * 1.6; card(s, 0.6, y, 7.3, 1.4, NIGHT); dot(s, String(i + 1), 0.95, y + 0.45, 0.5, LITE, INK); T(s, h, 1.75, y + 0.2, 5.9, 0.4, { fontSize: 20, bold: true, color: WHITE }); T(s, b, 1.75, y + 0.62, 5.9, 0.65, { fontSize: 15, color: WHITE }); });
  pic(s, 'retina', 8.55, 1.75, 4.1, 4.1, 'Photograph of a human retina');
}

sec = 'Backup'; pres.addSection({ title: sec });
{
  const s = slide('LIGHT', 'Backup: where the Phase 1 money goes', 'Base case. Financial model, “Funding” sheet. All inputs are planning assumptions until quotes are in.',
    'Use this if someone asks what the money buys. The smallest version on the right assumes three things that have not been agreed: kits move to Phase 2, founders take no pay for six months, and ICCBS supplies images, graders and a camera.');
  const a = D.phase1.slice(0, 6);
  s.addChart(pres.ChartType.bar, [{ name: 'PKR million', labels: ['Image study and attendance', 'Kits for 50 counters', 'Founder and co-founders', 'Research coordinator', 'Running costs', 'Contingency, rounding'].reverse(), values: a.map(v => v[1] / 1e6).reverse() }], { x: 0.45, y: 1.6, w: 6.9, h: 4.8, barDir: 'bar', barGapWidthPct: 45, chartColors: ['2F5BF0'], ...axis(), catAxisLabelFontSize: 14, catAxisLabelColor: INK, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 2.6, valGridLine: { style: 'none' }, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.00', dataLabelColor: INK, dataLabelFontSize: 14, showTitle: true, title: `PKR million, total ${m1(D.rounds[0][1])}`, titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, altText: 'Phase 1 budget by item' });
  T(s, 'The smallest useful Phase 1', 7.7, 1.7, 5.0, 0.4, { fontSize: 18, bold: true });
  const lab = ['Spending before contingency', 'Buy pilot kits in Phase 2', 'Founders take no pay yet', 'ICCBS gives images and camera', 'Needed, with 10% contingency'];
  s.addTable([[hd(''), hd('PKR million', { align: 'right' })], ...lab.map((n, i) => [cell(n, { bold: i === 4 }), cell((D.small[i][1] / 1e6).toFixed(2).replace('-', '−'), { align: 'right', bold: i === 4, color: i === 4 ? BLUE : INK })])], { x: 7.7, y: 2.2, w: 5.0, colW: [3.6, 1.4], rowH: 0.52, objectName: 'Smallest Phase 1' });
}
{
  const p = D.pilot;
  const s = slide('LIGHT', 'Backup: is a 50-counter pilot big enough?', 'Planning calculation, 5% significance and 80% power. A biostatistician must confirm it with Phase 1 data.',
    'Counters are randomised, not patients, because a pharmacist cannot forget the follow-up for every second patient. Patients at one counter are alike, so we need more of them. We need about nineteen hundred referred patients and expect about thirty-three hundred. If counters see half as many patients as planned, we still have enough, but only just.');
  s.addChart(pres.ChartType.bar, [{ name: 'Patients sent to a doctor', labels: ['Needed', 'Expected'], values: [p.tot, Math.round(p.ref)] }], { x: 0.45, y: 1.6, w: 5.8, h: 4.8, barDir: 'col', barGapWidthPct: 70, chartColors: ['2F5BF0'], ...axis(), catAxisLabelFontSize: 14, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 3900, valGridLine: { style: 'none' }, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '#,##0', dataLabelColor: INK, dataLabelFontSize: 20, dataLabelFontBold: true, showTitle: true, title: 'Patients sent to a doctor in the pilot', titleFontFace: '+mn-lt', titleFontSize: 14, titleColor: MUTE, altText: 'Needed 1,911 against expected 3,332' });
  const r = (a, b) => [cell(a, { fontSize: 16 }), cell(b, { align: 'right', bold: true, fontSize: 16 })];
  s.addTable([r('Randomised', '50 counters, half to each arm'), r('Compared with', 'A paper referral slip'), r('Main result', 'Seen by a doctor'), r('Attendance with a slip', '14.5%, until we measure it'), r('Gain worth detecting', '14.5% to 22%'), r('Likeness within a counter', 'ICC of 0.02, assumed'), r('If counters see half as many', `${Math.round(p.low * 100)}% of what is needed`)], { x: 6.6, y: 1.7, w: 6.1, colW: [2.8, 3.3], rowH: 0.62, objectName: 'Pilot design' });
}
{
  const s = slide('LIGHT', 'Backup: what could go wrong', '',
    'Use this for questions about risk. The biggest are the first two: whether it works on Pakistani eyes, and whether enough patients a day are screened. Both are answered before the large money is needed.');
  const row = (a, b, c) => [cell(a, { bold: true }), cell(b), cell(c)];
  s.addTable([[hd('Risk'), hd('What it would do'), hd('What we do about it')], row('Weak on Pakistani eyes or phone photos', 'Stops everything', 'Tested first, before any pharmacy. Retrain, or use another detector'), row('Too few patients a day', 'Three-year funding rises and break-even moves out', 'Choose busy counters. Base needs 450 patients a year each. The average outlet has about 420 diagnosed'), row('Follow-up does not raise attendance', 'Removes our main advantage', 'Found out by the randomised pilot, for about PKR 6.4 million'), row('Registration takes longer', 'No patient-paid screens or new counters', 'Growth waits. The model has no expansion before registration'), row('A bigger company copies it', 'Pressure on price', 'Partner early. Our edge is the counters and the attendance data'), row('Patient data or a missed case', 'Harm to patients, loss of trust', 'Photos stay on the phone. Yearly recall. Insurance after registration')], { x: 0.6, y: 1.55, w: 12.1, colW: [3.3, 3.6, 5.2], rowH: [0.42, 0.72, 0.72, 0.72, 0.72, 0.72, 0.72], objectName: 'Risk table' });
}
{
  const s = slide('LIGHT', 'Backup: sources', 'Our own results can be rerun from the public code at github.com/ua6546830-ai/nigahban',
    'Leave this slide in the version you send. If a judge asks where a number came from, it is here.');
  const src = [['IDF Diabetes Atlas, 11th edition, 2025', '31.4% of adults, 34.5 million, 70.2 million by 2050'], ['Mumtaz et al., Pak J Med Sci 2018', 'Retinopathy 28.8%, sight-threatening 8.6%'], ['Chauhan et al., JMIR Form Res 2025;9:e67047', '23 of 159 referred patients attended'], ['Gulshan et al., JAMA 2016;316(22):2402–2410', '90.3% sensitivity, 98.1% specificity'], ['Sosale et al., BMJ Open Diabetes Res Care 2020', 'Medios offline AI: 93.0% and 92.5%'], ['EyeArt and IDx-DR pivotal trials', '95.5% and 85.0%; 87% and 90%'], ['Bajwa et al., Diagnostics 2023;13(3):393', 'Pakistani study at SIOVS, Hyderabad'], ['WageIndicator and Indeed, Pakistan', 'Pay benchmarks used in the model'], ['State Bank of Pakistan, 18 December 2026', 'PKR 276 per US$'], ['DRAP fee notice, 1 August 2025', 'Device registration about PKR 26,100, to be confirmed']];
  s.addTable(src.map(([a, b]) => [cell(a, { bold: true }), cell(b)]), { x: 0.6, y: 1.5, w: 12.1, colW: [5.6, 6.5], rowH: 0.48, objectName: 'Sources table' });
}
(async () => { await pres.writeFile({ fileName: OUT }); await applyTheme(OUT, THEME); console.log(OUT); })();
