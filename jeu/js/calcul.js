// ---------------------------------------------------------------------------
// Les fonctions de calcul de la simulation, les mêmes sur tous les appareils.
//
// Deux téléphones qui jouent la même partie refont chacun tous ses calculs
// (js/ordres.js). Or la norme de JavaScript ne garantit au dernier chiffre près
// que les quatre opérations, la racine carrée et les arrondis : `Math.sin`,
// `Math.atan2`, `Math.hypot`, `Math.pow`… rendent d'un moteur à l'autre des
// valeurs qui diffèrent d'un rien — et ce rien, au bout de quelques minutes,
// fait deux parties différentes.
//
// Rien de ce qui fait avancer le monde ne les appelle donc : tout passe par ce
// module, écrit en opérations de base. Les polynômes sont ceux de fdlibm (Sun
// Microsystems, 1993, libre de droits), que la plupart des moteurs emploient :
// à l'œil, et presque toujours au dernier chiffre, rien ne change en solo.
//
// La règle est tenue par test/determinisme.test.js : il empoisonne `Math.*`
// pendant une partie, et cherche `**`, qui a le même défaut, dans les fichiers
// de la simulation. Le dessin, lui, garde les fonctions du moteur.
// ---------------------------------------------------------------------------

const { abs, sqrt, floor } = Math;   // (ceux-là sont exacts partout)

// Un nombre et ses deux moitiés de 32 bits. (Tous les appareils du jeu rangent l'octet faible d'abord ; on le vérifie quand même.)
const reel = new Float64Array(1), mots = new Int32Array(reel.buffer);
reel[0] = 1;
const HAUT = mots[1] === 0x3ff00000 ? 1 : 0, BAS = 1 - HAUT;
/** Le même nombre, sa moitié basse à zéro. */
const tronque = (x) => { reel[0] = x; mots[BAS] = 0; return reel[0]; };
const motHaut = (x) => { reel[0] = x; return mots[HAUT]; };

export const carre = (x) => x * x;

/** La longueur du vecteur (x, y). */
export function hypot(x, y) {
  // (Ramenée à son plus grand côté : la recette de V8, donc les mêmes parties qu'avant dans l'application et sous Chrome.)
  const a = abs(x), b = abs(y), m = a > b ? a : b;
  if (a === Infinity || b === Infinity) return Infinity;
  if (!(m > 0)) return a !== a || b !== b ? NaN : 0;
  const p = a / m, q = b / m;
  return sqrt(p * p + q * q) * m;
}

// --- Sinus et cosinus -----------------------------------------------------------

const S1 = -1.66666666666666324348e-01, S2 = 8.33333333332248946124e-03, S3 = -1.98412698298579493134e-04,
  S4 = 2.75573137070700676789e-06, S5 = -2.50507602534068634195e-08, S6 = 1.58969099521155010221e-10;
const C1 = 4.16666666666666019037e-02, C2 = -1.38888888888741095749e-03, C3 = 2.48015872894767294178e-05,
  C4 = -2.75573143513906633035e-07, C5 = 2.08757232129817482790e-09, C6 = -1.13596475577881948265e-11;

function noyauSin(x, y, reste) {
  if (abs(x) < 7.450580596923828e-09) return x;
  const z = x * x, v = z * x, r = S2 + z * (S3 + z * (S4 + z * (S5 + z * S6)));
  return reste ? x - ((z * (0.5 * y - v * r) - y) - v * S1) : x + v * (S1 + z * r);
}

function noyauCos(x, y) {
  const ix = motHaut(x) & 0x7fffffff;
  if (ix < 0x3e400000) return 1;
  const z = x * x, r = z * (C1 + z * (C2 + z * (C3 + z * (C4 + z * (C5 + z * C6)))));
  if (ix < 0x3fd33333) return 1 - (0.5 * z - (z * r - x * y));
  let qx = 0.28125;
  if (ix <= 0x3fe90000) { reel[0] = 0; mots[HAUT] = ix - 0x00200000; qx = reel[0]; }
  const iz = 0.5 * z - qx, a = 1 - qx;
  return a - (iz - (z * r - x * y));
}

const DEUX_SUR_PI = 6.36619772367581382433e-01;
const P1 = 1.57079632673412561417e+00, P1T = 6.07710050650619224932e-11, P2 = 6.07710050630396597660e-11, P2T = 2.02226624879595063154e-21,
  P3 = 2.02226624871116645580e-21, P3T = 8.47842766036889956997e-32;
const QUART = 0.785398163397448309616;
let y0 = 0, y1 = 0;   // l'angle ramené autour de zéro, et ce que son arrondi a perdu

/** Ramène un angle entre −π/4 et π/4, et rend le nombre de quarts de tour ôtés. (Les angles du jeu font quelques tours, jamais des millions.) */
function reduire(x) {
  const t = abs(x), hx = motHaut(x), ix = hx & 0x7fffffff;
  let n, fn, r, w;
  if (ix < 0x4002d97c) {   // moins de trois quarts de tour : une soustraction suffit
    n = 1; fn = 1;
    r = t - P1;
    if (ix !== 0x3ff921fb) { y0 = r - P1T; y1 = (r - y0) - P1T; } else { r -= P2; y0 = r - P2T; y1 = (r - y0) - P2T; }
    if (hx < 0) { y0 = -y0; y1 = -y1; return -1; }
    return 1;
  }
  n = floor(t * DEUX_SUR_PI + 0.5); fn = n;
  r = t - fn * P1; w = fn * P1T;
  const j = ix >> 20;
  y0 = r - w;
  if (j - ((motHaut(y0) >> 20) & 0x7ff) > 16) {
    let u = r;
    w = fn * P2; r = u - w; w = fn * P2T - ((u - r) - w);
    y0 = r - w;
    if (j - ((motHaut(y0) >> 20) & 0x7ff) > 49) {
      u = r;
      w = fn * P3; r = u - w; w = fn * P3T - ((u - r) - w);
      y0 = r - w;
    }
  }
  y1 = (r - y0) - w;
  if (hx < 0) { y0 = -y0; y1 = -y1; return -n; }
  return n;
}

export function sin(x) {
  if (!(abs(x) < Infinity)) return NaN;
  if (abs(x) <= QUART) return noyauSin(x, 0, false);
  switch (reduire(x) & 3) {
    case 0: return noyauSin(y0, y1, true);
    case 1: return noyauCos(y0, y1);
    case 2: return -noyauSin(y0, y1, true);
    default: return -noyauCos(y0, y1);
  }
}

export function cos(x) {
  if (!(abs(x) < Infinity)) return NaN;
  if (abs(x) <= QUART) return noyauCos(x, 0);
  switch (reduire(x) & 3) {
    case 0: return noyauCos(y0, y1);
    case 1: return -noyauSin(y0, y1, true);
    case 2: return -noyauCos(y0, y1);
    default: return noyauSin(y0, y1, true);
  }
}

// --- L'angle d'un vecteur ---------------------------------------------------------

const AT_HAUT = [4.63647609000806093515e-01, 7.85398163397448278999e-01, 9.82793723247329054082e-01, 1.57079632679489655800e+00];
const AT_BAS = [2.26987774529616870924e-17, 3.06161699786838301793e-17, 1.39033110312309984516e-17, 6.12323399573676603587e-17];
const A0 = 3.33333333333329318027e-01, A1 = -1.99999999998764832476e-01, A2 = 1.42857142725034663711e-01, A3 = -1.11111104054623557880e-01,
  A4 = 9.09088713343650656196e-02, A5 = -7.69187620504482999495e-02, A6 = 6.66107313738753120669e-02, A7 = -5.83357013379057348645e-02,
  A8 = 4.97687799461593236017e-02, A9 = -3.65315727442169155270e-02, A10 = 1.62858201153657823623e-02;

/** (Pour un nombre positif : atan2 n'en demande pas d'autre.) */
function atan(x) {
  if (x !== x) return x;
  if (x >= 73786976294838206464) return AT_HAUT[3] + AT_BAS[3];
  let id = -1;
  if (x < 0.4375) { if (x < 7.450580596923828e-09) return x; }
  else if (x < 0.6875) { id = 0; x = (2 * x - 1) / (2 + x); }
  else if (x < 1.1875) { id = 1; x = (x - 1) / (x + 1); }
  else if (x < 2.4375) { id = 2; x = (x - 1.5) / (1 + 1.5 * x); }
  else { id = 3; x = -1 / x; }
  const z = x * x, w = z * z;
  const s1 = z * (A0 + w * (A2 + w * (A4 + w * (A6 + w * (A8 + w * A10)))));
  const s2 = w * (A1 + w * (A3 + w * (A5 + w * (A7 + w * A9))));
  if (id < 0) return x - x * (s1 + s2);
  return AT_HAUT[id] - ((x * (s1 + s2) - AT_BAS[id]) - x);
}

const PI = 3.1415926535897931160e+00, PI_BAS = 1.2246467991473531772e-16;

export function atan2(y, x) {
  if (x !== x || y !== y) return NaN;
  const neg = x < 0 || (x === 0 && 1 / x < 0), sousZero = y < 0 || (y === 0 && 1 / y < 0);
  if (y === 0) return neg ? (sousZero ? -PI : PI) : y;
  if (x === 0) return sousZero ? -PI / 2 : PI / 2;
  if (abs(x) === Infinity || abs(y) === Infinity) {
    const a = abs(x) === abs(y) ? (neg ? 3 * PI / 4 : PI / 4) : abs(y) === Infinity ? PI / 2 : neg ? PI : 0;
    return sousZero ? -a : a;
  }
  const k = (((motHaut(y) & 0x7fffffff) - (motHaut(x) & 0x7fffffff)) >> 20);
  if (x === 1) { const a = atan(abs(y)); return sousZero ? -a : a; }
  const z = k > 60 ? PI / 2 + 0.5 * PI_BAS : neg && k < -60 ? 0 : atan(abs(y / x));
  if (!neg) return sousZero ? -z : z;
  return sousZero ? (z - PI_BAS) - PI : PI - (z - PI_BAS);
}

// --- La puissance -------------------------------------------------------------------

const L1 = 5.99999999999994648725e-01, L2 = 4.28571428578550184252e-01, L3 = 3.33333329818377432918e-01, L4 = 2.72728123808534006489e-01,
  L5 = 2.30660745775561754067e-01, L6 = 2.06975017800338417784e-01;
const E1 = 1.66666666666666019037e-01, E2 = -2.77777777770155933842e-03, E3 = 6.61375632143793436117e-05, E4 = -1.65339022054652515390e-06, E5 = 4.13813679705723846039e-08;
const LG2 = 6.93147180559945286227e-01, LG2_HAUT = 6.93147182464599609375e-01, LG2_BAS = -1.90465429995776804525e-09;
const CP = 9.61796693925975554329e-01, CP_HAUT = 9.61796700954437255859e-01, CP_BAS = -7.02846165095275826516e-09;
const DP_HAUT = [0, 5.84962487220764160156e-01], DP_BAS = [0, 1.35003920212974897128e-08], BP = [1, 1.5];

/** x à la puissance y, pour x > 0 fini et un résultat ordinaire : la simulation n'élève que des comptes d'ouvriers. */
export function pow(x, y) {
  if (y === 0 || x === 1) return 1;
  if (!(x > 0) || !(x < 1e100) || !(abs(y) < 300)) return NaN;
  // Le logarithme de x en base deux, en deux morceaux : t1 + t2.
  let hx = motHaut(x), n = (hx >> 20) - 0x3ff;
  const j = hx & 0x000fffff;
  let ix = j | 0x3ff00000, k;
  if (j <= 0x3988E) k = 0; else if (j < 0xBB67A) k = 1; else { k = 0; n += 1; ix -= 0x00100000; }
  reel[0] = x; mots[HAUT] = ix;
  const ax = reel[0];
  let u = ax - BP[k], v = 1 / (ax + BP[k]);
  const ss = u * v, sh = tronque(ss);
  reel[0] = 0; mots[HAUT] = ((ix >> 1) | 0x20000000) + 0x00080000 + (k << 18);
  let th = reel[0], tl = ax - (th - BP[k]);
  const sl = v * ((u - sh * th) - sh * tl);
  let s2 = ss * ss, r = s2 * s2 * (L1 + s2 * (L2 + s2 * (L3 + s2 * (L4 + s2 * (L5 + s2 * L6)))));
  r += sl * (sh + ss);
  s2 = sh * sh;
  th = tronque(3 + s2 + r); tl = r - ((th - 3) - s2);
  u = sh * th; v = sl * th + tl * ss;
  let ph = tronque(u + v), pl = v - (ph - u);
  const zh = CP_HAUT * ph, zl = CP_BAS * ph + pl * CP + DP_BAS[k], t = n;
  const t1 = tronque(((zh + zl) + DP_HAUT[k]) + t), t2 = zl - (((t1 - t) - DP_HAUT[k]) - zh);
  // Multiplié par y…
  const yh = tronque(y);
  pl = (y - yh) * t1 + y * t2; ph = yh * t1;
  let z = pl + ph;
  if (!(abs(z) < 1000)) return NaN;
  // … puis deux élevé à cela.
  let p = 0;
  if (abs(z) > 0.5) { p = z < 0 ? -floor(-z + 0.5) : floor(z + 0.5); ph -= p; }
  const tt = tronque(pl + ph);
  u = tt * LG2_HAUT; v = (pl - (tt - ph)) * LG2 + tt * LG2_BAS;
  z = u + v;
  const w = v - (z - u), q = z * z, c = z - q * (E1 + q * (E2 + q * (E3 + q * (E4 + q * E5))));
  r = (z * c) / (c - 2) - (w + z * w);
  z = 1 - (r - z);
  reel[0] = z; mots[HAUT] += p << 20;
  hx = 0;
  return reel[0];
}
