// ---------------------------------------------------------------------------
// Les achats intégrés, tels qu'Apple les veut : leurs noms et leurs phrases
// dans les trois langues du jeu, à côté de ce que js/progression-config.js en
// dit déjà (identifiant, prix en euros, consommable ou non).
//
//     node outils/ios/achats/produits.mjs     (réécrit Achats.storekit)
//
// Deux lecteurs :
//   - outils/ios/fiche-appstore.mjs, qui les crée dans App Store Connect ;
//   - Achats.storekit, le magasin d'essai d'Apple, sur lequel la compilation
//     automatique joue de vrais achats dans l'iPhone simulé (EssaiDesAchats.swift).
//
// Limites d'Apple, vérifiées par test/fiche-appstore.test.js : nom de 2 à 30
// caractères, description de 45 au plus.
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PRODUITS } from '../../../js/achats.js';
import { PROGRESSION as R } from '../../../js/progression-config.js';
import anglais from '../../../js/langues/en/progression.js';
import espagnol from '../../../js/langues/es/progression.js';

const ICI = path.dirname(fileURLToPath(import.meta.url));
export const MAGASIN_ESSAI = path.join(ICI, 'Achats.storekit');

/** Les langues de la fiche : celle du jeu, et son nom chez Apple. */
export const LANGUES_APPLE = Object.freeze({ fr: 'fr-FR', en: 'en-US', es: 'es-ES' });

const enChiffres = (x) => ({ fr: x.toLocaleString('fr-FR').replace(/\s/g, '\u00a0'), en: x.toLocaleString('en-US'), es: x >= 10000 ? x.toLocaleString('es-ES') : String(x) });
/** Un lot : le nom qu'il porte dans la boutique du jeu (js/langues/), et ses Couronnes. */
const textesDuLot = ({ nom, couronnes }) => {
  const q = enChiffres(couronnes);
  return {
    noms: { fr: `${nom} : ${q.fr} Couronnes`, en: `${anglais[nom]}: ${q.en} Crowns`, es: `${espagnol[nom]}: ${q.es} Coronas` },
    phrases: { fr: `${q.fr} Couronnes pour la boutique du jeu`, en: `${q.en} Crowns to spend in the in-game shop`, es: `${q.es} Coronas para la tienda del juego` },
  };
};

const TEXTES = {
  ...Object.fromEntries(R.boutique.lots.map((l) => [l.produit, textesDuLot(l)])),
  'offre.bienvenue': {
    noms: { fr: 'Offre de bienvenue', en: 'Welcome Offer', es: 'Oferta de bienvenida' },
    phrases: {
      fr: `2 troupes, ${R.boutique.offres.bienvenue.couronnes} Couronnes, un cadre, un titre`,
      en: `2 troops, ${R.boutique.offres.bienvenue.couronnes} Crowns, a frame and a title`,
      es: `2 tropas, ${R.boutique.offres.bienvenue.couronnes} Coronas, un marco y un título`,
    },
  },
};

/** Ce que l'examinateur d'Apple doit savoir pour retrouver l'achat dans le jeu (en anglais). */
const NOTES = {
  lot: 'Home screen > "Shop" > "Crowns", near the top. Crowns are the game’s currency: they never expire and are only spent in the shop, on troops, cosmetics and the Season Pass. No random item is ever sold.',
  offre: 'Home screen > "Shop" > "Current offers", near the top. The offer appears once the player has finished a first ranked game (a 5-minute Skirmish is enough, won or lost) and stays for 3 days. One-time purchase, restored with "Restore my purchases" at the end of the "Crowns" section.',
};

/** Les six achats, dans l'ordre de la boutique. */
export const PRODUITS_APPLE = Object.freeze(PRODUITS.map((p) => {
  const prixCentimes = p.genre === 'lot' ? R.boutique.lots.find((l) => l.id === p.id).prixCentimes : R.boutique.offres[p.id].prixCentimes;
  return Object.freeze({
    produit: p.produit, type: p.consommable ? 'CONSUMABLE' : 'NON_CONSUMABLE', prixCentimes,
    reference: TEXTES[p.produit].noms.fr.replace(/\u00a0/g, ' '), ...TEXTES[p.produit], note: NOTES[p.genre],
  });
}));

/** Le magasin d'essai : le format de fichier de Xcode (« StoreKit Configuration File »). */
export function magasinDEssai() {
  const internes = (i) => `6E0A${String(i + 1).padStart(4, '0')}`;
  return `${JSON.stringify({
    identifier: 'A1C0E55A',
    nonRenewingSubscriptions: [],
    products: PRODUITS_APPLE.map((p, i) => ({
      displayPrice: (p.prixCentimes / 100).toFixed(2),
      familyShareable: false,
      internalID: internes(i),
      localizations: Object.entries({ fr: 'fr', en: 'en_US', es: 'es_ES' }).map(([l, locale]) => ({ description: p.phrases[l], displayName: p.noms[l], locale })),
      productID: p.produit,
      referenceName: p.reference,
      type: p.type === 'CONSUMABLE' ? 'Consumable' : 'NonConsumable',
    })),
    settings: { _locale: 'fr', _storefront: 'FRA' },
    subscriptionGroups: [],
    version: { major: 3, minor: 0 },
  }, null, 2)}\n`;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  fs.writeFileSync(MAGASIN_ESSAI, magasinDEssai());
  for (const p of PRODUITS_APPLE) console.log(`${p.produit} · ${p.type} · ${(p.prixCentimes / 100).toFixed(2)} € · ${Object.values(p.noms).join(' | ')} · ${Object.values(p.phrases).map((x) => `${x} (${x.length})`).join(' | ')}`);
}
