// Génération des devis et factures PDF (PDFKit + QR-facture suisse).
import PDFDocument from 'pdfkit';
import { SwissQRBill } from 'swissqrbill/pdf';
import { site } from './donnees.mjs';
import { dateLongue, dateCourte } from './dates.mjs';

const OLIVE = '#34362a';
const GRIS = '#6a6257';
const LIN = '#ebe2d5';
const TERRA = '#a65b42';
const M = 50; // marge
const L = 595.28 - 2 * M; // largeur utile A4

// Les polices standard PDF ne connaissent pas les espaces fines
const t = (s) => String(s ?? '').replace(/[  ]/g, ' ');
const chf = (n) => n == null ? 'À confirmer' : n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, "'") + ' CHF';

function versBuffer(doc) {
  return new Promise((ok, ko) => {
    const morceaux = [];
    doc.on('data', (c) => morceaux.push(c));
    doc.on('end', () => ok(Buffer.concat(morceaux)));
    doc.on('error', ko);
    doc.end();
  });
}

function entete(doc, titre, lignesInfo) {
  const f = site.facturation;
  doc.font('Times-Roman').fontSize(24).fillColor('#26231e').text('L’INSTANT', M, M, { characterSpacing: 2 });
  doc.font('Helvetica').fontSize(7).fillColor(GRIS).text('P H O T O B O O T H', M + 2, M + 27);
  doc.font('Times-Italic').fontSize(10).text(t(site.signature), M + 2, M + 38);
  doc.font('Helvetica').fontSize(8.5).fillColor(GRIS)
    .text(t([f.titulaire, `${f.rue} ${f.numero}`, `${f.npa} ${f.ville}`, site.email, site.telephone].join('\n')), M + L - 200, M, { width: 200, align: 'right' });
  if (site.modeChantier) {
    doc.save().roundedRect(M, M + 62, L, 18, 3).fill('#fbf1c4').restore();
    doc.font('Helvetica').fontSize(8).fillColor('#6b5308').text('Document de démonstration : adresse, téléphone et IBAN à fournir avant toute utilisation réelle.', M + 8, M + 67);
  }
  doc.font('Times-Roman').fontSize(26).fillColor('#26231e').text(titre, M, M + 96);
  let y = M + 132;
  doc.font('Helvetica').fontSize(9.5);
  for (const [k, v] of lignesInfo) {
    doc.fillColor(GRIS).text(k, M, y, { width: 110 });
    doc.fillColor('#26231e').text(t(v), M + 110, y, { width: 200 });
    y += 14;
  }
  return y;
}

function blocsClientEvenement(doc, d, y) {
  const c = d.client;
  const e = d.evenement;
  const col = (x, titre, lignes) => {
    doc.font('Helvetica-Bold').fontSize(8).fillColor(OLIVE).text(titre.toUpperCase(), x, y, { characterSpacing: 1 });
    doc.font('Helvetica').fontSize(9.5).fillColor('#26231e').text(t(lignes.filter(Boolean).join('\n')), x, y + 14, { width: L / 2 - 16, lineGap: 2 });
    return doc.y;
  };
  const y1 = col(M, 'Client', [c.societe, [c.prenom, c.nom].filter(Boolean).join(' '), c.fonction, c.email, c.telephone]);
  const decor = d.selection?.decor ? 'Décor : ' + d.selection.decor : '';
  const y2 = col(M + L / 2 + 8, 'Événement', [e.type, dateLongue(e.date), e.debut && e.fin ? `De ${e.debut} à ${e.fin}` : '', e.lieu, e.invites ? `${e.invites} invités environ` : '', decor]);
  return Math.max(y1, y2) + 22;
}

function tableau(doc, lignes, total, y, aPartirDe) {
  doc.save().rect(M, y, L, 22).fill(OLIVE).restore();
  doc.font('Helvetica-Bold').fontSize(8.5).fillColor('#f6efe3').text('DÉSIGNATION', M + 10, y + 7, { characterSpacing: 1 }).text('MONTANT', M + L - 130, y + 7, { width: 120, align: 'right', characterSpacing: 1 });
  y += 22;
  lignes.forEach((l, i) => {
    const h = Math.max(24, doc.heightOfString(t(l.libelle + (l.detail ? '\n' + l.detail : '')), { width: L - 160 }) + 12);
    if (y + h > 760) { doc.addPage(); y = M; }
    if (i % 2) doc.save().rect(M, y, L, h).fill('#f6f1e9').restore();
    doc.font('Helvetica').fontSize(9.5).fillColor('#26231e').text(t(l.libelle), M + 10, y + 7, { width: L - 160 });
    if (l.detail) doc.fontSize(8).fillColor(GRIS).text(t(l.detail), M + 10, doc.y + 1, { width: L - 160 });
    const montant = l.type === 'inclus' ? 'Inclus' : (l.aPartirDe && l.montant != null ? 'dès ' : '') + chf(l.montant);
    doc.font('Helvetica').fontSize(9.5).fillColor(l.montant == null ? TERRA : '#26231e').text(t(montant), M + L - 130, y + 7, { width: 120, align: 'right' });
    y += h;
  });
  doc.moveTo(M, y).lineTo(M + L, y).strokeColor('#cdbfa9').lineWidth(.8).stroke();
  y += 10;
  doc.save().rect(M + L - 230, y, 230, 30).fill(LIN).restore();
  doc.font('Helvetica-Bold').fontSize(10).fillColor('#26231e').text(aPartirDe ? 'TOTAL, À PARTIR DE' : 'TOTAL', M + L - 220, y + 10)
    .text(t(chf(total)), M + L - 130, y + 10, { width: 120, align: 'right' });
  return y + 44;
}

function paragraphe(doc, texte, y, options = {}) {
  doc.font(options.gras ? 'Helvetica-Bold' : 'Helvetica').fontSize(options.taille || 8.8).fillColor(options.couleur || GRIS).text(t(texte), M, y, { width: L, lineGap: 2 });
  return doc.y + 8;
}

export async function devisPdf(d) {
  const doc = new PDFDocument({ size: 'A4', margin: M, info: { Title: `Devis ${d.devis.numero}`, Author: 'L’INSTANT' } });
  const v = d.devis;
  let y = entete(doc, 'DEVIS', [['Numéro', v.numero + (v.revision > 1 ? ` (version ${v.revision})` : '')], ['Date', dateCourte(v.date)], ['Valable jusqu’au', dateCourte(v.validite)]]);
  y = blocsClientEvenement(doc, d, y + 14);
  y = tableau(doc, v.lignes, v.total, y, v.aPartirDe);
  if (v.aConfirmer?.length) y = paragraphe(doc, 'À confirmer avec vous : ' + v.aConfirmer.join(', ') + '. Le montant final vous sera communiqué avant la réservation.', y, { couleur: TERRA });
  y = paragraphe(doc, `${site.mentionTva} ${site.gestion.conditionsDevis}`, y);
  y = paragraphe(doc, `Livraison, installation et reprise incluses jusqu’à ${site.kmInclus} km.`, y);
  if (y > 650) { doc.addPage(); y = M; }
  y += 10;
  doc.font('Helvetica-Bold').fontSize(9).fillColor('#26231e').text('Bon pour accord', M, y);
  doc.font('Helvetica').fontSize(8.5).fillColor(GRIS).text('Date et signature du client, ou acceptation par simple réponse à l’e-mail.', M, y + 14);
  doc.moveTo(M, y + 60).lineTo(M + 220, y + 60).strokeColor('#b9ab98').stroke();
  return versBuffer(doc);
}

export async function facturePdf(d) {
  const f = d.facture;
  const doc = new PDFDocument({ size: 'A4', margin: M, info: { Title: `Facture ${f.numero}`, Author: 'L’INSTANT' } });
  let y = entete(doc, 'FACTURE', [['Numéro', f.numero], ['Date', dateCourte(f.date)], ['Échéance', dateCourte(f.echeance)], ['Selon devis', f.devis]]);
  y = blocsClientEvenement(doc, d, y + 14);
  y = tableau(doc, f.lignes, f.total, y, false);
  y = paragraphe(doc, `${site.mentionTva} ${site.gestion.conditionsPaiement}`, y);
  if (f.payeeLe) {
    doc.save().roundedRect(M, y, 160, 26, 4).lineWidth(1.5).strokeColor(OLIVE).stroke().restore();
    doc.font('Helvetica-Bold').fontSize(10).fillColor(OLIVE).text(`PAYÉE LE ${dateCourte(f.payeeLe)}`, M + 10, y + 8);
  }
  const fac = site.facturation;
  const qr = new SwissQRBill({
    currency: 'CHF',
    amount: f.total,
    message: `Facture ${f.numero}`,
    creditor: { name: t(fac.titulaire).replace('’', "'"), address: fac.rue, buildingNumber: fac.numero, zip: Number(fac.npa), city: fac.ville, country: fac.pays, account: fac.iban },
  }, { language: 'FR' });
  qr.attachTo(doc);
  return versBuffer(doc);
}
