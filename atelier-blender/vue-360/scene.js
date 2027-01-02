// Scène d'essai de la vue à 360° : les bâtiments, les arbres et les navires de l'atelier Blender en vrais volumes,
// la lumière déjà cuite dans leur image ; les troupes sont les planches du jeu, tournées selon la caméra.
// Une unité de la scène = une case du jeu (32 pixels monde). x : est, z : sud, y : hauteur.
import * as T from './trois.min.js';

const COTE = 40;                       // le morceau de carte ; au-delà, son reflet, noyé dans la brume
const BATI = 13 / 32, METRE = 25.65 / 32;
const SOLEIL = new T.Vector3(-0.5, 1, -0.06).normalize();
const toile = document.getElementById('toile'), $ = (i) => document.getElementById(i);

// --- Où est quoi -----------------------------------------------------------------------------------------------
const BATIMENTS = [
  ['centre-ville', 25.5, 28.5, 1.057, 6.4], ['caserne', 14.6, 24.4, 0.92, 5], ['port-nord-ouest', 13.5, 16.5, 1.04, 4.2],
  ['temple', 34.2, 15.2, 0.98, 4.6], ['moulin', 9.5, 31.5, 0.95, 3.8], ['tour-guet', 23.2, 13.6, 1.02, 2.8],
  ['maison', 35.6, 23.6, 0.95, 3.2], ['maison', 35.4, 28.6, 0.95, 3.2], ['maison', 16.6, 36.4, 0.95, 3.2], ['maison', 34.2, 34.2, 0.95, 3.2],
];
const COLLINES = [[34, 6.5, 9, 2.3], [4, 38, 9, 1.7], [38.5, 38.5, 5, 1.2]];
const CHEMINS = {
  village: [[13, 28.2], [17, 28.8], [19.6, 31.6], [20.2, 34], [16.4, 33], [12.6, 34.4], [11.6, 30.6]],
  ronde: [[27, 21.4], [31.6, 23.8], [32.2, 29.6], [29.6, 35], [23.6, 35.6], [19.6, 31], [19.8, 25.4], [22.6, 21.8]],
  plage: [[18.6, 18.6], [23.4, 17.6], [28.6, 18], [32, 19.6], [30, 21.4], [24.4, 20.2], [19.4, 21], [17, 20.2]],
  large: [[-2, 6], [7, 1], [16, 2], [18, 7], [11, 12], [3, 14], [-4, 12]],
  loin: [[-9, -4], [4, -8], [15, -7], [13, -2], [2, 1], [-9, 4], [-14, 1]],
  peche: [[8, 15.6], [11.4, 12.6], [14.4, 11], [13, 9.6], [8.6, 11.6], [5.4, 15.6], [5.6, 17]],
};
const TROUPES = [   // [troupe, chemin, départ (cases), écart de côté, vitesse (cases/s)]
  ...[0, 3.1, 7, 10.2, 13.9, 18, 21.5].map((d, i) => ['villageois', 'village', d, (i % 3 - 1) * 0.3, 1.05]),
  ['champion', 'ronde', 11.3, 0, 1], ...[0, 1, 2, 3, 4].flatMap((r) => [-0.95, 0, 0.95].map((c) => ['lancier', 'ronde', 9.6 - r * 1.15, c, 1])),
  ...[0, 1, 2].flatMap((r) => [-0.55, 0.55].map((c) => ['champion', 'ronde', 3.6 - r * 1.2, c, 1])),
  ...[0, 1, 2].flatMap((r) => [-0.75, 0.75].map((c) => ['cavalier', 'plage', 8 - r * 2.1, c, 2.3])),
];
const NAVIRES = [['trireme', 'large', 6, 1.25], ['grand-navire', 'loin', 8, 0.8], ['bateau-peche', 'peche', 3, 0.7]];

// --- Chargement ------------------------------------------------------------------------------------------------
let recu = 0, attendu = 1;
const avance = () => { $('barre').style.setProperty('--p', `${Math.min(100, (recu / attendu) * 100)}%`); $('recu').textContent = `${(recu / 1e6).toFixed(1).replace('.', ',')} Mo`; };
async function lis(url) { const r = await fetch(url); if (!r.ok) throw new Error(`${url} : ${r.status}`); const b = await r.arrayBuffer(); recu += b.byteLength; avance(); return b; }
const json = async (u) => JSON.parse(new TextDecoder().decode(await lis(u)));
async function deplie(b) { return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); }
async function image(url, { mip = true, miroir = false } = {}) {
  const u = URL.createObjectURL(new Blob([await lis(url)], { type: 'image/webp' })), im = new Image();
  im.src = u; await im.decode().catch(() => new Promise((ok, non) => { im.onload = ok; im.onerror = non; }));
  const t = new T.Texture(im); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.anisotropy = 4;
  if (miroir) t.wrapS = t.wrapT = T.MirroredRepeatWrapping;
  t.needsUpdate = true; return t;
}

const rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, powerPreference: 'high-performance' });
rendu.outputColorSpace = T.LinearSRGBColorSpace;   // les images sont déjà développées : on les montre telles quelles
let densite = Math.min(2, window.devicePixelRatio || 1);
const scene = new T.Scene(), camera = new T.PerspectiveCamera(32, 1, 0.5, 260);

const commun = { temps: { value: 0 }, cible: { value: new T.Vector3() }, soleil: { value: SOLEIL }, horizon: { value: new T.Color(0.80, 0.90, 0.95) }, zenith: { value: new T.Color(0.30, 0.58, 0.90) } };
const BRUME = 'uniform vec3 cible, horizon, soleil; uniform float temps; vec3 brume(vec3 c, vec3 p){ return mix(c, horizon, smoothstep(23., 43., distance(p.xz, cible.xz))); }';
const matiere = (o) => new T.ShaderMaterial({ ...o, uniforms: { ...commun, ...o.uniforms }, side: o.side ?? T.DoubleSide });

// --- Le sol et l'eau -------------------------------------------------------------------------------------------
const pli = (v) => { const m = ((v % (2 * COTE)) + 2 * COTE) % (2 * COTE); return m > COTE ? 2 * COTE - m : m; };
let eau = null;
const mouille = (x, z) => eau[Math.min(COTE - 1, Math.floor(pli(z))) * COTE + Math.min(COTE - 1, Math.floor(pli(x)))] === '1';
function hauteur(x, z) {
  const a = pli(x), b = pli(z); let h = 0;
  for (const [cx, cz, r, k] of COLLINES) { const d = Math.hypot(a - cx, b - cz) / r; if (d < 1) h += k * (1 - d * d) ** 2; }
  return h;
}
function sol(texture, masque, vagues) {
  const N = 150, L = 132, g = new T.PlaneGeometry(L, L, N, N), p = g.attributes.position, h = new Float32Array(p.count * 2);
  g.rotateX(-Math.PI / 2); g.translate(COTE / 2, 0, COTE / 2);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = hauteur(x, z); p.setY(i, y); h[2 * i] = (hauteur(x + 0.3, z) - y) / 0.3; h[2 * i + 1] = (hauteur(x, z + 0.3) - y) / 0.3; }
  g.setAttribute('pente', new T.BufferAttribute(h, 2));
  const m = new T.Mesh(g, matiere({
    uniforms: { sol: { value: texture }, masque: { value: masque }, vagues: { value: vagues } },
    vertexShader: 'attribute vec2 pente; varying vec3 p; varying vec2 q; void main(){ p = position; q = pente; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }',
    fragmentShader: `${BRUME} uniform vec3 zenith; uniform sampler2D sol, masque, vagues; varying vec3 p; varying vec2 q;
      void main(){
        vec2 u = p.xz / ${COTE}.; float m = smoothstep(.62, 1., texture2D(masque, u).r);
        vec2 a = texture2D(vagues, p.xz * .11 + vec2(temps * .013, temps * .009)).rg - .5, b = texture2D(vagues, p.xz * .23 + vec2(-temps * .021, temps * .015)).rg - .5;
        vec2 o = a + b * .6; vec3 c = texture2D(sol, u + o * .012 * m).rgb;
        vec3 n = normalize(vec3(-q.x, 1., -q.y)); c *= clamp(dot(n, soleil) / soleil.y, .62, 1.22);
        if (m > 0.) {
          vec3 w = normalize(vec3(o.x * .55, 1., o.y * .55)), v = normalize(cameraPosition - p);
          float f = pow(1. - max(dot(w, v), 0.), 4.) * .62; vec3 ciel = mix(horizon, zenith, clamp(reflect(-v, w).y * 1.6, 0., 1.));
          float e = pow(max(dot(reflect(-soleil, w), v), 0.), 260.);
          c = mix(c * (1. + (a.x + b.y) * .28 * m), ciel, f * m) + e * .85 * m;
        }
        gl_FragColor = vec4(brume(c, p), 1.);
      }`,
  }));
  m.frustumCulled = false; return m;
}
function bruit(N = 128) {   // de petites vagues, en carreau sans couture : la pente du flot
  const h = new Float32Array(N * N), k = []; let g = 7; const al = () => (g = (g * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 46; i++) { const a = 1 + Math.floor(al() * 11), b = Math.floor(al() * 23) - 11; k.push([a, b, al() * 6.28, 1 / (2 + Math.hypot(a, b))]); }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (const [a, b, f, w] of k) h[y * N + x] += w * Math.sin((2 * Math.PI * (a * x + b * y)) / N + f);
  const d = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, q = (v) => Math.max(0, Math.min(255, 128 + v * 190)); d[4 * i] = q(h[y * N + ((x + 1) % N)] - h[i]); d[4 * i + 1] = q(h[((y + 1) % N) * N + x] - h[i]); d[4 * i + 3] = 255; }
  const t = new T.DataTexture(d, N, N); t.wrapS = t.wrapT = 1000; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
function masqueEau() {
  const c = document.createElement('canvas'); c.width = c.height = COTE * 4; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height);
  x.fillStyle = '#fff'; for (let j = 0; j < COTE; j++) for (let i = 0; i < COTE; i++) if (eau[j * COTE + i] === '1') x.fillRect(i * 4, j * 4, 4, 4);
  const d = document.createElement('canvas'); d.width = d.height = c.width; const y = d.getContext('2d'); y.drawImage(c, 0, 0);
  for (const [a, b] of [[2, 0], [-2, 0], [0, 2], [0, -2], [1, 1], [-1, -1], [1, -1], [-1, 1]]) { y.globalAlpha = 0.28; y.drawImage(c, a, b); }
  const t = new T.CanvasTexture(d); t.flipY = false; t.wrapS = t.wrapT = T.MirroredRepeatWrapping; t.minFilter = T.LinearFilter; t.generateMipmaps = false; return t;
}
function voute() {
  const m = new T.Mesh(new T.SphereGeometry(200, 24, 16), matiere({ side: T.BackSide, uniforms: {}, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.); }', fragmentShader: `${BRUME} uniform vec3 zenith; varying vec3 d; void main(){ float h = normalize(d).y; gl_FragColor = vec4(mix(horizon, zenith, smoothstep(.02, .55, h)), 1.); }` }));
  m.material.depthWrite = false; m.renderOrder = -1; m.frustumCulled = false; return m;
}

// --- Les modèles -----------------------------------------------------------------------------------------------
let registre; const images = new Map(), formes = new Map();
const imageDe = (n) => { if (!images.has(n)) images.set(n, image(`m/${n}.webp`)); return images.get(n); };
function forme(nom) {
  if (!formes.has(nom)) formes.set(nom, (async () => {
    const r = registre[nom], b = await deplie(await lis(`m/${nom}.bin`)), g = new T.BufferGeometry(), I = r.n < 65536 ? Uint16Array : Uint32Array;
    g.setAttribute('position', new T.BufferAttribute(new Uint16Array(b, 0, r.n * 4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Uint16Array(b, r.n * 8, r.n * 2), 2, true)); g.setIndex(new T.BufferAttribute(new I(b.slice(r.n * 12)), 1));
    return { g, r, image: await imageDe(r.image) };
  })());
  return formes.get(nom);
}
const SOMMET = `uniform vec3 bas, etendue; uniform float vent, temps; varying vec2 t; varying vec3 p; varying float s;
  void main(){ vec3 a = bas + position.xyz * etendue; t = uv; mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = M * instanceMatrix; s = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9, 78.2))) * 43758.5);
  #else
    s = .5;
  #endif
  vec4 w = M * vec4(a, 1.); w.x += vent * a.y * a.y * sin(temps * 1.3 + w.x * .7 + w.z * .5) * .010; p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
function matiereDe(f, { vent = 0, mobile = false } = {}) {
  return matiere({
    uniforms: { bas: { value: new T.Vector3(...f.r.min) }, etendue: { value: new T.Vector3(...f.r.max).sub(new T.Vector3(...f.r.min)) }, vent: { value: vent }, peinture: { value: f.image } }, vertexShader: SOMMET,
    fragmentShader: `${BRUME} uniform sampler2D peinture; varying vec2 t; varying vec3 p; varying float s;
      void main(){ vec4 q = texture2D(peinture, t); ${f.r.troue ? 'if (q.a < .5) discard;' : ''} vec3 c = q.rgb; ${vent ? 'c *= .86 + .30 * s; vec3 k = cameraPosition - cible; float L = length(k), d = dot(p - cible, k) / L, r = length(p - cible - k / L * d); float g = max(1. - smoothstep(5., 6.5, distance(p, cameraPosition)), smoothstep(1.5, 2.5, d) * (1. - smoothstep(3.2, 4.4, r))); if (g > fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard;' : ''}
      ${mobile ? 'vec3 n = normalize(cross(dFdx(p), dFdy(p))); if (dot(n, cameraPosition - p) < 0.) n = -n; c *= .70 + .52 * max(dot(n, soleil), 0.);' : ''}
      gl_FragColor = vec4(brume(c, p), 1.); }`,
  });
}
const plan = new T.PlaneGeometry(1, 1); plan.rotateX(-Math.PI / 2);
async function ombre(nom, force) {
  const t = await image(`m/${nom}-ombre.webp`);
  return matiere({ uniforms: { o: { value: t } }, vertexShader: `varying vec2 t; varying vec3 p; void main(){ t = vec2(uv.x, 1. - uv.y); mat4 M = modelMatrix;
    #ifdef USE_INSTANCING
      M = M * instanceMatrix;
    #endif
    vec4 w = M * vec4(position, 1.); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `${BRUME} uniform sampler2D o; varying vec2 t; varying vec3 p; void main(){ float a = texture2D(o, t).a * ${force}; gl_FragColor = vec4(brume(vec3(.05, .07, .10), p), a * (1. - smoothstep(20., 40., distance(p.xz, cible.xz)))); }` });
}
const decalque = (m, k = 1) => { m.transparent = true; m.depthWrite = false; m.polygonOffset = true; m.polygonOffsetFactor = -k; m.polygonOffsetUnits = -4 * k; return m; };
async function batiment([nom, x, z, k]) {
  const f = await forme(nom), e = BATI * k, m = new T.Mesh(f.g, matiereDe(f));
  m.scale.setScalar(e); m.position.set(x, 0.045, z); m.frustumCulled = false; scene.add(m); masses.push({ m, r: Math.hypot(...f.r.max.map((v, i) => Math.max(Math.abs(v), Math.abs(f.r.min[i])))) * e });
  if (!f.ombre) f.ombre = ombre(nom, '.62').then((o) => { o.transparent = true; o.depthWrite = false; return o; });
  const o = new T.Mesh(plan, await f.ombre); o.scale.set(26 * e, 1, 26 * e); o.position.set(x + 3 * e, 0.018, z); o.renderOrder = 1; scene.add(o);
}
const bois = [], vp = new T.Matrix4(), masses = [];   // masses : ce qui pèse lourd (bâtiments, navires), sauté hors du cadre
let finesse = 19;                      // jusqu'à cette distance, les arbres en feuilles fines
/** Les arbres qu'on voit seulement : en feuilles fines tout près, allégés plus loin, rien hors du cadre ni dans la brume. */
function trie() {
  camera.updateMatrixWorld(); vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const V = vp.elements, c = camera.position, but_ = commun.cible.value, mx = 5 * camera.projectionMatrix.elements[0], my = 5 * camera.projectionMatrix.elements[5];
  for (const q of masses) {
    const { x, y, z } = q.m.position, w = V[3] * x + V[7] * y + V[11] * z + V[15], a = q.r * camera.projectionMatrix.elements[0], b = q.r * camera.projectionMatrix.elements[5];
    q.m.visible = w > -q.r && Math.abs(V[0] * x + V[4] * y + V[8] * z + V[12]) < w + a + q.r && Math.abs(V[1] * x + V[5] * y + V[9] * z + V[13]) < w + b + q.r;
  }
  for (const f of bois) {
    let i = 0, j = 0; const A = f.a.instanceMatrix.array, B = f.b.instanceMatrix.array;
    for (let k = 0; k < f.n; k++) {
      const o = k * 16, x = f.poses[o + 12], y = f.poses[o + 13], z = f.poses[o + 14]; if (Math.hypot(x - but_.x, z - but_.z) > 45) continue;
      const h = y + 2.5, w = V[3] * x + V[7] * h + V[11] * z + V[15]; if (w < -5 || Math.abs(V[0] * x + V[4] * h + V[8] * z + V[12]) > w + mx + 1 || Math.abs(V[1] * x + V[5] * h + V[9] * z + V[13]) > w + my + 1) continue;
      const pres = Math.hypot(x - c.x, y + 2 - c.y, z - c.z) < finesse, t = pres ? A : B, r = (pres ? i++ : j++) * 16; for (let e = 0; e < 16; e++) t[r + e] = f.poses[o + e];
    }
    f.a.count = i; f.b.count = j; f.a.visible = i > 0; f.b.visible = j > 0; f.a.instanceMatrix.needsUpdate = f.b.instanceMatrix.needsUpdate = true;
  }
}
async function foret(res) {
  const genres = ['chene-0', 'parasol-0', 'cypres-0', 'olivier-0', 'chene-1', 'parasol-1'].filter((n) => registre[n]), pres = genres.map(() => []), loin = genres.map(() => []);
  const libre = (x, z) => BATIMENTS.every(([, a, b, , r]) => Math.hypot(a - x, b - z) > r) && Object.values(CHEMINS).every((c) => c.trace.every(([a, b]) => Math.hypot(a - x, b - z) > 1.25));
  let g = 11; const al = () => (g = (g * 16807) % 2147483647) / 2147483647;
  const semis = res.filter((r) => r[2] === 'wood').map(([x, z]) => [x + 0.5, z + 0.5]);
  for (let i = 0; i < 90; i++) { const x = 25 + al() * 15, z = al() * 13; if (hauteur(x, z) > 0.35) semis.push([x, z]); }
  for (let i = 0; i < 40; i++) { const x = al() * 11, z = 31 + al() * 9; if (hauteur(x, z) > 0.3) semis.push([x, z]); }
  for (const [x0, z0] of semis) {
    const x = x0 + (al() - 0.5) * 0.7, z = z0 + (al() - 0.5) * 0.7, k = Math.min(genres.length - 1, Math.floor(((Math.sin(x * 0.35) + Math.cos(z * 0.31) + 2) / 4 * 0.7 + al() * 0.3) * genres.length)), e = 0.78 + al() * 0.42;
    if (!libre(x, z) || mouille(x, z)) continue;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
      const X = i ? (i < 0 ? -x : 2 * COTE - x) : x, Z = j ? (j < 0 ? -z : 2 * COTE - z) : z, d = Math.hypot(X - COTE / 2, Z - COTE / 2);
      if (!i && !j) pres[k].push([X, Z, e]); else if (d < 50) loin[k].push([X, Z, e]);
    }
  }
  await Promise.all(genres.map(async (n, k) => {
    const tous = [...pres[k], ...loin[k]]; if (!tous.length) return;
    const fin = await forme(n), leger = await forme(`${n}-loin`), M = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), s = new T.Vector3(), poses = new Float32Array(tous.length * 16);
    const [a, b] = [fin, leger].map((f) => { const m = new T.InstancedMesh(f.g, matiereDe(f, { vent: 1 }), tous.length); m.frustumCulled = false; scene.add(m); return m; });
    const o = pres[k].length ? new T.InstancedMesh(plan, decalque(await ombre(n, '.5')), pres[k].length) : null;
    tous.forEach(([x, z, e], i) => { const h = hauteur(x, z), w = METRE * e; M.compose(v.set(x, h - 0.03, z), q, s.set(w, w * (0.9 + (i % 5) * 0.05), w)).toArray(poses, i * 16); if (o && i < pres[k].length) o.setMatrixAt(i, M.compose(v.set(x + 1.5 * w, h + 0.02, z), q, s.set(12 * w, 1, 12 * w))); });
    if (o) { o.frustumCulled = false; o.renderOrder = 1; scene.add(o); }
    bois.push({ a, b, poses, n: tous.length });
  }));
}

// --- Ce qui bouge ----------------------------------------------------------------------------------------------
for (const [nom, P] of Object.entries(CHEMINS)) {   // une boucle lisse, mesurée : un point et une direction à toute distance
  const pts = [], n = P.length, c = (a, b, d, e, t) => 0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3);
  for (let i = 0; i < n; i++) for (let k = 0; k < 24; k++) { const [a, b, d, e] = [P[(i + n - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]]; pts.push([c(a[0], b[0], d[0], e[0], k / 24), c(a[1], b[1], d[1], e[1], k / 24)]); }
  const L = [0]; for (let i = 1; i <= pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i % pts.length][0] - pts[i - 1][0], pts[i % pts.length][1] - pts[i - 1][1]));
  CHEMINS[nom] = { trace: pts, longueur: L[pts.length], en(d) {
    d = ((d % this.longueur) + this.longueur) % this.longueur; let a = 0, b = pts.length; while (b - a > 1) { const m = (a + b) >> 1; if (L[m] <= d) a = m; else b = m; }
    const p = pts[a], q = pts[(a + 1) % pts.length], k = (d - L[a]) / Math.max(1e-6, L[a + 1] - L[a]), l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, (q[0] - p[0]) / l, (q[1] - p[1]) / l];
  } };
}
const bataillons = [];
async function troupes() {
  const fiches = await json('t/troupes.json');
  await Promise.all(Object.keys(fiches).map(async (nom) => {
    const L = TROUPES.filter((t) => t[0] === nom); if (!L.length) return;
    const f = fiches[nom], im = await image(`t/${nom}-marche.webp`), g = new T.InstancedBufferGeometry(), carre = new T.PlaneGeometry(1, 1);
    g.index = carre.index; g.setAttribute('position', carre.attributes.position); g.setAttribute('uv', carre.attributes.uv); g.instanceCount = 2 * L.length;   // deux images par personnage : la vue d'avant et celle d'après
    const [pied, cadre, pose] = [4, 4, 4].map((k) => new T.InstancedBufferAttribute(new Float32Array(2 * L.length * k), k));   // pied : la place au sol, et la force de l'image
    g.setAttribute('pied', pied); g.setAttribute('cadre', cadre); g.setAttribute('pose', pose);
    const m = new T.Mesh(g, matiere({ uniforms: { planche: { value: im } }, vertexShader: `attribute vec4 pied, cadre, pose; varying vec2 t; varying vec3 p; varying float force;
        void main(){ vec2 c = vec2(uv.x, 1. - uv.y); t = cadre.xy + c * cadre.zw; p = pied.xyz; force = abs(pied.w); vec4 v = viewMatrix * vec4(p, 1.); v.xy += vec2(pose.x + c.x * pose.z, pose.y - c.y * pose.w); v.z += pied.w < 0. ? .26 : .25; gl_Position = projectionMatrix * v; }`,
      fragmentShader: `${BRUME} uniform sampler2D planche; varying vec2 t; varying vec3 p; varying float force; void main(){ vec4 c = texture2D(planche, t); if (c.a < .3 || force < .01) discard; gl_FragColor = vec4(brume(c.rgb, p), c.a * force); }` }));
    m.material.transparent = true; m.frustumCulled = false; m.renderOrder = 3; scene.add(m);
    const o = new T.InstancedMesh(plan, decalque(matiere({ uniforms: {}, vertexShader: 'varying vec2 t; void main(){ t = uv * 2. - 1.; gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 t; void main(){ gl_FragColor = vec4(.04, .06, .09, .46 * (1. - smoothstep(.25, 1., length(t)))); }' }), 2), L.length); o.frustumCulled = false; o.renderOrder = 2; scene.add(o);
    bataillons.push({ nom, L, f, pied, cadre, pose, o, gros: nom === 'cavalier' });
  }));
}
function marche(t, az) {
  const M = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), s = new T.Vector3(), haut = new T.Vector3(0, 1, 0), D = 64;   // 64 pixels d'image par case
  for (const b of bataillons) {
    b.L.forEach(([, chemin, depart, cote, vitesse], i) => {
      const d = depart + t * vitesse, [x0, z0, dx, dz] = CHEMINS[chemin].en(d), x = x0 - dz * cote, z = z0 + dx * cote, h = hauteur(x, z);
      const angle = Math.atan2(dx * Math.cos(az) - dz * Math.sin(az), dx * Math.sin(az) + dz * Math.cos(az));   // 0 : il vient vers nous ; positif : vers la droite
      // Entre deux vues, l'une se fond dans l'autre à mesure qu'on tourne. La nouvelle se pose d'abord sur l'ancienne, puis
      // l'ancienne s'en va dessous : on ne voit jamais au travers du personnage.
      const N = b.f.cols.length - 1, a = (angle / Math.PI) * N, bas = Math.floor(a), f = Math.max(0, Math.min(1, (a - bas - 0.2) / 0.6)), w = f * f * (3 - 2 * f);
      const n = Math.floor((((d + i * 0.37) * 32) / b.f.cycle) * b.f.images) % b.f.images, [W, H] = b.f.taille;
      for (let e = 0; e < 2; e++) {
        let k = bas + e, miroir = k < 0; k = Math.abs(k); if (k > N) { k = 2 * N - k; miroir = !miroir; }
        const [X, l, anc] = b.f.cols[k], o = 2 * i + e;
        b.pied.setXYZW(o, x, h + 0.02, z, e ? -Math.min(1, 2 * w) : Math.min(1, 2 - 2 * w));
        if (miroir) { b.cadre.setXYZW(o, (X + l) / W, (n * b.f.H) / H, -l / W, b.f.H / H); b.pose.setXYZW(o, -(l - anc) / D, b.f.ay / D, l / D, b.f.H / D); }
        else { b.cadre.setXYZW(o, X / W, (n * b.f.H) / H, l / W, b.f.H / H); b.pose.setXYZW(o, -anc / D, b.f.ay / D, l / D, b.f.H / D); }
      }
      q.setFromAxisAngle(haut, Math.atan2(dx, dz)); b.o.setMatrixAt(i, M.compose(v.set(x + 0.12, h + 0.02, z), q, s.set(b.gros ? 0.85 : 0.72, 1, b.gros ? 1.9 : 0.72)));
    });
    b.pied.needsUpdate = b.cadre.needsUpdate = b.pose.needsUpdate = b.o.instanceMatrix.needsUpdate = true;
  }
}
const flotte = [];
async function navire([nom, chemin, depart, vitesse], vagues) {
  if (!registre[nom]) return;
  const f = await forme(nom), g = new T.Group(), coque = new T.Mesh(f.g, matiereDe(f, { mobile: true })); coque.scale.setScalar(METRE); coque.frustumCulled = false; g.add(coque); scene.add(g); masses.push({ m: g, r: Math.hypot(...f.r.max.map((v, i) => Math.max(Math.abs(v), Math.abs(f.r.min[i])))) * METRE * 1.6 });
  const l = (f.r.max[2] - f.r.min[2]) * METRE, w = Math.min(l * 0.42, (f.r.max[0] - f.r.min[0]) * METRE);
  const e = new T.Mesh(plan, decalque(matiere({ uniforms: { vagues: { value: vagues } }, vertexShader: 'varying vec2 t; varying vec3 p; void main(){ t = vec2(uv.x * 2. - 1., 1. - uv.y); vec4 w = modelMatrix * vec4(position, 1.); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `${BRUME} uniform sampler2D vagues; varying vec2 t; varying vec3 p; void main(){
      float d = 1. - t.y, n = texture2D(vagues, vec2(t.x * .8, d * 1.6 - temps * .16)).r + texture2D(vagues, p.xz * .35).g - .55; float x = abs(t.x);
      float v = d - .06; float bras = smoothstep(.09, 0., abs(x - .10 - v * .92)) * smoothstep(0., .05, v) * (1. - d) * (1. - d) * 1.15; float dos = .55 * smoothstep(.20 + d * .16, 0., x) * smoothstep(.42, .58, d) * (1. - smoothstep(.55, 1., d));
      float a = clamp((bras + dos) * (.30 + n * 1.6), 0., .7); gl_FragColor = vec4(brume(vec3(.93, .98, 1.), p), a); }` }), 2));
  e.scale.set(w * 2.1, 1, l * 2.3); e.position.set(0, 0.03, -l * 0.62); e.renderOrder = 2; g.add(e); flotte.push({ g, coque, chemin: CHEMINS[chemin], depart, vitesse, l });
}
function navigue(t) {
  for (const n of flotte) { const d = n.depart + t * n.vitesse, [x, z, dx, dz] = n.chemin.en(d), a = Math.atan2(dx, dz); n.g.position.set(x, 0, z); n.g.rotation.y = a; n.coque.rotation.set(Math.sin(t * 1.1 + n.l) * 0.02, 0, Math.sin(t * 0.8) * 0.035); n.coque.position.y = Math.sin(t * 0.9 + n.l) * 0.03; }
}

// --- La caméra : une cible au sol, un tour, une inclinaison, une distance ---------------------------------------
const vue = { x: 19.5, z: 22.5, az: 0.5, el: 0.62, d: 38 }, but = { ...vue }, EL = [0.16, 1.54];
const borne = () => { but.x = Math.max(0, Math.min(COTE, but.x)); but.z = Math.max(-3, Math.min(COTE, but.z)); but.el = Math.max(EL[0], Math.min(EL[1], but.el)); but.d = Math.max(7, Math.min(74, but.d)); };
let auto = !matchMedia('(prefers-reduced-motion: reduce)').matches;
const tour = (v) => { auto = v; $('tour').setAttribute('aria-pressed', v); }; tour(auto);
function cadre() {
  const h = hauteur(vue.x, vue.z) + 0.8, c = Math.cos(vue.el); commun.cible.value.set(vue.x, h, vue.z);
  camera.position.set(vue.x + Math.sin(vue.az) * c * vue.d, h + Math.sin(vue.el) * vue.d, vue.z + Math.cos(vue.az) * c * vue.d);
  camera.position.y = Math.max(camera.position.y, hauteur(camera.position.x, camera.position.z) + 0.7); camera.lookAt(vue.x, h, vue.z);
}
const doigts = new Map(); let avant = null;
const pousse = (dx, dy) => { const k = (2 * vue.d * Math.tan((camera.fov * Math.PI) / 360)) / innerHeight, s = Math.sin(vue.az), c = Math.cos(vue.az), a = -dx * k, b = (-dy * k) / Math.max(0.35, Math.sin(vue.el)); but.x += a * c + b * s; but.z += -a * s + b * c; borne(); };
const releve = () => { const [a, b] = [...doigts.values()]; return b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, l: Math.hypot(a.x - b.x, a.y - b.y), r: Math.atan2(b.y - a.y, b.x - a.x) } : { ...a }; };
toile.addEventListener('pointerdown', (e) => { toile.setPointerCapture(e.pointerId); doigts.set(e.pointerId, { x: e.clientX, y: e.clientY, tourne: e.button === 2 || e.shiftKey }); avant = releve(); tour(false); });
toile.addEventListener('pointermove', (e) => {
  const q = doigts.get(e.pointerId); if (!q) return; q.x = e.clientX; q.y = e.clientY; const m = releve();
  if (doigts.size >= 2) {
    let r = m.r - avant.r; r = Math.atan2(Math.sin(r), Math.cos(r)); but.az += r - (m.x - avant.x) * 0.0045; but.el += (m.y - avant.y) * 0.0055; if (m.l > 20 && avant.l > 20) but.d *= avant.l / m.l;
  } else if (q.tourne) { but.az -= (m.x - avant.x) * 0.006; but.el += (m.y - avant.y) * 0.006; } else pousse(m.x - avant.x, m.y - avant.y);
  borne(); avant = m;
});
for (const n of ['pointerup', 'pointercancel']) toile.addEventListener(n, (e) => { doigts.delete(e.pointerId); avant = doigts.size ? releve() : null; });
toile.addEventListener('wheel', (e) => { e.preventDefault(); tour(false); but.d *= Math.exp(e.deltaY * 0.0012); borne(); }, { passive: false });
toile.addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('gesturestart', (e) => e.preventDefault());
const pres = (a) => a + Math.round((vue.az - a) / (2 * Math.PI)) * 2 * Math.PI;   // le plus court chemin
const va = (o) => { tour(false); Object.assign(but, o); borne(); };
$('jeu').onclick = () => va({ az: pres(0), el: (40 * Math.PI) / 180 }); $('haut').onclick = () => va({ el: 1.5 }); $('sol').onclick = () => va({ el: 0.2, d: Math.min(but.d, 24) });
$('gauche').onclick = () => va({ az: but.az - Math.PI / 4 }); $('droite').onclick = () => va({ az: but.az + Math.PI / 4 }); $('tour').onclick = () => tour(!auto);
addEventListener('keydown', (e) => { const k = { ArrowLeft: () => pousse(60, 0), ArrowRight: () => pousse(-60, 0), ArrowUp: () => pousse(0, 60), ArrowDown: () => pousse(0, -60), q: () => { but.az -= 0.2; }, d: () => { but.az += 0.2; }, z: () => { but.el += 0.1; }, s: () => { but.el -= 0.1; } }[e.key]; if (k && e.target === document.body) { tour(false); k(); borne(); } });
function taille() { rendu.setPixelRatio(densite); rendu.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.fov = camera.aspect < 1 ? 40 : 30; camera.updateProjectionMatrix(); }
addEventListener('resize', taille); taille();

// --- En route --------------------------------------------------------------------------------------------------
let tours = 0, dernier = 0, temps = 0, images_ = 0, depuis = 0, lentes = 0;
function boucle(t) {
  const dt = Math.min(0.1, (t - dernier) / 1000 || 0); dernier = t; temps += dt; commun.temps.value = temps;
  if (auto) but.az += dt * 0.13;
  const k = 1 - Math.exp(-dt * 9); for (const c of ['x', 'z', 'az', 'el', 'd']) vue[c] += (but[c] - vue[c]) * k;
  cadre(); if (tours++ % 3 === 0) trie(); marche(temps, vue.az); navigue(temps); rendu.render(scene, camera);
  images_++; if (t - depuis > 700) {
    const f = Math.round((images_ * 1000) / (t - depuis)); $('fluide').textContent = `${f} images/s`; images_ = 0; depuis = t;
    // Un téléphone à la peine : une image un peu moins fine, puis des arbres plus simples, mais des mouvements fluides.
    lentes = f < 45 ? lentes + (f < 28 ? 2 : 1) : 0;
    if (lentes >= 2 && tours > 30) { lentes = 0; if (densite > 1.05) { densite = Math.max(1, densite - 0.35); taille(); } else if (finesse > 6) finesse -= 4; }
  }
  requestAnimationFrame(boucle);
}
(async () => {
  registre = await json('m/modeles.json'); attendu = registre.poids || 12e6; avance(); const carte = await json('carte.json'); eau = carte.eau; const vagues = bruit();
  const texture = await image('sol.webp', { miroir: true }); texture.anisotropy = 8; scene.add(voute(), sol(texture, masqueEau(), vagues));
  await Promise.all([...BATIMENTS.filter((b) => registre[b[0]]).map(batiment), foret(carte.res), troupes(), ...NAVIRES.map((n) => navire(n, vagues))]);
  window.__vue = { vue, but, scene, rendu, tour }; $('attente').classList.add('fini'); requestAnimationFrame(boucle);
})().catch((e) => { $('attente').querySelector('b').textContent = 'La scène n’a pas pu se charger'; $('recu').textContent = e.message; });
