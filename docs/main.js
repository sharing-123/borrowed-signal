import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as build from './scenes.js';

const evidence = await fetch('evidence.json').then(r => r.json());
const { ease } = build, $ = s => document.querySelector(s), n = x => x.toLocaleString('en');
const { flow, primary, adjusted, before, share, mmp25, scores } = evidence, f2 = x => x.toFixed(2), f3 = x => x.toFixed(3).replace('-', '−'), pct = x => Math.round(100 * x) + '%';
const MI = 'mi_gse123342', SE = 'sepsis_gse65682', TR = 'trauma_gse36809';
const facts = (...rows) => `<div class="facts">${rows.map(([v, l, c]) => `<div><b class="${c}">${v}</b><span>${l}</span></div>`).join('')}</div>`;

const CHAPTERS = [
  { id: 'body', name: 'The heart', seconds: 7, html: `<h2>A heart attack leaves a trace in the <em>blood</em></h2><p>White cells answer an injured heart within hours, and the genes they switch on can be read from one tube. Hundreds of papers have offered those genes as a test for infarction.</p>` },
  { id: 'stream', name: 'The blood', seconds: 8, html: `<h2>So does almost <em>everything</em> else</h2><p>Neutrophils rise and lymphocytes fall in many acute illnesses. Their balance alone separated infarction from stable coronary disease with an AUC of ${f2(scores.neutrophil_minus_lymphocyte_mi)}.</p>` },
  { id: 'library', name: 'The claims', seconds: 9, html: `<h2>${flow.included} papers, ${flow.unique_genes} <em>promising</em> genes</h2><p>We searched ${flow.found} articles that mention public infarction datasets and kept every gene the eligible ones proposed as a marker. Each bead is one gene, larger when more papers chose it.</p>` },
  { id: 'matching', name: 'The control', seconds: 8, html: `<h2>Every gene gets a <em>random</em> partner</h2><p>Sepsis changes so much of the blood that any gene looks useful. We compared each published gene with unpublished genes of the same expression and variance, and counted only what was left.</p>` },
  { id: 'sealed', name: 'The seal', seconds: 9, html: `<h2>The rules were <em>sealed</em> first</h2><p>Protocol, gene list, directions of effect and code were hashed. Only then did we open three cohorts that had played no part in writing them.</p>` },
  { id: 'external', name: 'The test', seconds: 9, html: `<h2>The same genes did as well for <em>sepsis</em> and <em>trauma</em></h2><p>The height of a bead is its AUC. The gold ring marks the published genes and the pearl ring their random partners.</p><form><input list="genes" placeholder="Look up a gene, such as S100A12" aria-label="Look up a gene" autocomplete="off" spellcheck="false"><output></output></form>` },
  { id: 'margin', name: 'The margin', seconds: 8, html: `<h2>No advantage for infarction, <em>eleven</em> times over</h2><p>D is the lead over random genes in the other disease, minus the lead in infarction. A rod that reached the red gate would have left room for an advantage in infarction. None did.</p>` },
  { id: 'panels', name: 'The panels', seconds: 9, html: `<h2>Whole panels lean the <em>same</em> way</h2><p>A bead above the glass is a paper whose gene panel served the other disease better. Random panels did so in ${pct(share.sepsis.random_share_above_mi)} for sepsis, so that lean is no proof that published genes are special there.</p>` },
  { id: 'leukocytes', name: 'The source', seconds: 8, html: `<h2>Take away the white cells and the genes <em>sink</em></h2><p>After adjustment for three leukocyte scores the average gene fell almost to chance. Its lead over random partners shrank from ${f3(before[MI].excess)} to ${f3(adjusted[MI].excess)}.</p>` },
  { id: 'mmp25', name: 'The last gene', seconds: 9, html: `<h2>One gene looked <em>faithful</em></h2><p>Of 699 published genes only MMP25 seemed particular to infarction in the first cohorts. In new patients it recognised sepsis better, and trauma better still.</p>` },
];
const capture = location.search.includes('capture');

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, preserveDrawingBuffer: capture, powerPreference: 'high-performance' }); } catch { document.body.className = 'plain'; $('#panel').innerHTML = CHAPTERS.map(c => `<section>${c.html}</section>`).join(''); throw new Error('WebGL is unavailable, so the page shows its text only'); }
await Promise.all(['500 40px "Cormorant"', 'italic 500 40px "Cormorant"', '500 20px "Instrument Sans"'].map(f => document.fonts.load(f)));
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.02;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(31, 1, 0.1, 200);
scene.fog = new THREE.Fog(0x060b1e, 17, 60);
const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `varying vec3 p; float n(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ float h = p.y + 0.02, a = p.x; vec3 c = vec3(0.0022, 0.0038, 0.0120) + vec3(0.014, 0.036, 0.120) * exp(-h * h * 26.0) * (0.55 + 0.45 * exp(-a * a * 7.0)) + vec3(0.060, 0.034, 0.010) * exp(-h * h * 160.0) * exp(-a * a * 10.0);
      gl_FragColor = vec4(c + (n(gl_FragCoord.xy) - 0.5) * 0.004, 1.0); }` })); scene.add(sky);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.55;

const key = new THREE.SpotLight(0xffe6c0, 640, 40, 0.62, 0.8), rim = new THREE.SpotLight(0x5a86ff, 420, 40, 0.9, 1), fill = new THREE.PointLight(0xff8fa4, 22, 30), rig = new THREE.Group();
key.position.set(5.5, 9.5, 7.5); rim.position.set(-8, 4, -7); fill.position.set(-6, 2, 7);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 9; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.camera.near = 4; key.shadow.camera.far = 24;
rig.add(key, rim, fill, key.target, rim.target); scene.add(rig);

// A polished floor. The mirror is dimmed with distance, and a second sheet carries the soft shadows.
const mirror = new Reflector(new THREE.PlaneGeometry(400, 90), { textureWidth: 1280, textureHeight: 640, clipBias: 0.002, multisample: 4 });
mirror.material.fragmentShader = `uniform vec3 color; uniform sampler2D tDiffuse; varying vec4 vUv; varying vec3 at;
  void main(){ vec2 q = vUv.xy / vUv.w; vec3 c = vec3(0.0); float w = 0.0; for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) { float k = exp(-float(i * i) * 0.18); c += texture2D(tDiffuse, q + vec2(float(j) * 0.0012, float(i) * 0.0028)).rgb * k; w += k; }
  float far = length(vUv.w); gl_FragColor = vec4(c / w * 0.34 + vec3(0.0022, 0.0036, 0.0110), 1.0 - smoothstep(13.0, 40.0, far)); }`;
mirror.material.vertexShader = `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 at; void main(){ vUv = textureMatrix * vec4(position, 1.0); at = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
mirror.material.transparent = true; mirror.rotation.x = -Math.PI / 2; mirror.position.y = -3.01; scene.add(mirror);
// Reflector assumes a centred picture. Ours is shifted beside the text, and a mirror image has to shift the other way.
const reflect = mirror.onBeforeRender;
mirror.onBeforeRender = (r, s, c) => { c.projectionMatrix.elements[8] *= -1; reflect(r, s, c); c.projectionMatrix.elements[8] *= -1; };
const shade = new THREE.Mesh(new THREE.PlaneGeometry(400, 90), new THREE.ShadowMaterial({ opacity: 0.55 })); shade.rotation.x = -Math.PI / 2; shade.position.y = -3.0; shade.receiveShadow = true; scene.add(shade);
// Soft lamps far behind the instruments, out of focus.
const glow = (() => { const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), x = c.getContext('2d'), r = x.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#ffffffc0'); r.addColorStop(0.75, '#ffffff66'); r.addColorStop(1, '#ffffff00'); x.fillStyle = r; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const GAP = 21, random = i => { const x = Math.sin(i * 91.7) * 43758.5; return x - Math.floor(x); };
for (let i = 0; i < 190; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: [0xd79a45, 0x9a1838, 0x2f5bd0][i % 3], transparent: true, opacity: 0.07 + 0.13 * random(i + 9), depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); s.position.set(-22 + random(i) * (GAP * CHAPTERS.length + 30), -1.5 + random(i + 3) * 11, -15 - random(i + 5) * 9); s.scale.setScalar(0.5 + random(i + 7) * 1.7); scene.add(s); }

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(1, 1), 0.28, 0.6, 0.92)); composer.addPass(new OutputPass());
const small = () => innerWidth <= 820;
function size() { const r = Math.min(devicePixelRatio, 2); renderer.setPixelRatio(r); composer.setPixelRatio(r); renderer.setSize(innerWidth, innerHeight, false); composer.setSize(innerWidth, innerHeight); }
addEventListener('resize', size); size();

// All instruments stand in one hall, so the camera can walk from the first to the last without a cut.
const stands = CHAPTERS.map((c, i) => { const s = build[c.id]({ evidence }); s.group.position.set(i * GAP, 0, i % 2 ? -1.5 : 0); scene.add(s.group); return s; });
const box = $('#tags'), v = new THREE.Vector3(), eye = new THREE.Vector3(), goal = new THREE.Vector3(), pointer = { x: 0, y: 0 };
stands.forEach(s => { s.nodes = s.tags.map(t => { const d = document.createElement('div'); d.textContent = t.text; d.className = 't ' + (t.cls || ''); return box.appendChild(d); }); });
const pose = i => { const s = stands[i], p = s.group.position, far = small() ? 1.8 : Math.max(1, 1.95 / (innerWidth / innerHeight)); return { eye: v.set(p.x, (s.lift || 0) + 0.5, p.z + s.z * 1.16 * far * (small() ? s.small || 1 : 1)).clone(), goal: new THREE.Vector3(p.x, s.mid || 0, p.z), side: i % 2 ? -0.215 : 0.215 }; };

// `s` is the place along the hall. Whole numbers face an instrument, anything between is on the way.
function draw(s, us, label = 1, side) {
  const i = Math.min(stands.length - 1, Math.floor(s)), k = Math.min(stands.length - 1, i + 1), f = ease(s - i, 0, 1), a = pose(i), b = pose(k), w = innerWidth, h = innerHeight;
  eye.lerpVectors(a.eye, b.eye, f); eye.z += Math.sin(f * Math.PI) * 2.6; eye.y += Math.sin(f * Math.PI) * 0.9; goal.lerpVectors(a.goal, b.goal, f);
  const u = us[f > 0.5 ? k : i]; eye.x += Math.sin(u * 6.2832) * 0.35 + pointer.x * 0.9; eye.y += pointer.y * 0.45;
  const shift = small() ? 0 : side ?? THREE.MathUtils.lerp(a.side, b.side, f);
  camera.aspect = w / h; camera.position.copy(eye); camera.lookAt(goal); camera.setViewOffset(w, h, -shift * w, small() ? h * 0.2 : 0, w, h); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  rig.position.set(goal.x, 0, goal.z); sky.position.set(eye.x, 0, eye.z);
  stands.forEach((stand, j) => {
    stand.group.visible = stand.always ?? Math.abs(j - s) < 1.6; if (stand.group.visible) stand.update(us[j]);
    const near = label * (1 - ease(Math.abs(j - s), 0.04, 0.2)); stand.group.updateWorldMatrix(true, false);
    stand.tags.forEach((t, m) => { const o = near * t.show(us[j]); stand.nodes[m].style.opacity = o; if (o > 0) { v.copy(t.at).applyMatrix4(stand.group.matrixWorld).project(camera); const half = stand.nodes[m].offsetWidth / 2 + 14, x = Math.min(w - half, Math.max(half, (v.x + 1) / 2 * w)); stand.nodes[m].style.transform = `translate(${x.toFixed(1)}px, ${Math.min(h - 30, Math.max(small() && x - half < 125 ? 72 : small() ? 50 : 30, (1 - v.y) / 2 * h)).toFixed(1)}px) translate(-50%, -50%)`; } });
  });
  composer.render();
}
const panel = $('#panel');
let shown = '';
function write(html, cls, opacity = 1) { if (html !== shown) { panel.innerHTML = html; shown = html; } panel.className = cls; $('footer').hidden = !html.includes('trace in the'); panel.style.opacity = opacity; }
function travel(s, us) { const i = Math.round(s); draw(s, us); write(CHAPTERS[i].html, i % 2 ? 'right' : 'left', 1 - ease(Math.abs(s - i), 0.05, 0.3)); }
// Linger at each instrument, then walk on.
const pace = t => { const x = t * (CHAPTERS.length - 1), i = Math.floor(x); return i + ease(x - i, 0.32, 1); };

window.shot = {
  chapters: CHAPTERS.map(({ id, seconds }) => ({ id, seconds })),
  clip(id, u) { travel(CHAPTERS.findIndex(c => c.id === id), CHAPTERS.map(() => u)); },
  journey(t) { const x = t * (CHAPTERS.length - 1) * 1.045; travel(pace(Math.min(1, t * 1.045)), CHAPTERS.map((_, i) => Math.min(0.93, Math.max(0, 0.72 + (x - i) * 0.42)))); },
  banner(u) {
    document.body.className = 'banner'; camera.fov = 25; const at = { library: -8.0, body: 0, mmp25: 8.0 };
    stands.forEach((s, i) => { const x = at[CHAPTERS[i].id]; s.group.position.set(x ?? -900, 0, x ? -1.2 : 0); s.always = x !== undefined; });
    const k = CHAPTERS.map(c => c.id === 'body' ? u : 0.55 + 0.3 * Math.sin(u * Math.PI * 2) * 0.5); stands[0].mid = -0.75; stands[0].z = 15.5; draw(0, k, 0, 0);
    write('<h1>Borrowed <em>Signal</em></h1><p>Blood genes for infarction, tested on sepsis and trauma</p>', '');
  },
};
if (!capture) {
  $('#scroll').style.height = CHAPTERS.length * 170 + 'vh';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, want = { x: 0, y: 0 };
  if (!still) addEventListener('pointermove', e => { want.x = e.clientX / innerWidth * 2 - 1; want.y = 1 - e.clientY / innerHeight * 2; });
  let at = 0;
  const tick = now => {
    const to = pace(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight));
    at += (to - at) * (still ? 1 : 0.09); pointer.x += (want.x - pointer.x) * 0.05; pointer.y += (want.y - pointer.y) * 0.05;
    travel(still ? Math.round(at) : at, CHAPTERS.map(c => still ? 0.8 : now / 1000 / c.seconds % 1)); requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);

  // A rail with one stop per scene.
  const rail = $('#rail'), stops = CHAPTERS.map((c, i) => { const b = document.createElement('button'); b.innerHTML = `<i></i><span>${c.name}</span>`; b.onclick = () => scrollTo({ top: (i + 0.1) / (CHAPTERS.length - 1) * (document.documentElement.scrollHeight - innerHeight), behavior: still ? 'auto' : 'smooth' }); return rail.appendChild(b); });
  setInterval(() => stops.forEach((b, i) => b.classList.toggle('on', i === Math.round(at))), 150);

  // Point at a bead to read the gene, or type its name.
  const E = evidence.genes, stand = stands[CHAPTERS.findIndex(c => c.id === 'external')], tip = $('#tip'), ray = new THREE.Raycaster(), spot = new THREE.Vector2();
  $('#genes').innerHTML = E.map(e => `<option value="${e[0]}">`).join('');
  const describe = e => `<b>${e[0]}</b> <span class="ruby">infarction ${f2(e[2])}</span> <span class="sapphire">sepsis ${f2(e[3])}</span> <span class="gold">trauma ${f2(e[4])}</span> <small>${e[1] === 1 ? 'one paper' : e[1] + ' papers'}</small>`;
  panel.addEventListener('input', e => { const i = E.findIndex(g => g[0] === e.target.value.trim().toUpperCase()); stand.chosen = i; panel.querySelector('output').innerHTML = i < 0 ? '' : describe(E[i]); });
  panel.addEventListener('submit', e => e.preventDefault());
  let last = 0;
  addEventListener('pointermove', e => {
    if (CHAPTERS[Math.round(at)].id !== 'external' || e.timeStamp - last < 60 || panel.contains(e.target)) { if (CHAPTERS[Math.round(at)].id !== 'external') tip.hidden = true; return; }
    last = e.timeStamp; spot.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(spot, camera); stand.pick.boundingSphere = null;
    const hit = ray.intersectObject(stand.pick)[0]; tip.hidden = !hit;
    if (hit) { stand.chosen = hit.instanceId % E.length; tip.innerHTML = describe(E[stand.chosen]); tip.style.transform = `translate(${Math.min(e.clientX + 18, innerWidth - tip.offsetWidth - 12)}px, ${e.clientY + 18}px)`; }
  });
}
window.ready = true;
