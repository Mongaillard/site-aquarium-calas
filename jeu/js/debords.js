// debords.js — on ne marche pas dans les murs.
//
// Un bâtiment réserve un carré de cases, mais ses ailes, ses tours et ses angles en dépassent : une troupe qui longeait son
// flanc traversait la muraille. Les cases où il se dresse vraiment quelque chose à hauteur d'homme sont relevées une fois pour
// toutes sur les modèles (atelier-blender/vue-360/debords.py) ; ici, la carte de celles de la partie en cours.
//
// Elles ne sont pas FERMÉES : entre deux bâtiments serrés, il faut bien que l'on passe. Les chemins en font le tour quand ils
// le peuvent, comme d'une zone battue (voir COUT_ZONE, js/pathfinding.js), et personne ne s'y arrête de lui-même.

import { DEBORDS } from './debords-planche.js';

const PEUPLES = { atlante: 'atlantes', solarien: 'solariens', orque: 'orques', mage: 'mages', boreen: 'boreens', mort: 'morts', samourai: 'atlantes', ocelan: 'atlantes' };   // (les Kazéens et les Océlans empruntent les images des Atlantes, en attendant les leurs)
export const MUR = 2;             // le niveau de ces cases pour les chemins : huit cases de détour

export class Debords {
  constructor(world) {
    this.world = world;
    this.version = 0;
    this.perime = true;           // un bâtiment vient de s'achever, de tomber ou d'être repris : à relever
    this.releve = null;
    this.unions = new Map();      // joueur -> ses zones évitées réunies à celles-ci
  }

  /** Une case par octet : MUR ou 0 — ou null tant que rien ne dépasse. Relevé à la demande, jamais en retard d'un pas : une partie reprise se rejoue à l'identique. */
  get cases() {
    if (!this.perime) return this.releve;
    this.perime = false; this.version++; this.releve = null;
    const { map, buildings } = this.world;
    for (const b of buildings) {
      const depasse = b.complete && !b.dead && this.de(b);
      if (!depasse) continue;
      this.releve ||= new Uint8Array(map.w * map.h);
      for (const [x, y] of depasse) if (map.inBounds(b.tx + x, b.ty + y)) this.releve[map.idx(b.tx + x, b.ty + y)] = MUR;
    }
    return this.releve;
  }

  /** Les cases où ce bâtiment dépasse, depuis son coin — ou rien. */
  de(b) { return b.player ? DEBORDS[PEUPLES[b.player.civ]]?.[b.type] : undefined; }

  /** Ce point est-il dans un mur ? */
  en(x, y, TILE) {
    const { map } = this.world, { cases } = this, tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    return !!cases && map.inBounds(tx, ty) && cases[map.idx(tx, ty)] !== 0;
  }

  /** Ce que les chemins d'un camp contournent : ces murs, et les cases que ce camp évite (`zone`, ou null). */
  avec(joueur, zone) {
    const murs = this.cases;
    if (!zone || !murs) return zone || murs;
    let u = this.unions.get(joueur);
    if (!u || u.zone !== zone || u.version !== this.version) {
      const cases = zone.slice();
      for (let i = 0; i < cases.length; i++) if (murs[i] > cases[i]) cases[i] = murs[i];
      this.unions.set(joueur, u = { zone, version: this.version, cases });
    }
    return u.cases;
  }
}
