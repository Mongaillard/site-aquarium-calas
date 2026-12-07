// POST /api/demande : demande de devis envoyée par le simulateur.
import { json, erreur, lireCorps } from '../lib/http.mjs';
import { creerDemandeDevis } from '../lib/dossiers.mjs';
import { envoyerDevis, notifierEquipe } from '../lib/notifications.mjs';
import { site } from '../lib/donnees.mjs';

export default async (req) => {
  if (req.method !== 'POST') return erreur('Méthode non autorisée', 405);
  const { corps } = await lireCorps(req);
  if (corps.botField) return json({ ok: true, numero: '—', devisEnvoye: false }); // robot : on ignore sans le dire
  const { erreurs, dossier } = await creerDemandeDevis(corps);
  if (erreurs) return erreur('Vérifiez : ' + erreurs.join(', '), 422);

  let devisEnvoye = false;
  let d = dossier;
  if (site.gestion.envoiAutomatiqueDevis) {
    const envoi = await envoyerDevis(d);
    devisEnvoye = envoi.res.envoye;
    d = envoi.dossier;
  }
  await notifierEquipe(req, d);
  return json({ ok: true, numero: d.devis.numero, devisEnvoye });
};

export const config = { path: '/api/demande' };
