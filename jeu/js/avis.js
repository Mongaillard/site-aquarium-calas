// ---------------------------------------------------------------------------
// La demande de note de l'App Store (les étoiles). Dans l'application
// seulement (extension « InAppReview », la fenêtre du système) : ailleurs, il
// n'y a pas d'hôte et rien ne se demande.
//
// Les règles :
//   - au retour d'une victoire, jamais pendant une partie, jamais après une
//     défaite ni autour d'un achat ;
//   - pas avant la troisième victoire (la première est celle des rappels) ;
//   - puis au plus tous les quatre mois, et dix victoires plus tard ;
//   - aucune question du jeu avant celle du système, aucune récompense : Apple
//     l'interdit (5.6.1), et c'est iOS qui décide de montrer la fenêtre ou non
//     (trois fois par an au plus ; jamais dans TestFlight).
// ---------------------------------------------------------------------------

export const CLE_AVIS = 'aem.avis';
export const REGLES_AVIS = { victoires: 3, jours: 120, victoiresEnPlus: 10 };

const JOUR = 86400000;
const stockageDuNavigateur = () => { try { return globalThis.localStorage || null; } catch { return null; } };

/** La dernière demande : son instant et les victoires d'alors ; null s'il n'y en a pas eu. */
export function derniereDemande(stockage = stockageDuNavigateur()) {
  let lu = null;
  try { lu = stockage ? JSON.parse(stockage.getItem(CLE_AVIS) || 'null') : null; } catch { lu = null; }
  return lu && Number.isFinite(lu.quand) && Number.isFinite(lu.victoires) ? { quand: lu.quand, victoires: lu.victoires } : null;
}

/** Est-ce le bon moment ? (`victoires` : celles du profil ; le joueur vient d'en gagner une.) */
export function estLeMoment(victoires, derniere, maintenant) {
  if (!(victoires >= REGLES_AVIS.victoires)) return false;
  return !derniere || (maintenant - derniere.quand >= REGLES_AVIS.jours * JOUR && victoires - derniere.victoires >= REGLES_AVIS.victoiresEnPlus);
}

/** La fenêtre du système ; null hors de l'application. */
export function hoteDesAvis(capacitor = typeof globalThis !== 'undefined' ? globalThis.Capacitor : null) {
  const n = capacitor && capacitor.Plugins ? capacitor.Plugins.InAppReview : null;
  return n && typeof n.requestReview === 'function' ? { async demander() { try { await n.requestReview(); } catch { /* le système a refusé : sans gravité */ } } } : null;
}

/** Au retour d'une victoire : demande la note si c'est le moment. Renvoie true si la demande est partie. */
export async function demanderUnAvis(hote, victoires, { maintenant = Date.now(), stockage = stockageDuNavigateur() } = {}) {
  if (!hote || !estLeMoment(victoires, derniereDemande(stockage), maintenant)) return false;
  // (Gardé d'abord : sans mémoire où l'écrire, on ne demande pas — ce serait demander à chaque victoire.)
  try { if (!stockage) return false; stockage.setItem(CLE_AVIS, JSON.stringify({ quand: maintenant, victoires })); } catch { return false; }
  await hote.demander();
  return true;
}
