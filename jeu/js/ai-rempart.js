// ---------------------------------------------------------------------------
// Le rempart de l'ordinateur (en Difficile seulement : `rempart`, config.js).
//
// Une fois à l'Âge des Châteaux, sa base bâtie et du bois devant lui, il ferme
// son village d'une enceinte aux angles coupés, un portail au milieu de chaque
// côté qui s'y prête. Une seule fois par partie : percé, il ne le relève pas —
// c'est la brèche du joueur. Les règles sont celles de tout le monde
// (js/remparts.js) : même prix, mêmes maçons, mêmes portails.
// ---------------------------------------------------------------------------

import { BUILDING_TYPES } from './config.js';
import { STATE } from './entities.js';
import { canAfford } from './utils.js';

/** Jusqu'où il va chercher ses bâtiments autour du Centre-Ville, et le plus grand demi-côté de l'enceinte. */
const RAYON = 11, RAYON_MAX = 14;
/** Il en bâtit une tranche quand il a ce bois devant lui, puis attend un peu (secondes) ; combien d'ouvriers y travaillent. */
const SEUIL = 130, SEUIL_TROU = 30, TRANCHE = 12, PAUSE = 20, MACONS = 2;
/** Un essai manqué (terrain, bâtiment sur la ligne) se refait plus tard, trois fois au plus. */
const ATTENTE = 45, ESSAIS = 3;

const cle = (c) => c.tx + ',' + c.ty;

/** Le tour d'un rectangle, ses angles coupés de `c` cases. Rend `{ cases, milieux }` : la ligne, et le milieu de ses quatre côtés. */
export function contour(x0, y0, x1, y1, c) {
  const coins = [[x0 + c, y0], [x1 - c, y0], [x1, y0 + c], [x1, y1 - c], [x1 - c, y1], [x0 + c, y1], [x0, y1 - c], [x0, y0 + c]], cases = [], milieux = [];
  coins.forEach(([ax, ay], k) => {
    const [bx, by] = coins[(k + 1) % 8], n = Math.max(Math.abs(bx - ax), Math.abs(by - ay)), dx = Math.sign(bx - ax), dy = Math.sign(by - ay), cote = [];
    for (let i = 0; i < n; i++) cote.push({ tx: ax + dx * i, ty: ay + dy * i, dehors: [dy, -dx] });
    cases.push(...cote);
    if (k % 2 === 0) milieux.push(cote);
  });
  return { cases, milieux };
}

/** L'enceinte qui conviendrait à ce village, ou null : son plan (Remparts.plan), sans trou, avec deux portails au moins. */
export function enceinte(world, index, centre, batiments) {
  const { map, remparts } = world, dedans = (x, y) => x > 1 && y > 1 && x < map.w - 2 && y < map.h - 2;
  const cx = centre.tx + centre.size / 2, cy = centre.ty + centre.size / 2;
  let x0 = centre.tx, y0 = centre.ty, x1 = centre.tx + centre.size - 1, y1 = centre.ty + centre.size - 1;
  for (const b of batiments) {
    if (Math.max(Math.abs(b.tx + b.size / 2 - cx), Math.abs(b.ty + b.size / 2 - cy)) > RAYON) continue;
    x0 = Math.min(x0, b.tx); y0 = Math.min(y0, b.ty); x1 = Math.max(x1, b.tx + b.size - 1); y1 = Math.max(y1, b.ty + b.size - 1);
  }
  const carte = remparts.carteDe(index);
  const libre = (x, y) => map.inBounds(x, y) && !carte.isBlocked(x, y);
  for (let marge = 2; marge <= 5; marge++) {
    const [ax, ay, bx, by] = [Math.max(2, x0 - marge), Math.max(2, y0 - marge), Math.min(map.w - 3, x1 + marge), Math.min(map.h - 3, y1 + marge)];
    if (Math.max(cx - ax, bx - cx, cy - ay, by - cy) > RAYON_MAX + 1) break;
    const { cases, milieux } = contour(ax, ay, bx, by, 3);
    if (!cases.every((c) => dedans(c.tx, c.ty))) continue;
    const nu = remparts.plan(index, cases);
    if (nu.trous) continue;
    const murs = new Set(nu.cases.filter((c) => c.etat === 'mur').map(cle));
    // Un portail par côté, au plus près du milieu, là où l'on passe vraiment : de part et d'autre, deux cases libres,
    // et dehors un vrai pays (pas une poche entre le mur et la forêt).
    const portails = [];
    for (const cote of milieux) {
      const m = (cote.length - 1) / 2;
      const p = cote.map((c, i) => ({ c, d: Math.abs(i - m), i })).sort((a, b) => a.d - b.d).find(({ c, i }) => {
        if (i < 1 || i > cote.length - 2 || !murs.has(cle(c))) return false;
        const [ex, ey] = c.dehors;
        return [1, 2].every((k) => libre(c.tx + ex * k, c.ty + ey * k) && libre(c.tx - ex * k, c.ty - ey * k)) && carte.floodSize(c.tx + ex * 2, c.ty + ey * 2, 300) >= 300;
      });
      if (p) portails.push({ tx: p.c.tx, ty: p.c.ty });
    }
    const plan = remparts.plan(index, cases, portails);
    if (plan.trous || plan.portails < 2) continue;
    return { cases, portails, plan };
  }
  return null;
}

/** Ce que l'ordinateur fait de son rempart, à chaque réflexion. */
export function gererRempart(ia) {
  const { world, player } = ia, r = ia.rempart ||= { essais: 0, attente: 0, cases: null, portails: [], nature: [], fait: false };
  if (ia.defendUntil > world.time || !ia.townCenter?.complete) return;
  if (!r.cases) {
    if (!ia.difficulty.rempart || player.age < 2 || world.mode.aiBatiments || world.time < r.attente || r.essais >= ESSAIS || ia.villagers.length < 16) return;
    const e = enceinte(world, ia.index, ia.townCenter, ia.buildings);
    if (!e) { r.essais++; r.attente = world.time + ATTENTE; return; }
    r.cases = e.cases.map(({ tx, ty }) => ({ tx, ty })); r.portails = e.portails;
    r.nature = e.plan.cases.filter((c) => c.etat !== 'mur' && c.etat !== 'portail').map(cle);
  }
  // Par tranches, au rythme de son bois : les murs d'abord, les portes en dernier — d'ici là, on passe par leur place vide.
  const reste = ia.buildings.filter((b) => b.def.rempart && !b.complete && !b.dead && !b.unreachable);
  // Une fois fini, il ne bouche plus que la place des arbres où sa ligne s'appuyait, quand ses bûcherons les abattent.
  if (reste.length <= 3 && world.time >= r.attente && !ia.savingForAge && player.resources.wood >= (r.fait ? SEUIL_TROU : SEUIL)) {
    const portes = new Set(r.portails.map(cle));
    const murs = world.remparts.plan(ia.index, r.cases.filter((c) => !portes.has(cle(c)) && !ia.badSpots.has(cle(c)) && (!r.fait || r.nature.includes(cle(c))))).cases.filter((c) => c.etat === 'mur').slice(0, TRANCHE);
    if (murs.length) {
      reste.push(...world.remparts.poser(ia.index, murs).poses);
      if (r.fait) r.nature = r.nature.filter((k) => !murs.some((c) => cle(c) === k));
    } else if (!r.fait) {
      // (Une porte impossible à poser laisse un simple passage : jamais un village muré sans sortie.)
      const p = r.portails.find((c) => !c.perdu && !world.remparts.en(c.tx, c.ty));
      if (!p) r.fait = true;
      else if (canAfford(player.resources, BUILDING_TYPES.portail.cost)) {
        const { poses } = world.remparts.poser(ia.index, [p], [p]);
        if (poses.length) reste.push(...poses); else p.perdu = true;
      }
    }
    r.attente = world.time + PAUSE;
  }
  // Les maçons : un maçon tombé, ou parti se mettre à l'abri, est remplacé.
  if (!reste.length) return;
  const macons = ia.villagers.filter((v) => v.state === STATE.BUILD && v.target?.def?.rempart);
  if (macons.length < Math.min(MACONS, reste.length)) world.remparts.confier(ia.pickBuilders(reste[0], MACONS - macons.length), reste);
}

/** Cet emplacement mordrait-il sur la ligne où son rempart doit passer ? */
export function surLaLigne(ia, { tx, ty }, size) {
  const r = ia.rempart;
  return !!r?.cases && !r.fait && r.cases.some((c) => c.tx >= tx && c.tx < tx + size && c.ty >= ty && c.ty < ty + size);
}
