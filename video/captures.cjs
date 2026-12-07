// Captures d’écran du site de démonstration pour la vidéo (serveur statique sur _demo/ requis).
// Usage : node video/captures.cjs [url de base]
const { chromium, devices } = require('playwright');
const path = require('path');
const B = process.argv[2] || 'http://localhost:8099/';
const O = path.join(__dirname, 'captures') + '/';
(async () => {
  const br = await chromium.launch();
  const ctx = await br.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 });
  const p = await ctx.newPage();
  const cacher = () => p.addStyleTag({ content: '.demo-bandeau,.alerte{display:none!important}' });
  const aller = async (u) => { await p.goto(B + u); await cacher(); await p.waitForTimeout(600); };

  await aller('index.html'); await p.screenshot({ path: O + 'accueil.png' });
  await aller('particuliers/index.html'); await p.screenshot({ path: O + 'particuliers.png' });
  await p.screenshot({ path: O + 'particuliers-long.png', fullPage: true });
  await aller('entreprises/index.html'); await p.screenshot({ path: O + 'entreprises.png' });
  await aller('particuliers/decors/index.html'); await p.screenshot({ path: O + 'decors-long.png', fullPage: true });

  await aller('particuliers/devis/index.html');
  await p.evaluate(() => {
    const f = document.querySelector('input[name=formule][value=signature]'); f.checked = true;
    for (const id of ['accessoires', 'livre-or-photo', 'partage-digital']) { const c = document.querySelector(`input[name=options][data-id="${id}"]`); if (c) c.checked = true; }
    f.dispatchEvent(new Event('change', { bubbles: true }));
  });
  await p.waitForTimeout(300);
  await p.evaluate(() => document.querySelector('.etapes-nav').scrollIntoView({ block: 'start' }));
  await p.waitForTimeout(300);
  await p.screenshot({ path: O + 'devis.png' });

  await aller('admin/index.html');
  await p.fill('#mdp', 'demo'); await p.click('#form-connexion button'); await p.waitForTimeout(900); await cacher();
  await p.screenshot({ path: O + 'admin-tableau.png' });
  await p.click('a[data-vue=calendrier]'); await p.waitForTimeout(600);
  await p.screenshot({ path: O + 'admin-calendrier.png' });
  await p.click('a[data-vue=demandes]'); await p.waitForTimeout(500);
  await p.screenshot({ path: O + 'admin-demandes.png' });
  await p.click('tr[data-id]:has-text("Rochat")'); await p.waitForTimeout(600);
  await p.screenshot({ path: O + 'admin-dossier.png' });

  const m = await br.newContext({ ...devices['iPhone 13'] }); const mp = await m.newPage();
  for (const [u, n] of [['index.html', 'mobile-accueil'], ['particuliers/index.html', 'mobile-particuliers']]) {
    await mp.goto(B + u); await mp.addStyleTag({ content: '.demo-bandeau,.cta-mobile{display:none!important}' }); await mp.waitForTimeout(600);
    await mp.screenshot({ path: O + n + '.png', fullPage: true });
  }
  await br.close();
})().catch((e) => { console.error(e); process.exit(1); });
