// Rendu image par image de video/scene.html.
// Aperçu : node video/rendu.cjs apercu 1.5,4.6,9 [dossier]
// Film :   node video/rendu.cjs film [workers] [fps]   → video/sortie/images/*.jpg
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const URL_SCENE = process.env.SCENE_URL || 'http://localhost:8100/video/scene.html';
const [mode = 'apercu', arg = '0', arg2] = process.argv.slice(2);

async function page(br) {
  const p = await br.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.error('pageerror', e.message));
  await p.goto(URL_SCENE);
  await p.evaluate(() => window.pret);
  return p;
}

(async () => {
  const br = await chromium.launch();
  if (mode === 'apercu') {
    const dossier = arg2 || path.join(__dirname, 'sortie', 'apercu');
    fs.mkdirSync(dossier, { recursive: true });
    const p = await page(br);
    for (const t of arg.split(',').map(Number)) {
      await p.evaluate((t) => window.rendre(t), t);
      await p.screenshot({ path: path.join(dossier, `t${String(t).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 80 });
    }
  } else {
    const workers = Number(arg) || 4, fps = Number(arg2) || 30;
    const dossier = path.join(__dirname, 'sortie', 'images');
    fs.mkdirSync(dossier, { recursive: true });
    const p0 = await page(br);
    const duree = await p0.evaluate(() => window.DUREE);
    await p0.close();
    const total = Math.round(duree * fps);
    let fait = 0; const debut = Date.now();
    await Promise.all(Array.from({ length: workers }, async (_, w) => {
      const p = await page(br);
      for (let f = w; f < total; f += workers) {
        const fichier = path.join(dossier, `f${String(f).padStart(5, '0')}.jpg`);
        if (fs.existsSync(fichier)) { fait++; continue; }
        await p.evaluate((t) => window.rendre(t), f / fps);
        await p.screenshot({ path: fichier, type: 'jpeg', quality: 93 });
        if (++fait % 150 === 0) console.log(`${fait}/${total} images, ${Math.round((Date.now() - debut) / 1000)} s`);
      }
    }));
    console.log(`${total} images en ${Math.round((Date.now() - debut) / 1000)} s`);
  }
  await br.close();
})().catch((e) => { console.error(e); process.exit(1); });
