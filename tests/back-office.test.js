import { test, before } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

process.env.LINSTANT_STOCKAGE = 'fichiers';
process.env.LINSTANT_DOSSIER_DONNEES = mkdtempSync(join(tmpdir(), 'linstant-'));

let D, pdf, auth;
before(async () => {
  D = await import('../netlify/lib/dossiers.mjs');
  pdf = await import('../netlify/lib/pdf.mjs');
  auth = await import('../netlify/lib/auth.mjs');
});

const annee = new Date().getFullYear() + 1;
const demande = (surcharge = {}) => ({
  univers: 'particulier',
  evenement: { type: 'Mariage', date: `${annee}-06-26`, debut: '18:00', fin: '23:00', lieu: 'Domaine de test, Nyon', km: '30', invites: '120' },
  selection: { formuleId: 'signature', decor: 'Mur de roses', optionIds: [] },
  client: { prenom: 'Léa', nom: 'Test', email: 'lea@example.com', telephone: '079 000 00 00' },
  consentement: true,
  ...surcharge,
});

test('une demande valide crée un dossier numéroté avec devis', async () => {
  const { dossier } = await D.creerDemandeDevis(demande());
  assert.match(dossier.devis.numero, new RegExp(`^D-\\d{4}-0001$`));
  assert.equal(dossier.statut, 'nouvelle');
  assert.equal(dossier.devis.total, 869 + 10 * 1.5);
  assert.ok(dossier.devis.lignes.some((l) => l.libelle === 'Décor : Mur de roses'));
});

test('une demande incomplète est refusée avec la liste des champs', async () => {
  const { erreurs } = await D.creerDemandeDevis(demande({ consentement: false, client: { prenom: '', nom: '', email: 'pas-un-email', telephone: '' } }));
  assert.deepEqual(erreurs, ['nom et prénom', 'adresse e-mail', 'téléphone', 'consentement']);
});

test('la numérotation suit et une date passée est refusée', async () => {
  const { dossier } = await D.creerDemandeDevis(demande());
  assert.ok(dossier.devis.numero.endsWith('-0002'));
  const { erreurs } = await D.creerDemandeDevis(demande({ evenement: { ...demande().evenement, date: '2020-01-01' } }));
  assert.ok(erreurs.includes('date de l’événement'));
});

test('disponibilité : demande, réservé, bloqué', async () => {
  const date = `${annee}-07-10`;
  assert.equal(await D.disponibilite(date), 'libre');
  const { dossier } = await D.creerDemandeDevis(demande({ evenement: { ...demande().evenement, date } }));
  assert.equal(await D.disponibilite(date), 'demande');
  await D.modifierDossier(dossier.id, { statut: 'accepte' });
  assert.equal(await D.disponibilite(date), 'reserve');
  await D.ajouterBlocage(`${annee}-07-11`, 'Vacances');
  assert.equal(await D.disponibilite(`${annee}-07-11`), 'bloque');
});

test('facturation : bloquée tant qu’un montant est à confirmer, puis numérotée et payée', async () => {
  const { dossier } = await D.creerDemandeDevis(demande({ evenement: { ...demande().evenement, km: '' } }));
  const refus = await D.facturer(dossier.id);
  assert.match(refus.erreur, /Déplacement/);
  const lignes = dossier.devis.lignes.map((l) => (l.libelle === 'Déplacement' ? { ...l, montant: 0 } : l));
  const modifie = await D.modifierDossier(dossier.id, { lignes });
  assert.equal(modifie.devis.total, 869);
  const { dossier: facture } = await D.facturer(dossier.id);
  assert.match(facture.facture.numero, /^F-\d{4}-0001$/);
  assert.equal(facture.statut, 'facture');
  const { dossier: paye } = await D.marquerPayee(dossier.id, '');
  assert.equal(paye.statut, 'payee');
  assert.ok(paye.historique.length >= 4);
});

test('les PDF de devis et de facture (avec QR-facture) sont générés', async () => {
  const liste = await D.listerDossiers();
  const avecFacture = await D.lireDossier(liste.find((d) => d.facture).id);
  const devis = await pdf.devisPdf(avecFacture);
  const facture = await pdf.facturePdf(avecFacture);
  assert.equal(devis.subarray(0, 4).toString(), '%PDF');
  assert.equal(facture.subarray(0, 4).toString(), '%PDF');
  assert.ok(facture.length > devis.length, 'la facture contient la section QR');
});

test('message de contact enregistré', async () => {
  const { dossier } = await D.creerMessageContact({ nom: 'Max Test', email: 'max@example.com', message: 'Bonjour', consentement: 'oui', rappel: 'oui' });
  assert.equal(dossier.type, 'contact');
  assert.equal(dossier.rappel, true);
});

test('authentification : mot de passe local « demo » et jeton signé', () => {
  assert.equal(auth.verifierMotDePasse('demo'), true);
  assert.equal(auth.verifierMotDePasse('faux'), false);
  const cookie = auth.cookieSession().split(';')[0];
  assert.equal(auth.estConnecte(new Request('http://x/api/admin', { headers: { cookie } })), true);
  assert.equal(auth.estConnecte(new Request('http://x/api/admin', { headers: { cookie: cookie.slice(0, -3) + 'abc' } })), false);
});
