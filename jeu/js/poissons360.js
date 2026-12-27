// ---------------------------------------------------------------------------
// Les poissons de la vue à 360° : un petit corps en volume, construit ici (le même que celui de l'atelier,
// atelier-blender/scripts/poissons.py), que la carte graphique fait onduler de la tête à la queue. Chargé avec la vue.
// ---------------------------------------------------------------------------

const TOURS = 9, COTES = 8;

/**
 * Le poisson, long d'une unité, la tête vers +x, le ventre en bas : `places`, `facettes`, et pour chaque sommet
 * `parties` — 0 le dos, 1 le ventre, 2 une nageoire — et sa place de la tête (0) à la queue (1). Pure.
 */
export function formeDePoisson() {
  const places = [], parties = [], facettes = [];
  const sommet = (x, y, z, partie) => { places.push(x, y, z); parties.push(partie, 0.5 - x); return places.length / 3 - 1; };
  const epais = (t) => Math.max(0.012, Math.sin(Math.PI * Math.min(1, (t * 1.02) ** 0.62)) ** 0.85 * (1 - 0.55 * t ** 3) + 0.02);
  // Le corps : des anneaux de la bouche à la naissance de la queue ; le ventre est plus clair.
  for (let i = 0; i <= TOURS; i++) {
    const t = i / TOURS, k = epais(t);
    for (let j = 0; j < COTES; j++) {
      const a = (j / COTES) * Math.PI * 2, haut = Math.sin(a);
      sommet(0.5 - 0.86 * t, 0.145 * k * haut * (haut > 0 ? 1 : 0.85), 0.105 * k * Math.cos(a), haut < -0.2 ? 1 : 0);
    }
  }
  for (let i = 0; i < TOURS; i++) for (let j = 0; j < COTES; j++) {
    const a = i * COTES + j, b = i * COTES + ((j + 1) % COTES), c = a + COTES, d = b + COTES;
    facettes.push(a, b, d, a, d, c);
  }
  const voile = (...points) => { const s = points.map((p) => sommet(...p, 2)); for (let i = 1; i < s.length - 1; i++) facettes.push(s[0], s[i], s[i + 1]); };
  // La queue, dressée et un peu ouverte (on la voit aussi de dessus) ; les deux nageoires du devant ; celle du dos.
  voile([-0.34, 0, 0], [-0.6, 0.13, 0.05], [-0.5, 0, 0]);
  voile([-0.34, 0, 0], [-0.5, 0, 0], [-0.6, -0.1, -0.05]);
  for (const cote of [-1, 1]) voile([0.2, -0.01, cote * 0.075], [0.05, -0.05, cote * 0.225], [0.07, -0.01, cote * 0.07]);
  voile([0.22, 0.125, 0], [0.08, 0.215, 0], [-0.08, 0.13, 0], [0.06, 0.1, 0]);
  return { places: new Float32Array(places), parties: new Float32Array(parties), facettes: new Uint16Array(facettes) };
}

/** Tous les poissons à l'écran, dessinés d'un seul coup. `matiere` : matieres.poissons (js/vue360-matieres.js). */
export class Poissons {
  constructor(T, scene, matiere) {
    const f = formeDePoisson(), g = this.g = new T.InstancedBufferGeometry();
    this.T = T; this.place = 0; this.n = 0;
    g.setAttribute('position', new T.BufferAttribute(f.places, 3));
    g.setAttribute('partie', new T.BufferAttribute(f.parties, 2));
    g.setIndex(new T.BufferAttribute(f.facettes, 1));
    this.agrandir(64);
    this.objet = new T.Mesh(g, matiere);
    this.objet.frustumCulled = false; this.objet.renderOrder = 1;
    scene.add(this.objet);
  }

  agrandir(place) {
    const { T, g } = this;
    for (const nom of ['lieu', 'nage']) {
      const a = new T.InstancedBufferAttribute(new Float32Array(place * 4), 4);
      a.setUsage(T.DynamicDrawUsage);
      if (this[nom]) a.array.set(this[nom].array);
      g.setAttribute(nom, this[nom] = a);
    }
    g.dispose();   // (la carte graphique relit la forme avec ses nouvelles places)
    this.place = place;
  }

  /** Un poisson de plus : sa place en cases, sa profondeur, son cap, sa longueur, où en est sa nage, son espèce (0 ou 1). */
  poser(x, z, fond, cap, long, phase, espece) {
    if (this.n >= this.place) this.agrandir(this.place * 2);
    this.lieu.array.set([x, z, cap, long], this.n * 4);
    this.nage.array.set([phase, espece, fond, 0], this.n * 4);
    this.n++;
  }

  envoyer() {
    const { n } = this;
    this.g.instanceCount = n; this.objet.visible = n > 0; this.n = 0;
    if (!n) return;
    for (const a of [this.lieu, this.nage]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
  }
}
