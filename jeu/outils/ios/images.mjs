#!/usr/bin/env node
// ---------------------------------------------------------------------------
// L'icône et l'écran de lancement de l'application iOS, tirés du même dessin
// que l'icône de la page (le château, en SVG dans index.html) :
//
//     node outils/ios/images.mjs        (CHROMIUM=/chemin/vers/chrome pour un autre navigateur)
//
//   - l'icône de l'App Store : 1024 × 1024, carrée et pleine — iOS arrondit
//     lui-même les coins, et Apple refuse toute transparence ;
//   - l'écran de lancement : 2732 × 2732, le château aux coins arrondis au
//     centre, sur le papier du jeu (#fff4dc). Le storyboard de Capacitor le
//     pose en « aspect fill » : un téléphone n'en montre que la bande
//     centrale, d'où un château qui n'occupe que le cinquième du carré.
//
// Les images sont rangées dans le projet Xcode (magasin/ios) et versionnées :
// il n'y a à relancer ce script que si le dessin change.
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const ACTIFS = path.join(RACINE, 'magasin', 'ios', 'App', 'App', 'Assets.xcassets');
export const PAPIER = '#fff4dc';

/** Le SVG de l'icône de la page, tel qu'index.html le donne (data URI). */
export function svgDeLIcone(html = fs.readFileSync(path.join(RACINE, 'index.html'), 'utf8')) {
  const m = html.match(/<link rel="icon" href="data:image\/svg\+xml,([^"]+)">/);
  if (!m) throw new Error('index.html : icône SVG introuvable');
  return decodeURIComponent(m[1]);
}

/** Le même dessin sans ses coins arrondis : carré plein, pour l'icône d'application. */
export function svgPlein(svg) {
  const plein = svg.replace(/<clipPath id='c'>.*?<\/clipPath>/, '').replace(" clip-path='url(#c)'", '');
  if (plein.includes('clip-path')) throw new Error('icône : le détourage arrondi n’a pas pu être retiré');
  return plein;
}

async function rendre(page, corps, cote, chemin) {
  await page.setViewportSize({ width: cote, height: cote });
  await page.setContent(`<!DOCTYPE html><html><body style="margin:0;background:${PAPIER}">${corps}</body></html>`);
  // Capture PNG sans canal alpha (fond opaque) : ce qu'Apple exige pour l'icône.
  await page.screenshot({ path: chemin, omitBackground: false });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const svg = svgDeLIcone();
  const { chromium } = await import('playwright');   // seulement pour fabriquer les images : les tests lisent ce module sans navigateur
  const navigateur = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const page = await navigateur.newPage();
  const icone = path.join(ACTIFS, 'AppIcon.appiconset', 'AppIcon-512@2x.png');
  await rendre(page, svgPlein(svg).replace('<svg ', '<svg width="1024" height="1024" style="display:block" '), 1024, icone);
  const cote = 2732, chateau = 600;
  const lancement = `<div style="width:${cote}px;height:${cote}px;display:flex;align-items:center;justify-content:center">`
    + svg.replace('<svg ', `<svg width="${chateau}" height="${chateau}" style="display:block" `) + '</div>';
  for (const nom of ['splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png']) {
    await rendre(page, lancement, cote, path.join(ACTIFS, 'Splash.imageset', nom));
  }
  await navigateur.close();
  console.log(`Icône et écran de lancement écrits dans ${path.relative(RACINE, ACTIFS)}`);
}
