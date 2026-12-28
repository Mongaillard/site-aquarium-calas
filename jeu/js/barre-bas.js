// ---------------------------------------------------------------------------
// La barre du bas quand rien n'est en main, et les groupes d'armée.
//
//   « Bâtir »    : une vignette par bâtiment. On la tire sur le terrain, le
//                  vrai bâtiment suit le doigt, et se construit là où on le
//                  lâche ; ou bien on la touche, puis on touche le terrain.
//                  Personne à choisir : les ouvriers les plus proches y vont.
//   « Ouvriers » : qui récolte quoi, en pourcentage (js/parts.js) — une barre
//                  de trois couleurs et deux curseurs.
//   Les groupes  : jusqu'à trois, à droite de l'écran. Un toucher reprend les
//                  soldats d'un groupe, où qu'ils soient ; un second y va.
//
// Une vignette ou un bouton n'est jamais recréé sous le doigt : seuls ses
// chiffres et ses couleurs changent, dix fois par seconde.
// ---------------------------------------------------------------------------

import { txt, accord } from './langue.js';
import { BUILDING_TYPES, UNIT_TYPES, ficheDe } from './config.js';
import { costLabel } from './utils.js';
import { iconeSVG } from './icones.js';
import { POSTES, PARTS_DE_DEPART, partsLisibles } from './parts.js';
import { imageBatiment, poserIconesDeCout, coeurDe } from './ui.js';

/** L'ordre des vignettes : ce qu'on bâtit le plus souvent sous le pouce, le reste ensuite. */
const ORDRE = ['house', 'farm', 'lumbercamp', 'miningcamp', 'barracks', 'mill', 'archery', 'stable', 'tower', 'mur', 'portail', 'port', 'blacksmith', 'temple', 'siege', 'towncenter'];
const TIRER = 12;          // pixels vers le haut avant que la vignette ne parte avec le doigt
const APPUI_LONG = 430;    // ms
const AU_DESSUS = 44;      // le bâtiment se tient au-dessus du doigt, qui le cacherait
const PAS = 5;             // les parts se règlent de cinq en cinq
const CLE_PARTS = 'aem.parts';
export const GROUPES = 3;

function partsRetenues() {
  try { const p = JSON.parse(localStorage.getItem(CLE_PARTS)); return partsLisibles(p) ? p : null; } catch { return null; }
}
function retenirLesParts(p) {
  try { localStorage.setItem(CLE_PARTS, JSON.stringify(p)); } catch { /* stockage indisponible */ }
}

/** Les bâtiments proposés à cet âge, dans l'ordre des vignettes. */
export function batimentsProposes(age) {
  const rang = (id) => { const i = ORDRE.indexOf(id); return i < 0 ? ORDRE.length : i; };
  return Object.values(BUILDING_TYPES).filter((d) => (d.age || 0) <= age).sort((a, b) => rang(a.id) - rang(b.id));
}

/** Deux curseurs (la fin des vivres, la fin du bois, en %) deviennent trois parts — et retour. */
export const partsDesCurseurs = (a, b) => ({ food: a, wood: b - a, gold: 100 - b });
export const curseursDesParts = (p) => [p.food, p.food + p.wood];

/** Le curseur `i` tiré à `x` % : par pas de cinq, sans dépasser l'autre. */
export function tirerCurseur(curseurs, i, x) {
  const v = Math.max(0, Math.min(100, Math.round(x / PAS) * PAS)), out = [...curseurs];
  out[i] = i === 0 ? Math.min(v, curseurs[1]) : Math.max(v, curseurs[0]);
  return out;
}

/** Un mot trop long pour sa case (« Trabajadores », « Campamento »…) s'écrit plus petit, au lieu de déborder ou d'être coupé au milieu. */
const serre = (nom) => { const n = Math.max(...nom.split(/[\s-]+/).map((mot) => mot.length)); return n > 11 || nom.length > 20 ? ' data-serre="2"' : n > 9 ? ' data-serre="1"' : ''; };

export class BarreBas {
  constructor(game, ui) {
    this.game = game;
    this.ui = ui;
    this.racine = document.getElementById('barre-base');
    this.onglet = 'batir';
    this.age = -1;
    this.prise = null;       // la vignette sous le doigt : { type, id, x, y, tiree }
    this.parts = partsRetenues() || { ...PARTS_DE_DEPART };
    this.racine.innerHTML = `
      <div class="bb-onglets">
        <button data-onglet="batir">${iconeSVG('chantier', 18)}<span${serre(txt('Bâtir'))}>${txt('Bâtir')}</span></button>
        <button data-onglet="parts">${iconeSVG('ouvriers', 18)}<span${serre(txt('Ouvriers'))}>${txt('Ouvriers')}</span></button>
      </div>
      <div class="bb-cartes"></div>
      <div class="bb-parts">
        <div class="pt-barre">${POSTES.map((t) => `<div class="pt-part ${t}" data-part="${t}">${iconeSVG(t, 17)}<b></b></div>`).join('')}
          <button class="pt-curseur" data-curseur="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-label="${txt('Part de la nourriture')}"></button>
          <button class="pt-curseur" data-curseur="1" role="slider" aria-valuemin="0" aria-valuemax="100" aria-label="${txt('Part du bois')}"></button>
        </div>
        <div class="pt-bas"><span class="pt-etat"></span><button class="pt-agir"></button></div>
      </div>`;
    this.cartes = this.racine.querySelector('.bb-cartes');
    this.barre = this.racine.querySelector('.pt-barre');
    this.etat = this.racine.querySelector('.pt-etat');
    this.agir = this.racine.querySelector('.pt-agir');
    const opts = { signal: game.ecouteurs?.signal };
    for (const b of this.racine.querySelectorAll('[data-onglet]')) {
      b.addEventListener('click', () => { game.audio.play('click'); this.ouvrir(b.dataset.onglet); }, opts);
    }
    this.ecouterLesCartes(opts);
    this.ecouterLesParts(opts);
    this.ouvrir('batir');
  }

  ouvrir(onglet) {
    this.onglet = onglet;
    if (onglet !== 'batir' && this.game.buildMode) this.game.cancelBuild();
    for (const b of this.racine.querySelectorAll('[data-onglet]')) {
      b.classList.toggle('actif', b.dataset.onglet === onglet);
      b.setAttribute('aria-pressed', String(b.dataset.onglet === onglet));
    }
    this.cartes.classList.toggle('hidden', onglet !== 'batir');
    this.racine.querySelector('.bb-parts').classList.toggle('hidden', onglet !== 'parts');
    this.rafraichir();
  }

  /** Dix fois par seconde : les prix hors de portée, la vignette en cours, le nombre d'ouvriers à chaque poste. */
  rafraichir() {
    if (this.racine.classList.contains('hidden')) return;
    const joueur = this.game.world.players[this.game.world.humanIndex];
    // (Une image arrivée après coup : sa carte quitte le pictogramme.)
    const arrivee = this.sansImage?.some((type) => imageBatiment(type, this.game.civ));
    if ((joueur.age !== this.age || arrivee) && !this.prise) this.poserLesCartes(joueur);
    if (this.onglet === 'parts') { this.montrerLesParts(joueur); return; }
    const enCours = this.game.buildMode ? this.game.buildMode.type : null;
    for (const [type, carte] of this.parType) {
      const raison = this.ui.raisonConstruction(BUILDING_TYPES[type]);
      if (carte.dataset.reason !== raison) {
        carte.dataset.reason = raison;
        carte.classList.toggle('disabled', raison !== '');
        carte.classList.toggle('verrou', raison !== '' && !this.ui.manqueDeRessources(BUILDING_TYPES[type]));
      }
      carte.classList.toggle('actif', type === enCours);
    }
  }

  // --- Bâtir --------------------------------------------------------------------

  poserLesCartes(joueur) {
    this.age = joueur.age;
    this.sansImage = batimentsProposes(joueur.age).map((def) => def.id).filter((type) => !imageBatiment(type, this.game.civ));
    this.cartes.innerHTML = batimentsProposes(joueur.age).map((def) => {
      const image = imageBatiment(def.id, this.game.civ), nom = ficheDe(def.id, this.game.civ).name;
      return `<button class="bb-carte" data-type="${def.id}">
        <span class="bb-image">${image ? `<img src="${image}" alt="" decoding="async" draggable="false">` : iconeSVG(def.icon, 30)}</span>
        <span class="bb-nom"${serre(nom)}>${nom}</span>
        <span class="bb-prix">${costLabel(def.cost)}</span>
        <span class="bb-signe annuler">${iconeSVG('fermer', 13)}</span><span class="bb-signe cadenas">${iconeSVG('cadenas', 13)}</span>
      </button>`;
    }).join('');
    poserIconesDeCout(this.cartes);
    this.parType = new Map([...this.cartes.querySelectorAll('[data-type]')].map((c) => [c.dataset.type, c]));
  }

  /**
   * Un doigt sur une vignette : à l'horizontale il fait défiler la rangée (c'est
   * le navigateur qui s'en charge : `touch-action: pan-x`) ; vers le haut, il
   * emporte le bâtiment ; immobile et bref, il le choisit ; immobile et long, il
   * dit à quoi le bâtiment sert.
   */
  ecouterLesCartes(opts) {
    const { cartes, game } = this;
    const lacher = () => { clearTimeout(this.minuterie); this.prise = null; };
    cartes.addEventListener('pointerdown', (e) => {
      const carte = e.target.closest('[data-type]');
      if (!carte || e.button > 0 || this.prise) return;
      this.muet = false;
      this.prise = { type: carte.dataset.type, carte, id: e.pointerId, x: e.clientX, y: e.clientY, souris: e.pointerType === 'mouse', tiree: false };
      clearTimeout(this.minuterie);
      this.minuterie = setTimeout(() => {
        if (!this.prise || this.prise.tiree) return;
        this.muet = true;   // le doigt qui se lève ne vaut plus un choix
        const fiche = ficheDe(this.prise.type, game.civ);
        this.ui.toast(`${fiche.name} : ${fiche.desc}`);
        game.vibrate(8);
      }, APPUI_LONG);
    }, opts);
    cartes.addEventListener('pointermove', (e) => {
      const p = this.prise;
      if (!p || e.pointerId !== p.id) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      if (!p.tiree) {
        if (Math.hypot(dx, dy) > 8) clearTimeout(this.minuterie);
        if (-dy < TIRER || -dy < Math.abs(dx)) return;
        this.muet = true;
        if (p.carte.dataset.reason) { this.refuser(p.carte); lacher(); return; }
        try { p.carte.setPointerCapture(p.id); } catch { /* doigt déjà relevé */ }
        p.tiree = true;
        game.startBuildMode(p.type);
        game.vibrate(10);
      }
      game.tirerLeBatiment(e.clientX, e.clientY - (p.souris ? 0 : AU_DESSUS), this.surLaBarre(e.clientY));
    }, { ...opts, passive: true });
    cartes.addEventListener('pointerup', (e) => {
      const p = this.prise;
      if (!p || e.pointerId !== p.id) return;
      const { tiree } = p;
      lacher();
      if (!tiree) return;
      if (this.surLaBarre(e.clientY)) game.cancelBuild();
      else game.lacherLeBatiment(e.clientX, e.clientY - (p.souris ? 0 : AU_DESSUS));
    }, opts);
    // Le navigateur fait défiler la rangée, ou le système reprend la main : la vignette retombe à sa place.
    cartes.addEventListener('pointercancel', (e) => {
      const p = this.prise;
      if (!p || e.pointerId !== p.id) return;
      lacher();
      if (p.tiree) game.cancelBuild();
    }, opts);
    cartes.addEventListener('contextmenu', (e) => e.preventDefault(), opts);
    cartes.addEventListener('click', (e) => {
      const carte = e.target.closest('[data-type]');
      if (!carte || this.muet) { this.muet = false; return; }
      if (carte.dataset.reason) { this.refuser(carte); return; }
      game.audio.play('click');
      // La même vignette une seconde fois : on renonce.
      if (game.buildMode && game.buildMode.type === carte.dataset.type) game.cancelBuild(); else game.startBuildMode(carte.dataset.type);
      this.rafraichir();
    }, opts);
  }

  surLaBarre(clientY) { return clientY > this.ui.nodes.bottombar.getBoundingClientRect().top; }

  refuser(carte) {
    this.ui.toast(`${ficheDe(carte.dataset.type, this.game.civ).name} : ${carte.dataset.reason}`, 'error');
    this.game.audio.play('error');
  }

  // --- Qui récolte quoi -----------------------------------------------------------

  ecouterLesParts(opts) {
    const { barre } = this;
    const pourcent = (e) => { const r = barre.getBoundingClientRect(); return (100 * (e.clientX - r.left)) / r.width; };
    barre.addEventListener('pointerdown', (e) => {
      if (e.button > 0) return;
      // Le curseur le plus proche du doigt ; à égalité (l'un sur l'autre), celui qui peut aller de ce côté.
      const x = pourcent(e), c = curseursDesParts(this.parts), [a, b] = c.map((v) => Math.abs(v - x));
      this.tenu = { id: e.pointerId, i: a < b || (a === b && x < c[0]) ? 0 : 1, avant: JSON.stringify(this.parts) };
      try { barre.setPointerCapture(e.pointerId); } catch { /* doigt déjà relevé */ }
    }, opts);
    barre.addEventListener('pointermove', (e) => {
      if (!this.tenu || e.pointerId !== this.tenu.id) return;
      const avant = curseursDesParts(this.parts), c = tirerCurseur(avant, this.tenu.i, pourcent(e));
      if (c.join() === avant.join()) return;
      this.parts = partsDesCurseurs(...c);
      this.game.vibrate(4);
      this.rafraichir();
    }, opts);
    const finir = () => {
      const { tenu } = this;
      this.tenu = null;
      if (tenu && tenu.avant !== JSON.stringify(this.parts)) this.envoyer();
    };
    barre.addEventListener('pointerup', finir, opts);
    barre.addEventListener('pointercancel', finir, opts);
    // Au clavier : les flèches déplacent le curseur choisi.
    barre.addEventListener('keydown', (e) => {
      const i = e.target.dataset.curseur, sens = { ArrowLeft: -PAS, ArrowRight: PAS }[e.key];
      if (i === undefined || !sens) return;
      e.stopPropagation();
      const c = curseursDesParts(this.parts);
      this.parts = partsDesCurseurs(...tirerCurseur(c, Number(i), c[i] + sens));
      this.envoyer();
    }, opts);
    this.agir.addEventListener('click', () => {
      this.game.audio.play('click');
      if (this.joueur().parts) this.game.repartirOuvriers(null); else this.envoyer();
      this.rafraichir();
    }, opts);
  }

  joueur() { return this.game.world.players[this.game.world.humanIndex]; }

  envoyer() {
    retenirLesParts(this.parts);
    this.game.repartirOuvriers({ ...this.parts });
    this.rafraichir();
  }

  montrerLesParts(joueur) {
    // (Une partie reprise a ses propres parts ; le doigt sur un curseur, on ne les lui arrache pas.)
    if (joueur.parts && !this.tenu) this.parts = { ...joueur.parts };
    const stats = this.game.workerStats(), tenues = !!joueur.parts;
    const image = JSON.stringify([this.parts, tenues, POSTES.map((t) => stats[t])]);
    if (image === this.imageDesParts) return;
    this.imageDesParts = image;
    this.barre.classList.toggle('tenues', tenues);
    for (const t of POSTES) {
      const n = this.barre.querySelector(`[data-part="${t}"]`), part = this.parts[t];
      n.style.width = `${part}%`;
      n.classList.toggle('etroite', part < 25);
      n.classList.toggle('nulle', part < 10);
      n.querySelector('b').textContent = `${part}%`;
    }
    curseursDesParts(this.parts).forEach((v, i) => {
      const c = this.barre.querySelector(`[data-curseur="${i}"]`);
      c.style.left = `${v}%`;
      c.setAttribute('aria-valuenow', String(v));
    });
    this.etat.textContent = tenues
      ? txt`${stats.food} aux vivres · ${stats.wood} au bois · ${stats.gold} à l’or`
      : txt('Glissez les curseurs : vos ouvriers se répartissent, les nouveaux aussi');
    this.agir.textContent = tenues ? txt('Arrêter') : txt('Répartir');
    this.agir.classList.toggle('principal', !tenues);
  }
}

// --- Les groupes d'armée -----------------------------------------------------------

/** Ce qui peut entrer dans un groupe : les soldats et les navires de guerre du joueur. */
export function soldatsDe(world, entites) {
  return entites.filter((u) => u.kind === 'unit' && !u.dead && u.playerIndex === world.humanIndex && !u.isVillager && !u.isAnimal && !u.def.peche);
}

/** Les vivants du groupe `i` (les identifiants suffisent : ils survivent à la sauvegarde). */
export function membresDuGroupe(world, i) {
  return ((world.groupes || [])[i] || []).map((id) => world.byId.get(id)).filter((u) => u && !u.dead);
}

/** Forme le groupe `i` ; un soldat n'est que d'un groupe à la fois. */
export function formerLeGroupe(world, i, soldats) {
  const ids = new Set(soldats.map((u) => u.id)), anciens = world.groupes || [];
  world.groupes = Array.from({ length: GROUPES }, (_, k) => (k === i ? [...ids] : (anciens[k] || []).filter((id) => !ids.has(id) && world.byId.has(id))));
}

const memes = (a, b) => a.length === b.length && a.length > 0 && a.every((u) => b.includes(u));

export class BarreGroupes {
  constructor(game, ui) {
    this.game = game;
    this.ui = ui;
    this.racine = document.getElementById('groupes');
    this.racine.innerHTML = Array.from({ length: GROUPES }, (_, i) => `<button class="groupe hidden" data-groupe="${i}"><span class="gr-visage"></span><i>${i + 1}</i><b></b></button>`).join('');
    this.boutons = [...this.racine.querySelectorAll('[data-groupe]')];
    this.images = [];
    const opts = { signal: game.ecouteurs?.signal };
    this.boutons.forEach((b, i) => {
      b.addEventListener('pointerdown', () => {
        b.dataset.long = '';
        clearTimeout(this.minuterie);
        this.minuterie = setTimeout(() => { b.dataset.long = 'oui'; this.appuiLong(i); }, APPUI_LONG);
      }, opts);
      for (const fin of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(fin, () => clearTimeout(this.minuterie), opts);
      b.addEventListener('contextmenu', (e) => e.preventDefault(), opts);
      b.addEventListener('click', () => { if (b.dataset.long) { b.dataset.long = ''; return; } this.toucher(i); }, opts);
    });
  }

  enMain() { return soldatsDe(this.game.world, this.game.selection); }

  toucher(i) {
    const { game } = this, membres = membresDuGroupe(game.world, i), enMain = this.enMain();
    if (!membres.length) { if (enMain.length) this.former(i, enMain); return; }
    const dehors = membres.filter((u) => !u.garrisonedIn);
    game.desarmer();
    if (game.buildMode) game.cancelBuild();
    if (!dehors.length) {   // tous à l'abri : on montre l'abri, son bouton « Libérer » est là
      const abri = membres[0].garrisonedIn;
      game.setSelection([abri]);
      game.camera.centerOn(abri.x, abri.y);
    } else if (memes(game.selection, dehors)) {
      const c = coeurDe(dehors);
      game.camera.centerOn(c.x, c.y);
    } else game.setSelection(dehors);
    game.audio.play('select');
    game.vibrate(8);
    this.rafraichir();
  }

  /** Appui long : d'autres soldats en main prennent la place du groupe ; les siens en main, il se défait. */
  appuiLong(i) {
    const { game } = this, membres = membresDuGroupe(game.world, i), enMain = this.enMain();
    if (!enMain.length) { this.ui.toast(txt('Prenez d’abord des soldats, puis appuyez longuement : ils remplacent ce groupe')); return; }
    if (membres.length && memes(enMain, membres)) {
      formerLeGroupe(game.world, i, []);
      this.ui.toast(txt`Groupe ${i + 1} défait`);
      game.audio.play('click');
      this.rafraichir();
    } else this.former(i, enMain);
  }

  former(i, soldats) {
    const { game } = this, n = soldats.length;
    formerLeGroupe(game.world, i, soldats);
    this.ui.toast(n > 1 ? txt`Groupe ${i + 1} : ${n} soldats. Touchez-le pour les reprendre en main` : txt`Groupe ${i + 1} : un soldat. Touchez-le pour le reprendre en main`, 'good');
    game.audio.play('order');
    game.vibrate(12);
    this.rafraichir();
  }

  rafraichir() {
    const { world, civ } = this.game, enMain = this.enMain();
    const groupes = this.boutons.map((_, i) => membresDuGroupe(world, i));
    // Une place libre ne se montre qu'avec des soldats en main qui ne sont pas déjà, tels quels, un groupe.
    const libre = enMain.length && !groupes.some((g) => memes(enMain, g)) ? groupes.findIndex((g) => !g.length) : -1;
    groupes.forEach((g, i) => {
      const compte = {};
      for (const u of g) compte[u.type] = (compte[u.type] || 0) + 1;
      const type = Object.keys(compte).sort((a, b) => compte[b] - compte[a])[0] || '';
      const image = `${type}|${g.length}|${i === libre}|${g.length > 0 && memes(enMain, g)}`;
      if (this.images[i] === image) return;
      const avant = (this.images[i] || '').split('|')[0], b = this.boutons[i];
      this.images[i] = image;
      b.classList.toggle('hidden', !g.length && i !== libre);
      b.classList.toggle('libre', i === libre);
      b.classList.toggle('actif', g.length > 0 && memes(enMain, g));
      if (avant !== type || !b.querySelector('.gr-visage').innerHTML) b.querySelector('.gr-visage').innerHTML = type ? this.ui.visage(type, civ, UNIT_TYPES[type].icon, 30) : '<em>+</em>';
      b.querySelector('b').textContent = g.length || '';
      b.setAttribute('aria-label', g.length ? `${txt`Groupe ${i + 1}`} · ${g.length} ${accord(g.length, 'soldat', 'soldats')}` : txt`Enregistrer ces soldats : groupe ${i + 1}`);
    });
  }
}
