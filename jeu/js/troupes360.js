// ---------------------------------------------------------------------------
// Les corps animés de la vue à 360° : troupes, engins et bêtes en vrais modèles,
// que la carte graphique plie os par os.
//
// Un modèle (assets/vue360/<nom>.bin) vient avec ses gestes (<nom>-gestes.bin) :
// pour chaque image de chaque geste, la place de chaque os. Toutes ces poses
// tiennent dans une petite image de nombres, une ligne par pose : la carte y lit
// entre deux lignes, et la pose d'entre deux images ne coûte rien au téléphone.
// Lui ne dit, pour chaque corps, que douze nombres : où il est, vers où il
// regarde, quelle ligne montrer, sous quelle couleur. Tous ceux d'une sorte se
// dessinent d'un seul coup.
//
// D'un geste au suivant, on ne saute pas : la pose qu'on voyait est figée (une
// ligne d'une seconde image, `figees`), et le nouveau geste se fond dessus.
// ---------------------------------------------------------------------------

import * as T from './vendor/trois-vue.min.js';
import { TAILLE_TROUPES } from './config.js';
import { MODELES } from './modele3d.js';
import { acierDeTeinture, reglesDeTeinture, teindrePixels } from './teintures.js';
import { clamp } from './utils.js';

const DEMI = 1016;             // HalfFloatType : un nombre sur deux octets, que la carte sait moyenner (three.js réduit, js/vendor, n'exporte pas son nom)
const OUBLI_POSE = 0.3;        // secondes sans être dessiné : il reprend sans fondu, sa pose d'avant ne dit plus rien
const FONDUS = { mort: 0.12, attaque: 0.12, touche: 0.07, repos: 0.24 };   // secondes ; un coup doit partir net, un repos se prend sans hâte
const FONDU = 0.18;

/** Où en est une position d'image dans son geste, de 0 à 1 (`clip`, `image` : voir positionImage, js/render.js). C'est la part qui se transmet d'une planche au modèle : ils n'ont pas le même nombre d'images. */
export const partDe = (clip, image) => (clip.boucle ? image / clip.images : clip.images > 1 ? image / (clip.images - 1) : 0);

const F = new Float32Array(1), I = new Uint32Array(F.buffer);
/** Un nombre sur seize bits (IEEE 754), arrondi au plus proche. */
export function enDemi(v) {
  F[0] = v;
  const x = I[0], s = (x >>> 16) & 0x8000, e = (x >>> 23) & 255, m = x & 0x7fffff;
  if (e < 103) return s;
  if (e < 113) { const k = 126 - e, p = m | 0x800000; return s | ((p >> k) + ((p >> (k - 1)) & 1)); }
  return s | Math.min(0x7bff, ((e - 112) << 10) + (m >> 13) + ((m >> 12) & 1));
}

/**
 * Les poses d'un modèle, rangées pour la carte graphique : `lignes`, une pose par ligne, et `clips`, où est chaque geste.
 * Une boucle répète sa première image après la dernière : lire entre ces deux-là la referme. Pure : sert aux tests.
 */
export function rangerPoses(gestes, r) {
  const par = r.os * 12, clips = {}, tous = Object.entries(r.gestes), haut = tous.reduce((n, [, [, images, , boucle]]) => n + images + (boucle ? 1 : 0), 0);
  const lignes = new Float32Array(haut * par);
  let ou = 0;
  for (const [nom, [debut, images, duree, boucle, cycle]] of tous) {
    clips[nom] = { nom, debut: ou, images, duree, boucle: !!boucle, cycle };
    lignes.set(gestes.subarray(debut * par, (debut + images) * par), ou * par);
    if (boucle) lignes.set(gestes.subarray(debut * par, (debut + 1) * par), (ou + images) * par);
    ou += images + (boucle ? 1 : 0);
  }
  return { lignes, haut, clips };
}

/** La ligne à lire (sa fraction compte) pour cette part d'un geste. */
export const ligneDe = (clip, part) => clip.debut + (clip.boucle ? (part - Math.floor(part)) * clip.images : clamp(part, 0, 1) * (clip.images - 1));

/** La clé (MODELES, js/modele3d.js) de la troupe qui a ces planches-là : ses règles de teinture sont à ce nom. */
const cles = new Map(Object.entries(MODELES).map(([cle, m]) => [m.src.slice('assets/troupes/'.length, -'.json'.length), cle]));

/** La part d'étoffe du camp d'un point de l'image, de 0 à 1 : l'atelier l'a écrite dans son opacité, 255 pour rien, 128 pour tout. */
export const partDEtoffe = (alpha) => clamp((255 - alpha) / 127, 0, 1);

/** Teint les points d'une image de modèle, sur place (js/teintures.js) : comme sur les planches, l'étoffe du camp ne bouge pas. */
export function teindreModele(p, regles, acier) {
  const avant = p.slice();
  for (let i = 3; i < p.length; i += 4) p[i] = 255;   // (sur une planche, une opacité paire dit l'étoffe : ici elle dit combien)
  teindrePixels(p, regles, acier);
  for (let i = 0; i < p.length; i += 4) {
    const a = avant[i + 3], w = partDEtoffe(a);
    p[i + 3] = a;
    if (w > 0) for (let k = 0; k < 3; k++) p[i + k] = Math.round(p[i + k] + (avant[i + k] - p[i + k]) * w);
  }
}

/**
 * L'image d'une troupe dans la matière d'une teinture du joueur, ou null si elle ne se teint pas. Par bandes, en rendant la main
 * entre deux : un million de points d'un coup arrêterait la partie un instant.
 */
export async function imageTeinte(image, nom, teinture) {
  const cle = cles.get(nom), regles = reglesDeTeinture(teinture, cle), acier = acierDeTeinture(teinture, cle);
  if (!cle || (!regles.length && !acier)) return null;
  const { width: w, height: h } = image, c = document.createElement('canvas'), tout = new Uint8Array(w * h * 4), BANDE = 64;
  c.width = w; c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true });
  if (!g) return null;
  g.drawImage(image, 0, 0);
  for (let y = 0; y < h; y += BANDE) {
    const d = g.getImageData(0, y, w, Math.min(BANDE, h - y)).data;
    teindreModele(d, regles, acier);
    tout.set(d, y * w * 4);
    await new Promise((ok) => setTimeout(ok, 0));
  }
  c.width = c.height = 0;
  const t = new T.DataTexture(tout, w, h, T.RGBAFormat);
  t.colorSpace = T.NoColorSpace; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  t.onUpdate = () => { t.onUpdate = null; t.image = { data: null, width: w, height: h }; };   // copiée sur la carte graphique : la mémoire du téléphone est rendue
  return t;
}

const CORPS = ['position', 'uv', 'attaches', 'parts', 'cotes'], DITS = ['lieu', 'pose', 'etat'];

/** Les corps d'une sorte montrés avec cette liste de facettes : la complète de près, la courte de loin. */
class Rang {
  constructor(scene, f, index, matiere) {
    const g = this.g = new T.InstancedBufferGeometry();
    for (const nom of CORPS) g.setAttribute(nom, f.g.attributes[nom]);
    g.setIndex(index);
    this.n = 0;
    this.objet = new T.Mesh(g, matiere);
    // (Après les ombres et les anneaux posés au sol, qui sans cela passeraient sur leurs pieds ; avant les images dressées.)
    this.objet.frustumCulled = false; this.objet.renderOrder = 2.5; this.objet.matrixAutoUpdate = false; this.objet.visible = false;
    scene.add(this.objet);
  }

  agrandir(place) {
    for (const nom of DITS) {
      const a = new T.InstancedBufferAttribute(new Float32Array(place * 4), 4);
      a.setUsage(T.DynamicDrawUsage);
      if (this[nom]) a.array.set(this[nom].array);
      this.g.setAttribute(nom, this[nom] = a);
    }
  }

  envoyer() {
    const { n, objet, g } = this;
    this.n = 0; g.instanceCount = n; objet.visible = n > 0;
    if (!n) return;
    for (const nom of DITS) { const a = this[nom]; a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
  }
}

/** Toutes les troupes, ou toutes les bêtes, d'une sorte. `f` : son modèle prêt (Vue360.forme). */
export class Troupeau {
  constructor(vue, f) {
    const { lignes, haut, clips } = rangerPoses(f.gestes, f.r), large = f.r.os * 3;
    f.gestes = null;   // (rangées ici, elles n'ont pas à rester deux fois en mémoire)
    this.vue = vue; this.f = f; this.clips = clips; this.lignes = lignes; this.par = f.r.os * 12; this.nombre = 0;
    // (Une foulée se compte à l'échelle du jeu, comme celle des planches : sans quoi ses pieds glisseraient.)
    for (const c of Object.values(clips)) if (c.cycle) c.cycle *= TAILLE_TROUPES;
    /** De quoi choisir un geste (Renderer.poseModele3D) quand les planches de la troupe ne sont pas là. */
    this.fiche = { clips, cycle: clips.marche?.cycle, poses: clips.construire ? clips : null, ombre: null };
    const demis = new Uint16Array(lignes.length);
    for (let i = 0; i < demis.length; i++) demis[i] = enDemi(lignes[i]);
    this.poses = new T.DataTexture(demis, large, haut, T.RGBAFormat, DEMI);
    this.poses.magFilter = this.poses.minFilter = T.LinearFilter; this.poses.needsUpdate = true;
    this.poses.onUpdate = () => { this.poses.onUpdate = null; this.poses.image = { data: null, width: large, height: haut }; };
    this.gardes = [];   // à qui est chaque ligne de `figees`
    this.matiere = vue.matieres.corps(f, this.poses, null);
    this.reserver(16);
    this.pres = new Rang(vue.scene, f, f.g.index, this.matiere);
    this.loin = f.loin ? new Rang(vue.scene, f, f.loin.index, this.matiere) : null;
    this.place = 0; this.agrandir(16);
    /** Ce qu'il pèse sur la carte graphique : son image (et sa teinte) avec ses réductions, sa forme, ses poses. */
    const { width: w = 1024, height: h = 1024 } = f.image.image || {};
    this.octets = w * h * 5.33 * (f.teinte ? 2 : 1) + f.r.n * 23 + f.r.i * 2 + demis.length * 2;
    this.vu = vue.temps || 0;
  }

  /** De la place pour `n` poses figées. */
  reserver(n) {
    const avant = this.figees, large = this.f.r.os * 3;
    this.fige = new Float32Array(n * this.par);
    if (avant) { this.fige.set(avant.image.data); avant.dispose(); }
    this.figees = new T.DataTexture(this.fige, large, n, T.RGBAFormat, T.FloatType);
    this.figees.magFilter = this.figees.minFilter = T.NearestFilter; this.figees.needsUpdate = true;
    this.matiere.uniforms.figees.value = this.figees;
    this.gardes.length = n;
  }

  agrandir(place) {
    // (Les deux listes partagent leurs sommets : on oublie les deux ensemble, et la carte graphique les relit avec leurs nouvelles places.)
    for (const r of [this.pres, this.loin]) if (r) r.agrandir(place);
    for (const r of [this.pres, this.loin]) if (r) r.g.dispose();
    this.place = place;
  }

  /** Fige la pose que montrait `e` à l'image d'avant : le geste suivant se fondra dessus. */
  figer(e) {
    const { par, lignes } = this, neuve = !(e.ligne >= 0);
    if (neuve) {
      const { gardes } = this, t = this.vue.temps;
      let k = 0;
      while (k < gardes.length && gardes[k] && t - gardes[k].t < OUBLI_POSE) k++;
      if (k === gardes.length) this.reserver(k * 2);
      if (gardes[k]) gardes[k].ligne = -1;   // (parti en plein fondu : tué, ou sorti du cadre)
      gardes[k] = e; e.ligne = k;
    }
    const i = Math.floor(e.rang), q = e.rang - i, a = i * par, b = q > 0 ? a + par : a, o = e.ligne * par, { fige } = this, w = neuve ? 1 : e.fondu * e.fondu * (3 - 2 * e.fondu);
    for (let k = 0; k < par; k++) { const v = lignes[a + k] + (lignes[b + k] - lignes[a + k]) * q; fige[o + k] = w === 1 ? v : fige[o + k] + (v - fige[o + k]) * w; }
    this.figees.needsUpdate = true;
  }

  lacher(e) { if (e.ligne >= 0) { if (this.gardes[e.ligne] === e) this.gardes[e.ligne] = null; e.ligne = -1; } }

  /**
   * Un corps de plus dans l'image. `e` : ce qu'on retient de lui d'une image à l'autre. `geste`, et où il en est (`part`, de 0
   * à 1) ; `x`, `y`, `z`, en cases ; `cap`, vers où il regarde ; `taille`, en cases par mètre de l'atelier.
   * `camp` : 0, l'image telle quelle (bleue) ; 1, son étoffe passée au rouge ; 2, la teinture du joueur.
   * `force` : il s'efface, quand elle baisse ; `toit` : la hauteur du plafond, qui cache ce qui dépasse ; `leger` : vu de loin.
   */
  poser(e, geste, part, x, y, z, cap, taille, camp = 0, force = 1, toit = Infinity, leger = false) {
    const clip = this.clips[geste] || this.clips.repos || this.clips.marche, { temps, dt } = this.vue;
    if (e.troupeau !== this || !(temps - e.t < OUBLI_POSE)) { e.troupeau?.lacher(e); e.troupeau = this; e.ligne = -1; e.fondu = 1; } else {
      let saut = part - e.part;
      if (clip.boucle) saut -= Math.round(saut);
      // (Le même geste repris du début — deux coups qui se suivent — saute lui aussi, d'une pose à l'autre.)
      if (e.clip !== clip || Math.abs(saut) > 0.34) { this.figer(e); e.fondu = 0; e.duree = FONDUS[clip.nom] || FONDU; }
    }
    e.clip = clip; e.part = part; e.t = temps; e.rang = ligneDe(clip, part); e.image = this.vue.image;
    if (e.fondu < 1) { e.fondu = Math.min(1, e.fondu + (dt || 0) / e.duree); if (e.fondu === 1) this.lacher(e); }
    const r = leger && this.loin ? this.loin : this.pres;
    if (r.n >= this.place) this.agrandir(this.place * 2);
    const o = 4 * r.n++, L = r.lieu.array, P = r.pose.array, E = r.etat.array;
    L[o] = x; L[o + 1] = y; L[o + 2] = z; L[o + 3] = cap;
    P[o] = e.rang; P[o + 1] = Math.max(0, e.ligne); P[o + 2] = e.fondu * e.fondu * (3 - 2 * e.fondu); P[o + 3] = taille * this.f.r.echelle;
    E[o] = force; E[o + 1] = camp; E[o + 2] = toit < 1e3 ? toit : 1e3; E[o + 3] = 0;
  }

  envoyer() {
    this.nombre = this.pres.n + (this.loin ? this.loin.n : 0);
    if (this.nombre) this.vu = this.vue.temps;
    this.pres.envoyer(); if (this.loin) this.loin.envoyer();
  }

  /** Rend sa mémoire : plus personne de cette sorte n'est en jeu (Vue360.menage). */
  jeter() {
    for (const r of [this.pres, this.loin]) if (r) { this.vue.scene.remove(r.objet); r.g.dispose(); }
    this.matiere.dispose(); this.poses.dispose(); this.figees.dispose();
    this.f.image.dispose(); if (this.f.teinte) this.f.teinte.dispose();
  }
}

/**
 * Un corps qu'on ne voit pas, dessiné une fois pour rien à l'ouverture de la vue : la carte graphique prépare ainsi ce que tous
 * partagent, et la première troupe à arriver n'arrête pas l'image.
 */
export function amorce(vue) {
  const g = new T.InstancedBufferGeometry(), point = (type) => { const t = new T.DataTexture(type === T.FloatType ? new Float32Array(4) : new Uint8Array(4), 1, 1, T.RGBAFormat, type); t.needsUpdate = true; return t; };
  for (const [nom, k, C] of [['position', 4, Uint16Array], ['uv', 2, Uint16Array], ['attaches', 4, Uint8Array], ['parts', 4, Uint8Array], ['cotes', 3, Int8Array]]) g.setAttribute(nom, new T.BufferAttribute(new C(3 * k), k, nom !== 'attaches'));
  for (const nom of DITS) g.setAttribute(nom, new T.InstancedBufferAttribute(new Float32Array(4), 4));
  g.setIndex(new T.BufferAttribute(new Uint16Array([0, 1, 2]), 1)); g.instanceCount = 0;
  const [image, poses] = [point(T.UnsignedByteType), point(T.FloatType)], o = new T.Mesh(g, vue.matieres.corps({ r: { min: [0, 0, 0], max: [1, 1, 1] }, image }, poses, poses));
  o.frustumCulled = false; o.renderOrder = 2.5;
  vue.scene.add(o);
  return { objet: o, jeter() { image.dispose(); poses.dispose(); } };
}
