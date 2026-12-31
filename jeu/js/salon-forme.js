// ---------------------------------------------------------------------------
// Ce que le jeu et le relais des parties en ligne disent de la même façon : les
// codes de salon, les noms, le rythme des tours, les façons de jouer ensemble.
// Ce module n'importe rien : le relais (serveur/) s'en sert aussi.
// ---------------------------------------------------------------------------

/** La version de ce que le jeu et le relais se disent. À changer dès qu'un message change de forme. */
export const PROTOCOLE = 1;

/** Un tour : tant de pas de simulation (1/20 s chacun), soit tant de millisecondes. */
export const PAS_PAR_TOUR = 3, DUREE_DU_TOUR = 150;
/** Chacun dit son empreinte tous les tant de tours (3 secondes) : c'est aussi ce qui dit au relais où il en est. */
export const TOURS_PAR_EMPREINTE = 20;

// Ni voyelle (aucun mot ne se forme), ni caractère qu'on confond à l'oreille ou à l'œil : 0/O, 1/I/L, 2/Z, 5/S, 8/B…
const LETTRES = 'BCDFGHJKMNPQRTVWXY234679';
export const LONGUEUR_DU_CODE = 5;

/** Un code neuf ; `alea()` rend un nombre entre 0 et 1. */
export function codeNeuf(alea) {
  let code = '';
  for (let i = 0; i < LONGUEUR_DU_CODE; i++) code += LETTRES[Math.floor(alea() * LETTRES.length)];
  return code;
}

/** Ce que le joueur a tapé, ou ce que porte un lien, remis en forme — ou null si ce ne peut pas être un code. */
export function lireCode(texte) {
  const code = String(texte ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/8/g, 'B').replace(/Z/g, '2');
  return code.length === LONGUEUR_DU_CODE && [...code].every((c) => LETTRES.includes(c)) ? code : null;
}

/** Un nom de joueur : des lettres, des chiffres, et rien qui puisse se prendre pour autre chose (il s'affiche chez les autres). */
export function nomLisible(nom) {
  return String(nom ?? '').normalize('NFC').replace(/[^\p{L}\p{N} .'’_-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 16);
}

/**
 * Les façons de jouer ensemble. `places` : l'équipe de chaque place, et si quelqu'un peut la prendre — sinon, ou s'il n'y a
 * personne, un ordinateur la tient. `ordre` : dans lequel les places se remplissent.
 */
export const JEUX = {
  duel: { equipes: [0, 1], humains: [0, 1], ordre: [0, 1] },
  equipes: { equipes: [0, 0, 1, 1], humains: [0, 1, 2, 3], ordre: [0, 2, 1, 3] },
  ensemble: { equipes: [0, 0, 1, 1], humains: [0, 1], ordre: [0, 1] },
};

/** Un petit nom de réglage (un format, un peuple, un relief) : le relais n'en connaît pas la liste, le jeu vérifie. */
export const nomDeReglage = (v) => typeof v === 'string' && /^[a-zA-Z][a-zA-Z0-9-]{0,23}$/.test(v);
