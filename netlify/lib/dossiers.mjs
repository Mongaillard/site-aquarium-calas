// Logique métier : demandes, devis, factures, calendrier.
import { randomUUID } from 'node:crypto';
import { stockage } from './stockage.mjs';
import { catalogue, site, formules } from './donnees.mjs';
import { calculerDevis } from '../../src/assets/js/devis-calc.js';
import { propre, emailValide, dateValide } from './http.mjs';
import { aujourdhui, ajouterJours } from './dates.mjs';

export const STATUTS = {
  nouvelle: 'Nouvelle demande',
  devis_envoye: 'Devis envoyé',
  accepte: 'Accepté (date réservée)',
  refuse: 'Refusé',
  facture: 'Facturé',
  payee: 'Payé',
  annule: 'Annulé',
  traitee: 'Traité',
};
/** Statuts qui occupent la date dans le calendrier */
export const RESERVANT = ['accepte', 'facture', 'payee'];
export const EN_ATTENTE = ['nouvelle', 'devis_envoye'];

const arrondi = (x) => Math.round(x * 20) / 20;
const maintenant = () => new Date().toISOString();
const cleDossier = (id) => `dossiers/${id}`;

async function prochainNumero(prefixe) {
  const s = await stockage();
  const annee = aujourdhui().slice(0, 4);
  const compteurs = (await s.lire('compteurs')) || {};
  const cle = prefixe + annee;
  compteurs[cle] = (compteurs[cle] || 0) + 1;
  await s.ecrire('compteurs', compteurs);
  return `${prefixe}-${annee}-${String(compteurs[cle]).padStart(4, '0')}`;
}

export async function enregistrer(d) {
  d.majLe = maintenant();
  await (await stockage()).ecrire(cleDossier(d.id), d);
  return d;
}
export async function lireDossier(id) {
  if (!/^[\w-]{8,64}$/.test(id)) return null;
  return (await stockage()).lire(cleDossier(id));
}
export async function supprimerDossier(id) {
  await (await stockage()).supprimer(cleDossier(id));
}
export async function listerDossiers() {
  const s = await stockage();
  const cles = await s.lister('dossiers/');
  const tous = await Promise.all(cles.map((c) => s.lire(c)));
  return tous.filter(Boolean).sort((a, b) => (b.creeLe || '').localeCompare(a.creeLe || ''));
}

const journal = (d, quoi) => { (d.historique ||= []).push({ le: maintenant(), quoi }); };

/** Recalcule total et éléments à confirmer à partir des lignes (après édition manuelle). */
export function totaliser(lignes) {
  const total = arrondi(lignes.reduce((s, l) => s + (typeof l.montant === 'number' ? l.montant : 0), 0));
  const aConfirmer = lignes.filter((l) => l.montant == null && l.type !== 'inclus').map((l) => l.libelle);
  return { total, aConfirmer, aPartirDe: lignes.some((l) => l.aPartirDe) };
}

function lignesDepuisCalcul(calcul, selection) {
  const lignes = calcul.lignes.map((l) => ({ type: l.type, libelle: l.libelle, detail: l.detail || '', montant: l.montant ?? null, aPartirDe: !!l.aPartirDe }));
  const decor = selection.decor ? { type: 'inclus', libelle: 'Décor : ' + selection.decor, detail: '', montant: 0, aPartirDe: false } : null;
  if (decor) lignes.splice(1, 0, decor);
  if (calcul.aConfirmer.includes('Distance du lieu')) lignes.push({ type: 'aConfirmer', libelle: 'Déplacement', detail: `Inclus jusqu’à ${site.kmInclus} km, supplément éventuel au-delà`, montant: null, aPartirDe: false });
  return lignes;
}

// ——— Création depuis le site ———

export function validerDemande(c) {
  const erreurs = [];
  const univers = c.univers === 'entreprise' ? 'entreprise' : 'particulier';
  const client = {
    prenom: propre(c.client?.prenom, 80), nom: propre(c.client?.nom, 80), email: propre(c.client?.email, 160).toLowerCase(),
    telephone: propre(c.client?.telephone, 40), societe: propre(c.client?.societe, 120), fonction: propre(c.client?.fonction, 120),
  };
  const evenement = {
    type: propre(c.evenement?.type, 80), date: propre(c.evenement?.date, 10), debut: propre(c.evenement?.debut, 5), fin: propre(c.evenement?.fin, 5),
    lieu: propre(c.evenement?.lieu, 200), km: c.evenement?.km === '' || c.evenement?.km == null ? null : Math.max(0, Math.min(1000, Number(c.evenement.km) || 0)),
    invites: c.evenement?.invites ? Math.max(0, Math.min(10000, parseInt(c.evenement.invites, 10) || 0)) : null,
  };
  const selection = {
    formuleId: propre(c.selection?.formuleId, 40), heures: c.selection?.heures ? Math.max(0, Math.min(24, Number(c.selection.heures) || 0)) : null,
    decor: propre(c.selection?.decor, 80), optionIds: Array.isArray(c.selection?.optionIds) ? c.selection.optionIds.map((x) => propre(x, 40)).slice(0, 30) : [],
  };
  if (!client.prenom || !client.nom) erreurs.push('nom et prénom');
  if (!emailValide(client.email)) erreurs.push('adresse e-mail');
  if (!client.telephone) erreurs.push('téléphone');
  if (univers === 'entreprise' && !client.societe) erreurs.push('entreprise');
  if (!evenement.type) erreurs.push('type d’événement');
  if (!dateValide(evenement.date) || evenement.date < aujourdhui()) erreurs.push('date de l’événement');
  if (!evenement.lieu) erreurs.push('lieu');
  if (!c.consentement) erreurs.push('consentement');
  const calcul = calculerDevis({ univers, formuleId: selection.formuleId, heures: selection.heures, km: evenement.km, optionIds: selection.optionIds }, catalogue);
  if (!calcul.formule) erreurs.push('formule');
  return {
    erreurs, calcul,
    dossier: {
      univers, client, evenement, selection,
      projet: { branding: propre(c.projet?.branding, 120), collecte: propre(c.projet?.collecte, 80), objectifs: propre(c.projet?.objectifs, 2000) },
      message: propre(c.message, 3000), newsletter: !!c.newsletter,
    },
  };
}

export async function creerDemandeDevis(corps) {
  const { erreurs, calcul, dossier } = validerDemande(corps);
  if (erreurs.length) return { erreurs };
  const lignes = lignesDepuisCalcul(calcul, dossier.selection);
  const d = {
    id: randomUUID(), type: 'devis', statut: 'nouvelle', creeLe: maintenant(), ...dossier,
    devis: {
      numero: await prochainNumero('D'), revision: 1, date: aujourdhui(), validite: ajouterJours(aujourdhui(), site.gestion.validiteDevisJours),
      lignes, ...totaliser(lignes), envoyeLe: null,
    },
    facture: null, notes: '', historique: [],
  };
  journal(d, 'Demande reçue depuis le simulateur (univers ' + d.univers + ')');
  await enregistrer(d);
  return { dossier: d };
}

export async function creerMessageContact(c) {
  const client = { prenom: '', nom: propre(c.nom, 160), email: propre(c.email, 160).toLowerCase(), telephone: propre(c.telephone, 40), societe: propre(c.societe, 120), fonction: propre(c.fonction, 120) };
  const erreurs = [];
  if (!client.nom) erreurs.push('nom');
  if (!emailValide(client.email)) erreurs.push('adresse e-mail');
  if (!propre(c.message)) erreurs.push('message');
  if (c.consentement !== 'oui' && c.consentement !== true) erreurs.push('consentement');
  if (erreurs.length) return { erreurs };
  const date = propre(c.date, 10);
  const d = {
    id: randomUUID(), type: 'contact', statut: 'nouvelle', creeLe: maintenant(), univers: c.univers === 'entreprise' ? 'entreprise' : 'particulier',
    client, evenement: { type: propre(c.type_evenement, 80), date: dateValide(date) ? date : '', lieu: propre(c.lieu, 200), debut: '', fin: '', km: null, invites: null },
    message: propre(c.message, 3000), rappel: c.rappel === 'oui', devis: null, facture: null, notes: '', historique: [],
  };
  journal(d, 'Message reçu depuis le formulaire de contact' + (d.rappel ? ' (demande de rappel)' : ''));
  await enregistrer(d);
  return { dossier: d };
}

/** Création manuelle depuis l’administration (réservation prise par téléphone, salon…) */
export async function creerDossierManuel(c) {
  const { calcul, dossier } = validerDemande({ ...c, consentement: true });
  const lignes = calcul.formule ? lignesDepuisCalcul(calcul, dossier.selection) : [];
  const d = {
    id: randomUUID(), type: 'devis', statut: 'nouvelle', creeLe: maintenant(), ...dossier,
    devis: { numero: await prochainNumero('D'), revision: 1, date: aujourdhui(), validite: ajouterJours(aujourdhui(), site.gestion.validiteDevisJours), lignes, ...totaliser(lignes), envoyeLe: null },
    facture: null, notes: propre(c.notes, 3000), historique: [],
  };
  journal(d, 'Dossier créé manuellement dans l’administration');
  return enregistrer(d);
}

// ——— Modifications depuis l’administration ———

export async function modifierDossier(id, patch) {
  const d = await lireDossier(id);
  if (!d) return null;
  if (patch.statut && STATUTS[patch.statut] && patch.statut !== d.statut) {
    journal(d, `Statut : ${STATUTS[d.statut]} → ${STATUTS[patch.statut]}`);
    d.statut = patch.statut;
  }
  if (typeof patch.notes === 'string') d.notes = propre(patch.notes, 5000);
  if (patch.client) for (const k of ['prenom', 'nom', 'email', 'telephone', 'societe', 'fonction']) if (k in patch.client) d.client[k] = propre(patch.client[k], 160);
  if (patch.evenement) {
    for (const k of ['type', 'debut', 'fin', 'lieu']) if (k in patch.evenement) d.evenement[k] = propre(patch.evenement[k], 200);
    if ('date' in patch.evenement && (patch.evenement.date === '' || dateValide(patch.evenement.date))) d.evenement.date = patch.evenement.date;
    if ('invites' in patch.evenement) d.evenement.invites = parseInt(patch.evenement.invites, 10) || null;
  }
  if (Array.isArray(patch.lignes) && d.devis) {
    if (d.facture) return { erreur: 'La facture est émise : les lignes ne sont plus modifiables.' };
    d.devis.lignes = patch.lignes.slice(0, 50).map((l) => ({
      type: l.type === 'inclus' ? 'inclus' : 'option', libelle: propre(l.libelle, 160), detail: propre(l.detail, 200),
      montant: l.montant === '' || l.montant == null ? (l.type === 'inclus' ? 0 : null) : arrondi(Number(l.montant) || 0), aPartirDe: false,
    })).filter((l) => l.libelle);
    Object.assign(d.devis, totaliser(d.devis.lignes));
    d.devis.revision = (d.devis.revision || 1) + (d.devis.envoyeLe ? 1 : 0);
    d.devis.date = aujourdhui();
    d.devis.validite = ajouterJours(aujourdhui(), site.gestion.validiteDevisJours);
    journal(d, `Devis modifié (total ${d.devis.total} CHF)`);
  }
  return enregistrer(d);
}

export async function noterEnvoiDevis(d, resultat) {
  d.devis.envoyeLe = resultat.envoye ? maintenant() : d.devis.envoyeLe;
  if (resultat.envoye && d.statut === 'nouvelle') d.statut = 'devis_envoye';
  journal(d, resultat.envoye ? `Devis ${d.devis.numero} envoyé à ${d.client.email}` : `Devis non envoyé : ${resultat.raison}`);
  return enregistrer(d);
}

export async function facturer(id) {
  const d = await lireDossier(id);
  if (!d || !d.devis) return { erreur: 'Dossier introuvable ou sans devis.' };
  if (d.facture) return { erreur: 'Une facture existe déjà pour ce dossier.' };
  const manquants = d.devis.lignes.filter((l) => l.montant == null);
  if (manquants.length) return { erreur: 'Complétez d’abord les montants à confirmer : ' + manquants.map((l) => l.libelle).join(', ') + '.' };
  const date = aujourdhui();
  d.facture = {
    numero: await prochainNumero('F'), date, echeance: ajouterJours(date, site.gestion.delaiPaiementJours),
    devis: d.devis.numero, lignes: d.devis.lignes.map((l) => ({ ...l })), total: d.devis.total, envoyeeLe: null, payeeLe: null,
  };
  journal(d, `Devis ${d.devis.numero} transformé en facture ${d.facture.numero}`);
  d.statut = 'facture';
  return { dossier: await enregistrer(d) };
}

export async function noterEnvoiFacture(d, resultat) {
  if (resultat.envoye) d.facture.envoyeeLe = maintenant();
  journal(d, resultat.envoye ? `Facture ${d.facture.numero} envoyée à ${d.client.email}` : `Facture non envoyée : ${resultat.raison}`);
  return enregistrer(d);
}

export async function marquerPayee(id, date) {
  const d = await lireDossier(id);
  if (!d || !d.facture) return { erreur: 'Aucune facture sur ce dossier.' };
  d.facture.payeeLe = dateValide(date) ? date : aujourdhui();
  d.statut = 'payee';
  journal(d, `Paiement reçu le ${d.facture.payeeLe}`);
  return { dossier: await enregistrer(d) };
}

// ——— Calendrier et disponibilités ———

export async function lireBlocages() {
  return ((await (await stockage()).lire('blocages')) || { liste: [] }).liste;
}
export async function ajouterBlocage(date, motif) {
  if (!dateValide(date)) return null;
  const s = await stockage();
  const liste = (await lireBlocages()).filter((b) => b.date !== date);
  liste.push({ date, motif: propre(motif, 120) || 'Indisponible' });
  liste.sort((a, b) => a.date.localeCompare(b.date));
  await s.ecrire('blocages', { liste });
  return liste;
}
export async function retirerBlocage(date) {
  const s = await stockage();
  const liste = (await lireBlocages()).filter((b) => b.date !== date);
  await s.ecrire('blocages', { liste });
  return liste;
}

export async function disponibilite(date) {
  if (!dateValide(date)) return null;
  if ((await lireBlocages()).some((b) => b.date === date)) return 'bloque';
  const ceJour = (await listerDossiers()).filter((d) => d.type === 'devis' && d.evenement?.date === date);
  if (ceJour.filter((d) => RESERVANT.includes(d.statut)).length >= site.gestion.capaciteParJour) return 'reserve';
  if (ceJour.some((d) => EN_ATTENTE.includes(d.statut) || RESERVANT.includes(d.statut))) return 'demande';
  return 'libre';
}

/** Résumé pour les listes et le calendrier (sans l’historique complet) */
export function resume(d) {
  const nomFormule = d.selection?.formuleId ? (formules.liste.find((f) => f.id === d.selection.formuleId)?.nom || d.selection.formuleId) : '';
  return {
    id: d.id, type: d.type, statut: d.statut, univers: d.univers, creeLe: d.creeLe,
    client: [d.client.prenom, d.client.nom].filter(Boolean).join(' '), societe: d.client.societe, email: d.client.email, telephone: d.client.telephone,
    date: d.evenement?.date || '', debut: d.evenement?.debut || '', fin: d.evenement?.fin || '', lieu: d.evenement?.lieu || '', typeEvenement: d.evenement?.type || '',
    formule: nomFormule, total: d.devis?.total ?? null, aConfirmer: d.devis?.aConfirmer?.length || 0,
    devis: d.devis?.numero || '', devisEnvoye: !!d.devis?.envoyeLe, facture: d.facture?.numero || '', echeance: d.facture?.echeance || '', payee: !!d.facture?.payeeLe,
  };
}
