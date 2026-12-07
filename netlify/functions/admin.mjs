// /api/admin/* : espace de gestion (protégé par mot de passe).
import { json, erreur, lireCorps } from '../lib/http.mjs';
import { configure, verifierMotDePasse, cookieSession, cookieDeconnexion, estConnecte } from '../lib/auth.mjs';
import {
  listerDossiers, lireDossier, modifierDossier, supprimerDossier, creerDossierManuel, facturer, marquerPayee,
  lireBlocages, ajouterBlocage, retirerBlocage, resume, STATUTS,
} from '../lib/dossiers.mjs';
import { envoyerDevis, envoyerFacture } from '../lib/notifications.mjs';
import { devisPdf, facturePdf } from '../lib/pdf.mjs';
import { site, formules, options, decors, catalogue } from '../lib/donnees.mjs';

const pdf = (buffer, nom) => new Response(buffer, { headers: { 'Content-Type': 'application/pdf', 'Content-Disposition': `inline; filename="${nom}"`, 'Cache-Control': 'no-store' } });
const csvCellule = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

export default async (req) => {
  const url = new URL(req.url);
  const chemin = url.pathname.replace(/^\/api\/admin\/?/, '').split('/').filter(Boolean);
  const [r0, id, r2, r3] = chemin;
  const m = req.method;

  if (r0 === 'connexion' && m === 'POST') {
    if (!configure()) return erreur('Accès non configuré : définissez ADMIN_MOT_DE_PASSE dans Netlify.', 503);
    const { corps } = await lireCorps(req);
    if (!verifierMotDePasse(corps.motDePasse)) { await attendre(800); return erreur('Mot de passe incorrect', 401); }
    return json({ ok: true }, 200, { 'Set-Cookie': cookieSession() });
  }
  if (r0 === 'deconnexion') return json({ ok: true }, 200, { 'Set-Cookie': cookieDeconnexion() });
  if (!estConnecte(req)) return erreur('Connexion requise', 401);

  if (r0 === 'moi') return json({ ok: true });

  if (r0 === 'references') {
    return json({
      ok: true, statuts: STATUTS, catalogue,
      formules: formules.liste.filter((f) => f.actif).map((f) => ({ id: f.id, nom: f.nom })),
      decors: decors.liste.filter((d) => d.actif).map((d) => d.nom),
      options: options.liste.filter((o) => o.actif && o.dansSimulateur).map((o) => ({ id: o.id, nom: o.nom, particulier: o.particulier, entreprise: o.entreprise })),
      reglages: { envoiAutomatiqueDevis: site.gestion.envoiAutomatiqueDevis, capaciteParJour: site.gestion.capaciteParJour, ibanAFournir: site.facturation.ibanAFournir, emailConfigure: !!process.env.RESEND_API_KEY },
    });
  }

  if (r0 === 'blocages') {
    if (m === 'GET') return json({ ok: true, liste: await lireBlocages() });
    const { corps } = await lireCorps(req);
    if (m === 'POST') { const liste = await ajouterBlocage(corps.date, corps.motif); return liste ? json({ ok: true, liste }) : erreur('Date invalide'); }
    if (m === 'DELETE') return json({ ok: true, liste: await retirerBlocage(corps.date) });
  }

  if (r0 === 'export.csv') {
    const lignes = (await listerDossiers()).map(resume);
    const cols = ['devis', 'facture', 'statut', 'type', 'univers', 'creeLe', 'date', 'debut', 'fin', 'client', 'societe', 'email', 'telephone', 'lieu', 'typeEvenement', 'formule', 'total', 'echeance', 'payee'];
    const csv = '﻿' + [cols.join(';'), ...lignes.map((l) => cols.map((c) => csvCellule(l[c])).join(';'))].join('\r\n');
    return new Response(csv, { headers: { 'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': 'attachment; filename="linstant-dossiers.csv"' } });
  }

  if (r0 === 'dossiers' && !id) {
    if (m === 'GET') return json({ ok: true, dossiers: (await listerDossiers()).map(resume) });
    if (m === 'POST') { const { corps } = await lireCorps(req); return json({ ok: true, dossier: await creerDossierManuel(corps) }); }
  }

  if (r0 === 'dossiers' && id) {
    let d = await lireDossier(id);
    if (!d) return erreur('Dossier introuvable', 404);
    if (!r2) {
      if (m === 'GET') return json({ ok: true, dossier: d });
      if (m === 'PATCH') {
        const { corps } = await lireCorps(req);
        const res = await modifierDossier(id, corps);
        return res?.erreur ? erreur(res.erreur) : json({ ok: true, dossier: res });
      }
      if (m === 'DELETE') { await supprimerDossier(id); return json({ ok: true }); }
    }
    if (r2 === 'devis.pdf' && d.devis) return pdf(await devisPdf(d), `Devis-${d.devis.numero}.pdf`);
    if (r2 === 'facture.pdf' && d.facture) return pdf(await facturePdf(d), `Facture-${d.facture.numero}.pdf`);
    if (r2 === 'devis' && r3 === 'envoyer' && m === 'POST' && d.devis) {
      const { res, dossier } = await envoyerDevis(d);
      return res.envoye ? json({ ok: true, dossier }) : erreur('Devis non envoyé : ' + res.raison, 502);
    }
    if (r2 === 'facture' && !r3 && m === 'POST') {
      const res = await facturer(id);
      return res.erreur ? erreur(res.erreur) : json({ ok: true, dossier: res.dossier });
    }
    if (r2 === 'facture' && r3 === 'envoyer' && m === 'POST' && d.facture) {
      const { res, dossier } = await envoyerFacture(d);
      return res.envoye ? json({ ok: true, dossier }) : erreur('Facture non envoyée : ' + res.raison, 502);
    }
    if (r2 === 'payee' && m === 'POST') {
      const { corps } = await lireCorps(req);
      const res = await marquerPayee(id, corps.date);
      return res.erreur ? erreur(res.erreur) : json({ ok: true, dossier: res.dossier });
    }
  }
  return erreur('Action inconnue', 404);
};

export const config = { path: ['/api/admin', '/api/admin/*'] };
