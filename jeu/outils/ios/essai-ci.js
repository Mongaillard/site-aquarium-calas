// ---------------------------------------------------------------------------
// Essai de fumée de l'application iOS, joué dans le simulateur par la
// compilation automatique (.github/workflows/application-ios.yml) — et
// seulement là : le script est glissé dans la copie de la page qui sert au
// simulateur, jamais dans l'application livrée.
//
// Il note ce que l'iPhone sait faire (pont natif, extensions, WebGL, son,
// stockage), touche « Jouer », puis mesure la partie lancée. Chaque étape est
// écrite deux fois : dans le journal (lignes « ESSAI-CI … », que Capacitor
// recopie dans la sortie de l'application en compilation Debug) et dans un
// cadre en bas de l'écran, que la capture du simulateur montre.
// ---------------------------------------------------------------------------
(() => {
  const erreurs = [];
  addEventListener('error', (e) => erreurs.push(String((e.error && e.error.message) || e.message)));
  addEventListener('unhandledrejection', (e) => erreurs.push(`promesse : ${String((e.reason && e.reason.message) || e.reason)}`));
  const consoleErreur = console.error.bind(console);
  console.error = (...a) => { erreurs.push(a.map(String).join(' ')); consoleErreur(...a); };

  const dire = (etape, info) => {
    const ligne = `ESSAI-CI ${etape} ${JSON.stringify(info)}`;
    console.log(ligne);
    let cadre = document.getElementById('essai-ci');
    if (!cadre) {
      cadre = document.createElement('pre');
      cadre.id = 'essai-ci';
      cadre.style.cssText = 'position:fixed;left:4px;right:4px;bottom:calc(4px + env(safe-area-inset-bottom));z-index:2147483647;margin:0;'
        + 'white-space:pre-wrap;word-break:break-all;font:10px/1.3 ui-monospace,monospace;background:rgba(0,0,0,.78);color:#9f9;padding:4px;pointer-events:none';
      document.body.appendChild(cadre);
    }
    cadre.textContent += `${ligne}\n`;
  };
  const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
  const imagesParSeconde = () => new Promise((r) => {
    let n = 0;
    const t0 = performance.now();
    const image = () => { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(image); else r(Math.round((n * 1000) / (performance.now() - t0))); };
    requestAnimationFrame(image);
  });

  addEventListener('load', async () => {
    await attendre(5000);
    const cap = window.Capacitor;
    let stockage = false;
    try { localStorage.setItem('essai-ci', '1'); stockage = localStorage.getItem('essai-ci') === '1'; localStorage.removeItem('essai-ci'); } catch { /* refusé */ }
    let webgl = false;
    try { webgl = !!document.createElement('canvas').getContext('webgl2'); } catch { /* absent */ }
    dire('accueil', {
      capacitor: !!cap, plateforme: cap && cap.getPlatform ? cap.getPlatform() : null, natif: !!(cap && cap.isNativePlatform && cap.isNativePlatform()),
      extensions: cap && cap.Plugins ? Object.keys(cap.Plugins).sort() : [], edition: window.__EDITION || null,
      ecran: `${innerWidth}x${innerHeight}@${devicePixelRatio}`, webgl, son: typeof AudioContext, stockage, erreurs: erreurs.slice(),
    });
    document.documentElement.dataset.essaiCi = 'accueil';
    await attendre(6000);   // la compilation automatique capture l'accueil pendant ce temps
    const jouer = document.getElementById('btn-play');
    if (jouer) jouer.click();
    await attendre(9000);
    const g = window.__jeu;
    dire('partie', {
      bouton: !!jouer, lancee: !!(g && g.world), unites: g && g.world ? g.world.units.length : 0, batiments: g && g.world ? g.world.buildings.length : 0,
      canevas: g && g.renderer ? g.renderer.canvas.width : 0, ips: await imagesParSeconde(), erreurs: erreurs.slice(),
    });
    document.documentElement.dataset.essaiCi = 'partie';
  });
})();
