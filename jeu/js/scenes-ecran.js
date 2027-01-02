// ---------------------------------------------------------------------------
// L'écran d'une petite scène (js/scenes.js) : les deux bandes noires, la bulle
// de qui parle avec son portrait, le titre de la mission, et « Passer ».
// Toucher n'importe où fait avancer ; rien d'autre de la partie n'est à
// l'écran, et rien ne s'y commande.
// ---------------------------------------------------------------------------

import { portraitDe } from './config.js';
import { txt } from './langue.js';

const html = (texte) => String(texte).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export class EcranDeScene {
  /** `toucher`, `passer` : ce que font le doigt et le bouton ; `bruit` : le son d'une réplique qui s'ouvre ; `heure` : la lumière (css/scenes.css). */
  constructor({ toucher, passer, bruit = () => {}, heure = 'jour' }) {
    this.bruit = bruit;
    this.rang = -1;
    const racine = document.createElement('div');
    racine.id = 'scene';
    racine.innerHTML = `
      <div class="scene-bande haut"></div>
      <div class="scene-bande bas"></div>
      <div class="scene-titre hidden"><small></small><b></b></div>
      <div class="scene-bulle hidden" role="status" aria-live="polite">
        <span class="scene-portrait"><img alt="" decoding="async"></span>
        <div><b class="scene-nom"></b><p class="scene-texte"></p></div>
        <i class="scene-suite" aria-hidden="true"></i>
      </div>
      <button class="scene-passer" type="button">${html(txt('Passer'))}</button>
      <div class="scene-noir"></div>`;
    // (La lumière se mêle à la carte : elle reste hors de l'écran de la scène, qui fait bande à part.)
    if (heure !== 'jour') {
      this.lumiere = document.createElement('div');
      this.lumiere.id = 'scene-lumiere';
      this.lumiere.className = heure;
      document.body.appendChild(this.lumiere);
    }
    document.body.appendChild(racine);
    document.body.classList.add('en-scene');
    this.racine = racine;
    const n = (c) => racine.querySelector(`.scene-${c}`);
    this.noeuds = { titre: n('titre'), bulle: n('bulle'), portrait: racine.querySelector('.scene-portrait'), image: racine.querySelector('.scene-portrait img'), nom: n('nom'), texte: n('texte'), suite: n('suite'), noir: n('noir'), passer: n('passer') };
    // (Le doigt posé, pas le clic : sur un téléphone il répond tout de suite. Rien ne passe à la carte, dessous.)
    racine.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); if (!e.target.closest('.scene-passer')) toucher(); });
    for (const type of ['pointermove', 'pointerup', 'touchstart', 'touchmove', 'wheel']) racine.addEventListener(type, (e) => e.stopPropagation(), { passive: true });
    this.noeuds.passer.addEventListener('click', (e) => { e.stopPropagation(); passer(); });
  }

  /** Le rideau : 1 tout noir, 0 levé. */
  rideau(f) { this.noeuds.noir.style.opacity = String(Math.max(0, Math.min(1, f))); }

  /** La lueur du feu sacré : où il est à l'écran, de 0 (éteint) à 1, et ce que vaut une case. */
  eclairer(ou, force, echelle) {
    const l = this.lumiere;
    if (!l) return;
    const r = ou ? Math.round(force * echelle * 5.5) : 0, etat = `${r ? Math.round(ou.x) : 0} ${r ? Math.round(ou.y) : 0} ${r}`;
    if (etat === this.etat) return;
    this.etat = etat;
    l.classList.toggle('feu', r > 0);
    if (r) { l.style.setProperty('--x', `${Math.round(ou.x)}px`); l.style.setProperty('--y', `${Math.round(ou.y)}px`); l.style.setProperty('--r', `${r}px`); }
  }

  /** Le titre, pendant que le rideau se lève : la campagne, puis la mission. */
  titre(dessus, nom) {
    const { titre } = this.noeuds;
    titre.classList.toggle('hidden', !nom);
    titre.firstElementChild.textContent = dessus || '';
    titre.lastElementChild.textContent = nom || '';
  }

  /** La réplique en cours (Scene.replique), ou rien. */
  dessiner(r) {
    const { bulle, portrait, image, nom, texte, suite } = this.noeuds;
    bulle.classList.toggle('hidden', !r);
    if (!r) { this.rang = -1; return; }
    const phrase = txt(r.texte).replace(/ ([!?:;»])/g, '\u00a0$1').replace(/« /g, '«\u00a0');   // (jamais un « ! » seul à la ligne)
    if (r.rang !== this.rang) {
      this.rang = r.rang;
      const src = portraitDe(r.type, r.civ);
      portrait.classList.toggle('hidden', !src);
      if (src && image.getAttribute('src') !== src) image.src = src;
      nom.textContent = r.nom ? txt(r.nom) : '';
      // (La phrase entière est là d'emblée, à moitié cachée : la bulle a tout de suite sa taille, les mots ne sautent pas de ligne.)
      texte.innerHTML = '<span></span><span class="a-venir"></span>';
      this.bruit();
    }
    // (Les lettres se comptent sur la phrase française ; une traduction plus longue ou plus courte finit en même temps.)
    const n = Math.min(phrase.length, Math.ceil((r.lettres / Math.max(1, r.texte.length)) * phrase.length));
    texte.firstElementChild.textContent = phrase.slice(0, n);
    texte.lastElementChild.textContent = phrase.slice(n);
    suite.classList.toggle('prete', n >= phrase.length);
  }

  /** Le rideau se relève sur la partie : plus rien ne s'y touche, et l'écran s'en va de lui-même. */
  fondre() {
    document.body.classList.remove('en-scene');
    if (this.lumiere) this.lumiere.remove();
    this.racine.classList.add('finie');
    setTimeout(() => this.racine.remove(), 420);
  }

  retirer() {
    document.body.classList.remove('en-scene');
    if (this.lumiere) this.lumiere.remove();
    this.racine.remove();
  }
}
