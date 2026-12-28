// La demande de note de l'App Store (js/avis.js) : au retour d'une victoire, rarement, et dans l'application seulement.
// Lancement : node test/avis.test.js
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { CLE_AVIS, REGLES_AVIS, demanderUnAvis, derniereDemande, estLeMoment, hoteDesAvis } from '../js/avis.js';

const lire = (f) => fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', f), 'utf8');
let failures = 0;
const check = (nom, ok) => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}`); if (!ok) failures++; };
const JOUR = 86400000, T = Date.UTC(2027, 0, 20);
const memoire = () => { const m = new Map(); return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) }; };
const telephone = () => { const t = { fois: 0 }; t.hote = hoteDesAvis({ Plugins: { InAppReview: { requestReview: async () => { t.fois++; } } } }); return t; };

console.log('--- Quand ---');
check('pas avant la troisième victoire', !estLeMoment(0, null, T) && !estLeMoment(REGLES_AVIS.victoires - 1, null, T) && estLeMoment(REGLES_AVIS.victoires, null, T) && !estLeMoment(undefined, null, T));
check('puis il faut quatre mois ET dix victoires de plus', !estLeMoment(30, { quand: T, victoires: 3 }, T + 119 * JOUR) && !estLeMoment(12, { quand: T, victoires: 3 }, T + 200 * JOUR) && estLeMoment(13, { quand: T, victoires: 3 }, T + 120 * JOUR));

console.log('--- La demande ---');
{
  check('hors de l’application, il n’y a pas d’hôte : rien ne se demande', hoteDesAvis(null) === null && hoteDesAvis({ Plugins: {} }) === null && await demanderUnAvis(null, 9, { stockage: memoire() }) === false);
  const t = telephone(), s = memoire();
  check('à la troisième victoire, une fois ; à la quatrième, plus rien', await demanderUnAvis(t.hote, 3, { maintenant: T, stockage: s }) && !(await demanderUnAvis(t.hote, 4, { maintenant: T + JOUR, stockage: s })) && t.fois === 1);
  check('… et elle se retient sur l’appareil, sous une clé que « Effacer mes données » efface', derniereDemande(s).victoires === 3 && CLE_AVIS.startsWith('aem.'));
  check('cinq mois et dix victoires plus tard, une seconde', await demanderUnAvis(t.hote, 14, { maintenant: T + 150 * JOUR, stockage: s }) && t.fois === 2);
  check('sans mémoire où l’écrire, on ne demande pas', !(await demanderUnAvis(t.hote, 3, { maintenant: T, stockage: null })) && !(await demanderUnAvis(t.hote, 3, { maintenant: T, stockage: { getItem: () => null, setItem() { throw new Error('plein'); } } })) && t.fois === 2);
  s.setItem(CLE_AVIS, '{{{');
  check('une mémoire abîmée ne casse rien', derniereDemande(s) === null);
  check('un système qui refuse ne casse rien', await demanderUnAvis(hoteDesAvis({ Plugins: { InAppReview: { requestReview: async () => { throw new Error('non'); } } } }), 3, { maintenant: T, stockage: memoire() }));
}

console.log('--- Le branchement ---');
{
  const main = lire('js/main.js');
  check('au retour à l’accueil, après une victoire classée seulement', /quitToMenu\(\) \{[^}]*victoireClassee[^}]*showStartScreen\(\);\s*if \(gagnee\) demanderLaNote\(\);/.test(main));
  check('l’extension est dans l’application, à sa version fixée', /'@capacitor-community\/in-app-review': '\d+\.\d+\.\d+'/.test(lire('outils/magasin.mjs')) && /in-app-review/.test(lire('magasin/ios/App/CapApp-SPM/Package.swift')));
  check('aucune question du jeu avant celle du système, aucune récompense', !/txt\(|couronnes|eclats/.test(lire('js/avis.js')));
  check('le jeu hors ligne garde le module, et le script des essais lance celui-ci', lire('sw.js').includes("'./js/avis.js'") && lire('package.json').includes('node test/avis.test.js'));
}
console.log(failures ? `\n${failures} essai(s) en échec` : '\nTout est bon.');
process.exit(failures ? 1 : 0);
