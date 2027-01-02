// ---------------------------------------------------------------------------
// Ce que racontent les missions d'histoire : qui est qui, et les petites scènes
// jouées avant la mission (`debut`), entre deux étapes (1, 2 : l'étape qui
// commence) et après la victoire (`fin`). Comment une scène s'écrit : en tête
// de js/scenes.js, qui les joue. Les règles des missions : js/histoire.js.
//
// `ou` : le lieu de la mission où la scène se joue (`moi` : ma base ou mon point
// de départ ; `face` : en face). Toutes les phrases sont traduites à
// l'affichage ; elles tiennent en deux ou trois lignes sur un téléphone.
// ---------------------------------------------------------------------------

/** Ceux qui ont un nom. `camp: 1` : toujours à la couleur d'en face ; `camp: 0` : toujours à celle du joueur. */
export const PERSONNAGES = {
  theron: { nom: 'Théron', type: 'champion', civ: 'atlante' },
  nais: { nom: 'Naïs', type: 'priest', civ: 'atlante' },
  lyko: { nom: 'Lyko', type: 'villager', civ: 'atlante' },
  ankhes: { nom: 'Ankhès', type: 'archer', civ: 'solarien' },
  hori: { nom: 'Hori', type: 'champion', civ: 'solarien' },
  senmout: { nom: 'Senmout', type: 'priest', civ: 'solarien' },
  ourga: { nom: 'Ourga', type: 'priest', civ: 'orque' },
  grokk: { nom: 'Grokk', type: 'champion', civ: 'orque' },
  fifrelin: { nom: 'Fifrelin', type: 'frondeur', civ: 'orque' },
  sigrid: { nom: 'Sigrid', type: 'archer', civ: 'boreen' },
  yrsa: { nom: 'Yrsa', type: 'priest', civ: 'boreen' },
  hakon: { nom: 'Hakon', type: 'champion', civ: 'boreen' },
  torao: { nom: 'Torao', type: 'champion', civ: 'samourai', camp: 0 },
  aya: { nom: 'Aya', type: 'archer', civ: 'samourai', camp: 0 },
  ren: { nom: 'Ren', type: 'frondeur', civ: 'samourai', camp: 0 },
  daigo: { nom: 'Daigo', type: 'champion', civ: 'samourai', camp: 1 },
  itzel: { nom: 'Itzel', type: 'archer', civ: 'ocelan' },
  balam: { nom: 'Balam', type: 'frondeur', civ: 'ocelan' },
  kanek: { nom: 'Kanek', type: 'militia', civ: 'ocelan' },
  morven: { nom: 'Morven', type: 'priest', civ: 'mort' },
  ysolde: { nom: 'Ysolde', type: 'frondeur', civ: 'mort' },
  aubrac: { nom: 'Aubrac', type: 'champion', civ: 'mort' },
  osselet: { nom: 'Osselet', type: 'militia', civ: 'mort' },
  mira: { nom: 'Mira', type: 'frondeur', civ: 'mage' },
  orsel: { nom: 'Orsel', type: 'archer', civ: 'mage' },
  selene: { nom: 'Sélène', type: 'priest', civ: 'mage' },
  golem: { nom: 'Pierre-Sept', type: 'champion', civ: 'mage' },
};

/** Une réplique, et ce qui se passe pendant qu'on la dit. */
const dit = (qui, phrase, plus = {}) => ({ qui, dit: phrase, ...plus });
const va = (qui, plus = {}) => ({ va: qui, ...plus });
const pause = (secondes, plus = {}) => ({ pause: secondes, ...plus });

export const SCENES = {
  // =====================================================================================
  // I. Les Atlantes — « La mer sans phare »
  // =====================================================================================
  atlPhare: {
    debut: {
      ou: 'moi',
      acteurs: { theron: [-1.2, 0], nais: [0.4, -0.6], lyko: [5.5, 2.4] },
      plans: [
        dit('nais', 'Les bateaux rentrent à l’aveugle, Théron. Je n’ai jamais vu une nuit aussi noire.'),
        va({ lyko: [1.6, 0.6] }, { vite: 1.8 }),
        dit('lyko', 'Le phare ! Il s’est éteint ! D’un seul coup, comme une bougie !'),
        dit('theron', 'Le vent, sans doute.'),
        dit('nais', 'Ce feu brûle depuis mille ans. Il a vu d’autres vents que celui-là.'),
        dit('theron', 'Alors on l’a éteint. Et je veux savoir qui.', { regarde: { theron: [6, -3] } }),
        va({ theron: [4.5, -2.4] }, { camera: { sur: 'theron' } }),
      ],
    },
    1: {
      ou: 'phare',
      acteurs: { theron: [-1.4, 0.8], nais: [0.3, 1.1], lyko: [2, 1.4], g1: ['militia', 'orque', 6, -2], g2: ['archer', 'orque', 7, -1] },
      absents: ['g1', 'g2'],
      plans: [
        dit('nais', 'La cendre est froide. Ni eau, ni vent, ni trace de lutte.'),
        dit('lyko', 'On dirait que la lumière a été… bue.'),
        dit('theron', 'Il y a des empreintes, là. Larges. Des Gorvaks.'),
        dit('nais', 'Des Gorvaks n’éteignent pas un feu sacré. Ils ne savent même pas éteindre une marmite.', { parait: ['g1', 'g2'] }),
        va({ g1: [3.6, -1.2], g2: [4.6, -1.8] }, { vite: 1.4, camera: { sur: 'g1' } }),
        dit('g1', 'Voleurs de lumière ! Rendez-nous notre feu !', { nom: 'Un cogneur gorvak' }),
        dit('theron', 'Votre feu ? … Aux armes ! On parlera après.'),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { theron: [-1.3, 0], nais: [0.5, -0.9], g1: ['militia', 'orque', 1.5, 0.7], s1: ['spearman', 'atlante', 2.9, 0.2] },
      plans: [
        dit('theron', 'Parle, Gorvak. Pourquoi avoir éteint le phare ?'),
        dit('g1', 'Nous ? Notre feu est mort la même nuit ! La chamane pleure depuis trois jours !', { nom: 'Le prisonnier' }),
        dit('theron', 'Il ment.'),
        dit('nais', 'Regarde ses mains, Théron. Ce sont des engelures. Il a froid, comme nous.'),
        dit('theron', 'Il ment… ou quelque chose nous échappe. Demain, nous irons voir leur marais.', { regarde: { theron: [5, -3] } }),
      ],
    },
  },
  atlMarais: {
    debut: {
      ou: 'moi',
      acteurs: { theron: [-1, 0.2], nais: [0.9, -0.4], a1: ['archer', 'atlante', 2.4, 0.8], a2: ['spearman', 'atlante', -2.6, 0.9] },
      plans: [
        dit('a1', 'Lyko n’est pas rentré. Ses filets flottent, et la barque est vide.', { nom: 'Une sentinelle' }),
        dit('nais', 'Ils l’ont pris pour faire un échange. Un pêcheur contre un feu.'),
        dit('theron', 'Nous n’avons rien à rendre. Mais nous avons quelqu’un à reprendre.'),
        va({ theron: [3.6, -1.8], a2: [2.4, -1.2] }, { camera: { sur: 'theron' } }),
      ],
    },
    1: {
      ou: 'cages',
      acteurs: { theron: [-1.2, 0.2], lyko: [0.9, 0.3], v1: ['villager', 'atlante', 2.1, -0.5], v2: ['villager', 'atlante', 1.9, 1.1] },
      plans: [
        dit('lyko', 'Théron ! Je savais que tu viendrais. Enfin… je l’espérais très fort.'),
        dit('theron', 'Ils t’ont fait du mal ?'),
        dit('lyko', 'Non. Ils m’ont demandé cent fois où était leur feu. Il y avait une vieille, avec des cornes. Elle pleurait.'),
        dit('theron', 'Encore ce feu. Leur camp est plus loin ?'),
        dit('lyko', 'Juste derrière, avec un cercle de crânes au milieu. Le foyer est tout noir.'),
        dit('theron', 'Alors on y va. Et cette fois, j’aurai ma réponse.'),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { theron: [-1.5, 0.3], nais: [-0.3, 1.2], ourga: [1.5, -0.3], g1: ['militia', 'orque', 3, 0.6] },
      plans: [
        dit('ourga', 'Frappe, guerrier. Mais regarde d’abord.'),
        dit('theron', 'Le cercle… Il est aussi froid que le phare.'),
        dit('ourga', 'Il brûlait avant que ta ville n’ait un nom. Une nuit, plus rien. J’ai cru que c’était vous.'),
        dit('nais', 'Et nous avons cru que c’était vous.'),
        va({ theron: [-0.2, 0] }),
        dit('theron', 'Baissez les armes. Nous nous sommes battus pour rien.'),
        dit('ourga', 'Pas pour rien. Écoute la mer, petite prêtresse. Ta bête à toi ne dort plus.'),
        dit('nais', 'L’Hydre… Théron, il faut rentrer. Tout de suite !', { regarde: { nais: [-6, 4] } }),
      ],
    },
  },
  atlHydre: {
    debut: {
      ou: 'moi',
      acteurs: { theron: [-1.2, 0], nais: [0.5, -0.5], lyko: [1.9, 0.6], m1: ['militia', 'atlante', 5.5, -1.5] },
      absents: ['m1'],
      plans: [
        dit('nais', 'Le feu du phare ne guidait pas que les bateaux. Il berçait ce qui dort au fond.'),
        dit('lyko', 'Et maintenant, ça chante. J’entends ma grand-mère. Elle est morte il y a six ans.'),
        dit('theron', 'Bouchez-vous les oreilles avec de la cire. Tous !', { parait: ['m1'] }),
        va({ m1: [3.2, -0.6] }, { vite: 0.6, camera: { sur: 'm1' } }),
        dit('m1', 'Elle nous appelle… Laissez-la venir… Laissez-la venir…', { nom: 'Un marin ensorcelé' }),
        dit('theron', 'Il ne nous reconnaît plus. Dressez deux tours, vite. Elle ne passera pas.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { theron: [-1, 0.3], nais: [0.6, -0.4], lyko: [1.9, 0.8] },
      plans: [
        dit('lyko', 'L’eau recule. Ce n’est pas la marée, ça.'),
        dit('nais', 'On ne tue pas une Hydre, Théron. On la fatigue, jusqu’à ce qu’elle se rendorme.'),
        dit('theron', 'Alors fatiguons-la.', { regarde: { theron: [6, -4] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { theron: [-1.2, 0.2], nais: [0.4, -0.5], lyko: [1.8, 0.5] },
      plans: [
        dit('lyko', 'Elle dort. Elle ronfle, même. Sept fois.'),
        dit('nais', 'Jusqu’à la prochaine nuit sans lune. Sans le feu, elle se réveillera toujours.'),
        dit('theron', 'Alors il faut retrouver le feu.'),
        dit('lyko', 'Dites… Vous voyez ce fil, là-haut ? Tout fin, tout doré ?', { regarde: { lyko: [4, -6] } }),
        dit('nais', 'Il part du phare. Il monte… et il file vers le nord.', { regarde: { nais: [4, -6], theron: [4, -6] } }),
        dit('theron', 'Quelqu’un tire notre lumière comme on tire l’eau d’un puits. Préparez les bateaux.'),
      ],
    },
  },

  // =====================================================================================
  // II. Les Solariens — « Le jour sans midi »
  // =====================================================================================
  solTombeaux: {
    debut: {
      ou: 'moi',
      acteurs: { ankhes: [-1.2, 0.2], senmout: [0.5, -0.4], hori: [2, 0.6] },
      plans: [
        dit('senmout', 'Le disque du temple est froid depuis ce matin. Le soleil s’est levé… et il n’a pas chauffé.'),
        dit('hori', 'Les fellahs parlent de la fin du monde.'),
        dit('ankhes', 'La fin du monde attendra. Le grain, non. Que tout soit rentré avant la nuit.'),
        dit('senmout', 'Ankhès. Cette lumière, dans le temple, elle ne servait pas qu’à faire pousser le blé.'),
        dit('ankhes', 'À quoi d’autre ?'),
        dit('senmout', 'À tenir fermées les portes de la vallée des tombeaux.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { ankhes: [-1.3, 0], hori: [0.2, 0.9], senmout: [0.6, -0.8], s1: ['militia', 'mort', 6, -1.5], s2: ['militia', 'mort', 7, -0.4] },
      plans: [
        va({ s1: [3.4, -0.6], s2: [4.6, 0.4] }, { vite: 0.7, camera: { sur: 's1' } }),
        dit('s1', 'Qui… a éteint… la veilleuse ?', { nom: 'Un squelette' }),
        dit('hori', 'Il parle. Ankhès, il PARLE.'),
        dit('ankhes', 'Alors dis-lui que la maison est complète.', { regarde: { ankhes: 's1' } }),
        { frappe: { ankhes: 's1' }, pause: 1.4, camera: { sur: [1.5, 0] } },
        { tombe: ['s1'], pause: 1 },
        dit('senmout', 'Il y en a d’autres. Beaucoup d’autres.', { regarde: { senmout: [6, -3] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { ankhes: [-1, 0.2], senmout: [0.6, -0.5], hori: [1.8, 0.8] },
      plans: [
        dit('hori', 'Le jour se lève. Ils rentrent se coucher.'),
        dit('senmout', 'Ce sont les gens de la Nécropole. Ils ont dû voler le feu pour se réveiller.'),
        dit('ankhes', 'Tu as vu comme ils marchaient ? On aurait dit des enfants qu’on a tirés du lit.'),
        dit('hori', 'Des enfants avec des épées.'),
        dit('ankhes', 'Ici, il n’y aura plus d’eau dans deux jours. Hori, tu emmèneras les familles à l’oasis.'),
      ],
    },
  },
  solCaravane: {
    debut: {
      ou: 'moi',
      acteurs: { hori: [-1.3, 0], ankhes: [0.5, -0.8], f1: ['villager', 'solarien', 1.2, 0.9], f2: ['villager', 'solarien', 2.4, 0.3] },
      plans: [
        dit('ankhes', 'Pas de murs, pas de tours. Rien que toi, Hori. Ne les perds pas.'),
        dit('hori', 'Je n’ai jamais perdu personne. J’ai perdu mes clefs, une fois.'),
        dit('f1', 'Et si les morts reviennent ?', { nom: 'Un fellah' }),
        dit('hori', 'Tu marches derrière moi, et tu comptes les dunes à voix haute. Les morts détestent le calcul.'),
        va({ hori: [3.6, -2], f1: [2.6, -1.1], f2: [3.6, -0.9] }, { camera: { sur: 'hori' } }),
      ],
    },
    1: {
      ou: 'puits',
      acteurs: { hori: [-0.8, 0.3], f1: ['villager', 'solarien', 1, 0.6], f2: ['villager', 'solarien', 2, -0.4], k1: ['horseArcher', 'solarien', -4.5, 2] },
      absents: ['k1'],
      plans: [
        dit('f1', 'Le puits est à sec. Mais il y a quelque chose qui brille au fond.', { nom: 'Un fellah' }),
        dit('hori', 'Une étoile d’argent. Gravée, et toute neuve. Ce n’est pas un bijou de chez nous.'),
        va({ k1: [-2.4, 1] }, { vite: 1.2 }),
        dit('k1', 'Hori ! Ils sont derrière vous. À pied, et ils ne se fatiguent pas.', { nom: 'Une éclaireuse' }),
        dit('hori', 'Nous, si. Alors on ne s’arrête plus. En avant !'),
      ],
    },
    fin: {
      ou: 'oasis',
      acteurs: { hori: [-1.2, 0.2], f1: ['villager', 'solarien', -2.6, 1], ysolde: [5, -1.2] },
      absents: ['ysolde'],
      plans: [
        dit('f1', 'De l’eau ! Et des dattes !', { nom: 'Un fellah' }),
        va({ ysolde: [1.3, -0.3] }, { vite: 0.8, camera: { sur: 'ysolde' } }),
        dit('ysolde', 'Range ta lame, soldat. Si je vous voulais du mal, vous l’auriez déjà.'),
        dit('hori', 'Une sorcière de la Nécropole. Vous nous poursuivez depuis des jours.'),
        dit('ysolde', 'Nous ne vous poursuivons pas. Nous fuyons la même chose que vous.'),
        dit('hori', 'Et qu’est-ce que c’est ?'),
        dit('ysolde', 'Si seulement quelqu’un le savait. Dis à ton archère de parler à Morven, avant de tirer.'),
      ],
    },
  },
  solSphinx: {
    debut: {
      ou: 'moi',
      acteurs: { ankhes: [-1.3, 0.1], hori: [0.3, 0.8], senmout: [1, -0.6] },
      plans: [
        dit('hori', 'Elle a dit : « parler avant de tirer ».'),
        dit('ankhes', 'Et moi, je dis : tirer un peu, pour qu’ils nous laissent parler.'),
        dit('senmout', 'Le Sphinx a ouvert un œil cette nuit. Si je chante assez longtemps, il ouvrira l’autre.'),
        dit('ankhes', 'Combien de temps ?'),
        dit('senmout', 'Deux minutes. Le chant est court. C’est lui qui est long à la détente.'),
        dit('ankhes', 'Tu les auras.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { sphinx: ['hydra', 'solarien', 2, -1.4], ankhes: [-1.5, 0.6], senmout: [0, 1.2] },
      plans: [
        pause(1.4, { camera: { sur: 'sphinx', cases: 8 } }),
        dit('senmout', 'Gardien, pardon de te réveiller. On nous a volé la lumière.'),
        dit('ankhes', 'Il a… hoché la tête ?'),
        dit('senmout', 'Il a demandé par où.'),
        dit('ankhes', 'Par là. À la Nécropole !', { regarde: { ankhes: [6, -5], sphinx: [6, -5] } }),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { ankhes: [-1.4, 0.5], hori: [-2.5, 1.3], morven: [1.3, -0.3], osselet: [2.6, 0.5] },
      plans: [
        dit('ankhes', 'Morven ! Rends-nous le feu du temple !'),
        dit('morven', 'Jeune fille, regarde autour de toi. Si j’avais un feu, est-ce que je porterais deux capes ?'),
        dit('hori', 'Tu mens.'),
        dit('morven', 'Je suis mort depuis neuf cents ans. Mentir, ça ne m’amuse plus.'),
        dit('morven', 'Quelqu’un a bu la lumière. La vôtre, la nôtre. Nous dormions. Nous étions si bien.'),
        dit('osselet', 'Moi, je rêvais que j’avais un nez.'),
        dit('ankhes', 'Une étoile d’argent, au fond d’un puits… Ça te dit quelque chose ?'),
        dit('morven', 'Les Astréens. Ils mettent des étoiles partout, même sur leurs cuillères.'),
      ],
    },
  },

  // =====================================================================================
  // III. Les Gorvaks — « Pas nous ! »
  // =====================================================================================
  gorCasserole: {
    debut: {
      ou: 'moi',
      acteurs: { ourga: [-0.8, -0.5], g1: ['militia', 'orque', -2.2, 0.7], g2: ['archer', 'orque', 1, 1], fifrelin: [5.5, 1] },
      plans: [
        dit('ourga', 'Le cercle des Crânes est éteint. Alors ? Qui a soufflé dessus ?'),
        dit('g1', 'Pas moi.', { nom: 'Un cogneur' }),
        dit('g2', 'Pas moi.', { nom: 'Un chasseur' }),
        va({ fifrelin: [2, 0] }, { vite: 1.7 }),
        dit('fifrelin', 'Pas moi ! … De quoi on parle ?'),
        dit('ourga', 'Fifrelin, ôte cette casserole de ta tête.'),
        dit('fifrelin', 'C’est un casque ! Et j’en ai besoin : il y a des bateaux atlantes plein la rive ! Ils disent qu’on leur a volé leur feu !'),
        dit('ourga', 'Pour une fois qu’on n’a rien fait… Cours prévenir Grokk. Il dort sous son rocher.'),
      ],
    },
    1: {
      ou: 'guet',
      acteurs: { grokk: [0.6, -0.4], fifrelin: [-1, 0.5], g1: ['militia', 'orque', 2.2, 0.5] },
      plans: [
        dit('fifrelin', 'Grokk ! Grokk ! Debout ! Les Atlantes !'),
        dit('grokk', 'Qu’est-ce qu’on leur a pris ?'),
        dit('fifrelin', 'Rien !'),
        dit('grokk', 'Comment ça, rien ? Et ils viennent quand même ? C’est du vol !'),
        dit('fifrelin', 'C’est exactement ce que je me suis dit.'),
        dit('grokk', 'Tout le monde au camp ! On va leur apprendre à nous accuser pour rien !', { regarde: { grokk: [-5, 4] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { grokk: [0.9, -0.2], fifrelin: [-0.8, 0.6], ourga: [-1.6, -0.7], theron: [4.6, 0] },
      plans: [
        dit('theron', 'Gorvaks ! Ce n’est pas fini ! Rendez-nous le feu du phare !'),
        dit('grokk', 'ON N’A RIEN FAIT !'),
        va({ theron: [7.5, -1.5] }, { vite: 1.2 }),
        dit('ourga', 'Il avait l’air sincère. C’est le plus inquiétant.'),
        dit('grokk', 'On nous accuse de pillage ? Très bien. Demain, on pille. Au moins, ce sera vrai.'),
        dit('fifrelin', 'Ça, c’est de la politique.'),
      ],
    },
  },
  gorPillage: {
    debut: {
      ou: 'moi',
      acteurs: { grokk: [-0.8, -0.2], fifrelin: [0.9, 0.3], g1: ['militia', 'orque', 2.3, -0.3], g2: ['scout', 'orque', -2.8, 0.9] },
      plans: [
        dit('fifrelin', 'J’ai compté. Un moulin, des maisons, du bois, de l’or. Et trois gardes qui bâillent.'),
        dit('grokk', 'Où est leur armée ?'),
        dit('fifrelin', 'Partie nous chercher. De l’autre côté.'),
        dit('grokk', 'J’aime ces gens. On casse tout, et on rentre avant eux.'),
        dit('fifrelin', 'Je peux garder les assiettes ?'),
        dit('grokk', 'Tu peux garder les assiettes.'),
      ],
    },
    1: {
      ou: 'moulin',
      acteurs: { grokk: [-0.6, 0], fifrelin: [1, 0.5], g1: ['scout', 'orque', -2.4, 0.9] },
      plans: [
        dit('grokk', 'Voilà pour le moulin. La farine, c’est bon pour la peau.'),
        dit('g1', 'Grokk ! Leur armée a fait demi-tour ! Ils seront là dans sept minutes !', { nom: 'Un pisteur' }),
        dit('fifrelin', 'Il reste cinq bâtiments.'),
        dit('grokk', 'Alors arrête de compter, et cours !'),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { grokk: [-0.9, 0.1], fifrelin: [0.9, 0.4], ourga: [2.1, -0.6] },
      plans: [
        dit('fifrelin', 'Il n’y avait pas que de l’or. Il y avait une petite lampe, rangée dans du velours. Éteinte.'),
        dit('ourga', 'Ils allumaient celle-là au grand feu, chaque hiver. Pour leurs enfants.'),
        dit('grokk', 'Attends. On a pillé des gens tristes ?'),
        dit('ourga', 'Des gens aussi tristes que nous.'),
        dit('grokk', '… C’est beaucoup moins drôle.'),
        dit('fifrelin', 'Et le Troll ? Sans le feu, lui aussi, il est réveillé ?'),
        dit('ourga', 'Il est réveillé. Et il a faim.'),
      ],
    },
  },
  gorTroll: {
    debut: {
      ou: 'moi',
      acteurs: { ourga: [-1.4, -0.4], grokk: [0.1, 0.4], fifrelin: [1.6, 0.1] },
      plans: [
        dit('ourga', 'J’ai parlé au Troll. Il veut un petit déjeuner.'),
        dit('grokk', 'Petit comment ?'),
        dit('ourga', 'Quatre cents paniers. Sinon, c’est nous.'),
        dit('fifrelin', 'Je suis très maigre. Je tiens à le dire.'),
        dit('grokk', 'Et au nord, il y a des Boréens qui descendent avec des haches. Quelle journée.'),
        dit('ourga', 'Nourris le Troll, Grokk. Et on lui montrera les Boréens.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { troll: ['hydra', 'orque', 1.8, -1.3], grokk: [-1.1, 0.5], fifrelin: [-2.4, 1.1], ourga: [0.2, 1.2] },
      plans: [
        pause(1.4, { camera: { sur: 'troll', cases: 8 } }),
        dit('fifrelin', 'Il a mangé les paniers aussi.'),
        dit('ourga', 'Il dit que c’était très bien. Il demande ce qu’il y a après.'),
        dit('grokk', 'Après, il y a un grand blond avec une hache. Il s’appelle Hakon.'),
        dit('fifrelin', 'On a le droit de le dire, ça, à un Troll ?'),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { hakon: [1.5, -0.1], grokk: [-1.1, 0.1], fifrelin: [-2.3, 0.9], ourga: [-0.2, -1] },
      plans: [
        dit('hakon', 'Assez… Tu te bats bien, Gorvak. Finissons-en : rends-moi le feu du Cercle de Givre.'),
        dit('grokk', 'Encore un ! Mais vous vous êtes donné le mot ?'),
        dit('ourga', 'Attends, Boréen. Ton feu est mort, à toi aussi ?'),
        dit('hakon', 'Depuis onze nuits. Les petits ont froid.'),
        dit('fifrelin', 'Alors personne ne l’a volé… ou on l’a volé à tout le monde. Tenez, j’ai trouvé ça sur la route. Ça fait une belle assiette.'),
        dit('hakon', 'Ce n’est pas une assiette. C’est un verre taillé, avec des étoiles gravées. Huit. Et une neuvième, toute seule.'),
        dit('grokk', 'Garde-la, blondinet. Trouve à qui elle est. Et dis-lui que les Gorvaks arrivent.'),
      ],
    },
  },

  // =====================================================================================
  // IV. Les Boréens — « L'hiver qui ne finit pas »
  // =====================================================================================
  borBois: {
    debut: {
      ou: 'moi',
      acteurs: { sigrid: [-1.2, 0.1], yrsa: [0.6, -0.5], v1: ['villager', 'boreen', 2.2, 0.7] },
      plans: [
        dit('yrsa', 'Le feu du Cercle est mort. J’ai lancé les runes : l’hiver ne repartira pas.'),
        dit('sigrid', 'Les runes disaient aussi que Hakon se marierait.'),
        dit('yrsa', 'Je n’ai pas dit quand.'),
        dit('v1', 'Il reste du bois pour trois heures. Après, on brûle les bancs.', { nom: 'Un colon' }),
        dit('sigrid', 'Alors tout le monde à la hache. Une tempête arrive, et elle n’attendra pas que les runes soient d’accord.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { sigrid: [-1.3, 0.1], yrsa: [0.1, 1], n1: ['frondeur', 'samourai', 3.4, -0.6], v1: ['villager', 'boreen', 1.6, -0.4] },
      plans: [
        { va: { n1: [6.5, -1.6] }, vite: 1.5, camera: { sur: 'n1' } },
        dit('v1', 'Au voleur ! Il a mis le feu à la réserve !', { nom: 'Un colon' }),
        dit('sigrid', 'Un masque noir, des sandales dans la neige… Ce n’est pas un loup, ça.'),
        dit('yrsa', 'Il a laissé tomber quelque chose. Une pièce d’argent, avec une étoile.'),
        dit('sigrid', 'Plus tard. Les autres arrivent. Aux arcs !', { regarde: { sigrid: [6, -4] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { sigrid: [-1.2, 0], yrsa: [0.5, -0.6], hakon: [5.2, 0.8] },
      plans: [
        dit('sigrid', 'Des sabres kazéens. De l’autre côté de la mer, rien que pour nous voler du bois ?'),
        dit('yrsa', 'Et payés en étoiles. Les Kazéens ne frappent pas cette monnaie-là.'),
        va({ hakon: [1.7, 0.5] }, { vite: 1.1 }),
        dit('hakon', 'J’ai vu la même étoile chez les Gorvaks. Gravée sur une… assiette.'),
        dit('sigrid', 'Tu es vivant ! Et le Troll ?'),
        dit('hakon', 'Il a repris deux fois du dessert. Sigrid, leur feu est mort, à eux aussi.'),
        dit('yrsa', 'Chut. Vous sentez ? La terre a bougé.', { regarde: { yrsa: [5, -4] } }),
      ],
    },
  },
  borGeant: {
    debut: {
      ou: 'moi',
      acteurs: { sigrid: [-1, 0.2], yrsa: [0.7, -0.3], hakon: [2, 0.8] },
      plans: [
        dit('yrsa', 'On raconte aux petits que le feu du Cercle est là pour faire joli.'),
        dit('sigrid', 'Et ce n’est pas vrai.'),
        dit('yrsa', 'Il y a un Géant sous la glace, Sigrid. Tant qu’il a chaud aux pieds, il dort.'),
        dit('hakon', 'Et il n’a plus chaud aux pieds.'),
        dit('sigrid', 'Je vais voir. Si je ne reviens pas, ne laissez pas Hakon choisir le chef.'),
      ],
    },
    1: {
      ou: 'cercle',
      acteurs: { sigrid: [-1.3, 1], g1: ['militia', 'boreen', 1.6, 0.9, 1], hakon: [-5, 2.2] },
      absents: ['hakon'],
      plans: [
        dit('sigrid', 'Le foyer est mort. Et le trou, derrière… Ce n’est pas un trou. C’est une trace de pas.'),
        dit('g1', 'Froid… Si froid… Il faut que tout le monde ait froid…', { nom: 'Un homme de givre' }),
        dit('sigrid', 'Sven ? C’est Sven, le fils du forgeron. Ses yeux sont tout blancs.'),
        va({ hakon: [-2.6, 1.6] }, { vite: 1.5 }),
        dit('hakon', 'Sigrid ! Il descend vers la halle ! On voit sa tête au-dessus des sapins !'),
        dit('sigrid', 'Alors on court. Et on le remet au lit !', { regarde: { sigrid: [-6, 4] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { sigrid: [-1.1, 0.1], yrsa: [0.5, -0.5], hakon: [1.8, 0.6] },
      plans: [
        dit('hakon', 'Il s’est assis, il a bâillé, et il s’est endormi. Je l’ai bordé avec une voile.'),
        dit('yrsa', 'Il ne nous voulait pas de mal. Il cherchait son feu. Comme nous.'),
        dit('sigrid', 'Regardez, au-dessus du Cercle. Un fil de lumière. Il passe la mer, vers le sud.', { regarde: { sigrid: [3, -6], yrsa: [3, -6], hakon: [3, -6] } }),
        dit('hakon', 'Chez les Kazéens, donc. Avec leurs voleurs et leurs étoiles.'),
        dit('sigrid', 'Peut-être. On ira leur demander. Poliment.'),
        dit('hakon', 'J’emporte ma hache. La grande. Pour la politesse.'),
      ],
    },
  },
  borTraversee: {
    debut: {
      ou: 'moi',
      acteurs: { hakon: [-0.9, 0], yrsa: [0.8, 0.5], m1: ['militia', 'boreen', 2.2, -0.2], m2: ['spearman', 'boreen', -2.4, 0.7] },
      plans: [
        dit('hakon', 'Terre ! Enfin. J’ai vomi sur trois hommes et un drapeau.'),
        dit('yrsa', 'Leurs guetteurs nous ont vus. Il y a des lanternes sur la plage.'),
        dit('hakon', 'On prend la plage, Sigrid débarque les archers, et on va chercher nos voleurs.'),
        dit('yrsa', 'Et « poliment » ?'),
        dit('hakon', 'Je dirai bonjour.'),
        va({ hakon: [3.2, -1.8], m1: [4, -0.9] }, { camera: { sur: 'hakon' } }),
      ],
    },
    1: {
      ou: 'plage',
      acteurs: { hakon: [-0.7, 0], sigrid: [1, 0.5], a1: ['archer', 'boreen', 2.3, -0.1] },
      plans: [
        dit('sigrid', 'Tu leur as dit bonjour ?'),
        dit('hakon', 'Ils ont répondu avec des flèches. C’est culturel, sans doute.'),
        dit('sigrid', 'Leur camp est derrière la colline. Pas de bannière, et des gardes masqués. C’est eux.'),
        dit('hakon', 'Bélier !', { regarde: { hakon: [5, -4] } }),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { hakon: [-1.2, 0.2], sigrid: [-2.5, 1], torao: [5, -0.6], aya: [5.8, 0.4] },
      plans: [
        dit('sigrid', 'Des coffres entiers de ces étoiles. Quelqu’un a payé cher pour qu’on se batte.'),
        va({ torao: [0.9, 0], aya: [2.4, 0.7] }, { vite: 1.3 }),
        dit('torao', 'Vous débarquez la nuit, armés, sur ma terre. En garde.'),
        dit('hakon', 'Enfin quelqu’un qui parle ma langue !'),
        { frappe: { hakon: 'torao', torao: 'hakon' }, pause: 4, camera: { sur: [0, 0], cases: 6.5 } },
        dit('sigrid', 'ARRÊTEZ ! Regardez cette pièce, général. C’est à vous ?'),
        dit('torao', 'Cette pièce n’est pas d’ici. Et ces hommes masqués ne sont plus à moi.'),
        dit('aya', 'Regardez le ciel. Le fil des Boréens passe au-dessus de nous. Et le nôtre le rejoint.', { regarde: { aya: [3, -6], sigrid: [3, -6], hakon: [3, -6], torao: [3, -6] } }),
        dit('sigrid', 'Un, deux… sept fils. Tous vont au même endroit. Une tour.'),
      ],
    },
  },

  // =====================================================================================
  // V. Les Kazéens — « Le premier coup »
  // =====================================================================================
  kazVoiles: {
    debut: {
      ou: 'moi',
      acteurs: { torao: [-1, -0.1], aya: [0.7, 0.4], renard: ['scout', 'samourai', 5.5, 1.2, 0] },
      plans: [
        va({ renard: [2, 0.2] }, { vite: 1.2 }),
        dit('aya', 'Le renard dit qu’il y a des voiles noires à l’horizon.'),
        dit('torao', 'Le renard dit beaucoup de choses. Combien ?'),
        dit('aya', 'Il a remué la queue douze fois.'),
        dit('torao', 'Des Boréens. Notre feu s’éteint, et douze navires arrivent. Bâtissez une pagode de guet.'),
        dit('aya', 'Et s’ils viennent parler ?'),
        dit('torao', 'Alors nous parlerons. Que personne ne tire le premier. Personne.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { torao: [-0.9, 0.1], aya: [-2.2, 0.9], e1: ['militia', 'boreen', 1.3, -0.1], daigo: [-4.6, -1.6], f1: ['archer', 'samourai', -5.2, -0.6, 1] },
      plans: [
        dit('e1', 'Général. Je viens sans arme. Notre feu est mort, et nos traces mènent ici.', { nom: 'L’envoyé boréen' }),
        dit('torao', 'Le nôtre aussi est mort. Asseyez-vous. Le thé est encore chaud.'),
        { frappe: { f1: 'e1' }, pause: 1.1, camera: { sur: 'daigo', cases: 7 } },
        { tombe: ['e1'], pause: 1.2, camera: { sur: [0.6, 0] } },
        dit('torao', 'QUI A TIRÉ ?'),
        dit('aya', 'La flèche venait de derrière nous !'),
        dit('daigo', 'Trop tard, général. Ils ont vu. Ils arrivent.'),
        dit('torao', 'Aux remparts !', { regarde: { torao: [6, -4] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { torao: [-1, 0], aya: [0.7, -0.5], ren: [4.8, 1.2] },
      absents: ['ren'],
      plans: [
        dit('torao', 'Nous avons gagné une bataille que personne n’aurait dû livrer.'),
        va({ ren: [1.8, 0.6] }, { vite: 1.8 }),
        dit('ren', 'Général. La flèche qui a tué l’envoyé. Regardez la plume.'),
        dit('torao', 'Un fil d’argent… et la marque de notre arsenal.'),
        dit('aya', 'C’est l’un des nôtres qui a tiré le premier coup.'),
        dit('torao', 'Ren, tu sais marcher sur la neige sans laisser de trace ?'),
        dit('ren', 'Je sais marcher sur la soupe, général.'),
      ],
    },
  },
  kazNinja: {
    debut: {
      ou: 'moi',
      acteurs: { ren: [-0.8, 0], n1: ['frondeur', 'samourai', 0.8, 0.5, 0], n2: ['frondeur', 'samourai', 2, -0.2, 0] },
      plans: [
        dit('ren', 'Un messager masqué est entré chez les Boréens cette nuit. Il portait une lettre.'),
        dit('n1', 'On la vole ?', { nom: 'Un ninja' }),
        dit('ren', 'On l’emprunte. Le sentier du milieu est gardé. Passez par les côtés, et pas un bruit.'),
        dit('n2', 'Et si on nous voit ?', { nom: 'Une ninja' }),
        dit('ren', 'Alors nous n’étions pas là. Et eux non plus.'),
        va({ ren: [2.6, -2.2], n1: [3.6, -1.4], n2: [4, -2.4] }, { vite: 1.5, camera: { sur: 'ren' } }),
      ],
    },
    1: {
      ou: 'tente',
      acteurs: { ren: [-0.8, 0.5], n1: ['frondeur', 'samourai', 0.8, 0.9, 0], b1: ['militia', 'boreen', 5.5, -1.6] },
      absents: ['b1'],
      plans: [
        dit('ren', 'Voilà. « Qu’ils se battent jusqu’au printemps. Pendant ce temps, personne ne regardera la tour. » Signé : D.'),
        dit('n1', 'D comme… Daigo ?', { nom: 'Un ninja' }),
        dit('ren', 'D comme traître.', { parait: ['b1'] }),
        va({ b1: [2.8, -0.6] }, { vite: 1.1, camera: { sur: 'b1' } }),
        dit('b1', 'Hé ! Vous, là ! Ma soupe !', { nom: 'Un garde' }),
        dit('ren', 'C’était sa soupe. Bon. On court !', { regarde: { ren: [-6, 5] } }),
      ],
    },
    fin: {
      ou: 'crique',
      acteurs: { ren: [-0.9, 0.2], torao: [0.9, -0.1], aya: [2.2, 0.6] },
      plans: [
        dit('torao', 'Daigo. Je lui ai appris à tenir un sabre.'),
        dit('aya', 'Il a quitté le château avec cent hommes. Il tient le pont des cerisiers.'),
        dit('ren', 'Et il est payé en étoiles d’argent. Il y en avait plein la tente.'),
        dit('torao', 'Alors les Boréens ne nous ont rien volé. Et nous les avons combattus pour lui.'),
        dit('torao', 'Préparez mon armure.', { regarde: { torao: [5, -4] } }),
      ],
    },
  },
  kazDuel: {
    debut: {
      ou: 'moi',
      acteurs: { torao: [-0.9, 0], aya: [0.8, 0.5], ren: [-2.3, 0.8] },
      plans: [
        dit('aya', 'Il a coupé la route du pont. Il dit que vous êtes trop vieux pour commander.'),
        dit('torao', 'C’est vrai. J’ai mal au genou quand il pleut.'),
        dit('ren', 'Il ne pleut pas, général.'),
        dit('torao', 'Non. C’est dommage pour lui.'),
        va({ torao: [3.2, -1.9], ren: [2, -1.4] }, { camera: { sur: 'torao' } }),
      ],
    },
    1: {
      ou: 'pont',
      acteurs: { torao: [-1.5, 0.3], ren: [-2.8, 1.1], daigo: [5, -1], f1: ['militia', 'samourai', 6, 0, 1] },
      plans: [
        va({ daigo: [1.6, 0], f1: [3, 0.8] }, { vite: 1, camera: { sur: 'daigo' } }),
        dit('daigo', 'Vieux maître. Tu aurais dû rester boire ton thé.'),
        dit('torao', 'Il a refroidi. Pourquoi, Daigo ?'),
        dit('daigo', 'Un feu qui s’éteint, un peuple qui a peur : il suffisait de souffler. On m’a payé pour souffler.'),
        dit('torao', 'Qui ?'),
        dit('daigo', 'Bats-moi, et je te le dirai.'),
      ],
    },
    fin: {
      ou: 'pont',
      acteurs: { torao: [-0.9, 0.1], daigo: [1, 0.3], aya: [-2.4, 0.9], ren: [2.5, -0.4] },
      plans: [
        dit('daigo', 'Finis-en, maître.'),
        dit('torao', 'Non. J’ai déjà perdu un élève. Je ne perdrai pas l’autre moitié.'),
        dit('daigo', 'C’est… un vieil homme, qui regarde le ciel. Il ne voulait pas la guerre. Il voulait qu’on ne lève pas les yeux.'),
        dit('aya', 'Lever les yeux sur quoi ?'),
        dit('daigo', 'Sur ce qui tombe.'),
        dit('torao', 'Les Boréens ont perdu leur feu, comme nous. Ren, porte-leur une lettre. Avec du thé.', { regarde: { torao: 'ren' } }),
        dit('ren', 'Et de la soupe ?'),
        dit('torao', 'Et de la soupe.'),
      ],
    },
  },

  // =====================================================================================
  // VI. Les Océlans — « Le dernier feu »
  // =====================================================================================
  oceEtoiles: {
    debut: {
      ou: 'moi',
      acteurs: { itzel: [-1, 0], balam: [0.7, -0.4], kanek: [2.1, 0.6] },
      plans: [
        dit('balam', 'Les oiseaux se sont tus, Itzel. Cela n’arrive que pour l’orage, et pour les voleurs.'),
        dit('kanek', 'Il y a des lueurs bleues près du ruisseau. Elles marchent sur deux jambes.'),
        dit('itzel', 'Des étrangers ? Ici ? Personne ne connaît le chemin.'),
        dit('balam', 'Les sept autres feux sont morts. Le vent me l’a dit. Quelqu’un cherche le huitième.'),
        dit('itzel', 'Alors il ne le trouvera pas. Suivez-moi. Sans marcher sur les branches, Kanek.'),
        dit('kanek', 'C’était UNE fois.'),
      ],
    },
    1: {
      ou: 'ruisseau',
      acteurs: { itzel: [-1.1, 0.1], kanek: [-2.4, 0.9], n1: ['villager', 'mage', 1.2, 0.2], balam: [0, 1.3] },
      plans: [
        dit('n1', 'Pitié ! Je ne suis qu’un novice ! Je porte les bougies !', { nom: 'Un novice astréen' }),
        dit('itzel', 'Que cherchez-vous chez nous ?'),
        dit('n1', 'Le huitième feu. Le maître dit qu’il lui en faut huit. Avec sept, ça ne tient pas.', { nom: 'Un novice astréen' }),
        dit('kanek', 'Qu’est-ce qui ne tient pas ?'),
        dit('n1', 'Je ne sais pas ! Je porte les bougies !', { nom: 'Un novice astréen' }),
        dit('balam', 'Laissez-le rentrer. Et donnez-lui un manteau. Il en vient d’autres, sous les grandes racines.'),
      ],
    },
    2: {
      ou: 'racines',
      acteurs: { itzel: [-0.9, 0.1], kanek: [0.8, 0.6], j1: ['scout', 'ocelan', 2.4, 0] },
      plans: [
        dit('kanek', 'Le jaguar a senti les derniers. Une clairière, plus loin. Ils ont des arcs qui font des étoiles.'),
        dit('itzel', 'C’est joli, des étoiles.'),
        dit('kanek', 'Pas quand elles arrivent droit sur toi.'),
        dit('itzel', 'Tous ensemble, alors. On les entoure, et on souffle.'),
      ],
    },
    fin: {
      ou: 'clairiere',
      acteurs: { itzel: [-1.1, 0], balam: [0.6, -0.4], kanek: [1.9, 0.7] },
      plans: [
        dit('kanek', 'Partis. Ils ont laissé une lunette plus grande que moi.'),
        dit('balam', 'Regarde dedans, Itzel.'),
        dit('itzel', 'Je vois les huit étoiles des peuples. Et… une neuvième. Elle est grosse. Balam, elle bouge.'),
        dit('balam', 'Quand j’étais petit, on l’appelait l’Œil. Elle passait au loin. Elle n’est jamais venue si près.'),
        dit('itzel', 'Ils vont revenir. Et pas avec des bougies.', { regarde: { itzel: [5, -4] } }),
      ],
    },
  },
  oceJungle: {
    debut: {
      ou: 'foyer',
      acteurs: { itzel: [-1.4, 1.2], balam: [0.2, 1.6], kanek: [1.7, 1.2] },
      plans: [
        dit('balam', 'Voilà le dernier feu du monde. Il a mon âge, et il a meilleure mine.'),
        dit('itzel', 'Tant qu’il brûle, le Serpent dort, et les sept autres peuples ont une chance de rallumer le leur.'),
        dit('kanek', 'Et s’il s’éteint ?'),
        dit('balam', 'On verra si tu cours vite.'),
        dit('itzel', 'Ils arrivent par la jungle. Personne ne touche à ce temple !', { regarde: { itzel: [6, -4] } }),
      ],
    },
    fin: {
      ou: 'foyer',
      acteurs: { itzel: [-1.3, 1.1], balam: [0.2, 1.5], kanek: [1.6, 1.3], v1: ['scout', 'mage', 3.4, 0.8] },
      absents: ['v1'],
      plans: [
        dit('kanek', 'Ils s’en vont ! Le temple est debout ! On danse ?'),
        dit('balam', 'Moi, je m’assois.', { parait: ['v1'] }),
        va({ v1: [7.5, -2.5] }, { vite: 1.5, camera: { sur: 'v1' } }),
        { feu: 'eteint', pause: 1.6, camera: { sur: [0, 0.4], cases: 7 } },
        dit('itzel', 'Le feu. LE FEU ! Elle l’a mis dans une lanterne !'),
        dit('balam', 'Toute cette bataille… pour qu’on regarde ailleurs.'),
        dit('itzel', 'Kanek, le nid du Serpent, c’est encore loin ?'),
        dit('kanek', 'Tu ne vas quand même pas le réveiller ?'),
        dit('itzel', 'Il est déjà réveillé. Autant lui dire pourquoi.'),
      ],
    },
  },
  oceSerpent: {
    debut: {
      ou: 'moi',
      acteurs: { itzel: [-1, 0.1], balam: [0.7, -0.4], kanek: [2, 0.6] },
      plans: [
        dit('kanek', 'Leur camp est au bout de la vallée. Des tours, des mages, et notre lanterne au milieu.'),
        dit('balam', 'On ne monte pas sur le Serpent à plumes, Itzel. On lui demande s’il passe par là.'),
        dit('itzel', 'Et s’il dit non ?'),
        dit('balam', 'Personne n’est revenu le raconter.'),
        dit('itzel', 'Parfait. J’ai toujours aimé les premières fois.'),
      ],
    },
    1: {
      ou: 'nid',
      acteurs: { serpent: ['hydra', 'ocelan', 1.9, -1.1], itzel: [-1.2, 0.7], kanek: [-2.7, 1.4] },
      plans: [
        pause(1.4, { camera: { sur: 'serpent', cases: 8 } }),
        dit('itzel', 'Grand Serpent. On a volé ce qui te berçait. Je sais où c’est.'),
        dit('kanek', 'Il te regarde comme un goûter.'),
        dit('itzel', 'Il me regarde comme quelqu’un de pressé. Viens !', { regarde: { itzel: [6, -3], serpent: [6, -3] } }),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { itzel: [-1.2, 0.2], kanek: [-2.6, 1], mira: [1.3, 0], n1: ['villager', 'mage', 2.7, 0.7] },
      plans: [
        dit('itzel', 'Où est le feu ?'),
        dit('mira', 'Parti. Il y a une heure, vers la tour. Je suis désolée. Je m’appelle Mira, je suis son élève.'),
        dit('kanek', 'Son élève ? À qui ?'),
        dit('mira', 'À maître Orsel. Il ne veut pas vous faire la guerre. Il gagne du temps. Une étoile tombe, et il la retient, avec vos feux.'),
        dit('itzel', 'Il aurait pu le dire !'),
        dit('mira', 'C’est aussi ce que je pense. Tenez. J’ai gardé une braise. Une toute petite.'),
        dit('itzel', 'Elle est chaude. Alors rien n’est perdu.'),
      ],
    },
  },

  // =====================================================================================
  // VII. Les Sans-Repos — « Laissez-nous dormir »
  // =====================================================================================
  morReveil: {
    debut: {
      ou: 'moi',
      acteurs: { morven: [-0.8, 0], osselet: [1, 0.4], s1: ['militia', 'mort', 2.5, -0.2] },
      plans: [
        dit('morven', 'Qui a ouvert le volet ?'),
        dit('osselet', 'Personne, maître. C’est la veilleuse. Elle s’est éteinte.'),
        dit('morven', 'On est en quelle année ?'),
        dit('osselet', 'On en a dormi neuf cents.'),
        dit('morven', 'Il m’en restait cent. Cent ! Où est ma crypte ?'),
        dit('osselet', 'Plus loin, maître. Mais il y a des vivants dedans. Ils prennent les couvertures.'),
        dit('morven', 'Les COUVERTURES ? En route.'),
      ],
    },
    1: {
      ou: 'stele',
      acteurs: { morven: [-1, 0.1], osselet: [0.6, 0.7], aubrac: [4.5, -1], ysolde: [5.2, 0.2] },
      plans: [
        dit('osselet', 'Maître, j’ai retrouvé ma main. Et une autre. Je garde les deux ?'),
        va({ aubrac: [1.9, -0.3], ysolde: [2.9, 0.7] }, { vite: 0.9 }),
        dit('aubrac', 'Messire Morven. Aubrac, chevalier. Mort à la bataille du Gué, pour vous servir.'),
        dit('ysolde', 'Et Ysolde. Morte d’ennui, à un banquet.'),
        dit('morven', 'Vous aussi, on vous a réveillés ?'),
        dit('ysolde', 'Tout le monde, Morven. Douze mille personnes. Et pas un seul café.'),
        dit('morven', 'Alors allons fermer cette porte.', { regarde: { morven: [5, -4] } }),
      ],
    },
    fin: {
      ou: 'crypte',
      acteurs: { morven: [-0.8, 0], ysolde: [0.9, -0.5], aubrac: [2.2, 0.4], osselet: [-2.2, 0.8] },
      plans: [
        dit('morven', 'Ma crypte. Mon oreiller. Bonne nuit.'),
        dit('ysolde', 'Morven. Ferme les yeux, pour voir.'),
        dit('morven', '… Ça ne marche pas.'),
        dit('ysolde', 'Sans la veilleuse, personne ne dort. Ni toi, ni les petits, ni ceux de la colline.'),
        dit('aubrac', 'Les vivants croient que c’est nous. Ils viennent avec des pelles.'),
        dit('morven', 'Très bien. On met les petits à l’abri. Ensuite, j’irai dire deux mots à celui qui a soufflé ma bougie.'),
      ],
    },
  },
  morPont: {
    debut: {
      ou: 'moi',
      acteurs: { aubrac: [-0.9, -0.1], morven: [0.8, -0.5], c1: ['pavoisier', 'mort', 1.9, 0.7], c2: ['pavoisier', 'mort', 3.1, 0.1] },
      plans: [
        dit('morven', 'Quatre cercueils. Les plus petits. Ils ne doivent pas avoir peur.'),
        dit('aubrac', 'La colline est calme, mais il faut traverser chez les vivants.'),
        dit('morven', 'Ils vont crier.'),
        dit('aubrac', 'J’ai l’habitude, messire. Je fais cet effet.'),
        va({ aubrac: [3.4, -2], c1: [2.6, -1], c2: [3.8, -0.9] }, { vite: 0.9, camera: { sur: 'aubrac' } }),
      ],
    },
    1: {
      ou: 'gue',
      acteurs: { aubrac: [-0.9, 0], ysolde: [0.8, 0.6], c1: ['pavoisier', 'mort', 2.2, -0.2] },
      plans: [
        dit('aubrac', 'Le Gué. C’est ici que je suis mort. Il y avait plus de monde.'),
        dit('ysolde', 'Il y en a derrière nous. Ils ont des torches. Ils n’ont pas compris, pour les cercueils.'),
        dit('aubrac', 'Le petit du troisième a demandé si on arrivait bientôt.'),
        dit('ysolde', 'Dis-lui que oui.'),
      ],
    },
    fin: {
      ou: 'colline',
      acteurs: { aubrac: [-1.1, 0.3], c1: ['pavoisier', 'mort', -2.5, 1], ankhes: [4.6, -0.4], s1: ['spearman', 'solarien', 5.6, 0.6] },
      plans: [
        va({ ankhes: [1.1, 0], s1: [2.5, 0.7] }, { vite: 1.1, camera: { sur: 'ankhes' } }),
        dit('ankhes', 'Halte ! Qu’est-ce que vous portez là ?'),
        dit('aubrac', 'Des enfants, madame. Ils ont sommeil.'),
        dit('ankhes', '…'),
        dit('ankhes', 'Baissez les lances. Posez-les ici, au soleil du matin. Nous garderons la colline.'),
        dit('aubrac', 'Pourquoi ?'),
        dit('ankhes', 'Parce que quelqu’un nous a volés tous les deux. Et qu’on ne vole pas le sommeil d’un enfant.'),
      ],
    },
  },
  morTour: {
    debut: {
      ou: 'moi',
      acteurs: { morven: [-0.9, 0], ysolde: [0.8, -0.5], aubrac: [2.1, 0.5], osselet: [-2.3, 0.8] },
      plans: [
        dit('ysolde', 'Les fils de lumière vont tous là-bas. Une tour, chez les Astréens.'),
        dit('morven', 'Évidemment. Il y a toujours une tour.'),
        dit('aubrac', 'On assiège, messire ?'),
        dit('morven', 'On frappe à la porte. Fort. Avec un bélier.'),
        dit('osselet', 'Et s’ils n’ouvrent pas ?'),
        dit('morven', 'Osselet, nous avons l’éternité. Eux, non.'),
      ],
    },
    1: {
      ou: 'avant',
      acteurs: { morven: [-0.9, 0.1], aubrac: [0.8, 0.5], ysolde: [2.1, -0.3] },
      plans: [
        dit('aubrac', 'L’avant-poste est tombé. Ils ne se battent pas comme des gens qui ont raison.'),
        dit('ysolde', 'Ils se battent comme des gens qui ont peur. Regarde, ils ne nous surveillent même pas. Ils surveillent le ciel.'),
        dit('morven', 'Raison de plus pour y aller. Je n’aime pas qu’on regarde ailleurs quand je suis en colère.', { regarde: { morven: [5, -4] } }),
      ],
    },
    fin: {
      ou: 'face',
      acteurs: { morven: [-1.1, 0.2], ysolde: [-2.5, 0.9], orsel: [1.1, -0.1], mira: [2.5, 0.6] },
      plans: [
        dit('morven', 'C’est vous, la bougie ?'),
        dit('orsel', 'C’est moi. Orsel, maître de la tour. Pardon de vous avoir réveillé.'),
        dit('orsel', 'Une neuvième étoile tombe sur le monde. Je la retiens depuis treize nuits, avec vos huit feux. Si je lâche, il n’y a plus personne à réveiller.'),
        dit('morven', 'Vous auriez pu demander.'),
        dit('orsel', 'J’ai écrit à tous les peuples, il y a cent ans. Personne n’a répondu.'),
        dit('ysolde', 'Nous, nous dormions.'),
        dit('mira', 'Maître, vous tremblez. Vous ne tiendrez pas une nuit de plus.'),
        dit('morven', 'Petite, il dit vrai, ton maître ? … Alors je vais attendre ici. Assis. J’ai connu pire, comme nuit.'),
      ],
    },
  },

  // =====================================================================================
  // VIII. Les Astréens — « La neuvième étoile »
  // =====================================================================================
  astEleve: {
    debut: {
      ou: 'moi',
      acteurs: { mira: [-1, 0.1], orsel: [0.9, -0.3], g1: ['militia', 'mage', 2.6, 0.6, 1] },
      plans: [
        dit('mira', 'Maître, d’où vient la lumière de la tour ?'),
        dit('orsel', 'Du ciel, Mira. Retourne à tes cartes.'),
        dit('mira', 'J’ai suivi les fils. Ils viennent de huit feux. Et là-bas, les gens ont froid. Ils se battent, maître.'),
        dit('orsel', 'Je sais. Je compte leurs morts chaque soir. C’est moins que tout le monde.'),
        dit('mira', 'Il faut leur dire !'),
        dit('orsel', 'Ils reprendraient leurs feux, et l’étoile tomberait. Gardes, conduisez-la dans sa chambre. Doucement.'),
        dit('mira', 'Non. Cette fois, non.', { regarde: { mira: [5, -3] } }),
        va({ mira: [4.5, -2.6] }, { vite: 1.5, camera: { sur: 'mira' } }),
      ],
    },
    1: {
      ou: 'atelier',
      acteurs: { mira: [-1, 0.3], golem: [1, -0.1], selene: [-2.4, 1.1] },
      plans: [
        dit('mira', 'Pierre-Sept ! Debout, vieux caillou. J’ai besoin de toi.'),
        pause(0.9, { regarde: { golem: 'mira' } }),
        dit('golem', 'PIERRE-SEPT. ÉCOUTE. MIRA.'),
        dit('selene', 'Tu as réparé un golem de guerre toute seule ?'),
        dit('mira', 'Non. Je lui ai raconté des histoires, tous les soirs. Il a fini par se réparer pour entendre la suite.'),
        dit('golem', 'LA SUITE. MAINTENANT.'),
        dit('mira', 'La suite, c’est qu’on s’enfuit. Par la lisière !', { regarde: { mira: [5, -3], golem: [5, -3] } }),
      ],
    },
    fin: {
      ou: 'lisiere',
      acteurs: { mira: [-0.9, 0], golem: [1, 0.3], selene: [-2.2, 0.8] },
      plans: [
        dit('selene', 'On est dehors. Et maintenant ?'),
        dit('mira', 'Maintenant, on leur dit la vérité. À tous. Les Gorvaks, les Boréens, les morts…'),
        dit('selene', 'Ils vont marcher sur la tour.'),
        dit('mira', 'Oui.'),
        dit('golem', 'PIERRE-SEPT. N’AIME PAS. CETTE SUITE.'),
        dit('mira', 'Moi non plus. Mais un secret qui fait mourir des gens, ce n’est plus un secret. C’est un mensonge.'),
      ],
    },
  },
  astTour: {
    debut: {
      ou: 'moi',
      acteurs: { mira: [-1, 0], orsel: [0.8, -0.5], selene: [2, 0.6], golem: [-2.5, 0.7] },
      plans: [
        dit('orsel', 'Tu es revenue.'),
        dit('mira', 'Ils savent tout. Ils arrivent, tous à la fois, et ils sont furieux. Les Gorvaks sont devant.'),
        dit('orsel', 'Si le Sanctuaire tombe cette nuit, l’étoile tombe avec lui.'),
        dit('mira', 'Je sais. Alors je vais le défendre. Ensuite, c’est vous qui m’écouterez.'),
        dit('orsel', 'J’ai peut-être été un mauvais maître, Mira. Mais j’ai eu une bonne élève.'),
      ],
    },
    1: {
      ou: 'moi',
      acteurs: { mira: [-1, 0.2], selene: [0.7, 0.7], e1: ['scout', 'orque', 6, -1.2] },
      plans: [
        va({ e1: [2.9, -0.3] }, { vite: 1, camera: { sur: 'e1' } }),
        dit('e1', 'Grokk vous salue ! Il dit : rendez les feux, ou on prend la tour. Et les assiettes !', { nom: 'Un messager gorvak' }),
        dit('mira', 'Dis-lui qu’il me faut une nuit. Une seule.'),
        dit('e1', 'Il a dit que tu dirais ça. Il a dit : non.', { nom: 'Un messager gorvak' }),
        dit('mira', 'Tous au Sanctuaire !', { regarde: { mira: [-5, -3] } }),
      ],
    },
    fin: {
      ou: 'moi',
      acteurs: { mira: [-0.9, 0.1], grokk: [1.1, -0.1], theron: [2.5, 0.6], orsel: [-2.5, 0.8], ankhes: [3.6, -0.5] },
      plans: [
        dit('grokk', 'Tu tapes bien, pour une petite.'),
        dit('mira', 'Regardez en l’air. Tous. Juste une fois.'),
        dit('theron', 'Par les sept mers… Elle est énorme.', { regarde: { theron: [0, -6], grokk: [0, -6], ankhes: [0, -6] } }),
        dit('orsel', 'Je ne peux plus la tenir. Une lumière volée s’use. J’aurais dû le savoir.'),
        dit('mira', 'Volée, oui. Mais une lumière donnée ? Huit feux, rallumés ensemble, par ceux à qui ils sont ?'),
        dit('ankhes', 'Tu nous demandes de rentrer chez nous, d’allumer un feu… et d’espérer ?'),
        dit('mira', 'Je vous demande de le faire en même temps. Pour une fois.'),
        dit('grokk', 'Ça, on ne l’a jamais essayé.'),
      ],
    },
  },
  astEtoile: {
    debut: {
      ou: 'moi',
      acteurs: { mira: [-1, 0.1], orsel: [0.7, -0.4], golem: [2.2, 0.4], selene: [-2.4, 0.8] },
      plans: [
        dit('orsel', 'Je coupe les fils. Chaque peuple a sa flamme, et trois minutes pour l’allumer.'),
        dit('mira', 'Et nous ?'),
        dit('orsel', 'Nous, nous sommes dessous. Les gardes que la lumière a rendus fous vont venir. Ils voudront m’arrêter.'),
        dit('golem', 'PIERRE-SEPT. RESTE. DEVANT.'),
        dit('mira', 'Trois minutes, maître. Coupez.', { regarde: { mira: [0, -6] } }),
      ],
    },
    1: {
      ou: 'foyer',
      acteurs: { mira: [-1.4, 1.1], orsel: [0.2, 1.6], golem: [1.9, 1.2], sigrid: [-3, 0.4], grokk: [3.2, 0.2], torao: [2.6, -0.8, 0] },
      absents: ['sigrid', 'grokk', 'torao'],
      plans: [
        { feu: 'allume', pause: 1.6, camera: { sur: [0, 0], cases: 7 } },
        dit('mira', 'Le nôtre brûle ! Et là-bas, le phare ! Et le marais, et la jungle !', { regarde: { mira: [6, -4] } }),
        va({ sigrid: [-2.2, 0.6], grokk: [2.9, 0.9], torao: [1, 2.4] }, { vite: 1.2 }),
        dit('sigrid', 'Chez nous, ça brûle. On s’est dit que vous auriez besoin d’un coup de main.'),
        dit('orsel', 'Huit feux. L’étoile se casse… Elle est toute petite, maintenant. Mais il reste ce qu’il y avait dedans.'),
        dit('grokk', 'Il y avait quelque chose DEDANS ?'),
        dit('mira', 'Un Dragon.', { regarde: { mira: [5, -5] } }),
      ],
    },
    fin: {
      ou: 'foyer',
      acteurs: { mira: [-1, 1], orsel: [0.7, 1.3], golem: [2.1, 1], selene: [-2.4, 1.3] },
      plans: [
        dit('selene', 'Il ne bouge plus. Il… il ronronne ?'),
        dit('mira', 'Il tombait depuis mille ans. Il avait juste envie de se poser quelque part.'),
        dit('orsel', 'J’ai fait la guerre à une bête qui cherchait un coin de feu.'),
        dit('mira', 'Vous avez fait ce que vous pouviez, tout seul. C’est ça qui était idiot, maître : tout seul.'),
        dit('golem', 'PIERRE-SEPT. AIME. CETTE FIN.'),
        dit('mira', 'Ce n’est pas tout à fait la fin. Il y a sept peuples qui attendent autour du feu, et personne n’a rien prévu à manger.'),
      ],
    },
    // L'épilogue : quand les huit campagnes sont finies, les huit peuples autour du même foyer.
    epilogue: {
      ou: 'foyer', foyer: true,
      acteurs: {
        mira: [0, -1.9], theron: [-1.9, -1.2], ankhes: [-2.7, 0.2], grokk: [-2, 1.5], hakon: [-0.6, 2.2], torao: [1, 2.1], itzel: [2.3, 1.2], morven: [2.7, -0.3], fifrelin: [1.7, -1.5],
      },
      plans: [
        pause(2, { feu: 'allume', camera: { sur: [0, 0.3], cases: 9 } }),
        dit('theron', 'Huit peuples autour d’un seul feu. Mon père ne m’aurait pas cru.'),
        dit('morven', 'Le mien non plus. Et pourtant, il est là-bas. Il reprend de la soupe.'),
        dit('itzel', 'La braise de la jungle a tout rallumé. Qui la garde, maintenant ?'),
        dit('hakon', 'Nous ! C’est nous qui avons le plus froid.'),
        dit('grokk', 'Non, nous ! C’est nous qu’on a accusés le plus !'),
        dit('ankhes', 'Le soleil a dormi chez nous avant vous tous.'),
        dit('torao', 'Cela ne se règle pas en criant.'),
        dit('fifrelin', 'Alors on n’a qu’à se battre ! … Mais gentiment. Une fois par an.'),
        dit('mira', 'Chaque hiver, les peuples se mesurent. Le meilleur garde la Braise jusqu’à l’hiver suivant. Et personne n’éteint celle des autres.'),
        dit('theron', 'Marché conclu.'),
        dit('grokk', 'Marché conclu. On commence quand ?'),
        pause(2.4, { camera: { sur: [0, 0.3], cases: 11 } }),
      ],
    },
  },
};

/**
 * L'heure de chaque scène, quand ce n'est pas le plein jour : c'est toute la lumière de l'image (js/scenes-ecran.js).
 * Les feux sont morts en une nuit ; on se bat le jour, et l'on parle le soir.
 */
const HEURES = {
  atlPhare: { debut: 'nuit', 1: 'aube' }, atlMarais: { 1: 'soir', fin: 'soir' }, atlHydre: { debut: 'soir', 1: 'nuit', fin: 'nuit' },
  solTombeaux: { debut: 'soir', 1: 'nuit', fin: 'aube' }, solCaravane: { fin: 'soir' }, solSphinx: { debut: 'aube', 1: 'nuit', fin: 'aube' },
  gorCasserole: { fin: 'soir' }, gorPillage: { debut: 'soir', 1: 'nuit', fin: 'aube' }, gorTroll: { debut: 'soir', 1: 'nuit', fin: 'nuit' },
  borBois: { 1: 'soir', fin: 'soir' }, borGeant: { debut: 'soir', 1: 'nuit', fin: 'nuit' }, borTraversee: { debut: 'aube', 1: 'soir', fin: 'nuit' },
  kazVoiles: { debut: 'aube', fin: 'soir' }, kazNinja: { debut: 'aube', 1: 'soir', fin: 'nuit' }, kazDuel: { debut: 'soir', 1: 'nuit', fin: 'aube' },
  oceEtoiles: { debut: 'nuit', 1: 'nuit', 2: 'nuit', fin: 'aube' }, oceJungle: { fin: 'soir' }, oceSerpent: { debut: 'soir', 1: 'nuit', fin: 'nuit' },
  morReveil: { debut: 'nuit', 1: 'nuit', fin: 'nuit' }, morPont: { debut: 'nuit', 1: 'nuit', fin: 'aube' }, morTour: { debut: 'soir', 1: 'nuit', fin: 'nuit' },
  astEleve: { debut: 'soir', 1: 'nuit', fin: 'nuit' }, astTour: { debut: 'nuit', 1: 'nuit', fin: 'nuit' }, astEtoile: { debut: 'nuit', 1: 'nuit', fin: 'aube', epilogue: 'nuit' },
};

/** La scène d'une mission à un moment donné, ou null. */
export function sceneDe(mission, moment) {
  const m = SCENES[mission];
  return (m && m[moment]) || null;
}
export function heureDe(mission, moment) { return (HEURES[mission] && HEURES[mission][moment]) || 'jour'; }
/** Les moments qu'une mission raconte, dans l'ordre. */
export function momentsDe(mission) {
  const m = SCENES[mission] || {};
  return ['debut', '1', '2', 'fin'].filter((k) => m[k]);
}

/** Les textes des scènes, pour les dictionnaires (outils/langues.mjs). */
export function textesATraduire(visite) {
  for (const p of Object.values(PERSONNAGES)) visite(p, 'nom');
  for (const m of Object.values(SCENES)) for (const s of Object.values(m)) for (const p of s.plans) { if (p.dit) visite(p, 'dit'); if (p.nom) visite(p, 'nom'); }
}
