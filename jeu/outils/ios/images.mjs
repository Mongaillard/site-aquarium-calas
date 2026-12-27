#!/usr/bin/env node
// ---------------------------------------------------------------------------
// L'icône et l'écran de lancement de l'application iOS, tirés de la grande
// icône (magasin/fiche/icone-1024.png, rendue dans l'atelier Blender : voir
// atelier-blender/scripts/icone.py et icone_fond.py) :
//
//     node outils/ios/images.mjs        (CHROMIUM=/chemin/vers/chrome pour un autre navigateur)
//
//   - l'icône de l'App Store : 1024 × 1024, carrée et pleine — iOS arrondit
//     lui-même les coins, et Apple refuse toute transparence ;
//   - l'écran de lancement : 2732 × 2732, l'icône aux coins arrondis au
//     centre, sur le papier du jeu (#fff4dc). Le storyboard de Capacitor le
//     pose en « aspect fill » : un téléphone n'en montre que la bande
//     centrale, d'où une icône qui n'occupe que le cinquième du carré.
//
// Les images sont rangées dans le projet Xcode (magasin/ios) et versionnées :
// il n'y a à relancer ce script que si l'icône change.
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const ACTIFS = path.join(RACINE, 'magasin', 'ios', 'App', 'App', 'Assets.xcassets');
export const PAPIER = '#fff4dc';
export const ICONE = path.join(RACINE, 'magasin', 'fiche', 'icone-1024.png');

async function rendre(page, corps, cote, chemin) {
  await page.setViewportSize({ width: cote, height: cote });
  await page.setContent(`<!DOCTYPE html><html><body style="margin:0;background:${PAPIER}">${corps}</body></html>`);
  await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode())));
  // Capture PNG sans canal alpha (fond opaque) : ce qu'Apple exige pour l'icône.
  await page.screenshot({ path: chemin, omitBackground: false });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const image = `data:image/png;base64,${fs.readFileSync(ICONE).toString('base64')}`;
  const { chromium } = createRequire(import.meta.url)('playwright');   // seulement pour fabriquer les images : les tests lisent ce module sans navigateur
  const navigateur = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const page = await navigateur.newPage();
  await rendre(page, `<img src="${image}" width="1024" height="1024" style="display:block">`, 1024, path.join(ACTIFS, 'AppIcon.appiconset', 'AppIcon-512@2x.png'));
  const cote = 2732, large = 600;
  const lancement = `<div style="width:${cote}px;height:${cote}px;display:flex;align-items:center;justify-content:center">`
    + `<img src="${image}" width="${large}" height="${large}" style="display:block;border-radius:${Math.round(large * 0.225)}px"></div>`;
  for (const nom of ['splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png']) await rendre(page, lancement, cote, path.join(ACTIFS, 'Splash.imageset', nom));
  await navigateur.close();
  console.log(`Icône et écran de lancement écrits dans ${path.relative(RACINE, ACTIFS)}`);
}
