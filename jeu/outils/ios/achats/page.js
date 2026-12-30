// ---------------------------------------------------------------------------
// La moitié « page » de l'essai des achats (EssaiDesAchats.swift) : ce que le
// test lit et touche dans le jeu, par les vrais boutons de la boutique.
//
// Glissé par la compilation automatique dans la copie de la page qui sert au
// simulateur (.github/workflows/application-ios.yml, « achats ») — jamais dans
// l'application livrée.
// ---------------------------------------------------------------------------
import { PRODUITS, ventesOuvertes, ventesSimulees, prixAffiche, prixManquants } from './js/achats.js';
import { ouvrirProgression } from './js/progression-ecrans.js';
import { lireProgression, effacerLesDonnees } from './js/save.js';

const boutique = () => document.getElementById('progression');
const bouton = (act, arg) => boutique().querySelector(`[data-act="${act}"]${arg ? `[data-arg="${arg}"]` : ''}`);

window.__essaiAchats = {
  /** Tout ce que le test regarde, en une fois. */
  etat() {
    const p = lireProgression(), page = boutique();
    return JSON.stringify({
      ouvertes: ventesOuvertes(), simulees: ventesSimulees(), muet: prixManquants(), edition: window.__EDITION || null,
      prix: Object.fromEntries(PRODUITS.map((x) => [x.produit, prixAffiche(x.produit)])),
      couronnes: p.couronnes, transactions: p.boutique.transactions, offrePrise: p.boutique.bienvenuePrise, troupes: Object.keys(p.debloquees || {}).filter((t) => p.debloquees[t]),
      coffres: page.querySelectorAll('.prog-coffre-surprise').length,
      lots: [...page.querySelectorAll('[data-act="acheterLot"]')].map((b) => `${b.dataset.arg}=${b.textContent.trim()}`),
      annonce: ((page.querySelector('.prog-annonce') || {}).textContent || '').replace(/\s+/g, ' ').trim(),
      texte: page.textContent.replace(/\s+/g, ' ').trim().slice(0, 400),
    });
  },
  boutique() { ouvrirProgression('boutique'); return true; },
  /** Touche un bouton de la boutique ; faux s'il n'y est pas, ou s'il est figé. */
  toucher(act, arg) { const b = bouton(act, arg); if (!b || b.disabled) return false; b.click(); return true; },
  /** Comme une application réinstallée : plus rien du joueur. (`operations` grimpe : la copie native ne le fait pas revenir.) */
  effacer() { return effacerLesDonnees(); },
};
