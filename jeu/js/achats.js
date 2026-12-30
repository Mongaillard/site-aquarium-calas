// ---------------------------------------------------------------------------
// Les achats en argent réel : le pont entre la boutique et le magasin
// d'applications (App Store, Google Play).
//
// Ce qui se vend en argent réel, et rien d'autre : les lots de Couronnes
// (consommables) et l'offre de bienvenue (achat unique). Jamais de coffre, de
// fragment ni de niveau : rien d'aléatoire. Tout ce qui a été payé se restaure
// sur un profil reparti de zéro (voir `restaurer`).
//
// Trois pièces :
//   le GUICHET   — celui qui encaisse. Dans l'application, c'est le magasin
//                  (extension native « NativePurchases » : voir guichetNatif) ;
//                  dans la page web, un guichet simulé qui n'encaisse rien et
//                  sert à essayer la chaîne entière. Tous ont la même forme.
//   la LIVRAISON — un achat encaissé devient des Couronnes ou des troupes par
//                  js/progression.js, sur preuve, une seule fois par
//                  transaction (le profil retient les numéros déjà livrés).
//   l'ORDRE      — livrer, ranger le profil, PUIS clore la transaction auprès
//                  du magasin. Si l'application s'arrête entre deux, le
//                  magasin représente la transaction au lancement suivant
//                  (rattraper), et le numéro déjà livré empêche de la compter
//                  deux fois.
//
// LES VENTES SONT OUVERTES (`boutique.argentReel`, js/progression-config.js)
// depuis le 28 décembre 2026. Les produits de PRODUITS doivent exister, avec
// exactement ces identifiants, dans App Store Connect (outils/ios/fiche-appstore.mjs
// les y crée) et dans la Play Console. Tant que le magasin n'en dit pas le
// prix, l'application n'en montre aucun.
//
// Tant qu'aucun serveur ne fait foi, la preuve d'un achat est la parole du
// magasin sur l'appareil (StoreKit vérifie la signature de ses transactions ;
// Google Play donne l'état de l'achat). Le jour où un serveur vérifie, il se
// branche dans `regler`, avant la livraison.
// ---------------------------------------------------------------------------

import { PROGRESSION as R } from './progression-config.js';
import { EN_MAGASIN } from './edition.js';
import { crediterLot, prendreOffreDeBienvenue } from './progression.js';

/**
 * Ce qui se vend en argent réel. `produit` est l'identifiant à créer tel quel
 * dans les deux magasins ; `consommable` dit s'il se rachète (les Couronnes)
 * ou s'il s'achète une fois et se restaure (l'offre de bienvenue).
 */
export const PRODUITS = Object.freeze([
  ...R.boutique.lots.map((lot) => Object.freeze({ produit: lot.produit, genre: 'lot', id: lot.id, consommable: true, prixCentimes: lot.prixCentimes })),
  Object.freeze({ produit: R.boutique.offres.bienvenue.produit, genre: 'offre', id: 'bienvenue', consommable: false, prixCentimes: R.boutique.offres.bienvenue.prixCentimes }),
]);
const PAR_PRODUIT = new Map(PRODUITS.map((p) => [p.produit, p]));

// --- Les guichets ------------------------------------------------------------------
//
// Un guichet, quel qu'il soit :
//   nom              « simule », « apple » ou « google »
//   ouvrir()         → vrai si l'appareil peut acheter
//   prix(produits)   → { produit: { texte, montant, devise } } : le prix dit
//                      par le magasin (« 0,99 € », 0.99, « EUR »), dans la
//                      monnaie du joueur (absent : produit pas en vente)
//   acheter(produit) → { etat, produit, transaction } ; `etat` vaut « achete »,
//                      « annule », « attente » (le magasin confirmera plus
//                      tard) ou « erreur »
//   enSouffrance()   → les achats encaissés que le jeu n'a pas encore clos
//   terminer(achat)  → clôt l'achat auprès du magasin (consomme un consommable)
//   restaurer()      → les achats que le compte du joueur a payés et que le
//                      magasin sait redire
//   ecouter(f)       → (facultatif) appelle f(achat) quand un achat arrive
//                      hors d'un appel à `acheter` (un accord parental donné
//                      plus tard, par exemple)

/**
 * Le guichet simulé : il n'encaisse rien. `issue` fixe ce qu'il répond
 * (« achete » par défaut) ; `numero` fabrique les numéros de transaction.
 */
export function guichetSimule({ issue = 'achete', numero = null } = {}) {
  let rang = 0;
  const suivant = numero || (() => `essai-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}-${++rang}`);
  let souffrance = [];
  const possedes = [];
  return {
    nom: 'simule',
    reponse: issue,
    async ouvrir() { return true; },
    async prix() { return {}; },   // (La page affiche alors le prix des réglages.)
    async acheter(produit) {
      const article = PAR_PRODUIT.get(produit);
      if (!article) return { etat: 'erreur', raison: 'inconnu', produit };
      if (this.reponse !== 'achete') return { etat: this.reponse, produit };
      const achat = { etat: 'achete', produit, transaction: suivant() };
      souffrance.push({ produit, transaction: achat.transaction });
      possedes.push({ produit, transaction: achat.transaction });
      return achat;
    },
    async enSouffrance() { return souffrance.map((a) => ({ ...a })); },
    async terminer(achat) { souffrance = souffrance.filter((a) => a.transaction !== achat.transaction); },
    async restaurer() { return possedes.map((a) => ({ ...a })); },
  };
}

/**
 * Le guichet des magasins, par l'extension « NativePurchases »
 * (@capgo/native-purchases 8.9 : StoreKit 2 sur iPhone, Play Billing sur
 * Android). `plateforme` : « apple » ou « google ».
 *
 * L'extension est réglée pour ne rien clore d'elle-même
 * (`autoFinishTransactions: false`, `autoAcknowledgePurchases: false`) : c'est
 * le jeu qui clôt, après avoir livré et rangé. Tant qu'un achat n'est pas clos,
 * le magasin le représente au lancement (`getUnfinishedTransactions`) :
 *   iPhone  — clore = `finishTransaction` ;
 *   Android — clore = consommer un lot de Couronnes (`consumePurchase`, qui
 *             permet de le racheter), reconnaître un achat unique
 *             (`acknowledgePurchase`). Google rembourse un achat non reconnu
 *             au bout de trois jours.
 * Un achat que le magasin confirme après coup (accord parental) arrive par
 * `ecouter`, sur iPhone ; sur Android, au lancement suivant.
 *
 * Vérifié contre le code de l'extension, et joué de bout en bout sur l'iPhone
 * simulé avec le magasin d'essai d'Apple (outils/ios/achats/, à chaque envoi).
 */
export function guichetNatif(extension, plateforme = 'apple') {
  const GENRE = 'inapp';
  const achatDe = (t) => ({
    produit: t.productIdentifier,
    transaction: String(t.transactionId || t.orderId || t.purchaseToken || ''),
    jeton: t.purchaseToken || null,
  });
  // Android dit l'état de l'achat : « 1 », payé ; « 0 », paiement en attente (espèces, accord). iPhone ne dit rien : payé.
  const paye = (t) => t.purchaseState === undefined || t.purchaseState === null || String(t.purchaseState) === '1';
  // (Un achat remboursé ou retiré par le magasin ne se livre pas.)
  const livrable = (t) => !!t && PAR_PRODUIT.has(t.productIdentifier) && paye(t) && !t.revocationDate;
  const connus = (liste) => (liste || []).filter(livrable).map(achatDe).filter((a) => a.transaction);
  return {
    nom: plateforme,
    async ouvrir() {
      try {
        if (extension.configure) await extension.configure({ autoFinishTransactions: false });
        const r = await extension.isBillingSupported();
        return !!(r && r.isBillingSupported);
      } catch { return false; }
    },
    async prix(produits) {
      const r = await extension.getProducts({ productIdentifiers: produits, productType: GENRE });
      return Object.fromEntries(((r && r.products) || []).filter((p) => p && p.identifier && p.priceString)
        .map((p) => [p.identifier, { texte: p.priceString, montant: Number(p.price) > 0 ? Number(p.price) : null, devise: p.currencyCode || null }]));
    },
    // Le pays du compte : « FRA » sur iPhone, « FR » sur Android ; vide quand le magasin ne le sait pas.
    async pays() {
      const r = await extension.getStorefront();
      return (r && r.countryCode) || '';
    },
    async acheter(produit) {
      try {
        const t = await extension.purchaseProduct({ productIdentifier: produit, productType: GENRE, quantity: 1, isConsumable: false, autoAcknowledgePurchases: false });
        if (!t || !paye(t)) return { etat: 'attente', produit };
        if (t.revocationDate) return { etat: 'erreur', raison: 'magasin', produit };
        const achat = achatDe({ ...t, productIdentifier: produit });
        return achat.transaction ? { etat: 'achete', ...achat } : { etat: 'erreur', raison: 'sansNumero', produit };
      } catch (erreur) {
        const message = String((erreur && (erreur.message || erreur.code)) || erreur || '');
        if (/cancel|annul/i.test(message)) return { etat: 'annule', produit };
        if (/pending|deferred|attente/i.test(message)) return { etat: 'attente', produit };
        return { etat: 'erreur', raison: 'magasin', produit, message };
      }
    },
    async enSouffrance() {
      const r = await extension.getUnfinishedTransactions();
      return connus(r && r.transactions);
    },
    async terminer(achat) {
      const article = PAR_PRODUIT.get(achat.produit);
      if (plateforme === 'google') {
        if (!achat.jeton) return;
        if (article && article.consommable) await extension.consumePurchase({ purchaseToken: achat.jeton });
        else await extension.acknowledgePurchase({ purchaseToken: achat.jeton });
      } else {
        await extension.finishTransaction({ transactionId: achat.transaction });
      }
    },
    // iPhone : tout l'historique du compte, lots de Couronnes compris — StoreKit les redit depuis iOS 18, parce
    // qu'Info.plist le demande (SKIncludeConsumableInAppPurchaseHistory, outils/ios/projet.mjs) ; avant, l'offre seule.
    // Android : ce que le compte possède encore (un lot consommé n'y est plus).
    async restaurer() {
      await extension.restorePurchases();
      const r = await extension.getPurchases({ productType: GENRE, onlyCurrentEntitlements: plateforme === 'google' });
      return connus(r && r.purchases);
    },
    ecouter(fonction) {
      if (!extension.addListener) return;
      extension.addListener('transactionUpdated', (t) => { const [achat] = connus([t]); if (achat) fonction(achat); });
    },
  };
}

/**
 * Le guichet de cette édition : le simulé dans la page web ; dans
 * l'application, celui du magasin si les ventes sont ouvertes et l'extension
 * présente — sinon aucun, et la boutique ne montre aucun prix en argent réel.
 * (`ouvertes` et `hote` ne se donnent que dans les essais.)
 */
export function guichetParDefaut({ ouvertes = R.boutique.argentReel === true, hote = typeof globalThis !== 'undefined' ? globalThis.Capacitor : null } = {}) {
  if (!EN_MAGASIN) return guichetSimule();
  if (!ouvertes) return null;
  const extension = hote && hote.Plugins ? hote.Plugins.NativePurchases : null;
  if (!extension) return null;
  return guichetNatif(extension, hote.getPlatform && hote.getPlatform() === 'android' ? 'google' : 'apple');
}

// --- L'état des ventes ---------------------------------------------------------------

let guichet = null;      // celui qui encaisse ; null : ventes fermées
let ouvert = false;      // il a répondu présent
let affiches = {};       // les prix dits par le magasin, par produit : { texte, montant, devise }
let enCours = null;      // le produit dont l'achat est en route
let pays = '';           // le pays du compte, dit par le magasin (« FRA ») ; vide : pas encore su

/** Vrai quand quelque chose peut s'acheter ici (pour de vrai, ou en simulation). */
export const ventesOuvertes = () => !!guichet && ouvert;
/** Vrai quand le guichet est le simulé : rien n'est encaissé. */
export const ventesSimulees = () => ventesOuvertes() && guichet.nom === 'simule';
/** Le produit dont l'achat est en route, ou null. */
export const achatEnCours = () => enCours;
/** Le prix dit par le magasin pour ce produit (« 0,99 € », dans la monnaie du joueur), ou null. */
export const prixAffiche = (produit) => (affiches[produit] && affiches[produit].texte) || null;
/**
 * Ce que valent des Couronnes en argent réel, au prix du premier lot (le plus
 * cher à la Couronne : la valeur annoncée n'est jamais sous-estimée) :
 * `{ montant, devise }`. Dans la monnaie que dit le magasin ; à défaut — page
 * web, magasin muet — en euros, au prix des réglages.
 */
export function valeurDesCouronnes(couronnes) {
  const lot = R.boutique.lots[0], dit = affiches[lot.produit];
  const [prix, devise] = dit && dit.montant > 0 && dit.devise ? [dit.montant, dit.devise] : [lot.prixCentimes / 100, 'EUR'];
  return { montant: couronnes * prix / lot.couronnes, devise };
}
/** Vrai si ce produit s'achète ici, maintenant : au guichet simulé, tous ; au magasin, ceux dont il a dit le prix. */
export const vendable = (produit) => ventesOuvertes() && PAR_PRODUIT.has(produit) && (guichet.nom === 'simule' || prixAffiche(produit) !== null);

/**
 * Redemande ses prix au magasin (au lancement ; puis à l'ouverture de la
 * boutique s'il n'avait pas répondu — l'appareil était hors ligne). Renvoie
 * vrai si au moins un produit a maintenant son prix.
 */
export async function relireLesPrix() {
  if (!ventesOuvertes()) return false;
  const mien = guichet;
  let lus = {};
  // (Le pays se demande en même temps, et ne retarde jamais les prix de plus de trois secondes.)
  const lePays = !mien.pays ? '' : new Promise((ok) => {
    const tard = setTimeout(ok, 3000, '');
    mien.pays().catch(() => '').then((x) => { clearTimeout(tard); ok(x); });
  });
  try { lus = (await mien.prix(PRODUITS.map((p) => p.produit))) || {}; } catch { lus = {}; }
  const ici = String((await lePays) || '').toUpperCase();
  if (guichet !== mien) return false;
  if (ici) pays = ici;
  if (Object.keys(lus).length || !Object.keys(affiches).length) affiches = lus;
  return PRODUITS.some((p) => prixAffiche(p.produit) !== null);
}
/**
 * Vrai si les coffres surprise peuvent se vendre à ce joueur : pas dans un pays qui l'interdit (réglages,
 * boutique.coffresInterdits). Dans l'application, tant que le magasin n'a pas dit le pays, on ne les montre pas :
 * mieux vaut un rayon de moins qu'une vente interdite. La page web n'encaisse rien : ils y sont toujours.
 */
export const coffresSurprisePermis = ({ enMagasin = EN_MAGASIN } = {}) => (guichet && guichet.nom !== 'simule') || enMagasin
  ? pays !== '' && !R.boutique.coffresInterdits.includes(pays)
  : true;

/** Vrai quand le magasin est ouvert mais n'a dit aucun prix, ou pas le pays : il faudra les lui redemander. */
export const prixManquants = () => ventesOuvertes() && guichet.nom !== 'simule' && (pays === '' || !PRODUITS.some((p) => prixAffiche(p.produit) !== null));

/** Ferme les ventes (les essais ; un changement de guichet). */
export function fermerLesVentes() { guichet = null; ouvert = false; affiches = {}; enCours = null; pays = ''; }

/**
 * Ouvre les ventes avec ce guichet : lui demande s'il peut vendre, relève ses
 * prix, livre ce qui restait en souffrance, et écoute les achats qui
 * arriveront plus tard. `rangement` : `{ lire, ecrire }` — lire le profil, le
 * ranger (ecrire renvoie false si l'appareil refuse). `quandUnAchatArrive(r)`
 * est appelé pour chaque achat livré hors d'un appel à `acheter`.
 * Renvoie les achats rattrapés (souvent aucun).
 */
export async function ouvrirLesVentes(nouveau, rangement, { quandUnAchatArrive = null } = {}) {
  fermerLesVentes();
  if (!nouveau) return [];
  try { if (!(await nouveau.ouvrir())) return []; } catch { return []; }
  guichet = nouveau;
  ouvert = true;
  await relireLesPrix();
  if (guichet.ecouter) {
    const mien = guichet;
    try {
      guichet.ecouter((achat) => {
        if (guichet !== mien) return;
        regler(achat, rangement).then((r) => { if (r.etat === 'achete' && quandUnAchatArrive) quandUnAchatArrive(r); }).catch(() => {});
      });
    } catch { /* sans écoute : le rattrapage du lancement suffit */ }
  }
  return rattraper(rangement);
}

// --- Livrer ------------------------------------------------------------------------------

/**
 * Ce qu'un achat encaissé donne au profil — sans rien ranger. Renvoie
 * `{ profil, evenements }`, ou `{ erreur }` : 'inconnu' (produit que le jeu ne
 * vend pas), 'preuve', 'dejaCredite', 'fermee'.
 */
export function livrer(profil, achat, { restauration = false } = {}) {
  const article = achat ? PAR_PRODUIT.get(achat.produit) : null;
  if (!article) return { erreur: 'inconnu' };
  const preuve = { valide: true, transaction: achat.transaction };
  if (article.genre === 'lot') return crediterLot(profil, article.id, { ...preuve, lot: article.id });
  return prendreOffreDeBienvenue(profil, { ...preuve, offre: article.id, ...(restauration ? { restauration: true } : {}) });
}

/** Livre, range, puis clôt. Jamais clos sans être rangé : le magasin représentera l'achat. */
async function regler(achat, { lire, ecrire }, options = {}) {
  const r = livrer(lire(), achat, options);
  if (r.erreur === 'dejaCredite' || r.erreur === 'fermee') {
    try { await guichet.terminer(achat); } catch { /* il sera clos une autre fois */ }
    return { etat: 'deja', produit: achat.produit };
  }
  if (r.erreur) return { etat: 'erreur', raison: r.erreur, produit: achat.produit };
  if (!ecrire(r.profil)) return { etat: 'erreur', raison: 'ecriture', produit: achat.produit };
  try { await guichet.terminer(achat); } catch { /* livré et rangé : le numéro retenu empêchera de le recompter */ }
  return { etat: 'achete', produit: achat.produit, profil: r.profil, evenements: r.evenements };
}

/**
 * Achète un produit : le guichet encaisse, puis l'achat est livré, rangé et
 * clos. Renvoie `{ etat, produit }` — « achete » (avec `profil` et
 * `evenements`), « annule », « attente », « deja », « erreur » (avec `raison`),
 * « ferme » (rien ne se vend ici) ou « occupe » (un achat est déjà en route).
 */
export async function acheter(produit, rangement) {
  if (!vendable(produit)) return { etat: 'ferme', produit };
  if (enCours) return { etat: 'occupe', produit };
  enCours = produit;
  try {
    const achat = await guichet.acheter(produit);
    if (!achat || achat.etat !== 'achete') return achat || { etat: 'erreur', raison: 'magasin', produit };
    return await regler(achat, rangement);
  } catch {
    return { etat: 'erreur', raison: 'magasin', produit };
  } finally {
    enCours = null;
  }
}

/**
 * Livre ce que le magasin a encaissé et que le jeu n'a pas clos (au lancement).
 * Renvoie ce qui a été livré. Un achat représenté alors qu'il est déjà livré
 * (l'application s'est arrêtée juste avant de le clore) n'est pas recompté :
 * le profil a retenu son numéro. Il est seulement clos.
 */
export async function rattraper(rangement) {
  if (!ventesOuvertes()) return [];
  let liste = [];
  try { liste = await guichet.enSouffrance(); } catch { return []; }
  const livres = [];
  for (const achat of liste) {
    const r = await regler(achat, rangement);
    if (r.etat === 'achete') livres.push(r);
  }
  return livres;
}

/**
 * « Restaurer mes achats » : rend ce que le compte du joueur a payé et que ce
 * profil n'a pas — l'offre de bienvenue, et les lots de Couronnes que le magasin
 * sait encore redire. Un profil ne retrouve jamais deux fois le même achat (il
 * retient les numéros livrés) : seul un profil reparti de zéro (application
 * réinstallée, données effacées) reçoit quelque chose, et il a perdu avec le
 * reste ce que ses Couronnes avaient acheté. Renvoie `{ etat, rendus }` —
 * « restaure » avec ce qui a été rendu (peut-être rien), « ferme », « erreur ».
 */
export async function restaurer(rangement) {
  if (!ventesOuvertes()) return { etat: 'ferme', rendus: [] };
  let liste = [];
  try { liste = await guichet.restaurer(); } catch { return { etat: 'erreur', rendus: [] }; }
  const rendus = [];
  for (const achat of liste) {
    const r = await regler(achat, rangement, { restauration: true });
    if (r.etat === 'achete') rendus.push(r);
  }
  return { etat: 'restaure', rendus };
}
