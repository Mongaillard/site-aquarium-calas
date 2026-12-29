// ---------------------------------------------------------------------------
// Les troupes à bord des navires.
//
// Un navire qui a des places (`transport.places`, js/config.js) prend à son
// bord des troupes et des ouvriers, navigue avec eux, et les pose sur une autre
// rive. Il n'accoste jamais — il reste à une ou deux cases de la terre, comme
// toujours (js/mer.js) : une passerelle fait le lien, et chacun la franchit à
// pied, l'un derrière l'autre.
//
//   navire.garrison   : ceux qui sont à bord (le même nom que pour un bâtiment) ;
//   navire.escale     : où il va accoster, et pourquoi — { mx, my, lx, ly, sens,
//                       aQuai, prochain, essais, but, cases } : son mouillage, le
//                       pied de la passerelle, 'embarque' ou 'debarque' ;
//   navire.passerelle : la planche posée — { hx, hy, px, py, fin } : du bord à la rive ;
//   troupe.passage    : elle est dessus — { navire, monte, points, fait, k }.
//
// Tout se joue par pas de temps, sans tirage au sort : une même partie se
// rejoue à l'identique, et reprend de sa sauvegarde au milieu d'un débarquement.
// ---------------------------------------------------------------------------

import { TAILLE_NAVIRES, TILE } from './config.js';
import { STATE } from './entities.js';
import { txt } from './langue.js';
import { dist, dist2 } from './utils.js';

/** Du mouillage au pied de la passerelle, au plus, en cases : la trirème se tient à une case de la terre, le grand navire à deux. */
const PORTEE = { mer: 1.6, large: 2.9, haute: 4.3 };
/** Entre deux troupes sur la passerelle, en secondes. */
const CADENCE = 0.6;
/** On monte à bord quand on est à cette distance du pied de la passerelle, en cases. */
const AU_BORD = 2.1;
/** Un navire appelle à son bord les soldats au repos jusqu'à cette distance, en cases. */
const APPEL = 13;
/** Devant une passerelle posée, on renonce après tant de secondes sans pouvoir l'atteindre. */
const PATIENCE = 14;

/** Débarquées à plus de tant de cases du but, on prévient : le navire ne passe pas plus près. */
const LOIN = 28;

const milieu = (i) => i * TILE + TILE / 2;
const caseDe = (v) => Math.floor(v / TILE);

/** Les places que prend une troupe à bord : celles qu'elle prend dans la population (une Hydre en prend trois). */
export const encombrement = (u) => u.def.pop || 1;

/** À combien de pas (en cases) de (tx, ty) sont toutes les cases où l'on peut aller sur cette carte ; −1 ailleurs. */
function eloignements(carte, tx, ty) {
  const { w, h } = carte, d = new Int32Array(w * h).fill(-1);
  if (!carte.inBounds(tx, ty) || carte.isBlocked(tx, ty)) return d;
  const file = [ty * w + tx];
  d[file[0]] = 0;
  for (let t = 0; t < file.length; t++) {
    const c = file[t], cx = c % w, cy = (c / w) | 0;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        const nx = cx + dx, ny = cy + dy, n = ny * w + nx;
        if ((!dx && !dy) || !carte.inBounds(nx, ny) || d[n] >= 0 || carte.isBlocked(nx, ny)) continue;
        if (dx && dy && (carte.isBlocked(cx, ny) || carte.isBlocked(nx, cy))) continue;   // (la règle des chemins : pas entre deux obstacles)
        d[n] = d[c] + 1;
        file.push(n);
      }
    }
  }
  return d;
}

export class Transport {
  constructor(world) { this.world = world; }

  // --- Les places --------------------------------------------------------------

  /** Les places prises : par ceux qui sont à bord, et par ceux qui montent. */
  placesPrises(navire) {
    let n = 0;
    for (const u of navire.garrison) n += encombrement(u);
    for (const u of this.world.units) if (u.passage && u.passage.monte && u.passage.navire === navire) n += encombrement(u);
    return n;
  }

  placesLibres(navire) { return navire.def.transport && !navire.dead ? navire.def.transport.places - this.placesPrises(navire) : 0; }

  /** Cette troupe peut-elle monter à bord de ce navire : un des siens, à pied, et il reste sa place ? */
  peutMonter(navire, u) {
    return !!navire && navire.kind === 'unit' && !!navire.def.transport && !navire.dead && !!u && u.kind === 'unit' && !u.dead
      && u.playerIndex === navire.playerIndex && !u.def.naval && !u.isAnimal && !u.garrisonedIn && !u.passage
      && encombrement(u) <= this.placesLibres(navire);
  }

  // --- Les ordres ----------------------------------------------------------------

  /**
   * Des troupes montent à bord : le navire vient les prendre à la rive la plus
   * commode pour tous, et elles s'y rendent. Celles qui n'ont pas de place
   * restent où elles sont.
   * @returns {number} combien sont parties.
   */
  embarquer(units, navire) {
    const venir = units.filter((u) => this.peutMonter(navire, u)).sort((a, b) => dist2(a.x, a.y, navire.x, navire.y) - dist2(b.x, b.y, navire.x, navire.y));
    let libres = this.placesLibres(navire);
    for (const u of this.world.units) if (u.state === STATE.GARRISON && u.target === navire && !u.passage && !venir.includes(u)) libres -= encombrement(u);
    const partants = [];
    for (const u of venir) if (encombrement(u) <= libres) { libres -= encombrement(u); partants.push(u); }
    if (partants.length === 0) return 0;
    // (Un second groupe rejoint le premier au même quai.)
    const deja = navire.escale && navire.escale.sens === 'embarque' ? navire.escale : null;
    if (!deja) {
      const lieu = this.rendezVous(navire, partants[0]);
      if (!lieu) { this.dire(navire, txt('Aucune rive où ce navire puisse les prendre.')); return 0; }
      this.gagner(navire, { ...lieu.quai, sens: 'embarque' });
    }
    const { lx, ly } = navire.escale;
    for (const u of partants) {
      if (!u.prendOrdre()) continue;
      u.buildQueue.length = 0;
      u.pendingJob = null; u.resourceTile = null; u.destination = null; u.path = null;
      u.autoTarget = false; u.rallyAfterFight = null; u.reprise = null; u.enGarde = false;
      u.blockedTime = 0;
      u.target = navire;
      u.state = STATE.GARRISON;
      u.requestPathTo(lx, ly);
    }
    return partants.length;
  }

  /** Le navire appelle à son bord les soldats au repos tout près de lui. */
  appeler(navire) {
    const pres = this.world.units.filter((u) => !u.isVillager && u.state === STATE.IDLE && this.peutMonter(navire, u) && dist(u.x, u.y, navire.x, navire.y) <= APPEL * TILE);
    return this.embarquer(pres, navire);
  }

  /**
   * Il va poser ses troupes : au plus près du point (x, y) à terre, où elles
   * se rendent ensuite ; sans point, à la rive la plus proche.
   * `plage` (l'ordinateur : js/ai-debarquement.js) : { loin, eviter, prix } —
   * le chemin à pied de chaque case au but, ce que coûte chaque rive, et
   * comment il compte. Ses troupes se regroupent alors derrière la plage au
   * lieu de partir une à une.
   * @returns {boolean} faux si rien ne s'y prête.
   */
  debarquer(navire, x = null, y = null, plage = null) {
    if (navire.dead || !navire.garrison || navire.garrison.length === 0) return false;
    const terre = this.world.remparts.carteDe(navire.playerIndex);
    let but = null, loin = null;
    if (x !== null && !plage) {
      but = terre.findOpenTile(caseDe(x), caseDe(y), 6, 12) || terre.findFreeTile(caseDe(x), caseDe(y), 6);
      if (!but) return false;
      loin = eloignements(terre, but.tx, but.ty);
    }
    const lieu = plage ? this.accostage(navire, plage.loin, plage.prix, plage.eviter) : this.accostage(navire, loin, but ? (l, m) => l + m * 0.25 : (l, m) => m);
    if (!lieu) { this.dire(navire, txt('Aucune rive où débarquer ici.')); return false; }
    if (lieu.marche > LOIN) this.dire(navire, txt('Ce navire n’approche pas davantage : vos troupes finiront à pied'));
    this.gagner(navire, { ...lieu.quai, sens: 'debarque', but: but && { tx: but.tx, ty: but.ty } });
    return true;
  }

  /** Cette cible est-elle trop loin dans les terres pour que le navire la touche depuis l'eau ? */
  horsDePortee(navire, cible) {
    if (cible.def.naval || cible.def.rive) return false;
    const r = navire.rangePx() / TILE + (cible.size || 1) / 2 + 0.5;
    return !navire.carte.findFreeTile(caseDe(cible.x), caseDe(cible.y), Math.floor(r * 0.8));
  }

  /** Le navire reçoit un autre ordre : ceux qui n'ont pas encore mis le pied sur la passerelle restent à terre. */
  larguer(navire) {
    navire.escale = null;
    for (const u of this.world.units) {
      if (u.state === STATE.GARRISON && u.target === navire && !u.passage) { u.target = null; u.path = null; u.state = STATE.IDLE; }
    }
  }

  // --- Où accoster ------------------------------------------------------------------

  /** Le quai où un navire et des troupes à terre se retrouvent le plus tôt. */
  rendezVous(navire, troupe) {
    const terre = troupe.carte, d = terre.isBlocked(caseDe(troupe.x), caseDe(troupe.y)) ? terre.findFreeTile(caseDe(troupe.x), caseDe(troupe.y), 6) : { tx: caseDe(troupe.x), ty: caseDe(troupe.y) };
    if (!d) return null;
    const va = 1 / Math.max(0.4, troupe.def.speed), vm = 1 / navire.def.speed;
    return this.accostage(navire, eloignements(terre, d.tx, d.ty), (l, m) => Math.max(l * va, m * vm) + 0.3 * (l * va + m * vm));
  }

  /**
   * Le meilleur couple mouillage–rive de tous ceux que ce navire peut gagner.
   * `loin` : l'éloignement de chaque case à terre (−1 : on n'y va pas ; null :
   * toute terre dégagée convient) ; `prix(à terre, en mer)` : ce qu'il coûte ;
   * `eviter` : ce que coûte en plus chaque case de rive, s'il y en a à éviter.
   * @returns {{quai:{mx:number,my:number,lx:number,ly:number}, marche:number}|null} `marche` : ce qui reste à faire à pied, en cases.
   */
  accostage(navire, loin, prix, eviter = null) {
    const { map } = this.world, { w } = map, mer = navire.carte, portee = PORTEE[navire.def.naval], r = Math.ceil(portee);
    const glace = (l) => !!map.glace && map.glace[l] > 0;   // (on n'accoste pas à la glace : elle fondra)
    const depart = mer.isBlocked(caseDe(navire.x), caseDe(navire.y)) ? mer.findFreeTile(caseDe(navire.x), caseDe(navire.y), 4) : { tx: caseDe(navire.x), ty: caseDe(navire.y) };
    if (!depart) return null;
    const route = eloignements(mer, depart.tx, depart.ty), terre = this.world.remparts.carteDe(navire.playerIndex), murs = this.world.debords.cases;
    // (Deux navires ne mouillent pas au même endroit.)
    const pris = this.world.units.filter((u) => u !== navire && !u.dead && u.def.naval && (u.escale || u.state === STATE.IDLE))
      .map((u) => (u.escale ? [u.escale.mx, u.escale.my, 3.6] : [u.x, u.y, 2.6]));
    // (Au large, aucune rive à portée : la plupart des cases d'eau. `rives` les compte par rectangle, d'un coup d'œil.)
    const W = w + 1, rives = new Int32Array(W * (map.h + 1)), a = (x, y) => (y + 1) * W + x + 1;
    for (let y = 0, l = 0; y < map.h; y++) for (let x = 0; x < w; x++, l++) rives[a(x, y)] = rives[a(x, y) - 1] + rives[a(x, y) - W] - rives[a(x, y) - W - 1] + (terre.isBlocked(x, y) || (loin && loin[l] < 0) || (murs && murs[l]) || glace(l) ? 0 : 1);
    let choix = null, moindre = Infinity, marche = 0;
    for (let m = 0; m < route.length; m++) {
      if (route[m] < 0) continue;
      const mx = m % w, my = (m / w) | 0;
      if (prix(0, route[m]) >= moindre) continue;
      const x0 = Math.max(0, mx - r) - 1, y0 = Math.max(0, my - r) - 1, x1 = Math.min(w - 1, mx + r), y1 = Math.min(map.h - 1, my + r);
      if (rives[a(x1, y1)] - rives[a(x0, y1)] - rives[a(x1, y0)] + rives[a(x0, y0)] === 0) continue;
      let gene = null;
      for (let ly = Math.max(0, my - r); ly <= Math.min(map.h - 1, my + r); ly++) {
        for (let lx = Math.max(0, mx - r); lx <= Math.min(w - 1, mx + r); lx++) {
          const l = ly * w + lx, d = Math.hypot(lx - mx, ly - my);
          if (d > portee || terre.isBlocked(lx, ly) || (loin && loin[l] < 0) || (murs && murs[l]) || glace(l)) continue;
          if (gene === null) gene = pris.some(([x, y, q]) => Math.hypot(x - milieu(mx), y - milieu(my)) < q * TILE) ? 40 : 0;
          const cout = prix(loin ? loin[l] : 0, route[m]) + d * 0.6 + gene + (eviter ? eviter[l] : 0);
          if (cout >= moindre || !this.eauEntre(lx, ly, mx, my) || (!loin && terre.floodSize(lx, ly, 14) < 14)) continue;
          const cale = this.boutsAuSec(navire, lx, ly, mx, my) * 4;
          if (cout + cale >= moindre) continue;
          moindre = cout + cale;
          choix = { mx: milieu(mx), my: milieu(my), lx: milieu(lx), ly: milieu(ly) };
          marche = loin ? loin[l] : 0;
        }
      }
    }
    return choix && { quai: choix, marche };
  }

  /** Rangé le long de cette rive, combien des deux bouts du navire passeraient au-dessus de la terre (0 à 2) ? */
  boutsAuSec(navire, lx, ly, mx, my) {
    const { mer } = this.world.map, l = Math.hypot(lx - mx, ly - my) || 1, demi = navire.def.longueur / 2 / TILE;
    const dx = -(ly - my) / l * demi, dy = (lx - mx) / l * demi;
    let n = 0;
    for (const s of [1, -1]) if (mer.isBlocked(Math.round(mx + dx * s), Math.round(my + dy * s))) n++;
    return n;
  }

  /** De la rive au navire, rien que de l'eau libre sous la passerelle. */
  eauEntre(lx, ly, mx, my) {
    const { mer } = this.world.map, n = Math.ceil(Math.hypot(mx - lx, my - ly) * 3);
    for (let i = 1; i <= n; i++) {
      const x = Math.round(lx + (mx - lx) * i / n), y = Math.round(ly + (my - ly) * i / n);
      if ((x !== lx || y !== ly) && mer.isBlocked(x, y)) return false;
    }
    return true;
  }

  /** Le navire prend la route de son mouillage. */
  gagner(navire, escale) {
    navire.moveTo(escale.mx, escale.my);
    navire.escale = { ...escale, aQuai: false, prochain: 0, essais: 0 };
  }

  // --- À chaque pas --------------------------------------------------------------------

  /** Un navire à passagers : ils le suivent, il accoste, la passerelle vit. Rend vrai tant que la manœuvre, ou la passerelle, le retient. */
  tenir(navire, dt) {
    const { world } = this, e = navire.escale;
    for (const u of navire.garrison) { u.x = navire.x; u.y = navire.y; }
    if (e && !e.aQuai && !world.glace.pris(navire) && this.approcher(navire, e, dt)) return true;   // (pris dans la glace, il n'approche plus)
    if (e && e.aQuai) { this.servir(navire, e); navire.passerelle.fin = world.time + 0.6; }
    if (navire.passerelle && world.time >= navire.passerelle.fin) navire.passerelle = null;
    return !!navire.passerelle;
  }

  /**
   * En route vers son mouillage. Les derniers mètres sont une manœuvre : il y
   * glisse doucement — son chemin s'arrête au milieu d'une case où, contre la
   * rive, sa coque ne tiendrait pas. Arrivé, il se range et pose sa passerelle.
   */
  approcher(navire, e, dt) {
    const d = dist(navire.x, navire.y, e.mx, e.my);
    if (d > 1.5) {
      if (d <= TILE * (navire.state === STATE.MOVE ? 1.2 : 2.2) && this.eauEntre(caseDe(navire.x), caseDe(navire.y), caseDe(e.mx), caseDe(e.my))) {
        const pas = Math.min(d, navire.speedPx() * 0.6 * dt), dx = (e.mx - navire.x) / d, dy = (e.my - navire.y) / d;
        navire.path = null; navire.pathPending = false; navire.destination = null; navire.state = STATE.IDLE;
        navire.x += dx * pas; navire.y += dy * pas;
        return true;
      }
      if (navire.state === STATE.MOVE) return false;
      if (++e.essais > 3) { this.dire(navire, txt('Ce navire ne peut pas accoster là.')); this.larguer(navire); return false; }
      const garde = { ...e };
      navire.escale = null;
      navire.moveTo(e.mx, e.my);
      navire.escale = garde;
      return false;
    }
    navire.path = null; navire.destination = null; navire.target = null; navire.state = STATE.IDLE; navire.groupSpeed = 0;
    navire.guardPoint = { x: navire.x, y: navire.y };
    const dx = e.lx - navire.x, dy = e.ly - navire.y, l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
    const long = Math.atan2(uy, ux) + Math.PI / 2, ecart = Math.cos(navire.facing - long);
    navire.facing = ecart >= 0 ? long : long - Math.PI;
    const bord = navire.radius * TAILLE_NAVIRES * 0.72;
    navire.passerelle = { hx: navire.x + ux * bord, hy: navire.y + uy * bord, px: e.lx - ux * TILE * 0.3, py: e.ly - uy * TILE * 0.3, fin: 0 };
    e.aQuai = true;
    e.prochain = this.world.time + 0.7;   // (le temps de se ranger et de poser la planche)
    if (e.sens === 'debarque') e.cases = this.placesATerre(navire, e);
    return false;
  }

  /** À quai : on fait descendre, ou l'on attend ceux qui montent. */
  servir(navire, e) {
    const { world } = this;
    if (world.time < e.prochain) return;
    if (e.sens === 'debarque') {
      const u = navire.garrison.shift();
      if (!u) { navire.escale = null; return; }
      e.prochain = world.time + CADENCE;
      this.descendre(u, navire, e);
      return;
    }
    if (!world.units.some((u) => !u.dead && ((u.state === STATE.GARRISON && u.target === navire) || (u.passage && u.passage.navire === navire)))) navire.escale = null;
  }

  /** Les cases où se rendent ceux qui débarquent : autour du but, ou un peu en retrait de la rive. */
  placesATerre(navire, e) {
    const carte = this.world.remparts.carteDe(navire.playerIndex), { w } = carte, murs = this.world.debords.cases;
    const lx = caseDe(e.lx), ly = caseDe(e.ly), d = e.but || { tx: lx, ty: ly }, vus = new Set([d.ty * w + d.tx]), file = [...vus], cases = [];
    for (let t = 0; t < file.length && cases.length < navire.garrison.length; t++) {
      const x = file[t] % w, y = (file[t] / w) | 0;
      if (!(murs && murs[file[t]]) && Math.max(Math.abs(x - lx), Math.abs(y - ly)) > 1) cases.push(file[t]);
      for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
        const n = (y + dy) * w + x + dx;
        if (carte.inBounds(x + dx, y + dy) && !vus.has(n) && !carte.isBlocked(x + dx, y + dy) && !(carte.glace && carte.glace[n])) { vus.add(n); file.push(n); }
      }
    }
    return cases;
  }

  /** Une troupe descend, et s'en va à sa place — les soldats sur leurs gardes : ils engagent ce qu'ils croisent. */
  descendre(u, navire, e) {
    const { hx, hy, px, py } = navire.passerelle;
    u.garrisonedIn = null;
    u.x = hx; u.y = hy;
    u.passage = { navire, monte: false, points: [hx, hy, px, py, e.lx, e.ly], fait: 0, k: 1, chemin: false };
    const c = e.cases && e.cases.length ? e.cases.shift() : null, { w } = this.world.map;
    if (c === null) { u.state = STATE.IDLE; u.guardPoint = { x: e.lx, y: e.ly }; return; }
    u.moveTo(milieu(c % w), milieu((c / w) | 0), !u.isVillager && !u.def.heal);
  }

  /** Une troupe à qui l'on a dit de monter : elle gagne la passerelle, attend son tour, et la prend. */
  rejoindre(u, dt) {
    const navire = u.target, e = navire && navire.escale;
    if (!e || e.sens !== 'embarque' || !this.peutMonter(navire, u)) { u.target = null; u.path = null; u.state = STATE.IDLE; return; }
    const d = dist(u.x, u.y, e.lx, e.ly);
    if (d <= AU_BORD * TILE && u.carte.segmentClear(u.x, u.y, e.lx, e.ly, 1)) {
      if (e.aQuai && this.world.time >= e.prochain) {
        e.prochain = this.world.time + CADENCE;
        const { hx, hy, px, py } = navire.passerelle;
        u.path = null;
        u.passage = { navire, monte: true, points: [u.x, u.y, px, py, hx, hy], fait: 0, k: 0, chemin: false };
        return;
      }
      if (d <= TILE * 1.1 || !u.path || u.pathIndex >= u.path.length) { u.blockedTime = 0; u.faceTowards(navire.x, navire.y); return; }
    }
    if (u.approach(e.lx, e.ly, dt)) return;
    if (!u.followPath(dt)) return;
    if (e.aQuai) u.blockedTime += dt;   // (devant une rive vide, on attend le navire sans se lasser)
    if (u.blockedTime > PATIENCE) { u.blockedTime = 0; u.target = null; u.path = null; u.state = STATE.IDLE; return; }
    if (u.repathCooldown <= 0) { u.repathCooldown = 1; u.requestPathTo(e.lx, e.ly); }
  }

  /** Un pas de plus sur la passerelle. */
  passer(u, dt) {
    const p = u.passage, { navire } = p;
    if (navire.dead) { if (p.monte) this.rebrousser(u); } else if (navire.passerelle) navire.passerelle.fin = Math.max(navire.passerelle.fin, this.world.time + 0.6);
    if (u.passage !== p) return;
    const [x0, y0, x1, y1, x2, y2] = p.points, a = Math.hypot(x1 - x0, y1 - y0), b = Math.hypot(x2 - x1, y2 - y1);
    p.fait += Math.max(0.9, Math.min(1.6, u.def.speed)) * TILE * dt;
    const premier = p.fait < a, q = premier ? p.fait / a : Math.min(1, (p.fait - a) / (b || 1));
    const [ax, ay, bx, by] = premier ? [x0, y0, x1, y1] : [x1, y1, x2, y2];
    u.x = ax + (bx - ax) * q; u.y = ay + (by - ay) * q;
    if (bx !== ax || by !== ay) u.facing = Math.atan2(by - ay, bx - ax);
    // La hauteur sur la planche : 1 au bord du navire, 0 à terre.
    p.k = p.monte ? (premier ? 0 : q) : premier ? 1 - q : 0;
    if (p.fait < a + b) return;
    u.passage = null;
    if (p.monte && !navire.dead) {
      navire.garrison.push(u);
      u.enterGarrison(navire);
      return;
    }
    if (p.chemin) u.relancerChemin();
  }

  /** Rappelée en montant (un autre ordre), elle redescend. */
  rebrousser(u) {
    const p = u.passage;
    u.target = null; u.state = STATE.IDLE;
    const [, , px, py] = p.points;
    if (p.k <= 0) { u.passage = null; return; }   // encore à terre
    u.passage = { navire: p.navire, monte: false, points: [p.points[4], p.points[5], px, py, px, py], fait: (1 - p.k) * Math.hypot(px - p.points[4], py - p.points[5]), k: p.k, chemin: false };
  }

  dire(navire, text) { if (navire.playerIndex === this.world.humanIndex) this.world.pushEvent({ type: 'notice', text }); }
}
