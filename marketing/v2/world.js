/* =====================================================================
   Nigahban — the 3D stage
   Dr Uzair Ahmad, Pharm.D

   One Three.js world, driven by world.set(t). Same rule as everything else
   here: pure function of t, no clock, no rAF, no tweening library holding
   hidden state. Seek to 19.4 s twice and you get identical pixels.

   The spine of it is ONE instanced mesh of 2,600 cubes that never gets
   destroyed. It morphs between formations — an iris, a crowd, a corridor,
   a collapse — so the same objects physically carry the eye across almost
   every cut in the film. That is the carrier the motion doctrine asks for:
   the audience is following things, not watching scenes get replaced.
   ===================================================================== */
import * as THREE from './lib/three.module.js';

export const C = {
  blue:      0x3F6DFF,
  blueLight: 0x7EA2FF,
  blueDeep:  0x1B2E6B,
  ink:       0x070910,
  warm:      0xE89B3C,
  red:       0xE0413B,
  green:     0x16A34A,
  bone:      0xF1F1EF,
};

const N = 2600;
const rnd = (() => { let s = 1337; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();

/* ---- formations: every one returns N positions and a per-instance tint ---- */
function iris() {
  // A disc facing camera: a dark pupil, radial striations out to the limbus.
  // The first version was a sphere, which from the front is just a dark ball —
  // an eye is read from its ring, not its volume.
  const p = [], spokes = 104;
  for (let i = 0; i < N; i++) {
    const u = (i + .5) / N;
    const r = .54 + Math.sqrt(u) * 1.44;          // area-even, so the ring is not centre-heavy
    const a = (Math.floor(rnd() * spokes) / spokes) * Math.PI * 2 + (rnd() - .5) * .038;
    const j = (rnd() - .5) * .075;
    p.push(new THREE.Vector3(
      Math.cos(a) * (r + j),
      Math.sin(a) * (r + j) * .96,
      (rnd() - .5) * .2 - (r - .54) * .42));       // dished, so the light rakes across it
  }
  return p;
}

function crowd() {
  // a field on the ground plane: this is a population, seen from above
  const p = [], cols = 65, rows = 40;
  for (let i = 0; i < N; i++) {
    const c = i % cols, r = Math.floor(i / cols) % rows;
    p.push(new THREE.Vector3(
      (c - cols / 2) * .19 + (rnd() - .5) * .04,
      (rnd() - .5) * .05,
      (r - rows / 2) * .19 + (rnd() - .5) * .04));
  }
  return p;
}

function corridor() {
  // two walls running away from camera — scarcity, seen as distance
  const p = [];
  for (let i = 0; i < N; i++) {
    const side = i % 2 ? 1 : -1;
    const k = Math.floor(i / 2);
    const z = -(k % 65) * .62 + 6;
    const col = Math.floor(k / 65) % 20;
    p.push(new THREE.Vector3(
      side * (2.6 + (col % 5) * .34),
      -1.4 + Math.floor(col / 5) * .62 + (rnd() - .5) * .05,
      z + (rnd() - .5) * .06));
  }
  return p;
}

function shell() {
  // a wide thin ring far out: present but not the subject
  const p = [];
  for (let i = 0; i < N; i++) {
    const a = (i / N) * Math.PI * 2 * 7;
    const r = 13 + rnd() * 7;
    p.push(new THREE.Vector3(Math.cos(a) * r, (rnd() - .5) * 9, Math.sin(a) * r - 4));
  }
  return p;
}

function spiral() {
  // the close: everything gathers into a slow vortex behind the wordmark
  const p = [];
  for (let i = 0; i < N; i++) {
    const u = i / N;
    const a = u * Math.PI * 2 * 9;
    const r = .7 + u * 7.4;
    p.push(new THREE.Vector3(Math.cos(a) * r, (u - .5) * 5.2, Math.sin(a) * r - 3));
  }
  return p;
}

const FORMS = { iris: iris(), crowd: crowd(), corridor: corridor(), shell: shell(), spiral: spiral() };

/* ---- easing, shared with the DOM layer ---- */
const eOut = t => 1 - Math.pow(1 - t, 3);
const eIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const clamp01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
const seg = (t, a, b, e) => { const u = clamp01((t - a) / Math.max(1e-6, b - a)); return e ? e(u) : u; };

export function makeWorld(canvas, spec) {
  const W = spec.w || 1080, H = spec.h || 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.96;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(C.ink);
  scene.fog = new THREE.FogExp2(C.ink, 0.028);

  const cam = new THREE.PerspectiveCamera(42, W / H, 0.1, 160);

  scene.add(new THREE.AmbientLight(0x2E3A58, 1.15));
  const key = new THREE.DirectionalLight(C.blueLight, 2.2);
  key.position.set(4, 7, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(C.blue, 1.6);
  rim.position.set(-6, 2, -5); scene.add(rim);
  const face = new THREE.DirectionalLight(C.bone, 0.55);
  face.position.set(.6, 1.1, 6); scene.add(face);
  const warm = new THREE.PointLight(C.warm, 0, 14, 2);
  warm.position.set(1.6, 1.5, 2.2); scene.add(warm);

  /* ---- the carrier: 2,600 cubes that never die ---- */
  const geo = new THREE.BoxGeometry(.105, .105, .105);
  // no vertexColors here: the geometry carries no colour attribute, and asking
  // for one leaves vColor undefined, which is why the field came out grey
  const mat = new THREE.MeshStandardMaterial({ roughness: .30, metalness: .10 });
  const mesh = new THREE.InstancedMesh(geo, mat, N);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
  scene.add(mesh);

  const dummy = new THREE.Object3D();
  const cLive = new THREE.Color(C.blue);
  const cDead = new THREE.Color(0x1E2742);
  const cHot = new THREE.Color(C.blueLight);
  const tmp = new THREE.Color();
  // a fixed per-instance stagger, so a morph ripples instead of snapping
  const lag = new Float32Array(N);
  for (let i = 0; i < N; i++) lag[i] = ((i * 2654435761) % 1000) / 1000;

  /* ---- the phone: a slab with a live canvas screen ---- */
  const screenCv = document.createElement('canvas');
  screenCv.width = 540; screenCv.height = 1080;
  const screenTex = new THREE.CanvasTexture(screenCv);
  screenTex.colorSpace = THREE.SRGBColorSpace;
  const phone = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.BoxGeometry(1.30, 2.62, .085),
    new THREE.MeshStandardMaterial({ color: 0x0E1320, roughness: .5, metalness: .6 }));
  const screen = new THREE.Mesh(
    new THREE.PlaneGeometry(1.20, 2.50),
    new THREE.MeshBasicMaterial({ map: screenTex }));
  screen.position.z = .046;
  phone.add(body, screen);
  phone.visible = false;
  scene.add(phone);

  /* ---- the counter: one plane, lit warm, so scene 5 has a floor ---- */
  const counter = new THREE.Mesh(
    new THREE.BoxGeometry(14, .34, 5),
    new THREE.MeshStandardMaterial({ color: 0x121825, roughness: .72, metalness: .1 }));
  counter.position.set(0, -1.9, 0);
  counter.visible = false;
  scene.add(counter);

  /* ---- the card: a second canvas slab, for the referral plan ---- */
  const cardCv = document.createElement('canvas');
  cardCv.width = 900; cardCv.height = 620;
  const cardTex = new THREE.CanvasTexture(cardCv);
  cardTex.colorSpace = THREE.SRGBColorSpace;
  const card = new THREE.Mesh(
    new THREE.PlaneGeometry(2.7, 1.86),
    new THREE.MeshBasicMaterial({ map: cardTex, transparent: true }));
  card.visible = false;
  scene.add(card);

  /* ---- the retina plate, for the scan ---- */
  const retinaTex = new THREE.TextureLoader().load(spec.retina || 'img/retina.webp');
  retinaTex.colorSpace = THREE.SRGBColorSpace;
  const retina = new THREE.Mesh(
    new THREE.PlaneGeometry(2.4, 2.4),
    new THREE.MeshBasicMaterial({ map: retinaTex, transparent: true }));
  retina.visible = false;
  scene.add(retina);
  const scanBar = new THREE.Mesh(
    new THREE.PlaneGeometry(2.6, .055),
    new THREE.MeshBasicMaterial({ color: C.blueLight, transparent: true, opacity: .95 }));
  scanBar.visible = false;
  scene.add(scanBar);

  /* ---- keyframe readers ------------------------------------------- */
  function kfVec(list, t) {
    if (t <= list[0].t) return list[0];
    for (let i = 1; i < list.length; i++) {
      if (t <= list[i].t) {
        const a = list[i - 1], b = list[i];
        const u = (b.ease || eIO)(clamp01((t - a.t) / (b.t - a.t)));
        return {
          p: [0, 1, 2].map(k => a.p[k] + (b.p[k] - a.p[k]) * u),
          l: [0, 1, 2].map(k => a.l[k] + (b.l[k] - a.l[k]) * u),
          fov: (a.fov ?? 42) + ((b.fov ?? 42) - (a.fov ?? 42)) * u,
        };
      }
    }
    return list[list.length - 1];
  }

  function formAt(t) {
    const F = spec.forms;
    if (t <= F[0].t) return { a: F[0].f, b: F[0].f, u: 1 };
    for (let i = 1; i < F.length; i++) {
      if (t <= F[i].t) {
        const a = F[i - 1], b = F[i];
        return { a: a.f, b: b.f, u: clamp01((t - a.t) / (b.t - a.t)), span: b.t - a.t };
      }
    }
    const L = F[F.length - 1];
    return { a: L.f, b: L.f, u: 1 };
  }

  /* ---- the frame --------------------------------------------------- */
  function set(t, hooks) {
    const k = kfVec(spec.cam, t);
    cam.position.set(k.p[0], k.p[1], k.p[2]);
    cam.lookAt(k.l[0], k.l[1], k.l[2]);
    if (cam.fov !== k.fov) { cam.fov = k.fov; cam.updateProjectionMatrix(); }

    const f = formAt(t);
    const A = FORMS[f.a], B = FORMS[f.b];
    // how many instances are lit, and how hot — the film's one data channel
    const lit = spec.lit ? spec.lit(t) : 1;
    const hot = spec.hot ? spec.hot(t) : 0;
    const scale = spec.cubeScale ? spec.cubeScale(t) : 1;

    for (let i = 0; i < N; i++) {
      // stagger: each cube starts its morph at its own fixed offset
      const u = clamp01((f.u - lag[i] * .34) / .66);
      const e = eIO(u);
      const a = A[i], b = B[i];
      dummy.position.set(
        a.x + (b.x - a.x) * e,
        a.y + (b.y - a.y) * e,
        a.z + (b.z - a.z) * e);
      const spin = (lag[i] - .5) * 2.2;
      dummy.rotation.set(t * .18 * spin, t * .22 * spin, 0);
      const s = scale * (0.74 + lag[i] * .62);
      dummy.scale.setScalar(s);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);

      const alive = lag[i] < lit;
      tmp.copy(alive ? cLive : cDead);
      if (alive && hot > 0 && lag[i] < hot) tmp.copy(cHot);
      mesh.setColorAt(i, tmp);
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor.needsUpdate = true;

    if (hooks) hooks({ t, scene, cam, phone, counter, card, retina, scanBar,
                       screenCv, screenTex, cardCv, cardTex, warm, seg, eOut, eIO, C });

    renderer.render(scene, cam);
  }

  /* A single still, outside the timeline: used by the carousel, which wants
     one formation held rather than a morph between two. Same mesh, same
     colours, so a board and a frame of the film are the same world. */
  function paint(form, lit, hot, spin) {
    const F = FORMS[form] || FORMS.iris;
    for (let i = 0; i < N; i++) {
      const a = F[i];
      dummy.position.set(a.x, a.y, a.z);
      const k = (lag[i] - .5) * 2.2;
      dummy.rotation.set(spin * .18 * k, spin * .22 * k, 0);
      dummy.scale.setScalar(0.74 + lag[i] * .62);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      const alive = lag[i] < lit;
      tmp.copy(alive ? cLive : cDead);
      if (alive && hot > 0 && lag[i] < hot) tmp.copy(cHot);
      mesh.setColorAt(i, tmp);
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor.needsUpdate = true;
    renderer.render(scene, cam);
  }

  return { set, paint, renderer, scene, cam, phone, counter, card, retina, scanBar,
           screenCv, screenTex, cardCv, cardTex, warm, THREE };
}

export { seg, eOut, eIO, clamp01 };
