import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { calculerDevis, construireCatalogue } from '../src/assets/js/devis-calc.js';

const lire = (f) => JSON.parse(readFileSync(new URL(`../src/_data/${f}`, import.meta.url), 'utf8'));
const site = lire('site.json');
const catalogue = construireCatalogue(lire('formules.json').liste, lire('options.json').liste, site);
const prix = (id) => catalogue.formules.find((f) => f.id === id);

test('Signature seule, dans la zone incluse : prix catalogue', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'signature', km: 12, optionIds: [] }, catalogue);
  assert.equal(r.total, prix('signature').prix);
  assert.equal(r.aPartirDe, false);
  assert.deepEqual(r.aConfirmer, []);
});

test('Prestige = prix Signature + heures × tarif horaire', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'prestige', heures: 4, km: 0, optionIds: [] }, catalogue);
  assert.equal(r.total, prix('signature').prix + 4 * 70);
});

test('supplément kilométrique au-delà de 20 km', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'essentiel', km: 30, optionIds: [] }, catalogue);
  assert.equal(r.total, prix('essentiel').prix + 10 * site.supplementKm.prixParKm);
  assert.ok(r.lignes.some((l) => l.type === 'km'));
});

test('distance inconnue : signalée à confirmer, pas de supplément', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'essentiel', km: null, optionIds: [] }, catalogue);
  assert.equal(r.total, prix('essentiel').prix);
  assert.ok(r.aConfirmer.length === 1);
});

test('option incluse dans la formule : 0 CHF', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'signature', km: 5, optionIds: ['accessoires'] }, catalogue);
  assert.equal(r.total, prix('signature').prix);
  assert.equal(r.lignes.find((l) => l.id === 'accessoires').type, 'inclus');
});

test('option « à partir de » : total qualifié « à partir de »', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'essentiel', km: 5, optionIds: ['accessoires'] }, catalogue);
  assert.equal(r.total, prix('essentiel').prix + 30);
  assert.equal(r.aPartirDe, true);
});

test('une option désactivée ne compte jamais, même si elle est envoyée', () => {
  const r = calculerDevis({ univers: 'particulier', formuleId: 'essentiel', km: 5, optionIds: ['mur-floral', 'videophone'] }, catalogue);
  assert.equal(r.total, prix('essentiel').prix);
  assert.equal(r.lignes.length, 1);
});

test('option activée avec tarif « avec photobooth »', () => {
  const opts = lire('options.json').liste.map((o) => (o.id === 'videophone' ? { ...o, actif: true } : o));
  const cat = construireCatalogue(lire('formules.json').liste, opts, site);
  const r = calculerDevis({ univers: 'particulier', formuleId: 'essentiel', km: 5, optionIds: ['videophone'] }, cat);
  assert.equal(r.total, prix('essentiel').prix + 250);
});

test('Entreprise : Essentiel non proposé', () => {
  const r = calculerDevis({ univers: 'entreprise', formuleId: 'essentiel', km: 5, optionIds: [] }, catalogue);
  assert.equal(r.total, null);
});

test('Entreprise : option sur devis listée à confirmer', () => {
  const r = calculerDevis({ univers: 'entreprise', formuleId: 'signature', km: 5, optionIds: ['fond-sur-mesure', 'cadre-photo'] }, catalogue);
  assert.equal(r.total, prix('signature').prix);
  assert.deepEqual(r.aConfirmer, ['Fond sur mesure']);
  assert.equal(r.lignes.find((l) => l.id === 'cadre-photo').type, 'inclus');
});

test('option d’un autre univers ignorée', () => {
  const r = calculerDevis({ univers: 'entreprise', formuleId: 'signature', km: 5, optionIds: ['accessoires'] }, catalogue);
  assert.equal(r.lignes.length, 1);
});
