// ---------------------------------------------------------------------------
// Le cerf, la biche et le cochon à l'écran : quel geste, à quel instant. Les
// deux vues s'en servent — la classique pour choisir une image dans les
// planches de l'atelier (assets/troupes/cerf…), la vue à 360° pour plier un
// vrai squelette (js/vue360.js, Troupeau).
//
// Rien ici ne touche à la partie : une harde se déplace comme avant.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';

/** L'image d'un type d'unité : un cerf sur trois porte des bois, les autres sont des biches. */
export const aspectDe = (u) => (u.type === 'deer' && u.id % 3 !== 0 ? 'doe' : u.type);

// Le geste « repos » de l'atelier (atelier-blender/scripts/betes_gestes.py, broute) : la tête au sol, puis elle se
// relève, écoute, et s'y remet. Ses instants, en parts du geste :
const LEVE = 0.52, HAUTE = 0.66, REBAISSE = 0.86, POSEE = 0.98;

/**
 * Où en est une bête à l'arrêt, de 0 à 1. Elle s'arrête la tête haute, puis broute ; une bête sauvage qui va repartir
 * (`depart` : dans combien de secondes) relève d'abord la tête. `e` : ce qu'on retient d'une image à l'autre. Pure.
 */
export function phaseDeRepos(e, t, duree, depart = Infinity) {
  const libre = (HAUTE + (t - e.arret) / duree) % 1;
  if (!(depart < (HAUTE - LEVE) * duree + 0.35)) { e.leve = null; return libre; }
  if (!e.leve) {
    const de = libre >= LEVE && libre < REBAISSE ? libre : libre >= REBAISSE && libre < POSEE ? LEVE + (POSEE - libre) : LEVE;
    e.leve = { t, de };
  }
  return Math.min(REBAISSE - 0.02, e.leve.de + (t - e.leve.t) / duree);
}

/** Le geste d'une bête à cet instant : `{ clip, image, angle }`, comme Renderer.poseModele3D. `position` : positionImage (render.js). */
export function poseBete(u, clips, anim, t, position) {
  const e = u._bete || (u._bete = { arret: t - (u.id % 11) * 0.37 * clips.repos.duree, leve: null });
  if (anim.avance) {
    e.arret = null; e.leve = null;
    const clip = u.fleeTimer > 0 && clips.course ? clips.course : clips.marche;
    return { clip, image: (((anim.distance || 0) / clip.cycle) % 1) * clip.images, angle: u.facing };
  }
  if (e.arret === null) e.arret = t;
  const depart = u.sauvage ? Math.max(0, u.wanderTimer) : Infinity;
  return { clip: clips.repos, image: position(clips.repos, phaseDeRepos(e, t, clips.repos.duree, depart) * clips.repos.duree), angle: u.facing };
}

/**
 * Le corps d'une carcasse : où il est tombé, tourné vers où, et depuis quand (Infinity : depuis toujours). Une partie
 * sauvée avant que les carcasses ne le retiennent : au milieu de sa case, le cap tiré de sa variante.
 */
export function corpsDe(res, maintenant) {
  const c = res.corps;
  if (!c) return { aspect: res.gibier, x: (res.tx + 0.5) * TILE, y: (res.ty + 0.5) * TILE, cap: ((res.variant || 0) % 8) * (Math.PI / 4), depuis: Infinity };
  return { aspect: c.aspect, x: c.x, y: c.y, cap: c.cap, depuis: c.t === undefined ? Infinity : Math.max(0, maintenant - c.t) };
}

/** À mesure qu'on la dépèce, il en reste moins. */
export const resteDe = (res) => 0.78 + 0.22 * Math.min(1, res.max ? res.amount / res.max : 1);
