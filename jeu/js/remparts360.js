// ---------------------------------------------------------------------------
// Les remparts dans la vue à 360°.
//
// Tout un rempart sort d'un seul modèle par peuple (assets/vue360/…remparts.bin,
// cuit par atelier-blender/scripts/remparts360.py), dont chaque pièce est une
// plage de facettes (`pieces`, modeles.json). Une case de mur est faite de deux
// BRAS, du milieu au bord, vers deux des huit directions ; aux angles, aux
// bouts et au bord d'un portail, un nœud les coiffe. Ce sont les mêmes formes
// qu'en vue classique (formeDe, remparts-dessin.js). Toutes les pièces pareilles
// se dessinent d'un seul coup : cent cases de mur ne coûtent que quelques appels.
//
// Au sol, leur terre battue et leur ombre sont peintes par le jeu sur une seule
// nappe, refaite quand un morceau change.
// ---------------------------------------------------------------------------

import * as T from './vendor/trois-vue.min.js';
import { TILE } from './config.js';
import { DIRS } from './remparts.js';
import { battantDe, dessinerSolDesRemparts, etatDe, forme, piecesDuPlan, tourEnLigne } from './remparts-dessin.js';
import { spriteDe } from './sprites.js';

const BATI = 13 / TILE;            // une unité de l'atelier, en cases (js/vue360.js)
const AXES = ['ns', 'd2', 'eo', 'd1'];
const PANS = [3, 1, 1, 1];         // combien de pans différents, par état (remparts360.py, VARIE)
const TOUR_SEULE = 27 / TILE;      // un portail sans mur à côté : sa tour, serrée contre le passage
const FINESSE = 52;                // points d'écran par case, en dessous desquels la version légère suffit
const HAUTS = { mur: 1.65, noeud: 2.05, portail: 2.25, tour: 3.9 };   // en cases : où se posent jauges et barres de vie
const NAPPE = 24;                  // points de la nappe par case, au plus
const NAPPE_MAX = 1536;
const reste = (v, n) => ((v % n) + n) % n;

/** Une pièce, toutes ses poses du moment. */
class Serie {
  constructor(vue, f, nom, matiere) {
    this.vue = vue; this.n = 0; this.place = 0; this.poses = null;
    const plage = (index, [debut, nombre]) => {
      const g = new T.BufferGeometry();
      g.setAttribute('position', f.g.attributes.position); g.setAttribute('uv', f.g.attributes.uv); g.setIndex(index); g.setDrawRange(debut, nombre);
      return g;
    };
    this.pres = { g: plage(f.g.index, f.r.pieces[nom]), m: null, n: 0 };
    this.loin = f.loin && f.r.loins ? { g: plage(f.loin.index, f.r.loins[nom]), m: null, n: 0 } : null;
    this.matiere = matiere;
    this.agrandir(16);
  }

  agrandir(place) {
    for (const s of [this.pres, this.loin]) {
      if (!s) continue;
      const avant = s.m, m = s.m = new T.InstancedMesh(s.g, this.matiere, place);
      m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.frustumCulled = false; m.matrixAutoUpdate = false;
      if (avant) { m.instanceMatrix.array.set(avant.instanceMatrix.array); this.vue.scene.remove(avant); avant.dispose(); }
      this.vue.scene.add(m);
    }
    this.place = place;
  }

  /** `a`, `b`, `c`, `d` : ce que deviennent l'est et le sud de la pièce (un quart de tour de battant, un bras allongé). */
  poser(x, y, z, leger, a = 1, b = 0, c = 0, d = 1) {
    if (this.pres.n >= this.place || (this.loin && this.loin.n >= this.place)) this.agrandir(this.place * 2);
    const s = leger && this.loin ? this.loin : this.pres, M = s.m.instanceMatrix.array, o = 16 * s.n++;
    M[o] = a * BATI; M[o + 1] = 0; M[o + 2] = b * BATI; M[o + 3] = 0; M[o + 4] = 0; M[o + 5] = BATI; M[o + 6] = 0; M[o + 7] = 0;
    M[o + 8] = c * BATI; M[o + 9] = 0; M[o + 10] = d * BATI; M[o + 11] = 0; M[o + 12] = x; M[o + 13] = y; M[o + 14] = z; M[o + 15] = 1;
  }

  envoyer() {
    for (const s of [this.pres, this.loin]) {
      if (!s) continue;
      const { m, n } = s;
      m.count = n; m.visible = n > 0; s.n = 0;
      if (!n) continue;
      m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n * 16); m.instanceMatrix.needsUpdate = true;
    }
  }
}

export class Remparts360 {
  constructor(vue) { this.vue = vue; this.kits = new Map(); this.series = new Map(); this.signature = null; this.nappe = null; }

  /** Le modèle de ce peuple ; un peuple qui n'a pas encore les siens prend ceux des Atlantes. */
  nomDuKit(civ) { const propre = civ === 'solarien' ? 'solariens-remparts' : `${civ}s-remparts`; return this.vue.registre[propre] ? propre : 'remparts'; }

  /** Les pièces d'un peuple dans un camp : `voir` 0 bleu, 1 rouge, 2 la transparence d'un aperçu. */
  kit(civ, voir) {
    const nom = this.nomDuKit(civ), cle = `${nom}/${voir}`;
    let k = this.kits.get(cle);
    if (k) return k;
    const f = this.vue.formePrete(nom);
    if (!f) return null;
    const matiere = this.vue.matieres.modele(f);
    matiere.uniforms.adverse.value = voir === 1 ? 1 : 0; matiere.uniforms.spectre.value = voir === 2 ? 1 : 0;
    this.kits.set(cle, k = { cle, f, matiere });
    return k;
  }

  poser(k, piece, x, z, y = 0, a, b, c, d) {
    if (!k.f.r.pieces[piece]) return;
    const cle = `${k.cle}/${piece}`;
    let s = this.series.get(cle);
    if (!s) this.series.set(cle, s = new Serie(this.vue, k.f, piece, k.matiere));
    s.poser(x, y, z, this.leger(x, z), a, b, c, d);
  }

  /** De loin, les facettes seraient plus fines que les points de l'écran. */
  leger(x, z) { const { r, densite } = this.vue; return (r.K * densite) / Math.hypot(x - r.px, 1 - r.py, z - r.pz) < FINESSE; }

  // --- Ce qui est debout -------------------------------------------------------

  /** Ce bâtiment est-il l'affaire des remparts ? Alors il est posé — un mur, un portail, une tour prise dans la ligne. */
  prend(b) {
    const { vue } = this, { monde } = vue;
    if (b.type === 'tower') {
      if (!b.complete || !tourEnLigne(monde, b)) return false;
      const k = this.kit(b.player.civ, monde.bordDe(b.playerIndex) === 0 ? 0 : 1);
      if (!k) return false;
      if (vue.dansLeCadre(b.x / TILE, 2, b.y / TILE, 3)) this.poser(k, 'tour', b.x / TILE, b.y / TILE);
      return true;
    }
    if (!b.def.rempart) return false;
    const k = this.kit(b.player.civ, monde.bordDe(b.playerIndex) === 0 ? 0 : 1);
    if (k && vue.dansLeCadre(b.x / TILE, 1, b.y / TILE, 2.4)) this.poserMorceau(k, b, (x, y) => monde.remparts.tenant(x, y, monde.remparts.equipeDe(b.playerIndex)));
    return true;
  }

  poserMorceau(k, b, voisin) {
    const x = b.x / TILE, z = b.y / TILE, etat = etatDe(b);
    if (etat < 0) { this.poser(k, 'piquets', x, z); return; }
    if (b.def.portail) { this.poserPortail(k, b, voisin, x, z, etat); return; }
    const f = forme(this.vue.rendu, b);
    for (let d = 0; d < 8; d++) {
      if (!(f.bits & (1 << d))) continue;
      const [dx, dy] = DIRS[d], v = voisin(b.tx + dx, b.ty + dy), pan = reste(d % 4 === 0 ? b.ty : b.tx, 4);
      const nom = `bras${etat}${PANS[etat] === 1 ? 0 : pan === 1 ? 1 : pan === 3 ? 2 : 0}-${d}`;
      if (v && v.type === 'tower') {   // il s'allonge un peu, jusque sous le talus du bastion
        const q = 0.13 / (dx && dy ? 2 : 1);
        this.poser(k, nom, x, z, 0, 1 + q * dx * dx, q * dx * dy, q * dx * dy, 1 + q * dy * dy);
      } else this.poser(k, nom, x, z);
      if (etat < 2 && v && v.def.rempart && !v.complete) this.poser(k, `bout-${d}`, x, z);   // le voisin n'est pas monté : on voit la tranche
    }
    if (f.noeud) this.poser(k, f.noeud + etat, x, z);
  }

  poserPortail(k, b, voisin, x, z, etat) {
    const o = AXES[b.axe] || 'eo';
    this.poser(k, `porte${etat < 2 ? 0 : etat}-${o}`, x, z);
    if (etat < 2) {
      const t = battantDe(this.vue.monde, b, this.vue.image, this.vue.dt);
      for (const cote of ['g', 'd']) {
        const nom = `vantail-${o}-${cote}`, [gx, gz, sx, sz, angle] = k.f.r.gonds[nom], c = Math.cos(angle * t), s = Math.sin(angle * t);
        // Le battant tourne autour de ses gonds, qui glissent un peu vers le dedans.
        this.poser(k, nom, x + (gx + sx * t - (c * gx + s * gz)) * BATI, z + (gz + sz * t - (c * gz - s * gx)) * BATI, 0, c, -s, s, c);
      }
    }
    for (const d of [b.axe, b.axe + 4]) {   // de ce côté, l'eau ou un arbre : la tour est au portail
      const [dx, dy] = DIRS[d];
      if (!voisin(b.tx + dx, b.ty + dy)) this.poser(k, `tourPorte${etat}`, x + dx * TOUR_SEULE, z + dy * TOUR_SEULE);
    }
  }

  /** À quelle hauteur s'arrête ce morceau, en cases — 0 si ce n'est pas un rempart. */
  haut(b) {
    if (b.type === 'tower') return b.complete && b.enLigne ? HAUTS.tour : 0;
    if (!b.def.rempart) return 0;
    const etat = etatDe(b);
    return etat < 0 ? 0.25 : etat === 2 ? 0.6 : etat === 3 ? 1.2 : b.def.portail ? HAUTS.portail : b.forme?.noeud ? HAUTS.noeud : HAUTS.mur;
  }

  // --- L'aperçu --------------------------------------------------------------------

  apercu(g) {
    const { monde } = this.vue, { remparts } = monde, moi = monde.humanIndex, joueur = monde.players[moi], plan = g.trace ? g.trace.plan : g.plan;
    const k = plan && this.kit(joueur.civ, 2);
    if (!k) return;
    const prevus = plan.pieces_ || (plan.pieces_ = piecesDuPlan(remparts, plan, joueur, moi, remparts.equipeDe(moi)));
    for (const b of prevus) this.poserMorceau(k, b, b.voisin_);
  }

  /** Les cases du plan, peintes au sol : vertes, dorées si les ressources manquent, rouges et barrées si rien ne peut s'y bâtir. */
  casesDeLApercu(g) {
    const { vue } = this, { ctx } = vue, plan = g.trace ? g.trace.plan : g.plan, cheres = g.trace && g.trace.cheres();
    if (!plan) return;
    for (const c of plan.cases) {
      if (c.etat === 'deja' || !vue.dansLeCadre(c.tx + 0.5, 0, c.ty + 0.5, 1)) continue;
      const x = c.tx * TILE, y = c.ty * TILE;
      if (!vue.tracerAuSol(vue.coins(x, y, TILE), true)) continue;
      ctx.fillStyle = c.etat === 'non' ? 'rgba(224,70,58,0.55)' : c.etat === 'appui' ? 'rgba(255,255,255,0.18)' : cheres && cheres.has(c) ? 'rgba(240,184,70,0.42)' : 'rgba(122,209,122,0.26)';
      ctx.fill();
      if (c.etat !== 'non') continue;
      ctx.strokeStyle = '#ffdad4'; ctx.lineWidth = 2;
      for (const t of [[[x + 10, y + 10], [x + 22, y + 22]], [[x + 22, y + 10], [x + 10, y + 22]]]) if (vue.tracerAuSol(t)) ctx.stroke();
    }
  }

  // --- Au sol ---------------------------------------------------------------------------

  /** La nappe de terre battue et d'ombre, refaite quand un morceau se pose, monte, s'abîme, tombe, ou entre dans la vue. */
  finir() {
    const { vue } = this, { monde, rendu } = vue, { remparts } = monde;
    if (!remparts.nombre) { if (this.nappe) this.nappe.visible = false; this.signature = null; return; }
    let s = remparts.version | 0, x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const b of remparts.pieces.values()) {
      if (b.dead || !vue.seVoit(b)) continue;
      s = (Math.imul(s, 31) + b.id * 8 + etatDe(b)) | 0;
      x0 = Math.min(x0, b.tx); y0 = Math.min(y0, b.ty); x1 = Math.max(x1, b.tx + 1); y1 = Math.max(y1, b.ty + 1);
    }
    for (const p of monde.players) s = (Math.imul(s, 31) + (spriteDe('remparts', p.civ)?.pret ? 1 : 0)) | 0;   // (la terre battue vient de la planche du jeu, dès qu'elle est là)
    if (s === this.signature) return;
    this.signature = s;
    if (x1 < x0) { if (this.nappe) this.nappe.visible = false; return; }
    x0 -= 2; y0 -= 2; x1 += 4; y1 += 2;   // (l'ombre d'une tour s'étend de deux cases vers l'est)
    const l = x1 - x0, h = y1 - y0, e = Math.min(NAPPE, NAPPE_MAX / Math.max(l, h)) / TILE, W = Math.ceil(l * TILE * e), H = Math.ceil(h * TILE * e);
    if (!this.nappe || this.toile.width !== W || this.toile.height !== H) {
      if (this.nappe) { vue.scene.remove(this.nappe); this.nappe.material.dispose(); this.nappe.geometry.dispose(); this.texture.dispose(); }
      this.toile = document.createElement('canvas'); this.toile.width = W; this.toile.height = H;
      const t = this.texture = new T.Texture(this.toile);
      t.flipY = false; t.premultiplyAlpha = true; t.colorSpace = T.NoColorSpace; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false;
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1]), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 3, 1, 1, 3, 2]);
      this.nappe = new T.Mesh(g, vue.matieres.nappe(t));
      this.nappe.frustumCulled = false; this.nappe.matrixAutoUpdate = false; this.nappe.renderOrder = 1; vue.scene.add(this.nappe);
    }
    const ctx = this.toile.getContext('2d'), avant = [rendu.ctx, rendu.versToile];
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H);
    ctx.setTransform(e, 0, 0, e, -x0 * TILE * e, -y0 * TILE * e);
    rendu.ctx = ctx; rendu.versToile = { echelle: e, x: -x0 * TILE * e, y: -y0 * TILE * e };
    try { dessinerSolDesRemparts(rendu, { left: x0 * TILE, right: x1 * TILE, top: y0 * TILE, bottom: y1 * TILE }, { sansPiquets: true }); } finally { [rendu.ctx, rendu.versToile] = avant; }
    this.texture.needsUpdate = true;
    this.nappe.visible = true;
    this.nappe.matrix.makeScale(W / (TILE * e), 1, H / (TILE * e)).setPosition(x0, 0.02, y0); this.nappe.matrixWorld.copy(this.nappe.matrix);
  }

  envoyer() { for (const s of this.series.values()) s.envoyer(); }
}
