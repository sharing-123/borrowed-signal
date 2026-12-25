// Each scene is a pure function of u in [0, 1), so every loop can be recorded frame by frame.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const TAU = Math.PI * 2, FLOOR = -3;
const V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const clamp = x => Math.min(1, Math.max(0, x));
export const ease = (u, a, b) => { const x = clamp((u - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = THREE.MathUtils.lerp, hash = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const during = (a, b, w = 0.04) => u => ease(u, a, a + w) * (1 - ease(u, b - w, b));
const wrap = u => ease(u, 0, 0.14) * (1 - ease(u, 0.94, 1));
const PEARL = new THREE.Color(0xe9e2d4), GOLD = new THREE.Color(0xe0a23c), RUBY = new THREE.Color(0xc4082e), SAPPHIRE = new THREE.Color(0x1f52d8);

const phys = o => new THREE.MeshPhysicalMaterial(o);
const gold = o => phys({ color: 0xd29a45, metalness: 1, roughness: 0.2, clearcoat: 0.7, clearcoatRoughness: 0.15, ...o });
const pearl = o => phys({ color: 0xeee6da, roughness: 0.24, clearcoat: 1, clearcoatRoughness: 0.05, iridescence: 0.7, iridescenceIOR: 1.5, iridescenceThicknessRange: [180, 420], ...o });
const ruby = o => phys({ color: 0xb00828, roughness: 0.14, clearcoat: 1, emissive: 0x7d0420, emissiveIntensity: 0.55, ...o });
const sapphire = o => phys({ color: 0x123fae, roughness: 0.14, clearcoat: 1, emissive: 0x0a2f9a, emissiveIntensity: 0.55, ...o });
const bead = o => phys({ roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.06, iridescence: 0.35, ...o });
// Real refraction. Whatever stands behind the glass is bent by it, and dispersion splits the light.
const glass = o => phys({ color: 0xffffff, transmission: 1, roughness: 0.03, ior: 1.46, thickness: 0.5, dispersion: 5, attenuationColor: 0xcfdcff, attenuationDistance: 8, ...o });

function mesh(geometry, material, at, shadow = true) {
  const m = new THREE.Mesh(geometry, material);
  if (at) m.position.copy(at);
  m.castShadow = shadow; m.receiveShadow = shadow;
  return m;
}
const ring = (r, w, m = gold()) => mesh(new THREE.TorusGeometry(r, w, 18, 240), m);
const flat = (r, w, y, m) => { const x = ring(r, w, m); x.rotation.x = Math.PI / 2; x.position.y = y; return x; };
const rod = (r, h, m, at) => mesh(new THREE.CylinderGeometry(r, r, h, 40), m, at);
const ball = (r, m, at) => mesh(new THREE.SphereGeometry(r, 64, 48), m, at);
function many(count, geometry, material) {
  const it = new THREE.InstancedMesh(geometry, material, count), o = new THREE.Object3D();
  it.frustumCulled = false; it.castShadow = true;
  for (let i = 0; i < count; i++) it.setColorAt(i, PEARL);
  it.put = (i, p, s, c, r) => { o.position.copy(p); typeof s === 'number' ? o.scale.setScalar(Math.max(s, 1e-4)) : o.scale.copy(s); r ? o.rotation.set(r.x, r.y, r.z) : o.rotation.set(0, 0, 0); o.updateMatrix(); it.setMatrixAt(i, o.matrix); if (c) it.setColorAt(i, c); };
  it.done = () => { it.instanceMatrix.needsUpdate = true; it.instanceColor.needsUpdate = true; };
  return it;
}
function plinth(g, r = 1.5, y = FLOOR) {
  const p = [[0, 0], [r, 0], [r, 0.07], [r * 0.965, 0.1], [r * 0.965, 0.2], [r * 0.9, 0.24], [r * 0.88, 0.3], [0, 0.3]].map(([a, b]) => new THREE.Vector2(a, b));
  g.add(mesh(new THREE.LatheGeometry(p, 120), phys({ color: 0x0b1433, metalness: 0.5, roughness: 0.2, clearcoat: 0.6, envMapIntensity: 0.4 }), V(0, y)), flat(r * 0.965, 0.022, y + 0.2), flat(r * 0.88, 0.014, y + 0.3), flat(r, 0.02, y + 0.05));
}
// A graduated circle, the frame that every scene of this hall shares.
function dial(r, count = 120, long = 10) {
  const g = new THREE.Group(), t = many(count, new THREE.BoxGeometry(0.012, 1, 0.02), gold());
  for (let i = 0; i < count; i++) { const a = i / count * TAU, h = i % long ? 0.09 : 0.24; t.put(i, V(Math.cos(a) * (r + 0.07 + h / 2), Math.sin(a) * (r + 0.07 + h / 2)), V(1, h, 1), new THREE.Color(1, 1, 1), { x: 0, y: 0, z: a - Math.PI / 2 }); }
  g.add(ring(r, 0.018), t); return g;
}

// ------------------------------------------------ the whole body, with the trace that a cardiologist reads first
const holo = (colour, base, rim, flow) => new THREE.ShaderMaterial({
  vertexShader: 'varying vec3 n; varying vec3 e; varying vec3 w; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); n = normalize(normalMatrix * normal); e = -mv.xyz; w = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform vec3 colour; uniform float base; uniform float rim; uniform float flow; uniform float u; varying vec3 n; varying vec3 e; varying vec3 w; void main(){ float f = pow(1.0 - abs(dot(normalize(n), normalize(e))), 2.3); float band = pow(sin((abs(w.y - 1.35) * 1.3 - u * 5.0) * 6.28318) * 0.5 + 0.5, 9.0); gl_FragColor = vec4(colour * (base + rim * f + flow * band), 1.0); }',
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { colour: { value: new THREE.Color(colour) }, base: { value: base }, rim: { value: rim }, flow: { value: flow }, u: { value: 0 } },
});
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [skin, vessels] = await Promise.all(['skin', 'vessels'].map(n => loader.loadAsync(`models/${n}.glb`).then(m => (m.scene.updateMatrixWorld(true), m.scene))));
// One heartbeat with a raised ST segment. The curve is drawn by hand and carries no patient's data.
const beat = x => { const b = (c, w, h) => h * Math.exp(-(((x - c) / w) ** 2)); return b(0.2, 0.03, 0.14) - b(0.345, 0.009, 0.2) + b(0.37, 0.012, 1.25) - b(0.396, 0.009, 0.16) + 0.42 * ease(x, 0.39, 0.42) * (1 - ease(x, 0.5, 0.72)) + b(0.56, 0.05, 0.2); };
export function body() {
  const g = new THREE.Group(), look = [holo(0x8fb0ff, 0.018, 0.62, 0), holo(0xff1f4a, 0.3, 0.8, 1.5)], box = new THREE.Box3().setFromObject(skin), size = box.getSize(V(0, 0)), k = 5.85 / size.y, inner = new THREE.Group();
  [skin, vessels].forEach((m, i) => { m.traverse(o => { if (o.isMesh) o.material = look[i]; }); inner.add(m); });
  inner.scale.setScalar(k); box.getCenter(inner.position).multiplyScalar(-k); inner.position.y += 0.28; g.add(inner); plinth(g, 1.35);
  const back = dial(2.75); back.position.set(0, 0.55, -1.1); g.add(back); const halo = ring(2.5, 0.01); halo.position.copy(back.position); g.add(halo);
  const heart = ball(0.13, ruby({ emissive: 0xff1236, emissiveIntensity: 3.2 }), V(0.09, 1.5, 0.12)); g.add(heart);
  // Beads sit at equal distances along the curve, so the steep strokes stay unbroken.
  const N = 620, fine = Array.from({ length: 6001 }, (_, i) => { const t = i / 6000; return [mix(-2.7, 2.7, t), -0.25 + beat(t * 2 % 1) * 0.95, t]; }), way = [0]; for (let i = 1; i <= 6000; i++) way.push(way[i - 1] + Math.hypot(fine[i][0] - fine[i - 1][0], fine[i][1] - fine[i - 1][1]));
  const path = Array.from({ length: N }, (_, i) => { const w = i / (N - 1) * way[6000]; let a = 0, b = 6000; while (b - a > 1) { const m = (a + b) >> 1; way[m] < w ? a = m : b = m; } return fine[b]; });
  const trace = many(N, new THREE.SphereGeometry(0.02, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff })), p = V(0, 0), dim = new THREE.Color(0x7c1026), hot = new THREE.Color(0xffd9a0), c = new THREE.Color(); trace.castShadow = false; g.add(trace);
  const tags = [{ text: 'raised ST segment', cls: 'gold', at: V(2.0, 1.0, 0.6), show: during(0.2, 0.92) }, { text: 'drawn, not measured', cls: 'small', at: V(-2.1, -0.75, 0.6), show: () => 0.7 }];
  return { group: g, tags, z: 12.2, small: 1.05, update(u) {
    look.forEach(m => { m.uniforms.u.value = u; });
    const head = (u * 2) % 1;
    for (let i = 0; i < N; i++) { const [x, y, t] = path[i], age = (head - t + 1) % 1, on = Math.pow(1 - age, 3); trace.put(i, p.set(x, y, 0.62), 0.75 + on * 0.9, c.copy(dim).lerp(hot, on)); }
    trace.done(); const beatNow = Math.pow(0.5 + 0.5 * Math.cos(u * TAU * 5), 6); heart.scale.setScalar(1 + beatNow * 0.55);
    back.rotation.z = u * TAU / 12; g.rotation.y = Math.sin(u * TAU) * 0.2;
  } };
}

// ------------------------------------------------ blood, cut open
export function stream() {
  const g = new THREE.Group(), R = 1.75, L = 8.4;
  const wall = o => new THREE.CylinderGeometry(R + o, R + o, L, 96, 1, true, Math.PI * 0.62, Math.PI * 1.02);
  const lumen = mesh(wall(0.16), phys({ color: 0x5b0a1e, roughness: 0.35, clearcoat: 1, side: THREE.DoubleSide, emissive: 0x26020b })); lumen.rotation.z = Math.PI / 2; g.add(lumen);
  for (const x of [-3.6, -1.2, 1.2, 3.6]) { const r = ring(R + 0.24, 0.04); r.rotation.y = Math.PI / 2; r.position.x = x; g.add(r); }
  const disc = [[0, 0.035], [0.05, 0.036], [0.11, 0.062], [0.16, 0.062], [0.195, 0.02], [0.195, -0.02], [0.16, -0.062], [0.11, -0.062], [0.05, -0.036], [0, -0.035]].map(([a, b]) => new THREE.Vector2(a, b));
  const reds = many(300, new THREE.LatheGeometry(disc, 32), phys({ color: 0xffffff, roughness: 0.28, clearcoat: 0.9, emissive: 0x3a0310 })); g.add(reds);
  const WHITE = 15, coat = many(WHITE, new THREE.SphereGeometry(0.37, 40, 30), phys({ color: 0xffffff, transparent: true, opacity: 0.2, roughness: 0.12, clearcoat: 1, iridescence: 1, depthWrite: false })), lobes = many(WHITE * 3, new THREE.SphereGeometry(0.135, 28, 20), phys({ color: 0xffffff, roughness: 0.22, clearcoat: 1, emissive: 0x1a0f40, emissiveIntensity: 0.8 }));
  g.add(lobes, coat); const p = V(0, 0), q = V(0, 0), rot = { x: 0, y: 0, z: 0 }, blood = new THREE.Color(0xc01230), dark = new THREE.Color(0x8a0a20), col = new THREE.Color();
  const lane = (i, k, r) => { const a = hash(i, k) * TAU, d = Math.sqrt(hash(i, k + 1)) * r; return [Math.cos(a) * d, Math.sin(a) * d]; }, x = (i, k, u, n) => ((hash(i, k) + u * n) % 1 - 0.5) * L;
  const home = (i, u) => { const a = i * 2.4, d = 0.5 + 0.55 * hash(i, 4); return q.set(((i / WHITE + u) % 1 - 0.5) * L, Math.cos(a) * d, Math.sin(a) * d + 0.25); };
  const edge = a => ease(Math.abs(a), L / 2, L / 2 - 0.7);
  const tags = [{ text: 'neutrophil', cls: 'big gold', at: V(0, 0), show: during(0.06, 0.94) }, { text: 'lymphocyte', cls: 'big sapphire', at: V(0, 0), show: during(0.06, 0.94) }];
  return { group: g, tags, z: 13.4, small: 0.9, mid: 0, update(u) {
    for (let i = 0; i < 300; i++) { const [y, z] = lane(i, 7, R - 0.2), a = x(i, 3, u, 1 + (i % 2)); rot.x = hash(i, 11) * 6 + u * TAU * (i % 3 ? 1 : -1); rot.y = hash(i, 12) * 6; rot.z = hash(i, 13) * 6 + u * TAU; reds.put(i, p.set(a, y, z), 0.95 * edge(a), col.copy(dark).lerp(blood, hash(i, 14)), rot); }
    for (let i = 0; i < WHITE; i++) {
      const lymph = i % 5 === 2; home(i, u); q.y += Math.sin(u * TAU + i) * 0.1; const s = edge(q.x), size = lymph ? 0.72 : 1; coat.put(i, q, s * size);
      for (let k = 0; k < 3; k++) { const a = k / 3 * TAU + u * TAU + i; p.set(q.x + Math.cos(a) * (lymph ? 0.02 : 0.165), q.y + Math.sin(a) * (lymph ? 0.02 : 0.165), q.z + (k - 1) * (lymph ? 0 : 0.05)); lobes.put(i * 3 + k, p, s * (lymph ? 1.45 : 1), lymph ? SAPPHIRE : GOLD); }
    }
    [reds, coat, lobes].forEach(m => m.done());
    const near = l => { let best = 0, d = 9; for (let i = 0; i < WHITE; i++) if ((i % 5 === 2) === l) { home(i, u); const e = Math.abs(q.x - (l ? 1.9 : -1.6)) - (q.z > 0 ? 0.4 : 0); if (e < d) { d = e; best = i; } } return best; };
    [[0, near(false)], [1, near(true)]].forEach(([t, i]) => { home(i, u); tags[t].at.set(q.x, t ? -2.35 : 2.45, 0.6); });
    g.rotation.set(0.1, Math.sin(u * TAU) * 0.1 - 0.06, 0.05);
  } };
}

// ------------------------------------------------ 739 genes on a helix, 267 articles around it
export function library({ evidence }) {
  const g = new THREE.Group(), list = evidence.all_genes, n = list.length, papers = evidence.flow.included; plinth(g, 1.6);
  const it = many(n, new THREE.SphereGeometry(0.062, 20, 14), bead()), rungs = many(Math.floor(n / 14), new THREE.CylinderGeometry(0.014, 0.014, 1, 12), gold()), pages = many(papers, new THREE.BoxGeometry(0.02, 0.34, 0.24), phys({ color: 0xffffff, metalness: 0.35, roughness: 0.24, clearcoat: 1 })); g.add(it, rungs, pages);
  const core = rod(0.03, 5.6, gold(), V(0, 0.25)); g.add(core); const orbit = [flat(2.86, 0.02, 0.32), flat(3.32, 0.012, 0.32)]; g.add(...orbit);
  const p = V(0, 0), q = V(0, 0), rot = { x: 0, y: 0, z: 0 }, cover = [new THREE.Color(0xeee6da), new THREE.Color(0x2448b0), new THREE.Color(0xd9a04a), new THREE.Color(0x9c1232)];
  const at = (i, u) => { const strand = i % 2, t = Math.floor(i / 2) / Math.ceil(n / 2), a = t * TAU * 2.4 + strand * Math.PI + u * TAU, thick = 0.13 * Math.sqrt(hash(i, 5)), b = hash(i, 6) * TAU; return p.set(Math.cos(a) * (1.25 + Math.cos(b) * thick), mix(2.95, -2.45, t) + Math.sin(b) * thick, Math.sin(a) * (1.25 + Math.cos(b) * thick)); };
  // The first six positions of each strand would hide the famous genes, so those are spread along the helix.
  const place = list.map((_, i) => i < 12 ? [95, 236, 585, 40, 150, 210, 270, 400, 455, 515, 640, 690][i] : i), taken = new Set(place.slice(0, 12)); let spare = 0; for (let i = 12; i < n; i++) { if (taken.has(i)) place[i] = spare++; }
  const tags = list.slice(0, 3).map(([name, c], i) => ({ text: `${name} in ${c} articles`, cls: 'big gold', at: V(0, 0), show: during(0.18, 0.93) }));
  return { group: g, tags, z: 12.6, lift: 1.1, small: 1.1, update(u) {
    const on = wrap(u);
    list.forEach(([, c], i) => { at(place[i], u); const come = ease(on, hash(i) * 0.4, 0.55 + hash(i) * 0.45), s = 0.62 + Math.sqrt(c) * 0.42; p.multiplyScalar(mix(1.9, 1, come)); it.put(i, p, s * come, c >= 10 ? RUBY : c >= 4 ? GOLD : c >= 2 ? SAPPHIRE : PEARL); if (i < 3) tags[i].at.set(3.0, p.y + (i ? 0 : 0.2), 0.8); });
    it.done();
    for (let i = 0; i < rungs.count; i++) { const a = i / rungs.count * TAU * 2.4 + u * TAU; rungs.put(i, p.set(0, mix(2.95, -2.45, i / rungs.count), 0), V(1, 2.5 * on, 1), PEARL, { x: 0, y: -a, z: Math.PI / 2 }); }
    rungs.done();
    for (let i = 0; i < papers; i++) { const outer = i % 2, a = i / papers * TAU - u * TAU / 6 * (outer ? 1 : -1), r = outer ? 3.32 : 2.86; pages.put(i, q.set(Math.cos(a) * r, 0.32 + Math.sin(a * 3 + u * TAU) * 0.16, Math.sin(a) * r), on, cover[Math.floor(hash(i, 2) * 8) % 4], (rot.y = -a, rot)); }
    pages.done();
  } };
}

// ------------------------------------------------ one random partner for every published gene
export function matching({ evidence }) {
  const g = new THREE.Group(), cells = evidence.cells, most = Math.max(...cells), step = 0.5, tilt = new THREE.Group(); g.add(tilt); tilt.position.y = -1.7;
  const top = mesh(new THREE.BoxGeometry(5.7, 0.16, 5.7), phys({ color: 0x0b1433, metalness: 0.5, roughness: 0.2, clearcoat: 0.6, envMapIntensity: 0.3 }), V(0, -0.1)); tilt.add(top);
  for (const s of [-1, 1]) { tilt.add(mesh(new THREE.BoxGeometry(5.8, 0.06, 0.06), gold(), V(0, 0, s * 2.87)), mesh(new THREE.BoxGeometry(0.06, 0.06, 5.8), gold(), V(s * 2.87, 0, 0))); }
  const a = many(100, new THREE.CylinderGeometry(0.105, 0.105, 1, 32), ruby({ color: 0xffffff, emissive: 0x3d0212 })), b = many(100, new THREE.CylinderGeometry(0.105, 0.105, 1, 32), pearl()), caps = many(200, new THREE.SphereGeometry(0.105, 24, 16), bead()); tilt.add(a, b, caps);
  const p = V(0, 0), s = V(1, 1, 1);
  const tags = [{ text: 'published', cls: 'big ruby', at: V(-2.9, 1.9, 0), show: during(0.08, 0.94) }, { text: 'random partner', cls: 'big', at: V(2.5, 1.9, 0), show: during(0.42, 0.94) }, { text: 'expression', cls: 'gold small', at: V(0.2, -2.55, 3.2), show: () => 1 }, { text: 'variation', cls: 'gold small', at: V(3.75, -2.0, 0.6), show: () => 1 }];
  return { group: g, tags, z: 13, lift: 4.1, mid: -0.45, small: 1.12, update(u) {
    const out = 1 - ease(u, 0.94, 1);
    cells.forEach((c, i) => {
      const x = (Math.floor(i / 10) - 4.5) * step * 1.1, z = (4.5 - i % 10) * step * 1.1, d = (Math.floor(i / 10) + i % 10) / 18 * 0.16, h = c / most * 3.1;
      for (const [k, m, t0, dx, col] of [[0, a, 0.02, -0.115, RUBY], [1, b, 0.38, 0.115, PEARL]]) { const y = Math.max(0.001, h * ease(u, t0 + d, t0 + d + 0.18) * out); m.put(i, p.set(x + dx, y / 2, z), s.set(1, y, 1), col); caps.put(i + k * 100, p.set(x + dx, y, z), c ? Math.min(1, y * 8) : 0, col); }
    });
    [a, b, caps].forEach(m => m.done()); tilt.rotation.y = -0.62 + Math.sin(u * TAU) * 0.22;
  } };
}

// ------------------------------------------------ the plan is sealed before the last three cohorts are opened
export function sealed({ evidence }) {
  const g = new THREE.Group(), n = evidence.files, y = 0.35; plinth(g, 1.7);
  const vault = new THREE.Group(); vault.position.y = y; g.add(vault);
  vault.add(mesh(new THREE.IcosahedronGeometry(1.95, 1), glass({ thickness: 1.1, ior: 1.42, dispersion: 9, flatShading: true })));
  const leaves = many(n, new THREE.BoxGeometry(1.45, 0.085, 0.98), gold({ color: 0xffffff })); vault.add(leaves);
  const hoops = [0, 1, 2].map(i => { const o = ring(2.18 + i * 0.13, 0.05); vault.add(o); return o; });
  const wax = new THREE.Group(); wax.add(mesh(new THREE.CylinderGeometry(0.46, 0.52, 0.16, 64), ruby()), mesh(new THREE.TorusGeometry(0.33, 0.035, 16, 80).rotateX(Math.PI / 2), ruby(), V(0, 0.09))); const star = mesh(new THREE.OctahedronGeometry(0.17), gold(), V(0, 0.12)); star.scale.y = 0.5; wax.add(star); wax.rotation.x = Math.PI / 2; g.add(wax);
  const cohorts = [ruby(), sapphire(), gold()].map((m, i) => { const o = new THREE.Group(), core = ball(0.2, m), shell = ball(0.4, glass({ thickness: 0.5 })); o.add(core, shell, flat(0.47, 0.014, 0)); g.add(o); return { o, core }; });
  const p = V(0, 0), rot = { x: 0, y: 0, z: 0 }, gilt = new THREE.Color(0xe0a94e);
  const tags = [{ text: `${n} files, one SHA-256 each`, cls: 'big gold', at: V(0, 3.0), show: during(0.12, 0.6) }, { text: 'three cohorts, opened once', cls: 'big', at: V(0, 3.0), show: during(0.64, 0.95) }];
  return { group: g, tags, z: 12.2, small: 1.1, update(u) {
    const shut = ease(u, 0.3, 0.48) * (1 - ease(u, 0.95, 1)), open = ease(u, 0.62, 0.78) * (1 - ease(u, 0.94, 1));
    for (let i = 0; i < n; i++) { const t = ease(u, 0.02 + i * 0.015, 0.14 + i * 0.015) * (1 - ease(u, 0.95, 1)); rot.y = (1 - t) * 2.4 + (i % 2 ? 0.035 : -0.035); leaves.put(i, p.set(0, (i - (n - 1) / 2) * 0.115 + (1 - t) * 2.2, 0), t, gilt, rot); }
    leaves.done(); hoops.forEach((o, i) => { o.rotation.set(mix(1.3, i === 1 ? Math.PI / 2 : 0, shut) + (1 - shut) * i * 0.7, mix(i * 1.1, i === 2 ? Math.PI / 2 : 0, shut) + u * TAU , 0); });
    wax.position.set(0, y, mix(4.2, 2.42, shut)); wax.scale.setScalar(Math.max(1e-3, ease(u, 0.24, 0.34) * (1 - ease(u, 0.95, 1))));
    cohorts.forEach(({ o, core }, i) => { const a = -Math.PI / 2 + (i - 1) * 0.95; o.position.set(Math.sin((i - 1) * 1.0) * 3.0, -1.55 + Math.abs(i - 1) * 0.55 + Math.sin(u * TAU + i) * 0.06, 1.55 - Math.abs(i - 1) * 0.6); core.material.emissiveIntensity = i === 2 ? 1 : 0.25 + open * 2.4; core.scale.setScalar(0.7 + open * 0.8); });
    vault.rotation.y = Math.sin(u * TAU) * 0.35;
  } };
}

// ------------------------------------------------ 596 genes, three diseases
const tall = a => mix(-2.55, 3.0, a);
function swarm(values, bin = 0.0125, gap = 0.108) { const bins = {}; return values.map(v => { const k = Math.round(v / bin), n = bins[k] = (bins[k] ?? -1) + 1, r = gap * 0.62 * Math.sqrt(n), a = n * 2.399963 + k; return { x: Math.cos(a) * r, z: Math.sin(a) * r, y: tall(v) }; }); }
export function external({ evidence }) {
  const g = new THREE.Group(), E = evidence.genes, key = ['mi_gse123342', 'sepsis_gse65682', 'trauma_gse36809'], hue = [RUBY, SAPPHIRE, GOLD], X = [-2.35, 0, 2.35], n = E.length;
  const it = many(n * 3, new THREE.SphereGeometry(0.05, 16, 12), bead()); g.add(it); const spots = [0, 1, 2].map(k => swarm(E.map(e => e[2 + k])));
  const discs = key.map((k, i) => { const d = evidence.primary[k], o = new THREE.Group(); const w = (a, m, t) => { const r = flat(0.98, t, tall(a), m); o.add(r); return r; }; const s = { random: w(d.matched_random_mean_auc, pearl(), 0.028), mean: w(d.published_mean_auc, gold({ emissive: 0x7a4a08, emissiveIntensity: 0.7 }), 0.045) }; o.position.x = X[i]; g.add(o); return s; });
  X.forEach(x => { const c = mesh(new THREE.CylinderGeometry(1.08, 1.08, 5.75, 96, 1, true), glass({ thickness: 0.12, dispersion: 1, side: THREE.DoubleSide }), V(x, 0.32)); g.add(c, flat(1.08, 0.035, 3.2)); const b = new THREE.Group(); plinth(b, 1.18); b.position.x = x; g.add(b); });
  const p = V(0, 0), c = new THREE.Color(), names = ['infarction', 'sepsis', 'trauma'], cls = ['ruby', 'sapphire', 'gold'];
  const tags = key.map((k, i) => ({ text: `${names[i]} ${evidence.primary[k].published_mean_auc.toFixed(2)}`, cls: 'big ' + cls[i], at: V(X[i] * 1.28, 3.55), show: during(0.2, 0.96) }));
  const stand = { group: g, tags, z: 15.2, small: 1.0, mid: 0.55, chosen: -1, pick: it, gene: id => E[id % n], update(u) {
    const on = wrap(u);
    for (let k = 0; k < 3; k++) spots[k].forEach((s, i) => { const t = ease(on, hash(i, k) * 0.45, 0.5 + hash(i, k) * 0.5), hit = i === stand.chosen; it.put(k * n + i, p.set(X[k] + s.x * mix(2.2, 1, t), mix(-2.6, s.y, t), s.z * mix(2.2, 1, t)), t * (hit ? 3 : 1), hit ? c.set(0xffffff) : hue[k]); });
    it.done(); discs.forEach(d => { const t = Math.max(1e-3, ease(u, 0.2, 0.36) * (1 - ease(u, 0.94, 1))); d.mean.scale.set(t, t, 1); d.random.scale.set(t, t, 1); }); g.rotation.y = Math.sin(u * TAU) * 0.14;
  } };
  return stand;
}

// ------------------------------------------------ the margin, and every analysis that had to clear it
export function margin({ evidence }) {
  const g = new THREE.Group(), x = d => mix(-2.9, 2.9, (d + 0.035) / 0.125), rows = evidence.d; const tilt = new THREE.Group(); g.add(tilt);
  const gate = mesh(new THREE.BoxGeometry(0.07, 3.5, 5.6), glass({ color: 0xff6079, attenuationColor: 0xff2c50, attenuationDistance: 0.5, thickness: 0.4 }), V(x(-0.02), -0.75, -1.0)); tilt.add(gate);
  for (const s of [-1, 1]) tilt.add(rod(0.035, 3.7, ruby(), V(x(-0.02), -0.7, -1.0 + s * 2.8))); tilt.add(mesh(new THREE.BoxGeometry(0.02, 0.03, 5.6), pearl(), V(x(0), -2.48, -1.0)));
  tilt.add(mesh(new THREE.BoxGeometry(6.6, 0.14, 6.1), phys({ color: 0x0b1433, metalness: 0.5, roughness: 0.2, clearcoat: 0.6, envMapIntensity: 0.3 }), V(0, -2.58, -1.0)));
  const make = [sapphire, gold], bars = [];
  rows.forEach((r, i) => [1, 2].forEach(k => { const [d, lo, hi] = r[k]; if (d === null) return; const first = i === 0, z = 1.45 - i * 0.5, y = k === 1 ? -1.75 : -0.35 + (first ? 0.25 : 0), t = first ? 0.085 : 0.035, m = make[k - 1](first ? { emissiveIntensity: k === 1 ? 0.9 : 0.5, ...(k === 2 ? { emissive: 0x6b3f05 } : {}) } : {}); const o = new THREE.Group(), b = rod(t, 1, m); b.rotation.z = Math.PI / 2; const e = mesh(first ? new THREE.OctahedronGeometry(0.24) : new THREE.SphereGeometry(0.08, 24, 16), first ? pearl() : m); o.add(b, e); if (first) [lo, hi].forEach(v => { const c = ring(0.13, 0.03); c.rotation.y = Math.PI / 2; c.position.x = x(v) - x(d); o.add(c); }); o.position.set(x(d), y, z); tilt.add(o); bars.push({ b, e, o, mid: (x(lo) + x(hi)) / 2 - x(d), len: x(hi) - x(lo), i }); }));
  const s = evidence.primary, f = v => v.toFixed(3);
  const tags = [{ text: `trauma ${f(s.trauma_gse36809.d)}`, cls: 'big gold', at: V(x(0.0364), -0.62, 1.6), show: during(0.2, 0.95) }, { text: `sepsis ${f(s.sepsis_gse65682.d)}`, cls: 'big sapphire', at: V(x(0.0197), -2.25, 1.75), show: during(0.14, 0.95) }, { text: 'margin −0.02', cls: 'ruby', at: V(x(-0.02), 1.35, 0.8), show: () => 1 }, { text: 'no difference', cls: 'small', at: V(x(0), -2.95, 2.0), show: () => 0.9 }];
  return { group: g, tags, z: 12.6, lift: 2.0, mid: -0.55, small: 1.15, update(u) {
    bars.forEach(({ b, e, mid, len, i }) => { const t = Math.max(1e-3, ease(u, 0.04 + i * 0.035, 0.22 + i * 0.035) * (1 - ease(u, 0.95, 1))); b.scale.y = len * t; b.position.x = mid * t; e.scale.setScalar(t); e.rotation.y = u * TAU; });
    tilt.rotation.y = -0.3 + Math.sin(u * TAU) * 0.16;
  } };
}

// ------------------------------------------------ 190 gene panels
export function panels({ evidence }) {
  const g = new THREE.Group(), P = evidence.panels, m = a => mix(-2.75, 2.75, (a - 0.3) / 0.7), c = new THREE.Color(), p = V(0, 0), frame = new THREE.Group(); g.add(frame); frame.position.y = 0.2;
  const it = many(P.length, new THREE.SphereGeometry(0.075, 26, 18), bead()); frame.add(it);
  const slab = mesh(new THREE.BoxGeometry(8.0, 0.05, 1.7), glass({ thickness: 0.3, dispersion: 6, color: 0xf3e4c4 }), V(0, 0)); slab.rotation.z = Math.PI / 4; frame.add(slab);
  for (const s of [-1, 1]) { const r = rod(0.03, 8.0, gold(), V(0, 0, s * 0.85)); r.rotation.z = -Math.PI / 4; frame.add(r); frame.add(rod(0.03, 5.8, gold(), V(s * 2.9, 0, -0.95))); const h = rod(0.03, 5.8, gold(), V(0, s * 2.9, -0.95)); h.rotation.z = Math.PI / 2; frame.add(h); }
  const pct = v => Math.round(100 * v);
  const tags = [{ text: `sepsis higher in ${pct(evidence.share.sepsis.share_above_mi)}%`, cls: 'big sapphire', at: V(0.4, 3.6), show: during(0.08, 0.47) }, { text: `trauma higher in ${pct(evidence.share.trauma.share_above_mi)}%`, cls: 'big gold', at: V(0.4, 3.6), show: during(0.56, 0.95) }, { text: 'infarction higher', cls: 'ruby', at: V(1.6, -1.7, 0.6), show: () => 0.9 }];
  return { group: g, tags, z: 14.0, small: 1.05, mid: 0.35, update(u) {
    const on = wrap(u), to = ease(u, 0.46, 0.58);
    P.forEach(([a, s, t], i) => { const v = mix(s, t, to), k = ease(on, hash(i) * 0.4, 0.6 + hash(i) * 0.4), above = v > a; it.put(i, p.set(m(a), mix(m(a), m(v), k), (hash(i, 8) - 0.5) * 1.3), 0.4 + 0.6 * k, above ? c.copy(SAPPHIRE).lerp(GOLD, to) : RUBY); });
    it.done(); g.rotation.y = -0.22 + Math.sin(u * TAU) * 0.24;
  } };
}

// ------------------------------------------------ take the white cells away, and the genes sink to chance
export function leukocytes({ evidence }) {
  const g = new THREE.Group(), out = new Set(evidence.leukocyte), E = evidence.genes.filter(e => !out.has(e[0])), a = evidence.before.mi_gse123342.published_mean_auc, b = evidence.adjusted.mi_gse123342.published_mean_auc; plinth(g, 2.1);
  const y = v => mix(-2.4, 3.0, (v - 0.25) / 0.65), it = many(E.length, new THREE.SphereGeometry(0.062, 20, 14), bead()); g.add(it);
  g.add(mesh(new THREE.CylinderGeometry(0.62, 0.62, 5.5, 96), glass({ thickness: 1.0, ior: 1.5, dispersion: 8 }), V(0, 0.28)), flat(0.64, 0.03, 3.03), flat(2.62, 0.012, y(0.5), pearl()));
  const mean = flat(2.45, 0.05, 0, gold({ emissive: 0x7a4a08, emissiveIntensity: 0.8 })), glow = ball(0.3, ruby({ emissiveIntensity: 2.4 })); g.add(mean, glow);
  const p = V(0, 0), c = new THREE.Color(), PALE = new THREE.Color(0x9fb2e8), tags = [{ text: a.toFixed(2), cls: 'big gold', at: V(2.95, y(a), 0), show: during(0.06, 0.4) }, { text: b.toFixed(2), cls: 'big gold', at: V(2.95, y(b) + 0.1, 0), show: during(0.66, 0.95) }, { text: 'chance', cls: 'small', at: V(-2.95, y(0.5), 0), show: () => 0.9 }];
  return { group: g, tags, z: 12.6, lift: 1.3, small: 1.12, update(u) {
    const come = wrap(u);
    E.forEach((e, i) => { const f = ease(u, 0.36 + hash(i, 3) * 0.12, 0.54 + hash(i, 3) * 0.12), an = i * 2.399963 + u * TAU / 2 * 1, r = 1.1 + Math.sqrt(hash(i, 9)) * 1.15; it.put(i, p.set(Math.cos(an) * r, y(clamp(mix(e[2], e[5], f))), Math.sin(an) * r), come, c.copy(e[2] > 0.5 ? RUBY : SAPPHIRE).lerp(PALE, f * 0.75)); });
    it.done(); const f = ease(u, 0.4, 0.62) * (1 - ease(u, 0.96, 1)), at = y(mix(a, b, f)); mean.position.y = at; glow.position.y = at; glow.material.emissiveIntensity = mix(2.6, 0.35, f); g.rotation.y = Math.sin(u * TAU) * 0.08;
  } };
}

// ------------------------------------------------ the one gene that looked faithful
export function mmp25({ evidence }) {
  const g = new THREE.Group(), M = evidence.mmp25, y = 0.45; plinth(g, 1.5);
  const cut = [[0, -1.42], [1.28, 0.12], [1.32, 0.22], [1.02, 0.6], [0.7, 0.74], [0, 0.74]].map(([a, b]) => new THREE.Vector2(a, b)), stone = new THREE.Group(); stone.position.y = y; g.add(stone);
  const facets = new THREE.LatheGeometry(cut, 16).toNonIndexed(); facets.computeVertexNormals();
  const jewel = mesh(facets, phys({ color: 0xff1c48, roughness: 0.02, transmission: 0.82, thickness: 1.8, ior: 2.1, dispersion: 6, attenuationColor: 0xd00428, attenuationDistance: 1.6, clearcoat: 1, flatShading: true, emissive: 0x9c0220, emissiveIntensity: 0.5, side: THREE.DoubleSide })); stone.add(jewel);
  const heart = ball(0.32, ruby({ emissive: 0xff0a34, emissiveIntensity: 3 })); heart.position.y = -0.1; stone.add(heart);
  for (let i = 0; i < 6; i++) { const a = i / 6 * TAU, claw = new THREE.CatmullRomCurve3([V(Math.cos(a) * 0.22, -2.55 - y + 0.2, Math.sin(a) * 0.22), V(Math.cos(a) * 0.62, -1.3, Math.sin(a) * 0.62), V(Math.cos(a) * 1.36, 0.1, Math.sin(a) * 1.36), V(Math.cos(a) * 1.18, 0.5, Math.sin(a) * 1.18)]); stone.add(mesh(new THREE.TubeGeometry(claw, 50, 0.045, 14), gold())); }
  const face = dial(2.72, 100); face.position.set(0, y, -1.0); g.add(face);
  const hands = [['infarction', M.mi, ruby(), 'ruby'], ['sepsis', M.sepsis, sapphire(), 'sapphire'], ['trauma', M.trauma, gold(), 'gold']].map(([n, v, m, k], i) => { const r = 2.0 + i * 0.22, sweep = v * Math.PI * 1.5, o = new THREE.Group(); o.position.copy(face.position); const N = 160, dots = many(N, new THREE.SphereGeometry(0.06, 14, 10), m); for (let j = 0; j < N; j++) dots.setColorAt(j, new THREE.Color(1, 1, 1)); o.add(dots); g.add(o); return { n, v, r, sweep, dots, N, k }; });
  const p = V(0, 0), from = Math.PI * 1.25, spot = (h, extra = 0) => { const a = from - h.sweep; return V(Math.cos(a) * (h.r + extra), y + Math.sin(a) * (h.r + extra), -0.9); };
  const tags = hands.map((h, i) => ({ text: `${h.n} ${h.v.toFixed(2)}`, cls: 'big ' + h.k, at: spot(h, 1.0 - i * 0.18).add(V(i === 0 ? 0.35 : 0.55, i === 0 ? 0.35 : i === 2 ? -0.3 : 0.0)), show: during(0.2 + i * 0.14, 0.95) }));
  const warm = new THREE.Color(0xff1c48), cold = new THREE.Color(0x7f8db8);
  return { group: g, tags, z: 12.4, small: 1.15, update(u) {
    hands.forEach((h, i) => { const t = ease(u, 0.06 + i * 0.14, 0.26 + i * 0.14) * (1 - ease(u, 0.95, 1)); for (let j = 0; j < h.N; j++) { const s = j / (h.N - 1), a = from - s * h.sweep; h.dots.put(j, p.set(Math.cos(a) * h.r, Math.sin(a) * h.r, 0.1), s <= t ? 1 : 1e-4); } h.dots.done(); });
    const f = ease(u, 0.46, 0.66) * (1 - ease(u, 0.95, 1)); jewel.material.color.copy(warm).lerp(cold, f); jewel.material.attenuationColor.setHex(0xd00428).lerp(cold, f); jewel.material.emissiveIntensity = mix(0.5, 0.0, f); heart.material.emissiveIntensity = mix(3, 0.0, f); heart.scale.setScalar(mix(1, 0.55, f)); stone.rotation.y = u * TAU / 4;
  } };
}
