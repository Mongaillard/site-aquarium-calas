// ---------------------------------------------------------------------------
// Tracer un rempart au doigt.
//
// La carte « Mur » du menu ouvre ce mode. Un doigt qui glisse trace la ligne
// (le mur suit, coudes compris : js/remparts.js, tracer) ; on peut en tracer
// plusieurs à la suite. Un toucher court prolonge la ligne jusque-là — ou,
// sur la ligne elle-même et sur un mur déjà debout, y met un portail (et l'en
// retire). Rien n'est dépensé avant « Bâtir », dont le bouton dit le prix.
// Deux doigts déplacent et zooment la vue, comme pour poser un bâtiment ; un
// doigt mené au bord de l'écran la fait avancer, la ligne continue.
//
// Le tracé vit en cases, pas en pixels : il est le même dans la vue classique
// et dans la vue à 360°, et ne bouge pas quand la vue bouge.
// ---------------------------------------------------------------------------

import { TILE, BUILDING_TYPES } from './config.js';
import { tracer, DIRS } from './remparts.js';
import { canAfford } from './utils.js';

/** Largeur de la bande du bord de l'écran où un doigt qui trace fait avancer la vue, et sa vitesse (px/s). */
const BORD = 34, DEFILEMENT = 420;

export class TraceRempart {
  constructor(jeu) {
    this.jeu = jeu;
    this.gestes = [];       // ce qui est tracé : { cases } ou { portail, retire } — « Défaire » enlève le dernier
    this.doigt = null;      // les points du geste en cours, en cases ; null : aucun
    this.ecran = null;      // où est le doigt, en pixels d'écran
    this.plan = null;
    this.calculer();
  }

  get monde() { return this.jeu.world; }
  get moi() { return this.jeu.world.humanIndex; }

  point(screenX, screenY) {
    const p = this.jeu.camera.screenToWorld(screenX, screenY), { map } = this.monde;
    const borne = (v, max) => Math.min(max - 0.01, Math.max(0, v));
    return { tx: borne(p.x / TILE, map.w), ty: borne(p.y / TILE, map.h) };
  }

  // --- Les gestes ---

  commencer(screenX, screenY) {
    this.ecran = { x: screenX, y: screenY };
    this.doigt = [this.point(screenX, screenY)];
    this.glisse = false;
  }

  suivre(screenX, screenY) {
    if (!this.doigt) return;
    this.ecran = { x: screenX, y: screenY };
    const p = this.point(screenX, screenY), dernier = this.doigt[this.doigt.length - 1];
    if (Math.hypot(p.tx - dernier.tx, p.ty - dernier.ty) < 0.2) return;
    this.doigt.push(p);
    this.glisse = true;
    this.calculer();
  }

  /** Le doigt se lève après avoir glissé : la ligne est gardée. */
  finir() {
    if (this.doigt && this.glisse) {
      const cases = this.aimanter(tracer(this.doigt));
      if (cases.length) { this.gestes.push({ cases }); this.jeu.vibrate(8); }
    }
    this.lacher();
  }

  /** Un second doigt s'est posé, ou le système a repris la main : ce geste-là ne trace rien. */
  lacher() {
    this.doigt = null;
    this.ecran = null;
    this.calculer();
  }

  /** Un toucher court : un portail si l'on touche un mur, la suite de la ligne sinon. Rend ce qui s'est passé. */
  toucher(screenX, screenY) {
    this.doigt = null; this.ecran = null;
    const p = this.point(screenX, screenY), c = { tx: Math.floor(p.tx), ty: Math.floor(p.ty) };
    const cases = this.cases(), portails = this.portails();
    const la = (liste) => liste.some((k) => k.tx === c.tx && k.ty === c.ty);
    const debout = this.monde.remparts.en(c.tx, c.ty);
    let fait;
    if (la(portails)) { this.gestes.push({ portail: c, retire: true }); fait = 'retire'; }
    else if (la(cases) || (debout && debout.playerIndex === this.moi && debout.type === 'mur')) {
      const essai = this.monde.remparts.plan(this.moi, cases, [...portails, c]);
      if (essai.cases.some((k) => k.etat === 'portail' && k.tx === c.tx && k.ty === c.ty)) { this.gestes.push({ portail: c }); fait = 'portail'; } else fait = 'impossible';
    } else {
      const bout = cases[cases.length - 1];
      this.gestes.push({ cases: this.aimanter(tracer(bout ? [{ tx: bout.tx + 0.5, ty: bout.ty + 0.5 }, { tx: c.tx + 0.5, ty: c.ty + 0.5 }] : [p])) });
      fait = 'ligne';
    }
    this.calculer();
    return fait;
  }

  defaire() { this.gestes.pop(); this.calculer(); }

  // --- Ce qui est tracé ---

  cases() {
    const vues = new Set(), out = [];
    for (const g of this.gestes) for (const c of g.cases || []) {
      const k = c.tx + ',' + c.ty;
      if (!vues.has(k)) { vues.add(k); out.push(c); }
    }
    return out;
  }

  portails() {
    let out = [];
    for (const g of this.gestes) {
      if (!g.portail) continue;
      out = out.filter((c) => c.tx !== g.portail.tx || c.ty !== g.portail.ty);
      if (!g.retire) out.push(g.portail);
    }
    return out;
  }

  get vide() { return this.gestes.length === 0; }

  /**
   * Le bout d'une ligne qui s'arrête à UNE case d'un mur, d'une tour ou d'un
   * obstacle le rejoint : sous un pouce, cette case oubliée ne se voit pas, et
   * l'ennemi, lui, passerait.
   */
  aimanter(cases) {
    if (cases.length < 2) return cases;
    const { remparts, map } = this.monde, equipe = remparts.equipeDe(this.moi);
    const dansLaLigne = new Set(cases.map((c) => c.tx + ',' + c.ty));
    const autres = new Set(this.cases().map((c) => c.tx + ',' + c.ty));
    const tient = (x, y) => !dansLaLigne.has(x + ',' + y)
      && (autres.has(x + ',' + y) || !!remparts.tenant(x, y, equipe) || (map.inBounds(x, y) && map.isBlocked(x, y) && remparts.connue(this.moi, x, y)));
    const pont = (c) => {
      if (tient(c.tx, c.ty) || DIRS.some(([dx, dy]) => tient(c.tx + dx, c.ty + dy))) return null;
      // (Les quatre côtés d'abord : une case droite plutôt qu'un biais.)
      for (const d of [0, 2, 4, 6, 1, 3, 5, 7]) {
        const [dx, dy] = DIRS[d], x = c.tx + dx, y = c.ty + dy;
        if (!dansLaLigne.has(x + ',' + y) && map.inBounds(x, y) && tient(x + dx, y + dy)) return { tx: x, ty: y };
      }
      return null;
    };
    const avant = pont(cases[0]), apres = pont(cases[cases.length - 1]);
    return [...(avant ? [avant] : []), ...cases, ...(apres ? [apres] : [])];
  }

  calculer() {
    const enCours = this.doigt && this.glisse ? this.aimanter(tracer(this.doigt)) : [];
    this.plan = this.monde.remparts.plan(this.moi, [...this.cases(), ...enCours], this.portails());
    this.jeu.traceChange?.(this);
  }

  /** Ce que les ressources permettent d'en bâtir : le nombre de morceaux, sur le total. */
  bilan() {
    const { plan } = this, total = plan.murs + plan.portails;
    return { total, payes: total - this.cheres().size, cout: plan.cout, trous: plan.trous };
  }

  /** Les cases du plan que les ressources ne paient pas encore : elles sont en doré, et « Bâtir » s'arrête avant. */
  cheres() {
    if (this.cheresVues && this.cheresVues.a === this.monde.time && this.cheresVues.plan === this.plan) return this.cheresVues.cases;
    const reste = { ...this.monde.players[this.moi].resources }, cases = new Set();
    for (const c of this.plan.cases) {
      const def = BUILDING_TYPES[c.etat];
      if (!def) continue;
      if (canAfford(reste, def.cost)) for (const r in def.cost) reste[r] -= def.cost[r]; else cases.add(c);
    }
    this.cheresVues = { a: this.monde.time, plan: this.plan, cases };
    return cases;
  }

  /** À chaque image : un doigt qui trace, tenu au bord de l'écran, fait avancer la vue ; la ligne suit. */
  animer(dt) {
    this.depuis = (this.depuis || 0) + dt;
    if (this.depuis > 0.5) { this.depuis = 0; if (this.cheres().size !== this.dernieres) { this.dernieres = this.cheres().size; this.jeu.traceChange?.(this); } }   // du bois est rentré : « Bâtir » va plus loin
    if (!this.doigt || !this.glisse || !this.ecran) return;
    const { camera } = this.jeu, { x, y } = this.ecran;
    const haut = 58, bas = camera.viewHeight - (this.jeu.ui.hauteurDuBas?.() || 0);
    const pousse = (v, min, max) => (v < min + BORD ? (min + BORD - v) / BORD : v > max - BORD ? (max - BORD - v) / BORD : 0);
    const dx = Math.max(-1, Math.min(1, pousse(x, 0, camera.viewWidth))), dy = Math.max(-1, Math.min(1, pousse(y, haut, bas)));
    if (!dx && !dy) return;
    camera.panByScreen(dx * DEFILEMENT * dt, dy * DEFILEMENT * dt);
    this.suivre(x, y);
  }
}
