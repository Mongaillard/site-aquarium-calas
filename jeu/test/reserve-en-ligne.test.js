// À deux, sur un réseau qui hoquette : l'image ne doit pas se figer, ni les ordres traîner (js/partie-en-ligne.js, `avancer`).
// Aucun monde ici, seulement l'horloge : dix minutes de tours arrivent comme sur un vrai téléphone, et l'on regarde jouer image par image.
// Lancement : node test/reserve-en-ligne.test.js

import { PartieEnLigne } from '../js/partie-en-ligne.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}

/** `retard(h)` : ce que met un tour à venir, en millisecondes. `decale` : à ce tour-là, l'horloge du relais prend 900 ms de retard pour de bon. */
function jouer(retard, { minutes = 10, graine = 7, images = 60, decale = Infinity } = {}) {
  let s = graine, t = 0;
  const h = () => { s = (Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) + 0x297a2d39) >>> 0; s ^= s >>> 13; return (s >>> 0) / 4294967296; };
  const p = new PartieEnLigne({ numero: 1, toi: 0, places: [], n: 0 }, { envoyer() {}, maintenant: () => t, calculer: () => t });
  p.world = { update() {}, gameOver: null, players: [] };
  let joues = 0, i = 0, arret = 0, arrets = 0, fige = 0, retards = 0, n = 0, dernier = 0;
  p.jouerUnPas = function () { if (++this.pas >= 3) { this.pas = 0; this.tour++; } joues++; };
  p.recevoir({ m: 'partez' });
  const arrivees = [];
  for (let k = 0; k < minutes * 400; k++) arrivees.push(dernier = Math.max(dernier, k * 150 + (k >= decale ? 900 : 0) + retard(h)));
  for (; t < minutes * 60000 - 1000; t += 1000 / images) {
    while (i < arrivees.length && arrivees[i] <= t) { p.recevoir({ m: 't', t: i, o: [] }); i++; }
    const avant = joues + p.reste / 0.05;
    p.avancer(1 / images);
    if (t < 5000) continue;
    if ((joues + p.reste / 0.05 - avant) * (images / 20) < 0.2) { arret += 1000 / images; fige += 1000 / images; } else { if (arret > 50) arrets++; arret = 0; }
    retards += t - p.position; n++;
  }
  return { arrets: arrets / minutes, fige: fige / minutes, retard: retards / n, partie: p };
}
const dire = (r) => `${r.arrets.toFixed(1)} arrêt(s) par minute, ${Math.round(r.fige)} ms figées, le jeu ${Math.round(r.retard)} ms après le relais`;

console.log('=== Une partie à deux sur un réseau de téléphone ===');
let r = jouer((h) => 20 + h() * 10);
check('réseau stable : rien ne se fige, et l’on joue presque à l’heure', r.arrets === 0 && r.retard < 80, dire(r));
r = jouer((h) => 30 + h() * 40 + (h() < 0.03 ? 60 + h() * 160 : 0));
check('Wi-Fi ordinaire, un hoquet toutes les cinq secondes : l’image ne se fige pas', r.arrets < 0.15 && r.retard < 270, dire(r));
r = jouer((h) => 50 + h() * 60 + (h() < 0.04 ? 80 + h() * 220 : 0));
check('4G : de même', r.arrets < 0.15 && r.retard < 380, dire(r));
r = jouer((h) => 70 + h() * 120 + (h() < 0.08 ? 100 + h() * 500 : 0));
check('4G faible : presque jamais, et le jeu ne s’enfonce pas dans le retard', r.arrets < 0.5 && r.retard < 600, dire(r));
r = jouer((h) => 30 + h() * 40 + (h() < 0.03 ? 60 + h() * 160 : 0), { images: 30 });
check('à trente images par seconde : de même', r.arrets < 0.15 && r.retard < 290, dire(r));
r = jouer((h) => 20 + h() * 10, { decale: 800 });
check('l’horloge du relais prend du retard : une pause, puis l’on se recale dessus', r.arrets <= 0.2 && r.partie.decalage < 460 && r.partie.releves.length === 3, dire(r));
const b = r.partie.bilan();
check('le journal de la partie dit comment la liaison s’est tenue', b.arrets >= 1 && b.pireRetard >= 850 && JSON.stringify(r.partie.dossier()).includes('"mesures"'), JSON.stringify(b));

console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
