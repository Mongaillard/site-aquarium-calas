// Accès administrateur : mot de passe (variable ADMIN_MOT_DE_PASSE) + jeton signé dans un cookie HttpOnly.
import { createHmac, timingSafeEqual } from 'node:crypto';

const COOKIE = 'linstant_admin';
const DUREE = 12 * 3600 * 1000;
// En local (npm run dev) : mot de passe « demo » et cookie sans Secure. Jamais en production (LINSTANT_PRODUCTION=1).
const enLocal = () => process.env.LINSTANT_STOCKAGE === 'fichiers' && !process.env.LINSTANT_PRODUCTION;
const motDePasseAttendu = () => process.env.ADMIN_MOT_DE_PASSE || (enLocal() ? 'demo' : '');
const secret = () => process.env.SECRET_SESSION || motDePasseAttendu() + ':linstant';
const signer = (texte) => createHmac('sha256', secret()).update(texte).digest('base64url');
const egal = (a, b) => { const x = Buffer.from(a); const y = Buffer.from(b); return x.length === y.length && timingSafeEqual(x, y); };

export function configure() { return !!motDePasseAttendu(); }

export function verifierMotDePasse(mdp) {
  const attendu = motDePasseAttendu();
  return !!attendu && typeof mdp === 'string' && egal(signer(mdp), signer(attendu));
}

export function cookieSession() {
  const charge = Buffer.from(JSON.stringify({ exp: Date.now() + DUREE })).toString('base64url');
  const jeton = `${charge}.${signer(charge)}`;
  return `${COOKIE}=${jeton}; Path=/api/admin; HttpOnly; SameSite=Strict; Max-Age=${DUREE / 1000}${enLocal() ? '' : '; Secure'}`;
}
export const cookieDeconnexion = () => `${COOKIE}=; Path=/api/admin; HttpOnly; SameSite=Strict; Max-Age=0`;

export function estConnecte(req) {
  if (!configure()) return false;
  const brut = (req.headers.get('cookie') || '').split(/;\s*/).find((c) => c.startsWith(COOKIE + '='));
  if (!brut) return false;
  const [charge, sig] = brut.slice(COOKIE.length + 1).split('.');
  if (!charge || !sig || !egal(sig, signer(charge))) return false;
  try { return JSON.parse(Buffer.from(charge, 'base64url').toString()).exp > Date.now(); } catch (e) { return false; }
}
