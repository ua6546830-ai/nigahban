/* =====================================================================
   The product, drawn.

   Three canvases, each a pure function of its shot's local time, so the
   app on screen is doing the thing the narration says on the frame it is
   said — the UI performs, it is not a screenshot sitting on a slab.

     UI.phone   the Nigahban screen: capture, grade, refer, plan
     UI.retina  the eye alone, with the lesions the model is looking at
     UI.slip    the screening camp's paper slip. The dead end.
   ===================================================================== */
(() => {
const BG='#090C14', BONE='#F1F1EF', SOFT='#98A2BE', BLUE='#3F6DFF', LT='#7EA2FF',
      WARM='#E8A13C', RED='#FF5A4D', GRN='#6FE09A', MONO='"JetBrains Mono",monospace';
const c01=v=>v<0?0:v>1?1:v;
const eo=u=>1-Math.pow(1-c01(u),3);
const sg=(t,a,b,e)=>{const u=c01((t-a)/Math.max(1e-6,b-a));return e?e(u):u};
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);
  c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
const IMG={};
function img(src){ if(!IMG[src]){const i=new Image();i.src=src;IMG[src]=i;} return IMG[src]; }

/* The eye. A fundus photograph, masked to the disc, with the four lesion
   classes the grader keys on ringed in the order it finds them. */
function eye(c,cx,cy,R,t,o){
  const im=img('img/retina-disc.png');
  if(im.complete){ c.save(); c.beginPath(); c.arc(cx,cy,R,0,7); c.clip();
    c.drawImage(im,cx-R,cy-R,R*2,R*2); c.restore(); }
  else { c.fillStyle='#2a1208'; c.beginPath(); c.arc(cx,cy,R,0,7); c.fill(); }
  c.strokeStyle='rgba(126,162,255,.5)'; c.lineWidth=3;
  c.beginPath(); c.arc(cx,cy,R,0,7); c.stroke();
  // the scan ring
  const s=sg(t,o.grade,o.grade+.9);
  if(s>0&&s<1){
    c.save(); c.beginPath(); c.arc(cx,cy,R-2,0,7); c.clip();
    const y=cy-R+s*R*2;
    const g=c.createLinearGradient(0,y-R*.5,0,y+6);
    g.addColorStop(0,'rgba(126,162,255,0)'); g.addColorStop(1,'rgba(126,162,255,.34)');
    c.fillStyle=g; c.fillRect(cx-R,y-R*.5,R*2,R*.5+6);
    c.fillStyle=LT; c.fillRect(cx-R,y-2,R*2,3); c.restore();
  }
  // lesions, found one at a time
  (o.marks||[]).forEach((m,i)=>{
    const u=sg(t,(o.marks_at||o.grade+.3)+i*.16,(o.marks_at||o.grade+.3)+i*.16+.3,eo);
    if(u<=0)return;
    const x=cx+m[0]*R, y=cy+m[1]*R, r=(m[2]||.1)*R*(1+ (1-u)*1.6);
    c.globalAlpha=u; c.strokeStyle=m[3]||WARM; c.lineWidth=4;
    c.beginPath(); c.arc(x,y,r,0,7); c.stroke();
    c.globalAlpha=u*.9; c.fillStyle=m[3]||WARM; c.font=`500 19px ${MONO}`;
    c.textAlign='left'; c.fillText(m[4]||'', x+r+10, y+7); c.globalAlpha=1;
  });
}

/* The whole screen. */
function phone(cv,t,o){
  const c=cv.getContext('2d'), W=cv.width, H=cv.height;
  c.clearRect(0,0,W,H);
  c.save(); rr(c,0,0,W,H,46); c.clip();
  c.fillStyle=BG; c.fillRect(0,0,W,H);

  // status + brand
  c.font=`500 20px ${MONO}`; c.fillStyle=SOFT; c.textAlign='left'; c.fillText('9:41',32,48);
  c.textAlign='right'; c.fillStyle=WARM; c.fillText('AIRPLANE MODE',W-32,48); c.textAlign='left';
  c.fillStyle=BLUE; rr(c,32,78,46,46,14); c.fill();
  c.fillStyle='#fff'; c.font='800 24px P'; c.textAlign='center'; c.fillText('N',55,110); c.textAlign='left';
  c.fillStyle=BONE; c.font='600 25px I'; c.fillText('Nigahban',90,110);
  c.fillStyle=SOFT; c.font=`500 17px ${MONO}`; c.fillText('OFFLINE',90,132);

  // the frame the eye sits in
  const fx=32,fy=160,fw=W-64,fh=430;
  c.save(); rr(c,fx,fy,fw,fh,24); c.clip();
  c.fillStyle='#05070C'; c.fillRect(fx,fy,fw,fh);
  const k=sg(t,o.capture||0,(o.capture||0)+.42,eo);
  c.globalAlpha=k; eye(c,fx+fw/2,fy+fh/2,fh*.46,t,o); c.globalAlpha=1;
  c.restore();
  c.strokeStyle=LT; c.lineWidth=4;
  [[fx,fy,1,1],[fx+fw,fy,-1,1],[fx,fy+fh,1,-1],[fx+fw,fy+fh,-1,-1]].forEach(([x,y,sx,sy])=>{
    c.beginPath(); c.moveTo(x+sx*5,y+sy*41); c.lineTo(x+sx*5,y+sy*5); c.lineTo(x+sx*41,y+sy*5); c.stroke(); });

  let y=fy+fh+48;
  const gu=sg(t,o.grade,o.grade+.9), ru=sg(t,o.result,o.result+.36,eo);
  if(ru<1){
    c.globalAlpha=1-ru;
    c.fillStyle=SOFT; c.font=`500 20px ${MONO}`; c.fillText('GRADING ON DEVICE',32,y);
    c.fillStyle='rgba(126,162,255,.16)'; rr(c,32,y+18,W-64,13,7); c.fill();
    c.fillStyle=LT; rr(c,32,y+18,(W-64)*gu,13,7); c.fill();
    c.fillStyle=LT; c.font=`500 20px ${MONO}`; c.textAlign='right';
    c.fillText(Math.round(gu*100)+'%',W-32,y); c.textAlign='left'; c.globalAlpha=1;
  }
  if(ru>0){
    c.globalAlpha=ru; const by=y-20;
    c.fillStyle='rgba(255,90,77,.12)'; rr(c,32,by,W-64,132,22); c.fill();
    c.strokeStyle='rgba(255,90,77,.42)'; c.lineWidth=2; c.stroke();
    c.fillStyle=RED; c.font=`700 21px ${MONO}`; c.fillText('REFER',56,by+40);
    c.fillStyle=BONE; c.font='600 36px P'; c.fillText('Moderate NPDR',56,by+86);
    c.fillStyle=SOFT; c.font=`400 20px ${MONO}`; c.fillText('grade 2-3  ·  90% coverage',56,by+116);
    c.globalAlpha=1;
  }
  y+=146;
  (o.rows||[]).forEach((r,i)=>{
    const u=sg(t,r.at,r.at+.36,eo); if(u<=0)return;
    c.globalAlpha=u; const ry=y+i*86+(1-u)*16;
    c.fillStyle='rgba(126,162,255,.07)'; rr(c,32,ry,W-64,72,18); c.fill();
    c.fillStyle=BLUE; rr(c,48,ry+22,28,28,9); c.fill();
    c.fillStyle=BONE; c.font='600 25px I'; c.fillText(r.k,92,ry+37);
    c.fillStyle=SOFT; c.font=`400 19px ${MONO}`; c.fillText(r.v,92,ry+60);
    c.globalAlpha=1;
  });
  c.fillStyle=SOFT; c.font=`500 17px ${MONO}`; c.textAlign='center';
  c.fillText('17 MB  ·  0.5 s  ·  NO INTERNET',W/2,H-38); c.textAlign='left';
  c.restore();
}

/* The eye, big, on its own. */
function retina(cv,t,o){
  const c=cv.getContext('2d'); c.clearRect(0,0,cv.width,cv.height);
  eye(c,cv.width/2,cv.height/2,cv.width*.46,t,o);
}

/* The screening camp's paper slip: a photo is taken, a slip is written,
   and the trail stops there. */
function slip(cv,t,o){
  const c=cv.getContext('2d'), W=cv.width, H=cv.height;
  c.clearRect(0,0,W,H);
  // the photo
  const p=sg(t,.05,.35,eo);
  c.globalAlpha=p; c.save(); c.translate(W*.30,H*.46);
  c.rotate(-.07*p); rr(c,-150,-190,300,360,14); c.fillStyle='#fff'; c.fill();
  c.save(); rr(c,-132,-172,264,264,8); c.clip();
  eye(c,0,-40,132,t,{capture:0,grade:9,marks:[]}); c.restore();
  c.fillStyle='#4d5467'; c.font=`500 19px ${MONO}`; c.textAlign='center';
  c.fillText('FUNDUS  ·  OD',0,126); c.textAlign='left'; c.restore(); c.globalAlpha=1;
  // the slip
  const s=sg(t,.42,.78,eo);
  c.globalAlpha=s; c.save(); c.translate(W*.70,H*.52+(1-s)*40);
  c.rotate(.05); rr(c,-160,-120,320,240,10); c.fillStyle='#FFFDF4'; c.fill();
  c.strokeStyle='rgba(20,24,42,.14)'; c.lineWidth=2; c.stroke();
  c.fillStyle='#2346c9'; c.font=`600 20px ${MONO}`; c.textAlign='left';
  c.fillText('REFERRAL SLIP',-128,-72);
  c.strokeStyle='rgba(20,24,42,.2)'; c.lineWidth=2;
  for(let i=0;i<4;i++){ const u=sg(t,.5+i*.07,.5+i*.07+.2);
    c.beginPath(); c.moveTo(-128,-30+i*40); c.lineTo(-128+u*(180+(i%2)*60),-30+i*40); c.stroke(); }
  c.restore(); c.globalAlpha=1;
  // the dead end
  const d=sg(t,.86,1.1,eo);
  if(d>0){ c.globalAlpha=d; c.strokeStyle=RED; c.lineWidth=7; c.lineCap='round';
    const x=W*.70,y=H*.52,r=86;
    c.beginPath(); c.arc(x,y,r*d,0,7); c.stroke();
    c.beginPath(); c.moveTo(x-r*.6*d,y+r*.6*d); c.lineTo(x+r*.6*d,y-r*.6*d); c.stroke();
    c.globalAlpha=1; }
}

function preload(){
  return Promise.all(['img/retina-disc.png'].map(src=>new Promise(r=>{
    const i=img(src); if(i.complete) return r();
    i.onload=i.onerror=r;
  })));
}
window.UI={phone,retina,slip,preload};
})();
