// ---------------------------------------------------------------------------
// Les écrans des parties entre amis : créer ou rejoindre un salon, s'y
// installer, et ce qui se dit pendant la partie — qui l'on attend, le retour
// après une coupure, la fin, la revanche.
//
// Aucune règle ici : le salon vit au relais (serveur/salon.js), la connexion
// dans js/en-ligne.js, la partie dans js/partie-en-ligne.js. Les écrans se
// montrent dans la carte de la progression, comme ceux des cartes du joueur
// (js/cartes-ecrans.js), et la partie se lance par js/main.js.
//
// Sans adresse de relais (js/en-ligne-config.js), rien de tout cela ne se voit.
// ---------------------------------------------------------------------------

import { GAME_MODES, CLIMATS, RELIEFS, DIFFICULTIES, CIVILISATIONS, peuplesOfferts } from './config.js';
import { adresseDuRelais, PAGE_DU_JEU } from './en-ligne-config.js';
import { Salon, VERSION_DU_JEU } from './en-ligne.js';
import { optionsDuMonde, FORMATS_EN_DUEL } from './partie-en-ligne.js';
import { JEUX, lireCode, nomLisible } from './salon-forme.js';
import { nomComplet } from './edition.js';
import { iconeSVG } from './icones.js';
import { txt } from './langue.js';

const CLE_NOM = 'aem.nom';
const REGARD = 250;   // millisecondes : l'état de la partie se relit quatre fois par seconde

/** Les outils prêtés : montrer, fermer (progression-ecrans.js) ; reglages, lancer, accueil, jeu, son (main.js). */
let o = { montrer() {}, fermer() {}, reglages: () => ({}), lancer() {}, accueil() {}, jeu: () => null, son() {} };
export function brancherEnLigne(outils) { o = { ...o, ...outils }; }

/** Y a-t-il un relais ? Sinon l'accueil ne propose rien. */
export const enLigneOuvert = () => !!adresseDuRelais();

let salon = null;        // la connexion au salon (js/en-ligne.js), ou null
let deplie = null;       // au salon, ce que l'on est en train de choisir : 'peuple', 'carte', ou rien
let regard = 0;          // la minuterie qui relit l'état de la partie
let enPartie = false;    // une partie se prépare, se joue ou se lit : les écrans du salon attendent

const echapper = (texte) => String(texte).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const lireLeNom = () => { try { return nomLisible(localStorage.getItem(CLE_NOM)); } catch { return ''; } };
const garderLeNom = (nom) => { try { localStorage.setItem(CLE_NOM, nom); } catch { /* il se redemandera */ } };
const nomDuPeuple = (civ) => (Object.hasOwn(CIVILISATIONS, civ) ? CIVILISATIONS[civ].name : txt('Au hasard'));

const JEUX_DITS = () => ({
  duel: { nom: txt('1 contre 1'), desc: txt('Toi et ton ami, face à face') },
  equipes: { nom: txt('2 contre 2'), desc: txt('De deux à quatre amis ; l’ordinateur prend les places vides') },
  ensemble: { nom: txt('Ensemble'), desc: txt('À deux contre deux ordinateurs') },
});

/** Pourquoi l'on n'est plus au salon, ou pas entré. */
const PHRASES = () => ({
  version: txt('Vos deux jeux n’ont pas la même version. Mettez-les à jour tous les deux, puis réessayez.'),
  ailleurs: txt('Cette partie est ouverte sur un autre appareil.'),
  complet: txt('Ce salon est complet.'),
  remplace: txt('L’absence a duré trop longtemps : l’ordinateur a pris la place.'),
  commencee: txt('La partie a déjà commencé dans ce salon.'),
  introuvable: txt('Aucun salon à ce code. Vérifie-le avec ton ami : un salon oublié se ferme au bout d’une demi-heure.'),
  debit: txt('La connexion a été coupée : trop d’ordres à la fois.'),
  injoignable: txt('Le relais ne répond pas. Vérifie ta connexion, puis réessaie.'),
});

// --- Créer, rejoindre ----------------------------------------------------------------

export function ecranEnLigne(message = '', { code = '' } = {}) {
  if (!enLigneOuvert()) return;
  if (salon && !salon.fini && salon.vue) { ecranSalon(); return; }
  o.montrer(txt('Jouer avec un ami'), `
    ${message ? `<p class="prog-annonce">${message}</p>` : ''}
    <label class="ligne-champ"><span>${txt('Ton nom, tel que tes amis le verront')}</span>
      <input class="ligne-nom" type="text" maxlength="16" value="${echapper(lireLeNom())}" enterkeyhint="done" autocomplete="off" autocorrect="off" spellcheck="false"></label>
    ${code ? '' : `<button class="btn primary large ligne-large" data-act="ligneCreer">${txt('Créer une partie')}</button>
    <p class="hint">${txt('Tu reçois un code de cinq signes à donner à ton ami.')}</p>
    <h3>${txt('Ou rejoindre la sienne')}</h3>`}
    <div class="ligne-rejoindre">
      <input class="ligne-code" type="text" maxlength="8" value="${echapper(code)}" placeholder="K7GDM" aria-label="${txt('Code du salon')}" enterkeyhint="go" autocapitalize="characters" autocomplete="off" autocorrect="off" spellcheck="false">
      <button class="btn ${code ? 'primary' : ''} large" data-act="ligneRejoindre">${txt('Rejoindre')}</button>
    </div>
    <p class="hint">${txt('Entre amis, tout le monde joue à armes égales : ni ligue, ni niveaux de troupes, rien de ce qui s’achète ne compte.')}</p>`, { surPlace: true });
  const champ = document.querySelector('#progression .ligne-code');
  champ?.addEventListener('keydown', (e) => { if (e.key === 'Enter') agirEnLigne('ligneRejoindre'); });
}

/** Le temps que la connexion se fasse. */
function ecranConnexion(texte) {
  o.montrer(txt('Jouer avec un ami'), `
    <p class="prog-annonce" role="status">${texte}</p>
    <div class="modal-actions"><button class="btn" data-act="ligneQuitter">${txt('Annuler')}</button></div>`, { tenu: true });
}

function ouvrir(entrer, texte) {
  lacher();
  const s = salon = new Salon({ relais: adresseDuRelais(), nom: lireLeNom() || txt('Joueur'), civ: o.reglages().civ || 'hasard' });
  const siSien = (f) => (...x) => { if (salon === s) f(...x); };
  s.sur('salon', siSien(() => { if (!enPartie) ecranSalon(); }));
  s.sur('depart', siSien((partie) => lancer(partie)));
  s.sur('partie', siSien((m) => entendre(m)));
  s.sur('coupure', siSien(() => { if (enPartie) regarder(); else if (s.vue) ecranSalon(); }));
  s.sur('erreur', siSien((quoi) => { if (!enPartie && s.vue) ecranSalon({ tropDeMonde: txt('Vous êtes trop nombreux pour ce jeu-là.'), pasPrets: txt('Tout le monde n’est pas prêt.') }[quoi] || ''); }));
  s.sur('fini', siSien((pourquoi) => sorti(pourquoi)));
  if (entrer(s) === false) { salon = null; return false; }
  if (!s.fini) ecranConnexion(texte);
  return true;
}

/** Quitte le salon en cours, s'il y en a un. */
function lacher() {
  const s = salon;
  salon = null; deplie = null; enPartie = false;
  if (s && !s.fini) s.quitter();
  cesserDeRegarder();
}

/** Le salon est fermé pour nous. */
function sorti(pourquoi) {
  if (enPartie) {
    const jeu = o.jeu();
    if (jeu && !jeu.world.gameOver) arreter(jeu, txt('La partie s’arrête ici'), PHRASES()[pourquoi] || '');
    return;   // (pas encore ouverte : `ouverte` le verra)
  }
  salon = null;
  if (pourquoi !== 'parti') ecranEnLigne(PHRASES()[pourquoi] || '');
}

// --- Au salon ----------------------------------------------------------------------------

function ecranSalon(message = '') {
  const v = salon.vue, r = v.reglages, hote = v.toi === v.hote, jeux = JEUX_DITS(), jeu = Object.hasOwn(JEUX, r.jeu) ? r.jeu : 'duel';
  const moi = v.joueurs.find((j) => j.place === v.toi) || v.joueurs[0], autres = v.joueurs.filter((j) => j !== moi), seul = !autres.length;
  const choix = (cle, id, corps, classe = '') => `<button class="option ${classe} ${r[cle] === id ? 'active' : ''}" aria-pressed="${r[cle] === id}" data-act="ligneRegler" data-arg="${cle}:${id}">${corps}</button>`;
  const nom = (t) => `<span class="option-name">${t}</span>`, desc = (t) => `<span class="option-desc">${t}</span>`;
  const connu = (table, id) => (Object.hasOwn(table, id) ? table[id].name : '');
  const carte = [connu(CLIMATS, r.climat), connu(RELIEFS, r.relief), jeu === 'duel' ? connu(GAME_MODES, r.format) : '', ordinateurs(v, jeu) ? connu(DIFFICULTIES, r.difficulte) : ''].filter(Boolean).join(' · ');
  const manquent = autres.filter((j) => !j.present || !j.pret);

  o.montrer(txt('Salon'), `
    ${message ? `<p class="prog-annonce">${message}</p>` : ''}
    ${salon.coupee ? `<p class="prog-annonce" role="status">${txt('Connexion perdue. On la cherche…')}</p>` : ''}
    <div class="ligne-invite ${seul ? 'seul' : ''}">
      <span class="ligne-code-montre" aria-label="${txt`Code du salon : ${[...v.code].join(' ')}`}">${v.code}</span>
      <button class="btn ${seul ? 'primary' : 'small'}" data-act="ligneInviter">${txt('Envoyer le code')}</button>
    </div>
    <ul class="ligne-places">${htmlPlaces(v, jeu)}</ul>

    <h3>${txt('À quoi joue-t-on ?')}</h3>
    ${hote ? `<div class="options ligne-jeux">${Object.keys(JEUX).map((id) => choix('jeu', id, nom(jeux[id].nom) + desc(jeux[id].desc))).join('')}</div>`
    : `<p class="subtitle"><b>${jeux[jeu].nom}</b> — ${jeux[jeu].desc}</p>`}

    ${htmlPli('peuple', txt('Ton peuple'), nomDuPeuple(moi.civ), `<div class="options cartes-climats ligne-peuples">
      ${[{ id: 'hasard', name: txt('Au hasard') }, ...peuplesOfferts()].map((c) => `<button class="option cartes-climat ${moi.civ === c.id ? 'active' : ''}" aria-pressed="${moi.civ === c.id}" data-act="lignePeuple" data-arg="${c.id}">
        ${c.id === 'hasard' ? '<span class="ligne-hasard" aria-hidden="true">?</span>' : `<img src="assets/affiches/${c.id}-visage.webp" alt="" decoding="async">`}${nom(c.name)}</button>`).join('')}</div>`)}
    ${hote ? htmlPli('carte', txt('La carte'), carte, `
      <div class="options cartes-climats">${Object.values(CLIMATS).map((c) => choix('climat', c.id, `<img src="assets/climats/vignette-${c.id}.webp" alt="" decoding="async">${nom(c.name)}`, 'cartes-climat')).join('')}</div>
      <h3>${txt('Relief')}</h3>
      <div class="options row cartes-tailles">${Object.values(RELIEFS).map((x) => choix('relief', x.id, nom(x.name), 'compact')).join('')}</div>
      ${jeu === 'duel' ? `<h3>${txt('Format de partie')}</h3>
      <div class="options">${FORMATS_EN_DUEL.map((id) => choix('format', id, `<span class="option-name">${iconeSVG(GAME_MODES[id].icon, 17, 'inline')} ${GAME_MODES[id].name}</span>${desc(GAME_MODES[id].desc)}`)).join('')}</div>` : ''}
      ${ordinateurs(v, jeu) ? `<h3>${txt('Force des ordinateurs')}</h3>
      <div class="options row cartes-tailles">${Object.values(DIFFICULTIES).map((d) => choix('difficulte', d.id, nom(d.name), 'compact')).join('')}</div>` : ''}`)
    : `<h3>${txt('La carte')}</h3><p class="subtitle">${carte}</p>`}

    <div class="modal-actions cartes-suite">
      <button class="btn ghost" data-act="ligneQuitter">${txt('Quitter')}</button>
      ${hote ? `<button class="btn primary large" data-act="ligneCommencer" ${seul || manquent.length ? 'disabled' : ''}>${seul ? txt('En attente d’un ami…') : manquent.length ? txt`On attend ${echapper(manquent[0].nom)}…` : txt('Commencer')}</button>`
    : `<button class="btn ${moi.pret ? '' : 'primary'} large" data-act="lignePret" data-arg="${moi.pret ? '' : '1'}" aria-pressed="${!!moi.pret}">${moi.pret ? txt('Prêt — toucher pour attendre') : txt('Je suis prêt')}</button>`}
    </div>`, { surPlace: true, tenu: true });
}

/** Un réglage replié : son titre, ce qui est choisi, et le choix quand on le touche. */
const htmlPli = (cle, titre, resume, corps) => `
    <button class="ligne-pli" data-act="ligneDeplier" data-arg="${cle}" aria-expanded="${deplie === cle}"><b>${titre}</b><span>${resume}</span></button>
    ${deplie === cle ? `<div class="ligne-deplie">${corps}</div>` : ''}`;

/** Reste-t-il des places à l'ordinateur ? */
const ordinateurs = (v, jeu) => JEUX[jeu].equipes.length > v.joueurs.length;

/** Qui est là, équipe par équipe. Une place libre se prend d'un toucher ; vide, l'ordinateur la tiendra. */
function htmlPlaces(v, jeu) {
  const { equipes, humains } = JEUX[jeu], mienne = equipes[v.toi], parEquipes = equipes.length > 2;
  const place = (p) => {
    const j = v.joueurs.find((x) => x.place === p);
    if (!j) {
      const libre = parEquipes && humains.includes(p);
      return `<li class="ligne-place vide"><span class="ligne-place-texte"><b>${parEquipes ? txt('Ordinateur') : txt('Place libre')}</b><small>${parEquipes ? libre ? txt('ou un ami') : '' : txt('Envoie le code à ton ami')}</small></span>
        ${libre && jeu === 'equipes' ? `<button class="btn small" data-act="lignePlace" data-arg="${p}">${txt('M’y mettre')}</button>` : ''}</li>`;
    }
    const etat = !j.present ? txt('absent') : j.place === v.hote ? txt('ouvre la partie') : j.pret ? txt('prêt') : txt('se prépare');
    return `<li class="ligne-place ${j.present ? '' : 'absent'} ${j.pret || j.place === v.hote ? 'pret' : ''}"><span class="ligne-place-texte"><b>${echapper(j.nom)}${j.place === v.toi ? ` <small>${txt('(toi)')}</small>` : ''}</b><small>${nomDuPeuple(j.civ)}</small></span><span class="ligne-etat-place">${etat}</span></li>`;
  };
  const de = (e) => equipes.map((x, p) => [x, p]).filter(([x]) => x === e).map(([, p]) => place(p)).join('');
  if (!parEquipes) return equipes.map((_, p) => place(p)).join('');
  return `<li class="ligne-equipe">${txt('Ton équipe')}</li>${de(mienne)}<li class="ligne-equipe">${txt('En face')}</li>${de(1 - mienne)}`;
}

/** L'invitation : la feuille de partage du téléphone, sinon le presse-papiers, sinon le code reste à l'écran. */
async function inviter() {
  const { code } = salon, page = PAGE_DU_JEU || (typeof location !== 'undefined' && /^https?:$/.test(location.protocol) ? location.origin + location.pathname : '');
  const lien = page ? `${page}${page.includes('?') ? '&' : '?'}salon=${code}` : '';
  const text = txt`On joue à ${nomComplet()} ? Mon code : ${code}`;
  try {
    if (navigator.share) { await navigator.share(lien ? { text, url: lien } : { text }); return; }
  } catch (e) { if (e && e.name === 'AbortError') return; }   // (refermée sans rien envoyer)
  try { await navigator.clipboard.writeText(lien ? `${text}\n${lien}` : text); ecranSalon(txt('Invitation copiée : colle-la dans un message.')); } catch { ecranSalon(txt('Donne ce code à ton ami : il le tape à l’accueil, « Jouer avec un ami ».')); }
}

/** Un bouton de ces écrans : rend true s'il était d'ici. */
export function agirEnLigne(act, arg) {
  if (!act.startsWith('ligne')) return false;
  if (act === 'ligneQuitter') { lacher(); o.fermer(); return true; }
  if (act === 'ligneCreer' || act === 'ligneRejoindre') {
    const nom = nomLisible(document.querySelector('#progression .ligne-nom')?.value), saisi = document.querySelector('#progression .ligne-code')?.value || '';
    if (!nom) { ecranEnLigne(txt('Écris d’abord ton nom : tes amis te reconnaîtront.'), { code: lireCode(saisi) || '' }); return true; }
    garderLeNom(nom);
    if (act === 'ligneCreer') ouvrir((s) => s.creer(), txt('On ouvre un salon…'));
    else if (!lireCode(saisi)) ecranEnLigne(txt('Un code a cinq signes, lettres et chiffres.'));
    else ouvrir((s) => s.rejoindre(saisi), txt('On rejoint le salon…'));
    return true;
  }
  if (!salon || !salon.vue) { ecranEnLigne(); return true; }
  const v = salon.vue;
  if (act === 'ligneInviter') inviter();
  else if (act === 'ligneDeplier') { deplie = deplie === arg ? null : arg; ecranSalon(); }
  else if (act === 'lignePret') salon.pret(arg === '1');
  else if (act === 'ligneCommencer') salon.commencer();
  else if (act === 'lignePeuple') salon.sePresenter({ civ: arg });
  else if (act === 'lignePlace') salon.sePresenter({ place: Number(arg) });
  else if (act === 'ligneRegler') {
    const [cle, valeur] = arg.split(':');
    // (Un paysage a son relief ; en changer le ramène au sien.)
    salon.regler({ ...v.reglages, [cle]: valeur, ...(cle === 'climat' && CLIMATS[valeur].relief ? { relief: CLIMATS[valeur].relief } : {}) });
  } else return false;
  return true;
}

// --- En partie ------------------------------------------------------------------------------

/** Le relais ouvre une partie : le monde se fait, et l'on dit quand il est prêt. */
function lancer(partie) {
  enPartie = true;
  o.fermer();
  o.lancer({ ...optionsDuMonde(partie.depart), ligne: partie, salle });
}

/** Ce que la partie (js/main.js, Game) demande à ses alentours. */
const salle = {
  /** Le monde est fait, ses images sont là. */
  ouverte() {
    if (!salon) return;
    const jeu = o.jeu(), { verdict } = salon.partie;
    if (salon.fini) { sorti(salon.fini); return; }
    if (verdict) { entendre(verdict); return; }
    salon.charge();
    regarder();
    clearInterval(regard); regard = setInterval(regarder, REGARD);
    if (jeu.world.parEquipes) jeu.ui.toast(txt`Avec vous : ${jeu.world.coequipiersDe(jeu.world.humanIndex).map((p) => p.name).join(', ')}`, 'good');
    else jeu.ui.toast(txt`En face : ${jeu.world.adversaire(jeu.world.humanIndex).name}`, 'warn');
  },

  /** « Abandonner » : à deux, l'autre a gagné et chacun le voit ; à plusieurs, l'ordinateur prend la place et l'on s'en va. */
  abandonner(jeu) {
    if (jeu.world.parEquipes || !salon || salon.fini || salon.coupee) jeu.quitToMenu();
    else jeu.donner({ type: 'quitter' });
  },

  /** « Menu principal » : on quitte aussi le salon. */
  sortir() { lacher(); },

  /** « Revanche » : tout le monde se retrouve au salon — et qui la demande est prêt. */
  revanche() {
    cesserDeRegarder();
    enPartie = false;
    o.accueil();
    if (!salon || salon.fini || !salon.vue) { salon = null; ecranEnLigne(txt('Le salon est fermé.')); return; }
    ecranSalon();
    if (salon.vue.toi !== salon.vue.hote) salon.pret(true);
  },

  htmlDeFin(jeu) {
    const b = jeu?.enLigne?.bilan?.();
    return `<p class="fin-note" id="ligne-verdict">${txt('Partie entre amis : elle ne compte ni au classement ni au palmarès.')}</p>${b ? `
      <p class="hint" id="ligne-bilan">${txt`Liaison : ${b.arrets} arrêt(s), ordres en ${b.ordre} ms · Affichage : ${b.images} images par seconde, ${b.lentes} à-coup(s), le pire ${b.pireImage} ms`}</p>` : ''}`;
  },
};

/** Un message du relais pendant la partie. */
function entendre(m) {
  const jeu = o.jeu();
  regarder();
  if (!jeu) return;
  if (m.m === 'divergence' && !jeu.world.gameOver) {
    arreter(jeu, txt('La partie s’arrête ici'), txt('Les appareils ne voyaient plus la même partie. C’est une erreur du jeu, pas la vôtre : personne n’a perdu.'), true);
  } else if (m.m === 'fin' && jeu.world.gameOver) {
    const ligne = document.getElementById('ligne-verdict');
    if (ligne && m.raison === 'litige') ligne.textContent = txt('Les appareils ne sont pas d’accord sur le résultat : la partie est nulle.');
  } else if (m.m === 'fin' && m.raison !== 'divergence') {
    arreter(jeu, txt('La partie s’arrête ici'), m.raison === 'duree' ? txt('Trois heures de jeu : le relais ferme la partie.') : txt('Tous les autres joueurs sont partis.'));
  }
}

/** La partie ne continuera pas, et le monde n'a pas de vainqueur à montrer. */
function arreter(jeu, titre, phrase, journal = false) {
  cesserDeRegarder();
  const auSalon = salon && !salon.fini;
  const fenetre = jeu.ui.showModal(`
    <h2>${titre}</h2>
    <p class="subtitle">${phrase}</p>
    <div class="modal-actions">
      ${auSalon ? `<button class="btn primary" data-act="salon">${txt('Revenir au salon')}</button>` : ''}
      ${journal ? `<button class="btn" data-act="journal">${txt('Garder le journal de la partie')}</button>` : ''}
      <button class="btn ${auSalon ? '' : 'primary'}" data-act="menu">${txt('Menu principal')}</button>
    </div>`);
  fenetre.querySelector('[data-act="salon"]')?.addEventListener('click', () => jeu.restart());
  fenetre.querySelector('[data-act="journal"]')?.addEventListener('click', () => garderLeJournal(jeu.enLigne));
  fenetre.querySelector('[data-act="menu"]').addEventListener('click', () => jeu.quitToMenu());
}

/** Le journal de la partie, en un fichier : de quoi la refaire, et trouver l'erreur (serveur/rejouer.mjs). */
async function garderLeJournal(partie) {
  const texte = JSON.stringify(partie.dossier(VERSION_DU_JEU)), nom = `partie-${salon ? salon.code : 'jeu'}-${partie.numero}.json`;
  try {
    const fichier = new File([texte], nom, { type: 'application/json' });
    if (navigator.canShare && navigator.canShare({ files: [fichier] })) { await navigator.share({ files: [fichier] }); return; }
  } catch (e) { if (e && e.name === 'AbortError') return; }
  const adresse = URL.createObjectURL(new Blob([texte], { type: 'application/json' })), a = document.createElement('a');
  a.href = adresse; a.download = nom; a.click();
  setTimeout(() => URL.revokeObjectURL(adresse), 10000);
}

/** Ce qu'il faut dire de la partie à cet instant : { texte, part } — `part` : l'avance d'un retour —, ou null quand tout va bien. */
export function etatAMontrer(s, partie, world, maintenant) {
  if (!partie || !world || world.gameOver || partie.arretee) return null;
  const nom = (p) => world.players[p]?.name || '';
  if (partie.retour !== null) return { texte: txt('Retour dans la partie…'), part: partie.retour };
  if (s.coupee) return { texte: txt('Connexion perdue. On la cherche…') };
  const a = partie.enAttente;
  if (a && a.qui.length) {
    const autres = a.qui.filter((q) => q.place !== partie.place);
    if (!autres.length) return { texte: txt('Cet appareil a pris du retard : les autres attendent.') };
    // (Passé ce délai, l'ordinateur prend la place — ou, à deux, la partie est gagnée.)
    const reste = Math.max(0, Math.ceil((Math.min(...autres.map((q) => q.reste)) - (maintenant - a.depuis)) / 1000));
    return { texte: txt`En attente de ${autres.map((q) => nom(q.place)).join(', ')}…`, reste };
  }
  if (!partie.partie) return { texte: txt('En attente des autres joueurs…') };
  return null;
}

function regarder() {
  const jeu = o.jeu(), etat = salon && jeu && jeu.enLigne ? etatAMontrer(salon, jeu.enLigne, jeu.world, performance.now()) : null;
  let n = document.getElementById('ligne-etat');
  if (!etat) { n?.remove(); return; }
  if (!n) {
    n = document.createElement('div'); n.id = 'ligne-etat'; n.setAttribute('role', 'status');
    n.innerHTML = '<div class="attente-carte"><p></p><div class="attente-jauge"><i></i></div></div>';
    document.body.append(n);
  }
  const p = n.querySelector('p'), jauge = n.querySelector('.attente-jauge'), dit = etat.reste === undefined ? etat.texte : `${etat.texte} ${etat.reste} s`;
  if (p.textContent !== dit) p.textContent = dit;
  n.classList.toggle('voile', etat.part !== undefined);
  jauge.hidden = etat.part === undefined;
  if (etat.part !== undefined) jauge.firstElementChild.style.width = `${Math.round(100 * etat.part)}%`;
}

function cesserDeRegarder() { clearInterval(regard); regard = 0; if (typeof document !== 'undefined') document.getElementById('ligne-etat')?.remove(); }

// --- Au lancement du jeu --------------------------------------------------------------------------

/** À appeler une fois, l'accueil montré : le lien d'un ami, ou une partie que l'appareil a quittée sans le vouloir. */
export function installerEnLigne() {
  const bouton = document.getElementById('btn-ami');
  if (!enLigneOuvert()) return;
  if (bouton) bouton.classList.remove('hidden');
  // L'application s'en va, ou revient : le relais le sait, et les autres aussi.
  const ailleurs = (oui) => { if (salon && !salon.fini) salon.ailleurs(oui); };
  document.addEventListener('visibilitychange', () => ailleurs(document.visibilityState === 'hidden'));
  document.addEventListener('pause', () => ailleurs(true));
  document.addEventListener('resume', () => { if (document.visibilityState !== 'hidden') ailleurs(false); });
  window.addEventListener('online', () => { if (salon) salon.reveiller(); });

  const page = new URL(location.href), demande = lireCode(page.searchParams.get('salon')), garde = Salon.garde(adresseDuRelais());
  if (page.searchParams.has('salon')) { page.searchParams.delete('salon'); history.replaceState(null, '', page); }
  if (garde && (!demande || demande === garde.code)) ouvrir((s) => s.reprendre(), txt('On retrouve ta partie…'));
  else if (demande) ecranEnLigne('', { code: demande });
}

export const ECRANS_EN_LIGNE = { enligne: () => ecranEnLigne() };
