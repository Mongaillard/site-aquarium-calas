// ---------------------------------------------------------------------------
// Le pinceau de l'atelier de cartes (js/atelier.js) : ce que chaque outil change
// sur une carte, case par case, et de quoi revenir en arrière. Rien ici ne
// touche à l'écran : on pose, on note les cases changées, et qui dessine vient
// les relever (`relever`).
//
// Deux règles tiennent la carte jouable quoi qu'on y peigne :
//   · autour d'un camp, un carré reste sec et libre (PLACE_DU_CAMP) ;
//   · chaque chose est à sa place : les poissons dans l'eau et au large, le
//     reste à terre, une seule chose par case.
// ---------------------------------------------------------------------------

import { TERRAIN, BLOCK } from './map.js';
import { bancDe } from './mer.js';
import { campPossible, dansUnCamp, PLACE_DU_CAMP, carteEcrite, LISTES, hasardDeCase, varianteDeCase, gisement } from './carte-dessinee.js';

const { GRASS, GRASS_DARK, DIRT, SAND, WATER } = TERRAIN;

/** Les outils. `sol` : le terrain peint ; `pose` : ce qu'on sème, et sa densité sous un pinceau large ; `camp` : à qui. */
export const OUTILS = {
  herbe: { sol: GRASS }, broussaille: { sol: GRASS_DARK }, terre: { sol: DIRT }, sable: { sol: SAND }, eau: { sol: WATER },
  bois: { pose: 'wood', densite: 0.6 }, or: { pose: 'gold', densite: 0.55 }, baies: { pose: 'food', densite: 0.4 }, poissons: { banc: true },
  cerfs: { bete: 'deer', densite: 0.16 }, cochons: { bete: 'pig', densite: 0.16 },
  camp0: { camp: 0 }, camp1: { camp: 1 },
  gomme: { gomme: true },
};
/** Les largeurs de pinceau : le rayon, en cases. */
export const LARGEURS = [0, 1.5, 3.2];
/** Deux bancs de poissons ne se touchent pas : autant de cases entre eux. */
const ECART_DES_BANCS = 4;
const RETOURS = 40;

export class Pinceau {
  /** `carte` : une GameMap ; `betes` : Map(case → 'deer' | 'pig') ; les camps sont `carte.startPositions`. */
  constructor(carte, betes = new Map()) {
    this.carte = carte;
    this.betes = betes;
    this.trait = null;          // le coup de pinceau en cours : ce qu'étaient les cases avant lui
    this.passe = [];
    this.avenir = [];
    this.change = rien();
  }

  get camps() { return this.carte.startPositions; }

  // --- Un coup de pinceau ---------------------------------------------------

  commencer() { this.finir(); this.trait = { cases: new Map(), camps: null }; this.dernier = null; }

  /** Le doigt passe en (tx, ty) : on peint de sa place précédente jusque-là. Rend le nombre de cases changées. */
  passer(outil, tx, ty, largeur = 0) {
    if (!this.trait) this.commencer();
    const de = this.dernier || { tx, ty }, pas = Math.max(1, Math.abs(tx - de.tx), Math.abs(ty - de.ty));
    let n = 0;
    for (let k = this.dernier ? 1 : 0; k <= pas; k++) n += this.appuyer(outil, Math.round(de.tx + (tx - de.tx) * k / pas), Math.round(de.ty + (ty - de.ty) * k / pas), largeur);
    this.dernier = { tx, ty };
    return n;
  }

  /** Le doigt se lève : le coup entre dans l'histoire. Rend s'il a changé quelque chose. */
  finir() {
    const { trait } = this;
    this.trait = null;
    if (!trait || (!trait.cases.size && !trait.camps)) return false;
    this.passe.push(trait);
    if (this.passe.length > RETOURS) this.passe.shift();
    this.avenir.length = 0;
    return true;
  }

  /** Un second doigt vient de se poser : ce n'était pas un coup de pinceau. */
  lacher() { const { trait } = this; this.trait = null; if (trait) this.echanger(trait); }

  annuler() { this.finir(); return this.rejouer(this.passe, this.avenir); }
  retablir() { this.finir(); return this.rejouer(this.avenir, this.passe); }

  rejouer(de, vers) {
    const trait = de.pop();
    if (!trait) return false;
    vers.push(this.echanger(trait));
    return true;
  }

  /** Remet les cases d'un trait comme il les a notées, et rend le trait inverse. */
  echanger(trait) {
    const inverse = { cases: new Map(), camps: null };
    for (const [i, avant] of trait.cases) { inverse.cases.set(i, this.etat(i)); this.remettre(i, avant); }
    if (trait.camps) { inverse.camps = this.camps.map((c) => ({ ...c })); trait.camps.forEach((c, k) => { this.camps[k] = { ...c }; }); this.change.camps = true; }
    return inverse;
  }

  /** Remplace toute la carte par celle-ci (carteLue), en un seul trait : on peut revenir en arrière. */
  reprendre(lue, betes) {
    const { carte } = this, { w } = carte, de = (liste) => new Set(lue.listes[liste]);
    const bois = de('bois'), or = de('or'), baies = de('baies'), poissons = de('poissons');
    this.commencer();
    for (let i = 0; i < lue.terrain.length; i++) {
      const type = bois.has(i) ? 'wood' : or.has(i) ? 'gold' : baies.has(i) ? 'food' : null, avant = this.etat(i), bete = betes.get(i) || null;
      if (avant.sol === lue.terrain[i] && (avant.res ? avant.res.type : null) === type && !!avant.banc === poissons.has(i) && avant.bete === bete) continue;
      const tx = i % w, ty = (i / w) | 0;
      this.noter(i);
      this.remettre(i, { sol: lue.terrain[i], res: type && gisement(type, tx, ty, this.variante(i, 1)), banc: poissons.has(i) ? bancDe(tx, ty, this.variante(i, 3)) : null, bete });
    }
    if (lue.camps.some((c, k) => c.tx !== this.camps[k].tx || c.ty !== this.camps[k].ty)) {
      this.trait.camps = this.camps.map((c) => ({ ...c }));
      lue.camps.forEach((c, k) => { this.camps[k] = { ...c }; });
      this.change.camps = true;
    }
    return this.finir();
  }

  // --- Une case --------------------------------------------------------------

  etat(i) {
    const { terrain, resources, mer } = this.carte;
    return { sol: terrain[i], res: resources.get(i) || null, banc: mer.resources.get(i) || null, bete: this.betes.get(i) || null };
  }

  noter(i) { if (this.trait && !this.trait.cases.has(i)) this.trait.cases.set(i, this.etat(i)); }

  remettre(i, { sol, res, banc, bete }) {
    const { carte } = this, avant = carte.terrain[i];
    carte.terrain[i] = sol;
    if (res) carte.resources.set(i, res); else carte.resources.delete(i);
    carte.blocked[i] = (carte.blocked[i] & ~(BLOCK.RESOURCE | BLOCK.TERRAIN)) | (res ? BLOCK.RESOURCE : 0) | (sol === WATER ? BLOCK.TERRAIN : 0);
    if (banc) carte.mer.resources.set(i, banc); else carte.mer.resources.delete(i);
    if (bete) this.betes.set(i, bete); else this.betes.delete(i);
    carte.releve.version++;
    const tx = i % carte.w, ty = (i / carte.w) | 0, c = this.change;
    c.x0 = Math.min(c.x0, tx); c.y0 = Math.min(c.y0, ty); c.x1 = Math.max(c.x1, tx); c.y1 = Math.max(c.y1, ty);
    c.cases.add(i);
    if (avant !== sol) { c.sol = true; if (avant === WATER || sol === WATER) c.eau = true; }
    c.betes = true;
  }

  /** Ce qui a changé depuis la dernière fois : { x0, y0, x1, y1, cases, sol, eau, camps, betes } ou null. */
  relever() {
    const c = this.change;
    if (!c.cases.size && !c.camps) return null;
    this.change = rien();
    return c;
  }

  // --- Les outils ------------------------------------------------------------

  appuyer(nom, tx, ty, largeur) {
    const outil = OUTILS[nom], { carte } = this;
    if (!outil || outil.camp !== undefined) return 0;
    const rayon = LARGEURS[largeur] || 0, R = Math.ceil(rayon);
    let n = 0;
    for (let y = ty - R; y <= ty + R; y++) {
      for (let x = tx - R; x <= tx + R; x++) {
        if (!carte.inBounds(x, y) || (x - tx) ** 2 + (y - ty) ** 2 > rayon * rayon + 0.01) continue;
        if (this.poser(outil, nom, x, y, rayon > 0)) n++;
      }
    }
    return n;
  }

  poser(outil, nom, tx, ty, large) {
    const { carte } = this, i = carte.idx(tx, ty), avant = this.etat(i);
    let apres = null;
    if (outil.sol !== undefined) {
      if (avant.sol === outil.sol || (outil.sol === WATER && dansUnCamp(this.camps, tx, ty))) return false;
      const mouille = outil.sol === WATER;
      apres = { sol: outil.sol, res: mouille ? null : avant.res, banc: mouille ? avant.banc : null, bete: mouille ? null : avant.bete };
    } else if (outil.gomme) {
      if (!avant.res && !avant.banc && !avant.bete) return false;
      apres = { sol: avant.sol, res: null, banc: null, bete: null };
    } else if (outil.banc) {
      if (avant.banc || !this.auLarge(tx, ty)) return false;
      apres = { ...avant, banc: bancDe(tx, ty, this.variante(i, 3)) };
    } else {
      if (avant.sol === WATER || avant.res || avant.bete || dansUnCamp(this.camps, tx, ty)) return false;
      if (large && hasardDeCase(i, carte.seed, nom.length) >= outil.densite) return false;
      apres = outil.bete ? { ...avant, bete: outil.bete } : { ...avant, res: gisement(outil.pose, tx, ty, this.variante(i, 1)) };
    }
    this.noter(i);
    this.remettre(i, apres);
    return true;
  }

  variante(i, sel) { return varianteDeCase(i, this.carte.seed, sel); }

  /** Un banc de poissons tourne dans une eau dégagée, et loin de son voisin. */
  auLarge(tx, ty) {
    const { carte } = this;
    for (let y = ty - ECART_DES_BANCS; y <= ty + ECART_DES_BANCS; y++) {
      for (let x = tx - ECART_DES_BANCS; x <= tx + ECART_DES_BANCS; x++) {
        const pres = Math.max(Math.abs(x - tx), Math.abs(y - ty)) <= 1;
        if (!carte.inBounds(x, y)) { if (pres) return false; continue; }
        const i = carte.idx(x, y);
        if (pres && carte.terrain[i] !== WATER) return false;
        if (carte.mer.resources.has(i)) return false;
      }
    }
    return true;
  }

  /**
   * Pose le camp `k` : la place se dégage autour de lui. Trop près du bord ou de l'autre camp, il se met au plus
   * près de là où on l'a posé ; rend sa place, ou null s'il n'a pas bougé.
   */
  poserLeCamp(k, tx, ty) {
    const { carte, camps } = this, autre = camps[1 - k];
    let choix = null, plusPres = Infinity;
    for (let y = 0; y < carte.h; y++) {
      for (let x = 0; x < carte.w; x++) {
        const d = (x - tx) ** 2 + (y - ty) ** 2;
        if (d < plusPres && campPossible(carte.w, x, y, autre)) { plusPres = d; choix = { tx: x, ty: y }; }
      }
    }
    if (!choix || (choix.tx === camps[k].tx && choix.ty === camps[k].ty)) return null;
    if (!this.trait) this.commencer();
    if (!this.trait.camps) this.trait.camps = camps.map((c) => ({ ...c }));
    camps[k] = choix;
    this.change.camps = true;
    this.degager(choix);
    return choix;
  }

  /** Le carré d'un camp : sec, et libre. */
  degager({ tx, ty }) {
    const { carte } = this;
    for (let y = ty - PLACE_DU_CAMP; y <= ty + PLACE_DU_CAMP; y++) {
      for (let x = tx - PLACE_DU_CAMP; x <= tx + PLACE_DU_CAMP; x++) {
        if (!carte.inBounds(x, y)) continue;
        const i = carte.idx(x, y), avant = this.etat(i);
        if (avant.sol !== WATER && !avant.res && !avant.bete) continue;
        this.noter(i);
        this.remettre(i, { sol: avant.sol === WATER ? GRASS : avant.sol, res: null, banc: null, bete: null });
      }
    }
  }

  // --- Ranger ----------------------------------------------------------------

  /** La carte telle qu'elle se range (js/carte-dessinee.js), avec ces champs : id, nom, taille, climat. */
  ecrire(champs) {
    const { carte, betes } = this, listes = Object.fromEntries(LISTES.map((l) => [l, []]));
    const de = { wood: listes.bois, gold: listes.or, food: listes.baies };
    for (const [i, res] of carte.resources) if (!res.gibier) de[res.type].push(i);
    listes.poissons = [...carte.mer.resources.keys()];
    for (const [i, type] of betes) (type === 'pig' ? listes.cochons : listes.cerfs).push(i);
    return carteEcrite({ ...champs, graine: carte.seed, terrain: carte.terrain, listes, camps: this.camps });
  }
}

const rien = () => ({ x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity, cases: new Set(), sol: false, eau: false, camps: false, betes: false });
