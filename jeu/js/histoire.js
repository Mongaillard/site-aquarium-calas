// ---------------------------------------------------------------------------
// L'histoire : « La Nuit des huit feux ». Huit peuples, huit campagnes de trois missions.
//
// Chaque peuple garde un feu, et chaque feu tient une bête endormie. Une nuit
// d'hiver, tous s'éteignent à la fois : les bêtes se réveillent, et chacun
// accuse son voisin. Chaque campagne donne un morceau de la vérité ; les huit
// réunies, tout le monde est autour du même foyer (js/histoire-scenes.js).
//
// Ici, les RÈGLES des missions : ce sont des scénarios comme les autres
// (js/scenarios.js les joue), qui peuvent en plus :
//
//   civ      : imposer leur peuple ;  climat, carte : le sol et la taille de la carte ;
//   sansBase : commencer sans bâtiment ni ouvrier — on perd quand le héros tombe ;
//   heros    : `{ type, nom, vie, attaque, vitesse, lieu }` — une troupe qui a un nom ;
//              s'il tombe, il revient à sa base un peu plus tard (sans base, la mission est perdue) ;
//   troupes  : ce qui attend près du départ, en plus (ou à la place) de la base ;
//   lieux    : `{ nom: { vers, cote } }` — `vers`, de 0 (chez moi) à 1 (en face) ; `cote`,
//              l'écart de part et d'autre de la route, de -1 à 1 ; ou `{ pres, dx, dy }`, à
//              quelques cases d'un autre lieu ;
//   postes   : `{ lieu, troupes, batiments }` — ce que l'ennemi tient sur la route ;
//   garder   : `{ type, lieu }` — un bâtiment à moi ; s'il tombe, la mission est perdue ;
//   feux     : `{ lieu, allume, depuis, jusque }` — les foyers sacrés que l'on voit au sol :
//              allumés dès le départ (`allume`, jusqu'à l'étape `jusque`), ou à partir de
//              l'étape `depuis` ;
//   etapes   : deux ou trois, l'une après l'autre. Chacune a sa `consigne`, son `but`, et,
//              s'il en faut, ses `vagues`, son `chef`, ses `renforts` `{ troupes, lieu }` ;
//              ses heures se comptent depuis qu'elle a commencé.
//
// Les buts d'une étape, en plus de ceux de js/scenarios.js :
//   rejoindre : le héros arrive au `lieu` ;     prendre  : plus un ennemi autour du `lieu` ;
//   escorter  : `combien` troupes `qui` arrivent au `lieu` (perdue s'il en reste moins) ;
//   batir     : `combien` bâtiments `quoi` ;    survivre : tenir `pendant` tant de secondes ;
//   vaincre   : faire tomber le bâtiment principal de l'ordinateur.
// ---------------------------------------------------------------------------

/** Une vague : `a` secondes après le début de l'étape, ce qui entre, par quelle porte (0 : en face) ou à quel lieu. */
const vague = (a, troupes, ou = 0) => (typeof ou === 'string' ? { a, troupes, lieu: ou } : { a, troupes, porte: ou });
/** Un format d'histoire : pas de chrono, un bâtiment principal entier, et de la place pour l'armée. */
const format = (plus = {}) => ({ timeLimit: 0, townCenterHp: 1, popMax: 45, popStart: 36, ...plus });
/** Ce qu'une mission a d'ordinaire : une petite carte, personne qui bâtisse en face, le temps pour palmarès. */
const COMMUN = { base: 'escarmouche', adversaire: 'aucun', record: 'temps' };
/** Les trois étoiles : réussir, puis deux façons de bien faire. */
const etoiles = (...plus) => [{ genre: 'victoire' }, ...plus];
const VITE = (sous) => ({ genre: 'temps', sous });
const PERTES = (sous) => ({ genre: 'pertes', sous });
const HEROS = { genre: 'heros', part: 50 };     // (sans base : il n'a qu'une vie)
const DEBOUT = { genre: 'debout' };
const CENTRE = { genre: 'centre', part: 50 };

export const MISSIONS = {
  // =====================================================================================
  // I. Les Atlantes — « La mer sans phare »
  // =====================================================================================
  atlPhare: {
    ...COMMUN, id: 'atlPhare', nom: 'Le phare éteint', icone: 'tower', chapitre: 'atlante', civ: 'atlante', civAdverse: 'orque', graine: 20270101,
    resume: 'Conduis Théron jusqu’au phare, puis tiens bon contre les Gorvaks.',
    format: format(),
    heros: { type: 'champion', nom: 'Théron', vie: 340, attaque: 14 },
    troupes: { militia: 2 },
    lieux: { phare: { vers: 0.45, cote: 0.55 } },
    feux: [{ lieu: 'phare' }],
    postes: [{ lieu: 'phare', troupes: { militia: 2 } }],
    etapes: [
      { consigne: 'Conduis Théron jusqu’au phare éteint.', but: { genre: 'rejoindre', lieu: 'phare' } },
      {
        consigne: 'Les Gorvaks arrivent : repousse leurs quatre vagues.', but: { genre: 'tenir' },
        renforts: { troupes: { priest: 1, spearman: 2 } },
        vagues: [vague(30, { militia: 3 }), vague(80, { militia: 2, archer: 2 }), vague(135, { scout: 3, militia: 2 }), vague(195, { champion: 2, militia: 3, archer: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(8), DEBOUT),
  },
  atlMarais: {
    ...COMMUN, id: 'atlMarais', nom: 'Ceux du marais', icone: 'attaquer', chapitre: 'atlante', civ: 'atlante', civAdverse: 'orque', graine: 20270102,
    resume: 'Délivre les pêcheurs prisonniers, puis rase le camp des Gorvaks.',
    format: format(),
    heros: { type: 'champion', nom: 'Théron', vie: 340, attaque: 14 },
    troupes: { spearman: 2, archer: 2 },
    lieux: { cages: { vers: 0.5, cote: -0.5 } },
    postes: [{ lieu: 'cages', troupes: { militia: 2, frondeur: 2 } }],
    camp: { batiments: ['temple', 'barracks', 'tower'], garde: { militia: 3, archer: 3 }, vie: 50 },
    etapes: [
      { consigne: 'Délivre les pêcheurs : chasse leurs gardiens.', but: { genre: 'prendre', lieu: 'cages' } },
      {
        consigne: 'Rase les trois bâtiments du camp gorvak.', but: { genre: 'raser' }, maraudeurs: true,
        renforts: { troupes: { villager: 3, archer: 3 }, lieu: 'cages' },
        vagues: [vague(90, { militia: 3 }), vague(190, { scout: 3 }), vague(300, { militia: 3, archer: 2 }), vague(420, { knight: 3 })],
      },
    ],
    etoiles: etoiles(PERTES(14), VITE(540)),
  },
  atlHydre: {
    ...COMMUN, id: 'atlHydre', nom: 'Le chant de l’Hydre', icone: 'hydra', chapitre: 'atlante', civ: 'atlante', civAdverse: 'atlante', graine: 20270103,
    resume: 'L’Hydre se réveille et son chant ensorcelle les marins. Bâtis deux tours, puis abats-la.',
    format: format({ resources: { food: 1500, wood: 1500, gold: 900 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'champion', nom: 'Théron', vie: 380, attaque: 15 },
    troupes: { priest: 1 },
    etapes: [
      { consigne: 'Bâtis deux tours de guet avant que l’Hydre n’arrive.', but: { genre: 'batir', quoi: 'tower', combien: 2 }, maraudeurs: true, vagues: [vague(70, { militia: 2 }), vague(140, { militia: 2, archer: 1 }), vague(230, { militia: 3, archer: 2 })] },
      {
        consigne: 'Abats l’Hydre.', but: { genre: 'abattre' }, maraudeurs: true,
        chef: { type: 'hydra', vie: 1700, a: 25, duPeuple: true, phases: [{ sous: 60, appelle: { militia: 3 }, annonce: 'renforts' }, { sous: 25, def: { attackSpeed: 1.6, speed: 1.1 }, annonce: 'rage' }] },
        vagues: [vague(110, { militia: 3 }), vague(210, { spearman: 3, archer: 2 })],
      },
    ],
    etoiles: etoiles(CENTRE, DEBOUT),
  },

  // =====================================================================================
  // II. Les Solariens — « Le jour sans midi »
  // =====================================================================================
  solTombeaux: {
    ...COMMUN, id: 'solTombeaux', nom: 'Les tombeaux ouverts', icone: 'food', chapitre: 'solarien', civ: 'solarien', civAdverse: 'mort', climat: 'desert', graine: 20270201,
    resume: 'Remplis les greniers avant la nuit, puis tiens bon face aux morts.',
    base: 'express', format: format({ resources: { food: 350, wood: 500, gold: 300 }, batimentsDeDepart: ['barracks'] }), carte: 'tiny',
    heros: { type: 'archer', nom: 'Ankhès', vie: 200, attaque: 12 },
    troupes: { spearman: 2 },
    etapes: [
      { consigne: 'Récolte 400 de nourriture avant la nuit.', but: { genre: 'recolter', quoi: 'food', combien: 400, avant: 300 }, maraudeurs: true, vagues: [vague(120, { militia: 2 })] },
      {
        consigne: 'La nuit tombe : repousse les trois vagues de squelettes.', but: { genre: 'tenir' },
        renforts: { troupes: { militia: 3, archer: 2 } },
        vagues: [vague(35, { militia: 4 }), vague(95, { militia: 3, archer: 2 }, 0), vague(165, { spearman: 3, militia: 3, archer: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(8), CENTRE),
  },
  solCaravane: {
    ...COMMUN, id: 'solCaravane', nom: 'La caravane', icone: 'ouvriers', chapitre: 'solarien', civ: 'solarien', civAdverse: 'mort', climat: 'desert', graine: 20270202, sansBase: true, carte: 'small',
    resume: 'Sans murs ni base, conduis les fellahs jusqu’à l’oasis.',
    format: format(),
    heros: { type: 'champion', nom: 'Hori', vie: 380, attaque: 15 },
    troupes: { villager: 5, spearman: 3, archer: 4, priest: 1 },
    lieux: { ruines: { vers: 0.25, cote: -0.1 }, puits: { vers: 0.5, cote: -0.4 }, defile: { vers: 0.75, cote: 0.2 }, oasis: { vers: 0.95, cote: 0.1 } },
    postes: [{ lieu: 'ruines', troupes: { militia: 2 } }, { lieu: 'defile', troupes: { spearman: 2, archer: 2 } }, { lieu: 'puits', troupes: { militia: 3, archer: 1 } }, { lieu: 'oasis', troupes: { spearman: 2, archer: 2 } }],
    etapes: [
      { consigne: 'Conduis trois fellahs au moins jusqu’au vieux puits.', but: { genre: 'escorter', qui: 'villager', combien: 3, lieu: 'puits' } },
      {
        consigne: 'On vous suit ! Conduis les fellahs jusqu’à l’oasis.', but: { genre: 'escorter', qui: 'villager', combien: 3, lieu: 'oasis' }, maraudeurs: true,
        renforts: { troupes: { horseArcher: 2 }, lieu: 'puits' },
        vagues: [vague(20, { scout: 3 }, 'moi'), vague(60, { militia: 4 }, 'ruines'), vague(110, { scout: 2, militia: 3 }, 'ruines')],
      },
    ],
    etoiles: etoiles(PERTES(5), HEROS),
  },
  solSphinx: {
    ...COMMUN, id: 'solSphinx', nom: 'Le Sphinx se lève', icone: 'hydra', chapitre: 'solarien', civ: 'solarien', civAdverse: 'mort', climat: 'desert', graine: 20270203,
    resume: 'Tiens deux minutes, le temps que le Sphinx s’éveille. Puis marche sur la Nécropole.',
    format: format({ resources: { food: 1400, wood: 1300, gold: 800 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'archer', nom: 'Ankhès', vie: 240, attaque: 13 },
    troupes: { champion: 1, priest: 1 },
    camp: { batiments: ['towncenter', 'barracks', 'tower'], garde: { spearman: 3, archer: 3 }, vie: 50 },
    etapes: [
      { consigne: 'Tiens deux minutes : le Sphinx s’éveille.', but: { genre: 'survivre', pendant: 120 }, maraudeurs: true, vagues: [vague(30, { militia: 3 }), vague(70, { militia: 3, archer: 2 })] },
      {
        consigne: 'Le Sphinx marche avec toi : fais tomber la Nécropole.', but: { genre: 'vaincre' }, maraudeurs: true,
        renforts: { troupes: { hydra: 1 } },
        vagues: [vague(60, { militia: 4 }), vague(150, { spearman: 3, archer: 3 }), vague(260, { knight: 3 }), vague(380, { champion: 3, archer: 2 })],
      },
    ],
    etoiles: etoiles(VITE(600), PERTES(14)),
  },

  // =====================================================================================
  // III. Les Gorvaks — « Pas nous ! »
  // =====================================================================================
  gorCasserole: {
    ...COMMUN, id: 'gorCasserole', nom: 'Une casserole sur la tête', icone: 'frondeur', chapitre: 'orque', civ: 'orque', civAdverse: 'atlante', graine: 20270301,
    resume: 'Fifrelin a tout vu : il doit prévenir Grokk avant l’attaque des Atlantes.',
    format: format(),
    heros: { type: 'frondeur', nom: 'Fifrelin', vie: 170, attaque: 9, vitesse: 1.5 },
    lieux: { guet: { vers: 0.5, cote: -0.6 } },
    postes: [{ lieu: 'guet', troupes: { scout: 1 } }],
    troupes: { militia: 2 },
    etapes: [
      { consigne: 'Conduis Fifrelin jusqu’au rocher de Grokk.', but: { genre: 'rejoindre', lieu: 'guet' } },
      {
        consigne: 'Les Atlantes débarquent : repousse leurs quatre vagues.', but: { genre: 'tenir' },
        renforts: { troupes: { champion: 1, militia: 2, archer: 2 }, lieu: 'guet' },
        vagues: [vague(35, { militia: 3 }), vague(85, { spearman: 2, archer: 2 }), vague(140, { militia: 4, archer: 1 }), vague(200, { champion: 2, spearman: 2, archer: 3 })],
      },
    ],
    etoiles: etoiles(PERTES(12), DEBOUT),
  },
  gorPillage: {
    ...COMMUN, id: 'gorPillage', nom: 'Le grand pillage', icone: 'gold', chapitre: 'orque', civ: 'orque', civAdverse: 'atlante', graine: 20270302,
    resume: 'Les réserves des Atlantes sont mal gardées. Casse tout avant que l’armée ne revienne.',
    format: format({ batimentsDeDepart: ['barracks', 'stable'] }),
    heros: { type: 'champion', nom: 'Grokk', vie: 360, attaque: 15 },
    troupes: { militia: 4, scout: 2 },
    lieux: { moulin: { vers: 0.5, cote: 0.55 } },
    postes: [{ lieu: 'moulin', troupes: { spearman: 3, archer: 2 } }],
    camp: { batiments: ['mill', 'house', 'lumbercamp', 'miningcamp', 'house'], garde: { spearman: 4, archer: 3 }, vie: 45 },
    etapes: [
      { consigne: 'Chasse les gardes du moulin.', but: { genre: 'prendre', lieu: 'moulin' } },
      {
        consigne: 'Casse leurs cinq réserves avant le retour de l’armée.', but: { genre: 'raser', avant: 420 }, maraudeurs: true,
        renforts: { troupes: { scout: 2, militia: 2 }, lieu: 'moulin' },
        vagues: [vague(120, { militia: 3 }), vague(230, { spearman: 3, archer: 2 }), vague(330, { knight: 3 })],
      },
    ],
    etoiles: etoiles(VITE(360), PERTES(12)),
  },
  gorTroll: {
    ...COMMUN, id: 'gorTroll', nom: 'Le Troll a faim', icone: 'hydra', chapitre: 'orque', civ: 'orque', civAdverse: 'boreen', climat: 'toundra', graine: 20270303,
    resume: 'Nourris le Troll des marais avant qu’il ne vous mange. Puis lâche-le sur les Boréens.',
    base: 'express', carte: 'tiny', format: format({ resources: { food: 400, wood: 700, gold: 500 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'champion', nom: 'Grokk', vie: 380, attaque: 15 },
    troupes: { priest: 1, militia: 2 },
    etapes: [
      { consigne: 'Récolte 400 de nourriture pour le Troll.', but: { genre: 'recolter', quoi: 'food', combien: 400, avant: 330 }, maraudeurs: true, vagues: [vague(100, { militia: 2 }), vague(210, { militia: 2, archer: 1 })] },
      {
        consigne: 'Le Troll est repu : bats Hakon, le chef des Boréens.', but: { genre: 'abattre' }, maraudeurs: true,
        renforts: { troupes: { hydra: 1 } },
        chef: { type: 'champion', nom: 'Hakon', vie: 1300, a: 60, def: { attack: 16 }, phases: [{ sous: 65, appelle: { spearman: 2, archer: 2 }, annonce: 'renforts' }, { sous: 30, appelle: { champion: 2 }, annonce: 'renforts' }] },
        vagues: [vague(35, { militia: 4 }), vague(120, { knight: 2, archer: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(10), CENTRE),
  },

  // =====================================================================================
  // IV. Les Boréens — « L'hiver qui ne finit pas »
  // =====================================================================================
  borBois: {
    ...COMMUN, id: 'borBois', nom: 'Le bois mort', icone: 'wood', chapitre: 'boreen', civ: 'boreen', civAdverse: 'samourai', climat: 'neige', graine: 20270401,
    resume: 'Rentre assez de bois pour passer la nuit, malgré les voleurs masqués.',
    base: 'express', carte: 'tiny', format: format({ resources: { food: 600, wood: 250, gold: 350 }, batimentsDeDepart: ['barracks'] }),
    heros: { type: 'archer', nom: 'Sigrid', vie: 200, attaque: 12 },
    troupes: { militia: 2 },
    etapes: [
      { consigne: 'Récolte 500 de bois avant la tempête.', but: { genre: 'recolter', quoi: 'wood', combien: 500, avant: 360 }, maraudeurs: true, vagues: [vague(90, { frondeur: 2 }), vague(190, { frondeur: 2, militia: 1 })] },
      {
        consigne: 'Ils veulent le bois : repousse leurs trois vagues.', but: { genre: 'tenir' },
        renforts: { troupes: { champion: 1, spearman: 2, archer: 2 } },
        vagues: [vague(30, { militia: 3, frondeur: 1 }), vague(90, { spearman: 3, archer: 2 }), vague(160, { knight: 2, militia: 3, archer: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(8), DEBOUT),
  },
  borGeant: {
    ...COMMUN, id: 'borGeant', nom: 'Le Géant marche', icone: 'hydra', chapitre: 'boreen', civ: 'boreen', civAdverse: 'boreen', climat: 'neige', graine: 20270402,
    resume: 'Va voir le Cercle de Givre. Puis arrête ce qui en est sorti.',
    format: format({ resources: { food: 1500, wood: 1400, gold: 800 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'archer', nom: 'Sigrid', vie: 220, attaque: 13 },
    troupes: { spearman: 2 },
    lieux: { cercle: { vers: 0.5, cote: 0.5 } },
    feux: [{ lieu: 'cercle' }],
    postes: [{ lieu: 'cercle', troupes: { militia: 2, spearman: 1 } }],
    etapes: [
      { consigne: 'Conduis Sigrid jusqu’au Cercle de Givre.', but: { genre: 'rejoindre', lieu: 'cercle' } },
      {
        consigne: 'Le Géant de givre descend : abats-le.', but: { genre: 'abattre' }, maraudeurs: true,
        renforts: { troupes: { champion: 1, priest: 1, archer: 2 } },
        chef: { type: 'hydra', vie: 1900, a: 70, duPeuple: true, phases: [{ sous: 65, appelle: { militia: 3 }, annonce: 'renforts' }, { sous: 30, def: { attackSpeed: 1.6, speed: 1.1 }, annonce: 'rage' }] },
        vagues: [vague(40, { militia: 3 }), vague(150, { spearman: 2, archer: 2 })],
      },
    ],
    etoiles: etoiles(CENTRE, PERTES(30)),
  },
  borTraversee: {
    ...COMMUN, id: 'borTraversee', nom: 'La traversée', icone: 'trireme', chapitre: 'boreen', civ: 'boreen', civAdverse: 'samourai', graine: 20270403, sansBase: true,
    resume: 'Débarque chez les Kazéens avec Hakon, prends la plage et rase le camp des voleurs.',
    format: format(),
    heros: { type: 'champion', nom: 'Hakon', vie: 440, attaque: 17 },
    troupes: { militia: 4, spearman: 3, archer: 4, priest: 1 },
    lieux: { plage: { vers: 0.45, cote: 0.45 } },
    postes: [{ lieu: 'plage', troupes: { spearman: 3, archer: 3 } }],
    camp: { batiments: ['barracks', 'house', 'tower'], garde: { militia: 4, archer: 3 }, vie: 45 },
    etapes: [
      { consigne: 'Chasse les guetteurs de la plage.', but: { genre: 'prendre', lieu: 'plage' } },
      {
        consigne: 'Rase les trois bâtiments du camp des voleurs.', but: { genre: 'raser' }, maraudeurs: true,
        renforts: { troupes: { champion: 2, archer: 3, ram: 1 }, lieu: 'plage' },
        vagues: [vague(60, { militia: 3 }), vague(160, { frondeur: 3, spearman: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(10), HEROS),
  },

  // =====================================================================================
  // V. Les Kazéens — « Le premier coup »
  // =====================================================================================
  kazVoiles: {
    ...COMMUN, id: 'kazVoiles', nom: 'Les voiles noires', icone: 'mur', chapitre: 'samourai', civ: 'samourai', civAdverse: 'boreen', graine: 20270501,
    resume: 'Dresse une pagode de guet, puis tiens la côte face aux Boréens.',
    format: format({ batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'champion', nom: 'Torao', vie: 380, attaque: 16 },
    troupes: { spearman: 2, archer: 2 },
    etapes: [
      { consigne: 'Bâtis une pagode de guet avant le débarquement.', but: { genre: 'batir', quoi: 'tower', combien: 1 }, maraudeurs: true, vagues: [vague(110, { militia: 2 }), vague(200, { militia: 3 })] },
      {
        consigne: 'Ils débarquent : repousse leurs cinq vagues.', but: { genre: 'tenir' },
        vagues: [vague(25, { militia: 3 }), vague(75, { spearman: 2, archer: 2 }), vague(130, { militia: 4, archer: 2 }), vague(190, { scout: 4, spearman: 2 }), vague(255, { champion: 3, archer: 3 })],
      },
    ],
    etoiles: etoiles(CENTRE, PERTES(12)),
  },
  kazNinja: {
    ...COMMUN, id: 'kazNinja', nom: 'La nuit du ninja', icone: 'frondeur', chapitre: 'samourai', civ: 'samourai', civAdverse: 'boreen', climat: 'neige', graine: 20270502, sansBase: true, carte: 'small',
    resume: 'Ren et ses ninjas se glissent chez les Boréens. Trouve la lettre, et reviens vivant.',
    format: format(),
    heros: { type: 'frondeur', nom: 'Ren', vie: 260, attaque: 14, vitesse: 1.45 },
    troupes: { frondeur: 4, scout: 1 },
    lieux: { tente: { vers: 0.85, cote: -0.3 }, sentier: { vers: 0.4, cote: 0.05 }, col: { vers: 0.65, cote: 0.15 }, crique: { vers: 0.15, cote: 0.55 } },
    postes: [{ lieu: 'sentier', troupes: { militia: 3, archer: 2 } }, { lieu: 'col', troupes: { spearman: 2, archer: 2 } }, { lieu: 'tente', troupes: { militia: 2, spearman: 1 }, batiments: ['house'] }],
    etapes: [
      { consigne: 'Conduis Ren jusqu’à la tente du chef. Évite le sentier gardé.', but: { genre: 'rejoindre', lieu: 'tente', rayon: 3 } },
      {
        consigne: 'L’alerte est donnée : ramène Ren jusqu’à la crique.', but: { genre: 'rejoindre', lieu: 'crique', rayon: 3 }, maraudeurs: true,
        vagues: [vague(6, { scout: 2 }, 'face'), vague(30, { scout: 3 }, 'face'), vague(70, { knight: 2 }, 'face')],
      },
    ],
    etoiles: etoiles(HEROS, VITE(300)),
  },
  kazDuel: {
    ...COMMUN, id: 'kazDuel', nom: 'Duel sous les cerisiers', icone: 'champion', chapitre: 'samourai', civ: 'samourai', civAdverse: 'samourai', graine: 20270503,
    resume: 'Le traître s’appelle Daigo. Reprends-lui le pont, puis affronte-le.',
    format: format({ resources: { food: 1400, wood: 1200, gold: 800 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'champion', nom: 'Torao', vie: 420, attaque: 17 },
    troupes: { militia: 2, archer: 2 },
    lieux: { pont: { vers: 0.55, cote: 0 } },
    postes: [{ lieu: 'pont', troupes: { spearman: 3, archer: 2 } }],
    etapes: [
      { consigne: 'Reprends le pont aux hommes de Daigo.', but: { genre: 'prendre', lieu: 'pont' }, maraudeurs: true, vagues: [vague(100, { militia: 3 }), vague(220, { militia: 3, archer: 2 })] },
      {
        consigne: 'Daigo arrive : bats-le.', but: { genre: 'abattre' }, maraudeurs: true,
        renforts: { troupes: { frondeur: 2, priest: 1, champion: 1 } },
        chef: { type: 'champion', nom: 'Daigo', vie: 1500, a: 30, def: { attack: 18 }, phases: [{ sous: 70, appelle: { militia: 3 }, annonce: 'renforts' }, { sous: 35, appelle: { frondeur: 3 }, def: { attackSpeed: 1.5, speed: 1.15 }, annonce: 'rage' }] },
        vagues: [vague(60, { militia: 2, archer: 2 }), vague(150, { knight: 3 })],
      },
    ],
    etoiles: etoiles(DEBOUT, PERTES(12)),
  },

  // =====================================================================================
  // VI. Les Océlans — « Le dernier feu »
  // =====================================================================================
  oceEtoiles: {
    ...COMMUN, id: 'oceEtoiles', nom: 'Des étoiles dans les arbres', icone: 'archer', chapitre: 'ocelan', civ: 'ocelan', civAdverse: 'mage', climat: 'tropiques', graine: 20270601, sansBase: true, carte: 'small',
    resume: 'Des lueurs bleues rôdent dans la jungle. Suis-les avec Itzel.',
    format: format(),
    heros: { type: 'archer', nom: 'Itzel', vie: 240, attaque: 13, vitesse: 1.2 },
    troupes: { militia: 4, archer: 3 },
    lieux: { ruisseau: { vers: 0.35, cote: 0.55 }, racines: { vers: 0.65, cote: -0.5 }, clairiere: { vers: 0.95, cote: 0 } },
    postes: [{ lieu: 'ruisseau', troupes: { militia: 2, frondeur: 1 } }, { lieu: 'racines', troupes: { spearman: 3, frondeur: 2 } }, { lieu: 'clairiere', troupes: { militia: 3, archer: 3, champion: 1 } }],
    etapes: [
      { consigne: 'Chasse les étrangers du ruisseau.', but: { genre: 'prendre', lieu: 'ruisseau' } },
      { consigne: 'Une autre lueur, sous les grandes racines : chasse-les.', but: { genre: 'prendre', lieu: 'racines' }, renforts: { troupes: { frondeur: 1, archer: 1 } } },
      { consigne: 'Ils se regroupent dans la clairière : chasse-les tous.', but: { genre: 'prendre', lieu: 'clairiere' }, renforts: { troupes: { scout: 2, militia: 1 } } },
    ],
    etoiles: etoiles(PERTES(6), HEROS),
  },
  oceJungle: {
    ...COMMUN, id: 'oceJungle', nom: 'La jungle avance', icone: 'temple', chapitre: 'ocelan', civ: 'ocelan', civAdverse: 'mage', climat: 'tropiques', graine: 20270602,
    resume: 'Le dernier feu brûle dans le temple. Ne laisse pas les Astréens l’approcher.',
    format: format({ batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'archer', nom: 'Itzel', vie: 240, attaque: 13, vitesse: 1.2 },
    troupes: { militia: 2, frondeur: 1 },
    lieux: { temple: { vers: 0.26, cote: 0.15 }, foyer: { pres: 'temple', dy: 4 } },
    garder: { type: 'temple', lieu: 'temple' },
    feux: [{ lieu: 'foyer', allume: true }],
    etapes: [
      {
        consigne: 'Protège le temple : repousse les cinq vagues.', but: { genre: 'tenir' },
        vagues: [vague(45, { militia: 3 }), vague(100, { spearman: 2, archer: 2 }), vague(160, { militia: 3, archer: 2 }), vague(225, { scout: 3, frondeur: 3 }), vague(295, { champion: 2, militia: 3, archer: 3 })],
      },
    ],
    etoiles: etoiles(PERTES(12), DEBOUT),
  },
  oceSerpent: {
    ...COMMUN, id: 'oceSerpent', nom: 'Le vol du serpent', icone: 'hydra', chapitre: 'ocelan', civ: 'ocelan', civAdverse: 'mage', climat: 'tropiques', graine: 20270603,
    resume: 'Le feu a été volé. Réveille le Serpent à plumes et rattrape les voleurs.',
    format: format({ resources: { food: 1300, wood: 1200, gold: 800 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'archer', nom: 'Itzel', vie: 250, attaque: 14, vitesse: 1.2 },
    troupes: { militia: 2, scout: 1 },
    lieux: { nid: { vers: 0.45, cote: -0.5 } },
    feux: [{ lieu: 'nid' }],
    postes: [{ lieu: 'nid', troupes: { militia: 2, archer: 1 } }],
    camp: { batiments: ['temple', 'archery', 'tower'], garde: { militia: 3, archer: 3 }, vie: 50 },
    etapes: [
      { consigne: 'Conduis Itzel jusqu’au nid du Serpent.', but: { genre: 'rejoindre', lieu: 'nid' } },
      {
        consigne: 'Avec le Serpent, rase les trois bâtiments du camp astréen.', but: { genre: 'raser' }, maraudeurs: true,
        renforts: { troupes: { hydra: 1, militia: 2 }, lieu: 'nid' },
        vagues: [vague(60, { militia: 3 }), vague(150, { spearman: 2, archer: 2 }), vague(260, { knight: 3 }), vague(380, { champion: 2, archer: 3 })],
      },
    ],
    etoiles: etoiles(VITE(540), PERTES(12)),
  },

  // =====================================================================================
  // VII. Les Sans-Repos — « Laissez-nous dormir »
  // =====================================================================================
  morReveil: {
    ...COMMUN, id: 'morReveil', nom: 'Mal réveillé', icone: 'priest', chapitre: 'mort', civ: 'mort', civAdverse: 'solarien', climat: 'desert', graine: 20270701, sansBase: true, carte: 'small',
    resume: 'Morven est seul, ou presque : il relève des squelettes en chemin. Ramène-le à sa crypte.',
    format: format(),
    heros: { type: 'priest', nom: 'Morven', vie: 220, attaque: 0 },
    troupes: { militia: 4 },
    lieux: { stele: { vers: 0.4, cote: 0.5 }, crypte: { vers: 0.9, cote: -0.1 } },
    postes: [{ lieu: 'stele', troupes: { militia: 2, spearman: 1 } }, { lieu: 'crypte', troupes: { militia: 3, spearman: 2, archer: 2 } }],
    etapes: [
      { consigne: 'Chasse les pilleurs de la vieille stèle.', but: { genre: 'prendre', lieu: 'stele' } },
      {
        consigne: 'Chasse les pilleurs de la crypte de Morven.', but: { genre: 'prendre', lieu: 'crypte' }, maraudeurs: true,
        renforts: { troupes: { champion: 1, frondeur: 2, archer: 2 }, lieu: 'stele' },
        vagues: [vague(45, { scout: 2 })],
      },
    ],
    etoiles: etoiles(HEROS, VITE(360)),
  },
  morPont: {
    ...COMMUN, id: 'morPont', nom: 'Le pont des vivants', icone: 'pavoisier', chapitre: 'mort', civ: 'mort', civAdverse: 'solarien', graine: 20270702, sansBase: true, carte: 'small',
    resume: 'Quatre cercueils à porter en terre tranquille, à travers le pays des vivants.',
    format: format(),
    heros: { type: 'champion', nom: 'Aubrac', vie: 420, attaque: 16 },
    troupes: { pavoisier: 4, militia: 3, archer: 3, priest: 1 },
    lieux: { bois: { vers: 0.25, cote: 0.05 }, butte: { vers: 0.7, cote: 0 }, gue: { vers: 0.45, cote: 0.4 }, colline: { vers: 0.95, cote: -0.1 } },
    postes: [{ lieu: 'bois', troupes: { militia: 2 } }, { lieu: 'butte', troupes: { spearman: 2, archer: 2 } }, { lieu: 'gue', troupes: { spearman: 2, archer: 2 } }, { lieu: 'colline', troupes: { militia: 3, archer: 1 } }],
    etapes: [
      { consigne: 'Conduis deux porte-cercueils au moins jusqu’au gué.', but: { genre: 'escorter', qui: 'pavoisier', combien: 2, lieu: 'gue' } },
      {
        consigne: 'Conduis les porte-cercueils jusqu’à la colline.', but: { genre: 'escorter', qui: 'pavoisier', combien: 2, lieu: 'colline' }, maraudeurs: true,
        renforts: { troupes: { frondeur: 2, militia: 2 }, lieu: 'gue' },
        vagues: [vague(25, { militia: 3 }, 'moi'), vague(75, { scout: 3 }, 'moi')],
      },
    ],
    etoiles: etoiles(PERTES(6), HEROS),
  },
  morTour: {
    ...COMMUN, id: 'morTour', nom: 'Aux portes de la tour', icone: 'tower', chapitre: 'mort', civ: 'mort', civAdverse: 'mage', climat: 'toundra', graine: 20270703,
    resume: 'Tous les fils de lumière mènent à une tour. Va demander des comptes aux Astréens.',
    format: format({ resources: { food: 1400, wood: 1300, gold: 900 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'priest', nom: 'Morven', vie: 260, attaque: 0 },
    troupes: { champion: 2, militia: 3 },
    lieux: { avant: { vers: 0.5, cote: 0.45 } },
    postes: [{ lieu: 'avant', troupes: { militia: 2, archer: 2 } }],
    camp: { batiments: ['tower', 'barracks', 'archery', 'tower'], garde: { spearman: 3, archer: 3, champion: 1 }, vie: 50 },
    etapes: [
      { consigne: 'Chasse l’avant-poste des Astréens.', but: { genre: 'prendre', lieu: 'avant' }, maraudeurs: true, vagues: [vague(110, { militia: 3 })] },
      {
        consigne: 'Rase les quatre bâtiments qui gardent la tour.', but: { genre: 'raser' }, maraudeurs: true,
        renforts: { troupes: { ram: 1, frondeur: 2 }, lieu: 'avant' },
        vagues: [vague(70, { militia: 3 }), vague(170, { archer: 3, frondeur: 2 }), vague(290, { knight: 3 }), vague(420, { champion: 2, archer: 3 })],
      },
    ],
    etoiles: etoiles(VITE(600), PERTES(16)),
  },

  // =====================================================================================
  // VIII. Les Astréens — « La neuvième étoile »
  // =====================================================================================
  astEleve: {
    ...COMMUN, id: 'astEleve', nom: 'L’élève qui posait des questions', icone: 'frondeur', chapitre: 'mage', civ: 'mage', civAdverse: 'mage', climat: 'toundra', graine: 20270801, sansBase: true, carte: 'small',
    resume: 'Mira a compris ce que fait la tour. Il faut fuir, et réveiller un vieux golem.',
    format: format(),
    heros: { type: 'frondeur', nom: 'Mira', vie: 210, attaque: 12, vitesse: 1.35 },
    troupes: { frondeur: 2, archer: 1 },
    lieux: { atelier: { vers: 0.42, cote: -0.5 }, ravin: { vers: 0.68, cote: -0.15 }, lisiere: { vers: 0.95, cote: 0.15 } },
    postes: [{ lieu: 'atelier', troupes: { militia: 2 } }, { lieu: 'ravin', troupes: { militia: 2, archer: 2 } }, { lieu: 'lisiere', troupes: { militia: 2, spearman: 2, archer: 2 } }],
    etapes: [
      { consigne: 'Conduis Mira jusqu’à l’atelier abandonné.', but: { genre: 'rejoindre', lieu: 'atelier' } },
      {
        consigne: 'Avec le golem, ouvre-toi un chemin jusqu’à la lisière.', but: { genre: 'rejoindre', lieu: 'lisiere' }, maraudeurs: true,
        renforts: { troupes: { champion: 2, archer: 2 }, lieu: 'atelier' },
        vagues: [vague(15, { militia: 3 }, 'moi'), vague(60, { scout: 3 }, 'moi')],
      },
    ],
    etoiles: etoiles(HEROS, PERTES(4)),
  },
  astTour: {
    ...COMMUN, id: 'astTour', nom: 'La tour assiégée', icone: 'mur', chapitre: 'mage', civ: 'mage', civAdverse: 'orque', climat: 'toundra', graine: 20270802,
    resume: 'Tous les peuples en colère marchent sur la tour. Si le Sanctuaire tombe, l’étoile tombe aussi.',
    format: format({ resources: { food: 1300, wood: 1200, gold: 800 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'frondeur', nom: 'Mira', vie: 230, attaque: 13, vitesse: 1.2 },
    troupes: { champion: 1, archer: 2, priest: 1 },
    lieux: { sanctuaire: { vers: 0.26, cote: -0.15 } },
    garder: { type: 'temple', lieu: 'sanctuaire' },
    etapes: [
      { consigne: 'Bâtis une Tour de l’Œil avant l’assaut.', but: { genre: 'batir', quoi: 'tower', combien: 1 }, maraudeurs: true, vagues: [vague(120, { militia: 3 })] },
      {
        consigne: 'Protège le Sanctuaire : repousse les cinq vagues.', but: { genre: 'tenir' },
        renforts: { troupes: { militia: 2 } },
        vagues: [vague(30, { militia: 3 }), vague(85, { scout: 3, archer: 2 }), vague(145, { militia: 4, frondeur: 2 }), vague(210, { spearman: 3, archer: 3, ram: 1 }), vague(285, { champion: 3, knight: 2, archer: 2 })],
      },
    ],
    etoiles: etoiles(PERTES(14), CENTRE),
  },
  astEtoile: {
    ...COMMUN, id: 'astEtoile', nom: 'La neuvième étoile', icone: 'etoile', chapitre: 'mage', civ: 'mage', civAdverse: 'mage', climat: 'neige', graine: 20270803,
    resume: 'Rends leur feu aux huit peuples, et affronte ce qui tombe du ciel.',
    format: format({ resources: { food: 1600, wood: 1400, gold: 1000 }, batimentsDeDepart: ['barracks', 'archery'] }),
    heros: { type: 'frondeur', nom: 'Mira', vie: 260, attaque: 14, vitesse: 1.2 },
    troupes: { champion: 1, archer: 2, priest: 1 },
    lieux: { foyer: { vers: 0.3, cote: 0.2 } },
    feux: [{ lieu: 'foyer', depuis: 1 }],
    etapes: [
      {
        consigne: 'Tiens trois minutes, le temps de rallumer les huit feux.', but: { genre: 'survivre', pendant: 180 }, maraudeurs: true,
        vagues: [vague(25, { militia: 3 }), vague(70, { militia: 3, archer: 2 }), vague(120, { spearman: 3, archer: 2 })],
      },
      {
        consigne: 'L’étoile est tombée : abats le Dragon.', but: { genre: 'abattre' }, maraudeurs: true,
        renforts: { troupes: { champion: 2, militia: 3, archer: 3 } },
        chef: {
          type: 'hydra', vie: 2600, a: 20, duPeuple: true,
          phases: [{ sous: 75, appelle: { militia: 3 }, annonce: 'renforts' }, { sous: 45, appelle: { archer: 3 }, annonce: 'renforts' }, { sous: 20, def: { attackSpeed: 1.7, speed: 1.1 }, annonce: 'rage' }],
        },
        vagues: [vague(100, { militia: 3 }), vague(200, { spearman: 2, archer: 2 })],
      },
    ],
    etoiles: etoiles(CENTRE, DEBOUT),
  },
};

// --- Les campagnes -------------------------------------------------------------------
// `civ` : le peuple dont on raconte l'histoire — son affiche ouvre la page de la campagne.
// (L'ordre conseillé est celui de cette table ; toutes sont ouvertes dès le début.)

export const CAMPAGNES = {
  atlante: { id: 'atlante', civ: 'atlante', nom: 'La mer sans phare', resume: 'Le phare s’est éteint, et l’Hydre chante. Théron cherche un coupable.' },
  solarien: { id: 'solarien', civ: 'solarien', nom: 'Le jour sans midi', resume: 'Les morts sont sortis des tombeaux. Ankhès veut savoir qui les a réveillés.' },
  orque: { id: 'orque', civ: 'orque', nom: 'Pas nous !', resume: 'Pour une fois, les Gorvaks n’ont rien fait. Encore faut-il qu’on les croie.' },
  boreen: { id: 'boreen', civ: 'boreen', nom: 'L’hiver qui ne finit pas', resume: 'Sans leur feu, les Boréens gèlent. Sigrid suit une piste jusqu’à la mer.' },
  samourai: { id: 'samourai', civ: 'samourai', nom: 'Le premier coup', resume: 'Quelqu’un a voulu cette guerre. Torao cherche qui a frappé le premier.' },
  ocelan: { id: 'ocelan', civ: 'ocelan', nom: 'Le dernier feu', resume: 'Un seul feu brûle encore, caché dans la jungle. Itzel le garde.' },
  mort: { id: 'mort', civ: 'mort', nom: 'Laissez-nous dormir', resume: 'Morven n’a qu’une envie : se recoucher. Il ira jusqu’à la tour pour cela.' },
  mage: { id: 'mage', civ: 'mage', nom: 'La neuvième étoile', resume: 'Mira sait qui a pris la lumière. C’est son maître, et il avait une raison.' },
};

/** Les textes des histoires, pour les dictionnaires (outils/langues.mjs) : leurs titres, leurs résumés, les consignes des étapes et les noms. */
export function textesATraduire(visite) {
  for (const fiche of [...Object.values(CAMPAGNES), ...Object.values(MISSIONS)]) { visite(fiche, 'nom'); visite(fiche, 'resume'); }
  for (const m of Object.values(MISSIONS)) {
    for (const e of m.etapes) visite(e, 'consigne');
    if (m.heros) visite(m.heros, 'nom');
    for (const e of m.etapes) if (e.chef && e.chef.nom) visite(e.chef, 'nom');
  }
}
