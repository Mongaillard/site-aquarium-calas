// ---------------------------------------------------------------------------
// Les écrans des cartes du joueur : la tuile de l'accueil, « Mes cartes », la
// naissance d'une carte, et le lancement d'une partie dessus. Branchés sur les
// écrans de la progression (js/progression-ecrans.js), comme ceux des défis.
//
// Aucune règle ici : les cartes naissent et se rangent dans js/cartes.js, on les
// dessine dans js/atelier.js, on y joue par js/main.js.
// ---------------------------------------------------------------------------

import { MAP_SIZES, CLIMATS, GAME_MODES, DIFFICULTIES } from './config.js';
import { carteLue } from './carte-dessinee.js';
import { lireCartes, carteRangee, carteNeuve, rangerCarte, jeterCarte, copierCarte, ouvrirCarte, conseilsDe, garnirLesCamps, CARTES_MAX, DEPARTS } from './cartes.js';
import { paysageDe } from './climats.js';
import { iconeSVG } from './icones.js';
import { txt } from './langue.js';

/** Les outils prêtés : montrer, fermer (progression-ecrans.js) ; reglages, dessiner, atelierOuvert, lancer (main.js). */
let o = { montrer() {}, fermer() {}, reglages: () => ({}), dessiner() {}, atelierOuvert: () => false, lancer: () => 'refus' };
export function brancherCartes(outils) { o = { ...o, ...outils }; }

/** Le nom d'une carte est écrit par le joueur : il ne devient jamais du code de page. */
export const echapper = (texte) => String(texte).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/** Ce qu'est une carte, en une ligne : « Petite · Désert ». */
const enBref = (carte) => `${MAP_SIZES[carte.taille].name} · ${CLIMATS[carte.climat].name}`;

/** Les formats qui se jouent sur une carte dessinée : à deux camps, sans positions posées d'avance. */
export const formatsDeCarte = () => Object.values(GAME_MODES).filter((m) => !m.equipes && !m.positions);

const PAR_DEPART = () => ({
  vierge: { nom: txt('Page blanche'), desc: txt('De l’herbe, deux camps : tout est à toi') },
  terres: { nom: txt('Terres'), desc: txt('Forêts et étangs, tirés au sort') },
  cote: { nom: txt('Côte'), desc: txt('Une mer sur un bord, tirée au sort') },
  iles: { nom: txt('Îles'), desc: txt('Un archipel tiré au sort') },
});

// --- « Mes cartes » -----------------------------------------------------------------

export function ecranCartes(message = '', aJeter = '') {
  const cartes = lireCartes();
  if (!cartes.length && !message) { ecranNeuve(); return; }
  o.montrer(txt('Mes cartes'), `
    ${message ? `<p class="prog-annonce">${message}</p>` : ''}
    <button class="btn primary large cartes-neuve" data-act="carteNeuve">${txt('Nouvelle carte')}</button>
    <ul class="cartes-liste">${cartes.map((c) => `
      <li class="cartes-une">
        <canvas class="cartes-vue" data-carte="${echapper(c.id)}" width="96" height="96" aria-hidden="true"></canvas>
        <span class="cartes-texte"><b>${echapper(c.nom)}</b><small>${enBref(c)}</small></span>
        <span class="cartes-actions">
          <button class="btn small primary" data-act="carteJouer" data-arg="${echapper(c.id)}">${txt('Jouer')}</button>
          <button class="btn small" data-act="carteModifier" data-arg="${echapper(c.id)}">${txt('Dessiner')}</button>
          <button class="btn small ghost" data-act="carteCopier" data-arg="${echapper(c.id)}">${txt('Copier')}</button>
          <button class="btn small ${aJeter === c.id ? 'danger' : 'ghost'}" data-act="carteJeter" data-arg="${echapper(c.id)}" ${aJeter === c.id ? 'data-i="1"' : ''}>${aJeter === c.id ? txt('Toucher encore') : txt('Supprimer')}</button>
        </span>
      </li>`).join('')}</ul>`, { surPlace: true });
  peindreLesVues(cartes);
}

/** Les vignettes : la carte réduite, comme celle du coin de l'écran en partie. */
function peindreLesVues(cartes) {
  document.querySelectorAll('#progression canvas[data-carte]').forEach((toile) => {
    const lue = carteLue(cartes.find((c) => c.id === toile.dataset.carte));
    if (lue) peindreLaVue(toile, lue);
  });
}

export function peindreLaVue(toile, lue) {
  const { cote, terrain, listes, camps, climat } = lue, couleurs = paysageDe(climat).carte;
  toile.width = toile.height = cote;
  const g = toile.getContext('2d'), image = g.createImageData(cote, cote), d = image.data;
  const point = (i, [r, v, b]) => { d[i * 4] = r; d[i * 4 + 1] = v; d[i * 4 + 2] = b; d[i * 4 + 3] = 255; };
  terrain.forEach((t, i) => point(i, couleurs[t]));
  for (const [liste, couleur] of [['bois', [42, 94, 47]], ['or', [255, 214, 64]], ['baies', [209, 67, 74]], ['poissons', [214, 244, 250]]]) for (const i of listes[liste]) point(i, couleur);
  g.putImageData(image, 0, 0);
  camps.forEach((c, k) => {
    const r = cote / 22;
    g.fillStyle = '#17120e'; g.fillRect(c.tx - r - 1, c.ty - r - 1, 2 * r + 3, 2 * r + 3);
    g.fillStyle = k ? '#e2472b' : '#3aa0e8'; g.fillRect(c.tx - r, c.ty - r, 2 * r + 1, 2 * r + 1);
  });
}

// --- Naissance ------------------------------------------------------------------------

let neuve = null;

function ecranNeuve(message = '') {
  const cartes = lireCartes(), r = o.reglages();
  if (!neuve) neuve = { climat: CLIMATS[r.climat] ? r.climat : 'prairie', depart: 'vierge', taille: 'small' };
  const departs = PAR_DEPART();
  const choix = (cle, id, corps, classe = '') => `<button class="option ${classe} ${neuve[cle] === id ? 'active' : ''}" aria-pressed="${neuve[cle] === id}" data-act="carteChoix" data-arg="${cle}:${id}">${corps}</button>`;
  o.montrer(txt('Nouvelle carte'), `
    ${message ? `<p class="prog-annonce">${message}</p>` : ''}
    <h3>${txt('Paysage')}</h3>
    <div class="options cartes-climats">${Object.values(CLIMATS).map((c) => choix('climat', c.id, `<img src="assets/climats/vignette-${c.id}.webp" alt="" decoding="async"><span class="option-name">${c.name}</span>`, 'cartes-climat')).join('')}</div>
    <h3>${txt('Point de départ')}</h3>
    <div class="options cartes-departs">${DEPARTS.map((d) => choix('depart', d, `<span class="option-name">${departs[d].nom}</span><span class="option-desc">${departs[d].desc}</span>`)).join('')}</div>
    <h3>${txt('Taille')}</h3>
    <div class="options row cartes-tailles">${Object.values(MAP_SIZES).map((m) => choix('taille', m.id, `<span class="option-name">${m.name}</span><span class="option-desc">${m.tiles}×${m.tiles}</span>`, 'compact')).join('')}</div>
    <div class="modal-actions cartes-suite"><button class="btn primary large" data-act="carteCreer">${txt('Commencer à dessiner')}</button></div>`,
  { retour: cartes.length ? 'cartes' : null, surPlace: true });
}

/** Un nom pour commencer : « Ma carte 3 ». Le premier numéro libre. */
function nomLibre(cartes) {
  const pris = new Set(cartes.map((c) => c.nom));
  for (let k = 1; ; k++) { const nom = txt`Ma carte ${k}`; if (!pris.has(nom)) return nom; }
}

// --- Y jouer ---------------------------------------------------------------------------

let partie = null;

/** Ce que le jeu remarque avant qu'on joue, en phrases ; et s'il peut arranger les choses d'un toucher. */
/** Un « : » ne commence jamais une ligne : l'espace qui le précède ne se coupe pas. */
const ponctuer = (phrase) => phrase.replace(/ (?=[:;!?])/g, '\u00a0');

function htmlConseils(carte) {
  const { carte: map, betes } = ouvrirCarte(carte), conseils = conseilsDe(map, betes);
  if (!conseils.length) return '';
  const manque = (camp) => conseils.filter((c) => c.camp === camp).map((c) => ({ bois: txt('bois'), or: txt('or'), nourriture: txt('nourriture') }[c.quoi]));
  const phrases = [];
  if (conseils.some((c) => c.quoi === 'separes') && !partie.solo) phrases.push(txt('Aucun chemin à pied entre les deux camps : il te faudra des navires pour débarquer. L’ordinateur, lui, n’enverra que ses navires.'));
  if (manque(0).length) phrases.push(txt`Près de ton camp, il manque : ${manque(0).join(', ')}.`);
  if (manque(1).length && !partie.solo) phrases.push(txt`Près du camp adverse, il manque : ${manque(1).join(', ')}.`);
  if (!phrases.length) return '';
  const garnir = manque(0).length || (manque(1).length && !partie.solo);
  return `<div class="cartes-conseils">${phrases.map((p) => `<p>${iconeSVG('info', 16, 'inline')} ${ponctuer(p)}</p>`).join('')}
    ${garnir ? `<button class="btn small" data-act="carteGarnir" data-arg="${echapper(carte.id)}">${txt('Ajouter de quoi commencer')}</button>` : ''}</div>`;
}

export function ecranJouer(id, { message = '', confirmer = false } = {}) {
  const carte = carteRangee(id), r = o.reglages();
  if (!carte) { ecranCartes(); return; }
  const formats = formatsDeCarte();
  if (!partie) partie = { solo: false, mode: (formats.find((m) => m.id === r.mode) || formats[0]).id, difficulte: DIFFICULTIES[r.difficulte] ? r.difficulte : 'normal' };
  const choix = (cle, valeur, corps, classe = '') => `<button class="option ${classe} ${String(partie[cle]) === String(valeur) ? 'active' : ''}" aria-pressed="${String(partie[cle]) === String(valeur)}" data-act="cartePartie" data-arg="${cle}:${valeur}" data-i="${echapper(id)}">${corps}</button>`;
  // (L'Escarmouche se dit « toute petite carte » : ici, la carte est celle qu'on a dessinée.)
  const desc = (m) => (m.id === 'escarmouche' ? txt('5 min chrono · réserves pleines, caserne déjà bâtie · raser le bâtiment principal adverse, sinon le meilleur score') : m.desc);
  const ligne = (m) => `<span class="option-name">${iconeSVG(m.icon, 17, 'inline')} ${m.name}</span><span class="option-desc">${desc(m)}</span>`;
  o.montrer(echapper(carte.nom), `
    ${message ? `<p class="prog-annonce">${message}</p>` : ''}
    <div class="cartes-apercu"><canvas class="cartes-vue" data-carte="${echapper(id)}" width="96" height="96" aria-hidden="true"></canvas><p class="subtitle">${enBref(carte)}</p></div>
    ${htmlConseils(carte)}
    <div class="options duo">
      ${choix('solo', false, `<span class="option-name">${txt('Contre l’ordinateur')}</span><span class="option-desc">${txt('Une partie libre, sans points')}</span>`)}
      ${choix('solo', true, `<span class="option-name">${txt('Bac à sable')}</span><span class="option-desc">${txt('Seul, tous les âges, des réserves pleines')}</span>`)}
    </div>
    ${partie.solo ? '' : `
    <h3>${txt('Format de partie')}</h3>
    <div class="options">${formats.map((m) => choix('mode', m.id, ligne(m))).join('')}</div>
    <h3>${txt('Difficulté')}</h3>
    <div class="options row cartes-tailles">${Object.values(DIFFICULTIES).map((d) => choix('difficulte', d.id, `<span class="option-name">${d.name}</span>`, 'compact')).join('')}</div>`}
    ${confirmer ? `<p class="prog-annonce">${txt('Une partie en cours t’attend à l’accueil : jouer ici l’efface.')}</p>` : ''}
    <div class="modal-actions cartes-suite"><button class="btn ${confirmer ? 'danger' : 'primary'} large" data-act="carteLancer" data-arg="${echapper(id)}" ${confirmer ? 'data-i="1"' : ''}>${confirmer ? txt('Toucher encore : effacer et jouer') : partie.solo ? txt('Ouvrir le bac à sable') : txt('Jouer')}</button></div>`,
  { retour: o.atelierOuvert() ? null : 'cartes', surPlace: true });
  peindreLesVues([carte]);
}

// --- Les écrans et leurs boutons -----------------------------------------------------------

export const ECRANS_DES_CARTES = { cartes: () => ecranCartes() };

/** Un bouton de ces écrans : rend true s'il était d'ici. */
export function agirSurLesCartes(act, arg, i) {
  if (!act.startsWith('carte')) return false;
  if (act === 'carteNeuve') { if (lireCartes().length >= CARTES_MAX) ecranCartes(txt`${CARTES_MAX} cartes au plus : supprimes-en une d’abord.`); else ecranNeuve(); }
  else if (act === 'carteChoix') { const [cle, id] = arg.split(':'); neuve = { ...neuve, [cle]: id }; ecranNeuve(); }
  else if (act === 'carteCreer') {
    const carte = carteNeuve({ ...neuve, nom: nomLibre(lireCartes()) });
    if (!rangerCarte(carte)) ecranNeuve(txt('Cet appareil refuse d’enregistrer la carte.'));
    else { neuve = null; o.fermer(); o.dessiner(carte); }
  } else if (act === 'carteModifier') { const carte = carteRangee(arg); if (carte) { o.fermer(); o.dessiner(carte); } else ecranCartes(); }
  else if (act === 'carteCopier') {
    const carte = carteRangee(arg), copie = carte && copierCarte(arg, nomLibre(lireCartes()));
    ecranCartes(copie ? txt`${echapper(copie.nom)} : c’est une copie de ${echapper(carte.nom)}.` : txt`${CARTES_MAX} cartes au plus : supprimes-en une d’abord.`);
  } else if (act === 'carteJeter') { if (i === '1') { jeterCarte(arg); ecranCartes(txt('Carte supprimée.')); } else ecranCartes('', arg); }
  else if (act === 'carteJouer') { partie = null; ecranJouer(arg); }
  else if (act === 'cartePartie') { const [cle, v] = arg.split(':'); partie = { ...partie, [cle]: cle === 'solo' ? v === 'true' : v }; ecranJouer(i); }
  else if (act === 'carteGarnir') {
    const carte = carteRangee(arg), garnie = carte && garnirLesCamps(carte);
    if (garnie && rangerCarte(garnie)) { o.changee?.(garnie); ecranJouer(arg, { message: txt('C’est fait : du bois, de l’or et de quoi manger près de chaque camp.') }); } else ecranCartes();
  } else if (act === 'carteLancer') {
    const carte = carteRangee(arg), reponse = carte ? o.lancer(carte, partie, i === '1') : 'refus';
    if (reponse === 'lancee') o.fermer(); else ecranJouer(arg, { confirmer: reponse === 'confirmer' });
  } else return false;
  return true;
}
