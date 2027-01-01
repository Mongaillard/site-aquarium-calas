// ---------------------------------------------------------------------------
// Les personnages du jeu, leurs montures, leurs engins, les bêtes et la flotte.
//
// Tous sont modelés, habillés, animés et éclairés dans l'atelier Blender du
// dépôt (../atelier-blender), qui livre des images toutes faites : une planche
// par geste (`assets/troupes/<nom>-<geste>.webp`), une d'ombres portées, et la
// fiche qui dit où est chaque case (`<nom>.json`). Rien ne se calcule sur le
// téléphone, qui n'a qu'à les dessiner.
//
// Règle des cases (celle de l'atelier et de caseDirection) : case k (0 = sud,
// 1 = sud-est, 2 = est … 7 = sud-ouest) = modèle tourné de +45°·k autour de la
// verticale, caméra et lumière fixes. Cinq directions seulement, de sud à nord :
// les trois autres (nord-ouest, ouest, sud-ouest) sont leur MIROIR, retourné au
// dessin. Une colonne par direction, chacune à sa largeur, et la même ancre
// partout : le point entre les pieds, à la même place d'une image à l'autre — le
// personnage tourne sur ses pieds et ne glisse jamais.
// ---------------------------------------------------------------------------

// (Une troupe qui n'arrive pas dit pourquoi au joueur — voir etatModeles3d, js/sprites.js : ses raisons se traduisent.)
import { txt } from './langue.js';
import { lireFichier } from './chargement.js';

/**
 * Par troupe : sa fiche (`src`), le début du nom de ses planches (`planches`) et
 * les gestes qu'elle sait faire (`gestes`, un par état du jeu) ; un geste en
 * `-virage` : le même, vu à mi-chemin des directions, pour pivoter en douceur.
 */
export const MODELES = {
  villager: {
    src: 'assets/troupes/villageois.json', planches: 'assets/troupes/villageois',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort', 'cueillir', 'construire', 'porter', 'porter-virage', 'bois', 'or', 'viande'],
  },
  // L'homme-poisson atlante : écailles, crête et nageoires, un trident tenu à deux mains quand il frappe.
  triton: {
    src: 'assets/troupes/triton.json', planches: 'assets/troupes/triton',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // L'archer : arc en main (gauche), flèche encochée seulement pendant le tir.
  archer: {
    src: 'assets/troupes/archer.json', planches: 'assets/troupes/archer',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // L'Arbalétrier : chapeau de fer à plume, gambison matelassé, cape turquoise. Après le tir il met le pied à l'étrier,
  // tend la corde à deux mains et pose un carreau : le geste dure presque toute sa recharge.
  crossbowman: {
    src: 'assets/troupes/arbaletrier.json', planches: 'assets/troupes/arbaletrier',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // L'Archer monté : cheval gris pommelé au trot ; il tire debout sur ses étriers, l'arc incliné par-dessus l'encolure.
  horseArcher: {
    src: 'assets/troupes/archer-monte.json', planches: 'assets/troupes/archer-monte',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // L'Hydre (atelier-blender/scripts/hydre.py) : sept têtes sur un seul corps d'écailles vertes ; ses crêtes, ses
  // collerettes et ses saphirs prennent la couleur du camp, l'or de ses colliers reste.
  hydra: {
    src: 'assets/troupes/hydre.json', planches: 'assets/troupes/hydre',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Le Cavalier lourd : armure de plates, cheval noir sous une housse semée de losanges d'or, chanfrein d'acier ; il va au trot.
  knight: {
    src: 'assets/troupes/cavalier.json', planches: 'assets/troupes/cavalier',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Les engins de siège (atelier-blender/scripts/engins.py). Le Bélier : une poutre à tête de bronze pendue sous un toit
  // de tuiles ; elle recule, part et cogne. Détruit, il s'effondre pièce par pièce.
  ram: {
    src: 'assets/troupes/belier.json', planches: 'assets/troupes/belier',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // La Catapulte : le bras part avec le tir du jeu (`lacher`, dans sa fiche), claque sur sa butée, et le treuil le ramène.
  catapult: {
    src: 'assets/troupes/catapulte.json', planches: 'assets/troupes/catapulte',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Le Champion : armure de plates, épée et bouclier. Son coup porte avec celui du jeu (`lacher`, dans sa fiche).
  champion: {
    src: 'assets/troupes/champion.json', planches: 'assets/troupes/champion',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // La flotte (atelier-blender/scripts/navires.py). Un navire ne bronche pas et coule au lieu de tomber
  // (js/rendu-mer.js) : ni `touche` ni `mort` ; le bateau de pêche hisse son filet (`recolte`).
  bateauPeche: {
    src: 'assets/troupes/bateau-peche.json', planches: 'assets/troupes/bateau-peche',
    gestes: ['marche', 'marche-virage', 'repos', 'recolte'],
  },
  trireme: {
    src: 'assets/troupes/trireme.json', planches: 'assets/troupes/trireme',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque'],
  },
  grandNavire: {
    src: 'assets/troupes/grand-navire.json', planches: 'assets/troupes/grand-navire',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque'],
  },
  // Le gibier et les cochons (atelier-blender/scripts/betes.py). Le cerf et la biche marchent, galopent quand ils
  // fuient, broutent ; tous tombent sur le flanc, et c'est leur carcasse. Quel geste, quand : js/betes.js.
  deer: {
    src: 'assets/troupes/cerf.json', planches: 'assets/troupes/cerf',
    gestes: ['marche', 'marche-virage', 'course', 'course-virage', 'repos', 'mort'],
  },
  doe: {
    src: 'assets/troupes/biche.json', planches: 'assets/troupes/biche',
    gestes: ['marche', 'marche-virage', 'course', 'course-virage', 'repos', 'mort'],
  },
  pig: {
    src: 'assets/troupes/cochon.json', planches: 'assets/troupes/cochon',
    gestes: ['marche', 'marche-virage', 'repos', 'mort'],
  },
  // L'Éclaireur : cheval bai au grand galop, la cape au vent, une lance à flamme.
  scout: {
    src: 'assets/troupes/eclaireur.json', planches: 'assets/troupes/eclaireur',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // La Prêtresse : son bâton est un trident ; son « attaque » est le geste du soin
  // (bâton et main levés, puis la paume tendue), joué à chaque soin rendu.
  priest: {
    src: 'assets/troupes/pretresse.json', planches: 'assets/troupes/pretresse',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Le lancier atlante : casque à cimier, cuirasse d'écailles, la lance au poing.
  spearman: {
    src: 'assets/troupes/lancier.json', planches: 'assets/troupes/lancier',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  militia: {
    src: 'assets/troupes/milicien.json', planches: 'assets/troupes/milicien',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Les trois troupes des ligues 6 à 8. Le Pavoisier : à l'arrêt, son grand bouclier est planté dans l'herbe ; il frappe
  // d'estoc par le côté.
  pavoisier: {
    src: 'assets/troupes/pavoisier.json', planches: 'assets/troupes/pavoisier',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Le Frondeur : la fronde fait deux tours au-dessus de sa tête ; la pierre part avec le tir du jeu (`lacher`, dans sa fiche).
  frondeur: {
    src: 'assets/troupes/frondeur.json', planches: 'assets/troupes/frondeur',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
  // Le Sapeur : la pioche sur l'épaule en marche, à deux mains pour frapper.
  sapeur: {
    src: 'assets/troupes/sapeur.json', planches: 'assets/troupes/sapeur',
    gestes: ['marche', 'marche-virage', 'repos', 'attaque', 'touche', 'mort'],
  },
};

// Les Solariens (atelier-blender/scripts : soleil.py, fauves.py, engins_soleil.py), les Gorvaks (orques*.py,
// montures_orques.py) les Astréens (mages*.py, cavaliers_mages.py, dragon.py), les Boréens (boreens*.py, engins_nor.py), les Sans-Repos (morts*.py) les Kazéens (samourais*.py) et les Océlans (jungle*.py) : les gestes de chacun sont ceux de
// l'Atlante du même rôle — sauf le Chacal, le Sphinx, le Troll et le Golem, qui ont les leurs (peuples_gestes.py).
const PLANCHES_DES_PEUPLES = {
  solVillager: 'sol-fellah', solMilitia: 'sol-garde', solSpearman: 'sol-lancier', solArcher: 'sol-archer',
  solCrossbowman: 'sol-arbaletrier', solHorseArcher: 'sol-archer-monte', solScout: 'sol-chacal', solKnight: 'sol-mehariste',
  solChampion: 'sol-elite', solPriest: 'sol-pretre', solRam: 'sol-belier', solCatapult: 'sol-catapulte',
  solPavoisier: 'sol-pavoisier', solFrondeur: 'sol-frondeur', solSapeur: 'sol-sapeur', solHydra: 'sol-sphinx',
  orcVillager: 'orc-gobelin', orcMilitia: 'orc-cogneur', orcSpearman: 'orc-embrocheur', orcArcher: 'orc-chasseur',
  orcCrossbowman: 'orc-perforeur', orcHorseArcher: 'orc-chevaucheur', orcScout: 'orc-pisteur', orcKnight: 'orc-sanglier',
  orcChampion: 'orc-briseur', orcPriest: 'orc-chamane', orcRam: 'orc-belier', orcCatapult: 'orc-lance-rocs',
  orcPavoisier: 'orc-gros-bouclier', orcFrondeur: 'orc-caillasseur', orcSapeur: 'orc-artificier', orcHydra: 'orc-troll',
  magVillager: 'mage-novice', magMilitia: 'mage-garde', magSpearman: 'mage-hallebardier', magArcher: 'mage-mage',
  magCrossbowman: 'mage-arcaniste', magHorseArcher: 'mage-monte', magScout: 'mage-messager', magKnight: 'mage-chevalier',
  magChampion: 'mage-golem', magPriest: 'mage-guerisseuse', magRam: 'mage-belier', magCatapult: 'mage-canon',
  magPavoisier: 'mage-egide', magFrondeur: 'mage-apprenti', magSapeur: 'mage-alchimiste', magHydra: 'mage-dragon',
  norVillager: 'nor-colon', norMilitia: 'nor-guerrier', norSpearman: 'nor-lancier', norArcher: 'nor-archere',
  norCrossbowman: 'nor-haches', norHorseArcher: 'nor-elan', norScout: 'nor-renne', norKnight: 'nor-ours',
  norChampion: 'nor-berserker', norPriest: 'nor-voyante', norRam: 'nor-belier', norCatapult: 'nor-catapulte',
  norPavoisier: 'nor-mur', norFrondeur: 'nor-javelots', norSapeur: 'nor-masse', norHydra: 'nor-geant',
  norBateauPeche: 'nor-barque', norTrireme: 'nor-drakkar', norGrandNavire: 'nor-grand-drakkar',
  morVillager: 'mor-fossoyeur', morMilitia: 'mor-soldat', morSpearman: 'mor-lancier', morArcher: 'mor-archer',
  morCrossbowman: 'mor-arbaletrier', morHorseArcher: 'mor-archer-monte', morScout: 'mor-eclaireur', morKnight: 'mor-cavalier',
  morChampion: 'mor-revenant', morPriest: 'mor-necromancien', morRam: 'mor-belier', morCatapult: 'mor-catapulte',
  morPavoisier: 'mor-cercueil', morFrondeur: 'mor-sorciere', morSapeur: 'mor-spectre', morHydra: 'mor-dragon',
  morBateauPeche: 'mor-barque', morTrireme: 'mor-galere', morGrandNavire: 'mor-vaisseau',
  samVillager: 'sam-paysanne', samMilitia: 'sam-samourai', samSpearman: 'sam-lancier', samArcher: 'sam-archere',
  samCrossbowman: 'sam-arquebusier', samHorseArcher: 'sam-archere-montee', samScout: 'sam-renard', samKnight: 'sam-cavalier',
  samChampion: 'sam-general', samPriest: 'sam-pretresse', samRam: 'sam-belier', samCatapult: 'sam-catapulte',
  samPavoisier: 'sam-pavois', samFrondeur: 'sam-ninja', samSapeur: 'sam-colosse', samHydra: 'sam-dragon',
  samBateauPeche: 'sam-barque', samTrireme: 'sam-jonque', samGrandNavire: 'sam-chateau-flottant',
  junVillager: 'jun-cueilleuse', junMilitia: 'jun-jaguar', junSpearman: 'jun-lancier', junArcher: 'jun-chasseresse',
  junCrossbowman: 'jun-javelots', junHorseArcher: 'jun-tireuse', junScout: 'jun-eclaireur', junKnight: 'jun-cavalier',
  junChampion: 'jun-colosse', junPriest: 'jun-pretresse', junRam: 'jun-belier', junCatapult: 'jun-catapulte',
  junPavoisier: 'jun-pavois', junFrondeur: 'jun-chaman', junSapeur: 'jun-gardien', junHydra: 'jun-serpent',
  junBateauPeche: 'jun-barque', junTrireme: 'jun-pirogue', junGrandNavire: 'jun-temple',
};
for (const [cle, nom] of Object.entries(PLANCHES_DES_PEUPLES)) {
  const role = cle[3].toLowerCase() + cle.slice(4);   // (« norTrireme » : la trirème de ce peuple)
  MODELES[cle] = {
    src: `assets/troupes/${nom}.json`, planches: `assets/troupes/${nom}`,
    gestes: MODELES[['villager', 'bateauPeche', 'trireme', 'grandNavire'].includes(role) ? role : 'militia'].gestes,
  };
}

export const DENSITE = 2;   // pixels de planche par pixel du monde

/**
 * Ce pixel est-il de l'étoffe du camp ? L'atelier l'a marqué dans son opacité :
 * paire pour le tissu du camp, impaire pour tout le reste. L'autre camp se
 * teinte en ne touchant qu'à lui (sprites.js).
 */
export const estDuCamp = (alpha) => alpha > 0 && alpha % 2 === 0;

/** L'étoffe du camp, reçue en gris, reprend sa couleur : `etoffe[gris]` = 0xRRVVBB. Le reste ne bouge pas. Pure : sert aux tests. */
export function rendreEtoffe(p, etoffe) {
  for (let o = 0; o < p.length; o += 4) if (estDuCamp(p[o + 3])) { const c = etoffe[p[o + 1]]; p[o] = c >> 16; p[o + 1] = (c >> 8) & 255; p[o + 2] = c & 255; }
}

/**
 * Les planches d'une troupe (clé de MODELES), prêtes à dessiner : sa fiche — `{ cycle,
 * ombre, clips: { marche: { cellW, cellH, ancreY, hauteurMonde, images, duree,
 * boucle, cycle, lacher, colonnes }, … } }` —, une toile (`canvas`) ajoutée à
 * chaque geste. Lève une erreur si un fichier manque : l'appelant garde alors
 * l'image d'attente. `echec(erreur)` : prévenu au premier raté d'un
 * fichier, qu'on continue de redemander.
 */
export async function lirePlanches(cle, echec) {
  const m = MODELES[cle], fiche = await lireFichier(m.src, 'json', { echec });
  // La page hébergée (outils/artefact.mjs) allège ses planches : l'étoffe du camp y est en gris, et `etoffe` dit la couleur de chacun des 256 ;
  // les ombres y sont `ombreFois` plus petites que leurs places, on les agrandit.
  const { etoffe, ombreFois = 1 } = fiche;
  delete fiche.etoffe; delete fiche.ombreFois;   // (relues ici, elles n'ont pas à rester en mémoire avec la fiche)
  const image = (suite) => lireFichier(`${m.planches}-${suite}.webp`, 'blob', { echec });
  await Promise.all(m.gestes.map(async (geste) => {
    const c = fiche.clips[geste];
    if (!c) throw new Error(txt`animation « ${geste} » absente de ${m.src}`);
    const bmp = await createImageBitmap(await image(geste));
    c.canvas = document.createElement('canvas');
    c.canvas.width = bmp.width; c.canvas.height = bmp.height;
    const ctx = c.canvas.getContext('2d');
    if (!ctx) throw new Error(txt('mémoire graphique saturée (atlas refusé)'));
    ctx.drawImage(bmp, 0, 0);
    bmp.close?.();
    if (etoffe) {
      const image = ctx.getImageData(0, 0, c.canvas.width, c.canvas.height);
      rendreEtoffe(image.data, etoffe);
      ctx.putImageData(image, 0, 0);
    }
  }));
  // Les ombres portées : une seule image pour tous les gestes, chaque clip y a
  // sa place (`ombre`). Sans elles la troupe garde l'ovale des autres.
  if (fiche.ombre) {
    try {
      const bmp = await createImageBitmap(await image('ombre'));
      const c = document.createElement('canvas');
      c.width = bmp.width * ombreFois; c.height = bmp.height * ombreFois;
      c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
      bmp.close?.();
      fiche.ombre.canvas = c;
    } catch { fiche.ombre = null; }
  }
  return fiche;
}

/**
 * Retouche les couleurs d'une image (les teintures : js/teintures.js). `p` : ses
 * pixels, quatre octets chacun. Chaque règle vise une fenêtre de teinte, en degrés (elle peut passer
 * par 0 : [338, 14]), bornée par `satMin` (0,2), `lumMin` et `lumMax` ; dedans,
 * elle multiplie la saturation (`sat`, plafonnée ensuite à `satPlafond`) et la
 * luminosité (`lum`), tourne la teinte de `tourne` degrés ou la remplace
 * (`vers`). `fondu` : degrés sur lesquels l'effet s'éteint hors de la fenêtre
 * (6 ; 0 pour une teinte remplacée) — une peau dégradée vers l'or ne montre
 * pas de couture. Les règles se cumulent là où leurs fenêtres se touchent.
 * Pure : sert aux tests.
 */
export function retoucher(p, regles) {
  // Chaque règle, ses valeurs par défaut posées une fois, et ce qu'elle peut
  // toucher : la teinte d'une couleur tombe entre 0 et 60° ou 300 et 360°
  // quand son rouge domine, entre 60 et 180° quand c'est son vert, entre 180
  // et 300° quand c'est son bleu — une comparaison écarte donc, sans calcul,
  // les texels qu'aucune règle ne vise.
  let peutRouge = false, peutVert = false, peutBleu = false;
  const R = regles.map((regle) => {
    const [a, z] = regle.teinte, fondu = regle.fondu ?? (regle.vers === undefined ? 6 : 0);
    const de = a <= z ? Math.max(0, a - fondu) : a - fondu, jusqua = a <= z ? Math.min(360, z + fondu) : z + fondu;
    const touche = (x, y) => (a <= z ? !(y < de || x > jusqua) : y >= de || x <= jusqua);
    peutRouge = peutRouge || touche(0, 60) || touche(300, 360); peutVert = peutVert || touche(60, 180); peutBleu = peutBleu || touche(180, 300);
    return {
      a, z, fondu, satMin: regle.satMin ?? 0.2, lumMin: regle.lumMin ?? 0, lumMax: regle.lumMax ?? 1,
      sat: regle.sat ?? 1, lum: regle.lum ?? 1, plafond: regle.satPlafond ?? 1, tourne: regle.tourne || 0, vers: regle.vers === undefined ? -1 : regle.vers / 60,
    };
  });
  const canal = (a, b, t) => {
    if (t < 0) t += 6; else if (t >= 6) t -= 6;
    return t < 1 ? a + (b - a) * t : t < 3 ? b : t < 4 ? a + (b - a) * (4 - t) : a;
  };
  for (let o = 0; o < p.length; o += 4) {
    const r = p[o], g = p[o + 1], b = p[o + 2];
    const max = r > g ? (r > b ? r : b) : (g > b ? g : b);
    if (max === r ? !peutRouge : max === g ? !peutVert : !peutBleu) continue;
    const min = r < g ? (r < b ? r : b) : (g < b ? g : b);
    if (max === min) continue;   // un gris n'a pas de teinte
    const d = max - min, somme = max + min;
    const l = somme / 510, s = somme > 255 ? d / (510 - somme) : d / somme;
    // Teinte en sixièmes de tour (0 à 6), puis en degrés.
    let t = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    const deg = t * 60;
    let ks = 1, kl = 1, plafond = 1, touche = false;
    for (const regle of R) {
      if (s <= regle.satMin || l < regle.lumMin || l > regle.lumMax) continue;
      const { a, z, fondu } = regle;
      const dehors = a <= z ? (deg < a ? a - deg : deg > z ? deg - z : 0) : (deg >= a || deg <= z ? 0 : Math.min(a - deg, deg - z));
      if (dehors > 0 && dehors >= fondu) continue;
      // Plein effet dans la fenêtre ; il s'éteint sur ses bords, et vers les tons à peine colorés.
      const poids = (dehors ? 1 - dehors / fondu : 1) * Math.min(1, (s - regle.satMin) / 0.1);
      touche = true;
      if (regle.vers >= 0) t = regle.vers;
      else if (regle.tourne) t += (regle.tourne * poids) / 60;
      ks *= 1 + (regle.sat - 1) * poids;
      kl *= 1 + (regle.lum - 1) * poids;
      if (regle.plafond < 1) plafond = Math.min(plafond, 1 + (regle.plafond - 1) * poids);
    }
    if (!touche) continue;
    t = ((t % 6) + 6) % 6;
    const s2 = Math.min(plafond, s * ks), l2 = Math.min(1, l * kl);
    const q = l2 < 0.5 ? l2 * (1 + s2) : l2 + s2 - l2 * s2, m = 2 * l2 - q;
    p[o] = Math.round(canal(m, q, t + 2) * 255);
    p[o + 1] = Math.round(canal(m, q, t) * 255);
    p[o + 2] = Math.round(canal(m, q, t - 2) * 255);
  }
}
