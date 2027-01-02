// ---------------------------------------------------------------------------
// L'image des pièces de collection : l'emblème (une case de sa planche), le
// cadre (un anneau d'orfèvre, une case de assets/interface/cadres.webp), la
// bannière (un motif de héraldique sous les plis d'une étoffe), et le blason
// qu'ils composent avec le titre.
//
// Rien que du texte HTML et SVG, sans accès à la page : ces fonctions se
// vérifient hors du navigateur. Les couleurs, les motifs et les anneaux
// viennent de js/collections-config.js.
// ---------------------------------------------------------------------------

import { PIECES, BLASON_DE_DEPART, piece as pieceDuJeu, composerTitre } from './collections-config.js';
import { txt } from './langue.js';

const n = (v) => Math.round(v * 100) / 100;

/** Le peuple dont les teintures montrent le soldat (voir reglerPeupleDesTeintures). */
let peuple = 'atlante';
/** Les peuples qui ont leurs images de teinture (assets/teintures). */
const PEUPLES_TEINTS = ['atlante', 'solarien', 'orque', 'mage', 'boreen', 'mort', 'samourai', 'ocelan'];
/** Dit de quel peuple montrer le soldat sur les vignettes des teintures. */
export function reglerPeupleDesTeintures(civ) { peuple = PEUPLES_TEINTS.includes(civ) ? civ : 'atlante'; }
/** L'image d'une matière (clé de js/teintures.js, ou « origine ») sur le soldat du peuple choisi. */
export const imageDeTeinture = (matiere) => `assets/teintures/${matiere}-${peuple}.webp`;
/** La vignette des troupes telles qu'elles sont peintes : le choix « sans teinture ». */
export const htmlSansTeinture = () => `<span class="piece-vignette piece-teinture"><img src="${imageDeTeinture('origine')}" alt="" decoding="async"></span>`;

// --- L'emblème ---------------------------------------------------------------

/**
 * Un emblème : une case de sa planche 3 × 3, montrée par son fond (la
 * feuille de style fixe la taille de `.piece-embleme`). `manque` : on ne l'a
 * pas — il se montre en gravure pâle.
 */
export function htmlEmbleme(id, { manque = false, classe = '' } = {}) {
  const p = pieceDuJeu(id);
  if (!p || p.genre !== 'embleme') return `<span class="piece-embleme vide ${classe}"></span>`;
  const x = (p.rang % 3) * 50, y = Math.floor(p.rang / 3) * 50;
  return `<span class="piece-embleme ${manque ? 'manque' : ''} ${classe}" role="img" aria-label="${p.nom}" style="background-image:url(${p.planche});background-position:${x}% ${y}%"></span>`;
}

// --- Le cadre --------------------------------------------------------------------

/** Les anneaux de assets/interface/cadres.webp (4 × 4), dans l'ordre des cases : atelier-blender/scripts/objets3d.py les modèle. */
export const ANNEAUX = ['depart', 'bassecour', 'maree', 'sables', 'chantier', 'gaffes', 'monstres', 'banquet', 'cour', 'citrouilles', 'tournoi', 'froid', 'or', 'orichalque', 'legendes', 'pionnier'];

/** L'anneau d'un cadre (une case de la planche, que la feuille de style dimensionne). L'emblème se glisse dessous (voir htmlMedaillon). */
export function htmlCadre(id) {
  const p = pieceDuJeu(id) || PIECES[BLASON_DE_DEPART.cadre], i = Math.max(0, ANNEAUX.indexOf(p.anneau));
  return `<span class="piece-cadre" aria-hidden="true" style="background-position:${n((i % 4) * 100 / 3)}% ${n(Math.floor(i / 4) * 100 / 3)}%"></span>`;
}

// --- La bannière -----------------------------------------------------------------

/** Les motifs de bannière que l'on sait tracer. */
export const MOTIFS = ['uni', 'bandes', 'losanges', 'vagues', 'rayons', 'chevrons', 'damier', 'ecailles', 'etoiles'];

/** Une étoile à cinq branches, centrée, de rayon `r`. */
function etoile(cx, cy, r) {
  const points = [];
  for (let i = 0; i < 10; i++) {
    const rayon = i % 2 ? r * 0.45 : r, a = (i / 10) * 2 * Math.PI;
    points.push(`${n(cx + rayon * Math.sin(a))},${n(cy - rayon * Math.cos(a))}`);
  }
  return `<polygon points="${points.join(' ')}"/>`;
}

/** Les formes d'un motif sur une bande de 300 × 80, à peindre de la couleur du trait. */
function formes(motif) {
  const f = [];
  if (motif === 'bandes') {
    for (let x = -80; x < 320; x += 48) f.push(`<polygon points="${x},80 ${x + 24},80 ${x + 104},0 ${x + 80},0"/>`);
  } else if (motif === 'losanges') {
    for (let l = 0; l < 3; l++) for (let x = 0; x <= 300; x += 24) f.push(`<polygon points="${x},${l * 32 - 4} ${x + 9},${l * 32 + 12} ${x},${l * 32 + 28} ${x - 9},${l * 32 + 12}"/>`);
  } else if (motif === 'vagues') {
    for (let l = 0; l < 3; l++) {
      let d = `M-20 ${22 + l * 26}`;
      for (let x = -20; x < 320; x += 40) d += `q10 -14 20 0t20 0`;
      f.push(`<path d="${d}" fill="none" stroke-width="7" stroke-linecap="round"/>`);
    }
  } else if (motif === 'rayons') {
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * 2 * Math.PI, b = ((i + 0.5) / 12) * 2 * Math.PI;
      f.push(`<polygon points="150,40 ${n(150 + 340 * Math.cos(a))},${n(40 + 340 * Math.sin(a))} ${n(150 + 340 * Math.cos(b))},${n(40 + 340 * Math.sin(b))}"/>`);
    }
  } else if (motif === 'chevrons') {
    for (let x = -40; x < 320; x += 44) f.push(`<polygon points="${x},0 ${x + 20},0 ${x + 60},40 ${x + 20},80 ${x},80 ${x + 40},40"/>`);
  } else if (motif === 'damier') {
    for (let l = 0; l < 4; l++) for (let x = l % 2 ? 20 : 0; x < 300; x += 40) f.push(`<rect x="${x}" y="${l * 20}" width="20" height="20"/>`);
  } else if (motif === 'ecailles') {
    for (let l = 0; l < 5; l++) for (let x = l % 2 ? 0 : -20; x <= 300; x += 40) f.push(`<path d="M${x} ${l * 20 - 4}a20 20 0 0 0 40 0" fill="none" stroke-width="5"/>`);
  } else if (motif === 'etoiles') {
    for (let l = 0; l < 3; l++) for (let x = l % 2 ? 50 : 20; x <= 300; x += 60) f.push(etoile(x, 14 + l * 26, l % 2 ? 9 : 6.5));
  }
  return f.join('');
}

/** Une bannière, en SVG (300 × 80, recadrée par ce qui la contient) : son fond, son motif, et les plis de l'étoffe par-dessus. */
export function svgBanniere(id) {
  const p = pieceDuJeu(id) || PIECES[BLASON_DE_DEPART.banniere];
  return `<svg class="piece-banniere" viewBox="0 0 300 80" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="300" height="80" fill="${p.fond}"/><g fill="${p.trait}" stroke="${p.trait}" stroke-width="0">${formes(p.motif)}</g><image href="assets/interface/etoffe.webp" width="300" height="80" preserveAspectRatio="none"/></svg>`;
}

// --- Le blason -------------------------------------------------------------------

/** Le médaillon : l'emblème, et l'anneau du cadre par-dessus. */
export function htmlMedaillon(blason, classe = '') {
  const b = blason || BLASON_DE_DEPART;
  // (Sans emblème : un point d'interrogation, qui invite à en poser un.)
  return `<span class="blason-medaillon ${classe}">${b.embleme ? htmlEmbleme(b.embleme) : '<b class="blason-vide" aria-hidden="true">?</b>'}${htmlCadre(b.cadre)}</span>`;
}

/** Le titre d'un blason : son grade, puis son épithète (une autre langue les range à sa façon : voir composerTitre). */
export function titreDuBlason(blason) {
  const b = blason || BLASON_DE_DEPART;
  const grade = pieceDuJeu(b.grade) || PIECES[BLASON_DE_DEPART.grade];
  const epithete = pieceDuJeu(b.epithete);
  return composerTitre(grade.nom, epithete ? epithete.nom : null);
}

/** La carte de joueur : la bannière en fond, le médaillon, le titre, et une ligne en dessous (`sous`, du HTML). */
export function htmlBlason(blason, { sous = '', classe = '' } = {}) {
  const b = blason || BLASON_DE_DEPART;
  return `<span class="blason ${classe}">${svgBanniere(b.banniere)}${htmlMedaillon(b)}<span class="blason-texte"><b>${titreDuBlason(b)}</b>${sous ? `<small>${sous}</small>` : ''}</span></span>`;
}

/** Une pièce seule, pour une liste : l'emblème, le cadre vide, un morceau de bannière, le soldat d'une teinture, ou le mot d'un titre. */
export function htmlPiece(id, { manque = false } = {}) {
  const p = pieceDuJeu(id);
  if (!p) return '';
  if (p.genre === 'embleme') return htmlEmbleme(id, { manque });
  if (p.genre === 'cadre') return `<span class="piece-vignette ${manque ? 'manque' : ''}">${htmlCadre(id)}</span>`;
  if (p.genre === 'banniere') return `<span class="piece-vignette piece-fanion ${manque ? 'manque' : ''}">${svgBanniere(id)}</span>`;
  // (Une teinture se montre toujours en couleurs : on voit ce qu'on achète.)
  if (p.genre === 'teinture') return `<span class="piece-vignette piece-teinture" style="--pastille:${p.pastille}"><img src="${imageDeTeinture(p.matiere)}" alt="" decoding="async"></span>`;
  return `<span class="piece-vignette piece-mot ${manque ? 'manque' : ''}"><b>${p.genre === 'grade' ? p.nom : txt`… ${p.nom}`}</b></span>`;
}
