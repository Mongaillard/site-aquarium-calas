// ---------------------------------------------------------------------------
// L'ordinateur passe l'eau sur la glace (les Boréens : js/pouvoirs.js, js/glace.js).
//
// Aucun chemin à pied vers sa cible, la jauge pleine, et un bras d'eau assez étroit : sa vague se rassemble au bord, il
// gèle le passage, et elle traverse. Partout ailleurs, et quand la jauge n'est pas pleine, rien ne change : il prend la
// mer (js/ai-debarquement.js).
//
//   ia.gue : le passage en cours, ou null — { phase, x, y, ax, ay, cible, fin, troupes }.
//     'rive'  : on se rassemble en (ax, ay) ;   'glace' : le gel est lancé en (x, y), on attend qu'il prenne.
// Il est dans la sauvegarde, comme l'heure avant laquelle il ne cherche plus de passage (`ia.mer.sansGue`).
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { TERRAIN } from './map.js';
import { POUVOIRS } from './pouvoirs.js';
import { carteDeMer, casesDe, terreDe } from './ai-debarquement.js';
import { dist, dist2 } from './utils.js';
import { carre, hypot } from './calcul.js';

/** Ceux qu'il emmène sont au camp : à tant de cases du Centre-Ville au plus. Et il en faut tant. */
const AU_CAMP = 24, EQUIPAGE = 3;
/** On est « au bord » à moins de tant de cases du départ ; la part de la troupe qu'on y attend, et combien de secondes de plus que la marche. */
const AU_BORD = 4.5, PART_AU_BORD = 0.75, PATIENCE = 20;
/** Rien trouvé, ou un passage manqué : tant de secondes avant de chercher encore. */
const REVOIR = 30;

const milieu = (t) => (t + 0.5) * TILE;
const G = POUVOIRS.gel;

/** Cette vague passera-t-elle sur la glace ? Si oui, le passage est lancé. */
export function passerSurLaGlace(ia, vague, cible) {
  const { world, mer } = ia, tc = ia.townCenter;
  if (ia.gue || ia.debarquement || !tc || !carteDeMer(ia) || !world.pouvoirs.pret(ia.index, 'gel') || world.time < mer.sansGue) return false;
  const troupe = vague.filter((u) => !ia.auLoin.has(u.id) && dist2(u.x, u.y, tc.x, tc.y) <= carre(AU_CAMP * TILE));
  if (troupe.length < EQUIPAGE) return false;
  const lieu = lieuDuPassage(ia, troupe, cible);
  if (!lieu) { mer.sansGue = world.time + REVOIR; return false; }
  const marche = Math.max(...troupe.map((u) => dist(u.x, u.y, lieu.ax, lieu.ay) / u.speedPx()));
  ia.gue = { phase: 'rive', ...lieu, cible: cible.id, fin: world.time + marche * 1.5 + PATIENCE, troupes: troupe.map((u) => u.id) };
  world.formationMove(troupe, lieu.ax, lieu.ay, true);
  return true;
}

/**
 * Où geler : entre une rive de chez lui et une de la terre d'en face, là où la marche est la plus courte en tout — ou
 * null. Le gel couvre les deux rives, et la plus lente a le temps de passer avant qu'il craque.
 */
function lieuDuPassage(ia, troupe, cible) {
  const { map } = ia.world, { w, h, terrain } = map, ici = terreDe(map, casesDe(map, ia.townCenter));
  if (casesDe(map, cible).some((c) => ici[c] >= 0)) return null;   // (on y va à pied)
  const la = terreDe(map, casesDe(map, cible)), lente = Math.min(...troupe.map((u) => u.speedPx() / TILE));
  const large = Math.min(2 * G.rayon - 1.5, lente * (G.duree - G.craque - 2) - AU_BORD), r = Math.floor(large);
  const eau = (x, y) => map.inBounds(x, y) && terrain[y * w + x] === TERRAIN.WATER;
  const rive = (d, i, x, y) => d[i] >= 0 && (eau(x + 1, y) || eau(x - 1, y) || eau(x, y + 1) || eau(x, y - 1));
  // De case en case, tout droit : de l'eau qui gèlera, ou une terre où l'on marche.
  const passe = (ax, ay, bx, by) => {
    const n = 2 * Math.ceil(hypot(bx - ax, by - ay));
    for (let k = 1; k < n; k++) { const x = Math.round(ax + ((bx - ax) * k) / n), y = Math.round(ay + ((by - ay) * k) / n); if (!eau(x, y) && map.isBlocked(x, y)) return false; }
    return true;
  };
  let mieux = null;
  for (let ay = 0; ay < h; ay++) {
    for (let ax = 0; ax < w; ax++) {
      const a = ay * w + ax;
      if (!rive(ici, a, ax, ay)) continue;
      for (let by = Math.max(0, ay - r); by <= Math.min(h - 1, ay + r); by++) {
        for (let bx = Math.max(0, ax - r); bx <= Math.min(w - 1, ax + r); bx++) {
          const b = by * w + bx, d = hypot(bx - ax, by - ay), prix = ici[a] + d + la[b];
          if (d > large || (mieux && prix >= mieux.prix) || !rive(la, b, bx, by) || !passe(ax, ay, bx, by)) continue;
          mieux = { prix, x: (milieu(ax) + milieu(bx)) / 2, y: (milieu(ay) + milieu(by)) / 2, ax: milieu(ax), ay: milieu(ay) };
        }
      }
    }
  }
  if (!mieux) return null;
  const { prix, ...lieu } = mieux;
  return lieu;
}

/** Le passage en cours, à chaque réflexion. */
export function menerLePassage(ia) {
  const { world, gue } = ia;
  if (!gue) return;
  const troupe = gue.troupes.map((id) => world.byId.get(id)).filter((u) => u && !u.dead && !u.garrisonedIn);
  gue.troupes = troupe.map((u) => u.id);
  const auBord = troupe.filter((u) => dist2(u.x, u.y, gue.ax, gue.ay) <= carre(AU_BORD * TILE));
  if (gue.phase === 'rive') {
    if (troupe.length < EQUIPAGE) { abandonner(ia); return; }
    if (auBord.length < troupe.length * PART_AU_BORD && world.time < gue.fin) return;
    // (La jauge a pu servir entre-temps, à défendre la base.)
    if (auBord.length < EQUIPAGE || !world.pouvoirs.lancer(ia.index, 'gel', gue.x, gue.y)) { abandonner(ia); return; }
    gue.phase = 'glace';
    gue.fin = world.time + G.montee;
    return;
  }
  if (world.time <= gue.fin) return;
  const cible = world.byId.get(gue.cible) || ia.pickAttackTarget(auBord);
  ia.gue = null;
  if (!cible || !auBord.length) return;
  ia.mer.traverse = true;   // (ceux d'outre-mer ne reviennent pas : voir relancer, js/ai-debarquement.js)
  ia.marcherSur(auBord, cible);
}

/** Passage manqué : ceux qui y allaient rentrent au camp d'eux-mêmes. */
function abandonner(ia) {
  ia.gue = null;
  ia.mer.sansGue = ia.world.time + REVOIR;
}
