// ---------------------------------------------------------------------------
// Rejouer une partie : son dossier suffit (serveur/dossier.js). On refait le
// monde, on lui donne les mêmes ordres aux mêmes tours, et l'on regarde qui a
// gagné — sans croire aucun des deux appareils. C'est l'arbitre des parties
// classées à venir, et l'outil pour comprendre une divergence.
//
//   node serveur/rejouer.mjs dossier.json      (SECRET_DOSSIERS : vérifie aussi la signature)
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { World } from '../js/game.js';
import { optionsDuMonde, PartieEnLigne } from '../js/partie-en-ligne.js';
import { empreinteDetaillee, empreinteDuJeu } from '../js/empreinte.js';
import { TOURS_PAR_EMPREINTE } from '../js/salon-forme.js';
import { ouvrir } from './dossier.js';

/**
 * Refait la partie. Rend { fini, tour, gagnant, empreinte, conforme, ecart, memesRegles } : `gagnant`, le numéro de l'équipe (−1 :
 * personne) ; `conforme`, si c'est bien le résultat que porte le dossier ; `ecart`, le premier tour où nos empreintes ne sont pas les siennes.
 */
export function rejouer(dossier) {
  const depart = { ...dossier, toi: Math.max(0, dossier.places.findIndex((p) => p.humain)), n: 0 };   // (vu de la première place où joue quelqu'un : le monde est le même de partout)
  const w = new World(optionsDuMonde(depart));
  let dit = null;
  const p = new PartieEnLigne(depart, { envoyer: (m) => { if (m.m === 'fini') dit = m; }, maintenant: () => 0 }).brancher(w);
  p.recevoir({ m: 'journal', de: 0, a: dossier.tours, t: dossier.journal });
  const siennes = new Map(dossier.empreintesDIci || (dossier.empreintes || []).map((e, k) => [k * TOURS_PAR_EMPREINTE, e]));
  let ecart = null, vues = 0;
  while (p.avance > 0 && !p.arretee) {
    p.jouerUnPas(); w.events.length = 0;
    if (p.empreintes.length > vues) { const [t, e] = p.empreintes[vues++], s = siennes.get(t); if (ecart === null && typeof s === 'number' && s !== e) ecart = t; }
  }
  const r = dossier.resultat;
  return {
    fini: !!dit, tour: dit ? dit.t : p.tour, gagnant: dit ? dit.gagnant : null, empreinte: dit ? dit.e : null, ecart, comparees: vues,
    conforme: !!dit && !!r && r.raison === 'jouee' && r.gagnant === dit.gagnant && r.tour === dit.t && r.empreinte === dit.e && ecart === null,
    memesRegles: dossier.regles === undefined ? null : dossier.regles === empreinteDuJeu(), duree: Math.round(w.time), detail: empreinteDetaillee(w),
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const texte = fs.readFileSync(process.argv[2], 'utf8'), scelle = 'signature' in JSON.parse(texte);
  const { dossier, sur } = scelle ? await ouvrir(texte, process.env.SECRET_DOSSIERS || '') : { dossier: JSON.parse(texte), sur: null };
  const r = rejouer(dossier);
  console.log(`Signature : ${sur === null ? 'non vérifiée' : sur ? 'bonne' : 'FAUSSE'}`);
  console.log(`Mêmes règles qu’ici : ${r.memesRegles === null ? 'on ne sait pas' : r.memesRegles ? 'oui' : 'NON (autre version du jeu)'}`);
  console.log(`Annoncé : ${JSON.stringify(dossier.resultat || null)}`);
  console.log(`Rejoué  : ${r.fini ? `finie au tour ${r.tour}, gagnée par l’équipe ${r.gagnant}` : `pas finie après ${r.tour} tours`} (${r.duree} s de jeu, ${r.comparees} empreintes)`);
  console.log(r.ecart === null ? 'Les empreintes concordent.' : `Premier écart au tour ${r.ecart}.`);
  console.log(r.conforme ? 'Résultat confirmé.' : 'Résultat NON confirmé.');
  process.exit(r.conforme ? 0 : 1);
}
