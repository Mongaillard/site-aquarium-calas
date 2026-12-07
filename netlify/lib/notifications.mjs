// Enchaînements d’envoi : devis automatique, notification de l’équipe, facture.
import { site } from './donnees.mjs';
import { devisPdf, facturePdf } from './pdf.mjs';
import { envoyerEmail, emailDevisClient, emailFactureClient, emailNotificationEquipe } from './email.mjs';
import { noterEnvoiDevis, noterEnvoiFacture } from './dossiers.mjs';

const urlAdmin = (req, d) => new URL(`/admin/#dossier-${d.id}`, req.url).toString();

export async function envoyerDevis(d) {
  const pdf = await devisPdf(d);
  const { sujet, html } = emailDevisClient(d);
  const res = await envoyerEmail({ a: [d.client.email], sujet, html, piecesJointes: [{ nom: `Devis-${d.devis.numero}.pdf`, contenu: pdf }] });
  return { res, dossier: await noterEnvoiDevis(d, res) };
}

export async function envoyerFacture(d) {
  const pdf = await facturePdf(d);
  const { sujet, html } = emailFactureClient(d);
  const res = await envoyerEmail({ a: [d.client.email], sujet, html, piecesJointes: [{ nom: `Facture-${d.facture.numero}.pdf`, contenu: pdf }] });
  return { res, dossier: await noterEnvoiFacture(d, res) };
}

export async function notifierEquipe(req, d) {
  const { sujet, html } = emailNotificationEquipe(d, urlAdmin(req, d));
  return envoyerEmail({ a: site.gestion.emailsEquipe, sujet, html, repondreA: d.client.email });
}
