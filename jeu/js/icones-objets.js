// Écrit par atelier-blender/scripts/icones_vers_jeu.py : les pictogrammes rendus en vrais objets, dans l'ordre
// de la planche assets/interface/icones.webp (8 par ligne, cases de 128 pixels). Voir iconeSVG, js/icones.js.
export const PLANCHE_OBJETS = { image: 'assets/interface/icones.webp', case: 128, colonnes: 8, lignes: 11,
  grands: { puits: [0, 1152, 256, 256], ossements: [256, 1152, 256, 256] } };
export const OBJETS = [
  'food', 'wood', 'gold', 'population', 'etoile', 'score', 'pointsDeVie', 'chantier',
  'ouvriers', 'idle', 'attaquer', 'aggressive', 'defensive', 'standGround', 'passive', 'ralliement',
  'cloche', 'chrono', 'detruire', 'garrison', 'sortir', 'ligue', 'cadenas', 'cadenasOuvert',
  'coffre', 'eclat', 'couronne', 'album', 'saison', 'wheelbarrow', 'forging', 'fletching',
  'scaleArmor', 'ecailles', 'ageUp', 'marche', 'rage', 'chaine', 'modeExpress', 'modeClassique',
  'mur', 'maree', 'zenith', 'cri', 'pluie', 'dome', 'portailAstral', 'poussiere',
  'gel', 'haches', 'levee', 'rites', 'petales', 'lames', 'jungle', 'venin',
  'ligue1', 'ligue2', 'ligue3', 'ligue4', 'ligue5', 'ligue6', 'ligue7', 'ligue8',
  'ligue9', 'ligue10',
];
