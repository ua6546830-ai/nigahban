/* =====================================================================
   The product, drawn into the 3D world.

   Two canvases live as textures in world.js: the phone screen (540x1080)
   and the referral card (900x620). Both are drawn as pure functions of t,
   so the app on screen is doing the thing the narration says at the moment
   it says it — the "sequenced UI life" route out of the motion doctrine,
   instead of a static screenshot sitting on a slab.
   ===================================================================== */
const BG = '#0A0E18', LINE = 'rgba(126,162,255,.20)', BONE = '#F1F1EF',
      SOFT = '#9AA6C4', BLUE = '#3F6DFF', BLUELT = '#7EA2FF',
      WARM = '#E89B3C', RED = '#E0413B', GREEN = '#6FE09A';

const clamp01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
const eOut = u => 1 - Math.pow(1 - u, 3);
const seg = (t, a, b, e) => { const u = clamp01((t - a) / Math.max(1e-6, b - a)); return e ? e(u) : u; };

function rr(c, x, y, w, h, r) {
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}

/* ---------------------------------------------------------------------
   The phone screen. Three states, crossfaded by the narration:
     capture  -> the retina in frame, reticle live
     grading  -> the bar filling, offline badge lit
     result   -> the grade, the interval it is sure of, the plan button
   --------------------------------------------------------------------- */
export function drawScreen(cv, t, S) {
  const c = cv.getContext('2d');
  const W = cv.width, H = cv.height;
  c.fillStyle = BG; c.fillRect(0, 0, W, H);

  // status bar
  c.font = '600 19px Inter'; c.fillStyle = SOFT; c.textAlign = 'left';
  c.fillText('9:41', 30, 44);
  c.textAlign = 'right';
  c.fillStyle = WARM; c.fillText('AIRPLANE MODE', W - 30, 44);
  c.textAlign = 'left';

  // brand row
  c.fillStyle = BLUE; rr(c, 30, 74, 44, 44, 13); c.fill();
  c.fillStyle = '#fff'; c.font = '800 23px Poppins';
  c.textAlign = 'center'; c.fillText('N', 52, 105); c.textAlign = 'left';
  c.fillStyle = BONE; c.font = '600 23px Inter';
  c.fillText('N I G A H B A N', 88, 104);

  // ---- the frame the eye sits in
  const fx = 30, fy = 146, fw = W - 60, fh = 420;
  c.save();
  rr(c, fx, fy, fw, fh, 22); c.clip();
  c.fillStyle = '#05070C'; c.fillRect(fx, fy, fw, fh);
  if (S.retina && S.retina.complete) {
    const k = seg(t, S.capture, S.capture + 0.5, eOut);
    c.globalAlpha = k;
    const d = fh * 1.04, cx = fx + fw / 2, cy = fy + fh / 2;
    c.drawImage(S.retina, cx - d / 2, cy - d / 2, d, d);
    c.globalAlpha = 1;
  }
  // the scan sweep, once, while it grades
  const sv = seg(t, S.grade, S.grade + 0.85);
  if (sv > 0 && sv < 1) {
    const y = fy + sv * fh;
    const g = c.createLinearGradient(0, y - 90, 0, y + 10);
    g.addColorStop(0, 'rgba(126,162,255,0)');
    g.addColorStop(1, 'rgba(126,162,255,.34)');
    c.fillStyle = g; c.fillRect(fx, y - 90, fw, 100);
    c.fillStyle = BLUELT; c.fillRect(fx, y - 3, fw, 3);
  }
  c.restore();
  // reticle corners
  c.strokeStyle = BLUELT; c.lineWidth = 4;
  const L = 34;
  [[fx, fy, 1, 1], [fx + fw, fy, -1, 1], [fx, fy + fh, 1, -1], [fx + fw, fy + fh, -1, -1]]
    .forEach(([x, y, sx, sy]) => {
      c.beginPath(); c.moveTo(x + sx * 4, y + sy * (4 + L));
      c.lineTo(x + sx * 4, y + sy * 4); c.lineTo(x + sx * (4 + L), y + sy * 4); c.stroke();
    });

  let y = fy + fh + 44;

  // ---- grading bar -> result
  const gu = seg(t, S.grade, S.grade + 0.9);
  const ru = seg(t, S.result, S.result + 0.42, eOut);

  if (ru < 1) {
    c.globalAlpha = 1 - ru;
    c.fillStyle = SOFT; c.font = '500 21px Inter';
    c.fillText('GRADING ON DEVICE', 30, y);
    c.fillStyle = 'rgba(126,162,255,.18)'; rr(c, 30, y + 18, W - 60, 12, 6); c.fill();
    c.fillStyle = BLUELT; rr(c, 30, y + 18, (W - 60) * gu, 12, 6); c.fill();
    c.globalAlpha = 1;
  }
  if (ru > 0) {
    c.globalAlpha = ru;
    const by = y - 18;
    c.fillStyle = 'rgba(224,65,59,.12)'; rr(c, 30, by, W - 60, 128, 20); c.fill();
    c.strokeStyle = 'rgba(224,65,59,.4)'; c.lineWidth = 2; c.stroke();
    c.fillStyle = RED; c.font = '800 20px Poppins';
    c.fillText('REFER', 54, by + 38);
    c.fillStyle = BONE; c.font = '600 34px Poppins';
    c.fillText('Moderate NPDR', 54, by + 82);
    c.fillStyle = SOFT; c.font = '400 20px Inter';
    c.fillText('grade 2 – 3  ·  90% coverage', 54, by + 112);
    c.globalAlpha = 1;
  }

  y += 142;

  // ---- the three things it does next, one per narration beat
  const rows = S.rows || [];
  rows.forEach((r, i) => {
    const u = seg(t, r.at, r.at + 0.40, eOut);
    if (u <= 0) return;
    c.globalAlpha = u;
    const ry = y + i * 92 + (1 - u) * 22;
    c.fillStyle = 'rgba(16,22,38,.9)'; rr(c, 30, ry, W - 60, 76, 18); c.fill();
    c.strokeStyle = LINE; c.lineWidth = 1.5; c.stroke();
    c.fillStyle = BLUE; rr(c, 48, ry + 20, 36, 36, 11); c.fill();
    c.fillStyle = '#fff'; c.font = '700 19px Poppins'; c.textAlign = 'center';
    c.fillText(r.g, 66, ry + 45); c.textAlign = 'left';
    c.fillStyle = BONE; c.font = '600 22px Inter'; c.fillText(r.k, 100, ry + 34);
    c.fillStyle = SOFT; c.font = '400 19px Inter'; c.fillText(r.v, 100, ry + 60);
    c.globalAlpha = 1;
  });

  // ---- footer: the two numbers that make it possible at all
  const fu = seg(t, S.foot ?? 1e9, (S.foot ?? 1e9) + 0.4, eOut);
  if (fu > 0) {
    c.globalAlpha = fu;
    c.fillStyle = SOFT; c.font = '500 19px Inter';
    c.fillText('OFFLINE  ·  17 MB  ·  0.5 s', 30, H - 36);
    c.globalAlpha = 1;
  }
}

/* ---------------------------------------------------------------------
   The referral card: the part of the product nobody builds. It is drawn
   row by row on the words that name each row.
   --------------------------------------------------------------------- */
export function drawCard(cv, t, S) {
  const c = cv.getContext('2d');
  const W = cv.width, H = cv.height;
  c.clearRect(0, 0, W, H);
  const paper = !!S.paper;
  const ink = paper ? '#14161C' : BONE, dim = paper ? '#6B7280' : SOFT;
  c.fillStyle = paper ? 'rgba(238,236,230,.97)' : 'rgba(10,14,24,.96)';
  rr(c, 6, 6, W - 12, H - 12, paper ? 10 : 30); c.fill();
  c.strokeStyle = paper ? 'rgba(20,22,28,.18)' : 'rgba(126,162,255,.3)';
  c.lineWidth = 3; c.stroke();

  c.fillStyle = paper ? '#9A5B14' : WARM; c.font = '600 22px Inter';
  c.fillText(S.eyebrow || 'Y O U R   N E X T   S T E P', 48, 74);
  c.fillStyle = ink; c.font = '700 44px Poppins';
  c.fillText(S.title || 'Referral plan', 48, 132);

  const rows = S.rows || [];
  rows.forEach((r, i) => {
    const u = seg(t, r.at, r.at + 0.38, eOut);
    if (u <= 0) return;
    const y = 190 + i * 112;
    c.globalAlpha = u;
    c.strokeStyle = paper ? 'rgba(20,22,28,.14)' : 'rgba(126,162,255,.16)'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(48, y); c.lineTo(W - 48, y); c.stroke();
    c.fillStyle = dim; c.font = '500 21px Inter';
    c.fillText(r.k, 48 + (1 - u) * 18, y + 40);
    c.fillStyle = r.v === '\u2014' ? (paper ? '#B91C1C' : RED) : ink;
    c.font = '600 33px Inter'; c.textAlign = 'right';
    c.fillText(r.v, W - 48, y + 42);
    if (r.n) {
      c.fillStyle = paper ? '#6B7280' : GREEN; c.font = '500 20px Inter';
      c.fillText(r.n, W - 48, y + 74);
    }
    c.textAlign = 'left';
    c.globalAlpha = 1;
  });
}

export { seg as uiSeg };
