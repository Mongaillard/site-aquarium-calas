// ---------------------------------------------------------------------------
// Une troupe en vrai modèle 3D, dessinée en direct : la fiche qu'on fait
// tourner du doigt (js/tournette.js).
//
// L'atelier (atelier-blender/scripts/modele3d.py) a tout préparé : les formes
// allégées, l'image des couleurs, celle du relief (dans le repère du modèle :
// il ne bouge pas), celle des matières (rouge : creux ; vert : rugosité ; bleu :
// métal), et chaque poil par quatre points. Ici on pose les mêmes lumières qu'au
// studio, leurs ombres, et l'on dessine chaque poil en un ruban tourné vers l'œil.
// ---------------------------------------------------------------------------

import * as T from './vendor/trois-fiche.min.js';

// La même pellicule qu'à l'atelier : contrastes un peu montés, couleurs tenues.
T.ShaderChunk.tonemapping_pars_fragment = T.ShaderChunk.tonemapping_pars_fragment.replace('color = agxDefaultContrastApprox( color );',
  'color = agxDefaultContrastApprox( color ); color = pow( max( color, vec3( 0.0 ) ), vec3( 1.22 ) ); { float l_ = dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ); color = l_ + 1.12 * ( color - l_ ); }');

const RECUL = 6.2, OUVERTURE = 2 * Math.atan(12 / ((24 * RECUL) / 2.34)), LARGE = 1.87;   // l'œil du studio : à 6,2 m, 1,87 m de large au moins
// [où, vers quoi, largeur, hauteur, puissance, couleur, la part que donne la lampe qui porte ombre]
const LUMIERES = [
  [[-2.2, 3.0, 2.5], [0, 1.15, 0], 1.3, 1.6, 215, [1, 0.89, 0.76], 0.72],
  [[3.0, 1.5, 2.4], [0, 1.0, 0], 2.2, 2.4, 46, [0.74, 0.86, 1], 0],
  [[-2.2, 2.4, -2.3], [0, 1.2, 0], 0.7, 2.2, 230, [0.66, 0.82, 1], 0.6],
  [[2.3, 2.2, -2.0], [0, 1.2, 0], 0.6, 2.2, 260, [1, 0.8, 0.56], 0.6],
];

/** Défait le paquet de l'atelier (modele3d_monte.py) : des écarts entre voisins, octets de même rang ensemble. */
export async function deplier(d) {
  const brut = atob(d.f), serre = new Uint8Array(brut.length);
  for (let i = 0; i < brut.length; i++) serre[i] = brut.charCodeAt(i);
  const z = new Uint8Array(await new Response(new Blob([serre]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  let ou = 0;
  const paquet = (n, k, C) => {
    const r = new C(n * k), t = r.BYTES_PER_ELEMENT;
    for (let j = 0; j < k; j++) {
      let v = 0;
      for (let i = 0; i < n; i++) { let q = z[ou + i]; if (t === 2) q |= z[ou + n + i] << 8; v += q & 1 ? -((q + 1) >> 1) : q >> 1; r[i * k + j] = v; }
      ou += n * t;
    }
    return r;
  };
  const m = d.triangles * 3, v = paquet(d.sommets, 5, Uint16Array), ix = new Uint32Array(m);
  for (let i = 0, haut = 0; i < m; i++) { const q = haut - (z[ou + i] | (z[ou + m + i] << 8) | (z[ou + 2 * m + i] << 16)); ix[i] = q; if (q === haut) haut++; }
  ou += m * 3;
  const nb = d.brins, points = new Uint16Array(nb * 12);
  if (!nb) return { ...d, f: '', v, ix };
  const racines = paquet(nb, 3, Uint16Array);
  for (let i = 0; i < nb; i++) for (let a = 0; a < 3; a++) {
    let q = racines[i * 3 + a]; points[i * 12 + a] = q;
    for (let j = 0; j < 3; j++) { q += ((z[ou + (j * 3 + a) * nb + i] << 24) >> 24) * d.pas; points[i * 12 + j * 3 + 3 + a] = Math.max(0, Math.min(65535, q)); }
  }
  ou += nb * 9;
  const dehors = new Int8Array(paquet(nb, 3, Uint8Array).buffer), teintes = paquet(nb, 6, Uint8Array), gros = z.slice(ou, ou + nb);
  return { ...d, f: '', v, ix, points, dehors, teintes, gros };
}

/** Les boîtes à lumière du studio : leur reflet partout (l'entourage), et des lampes pour les ombres. */
function eclairer(rendu, scene, finesse) {
  const studio = new T.Scene(), lampes = [], sol = new T.Vector3(0, 1.1, 0), jeter = [];
  const ciel = new T.Mesh(new T.SphereGeometry(40, 32, 24), new T.ShaderMaterial({
    side: T.BackSide,
    vertexShader: 'varying vec3 p; void main(){ p = normalize( position ); gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }',
    fragmentShader: 'varying vec3 p; void main(){ float u = clamp( ( p.y * .5 + .1 ) / .45, 0., 1. ); gl_FragColor = vec4( mix( vec3( .020, .018, .016 ), vec3( .36, .44, .56 ), u ) * .55, 1. ); }',
  }));
  studio.add(ciel); jeter.push(ciel);
  for (const [lieu, vers, l, h, puissance, couleur, part] of LUMIERES) {
    const eclat = puissance / (Math.PI * l * h), but = new T.Vector3(...vers), boite = new T.Mesh(new T.PlaneGeometry(l, h), new T.MeshBasicMaterial({ color: new T.Color(...couleur).multiplyScalar(eclat * (1 - part)), side: T.DoubleSide }));
    boite.position.set(...lieu).sub(sol); boite.lookAt(but.clone().sub(sol)); studio.add(boite); jeter.push(boite);
    if (!part) continue;
    const d = new T.Vector3(...lieu).distanceTo(but), lampe = new T.DirectionalLight(new T.Color(...couleur), ((eclat * l * h) / (d * d)) * part);
    lampe.position.set(...lieu); lampe.target.position.copy(but); lampe.castShadow = true;
    lampe.shadow.mapSize.set(finesse, finesse); Object.assign(lampe.shadow.camera, { left: -1.15, right: 1.15, top: 1.35, bottom: -1.35, near: 0.5, far: 8 });
    lampe.shadow.radius = 5; lampe.shadow.bias = -0.0006; lampe.shadow.normalBias = 0.006; lampe.shadow.autoUpdate = false;
    scene.add(lampe, lampe.target); lampes.push(lampe);
  }
  const g = new T.PMREMGenerator(rendu); scene.environment = g.fromScene(studio, 0, 0.1, 100).texture; g.dispose();
  for (const o of jeter) { o.geometry.dispose(); o.material.dispose(); }
  return lampes;
}

// Un brin : la courbe qui passe par ses quatre points, large de la grosseur du poil, effilée vers la pointe, sombre à la racine.
const BRIN = `
  attribute vec3 p0, p1, p2, p3; attribute vec4 dehors, racine, pointe; uniform vec3 uBas; uniform float uCote, uGros; varying vec3 vPoil;
  void brin( out vec3 lieu, out vec3 nor ){
    float t = position.y, s = 1. - t; vec3 k1 = ( -5. * p0 + 18. * p1 - 9. * p2 + 2. * p3 ) / 6., k2 = ( 2. * p0 - 9. * p1 + 18. * p2 - 5. * p3 ) / 6.;
    vec3 q = p0 * s * s * s + k1 * 3. * t * s * s + k2 * 3. * t * t * s + p3 * t * t * t;
    vec3 tg = normalize( 3. * s * s * ( k1 - p0 ) + 6. * t * s * ( k2 - k1 ) + 3. * t * t * ( p3 - k2 ) + vec3( 1e-6 ) );
    lieu = q * uCote + uBas; mat4 inv = inverse( modelViewMatrix ); vec3 oeil = isOrthographic ? lieu + ( inv * vec4( 0., 0., 1., 0. ) ).xyz : ( inv * vec4( 0., 0., 0., 1. ) ).xyz;
    vec3 cote = normalize( cross( tg, normalize( oeil - lieu ) ) ); float r = racine.w * 255. * 2e-5;
    lieu += cote * position.x * r * uGros * ( 1. - .88 * t * t );
    nor = normalize( normalize( cross( cote, tg ) ) * .55 + cote * position.x * .65 + normalize( dehors.xyz ) * .75 );
    bool fin = r < .0006; float ombre = fin ? mix( .55, 1., smoothstep( 0., .5, t ) ) : mix( .04, 1., smoothstep( .1, .9, t ) );
    vPoil = pow( mix( racine.rgb * racine.rgb * ombre, pointe.rgb * pointe.rgb, t * t ), vec3( 1.18 ) ) * ( fin ? .66 : .74 );
  }`;

/** Les poils. `un` : un sur tant, plus épais et sans couleur (il ne fait que de l'ombre). */
function poils(d, un = 1) {
  const n = Math.floor(d.brins / un), etages = un > 1 ? 3 : 5, g = new T.InstancedBufferGeometry(), P = new Uint16Array(n * 16), N = new Int8Array(n * 4), R = new Uint8Array(n * 4), Q = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    const k = i * un;
    for (let a = 0; a < 3; a++) { for (let j = 0; j < 4; j++) P[i * 16 + j * 4 + a] = d.points[k * 12 + j * 3 + a]; N[i * 4 + a] = d.dehors[k * 3 + a]; R[i * 4 + a] = d.teintes[k * 6 + a]; Q[i * 4 + a] = d.teintes[k * 6 + 3 + a]; }
    R[i * 4 + 3] = d.gros[k];
  }
  const lot = new T.InstancedInterleavedBuffer(P, 16, 1), v = [], ix = [];
  for (let j = 0; j < 4; j++) g.setAttribute(`p${j}`, new T.InterleavedBufferAttribute(lot, 3, j * 4, true));
  g.setAttribute('dehors', new T.InstancedBufferAttribute(N, 4, true)); g.setAttribute('racine', new T.InstancedBufferAttribute(R, 4, true)); g.setAttribute('pointe', new T.InstancedBufferAttribute(Q, 4, true));
  for (let r = 0; r < etages; r++) v.push(-1, r / (etages - 1), 0, 1, r / (etages - 1), 0);
  for (let r = 0; r < etages - 1; r++) ix.push(r * 2, r * 2 + 1, r * 2 + 2, r * 2 + 1, r * 2 + 3, r * 2 + 2);
  g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.instanceCount = n;
  const seul = 'vec3 lieu_, nor_; brin( lieu_, nor_ ); vec3 transformed = lieu_;';
  const greffer = (m, eclaire) => {
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { uBas: { value: new T.Vector3(...d.bas) }, uCote: { value: d.cote }, uGros: { value: un > 1 ? 2.2 : 1 } });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${BRIN}`).replace('#include <begin_vertex>', eclaire ? 'vec3 transformed = lieu_;' : seul);
      if (!eclaire) return;
      s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 lieu_, nor_; brin( lieu_, nor_ ); vec3 objectNormal = nor_;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPoil;').replace('#include <color_fragment>', 'diffuseColor.rgb *= vPoil;');
    };
    m.customProgramCacheKey = () => (eclaire ? 'poil' : 'ombre-de-poil'); return m;
  };
  const o = new T.Mesh(g, un > 1 ? greffer(new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false })) : greffer(new T.MeshStandardMaterial({ roughness: 0.52, side: T.DoubleSide, envMapIntensity: 0.8 }), true));
  o.frustumCulled = false;
  if (un > 1) { o.customDepthMaterial = greffer(new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, side: T.DoubleSide })); o.castShadow = true; o.renderOrder = -1; } else o.receiveShadow = true;
  return o;
}

function corps(d, images) {
  const n = d.sommets, pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), g = new T.BufferGeometry(), [couleur, relief, matiere] = images;
  for (let i = 0; i < n; i++) { for (let a = 0; a < 3; a++) pos[i * 3 + a] = (d.v[i * 5 + a] / 65535) * d.cote + d.bas[a]; uv[i * 2] = d.v[i * 5 + 3] / 65535; uv[i * 2 + 1] = d.v[i * 5 + 4] / 65535; }
  g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(new T.BufferAttribute(d.ix, 1)); g.computeVertexNormals();
  const m = new T.MeshStandardMaterial({ map: couleur, normalMap: relief, normalMapType: T.ObjectSpaceNormalMap, roughnessMap: matiere, metalnessMap: matiere, aoMap: matiere, roughness: 1, metalness: 1, side: T.DoubleSide, shadowSide: T.DoubleSide });
  // Vues de loin, les bosses d'une cotte de mailles se confondent : leur éclat s'étale au lieu de scintiller.
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      { float l_ = min( length( texture2D( normalMap, vNormalMapUv ).xyz * 2. - 1. ), .9995 ), k_ = l_ * ( 3. - l_ * l_ ) / ( 1. - l_ * l_ ), a_ = roughnessFactor * roughnessFactor; roughnessFactor = sqrt( sqrt( min( 1., a_ * a_ + 1. / k_ ) ) ); }`);
  };
  const o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o;
}

/**
 * Monte la troupe sur `toile`. `donnees` : son fichier de formes ; `images` : ses trois images (couleur, relief, matière), déjà décodées.
 * Lève une erreur si le téléphone ne sait pas dessiner en 3D.
 */
export async function monterTroupe(toile, donnees, images) {
  const d = await deplier(donnees), rendu = new T.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' });
  rendu.toneMapping = T.AgXToneMapping; rendu.shadowMap.enabled = true; rendu.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(), lampes = eclairer(rendu, scene, 2048), oeil = new T.PerspectiveCamera(30, 1, 0.3, 30), pivot = new T.Group(), debout = new T.Group();
  const textures = images.map((image, i) => { const t = new T.Texture(image); if (!i) t.colorSpace = T.SRGBColorSpace; t.anisotropy = Math.min(8, rendu.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t; });
  debout.rotation.x = -Math.PI / 2; pivot.add(debout); scene.add(pivot); debout.add(corps(d, textures));
  if (d.brins) debout.add(poils(d), poils(d, 3));
  let ombres = null, tour = 0, dernier = 0, vus = 0, lents = 0, finesse = 2.5;

  return {
    toile,
    /** `angle` : la troupe tourne ; `haut` : l'œil monte (en radians) ; `pres` : de 1 à 7 ; `dx`, `dy` : le décalage à l'écran, une fois agrandie. */
    dessiner({ angle = 0, haut = 0.122, pres = 1, dx = 0, dy = 0 }) {
      const w = toile.clientWidth, h = toile.clientHeight, t = performance.now(), dt = t - dernier; dernier = t;
      if (!w || !h || rendu.getContext().isContextLost()) return;
      // Un téléphone qui peine dessine un peu moins fin, et reste fluide.
      if (dt < 120) { vus++; if (dt > 26) lents++; if (vus >= 30) { if (lents > 15) finesse = Math.max(1.25, finesse - 0.5); vus = lents = 0; } }
      const dpr = Math.min(devicePixelRatio || 1, finesse);
      if (toile.width !== Math.floor(w * dpr) || toile.height !== Math.floor(h * dpr)) { rendu.setPixelRatio(dpr); rendu.setSize(w, h, false); }
      oeil.aspect = w / h; let f = OUVERTURE; if (Math.tan(f / 2) * RECUL * 2 * oeil.aspect < LARGE) f = 2 * Math.atan(LARGE / oeil.aspect / RECUL / 2);
      oeil.fov = (f * 180) / Math.PI; oeil.zoom = pres; oeil.setViewOffset(w, h, -dx, -dy, w, h);
      oeil.position.set(0, 0.9 + Math.sin(haut) * RECUL, Math.cos(haut) * RECUL); oeil.lookAt(0, 0.9, 0); pivot.rotation.y = angle;
      // Les ombres suivent la troupe : celle de la grande lampe à chaque image, celles des deux autres à tour de rôle.
      if (ombres !== angle) { const toutes = ombres === null; tour++; lampes.forEach((l, i) => { if (toutes || !i || tour % 2 === i - 1) l.shadow.needsUpdate = true; }); ombres = angle; }
      rendu.render(scene, oeil);
    },
    ranger() {
      scene.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); o.customDepthMaterial?.dispose(); o.shadow?.dispose(); });
      for (const t of textures) t.dispose(); scene.environment.dispose(); rendu.dispose(); rendu.forceContextLoss();
    },
  };
}
