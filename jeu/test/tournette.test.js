// Les troupes qu'on fait tourner du doigt : ce qui est livré (assets/tours) et ce que le code annonce (js/tournette.js).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TOURS, tourDe } from '../js/tournette.js';
import { CIVILISATIONS } from '../js/config.js';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), lire = (f) => fs.readFileSync(path.join(JEU, f), 'utf8');
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const dossier = path.join(JEU, 'assets/tours'), livres = fs.existsSync(dossier) ? fs.readdirSync(dossier) : [];
check('chaque troupe annoncée a ses photos, et rien ne traîne', livres.sort().join() === [...TOURS].map((n) => `${n}.json`).sort().join(), livres.join(', '));
const portraits = new Set(Object.values(CIVILISATIONS).flatMap((c) => Object.values(c.portraits)).map(tourDe).filter(Boolean));
check('chacune est bien une troupe du jeu, reconnue à son portrait', [...TOURS].every((n) => portraits.has(n)), [...TOURS].filter((n) => !portraits.has(n)).join(', '));
check('une troupe sans photos, ou sans portrait, garde sa fiche d’avant', tourDe('assets/portrait-inconnu.webp') === null && tourDe(null) === null);
for (const nom of livres) {
  const { largeur, hauteur, images } = JSON.parse(fs.readFileSync(path.join(dossier, nom), 'utf8')), octets = images.map((i) => Buffer.from(i, 'base64')), poids = fs.statSync(path.join(dossier, nom)).size;
  check(`${nom} : un tour complet, sans à-coup`, images.length >= 24 && images.length % 4 === 0, `${images.length} vues`);
  check('… chaque vue est un webp entier, à la bonne taille', octets.every((o) => {
    if (o.toString('latin1', 0, 4) !== 'RIFF' || o.toString('latin1', 8, 12) !== 'WEBP' || o.readUInt32LE(4) + 8 !== o.length || o.toString('latin1', 12, 16) !== 'VP8X') return false;
    return o.readUIntLE(24, 3) + 1 === largeur && o.readUIntLE(27, 3) + 1 === hauteur && (o[20] & 0x10) !== 0;   // (le détourage y est)
  }), `${largeur} × ${hauteur}`);
  check('… et le tout reste léger pour un téléphone', poids < 4e6, `${(poids / 1e6).toFixed(1)} Mo`);
}
const sw = lire('sw.js');
check('le jeu garde chaque tour une fois ouvert, et une mise à jour ne le jette pas', /const TOURS = 'aem-tours-\d+'/.test(sw) && /k !== TOURS/.test(sw) && sw.includes("'/assets/tours/') ? TOURS") && sw.includes("'./js/tournette.js'"));
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Les troupes tournent');
process.exit(echecs ? 1 : 0);
