// Remplacements des modules serveur pour la démonstration dans le navigateur.

// stockage : localStorage (ou mémoire si indisponible)
const PREFIXE = 'linstant-demo:';
const memoire = new Map();
const ls = (() => { try { const k = PREFIXE + 'test'; localStorage.setItem(k, '1'); localStorage.removeItem(k); return localStorage; } catch (e) { return null; } })();
const brut = {
  get: (k) => (ls ? ls.getItem(PREFIXE + k) : memoire.get(k) ?? null),
  set: (k, v) => { if (ls) { try { ls.setItem(PREFIXE + k, v); return; } catch (e) { /* plein */ } } memoire.set(k, v); },
  del: (k) => (ls ? ls.removeItem(PREFIXE + k) : memoire.delete(k)),
  keys: () => (ls ? Object.keys(ls).filter((k) => k.startsWith(PREFIXE)).map((k) => k.slice(PREFIXE.length)) : [...memoire.keys()]),
};
const instance = {
  async lire(cle) { const v = brut.get(cle); try { return v ? JSON.parse(v) : null; } catch (e) { return null; } },
  async ecrire(cle, valeur) { brut.set(cle, JSON.stringify(valeur)); },
  async supprimer(cle) { brut.del(cle); },
  async lister(prefixe) { return brut.keys().filter((k) => k.startsWith(prefixe)); },
};
export async function stockage() { return instance; }

// authentification : mot de passe « demo », session dans le navigateur
const CLE = 'linstant-demo-session';
const lireSession = () => { try { return sessionStorage.getItem(CLE) === 'oui'; } catch (e) { return !!globalThis.__demoSession; } };
const ecrireSession = (v) => { try { v ? sessionStorage.setItem(CLE, 'oui') : sessionStorage.removeItem(CLE); } catch (e) { globalThis.__demoSession = v; } };
export const configure = () => true;
export const verifierMotDePasse = (mdp) => mdp === 'demo';
export const cookieSession = () => { ecrireSession(true); return 'demo=1'; };
export const cookieDeconnexion = () => { ecrireSession(false); return 'demo=0'; };
export const estConnecte = () => lireSession();

// e-mails : simulés
export async function envoyerDevis(d) {
  const { noterEnvoiDevis } = await import('../../netlify/lib/dossiers.mjs');
  return { res: { envoye: true }, dossier: await noterEnvoiDevis(d, { envoye: true }) };
}
export async function envoyerFacture(d) {
  const { noterEnvoiFacture } = await import('../../netlify/lib/dossiers.mjs');
  return { res: { envoye: true }, dossier: await noterEnvoiFacture(d, { envoye: true }) };
}
export async function notifierEquipe() { return { envoye: true }; }

// PDF : remplacés par des exemples dans l’interface
export async function devisPdf() { return new Uint8Array(); }
export async function facturePdf() { return new Uint8Array(); }

// node:crypto
export const randomUUID = () => (globalThis.crypto?.randomUUID ? crypto.randomUUID()
  : 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => { const r = Math.random() * 16 | 0; return (c === 'x' ? r : (r & 3 | 8)).toString(16); }));
