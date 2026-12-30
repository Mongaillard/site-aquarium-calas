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
  // Ce que le jeu signale sans que ce soit une erreur (une vue à 360° qui s'y reprend, une image redemandée) : les derniers mots.
  const avis = [], consoleAvis = console.warn.bind(console);
  console.warn = (...a) => { avis.push(a.map(String).join(' ').slice(0, 200)); consoleAvis(...a); };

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
  // La partie enregistrée (son heure), pour voir l'arrière-plan l'écrire.
  const sauvee = () => { try { return (JSON.parse(localStorage.getItem('aem.partie') || 'null') || {}).savedAt || null; } catch { return 'illisible'; } };
  const etatDuJeu = () => { const g = window.__jeu; return g && g.world ? { enPause: !!g.paused, sauvee: sauvee() } : { sauvee: sauvee() }; };
  // L'arrière-plan et le retour : ce que WebKit dit (visibilitychange) et ce que Capacitor dit (pause, resume).
  // (visibilitychange remonte du document à la fenêtre : écouté sur la fenêtre, il passe après
  // le jeu, qui écoute le document — on lit donc ce que le jeu en a fait.)
  addEventListener('visibilitychange', () => dire('visibilite', { etat: document.visibilityState, ...etatDuJeu() }));
  // WebKit peut ne livrer visibilitychange qu'au retour, la page se disant alors déjà visible :
  // ce qui compte, c'est que la partie s'écrive à la « pause » de Capacitor et soit en pause au retour.
  // (L'essai écoute « pause » avant le jeu, qui s'abonne plus tard : l'heure notée ici précède son écriture.)
  let heureDeLaPause = null;
  document.addEventListener('pause', () => { heureDeLaPause = Date.now(); dire('pause', { etat: document.visibilityState, ...etatDuJeu() }); });
  document.addEventListener('resume', () => {
    const s = sauvee();
    dire('resume', { etat: document.visibilityState, ...etatDuJeu(), ecriteALaPause: typeof s === 'number' && heureDeLaPause !== null && s >= heureDeLaPause });
  });
  // Entre deux mesures, le jeu ne dessine que quatre images par seconde : à plein régime, la carte graphique simulée du Mac de
  // GitHub déborde (5 Go le 29/12/2026), et ni la capture ni le passage à l'arrière-plan n'arrivent plus jusqu'au téléphone.
  const vraieImage = window.requestAnimationFrame.bind(window);
  let doucement = false;
  window.requestAnimationFrame = (f) => (doucement ? setTimeout(() => vraieImage(f), 250) : vraieImage(f));
  const imagesParSeconde = () => new Promise((r) => {
    let n = 0;
    const t0 = performance.now();
    const image = () => { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(image); else r(Math.round((n * 1000) / (performance.now() - t0))); };
    requestAnimationFrame(image);
  });

  // L'image est-elle bien là ? Safari peut vider toutes les toiles du jeu (js/image-coupee.js) : le sol devient noir, la mini-carte
  // vide. `carte` : la part peinte de la mini-carte ; `noir` : la part de points noirs au sol, à l'écran.
  const image = () => {
    const g = window.__jeu;
    if (!g || !g.world) return { saine: false };
    const lire = (toile, haut, part) => {
      const k = document.createElement('canvas'); k.width = k.height = 48;
      const c = k.getContext('2d', { willReadFrequently: true });
      c.drawImage(toile, 0, toile.height * haut, toile.width, toile.height * part, 0, 0, 48, 48);
      return c.getImageData(0, 0, 48, 48).data;
    };
    const compter = (d, oui) => { let n = 0; for (let i = 0; i < d.length; i += 4) if (oui(d[i] + d[i + 1] + d[i + 2], d[i + 3])) n++; return Math.round((n * 100) / (d.length / 4)) / 100; };
    g.vueDessinee = ''; g.renderer.render(0); g.renderer.drawMinimap();   // (dessiné et relu dans la foulée : une toile WebGL ne se relit pas plus tard)
    const carte = compter(lire(g.renderer.minimapCanvas, 0, 1), (_, a) => a > 200);
    const noir = compter(lire(g.camera.tour ? g.vue.toile : g.renderer.canvas, 0.42, 0.25), (s, a) => a < 200 || s < 40);
    return { tour: !!g.camera.tour, carte, noir, saine: carte > 0.95 && noir < 0.2 };
  };
  window.__essaiImage = image;
  // Les étapes faites, gardées d'une page à la suivante : si le jeu recharge la page pour refaire son image, l'essai reprend là.
  const CLE = 'essai-ci.etapes', faites = new Set(JSON.parse(sessionStorage.getItem(CLE) || '[]'));
  const etape = async (nom, faire) => { if (faites.has(nom)) return; await faire(); faites.add(nom); sessionStorage.setItem(CLE, JSON.stringify([...faites])); };
  const calmer = (g) => {
    // Les adversaires ne décident plus rien : la compilation automatique est lente
    // (simulateur sans carte graphique), et une partie perdue pendant qu'elle
    // attend ne s'enregistrerait plus à l'arrière-plan — l'essai qui suit le vérifie.
    if (g && g.world && g.world.ais) for (const ia of g.world.ais) ia.update = () => {};
    // Et le chrono s'arrête, pour la même raison : une escarmouche de cinq minutes finissait avant la fin de l'essai.
    if (g && g.world) g.world.mode = { ...g.world.mode, timeLimit: 0 };
  };

  addEventListener('load', async () => {
    if (faites.has('partie')) {   // la page s'est rechargée d'elle-même : la partie doit être revenue, en pause, son image refaite
      for (let i = 0; i < 90 && !(window.__jeu && window.__jeu.world); i++) await attendre(1000);
      const g = window.__jeu;
      if (g && g.motDePause && faites.has('vue360')) for (let i = 0; i < 90 && !g.camera.tour; i++) await attendre(1000);
      await attendre(3000);
      dire('reprise', { ...image(), ...etatDuJeu(), panne: (g && g.motDePause) || null, unites: g && g.world ? g.world.units.length : 0, erreurs: erreurs.slice() });
      sessionStorage.removeItem('aem.image-coupee');   // (l'essai coupe l'image deux fois de suite : le jeu, lui, attendrait deux minutes)
      calmer(g);
      if (g && g.paused && !faites.has('vue360')) g.togglePause();
      doucement = true;
    }
    await etape('accueil', accueil);
    await etape('partie', partie);
    await etape('son', son);
    await etape('vue360', vue360);
    doucement = true;
    veiller();
  });

  // Pendant que la compilation automatique bloque puis tue le processus d'image : ce que la page en voit, écrit à chaque changement
  // (une toile peinte d'avance, une toile neuve : « pleine », « vide » ou l'erreur ; les secondes où la page n'a rien pu faire).
  function veiller() {
    const peindre = () => { const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d'); g.fillStyle = '#3c78b4'; g.fillRect(0, 0, 16, 16); return c; };
    const voir = (c) => { try { return c.getContext('2d').getImageData(8, 8, 1, 1).data[3] ? 'pleine' : 'vide'; } catch (e) { return String((e && e.name) || e); } };
    const ancienne = peindre();
    let images = 0, avant = '', dernier = performance.now();
    const compter = () => { images++; requestAnimationFrame(compter); };
    requestAnimationFrame(compter);
    setInterval(() => {
      const trou = Math.round((performance.now() - dernier) / 1000);
      const debut = performance.now(), etat = `${voir(ancienne)}/${voir(peindre())}${images ? '' : '/sans image'}`;
      if (etat !== avant || trou > 5) dire('temoin', { etat, trou, images, lecture: Math.round((performance.now() - debut) / 100) / 10, h: new Date().toISOString().slice(11, 19) });
      avant = etat; images = 0; dernier = performance.now();
    }, 3000);
  }

  async function accueil() {
    await attendre(5000);
    const cap = window.Capacitor;
    let stockage = false;
    try { localStorage.setItem('essai-ci', '1'); stockage = localStorage.getItem('essai-ci') === '1'; localStorage.removeItem('essai-ci'); } catch { /* refusé */ }
    let webgl = false;
    try { webgl = !!document.createElement('canvas').getContext('webgl2'); } catch { /* absent */ }
    dire('accueil', {
      capacitor: !!cap, plateforme: cap && cap.getPlatform ? cap.getPlatform() : null, natif: !!(cap && cap.isNativePlatform && cap.isNativePlatform()),
      extensions: cap && cap.Plugins ? Object.keys(cap.Plugins).sort() : [], edition: window.__EDITION || null,
      ecran: `${innerWidth}x${innerHeight}@${devicePixelRatio}`, webgl, son: typeof AudioContext, stockage,
      langues: navigator.languages, langue: document.documentElement.lang, erreurs: erreurs.slice(),
    });
    document.documentElement.dataset.essaiCi = 'accueil';
  }

  async function partie() {
    await attendre(6000);   // la compilation automatique capture l'accueil pendant ce temps
    const jouer = document.getElementById('btn-play');
    const dejaLa = window.__jeu;   // (rechargée entre-temps : la partie s'est rouverte seule)
    if (dejaLa) { if (dejaLa.paused) dejaLa.togglePause(); } else if (jouer) jouer.click();
    await attendre(9000);
    const g = window.__jeu;
    dire('partie', {
      bouton: !!jouer, lancee: !!(g && g.world), unites: g && g.world ? g.world.units.length : 0, batiments: g && g.world ? g.world.buildings.length : 0,
      canevas: g && g.renderer ? g.renderer.canvas.width : 0, ips: await imagesParSeconde(), erreurs: erreurs.slice(),
    });
    document.documentElement.dataset.essaiCi = 'partie';
    doucement = true;
    calmer(g);
    dire('image', image());
  }

  async function son() {
    const g = window.__jeu;
    // Le son : ce que WebKit rend pour un .mp4 servi par l'application, et ce que le jeu en a décodé.
    let brut = null;
    try { const r = await fetch('assets/sons/clic-1.mp4'); brut = { statut: r.status, ok: r.ok, type: r.type, octets: (await r.arrayBuffer()).byteLength }; } catch (e) { brut = { erreur: String(e && e.message) }; }
    dire('son', {
      brut, contexte: g && g.audio && g.audio.ctx ? g.audio.ctx.state : null,
      echantillons: g && g.audio ? g.audio.tampons.size : 0, musique: g && g.musique ? g.musique.tampons.size : 0, erreurs: erreurs.slice(),
    });
    // Le cache des atlas 3D : sous capacitor://, une clé tirée de l'adresse de la page est-elle acceptée ? et une clé https ?
    const essaiDeCle = async (cache, cle) => { try { await cache.put(cle, new Response('1')); return 'ok'; } catch (e) { return String((e && e.message) || e); } };
    let cache = { type: typeof caches, sur: window.isSecureContext, protocole: location.protocol };
    if (typeof caches !== 'undefined') {
      try {
        const c = await caches.open('essai-ci');
        cache.cleDeLaPage = await essaiDeCle(c, new URL('x', location.href).href);
        cache.cleHttps = await essaiDeCle(c, 'https://application.invalid/x');
        await caches.delete('essai-ci');
        cache.atlasRanges = (await (await caches.open('aem-modeles-3d')).keys()).length;
      } catch (e) { cache.erreur = String((e && e.message) || e); }
    }
    dire('cache', cache);
  }

  async function vue360() {
    const g = window.__jeu;
    // La vue à 360° : elle s'ouvre pendant la partie, dans le WebKit de l'iPhone (carte graphique, paquets, images).
    await attendre(6000);   // la compilation automatique capture d'abord la vue classique
    doucement = false;
    const t0 = performance.now();
    if (g && g.basculerVue) await g.basculerVue(true).catch((e) => erreurs.push(`vue 360 : ${String((e && e.message) || e)}`));
    await attendre(3000);
    const v = g && g.vue, formes = v && v.formes ? [...v.formes.values()] : [];
    dire('vue360', {
      ouverte: !!(g && g.camera && g.camera.tour), secondes: Math.round((performance.now() - t0) / 100) / 10 - 3,
      modeles: formes.filter((f) => f.pret).length, absents: formes.filter((f) => f.absent).length,
      ips: await imagesParSeconde(), erreurs: erreurs.slice(),
      avis: avis.slice(-4), perdue: g && g.tourPerdu ? Math.round(performance.now() - g.tourPerdu) : null,   // (pourquoi elle ne s'est pas ouverte, ou depuis quand la carte graphique l'a lâchée)
    });
    dire('image', image());
  }
})();
