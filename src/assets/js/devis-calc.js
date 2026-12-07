// Moteur de calcul du simulateur de devis — sans dépendance, utilisé par le navigateur et par les tests.

/** Ne garde que ce qui est actif, dans un format compact. */
export function construireCatalogue(formules, options, site) {
  return {
    formules: formules.filter((f) => f.actif).map((f) => ({
      id: f.id, nom: f.nom, prix: f.prix, base: f.base || null, tarifHoraire: f.tarifHoraire || 0,
      heuresParDefaut: f.heuresParDefaut || 0, particulier: !!f.particulier, entreprise: !!f.entreprise,
      recommandee: !!f.recommandee,
    })),
    options: options.filter((o) => o.actif && o.dansSimulateur).map((o) => ({
      id: o.id, nom: o.nom, prix: o.prix ?? null, prixAvecPhotobooth: o.prixAvecPhotobooth ?? null,
      prixTexte: o.prixTexte || '', aPartirDe: !!o.aPartirDe, unite: o.unite || 'forfait',
      inclusDans: o.inclusDans || [], particulier: !!o.particulier, entreprise: !!o.entreprise,
    })),
    kmInclus: site.kmInclus,
    supplementKm: site.supplementKm,
  };
}

const arrondi5cts = (x) => Math.round(x * 20) / 20;

/**
 * @returns {{ total: number|null, aPartirDe: boolean, lignes: Array, aConfirmer: string[], formule: object|null }}
 */
export function calculerDevis(sel, cat) {
  const univers = sel.univers === 'entreprise' ? 'entreprise' : 'particulier';
  const formule = cat.formules.find((f) => f.id === sel.formuleId && f[univers]);
  const res = { total: null, aPartirDe: false, lignes: [], aConfirmer: [], formule: formule || null };
  if (!formule) return res;

  const heures = Math.max(0, Number(sel.heures) || formule.heuresParDefaut || 0);
  let total = 0;

  if (formule.base) {
    const base = cat.formules.find((f) => f.id === formule.base);
    const montant = (base ? base.prix : 0) + heures * formule.tarifHoraire;
    res.lignes.push({ id: formule.id, type: 'base', libelle: `Formule ${formule.nom}`,
      detail: `${base ? base.nom + ' ' + base.prix + ' CHF + ' : ''}${heures} h × ${formule.tarifHoraire} CHF`, montant });
    total += montant;
  } else {
    res.lignes.push({ id: formule.id, type: 'base', libelle: `Formule ${formule.nom}`, montant: formule.prix });
    total += formule.prix;
  }

  for (const id of sel.optionIds || []) {
    const o = cat.options.find((x) => x.id === id && x[univers]);
    if (!o) continue;
    if (o.inclusDans.includes(formule.id)) {
      res.lignes.push({ id, type: 'inclus', libelle: o.nom, montant: 0 });
      continue;
    }
    const unitaire = o.prixAvecPhotobooth ?? o.prix;
    if (unitaire == null) {
      res.lignes.push({ id, type: 'aConfirmer', libelle: o.nom, montant: null, detail: o.prixTexte || 'Sur devis' });
      res.aConfirmer.push(o.nom);
      continue;
    }
    const montant = o.unite === 'heure' ? unitaire * heures : unitaire;
    res.lignes.push({ id, type: 'option', libelle: o.nom, montant, aPartirDe: o.aPartirDe });
    if (o.aPartirDe) res.aPartirDe = true;
    total += montant;
  }

  const km = sel.km === '' || sel.km == null ? null : Number(sel.km);
  if (km == null || Number.isNaN(km)) {
    res.aConfirmer.push('Distance du lieu');
  } else if (km > cat.kmInclus && cat.supplementKm && cat.supplementKm.actif) {
    const montant = arrondi5cts((km - cat.kmInclus) * cat.supplementKm.prixParKm);
    res.lignes.push({ id: 'km', type: 'km', libelle: 'Déplacement au-delà de ' + cat.kmInclus + ' km',
      detail: `${Math.round(km - cat.kmInclus)} km × ${cat.supplementKm.prixParKm} CHF`, montant });
    total += montant;
  }

  res.total = arrondi5cts(total);
  return res;
}

/** 1234.5 → "1 234.50 CHF" ; 869 → "869 CHF" (usage suisse). */
export function formaterChf(n) {
  if (n == null) return '';
  const entier = Number.isInteger(n);
  const s = n.toFixed(entier ? 0 : 2).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return s + ' CHF';
}
