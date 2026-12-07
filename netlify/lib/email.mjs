// Envoi d’e-mails via Resend (https://resend.com). En local, les e-mails sont écrits dans .donnees/emails/.
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { site } from './donnees.mjs';
import { dateLongue } from './dates.mjs';

const echapper = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const chf = (n) => n == null ? 'à confirmer' : n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, "'") + ' CHF';

export async function envoyerEmail({ a, sujet, html, piecesJointes = [], repondreA }) {
  const cle = process.env.RESEND_API_KEY;
  const de = process.env.EMAIL_EXPEDITEUR;
  if (process.env.LINSTANT_STOCKAGE === 'fichiers' && !process.env.LINSTANT_PRODUCTION && !cle) {
    const dossier = join(process.cwd(), '.donnees', 'emails');
    await mkdir(dossier, { recursive: true });
    const nom = `${Date.now()}-${sujet.replace(/[^\w-]+/g, '_').slice(0, 50)}`;
    await writeFile(join(dossier, nom + '.html'), `<!-- À : ${a.join(', ')} -->\n<!-- Sujet : ${sujet} -->\n${html}`);
    for (const p of piecesJointes) await writeFile(join(dossier, nom + '-' + p.nom), p.contenu);
    return { envoye: true, raison: 'écrit en local dans .donnees/emails' };
  }
  if (!cle || !de) return { envoye: false, raison: 'envoi d’e-mails non configuré (RESEND_API_KEY / EMAIL_EXPEDITEUR)' };
  try {
    const rep = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${cle}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from: de, to: a, subject: sujet, html, reply_to: repondreA || site.email,
        attachments: piecesJointes.map((p) => ({ filename: p.nom, content: p.contenu.toString('base64') })),
      }),
    });
    if (!rep.ok) return { envoye: false, raison: `le service d’e-mail a répondu ${rep.status}` };
    return { envoye: true };
  } catch (e) {
    return { envoye: false, raison: 'service d’e-mail injoignable' };
  }
}

const cadre = (contenu) => `<!DOCTYPE html><html lang="fr"><body style="margin:0;background:#f4eee5;font-family:Helvetica,Arial,sans-serif;color:#26231e">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fbf8f3;border-radius:8px">
<tr><td style="padding:28px 32px 8px;text-align:center"><div style="font-family:Georgia,serif;font-size:26px;letter-spacing:3px">L’INSTANT</div>
<div style="font-size:9px;letter-spacing:5px;color:#6a6257;margin-top:4px">PHOTOBOOTH</div></td></tr>
<tr><td style="padding:16px 32px 30px;font-size:15px;line-height:1.6">${contenu}</td></tr>
<tr><td style="padding:16px 32px;background:#34362a;color:#e9e0d0;font-size:12px;border-radius:0 0 8px 8px">${echapper(site.email)} · ${echapper(site.telephone)} · ${echapper(site.zone)}</td></tr>
</table></td></tr></table></body></html>`;

export function emailDevisClient(d) {
  const v = d.devis;
  return {
    sujet: `Votre devis L’INSTANT n° ${v.numero}`,
    html: cadre(`<p>Bonjour ${echapper(d.client.prenom || d.client.nom)},</p>
<p>Merci pour votre demande pour le <strong>${echapper(dateLongue(d.evenement.date))}</strong>. Vous trouverez votre devis en pièce jointe.</p>
<p style="font-size:20px;font-family:Georgia,serif;margin:20px 0">${v.aPartirDe ? 'À partir de ' : ''}${chf(v.total)}</p>
${v.aConfirmer?.length ? `<p style="color:#a65b42">À confirmer ensemble : ${echapper(v.aConfirmer.join(', '))}.</p>` : ''}
<p>Pour réserver votre date, il suffit de répondre à cet e-mail pour accepter le devis. Il est valable jusqu’au ${echapper(dateLongue(v.validite))}.</p>
<p>Une question ? Répondez simplement à ce message.</p><p>À très vite,<br>L’équipe L’INSTANT</p>
<p style="font-size:12px;color:#6a6257">${echapper(site.mentionTva)}</p>`),
  };
}

export function emailFactureClient(d) {
  const f = d.facture;
  return {
    sujet: `Votre facture L’INSTANT n° ${f.numero}`,
    html: cadre(`<p>Bonjour ${echapper(d.client.prenom || d.client.nom)},</p>
<p>Merci encore pour votre confiance. Vous trouverez en pièce jointe la facture <strong>${echapper(f.numero)}</strong> d’un montant de <strong>${chf(f.total)}</strong>, payable jusqu’au ${echapper(dateLongue(f.echeance))}.</p>
<p>Vous pouvez la régler par virement ou en scannant la section de paiement QR avec votre application bancaire.</p><p>Belle journée,<br>L’équipe L’INSTANT</p>`),
  };
}

export function emailNotificationEquipe(d, urlAdmin) {
  const lignes = [
    ['Type', d.type === 'contact' ? 'Message de contact' : 'Demande de devis'], ['Univers', d.univers],
    ['Client', [d.client.prenom, d.client.nom].filter(Boolean).join(' ') + (d.client.societe ? ` (${d.client.societe})` : '')],
    ['E-mail', d.client.email], ['Téléphone', d.client.telephone], ['Date', dateLongue(d.evenement?.date)], ['Lieu', d.evenement?.lieu],
    ['Estimation', d.devis ? chf(d.devis.total) + (d.devis.aConfirmer?.length ? ' (+ à confirmer)' : '') : ''], ['Message', d.message],
  ].filter(([, v]) => v);
  return {
    sujet: `${d.type === 'contact' ? 'Nouveau message' : 'Nouvelle demande de devis'} : ${[d.client.prenom, d.client.nom].filter(Boolean).join(' ')}${d.evenement?.date ? ' — ' + d.evenement.date : ''}`,
    html: cadre(`<table style="width:100%;font-size:14px;border-collapse:collapse">${lignes.map(([k, v]) => `<tr><td style="padding:6px 8px 6px 0;color:#6a6257;vertical-align:top;width:110px">${echapper(k)}</td><td style="padding:6px 0">${echapper(v).replace(/\n/g, '<br>')}</td></tr>`).join('')}</table>
<p style="margin-top:22px"><a href="${echapper(urlAdmin)}" style="background:#34362a;color:#f6efe3;padding:12px 20px;border-radius:30px;text-decoration:none;font-size:13px">Ouvrir le dossier</a></p>`),
  };
}
