// ---------------------------------------------------------------------------
// Les oiseaux de la vue à 360° (js/oiseaux.js dit où ils sont) : un petit corps et deux ailes à deux articulations, construits
// ici, que la carte graphique fait battre, planer, se replier. Tous d'un seul coup. Chargé avec la vue.
// ---------------------------------------------------------------------------

const TOURS = 8, COTES = 8;
/** Ce qu'est chaque sommet : sa couleur en dépend (matieres.oiseaux, js/vue360-matieres.js). */
export const PARTIES = { dos: 0, ventre: 1, tete: 2, bec: 3, bras: 4, main: 5, queue: 6 };

/**
 * L'oiseau, d'une envergure d'une unité, le bec vers +x, l'aile gauche vers −z : `places`, `facettes`, et par sommet `parties` —
 * ce qu'il est, et sa place le long de l'aile (0 à l'épaule, ±1 au bout ; pour la queue, ±2 et au-delà). Pure.
 */
export function formeDOiseau() {
  const places = [], parties = [], facettes = [], P = PARTIES;
  const sommet = (x, y, z, partie, aile = 0) => { places.push(x, y, z); parties.push(partie, aile); return places.length / 3 - 1; };
  // Le corps, du front à la naissance de la queue ; dessous, le ventre clair.
  const profil = [[0.5, 0.02], [0.44, 0.3], [0.34, 0.52], [0.22, 0.6], [0.06, 0.86], [-0.12, 0.88], [-0.28, 0.6], [-0.42, 0.24], [-0.47, 0.05]];
  for (let i = 0; i <= TOURS; i++) for (let j = 0; j < COTES; j++) {
    const [x, r] = profil[i], a = (j / COTES) * Math.PI * 2, haut = Math.sin(a);
    sommet(x, 0.13 * r * haut + (x > 0.2 ? 0.012 : 0), 0.13 * r * Math.cos(a), haut < -0.3 ? P.ventre : x > 0.24 ? P.tete : P.dos);
  }
  for (let i = 0; i < TOURS; i++) for (let j = 0; j < COTES; j++) {
    const a = i * COTES + j, b = i * COTES + ((j + 1) % COTES), c = a + COTES, d = b + COTES;
    facettes.push(a, b, d, a, d, c);
  }
  const bec = [sommet(0.6, 0.005, 0, P.bec), sommet(0.47, 0.035, 0, P.bec), sommet(0.47, 0, 0.028, P.bec), sommet(0.47, 0, -0.028, P.bec)];
  facettes.push(bec[0], bec[1], bec[2], bec[0], bec[3], bec[1], bec[0], bec[2], bec[3]);
  // Les ailes : le bord d'attaque avance jusqu'au poignet (0,45) puis file vers la pointe ; derrière, les rémiges.
  const aile = [[0.06, 0.17, -0.1], [0.24, 0.2, -0.085], [0.45, 0.215, -0.075], [0.62, 0.19, -0.05], [0.8, 0.12, -0.02], [0.93, 0.045, -0.0], [1, -0.02, -0.03]];
  for (const cote of [-1, 1]) {
    const s = aile.map(([l, av, ar]) => [sommet(av, 0.035, 0, l > 0.58 ? P.main : P.bras, cote * l), sommet((av + ar) / 2, 0.045, 0, l > 0.58 ? P.main : P.bras, cote * l), sommet(ar, 0.035, 0, l > 0.5 ? P.main : P.bras, cote * l)]);
    for (let i = 0; i < s.length - 1; i++) for (let k = 0; k < 2; k++) facettes.push(s[i][k], s[i + 1][k], s[i + 1][k + 1], s[i][k], s[i + 1][k + 1], s[i][k + 1]);
  }
  // La queue, en éventail ; celle de l'hirondelle s'étire et se fend (dans la carte graphique).
  const q = [sommet(-0.38, 0.012, 0, P.queue), ...[-1, -0.5, 0, 0.5, 1].map((k) => sommet(-0.66 + 0.02 * Math.abs(k), 0.012, k * 0.085, P.queue, 2 * k))];
  for (let i = 1; i < q.length - 1; i++) facettes.push(q[0], q[i], q[i + 1]);
  return { places: new Float32Array(places), parties: new Float32Array(parties), facettes: new Uint16Array(facettes) };
}

export class Oiseaux360 {
  constructor(T, scene, matiere) {
    const f = formeDOiseau(), g = this.g = new T.InstancedBufferGeometry();
    this.T = T; this.place = 0; this.n = 0;
    g.setAttribute('position', new T.BufferAttribute(f.places, 3));
    g.setAttribute('partie', new T.BufferAttribute(f.parties, 2));
    g.setIndex(new T.BufferAttribute(f.facettes, 1));
    this.agrandir(64);
    this.objet = new T.Mesh(g, matiere);
    this.objet.frustumCulled = false;
    scene.add(this.objet);
  }

  agrandir(place) {
    const { T, g } = this;
    for (const nom of ['lieu', 'vol']) {
      const a = new T.InstancedBufferAttribute(new Float32Array(place * 4), 4);
      a.setUsage(T.DynamicDrawUsage);
      if (this[nom]) a.array.set(this[nom].array);
      g.setAttribute(nom, this[nom] = a);
    }
    g.dispose();   // (la carte graphique relit la forme avec ses nouvelles places)
    this.place = place;
  }

  /** Un oiseau : sa place et sa hauteur en cases, son cap, son envergure, où en est son aile, son espèce, ce qu'il fait (0 il bat, 1 il plane, 2 debout, 3 il picore). */
  poser(x, y, z, cap, envergure, phase, espece, geste) {
    if (this.n >= this.place) this.agrandir(this.place * 2);
    this.lieu.array.set([x, y, z, cap], this.n * 4);
    this.vol.array.set([phase, espece, envergure, geste], this.n * 4);
    this.n++;
  }

  envoyer() {
    const { n } = this;
    this.g.instanceCount = n; this.objet.visible = n > 0; this.n = 0;
    if (!n) return;
    for (const a of [this.lieu, this.vol]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
  }
}
