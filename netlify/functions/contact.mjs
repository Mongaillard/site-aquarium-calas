// POST /api/contact : formulaire de contact (JSON depuis le site, ou envoi classique sans JavaScript).
import { json, erreur, lireCorps } from '../lib/http.mjs';
import { creerMessageContact } from '../lib/dossiers.mjs';
import { notifierEquipe } from '../lib/notifications.mjs';

export default async (req) => {
  if (req.method !== 'POST') return erreur('Méthode non autorisée', 405);
  const { json: enJson, corps } = await lireCorps(req);
  if (corps['bot-field']) return enJson ? json({ ok: true }) : Response.redirect(new URL('/merci/', req.url), 303);
  const { erreurs, dossier } = await creerMessageContact(corps);
  if (erreurs) return enJson ? erreur('Vérifiez : ' + erreurs.join(', '), 422) : new Response('Formulaire incomplet : ' + erreurs.join(', '), { status: 422 });
  await notifierEquipe(req, dossier);
  return enJson ? json({ ok: true }) : Response.redirect(new URL('/merci/', req.url), 303);
};

export const config = { path: '/api/contact' };
