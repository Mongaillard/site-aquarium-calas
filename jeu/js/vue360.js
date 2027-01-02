// ---------------------------------------------------------------------------
// La vue à 360° : la partie en cours, montrée en vraie 3D. Bâtiments, arbres,
// filons et navires sont les modèles de l'atelier Blender ; le sol, celui que
// peint la vue classique.
//
// Les troupes et les bêtes sont des modèles aussi, que la carte graphique plie os
// par os (js/troupes360.js). Une troupe dont le modèle n'est pas arrivé — ou pas
// encore fait — est l'image de sa planche, dressée, tournée selon la caméra.
//
// Rien ici ne touche à la partie : comme Renderer (render.js), on regarde le
// monde et on le dessine. On passe d'une vue à l'autre à tout moment
// (Game.basculerVue, main.js) : même endroit, même zoom, mêmes gestes.
//
// Deux toiles par-dessus celle du jeu : la 3D, et une transparente pour ce qui
// se lit à plat (barres de vie, ordres, cadre de sélection), que remplissent les
// mêmes dessins que la vue classique, posés au bon endroit de l'écran.
//
// Chargé seulement à la première demande : three.js et les modèles pèsent
// plusieurs mégaoctets, dont une partie sans vue à 360° n'a que faire.
// ---------------------------------------------------------------------------

import * as T from './vendor/trois-vue.min.js';
import { tailleDe } from './traces.js';
import { corpsDe, poseBete, resteDe } from './betes.js';
import { BUILDING_TYPES, TAILLE_NAVIRES, TAILLE_TROUPES, TILE, UNIT_TYPES } from './config.js';
import { insister, lireFichier } from './chargement.js';
import { ESPECES as ARBRES, nomDeLArbre } from './climats.js';
import { ECHELLE_DECOR } from './decor.js';
import { BLOCK, TERRAIN } from './map.js';
import { decodeGestes, decodeModele, toitsDe, PAS_TOIT } from './modele360.js';
import { amorce, imageTeinte, partDe, Troupeau } from './troupes360.js';
import { ESPECES, Oiseaux, OMBRE_X, OMBRE_Y, PICORE, PLANE } from './oiseaux.js';
import { COTES, etapeDe, frisson, versDe } from './abattage.js';
import { coteDessine, etatDe, futDe } from './arbres-dessin.js';
import { Oiseaux360 } from './oiseaux360.js';
import { Poissons } from './poissons360.js';
import { DEMI_PASSERELLE, hauteurDuPont, hauteurSurLaPlanche, plancheDeBois } from './passerelle.js';
import { Remparts360 } from './remparts360.js';
import { morceau, partArrivee } from './reserve.js';
import {
  EMPREINTES, EMPREINTE_A_PIED, FOG_MARGE, DORE_DU_REPERE, FOYER, imagesDePosition, imagesDuFoyer, pivotDe, positionImage, rangImage, RECOUVREMENT, grandeurDe, TRONCON,
  SOUS_TERRE,
} from './render.js';
import { alea, capMontre, SILLAGE_DUREE, suivreSillage } from './rendu-mer.js';
import { dessinerEclair } from './sorts.js';
import { carteDe, reliefDe } from './devant.js';
import { caseDirection, dessinBatiment, imagePourJoueur, nomDeTroupe, PORTS, spriteDe, troupesADecharger } from './sprites.js';
import { Tour } from './tour.js';
import { clamp } from './utils.js';
import { altitudeDe } from './vol.js';
import { atelier, communs } from './vue360-matieres.js';

const DOSSIER = 'assets/vue360/';
const METRE = 25.65 / TILE;            // un mètre de l'atelier, en cases (les images du jeu ont la même échelle)
const BATI = 13 / TILE;                // un bâtiment est réduit de moitié, comme ses images
const COUCHE = 0.643;                  // le sol tel que les images du jeu l'écrasent (vu à 40°)
const DRESSE = 0.766;                  // et la hauteur, dans ces mêmes images
const AUTOUR = [[0, 0], [1.5, 0], [-1.5, 0], [0, 1.5], [0, -1.5], [1, 1], [-1, 1], [1, -1], [-1, -1]];   // où tâter le toit autour d'une troupe (cases de toitsDe)
const OUBLI = 10;                      // secondes sans servir : une image de troupe quitte la carte graphique
const DEMI_TOUR = Math.PI / 4;
const OUBLI_TROUPE = 45;               // … et le modèle d'une troupe dont plus personne n'est en vie
const BUDGET_TROUPES = 96 * 1048576;   // octets : au-delà, les modèles de troupe qu'on n'a pas vus depuis longtemps s'en vont aussi (ils reviennent du cache)
const DE_FRONT = 3;                    // modèles de troupe demandés à la fois : chacun, à l'arrivée, prend quelques millisecondes à l'image
const PATIENCE = 1500;                 // ms : à l'ouverture, ce qu'on laisse aux troupes sous nos yeux pour arriver, le reste étant prêt
const PASSAGE = 0.25;                  // secondes : l'image d'une troupe s'efface sur son corps, qui vient d'arriver
const FINESSE_TROUPE = 66;             // points d'écran par case, en dessous desquels sa version légère suffit (si le modèle en a une)

/** Les autres peuples ont leurs propres modèles : le même nom, précédé de celui du peuple. */
const PREFIXES = { solarien: 'solariens-', orque: 'orques-', mage: 'mages-', boreen: 'boreens-', mort: 'morts-', samourai: 'samourais-', ocelan: 'ocelans-' };
/** Le modèle de chaque bâtiment (celui des Atlantes ; les autres, voir PREFIXES). */
const MODELES = {
  towncenter: 'centre-ville', barracks: 'caserne', archery: 'archerie', stable: 'ecurie', siege: 'atelier-siege', blacksmith: 'forge', temple: 'temple',
  house: 'maison', mill: 'moulin', lumbercamp: 'camp-bucherons', miningcamp: 'camp-mineurs', farm: 'ferme', tower: 'tour-guet', port: 'port-nord-ouest',
  mur: 'remparts', portail: 'remparts',   // toutes leurs pièces en un modèle : js/remparts360.js
};
/** Les bêtes (js/betes.js dit laquelle est à l'écran). */
const BETES = { deer: 'cerf', doe: 'biche', pig: 'cochon' };
const NAVIRES = { bateauPeche: 'bateau-peche', trireme: 'trireme', grandNavire: 'grand-navire' };
/** Les peuples qui ont leur propre flotte ; les autres naviguent sur celle des Atlantes. */
const FLOTTES = { boreen: { bateauPeche: 'nor-barque', trireme: 'nor-drakkar', grandNavire: 'nor-grand-drakkar' }, mort: { bateauPeche: 'mor-barque', trireme: 'mor-galere', grandNavire: 'mor-vaisseau' }, samourai: { bateauPeche: 'sam-barque', trireme: 'sam-jonque', grandNavire: 'sam-chateau-flottant' }, ocelan: { bateauPeche: 'jun-barque', trireme: 'jun-pirogue', grandNavire: 'jun-temple' } };
/** Ce que le décor a de couché : cuit dans le sol. Tout le reste s'y dresse. */
const A_PLAT = new Set(['nenuphar', 'couvre', 'galet']);

const carre = new T.PlaneGeometry(1, 1);
/** Une planche d'une case : le bois de js/passerelle.js dessus et dessous, sa tranche tout autour. */
function formeDePlanche(bois) {
  const g = new T.BufferGeometry(), v = [], t = [], n = [];
  const face = (coins, uv) => { const d = v.length / 3; for (const c of coins) v.push(...c); t.push(...uv); n.push(d, d + 1, d + 2, d, d + 2, d + 3); };
  face([[0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1]], [0, 0, 1, 0, 1, 1, 0, 1]);
  face([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], [0, 0, 1, 0, 1, 1, 0, 1]);
  for (const z of [0, 1]) face([[0, 0, z], [1, 0, z], [1, 1, z], [0, 1, z]], [0, 0.10, 1, 0.10, 1, 0.02, 0, 0.02]);   // (le longeron)
  for (const x of [0, 1]) face([[x, 0, 0], [x, 0, 1], [x, 1, 1], [x, 1, 0]], [0.03, 0, 0.03, 1, 0.05, 1, 0.05, 0]);
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(v), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(t), 2)); g.setIndex(n);
  const image = new T.Texture(bois);
  image.flipY = false; image.colorSpace = T.NoColorSpace; image.minFilter = T.LinearMipmapLinearFilter; image.magFilter = T.LinearFilter; image.anisotropy = 4; image.needsUpdate = true;
  const l = DEMI_PASSERELLE / TILE;
  return { g, image, r: { min: [0, -0.07, -l], max: [1, 0, l], troue: false }, rayon: 2 };
}
const auSol = new T.BufferGeometry();   // un carré d'une case couché, de son angle nord-ouest à son angle sud-est
auSol.setAttribute('position', new T.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1]), 3));
auSol.setAttribute('uv', new T.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2));
auSol.setIndex([0, 3, 1, 1, 3, 2]);

/** Les pièces d'un arbre abattu, parmi ce qui pousse : « tronc:long-feuillu » (toutes dans le modèle « troncs », jeu/atelier troncs.py). */
const TRONC = 'tronc:', HAUT = new T.Vector3(0, 1, 0);
const POSE = { M: new T.Matrix4(), q: new T.Quaternion(), v: new T.Vector3(), s: new T.Vector3(), axe: new T.Vector3() };
/** Une ombre au bord fondu, pour ce qui n'a pas la sienne. */
function ombreDouce() {
  const c = document.createElement('canvas'); c.width = 64; c.height = 64;
  const g = c.getContext('2d'), d = g.createRadialGradient(32, 32, 6, 32, 32, 31);
  d.addColorStop(0, 'rgba(0,0,0,1)'); d.addColorStop(0.5, 'rgba(0,0,0,.72)'); d.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = d; g.fillRect(0, 0, 64, 64);
  const t = new T.CanvasTexture(c); t.flipY = false; return t;
}

const hexa = new Map();
/** Une couleur « #rrggbb » en trois nombres de 0 à 1. */
function rvb(c) {
  let v = hexa.get(c);
  if (!v) { const n = parseInt(c.slice(1), 16); hexa.set(c, v = [(n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]); }
  return v;
}

/** Un lot d'images (ou de marques) d'une même planche, remis à zéro à chaque image et dessiné d'un seul coup. */
class Lot {
  constructor(scene, matiere, noms, rang) {
    this.noms = noms; this.place = 0; this.n = 0; this.vu = 0;
    this.objet = new T.Mesh(new T.InstancedBufferGeometry(), matiere);
    this.objet.frustumCulled = false; this.objet.renderOrder = rang;
    this.scene = scene; scene.add(this.objet);
    this.agrandir(32);
  }

  agrandir(place) {
    const g = new T.InstancedBufferGeometry(), avant = this.t;
    // (Une copie du carré pour chaque lot : jeter un lot efface ses tampons, et les autres dessineraient dans le vide.)
    g.index = carre.index.clone(); g.setAttribute('position', carre.attributes.position.clone()); g.setAttribute('uv', carre.attributes.uv.clone());
    this.t = this.noms.map((nom, i) => {
      const a = new T.InstancedBufferAttribute(new Float32Array(place * 4), 4);
      a.setUsage(T.DynamicDrawUsage);
      if (avant) a.array.set(avant[i].array);
      g.setAttribute(nom, a);
      return a;
    });
    this.objet.geometry.dispose(); this.objet.geometry = g; this.place = place;
  }

  vider() { this.n = 0; }

  /** Trois fois quatre nombres : ce qu'ils disent dépend de la matière du lot. */
  poser(a, b, c, d, e, f, g, h, i, j, k, l) {
    if (this.n >= this.place) this.agrandir(this.place * 2);
    const o = 4 * this.n++, [p, q, r] = this.t, P = p.array, Q = q.array, R = r.array;
    P[o] = a; P[o + 1] = b; P[o + 2] = c; P[o + 3] = d;
    Q[o] = e; Q[o + 1] = f; Q[o + 2] = g; Q[o + 3] = h;
    R[o] = i; R[o + 1] = j; R[o + 2] = k; R[o + 3] = l;
  }

  envoyer() {
    this.objet.visible = this.n > 0; this.objet.geometry.instanceCount = this.n;
    if (!this.n) return;
    for (const a of this.t) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 4); a.needsUpdate = true; }
  }

  jeter() { this.scene.remove(this.objet); this.objet.geometry.dispose(); this.objet.material.dispose(); }
}

/** Les octets d'une image, prêts pour la carte graphique : décodés à part quand le téléphone sait faire, par une `<img>` sinon. */
async function imageDe(octets) {
  const image = new Blob([octets], { type: 'image/webp' });
  try { return await createImageBitmap(image, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch { /* l'autre chemin */ }
  const im = new Image(), adresse = URL.createObjectURL(image);
  try { await new Promise((ok, non) => { im.onload = ok; im.onerror = () => non(new Error('image illisible')); im.src = adresse; }); } finally { URL.revokeObjectURL(adresse); }
  return im;
}

export class Vue360 {
  /** `rendu` : le Renderer de la partie. Lève une erreur si ce téléphone n'a pas de quoi dessiner en 3D. */
  constructor(rendu) {
    this.rendu = rendu; this.monde = rendu.world; this.camera = rendu.camera;
    this.tour = new Tour(rendu.camera);
    const poser = (nom) => {
      const c = document.createElement('canvas');
      c.className = nom; c.setAttribute('aria-hidden', 'true');
      rendu.canvas.after(c);
      return c;
    };
    this.calque = poser('vue360 vue360-calque'); this.toile = poser('vue360');
    this.ctx = this.calque.getContext('2d');
    try {
      this.gl = new T.WebGLRenderer({ canvas: this.toile, antialias: true, powerPreference: 'high-performance' });
    } catch (e) { this.toile.remove(); this.calque.remove(); throw e; }
    this.gl.outputColorSpace = T.LinearSRGBColorSpace;   // les images sont déjà développées : montrées telles quelles
    this.gl.sortObjects = true;
    this.toile.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.perdue = true; if (this.surPerte) this.surPerte(); });
    this.densite = Math.min(2, rendu.dprForce || window.devicePixelRatio || 1);
    this.finesse = 26;                                   // jusqu'à cette distance, les arbres en feuilles fines
    this.scene = new T.Scene(); this.oeil = new T.PerspectiveCamera(32, 1, 0.5, 400);
    this.scene.matrixWorldAutoUpdate = false;

    const { map } = this.monde;
    this.commun = communs(map.w, map.h, FOG_MARGE);
    this.matieres = atelier(this.commun);
    this.utile = () => !this.jetee; this.registre = {}; this.formes = new Map(); this.images = new Map();
    this.lots = new Map(); this.objets = new Map(); this.sols = new Map(); this.ombres = new Map();
    this.remparts = new Remparts360(this);
    this.troupeaux = new Map(); this.tombes = new WeakMap(); this.enChemin = 0; this.bois = new Map(); this.image = 0; this.lentes = 0; this.mesure = { n: 0, t: 0 };

    const voile = rendu.fogMasque;
    this.voile = new Uint8Array(voile.W * voile.H);
    const t = new T.DataTexture(this.voile, voile.W, voile.H, T.RedFormat);
    t.magFilter = t.minFilter = T.LinearFilter; t.unpackAlignment = 1;
    this.commun.voile.value = this.voileT = t; this.voileSale = true;

    const eau = new Uint8Array(map.w * map.h);
    for (let i = 0; i < eau.length; i++) eau[i] = map.terrain[i] === TERRAIN.WATER ? 255 : 0;
    this.eau = new T.DataTexture(eau, map.w, map.h, T.RedFormat);
    this.eau.magFilter = this.eau.minFilter = T.LinearFilter; this.eau.unpackAlignment = 1; this.eau.needsUpdate = true;

    const ciel = new T.Mesh(new T.SphereGeometry(1, 24, 16), this.matieres.ciel());
    ciel.renderOrder = -2; ciel.frustumCulled = false;
    const L = 420, plan = new T.PlaneGeometry(L, L);
    plan.rotateX(-Math.PI / 2); plan.translate(map.w / 2, -0.06, map.h / 2);
    const fond = new T.Mesh(plan, this.matieres.fond());
    fond.renderOrder = -1; fond.frustumCulled = false;
    this.scene.add(ciel, fond);
    this.marques = this.lot('marques', () => this.matieres.marques(), ['lieu', 'forme', 'teinte'], 2);
    this.tailler();
  }

  // --- Chargement ------------------------------------------------------------

  /**
   * Tout ce qu'il faut pour une première image : le registre, les modèles de ce qu'on a sous les yeux, le sol. Un fichier
   * qui n'arrive pas est redemandé aussi longtemps qu'il le faut (tant que `utile()`) : ouverte sans ses modèles, la vue
   * dressait à leur place les images de la vue classique, la même façade sous tous les angles, et pour toute la partie.
   */
  async preparer(avance = () => {}, utile = () => true) {
    this.utile = () => !this.jetee && utile();
    this.registre = await lireFichier(`${DOSSIER}modeles.json`, 'json', { utile: this.utile });
    const noms = new Set();
    for (const b of this.monde.buildings) if (this.seVoit(b)) noms.add(this.modeleDe(b)?.nom);
    const batis = [...noms].filter((n) => this.registre[n]);
    for (const u of this.monde.units) if (!u.dead && u.def.naval && this.seVoit(u)) noms.add(this.navireDe(u.type, u.player.civ)); else if (!u.dead && u.isAnimal && this.seVoit(u)) noms.add(BETES[u.aspect]);
    for (const res of this.monde.map.resources.values()) if (this.connu(res.tx, res.ty)) noms.add(this.modeleDeRessource(res));
    const liste = [...noms].filter((n) => n && this.registre[n]);
    // La jauge : des modèles prêts, et, quand ils viennent en paquets, tout ce qui est déjà arrivé d'eux.
    const P = this.registre.paquets, fichiers = liste.flatMap((n) => { const r = this.registre[n]; return [`${n}.bin`, `${r.image}.webp`, r.ombre && `${n}-ombre.webp`, r.gestes && `${n}-gestes.bin`]; }).filter(Boolean);
    let fait = 0, raison = null;
    // Les troupes sous nos yeux viennent en même temps, mais on ne les attend guère : leurs images les remplacent.
    const troupes = Promise.all([...new Set(this.monde.units.filter((u) => this.enTroupe(u) && this.seVoit(u)).map((u) => nomDeTroupe(u.type, u.player.civ)))].filter((n) => this.registre[n]?.troupe).map((n) => this.forme(n).catch(() => {})));
    const montrer = () => { const prets = fait / Math.max(1, liste.length); avance(P ? 0.8 * partArrivee(P, fichiers) + 0.2 * prets : prets); };
    const pouls = P ? setInterval(montrer, 250) : 0;
    try { await Promise.all(liste.map((n) => this.forme(n).catch((e) => { raison = e; }).then(() => { fait++; montrer(); }))); } finally { clearInterval(pouls); }
    if (!this.utile()) return;
    // Arrivés, mais ce téléphone n'en a su lire aucun : mieux vaut la vue classique que des façades qui tournent avec nous.
    if (raison && batis.length && batis.every((n) => this.formes.get(n).absent)) throw new Error('3D-1', { cause: raison });
    await Promise.race([troupes, new Promise((ok) => setTimeout(ok, PATIENCE))]);
    if (!this.utile()) return;
    this.amorce ||= amorce(this);
    // Le sol sous les yeux, puis une image pour rien : la carte graphique prépare tout avant qu'on ne le montre.
    // (La partie continue pendant ce temps, en vue classique : sa caméra ne nous est prêtée que le temps de cette image.)
    for (let i = 0; i < 60 && !this.jetee && this.majSols(3); i++) await new Promise((ok) => setTimeout(ok, 0));
    if (this.jetee) return;
    this.camera.tour = this.tour;
    try { this.dessiner(0); } finally { this.camera.tour = null; this.amorce.objet.visible = false; }
  }

  /** Les octets d'un fichier de la vue. Un hébergement qui compte les fichiers les reçoit en paquets, gardés sur le téléphone (js/reserve.js). */
  octets(fichier) {
    const P = this.registre.paquets;
    return P?.ou[fichier] ? morceau(P, fichier, this.utile) : lireFichier(DOSSIER + fichier, 'arrayBuffer', { utile: this.utile });
  }

  /** L'image d'un fichier de la vue, sur la carte graphique. */
  peinture(nom) {
    if (!this.images.has(nom)) {
      const image = this.octets(`${nom}.webp`).then(imageDe).then((im) => {
        const t = new T.Texture(im);
        t.flipY = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true;
        t.onUpdate = () => { t.onUpdate = null; im.close?.(); };   // copiée sur la carte graphique : la mémoire du téléphone est rendue
        return t;
      });
      image.catch(() => this.images.delete(nom));   // (à redemander, pas à garder)
      this.images.set(nom, image);
    }
    return this.images.get(nom);
  }

  /** Un modèle prêt à servir : `{ g, r, image, ombre }`. */
  forme(nom) {
    let f = this.formes.get(nom);
    if (!f) {
      f = { pret: false, attente: null, g: null };
      this.formes.set(nom, f);
      f.attente = insister(async () => {
        const r = this.registre[nom], [octets, image, ombre, os] = await Promise.all([
          this.octets(`${nom}.bin`), this.peinture(r.image), r.ombre ? this.peinture(`${nom}-ombre`) : null, r.gestes ? this.octets(`${nom}-gestes.bin`) : null]);
        const m = await decodeModele(octets, r), g = new T.BufferGeometry();
        g.setAttribute('position', new T.BufferAttribute(m.places, 4, true)); g.setAttribute('uv', new T.BufferAttribute(m.points, 2, true)); g.setIndex(new T.BufferAttribute(m.facettes, 1));
        if (m.attaches) { g.setAttribute('attaches', new T.BufferAttribute(m.attaches, 4)); g.setAttribute('parts', new T.BufferAttribute(m.parts, 4, true)); g.setAttribute('cotes', new T.BufferAttribute(m.cotes, 3, true)); }
        const gestes = os ? await decodeGestes(os, r) : null, teinture = r.troupe && this.rendu.teinture;
        // (La teinture du joueur ne sert qu'aux troupes de son peuple.)
        const teinte = teinture && Object.keys(UNIT_TYPES).some((type) => nomDeTroupe(type, this.monde.players[this.monde.humanIndex]?.civ) === nom) ? await imageTeinte(image.image, nom, teinture).catch(() => null) : null;
        let loin = null;   // les mêmes sommets, bien moins de facettes : pour quand on le voit de loin
        if (m.legeres) { loin = new T.BufferGeometry(); loin.setAttribute('position', g.attributes.position); loin.setAttribute('uv', g.attributes.uv); loin.setIndex(new T.BufferAttribute(m.legeres, 1)); }
        Object.assign(f, { g, loin, r, image, ombre, gestes, teinte, pret: true, rayon: Math.hypot(...r.max.map((v, i) => Math.max(Math.abs(v), Math.abs(r.min[i])))) });
        return f;
      }, { fois: 3, utile: this.utile });
      f.attente.catch((e) => { f.absent = true; if (this.utile()) console.warn('Vue à 360° :', nom, e); });   // (arrivé, mais illisible : l'image du jeu le remplace, voir silhouette)
    }
    return f.attente;
  }

  /** Le modèle s'il est là, sinon null — et il est demandé. */
  formePrete(nom) {
    if (!nom || !this.registre[nom]) return null;
    const f = this.formes.get(nom);
    if (f) return f.pret ? f : null;
    this.forme(nom);
    return null;
  }

  // --- Taille, entrée, sortie --------------------------------------------------

  tailler() {
    const { width: w, height: h } = this.rendu;
    this.gl.setPixelRatio(this.densite); this.gl.setSize(w, h, false);
    this.dpr = Math.min(2, window.devicePixelRatio || 1);
    this.calque.width = Math.round(w * this.dpr); this.calque.height = Math.round(h * this.dpr);
    this.oeil.aspect = w / h;
  }

  montrer(oui) { for (const c of [this.toile, this.calque]) c.classList.toggle('montree', oui); }

  /** Rend toute la mémoire : la vue ne sert plus (partie quittée, ou retour en vue classique depuis un moment). */
  jeter() {
    this.jetee = true;
    this.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    for (const s of this.sols.values()) s.t.dispose();
    for (const t of this.troupeaux.values()) t.jeter();
    this.amorce?.jeter();
    for (const l of this.lots.values()) if (l.planche) l.planche.dispose();
    for (const f of this.formes.values()) if (f.g) f.g.dispose();
    if (this.formePasserelle) { this.formePasserelle.g.dispose(); this.formePasserelle.image.dispose(); }
    for (const p of this.images.values()) p.then((t) => t.dispose(), () => {});
    for (const u of this.monde.units) { delete u._vue360; delete u._os; }
    this.gl.dispose(); this.gl.forceContextLoss();
    this.toile.remove(); this.calque.remove();
    this.calque.width = this.calque.height = 0;
  }

  // --- Ce qui se voit ----------------------------------------------------------

  connu(tx, ty) { return !!this.rendu.fogMasque.connu[ty * this.monde.map.w + tx]; }

  seVoit(e) { return !e.dead && !e.garrisonedIn && (e.playerIndex === this.monde.humanIndex || this.rendu.isEntityVisible(e)); }

  /** Une boule de rayon `r` cases posée là entre-t-elle dans le cadre ? */
  dansLeCadre(x, y, z, r) {
    const V = this.vp, w = V[3] * x + V[7] * y + V[11] * z + V[15];
    return w > -r && Math.abs(V[0] * x + V[4] * y + V[8] * z + V[12]) < w + r * this.fx + r && Math.abs(V[1] * x + V[5] * y + V[9] * z + V[13]) < w + r * this.fy + r;
  }

  lot(cle, matiere, noms = ['pied', 'cadre', 'pose'], rang = 3) {
    let l = this.lots.get(cle);
    if (!l) { l = new Lot(this.scene, matiere(), noms, rang); this.lots.set(cle, l); }
    l.vu = this.temps || 0;
    return l;
  }

  /** Une toile (ou une image) du jeu, devenue planche de la carte graphique. */
  planche(source) {
    const t = new T.Texture(source);
    t.flipY = false; t.colorSpace = T.NoColorSpace; t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true;
    return t;
  }

  /** Le lot des images dressées tirées de cette planche. */
  dresses(source, seuil = 0.3) {
    if (!source || !source.width) return null;
    return this.lot(source, () => { const t = this.planche(source); this.neuve = t; return this.matieres.panneaux(t, seuil.toFixed(2)); }) || null;
  }

  /**
   * Les mêmes, dessinées après toutes les autres : la nouvelle vue d'une troupe qui se fond sur l'ancienne. Chaque planche
   * est un lot, et les lots se dessinent dans l'ordre où ils sont nés : sans celui-ci, la nouvelle vue, encore transparente,
   * passait une fois sur deux la première, prenait la place dans la profondeur, et l'ancienne ne se dessinait plus — la
   * troupe s'effaçait d'un coup, à chaque pivot. (La planche est celle du lot du dessous : elle s'en va avec lui, `menage`.)
   */
  dessus(source, seuil = 0.3) {
    const dessous = this.dresses(source, seuil);
    if (!dessous) return null;
    const cle = dessous.cleDuDessus || (dessous.cleDuDessus = { dessous });
    dessous.vu = this.temps || 0;
    return this.lot(cle, () => this.matieres.panneaux(dessous.objet.material.uniforms.planche.value, seuil.toFixed(2), true), ['pied', 'cadre', 'pose', 'fond'], 3.5);
  }

  /**
   * Le lot des ombres portées d'une troupe (assets/troupes/…-ombre.webp). Seule leur force compte : on n'en garde
   * qu'une valeur par point, quatre fois moins de mémoire. Une planche au plus par image : la relire prend du temps.
   */
  lotDOmbres(ombre) {
    let cle = this.ombres.get(ombre);
    if (!cle) {
      if (this.releves > 0 || !ombre.canvas.width) return null;
      this.releves++;
      const { width: w, height: h } = ombre.canvas, d = ombre.canvas.getContext('2d').getImageData(0, 0, w, h).data, v = new Uint8Array(w * h);
      for (let i = 0; i < v.length; i++) v[i] = d[4 * i + 3];
      const t = new T.DataTexture(v, w, h, T.RedFormat);
      t.unpackAlignment = 1; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
      this.ombres.set(ombre, cle = { t, w, h });
    }
    cle.vu = this.temps;
    const l = this.lot(cle, () => this.matieres.couches(cle.t, true), undefined, 1);
    l.w = cle.w; l.h = cle.h;
    return l;
  }

  /** Une toile du jeu posée à plat, son milieu en (x, y) et `cote` pixels monde de côté ; `version` change quand elle a été repeinte. */
  poserAPlat(toile, version, x, y, cote, force) {
    const l = this.lot(toile, () => this.matieres.couches(this.planche(toile), false), undefined, 1), c = cote / TILE;
    if (l.version !== version) { l.objet.material.uniforms.planche.value.needsUpdate = true; l.version = version; }
    l.poser(x / TILE, y / TILE, 0, force, 0, 0, 1, 1, -c / 2, -c / 2, c, c);
  }

  /** Une marque au sol : `genre` (voir marques, vue360-matieres.js), centre et demi-axes en pixels monde, tournée de `angle`. */
  marquer(genre, x, y, a, b, angle, [r, v, bl], force, trait = 0, arc = 1) {
    this.marques.poser(x / TILE, y / TILE, angle, genre, a / TILE, b / TILE, trait, arc, r, v, bl, force);
  }

  // --- L'image -------------------------------------------------------------------

  dessiner(dt) {
    if (this.perdue) return;
    const { rendu, monde, tour, camera, commun } = this;
    this.image++; this.dt = dt;
    this.temps = commun.temps.value = rendu.horloge || 0; commun.midi.value = rendu.pouvoirs.midi;
    this.releves = 0;
    this.surveiller(dt);   // avant de peindre : changer de finesse vide les toiles
    tour.avancer(dt);

    // Le brouillard et le sol suivent la partie, comme en vue classique.
    const masque = rendu.fogMasque, sale = masque.aRepeindre > 0 || monde.fog.dirty;
    rendu.majBrouillard(rendu.visibleTileRange());
    if (sale || this.voileSale) {
      const d = rendu.fogImage.data, v = this.voile;
      for (let i = 0; i < v.length; i++) v[i] = d[4 * i + 3];
      this.voileT.needsUpdate = true; this.voileSale = masque.aRepeindre > 0; this.planterBientot = true;
    }
    rendu.suivreSol();
    rendu.oublierTronconsModifies();

    this.cadrer();
    for (const l of this.lots.values()) if (!l.fixe) l.vider();
    this.majSols(1);
    this.majDecor();
    this.majVegetation();
    this.majBatiments();
    this.majMer();
    this.majOiseaux();
    this.majTraces();
    this.majTroupes();
    this.majRestes();
    this.majFantome();
    this.remparts.envoyer();
    for (const t of this.troupeaux.values()) t.envoyer();
    if (this.poissons) this.poissons.envoyer();
    if (this.oiseaux) this.oiseaux.envoyer();
    for (const [cle, o] of this.objets) if (o.image !== this.image) this.retirer(cle, o);
    const pente = Math.tan(tour.el);
    for (const l of this.lots.values()) {
      if (l.objet.material.uniforms.pente) l.objet.material.uniforms.pente.value = pente;
      if (!l.fixe) l.envoyer();
    }
    this.gl.render(this.scene, this.oeil);
    this.dessinerCalque();
    if (this.image % 120 === 0) { this.menage(); this.rangerTroupes(); }
    if (this.image % 30 === 10) this.prevoir();
  }

  cadrer() {
    const { tour, oeil, commun } = this, r = tour.repere();
    this.r = r;
    oeil.fov = tour.champ * 180 / Math.PI;
    oeil.near = Math.max(0.3, r.d * 0.06); oeil.far = r.d + 330;
    oeil.updateProjectionMatrix();
    oeil.position.set(r.px, r.py, r.pz); oeil.up.set(0, 1, 0); oeil.lookAt(r.x, 0, r.z); oeil.updateMatrixWorld();
    this.vp = (this.m4 ||= new T.Matrix4()).multiplyMatrices(oeil.projectionMatrix, oeil.matrixWorldInverse).elements;
    const P = oeil.projectionMatrix.elements;
    this.fx = P[0]; this.fy = P[5];
    commun.cible.value.set(r.x, 0.4, r.z);
    commun.portee.value = 18 + r.d * 1.5;
  }

  /** Un téléphone à la peine : une image un peu moins fine, puis des arbres plus simples — mais des gestes fluides. */
  surveiller(dt) {
    const m = this.mesure;
    if (!(dt > 0) || this.rendu.dprForce) return;
    m.n++; m.t += dt;
    if (m.n < 60) return;
    const ips = m.n / m.t;
    m.n = 0; m.t = 0;
    this.lentes = ips < 42 ? this.lentes + (ips < 26 ? 2 : 1) : 0;
    if (this.lentes < 3) return;
    this.lentes = 0;
    if (this.densite > 1.1) { this.densite = Math.max(1, this.densite - 0.35); this.tailler(); } else if (this.finesse > 8) this.finesse -= 6;
  }

  /** Les planches qui n'ont pas servi depuis un moment quittent la carte graphique. */
  menage() {
    for (const [cle, l] of this.lots) {
      if (cle === 'marques' || l.fixe || this.temps - l.vu < OUBLI) continue;
      if (cle.dessous) { cle.dessous.cleDuDessus = null; l.jeter(); this.lots.delete(cle); continue; }   // (sa planche appartient au lot du dessous)
      if (l.cleDuDessus) { const d = this.lots.get(l.cleDuDessus); if (d) { d.jeter(); this.lots.delete(l.cleDuDessus); } }
      const p = l.objet.material.uniforms.planche;
      if (p && p.value) p.value.dispose();
      l.jeter(); this.lots.delete(cle);
      for (const [s, c] of this.ombres) if (c === cle || s === cle) this.ombres.delete(s);
    }
  }

  // --- Les modèles des troupes ---------------------------------------------------------

  /** Une troupe qui a (ou aura) son modèle animé : ni une bête, qui a les siens (BETES), ni un navire. */
  enTroupe(u) { return !u.dead && !u.isAnimal && !u.def.naval; }

  /**
   * Tous les corps de cette troupe, prêts à être posés ; null tant que son modèle n'est pas là — il est alors demandé, à son tour.
   * Un seul par image commence à servir : le monter prend quelques millisecondes.
   */
  troupe(nom) {
    const t = this.troupeaux.get(nom);
    if (t) return t;
    const r = this.registre[nom], f = this.formes.get(nom);
    if (!r?.troupe || f?.absent) return null;
    if (!f) {
      if (this.enChemin >= DE_FRONT) return null;
      const fini = () => { this.enChemin--; };
      this.enChemin++; this.forme(nom).then(fini, fini);
      return null;
    }
    if (!f.pret || this.montee === this.image) return null;
    this.montee = this.image;
    const n = new Troupeau(this, f);
    this.troupeaux.set(nom, n);
    return n;
  }

  /** Les troupes du joueur, en vie ou en formation : leurs modèles viennent avant qu'il ne les regarde. */
  prevoir() {
    const { monde } = this, moi = monde.humanIndex, civ = monde.players[moi]?.civ;
    for (const u of monde.units) if (u.playerIndex === moi && this.enTroupe(u)) this.demander(nomDeTroupe(u.type, civ));
    for (const b of monde.buildings) if (b.playerIndex === moi && !b.dead) for (const q of b.queue) if (UNIT_TYPES[q.id]) this.demander(nomDeTroupe(q.id, civ));
  }

  demander(nom) { if (!this.formes.has(nom)) this.troupe(nom); }

  /**
   * La mémoire des modèles de troupe reste bornée : ceux dont plus personne n'est en vie s'en vont ; au-delà du budget, ceux qu'on
   * n'a pas vus depuis longtemps. Ils reviennent du cache à leur prochaine apparition, l'image dressée les remplaçant un instant.
   */
  rangerTroupes() {
    const enJeu = new Set(), restent = [], { monde, temps } = this;
    for (const u of monde.units) if (this.enTroupe(u)) enJeu.add(nomDeTroupe(u.type, u.player.civ));
    for (const b of monde.buildings) if (!b.dead) for (const q of b.queue) if (UNIT_TYPES[q.id]) enJeu.add(nomDeTroupe(q.id, b.player.civ));
    for (const [nom, t] of this.troupeaux) if (t.f.r.troupe) { if (!enJeu.has(nom) && temps - t.vu > OUBLI_TROUPE) this.oublierTroupe(nom); else restent.push({ cle: nom, octets: t.octets, vu: t.vu }); }
    for (const nom of troupesADecharger(restent, temps, BUDGET_TROUPES, OUBLI)) this.oublierTroupe(nom);
    // (Arrivé trop tard, pour quelqu'un qui n'est plus : jamais monté.)
    for (const [nom, f] of this.formes) if (f.pret && f.r.troupe && !this.troupeaux.has(nom) && !enJeu.has(nom)) this.oublierTroupe(nom);
  }

  oublierTroupe(nom) {
    const t = this.troupeaux.get(nom), f = this.formes.get(nom);
    if (t) t.jeter(); else { f.image.dispose(); f.teinte?.dispose(); }
    this.troupeaux.delete(nom); this.formes.delete(nom); this.images.delete(f.r.image);
  }

  // --- Le sol ----------------------------------------------------------------------

  perimerSol(cx, cy) { const s = this.sols.get(`${cx}:${cy}`); if (s) s.perime = true; }

  /**
   * Les carrés de sol du cadre, peints par la vue classique (Renderer.rendreTroncon) et posés à plat ; plus fins de
   * près. `n` : combien en peindre au plus cette fois — davantage si le cadre a encore des trous (on tourne vite) et que
   * cela tient dans quelques millisecondes. Le cadre complet, ceux d'à côté se préparent un à un, sans se presser.
   * Rend vrai s'il manque encore quelque chose dans le cadre.
   */
  majSols(n) {
    const { rendu, monde: { map }, r } = this;
    if (!r) this.cadrer();
    const atlas = spriteDe(this.rendu.paysage.decor), decor = !!(atlas && atlas.pret);
    if (decor !== this.decorCuit) { this.decorCuit = decor; for (const s of this.sols.values()) s.perime = true; }
    const file = [], demi = TRONCON / 2;
    for (let cy = 0; cy * TRONCON < map.h; cy++) for (let cx = 0; cx * TRONCON < map.w; cx++) {
      const x = cx * TRONCON + demi, z = cy * TRONCON + demi, s = this.sols.get(`${cx}:${cy}`);
      const vu = this.dansLeCadre(x, 0, z, demi * 1.5);
      if (s) s.objet.visible = vu;
      if (!vu && (s || Math.hypot(x - this.r.x, z - this.r.z) > this.r.d * 1.1 + TRONCON)) continue;
      if (!s && !this.carreConnu(cx, cy)) continue;
      const loin = Math.hypot(x - this.r.px, this.r.py, z - this.r.pz);
      const fin = this.r.K * this.densite / loin > 44 ? 2 : 1;   // points d'écran par case : au-delà, le sol grossier se verrait
      if (s) s.vu = this.temps;
      if (!s || s.perime || s.fin < fin) file.push({ cx, cy, s, fin: vu ? fin : 1, vu, rang: loin + (!vu ? 5000 : s ? 1000 : 0) });
    }
    if (!file.length) return false;
    file.sort((a, b) => a.rang - b.rang);
    const nappes = [null, rendu.nappesPour(0.5), rendu.nappesPour(1)];
    const debut = performance.now();
    let fait = 0;
    for (const q of file) {
      if (!q.vu && (fait || this.image % 4)) return false;
      if (fait >= n && (q.s || performance.now() - debut > 7)) return q.vu;
      if (!nappes[q.fin]) continue;
      fait++;
      try { this.peindreSol(q, nappes[q.fin]); } catch { return false; }
    }
    // Trop de carrés fins gardés : les plus anciens redeviennent grossiers à leur prochain passage.
    if (this.sols.size > 90) for (const [cle, s] of this.sols) if (this.temps - s.vu > OUBLI) { this.scene.remove(s.objet); s.objet.material.dispose(); s.t.dispose(); this.sols.delete(cle); }
    return false;
  }

  carreConnu(cx, cy) {
    const { map } = this.monde;
    for (let y = cy * TRONCON; y < Math.min(map.h, (cy + 1) * TRONCON); y++) for (let x = cx * TRONCON; x < Math.min(map.w, (cx + 1) * TRONCON); x++) if (this.connu(x, y)) return true;
    return false;
  }

  peindreSol({ cx, cy, s, fin }, nappes) {
    const { rendu } = this, { eauVive } = rendu;
    rendu.eauVive = false; rendu.decorAPlat = (p) => A_PLAT.has(p.classe);   // ni ressac peint, ni herbes couchées
    let toile;
    try { toile = rendu.rendreTroncon(cx, cy, fin, nappes); } finally { rendu.eauVive = eauVive; rendu.decorAPlat = null; }
    const t = new T.Texture(toile);
    t.flipY = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true;
    t.onUpdate = () => { toile.width = toile.height = 0; t.onUpdate = null; };   // copiée : la toile rend sa mémoire
    if (s) {
      s.t.dispose(); s.objet.material.uniforms.sol.value = t;
      Object.assign(s, { t, fin, perime: false });
      return;
    }
    const m = new T.Mesh(auSol, this.matieres.sol(t, this.eau, new T.Vector2(cx * TRONCON, cy * TRONCON), TRONCON, RECOUVREMENT / TILE));
    m.frustumCulled = false; m.visible = this.dansLeCadre((cx + 0.5) * TRONCON, 0, (cy + 0.5) * TRONCON, TRONCON); this.scene.add(m);
    this.sols.set(`${cx}:${cy}`, { objet: m, t, fin, perime: false, vu: this.temps });
  }

  // --- Le décor : rochers, herbes, fleurs, roseaux -----------------------------------

  majDecor() {
    const { rendu } = this, atlas = rendu.decorActif ? spriteDe(rendu.paysage.decor) : null;
    if (!atlas || !atlas.pret || (this.solVu === rendu.sol && this.scenePlantee === rendu.placeDeScene && this.lotDecor)) return;
    this.solVu = rendu.sol; this.scenePlantee = rendu.placeDeScene;
    const source = atlas.variantes.bleu, W = source.width, H = source.height, decor = rendu.decorCarte();
    if (!this.lotDecor) { this.lotDecor = this.dresses(source, 0.45); this.lotDecor.fixe = true; }
    const l = this.lotDecor;
    l.vider();
    for (const lignes of [decor.debout, decor.cuits]) for (const ligne of lignes) for (const d of ligne) {
      const p = d.piece, e = ECHELLE_DECOR * d.echelle / TILE;
      if (d.cache || A_PLAT.has(p.classe) || rendu.surLesPlanches(d)) continue;
      l.poser(d.x / TILE, 0, d.y / TILE, 1, p.x / W, p.y / H, p.w / W, p.h / H, -p.ax * e, p.ay * e, p.w * e, p.h * e);
    }
    l.envoyer();
  }

  // --- Les arbres, l'or, les baies -----------------------------------------------------

  modeleDeRessource(res) {
    if (res.gibier) return null;
    if (res.type === 'gold') return `or-${res.variant % 2}`;
    if (res.type === 'food') return `baies-${res.variant % 2}`;
    return nomDeLArbre(this.rendu.paysage.arbres, this.essence(res));
  }

  essence(res) {
    return this.rendu.arbreDe(res.ty * this.monde.map.w + res.tx);
  }

  /** La place d'un arbre ou d'un filon, comme en vue classique : un petit écart au milieu de sa case, et sa taille. */
  placeDe(res) {
    const jitter = 0.92 + 0.16 * ((res.variant * 37) % 8) / 7, ecart = (res.type === 'wood' ? 6 : 2) / TILE, ratio = res.max ? res.amount / res.max : 1;
    return {
      x: res.tx + 0.5 + (((res.variant * 53) % 16) / 7.5 - 1) * ecart, z: res.ty + 0.56 + (((res.variant * 29) % 16) / 7.5 - 1) * ecart * 0.6,
      e: jitter * (res.type === 'wood' ? 1 : 0.8 + 0.2 * Math.min(1, ratio)) * (res.type === 'gold' ? 1.21 : res.type === 'food' ? 1.09 : 1),
    };
  }

  majVegetation() {
    const { map } = this.monde, n = map.resources.size, tombes = this.rendu.arbresVersion;
    if (!this.plantee || n !== this.plantee.n || tombes !== this.plantee.tombes || (this.planterBientot && this.image - this.plantee.image > 12) || this.image - this.plantee.image > 90) {
      this.plantee = { n, tombes, image: this.image }; this.planterBientot = false;
      this.planter(map);
    }
    const { px, py, pz, x, z } = this.r, portee = this.commun.portee.value;
    const { rendu } = this, chutes = rendu.arbresEnChute, vif = this.vif || (this.vif = new Float32Array(32));
    for (const f of this.bois.values()) {
      if (!f.a) { if (!this.dresser(f)) { this.silhouettes(f); continue; } }
      let i = 0, j = 0;
      const vent = f.a.instanceColor, Ca = vent && vent.array, Cb = vent && f.b ? f.b.instanceColor.array : null;
      const A = f.a.instanceMatrix.array, B = f.b ? f.b.instanceMatrix.array : null, O = f.o ? f.o.instanceMatrix.array : null;
      for (let k = 0; k < f.n; k++) {
        const o = k * 16, X = f.poses[o + 12], Z = f.poses[o + 14];
        if (Math.hypot(X - x, Z - z) > portee || !this.dansLeCadre(X, 1.2, Z, 1.8)) continue;
        const pres = !B || Math.hypot(X - px, 2 - py, Z - pz) < this.finesse, vers = pres ? A : B, q = (pres ? i : j) * 16;
        // (Un arbre qui tombe, ou qui tremble sous la hache : sa pose est de cette image-ci. Les autres ne bougent pas.)
        const res = f.liste[k], bouge = vent && (chutes.has(res) || rendu.horloge - res.coup < 0.5);
        if (bouge) this.poseDeLArbre(f, res, vif);
        const poses = bouge ? vif : f.poses, plats = bouge ? vif : f.plats, po = bouge ? 0 : o, pl = bouge ? 16 : o;
        if (O) for (let e = 0; e < 16; e++) O[(i + j) * 16 + e] = plats[pl + e];
        for (let e = 0; e < 16; e++) vers[q + e] = poses[po + e];
        if (vent) {
          let c = 0;   // plein : qui passe derrière un arbre est caché par lui
          if (bouge && etapeDe(res) > 1) c = Math.max(c, etatDe(rendu, res).mue * 1.05);   // sa ramure s'en va
          (pres ? Ca : Cb)[(pres ? i : j) * 3] = c;
        }
        if (pres) i++; else j++;
      }
      this.compter(f.a, i); if (f.b) this.compter(f.b, j); if (f.o) this.compter(f.o, i + j);
    }
  }

  compter(m, n) {
    m.count = n; m.visible = n > 0;
    if (!n) return;
    if (m.instanceColor) { m.instanceColor.clearUpdateRanges(); m.instanceColor.addUpdateRange(0, n * 3); m.instanceColor.needsUpdate = true; }
    m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n * 16); m.instanceMatrix.needsUpdate = true;
  }

  /** Relève tout ce qui pousse sur les cases connues, essence par essence. */
  planter(map) {
    const par = new Map(), ajouter = (nom, res) => { if (par.has(nom)) par.get(nom).push(res); else par.set(nom, [res]); };
    this.carcasses = [];
    for (const res of map.resources.values()) {
      if (!this.connu(res.tx, res.ty)) continue;
      if (res.puits) continue;   // (js/rendu-pouvoirs.js)
      if (res.gibier) { this.carcasses.push(res); continue; }
      const nom = this.modeleDeRessource(res), etape = etapeDe(res);
      if (etape < 2 || this.rendu.arbresEnChute.has(res)) ajouter(nom, res);
      if (etape) {   // à terre (js/abattage.js) : la souche, et le tronc quand sa ramure n'y est plus
        const fut = futDe(nom);
        ajouter(`${TRONC}souche-${fut}`, res);
        if (etape > 1) ajouter(`${TRONC}${etape === 2 ? 'long' : 'court'}-${fut}`, res);
      }
    }
    for (const [i, res] of map.souches) if (this.connu(res.tx, res.ty) && !(map.blocked[i] & BLOCK.BUILDING)) ajouter(`${TRONC}souche-${futDe(this.modeleDeRessource(res))}`, res);
    const M = new T.Matrix4(), q = new T.Quaternion(), v = new T.Vector3(), s = new T.Vector3();
    for (const nom of this.bois.keys()) if (!par.has(nom)) this.bois.get(nom).n = 0;
    for (const [nom, liste] of par) {
      let f = this.bois.get(nom);
      if (!f) this.bois.set(nom, f = { nom, n: 0, place: 0 });
      if (liste.length > f.place) {   // plus d'arbres connus qu'avant : on refait la place, avec de l'avance
        for (const m of [f.a, f.b, f.o]) if (m) { this.scene.remove(m); m.dispose(); m.material.dispose(); }
        f.a = f.b = f.o = null;
        f.place = Math.ceil(liste.length * 1.6) + 16; f.efface = new Float32Array(f.place); f.poses = new Float32Array(f.place * 16); f.plats = new Float32Array(f.place * 16);
      }
      f.n = liste.length; f.liste = liste;
      const o = this.registre[nom]?.ombre, vif = new Float32Array(32), couche = nom.startsWith(TRONC) && !nom.startsWith(`${TRONC}souche`);
      liste.forEach((res, i) => {
        const p = this.placeDe(res), w = METRE * p.e;
        if (nom.startsWith(TRONC)) {
          const cote = coteDessine(this.rendu, res), a = couche ? COTES[cote] * Math.PI / 180 : 0, l = couche ? (nom.includes('court') ? 1.15 : 1.7) : 0, vers = versDe(cote || 0);
          M.compose(v.set(p.x, -0.02, p.z), q.setFromAxisAngle(HAUT, a), s.set(w, w, w)).toArray(f.poses, i * 16);
          // Une ombre douce : sous le tronc, dans son sens.
          const lg = (couche ? l * 2.35 : 1.3) * w, la = (couche ? 1.25 : 1.1) * w;
          M.compose(v.set(p.x + vers.x * l * w - Math.cos(a) * lg / 2 - Math.sin(a) * la / 2 + 0.07, 0.02, p.z + vers.y * l * w + Math.sin(a) * lg / 2 - Math.cos(a) * la / 2 + 0.03), q, s.set(lg, 1, la)).toArray(f.plats, i * 16);
          q.identity();
          return;
        }
        if (etapeDe(res)) { this.poseDeLArbre(f, res, vif); f.poses.set(vif.subarray(0, 16), i * 16); f.plats.set(vif.subarray(16), i * 16); return; }
        M.compose(v.set(p.x, -0.03, p.z), q, s.set(w, w * (0.94 + (res.variant % 5) * 0.03), w)).toArray(f.poses, i * 16);
        if (o) M.compose(v.set(p.x + o[0] * w, 0.02, p.z + o[1] * w), q, s.set((o[2] - o[0]) * w, 1, (o[3] - o[1]) * w)).toArray(f.plats, i * 16);
      });
    }
  }

  /** Un arbre qui tombe, déjà à terre, ou qui tremble : sa pose (16 nombres), puis celle de son ombre (16 autres). */
  poseDeLArbre(f, res, vers) {
    const { M, q, v, s, axe } = POSE, { angle } = etatDe(this.rendu, res), p = this.placeDe(res), w = METRE * p.e, c = versDe(coteDessine(this.rendu, res) || 0), r = this.registre[f.nom] || {}, o = r.ombre;
    const a = angle || frisson(this.rendu.horloge - res.coup) || 0;
    M.compose(v.set(p.x, -0.03, p.z), q.setFromAxisAngle(axe.set(c.y, 0, -c.x), a), s.set(w, w * (0.94 + (res.variant % 5) * 0.03), w)).toArray(vers, 0);
    if (!o) return;
    // Son ombre glisse sous sa ramure à mesure qu'elle descend.
    const k = Math.sin(a), h = r.max[1] * 0.6 * k * w, lg = (o[2] - o[0]) * w, la = (o[3] - o[1]) * w, x0 = p.x + o[0] * w, z0 = p.z + o[1] * w;
    M.compose(v.set(x0 + (p.x + c.x * h - lg / 2 + 0.1 - x0) * k, 0.02, z0 + (p.z + c.y * h - la / 2 - z0) * k), q.identity(), s.set(lg, 1, la)).toArray(vers, 16);
  }

  /** Une pièce du modèle des troncs (toutes leurs formes en un seul, comme les remparts). */
  dresserTronc(f) {
    const fin = this.formePrete('troncs'), nom = f.nom.slice(TRONC.length);
    if (!fin || !fin.r.pieces[nom]) return false;
    const g = new T.BufferGeometry(), [debut, nombre] = fin.r.pieces[nom];
    g.setAttribute('position', fin.g.attributes.position); g.setAttribute('uv', fin.g.attributes.uv); g.setIndex(fin.g.index); g.setDrawRange(debut, nombre);
    const troupe = (forme, m, rang = 0) => { const i = new T.InstancedMesh(forme, m, f.place); i.instanceMatrix.setUsage(T.DynamicDrawUsage); i.frustumCulled = false; i.renderOrder = rang; this.scene.add(i); return i; };
    f.a = troupe(g, this.matieres.modele(fin, { mobile: true }));
    f.b = null;
    f.o = troupe(auSol, this.matieres.ombre(this.ombreDouce || (this.ombreDouce = ombreDouce()), '.55'), 1);
    return true;
  }

  /** Les arbres d'une essence prennent corps, dès que son modèle est là. */
  dresser(f) {
    if (f.nom.startsWith(TRONC)) return this.dresserTronc(f);
    const fin = this.formePrete(f.nom), leger = this.registre[`${f.nom}-loin`] ? this.formePrete(`${f.nom}-loin`) : null;
    if (!fin || (this.registre[`${f.nom}-loin`] && !leger)) return false;
    const vent = ARBRES.has(f.nom.replace(/-\d$/, '')) ? 1 : 0;
    const troupe = (g, m, rang = 0) => { const i = new T.InstancedMesh(g, m, f.place); i.instanceMatrix.setUsage(T.DynamicDrawUsage); i.frustumCulled = false; i.renderOrder = rang; if (vent && !rang) i.instanceColor = new T.InstancedBufferAttribute(new Float32Array(f.place * 3), 3); this.scene.add(i); return i; };
    f.a = troupe(fin.g, this.matieres.modele(fin, { vent }));
    f.b = leger ? troupe(leger.g, this.matieres.modele(leger, { vent })) : null;
    f.o = fin.ombre ? troupe(auSol, this.matieres.ombre(fin.ombre, '.5'), 1) : null;
    return true;
  }

  /** En attendant (ou à la place d') un modèle : l'image de la vue classique, dressée. */
  silhouettes(f) {
    if (f.nom.startsWith(TRONC)) return;   // (le modèle des troncs est en route)
    for (let i = 0; i < f.n; i++) {
      const res = f.liste[i], sprite = spriteDe(res.type === 'wood' ? this.rendu.paysage.arbres.atlas : res.type === 'gold' ? 'or' : 'baies');
      if (!sprite) continue;
      const { cellW, cellH, ancreX, ancreY, hauteurMonde, cases, cadres } = sprite.def, source = sprite.variantes.bleu, p = this.placeDe(res);
      if (!this.dansLeCadre(p.x, 1, p.z, 2)) continue;
      const c = res.type === 'wood' ? this.essence(res) : res.variant % cases, [x, y, w, h] = cadres ? cadres[c] : [0, 0, cellW, cellH];
      const e = (hauteurMonde / cellH) * (0.8 + 0.2 * Math.min(1, res.max ? res.amount / res.max : 1)) / TILE, l = this.dresses(source, 0.45);
      if (l) l.poser(p.x, 0, p.z, 1, (c * cellW + x) / source.width, y / source.height, w / source.width, h / source.height, (x - ancreX) * e, (ancreY - y) * e, w * e, h * e);
    }
  }

  // --- Les objets en volume : bâtiments et navires --------------------------------------

  /** L'objet de cette clé, au modèle demandé (refait s'il a changé), marqué comme servant à cette image. */
  objet(cle, nom, options) {
    const f = this.formePrete(nom);
    let o = this.objets.get(cle);
    if (!f) { if (o) o.image = this.image; return o || null; }   // le modèle suivant est en route : le précédent reste
    if (!o || o.nom !== nom) {
      if (o) this.retirer(cle, o);
      const corps = new T.Mesh(f.g, this.matieres.modele(f, options));
      corps.frustumCulled = false; corps.matrixAutoUpdate = false; this.scene.add(corps);
      let ombre = null;
      if (f.ombre && !(options && options.sansOmbre)) {
        ombre = new T.Mesh(auSol, this.matieres.ombre(f.ombre, '.62'));
        ombre.frustumCulled = false; ombre.matrixAutoUpdate = false; ombre.renderOrder = 1; this.scene.add(ombre);
      }
      this.objets.set(cle, o = { nom, f, corps, ombre });
    }
    o.image = this.image;
    return o;
  }

  retirer(cle, o) {
    for (const m of [o.corps, o.ombre]) if (m) { this.scene.remove(m); m.material.dispose(); }
    this.objets.delete(cle);
  }

  /** Pose un objet : sa place, son échelle, ses angles (tour, puis roulis et tangage d'un navire). */
  placer(o, x, y, z, e, tour = 0, tangage = 0, roulis = 0) {
    const vu = this.dansLeCadre(x, y + 1, z, o.f.rayon * e);
    o.corps.visible = vu;
    if (o.ombre) o.ombre.visible = vu;
    if (!vu) return;
    // De loin, ses facettes seraient plus fines que les points de l'écran : la version légère suffit.
    const { f } = o, points = this.r.K * this.densite / Math.hypot(x - this.r.px, y - this.r.py, z - this.r.pz);
    if (f.loin) { const loin = o.corps.geometry === f.loin; if (points < (loin ? 56 : 48) !== loin) o.corps.geometry = loin ? f.g : f.loin; }
    const E = (this.euler ||= new T.Euler()), q = (this.quat ||= new T.Quaternion()), v = (this.v3 ||= new T.Vector3()), s = (this.s3 ||= new T.Vector3());
    E.set(tangage, tour, roulis, 'YXZ');
    o.corps.matrix.compose(v.set(x, y, z), q.setFromEuler(E), s.setScalar(e)); o.corps.matrixWorld.copy(o.corps.matrix);
    if (!o.ombre) return;
    // L'ombre tombe toujours du même côté : un port tourné garde la sienne, son rectangle recentré.
    const [x0, z0, x1, z1] = f.r.ombre;
    o.ombre.matrix.compose(v.set(x + x0 * e, 0.018, z + z0 * e), q.identity(), s.set((x1 - x0) * e, 1, (z1 - z0) * e)); o.ombre.matrixWorld.copy(o.ombre.matrix);
  }

  /** Le modèle d'un navire : celui de son peuple, s'il en a un ici. */
  navireDe(type, civ) {
    const propre = FLOTTES[civ]?.[type];
    return propre && this.registre[propre] ? propre : NAVIRES[type];
  }

  /** Le modèle d'un bâtiment en ce moment (dessinBatiment, sprites.js, dit la même chose en images) : { nom, e, tour, sprite }. */
  modeleDe(b) {
    if (b.def.rempart) return { nom: this.remparts.nomDuKit(b.player.civ) };
    const d = dessinBatiment(b);
    if (!d) return null;
    const def = d.sprite.def, etape = Math.min(2, Math.floor(b.progressRatio * 3));
    const nom = !d.chantier ? MODELES[b.type] : `${b.type === 'farm' ? 'champ' : b.size >= 3 ? 'chantier-grand' : 'chantier-petit'}-${etape}`;
    const propre = PREFIXES[b.player.civ] + nom;
    return { d, nom: PREFIXES[b.player.civ] && this.registre[propre] ? propre : nom, e: BATI * 3 * def.largeurMonde / def.cellW, tour: b.def.rive ? this.tourDuPort(b.cap) : 0 };
  }

  /** Le port n'a qu'un modèle, tourné vers le nord-ouest : on le fait pivoter jusqu'à son cap. */
  tourDuPort(cap) { return -((cap || 0) - PORTS.indexOf('portNordOuest')) * DEMI_TOUR; }

  majBatiments() {
    this.toits = [];
    for (const b of this.monde.buildings) {
      if (!this.seVoit(b) || this.remparts.prend(b)) continue;
      const m = this.modeleDe(b);
      if (!m) continue;
      const o = this.objet(b, m.nom), x = b.x / TILE, z = b.y / TILE;
      if (!o) { this.silhouette(b, m.d); continue; }
      this.placer(o, x, 0.045, z, m.e, m.tour);
      if (o.corps.visible) this.toits.push({ b, e: m.e, tour: m.tour, f: o.f });
      const u = o.corps.material.uniforms;
      u.adverse.value = this.monde.bordDe(b.playerIndex) === 0 ? 0 : 1;
      o.haut = o.f.r.max[1] * m.e;
      // Un port n'a pas de chantier dessiné : il sort de l'eau peu à peu.
      const part = b.complete || !b.def.rive ? 1 : Math.max(0.12, b.progressRatio);
      u.coupe.value = part < 1 ? o.haut * part : 1e3;
      if (o.ombre) { o.ombre.material.uniforms.part.value = part; if (b.def.rive && b.cap !== PORTS.indexOf('portNordOuest')) o.ombre.visible = false; }
      if (o.ombre && !o.ombre.visible && o.corps.visible) this.marquer(0, b.x + 10, b.y + 4, b.size * TILE * 0.72, b.size * TILE * 0.62, 0, [0.04, 0.06, 0.08], 0.4);
    }
    this.remparts.finir();
    if (this.rendu.etendard) this.majEtendards();
  }

  /** Un bâtiment dont le modèle n'est pas là : son image, dressée. */
  silhouette(b, { sprite, u }) {
    const { cellW, cellH, largeurMonde, ancreX = cellW / 2, ancreY = cellH * 0.6 } = sprite.def, e = largeurMonde / cellW / TILE;
    const source = imagePourJoueur(sprite, this.monde.bordDe(b.playerIndex)), l = this.dresses(source, 0.45);
    if (l) l.poser(b.x / TILE, 0, b.y / TILE, 1, u / source.width, 0, cellW / source.width, cellH / source.height, -ancreX * e, ancreY * e, cellW * e, cellH * e);
  }

  /** L'étendard du joueur : le même dessin que la vue classique, dressé au pied de son bâtiment principal ; le vent en huit images. */
  majEtendards() {
    const { rendu } = this;
    if (this.etendardDe !== rendu.etendard) {
      this.etendardDe = rendu.etendard;
      const c = document.createElement('canvas');
      c.width = 128 * 8; c.height = 192;
      this.surToile(c.getContext('2d'), 3, () => { for (let i = 0; i < 8; i++) { rendu.ctx.setTransform(3, 0, 0, 3, 128 * i, 0); rendu.dessinerEtendard(8, 56, i / 8, false); } });
      this.etendard = c;
    }
    const l = this.dresses(this.etendard), i = Math.floor((rendu.horloge || 0) * 0.42 * 8) % 8;
    for (const b of this.monde.buildings) {
      if (b.dead || !b.complete || b.type !== 'towncenter' || b.playerIndex !== this.monde.humanIndex) continue;
      const p = rendu.piedDeLEtendard(b);
      l.poser(p.x / TILE, 0, p.y / TILE, 1, i / 8, 0, 1 / 8, 1, -8 / TILE, 56 / TILE, 128 / 3 / TILE, 64 / TILE);
      this.marquer(0, p.x + 3, p.y, 9, 6, 0, [0.03, 0.05, 0.03], 0.4);
    }
  }

  // --- La mer -------------------------------------------------------------------------------

  majMer() {
    const { monde, rendu } = this, t = this.temps, blanc = [0.91, 0.97, 0.98], poissons = (this.poissons ||= new Poissons(T, this.scene, this.matieres.poissons()));
    for (const banc of monde.map.mer.resources.values()) {
      if (!this.connu(banc.tx, banc.ty)) continue;
      const cx = banc.tx * TILE + TILE / 2, cy = banc.ty * TILE + TILE / 2, graine = banc.tx * 31 + banc.ty * 17;
      if (!this.dansLeCadre(cx / TILE, 0, cy / TILE, 2) || monde.glace.en(cx, cy)) continue;   // (sous la glace d'un Grand Gel, on ne les voit plus)
      for (let k = 0; k < 2; k++) {
        const v = t * 0.42 + k * 0.5 + alea(graine, 1, 1), q = v % 1, n = Math.floor(v);
        this.marquer(2, cx + (alea(graine, n, 2 + k) - 0.5) * 30, cy + (alea(graine, n, 4 + k) - 0.5) * 28, 3 + q * 13, 3 + q * 13, 0, blanc, 0.5 * (1 - q), 1.2 / (3 + q * 13));
      }
      const nombre = Math.max(4, Math.round(15 * Math.min(1, 0.25 + 0.75 * banc.amount / banc.max)));
      for (let i = 0; i < nombre; i++) {
        const sens = alea(graine, 0, 9) < 0.5 ? 1 : -1, rayon = 9 + 19 * Math.sqrt(alea(graine, i, 0)), w = sens * (0.62 + 0.35 * alea(graine, i, 1)) * (17 / (rayon + 5));
        const a = t * w + alea(graine, i, 2) * Math.PI * 2, r = rayon + 2.6 * Math.sin(t * 1.3 + i * 2.1), taille = 0.82 + 0.36 * alea(graine, i, 3);
        const cap = Math.atan2(Math.cos(a) * sens, -Math.sin(a) * sens), nage = (t * 14 * (0.8 + Math.abs(w) * 0.4) + i * 1.7) % (Math.PI * 2);
        // Un sur cinq est doré, comme dans la vue classique ; ils nagent à des profondeurs différentes.
        if (monde.map.glace && monde.glace.en(cx + Math.cos(a) * r, cy + Math.sin(a) * r)) continue;
        poissons.poser((cx + Math.cos(a) * r) / TILE, (cy + Math.sin(a) * r) / TILE, 0.04 + 0.16 * alea(graine, i, 4), cap, 0.48 * taille, nage, i % 5 === 4 ? 1 : 0);
      }
    }
    for (const u of monde.units) {
      if (!u.def.naval || u.dead) continue;
      const s = suivreSillage(u, t);
      if (this.seVoit(u)) for (const p of s.points) {
        const q = (t - p.t) / SILLAGE_DUREE, r = u.radius * TAILLE_NAVIRES * (0.45 + 0.95 * q);
        if (q < 1) this.marquer(3, p.x, p.z, r, r, 0, blanc, 0.9 * (1 - q) * (1 - q));
      }
    }
  }

  /** Les petits oiseaux du décor (js/oiseaux.js) : la même liste que la vue classique, et leur ombre au sol. */
  majOiseaux() {
    const { rendu } = this;
    if (!rendu.decorActif) return;
    const l = (this.oiseaux ||= new Oiseaux360(T, this.scene, this.matieres.oiseaux()));
    for (const o of (rendu.oiseaux ||= new Oiseaux(rendu.world)).avancer(this.temps, rendu.visibleTileRange(), (u) => rendu.isEntityVisible(u))) {
      const x = o.x / TILE, y = o.h / TILE, z = o.y / TILE, e = ESPECES[o.espece].envergure * o.taille, pose = o.rang > PLANE;
      if (!this.dansLeCadre(x, y, z, 1)) continue;
      l.poser(x, y, z, o.cap, e / TILE, o.phase, o.espece, o.rang === PICORE ? 3 : pose ? 2 : o.rang === PLANE ? 1 : 0);
      this.marquer(0, o.x + o.h * OMBRE_X, o.y + o.h * OMBRE_Y, e * (pose ? 0.26 : 0.36), e * (pose ? 0.13 : 0.17), pose ? o.cap : 0, [0.03, 0.05, 0.06], pose ? 0.4 : Math.max(0.08, 0.34 - 0.002 * o.h));
    }
  }

  majNavire(u, anim) {
    const { rendu } = this, t = this.temps;
    rendu.vueDe(u, capMontre(u, anim.avance), true);
    const cap = u._vue3d.cap, o = this.objet(u, this.navireDe(u.type, u.player.civ), { mobile: true, sansOmbre: true }), l = u.def.longueur;
    this.marquer(0, u.x + 5, u.y + 2, l * 0.55, u.radius * TAILLE_NAVIRES * 1.2, cap, [0.0, 0.06, 0.09], 0.42);
    // L'écume au ras de la coque : elle court quand le navire avance.
    const eau = anim.avance ? 0.55 : 0.2;
    this.marquer(3, u.x + Math.cos(cap) * l * 0.34, u.y + Math.sin(cap) * l * 0.34, l * 0.24, u.radius * TAILLE_NAVIRES * 1.15, cap, [0.93, 0.98, 1], eau);
    if (!o) {   // son modèle est en route : ses images de la vue classique
      const sprite = spriteDe(u.aspect || u.type, u.player.civ);
      if (!sprite) return;
      const { clip, image } = rendu.poseModele3D(u, sprite, anim);
      this.corpsDe(u, this.sourceDe(clip, u.playerIndex), clip, image, cap, u.x / TILE, u.y / TILE, 1);
      return;
    }
    this.placer(o, u.x / TILE, Math.sin(t * 0.9 + u.id) * 0.03, u.y / TILE, METRE * TAILLE_NAVIRES, Math.PI / 2 - cap, Math.sin(t * 1.1 + u.id) * 0.02, Math.sin(t * 0.8 + u.id) * 0.035);
    o.corps.material.uniforms.adverse.value = this.monde.bordDe(u.playerIndex) === 0 ? 0 : 1;
    o.haut = o.f.r.max[1] * METRE * TAILLE_NAVIRES;
  }

  /** La passerelle d'un navire à quai : une planche en volume, de la rive au plat-bord (js/passerelle.js, js/transport.js). */
  majPasserelle(navire) {
    const p = navire.passerelle, bois = plancheDeBois();
    if (!bois) return;
    const f = (this.formePasserelle ||= formeDePlanche(bois)), cle = `passerelle-${navire.id}`;
    let o = this.objets.get(cle);
    if (!o) {
      const corps = new T.Mesh(f.g, this.matieres.modele(f, { mobile: true }));
      corps.frustumCulled = false; corps.matrixAutoUpdate = false; this.scene.add(corps);
      this.objets.set(cle, o = { nom: 'passerelle', f, corps, ombre: null });
    }
    o.image = this.image;
    const x = p.px / TILE, z = p.py / TILE, y = 0.05, X = (this.axeX ||= new T.Vector3()), Y = (this.axeY ||= new T.Vector3()), Z = (this.axeZ ||= new T.Vector3());
    X.set(p.hx / TILE - x, hauteurDuPont(navire) / TILE - y, p.hy / TILE - z);
    const long = X.length(), l = Math.hypot(X.x, X.z) || 1;
    Z.set(-X.z / l, 0, X.x / l); Y.crossVectors(Z, X).normalize();
    o.corps.matrix.makeBasis(X, Y, Z).setPosition(x, y, z); o.corps.matrixWorld.copy(o.corps.matrix);
    o.corps.visible = this.dansLeCadre(x, 0.3, z, long + 0.5);
    this.marquer(0, (p.px + p.hx) / 2 + 4, (p.py + p.hy) / 2 + 3, long * TILE * 0.52, DEMI_PASSERELLE * 1.3, Math.atan2(p.hy - p.py, p.hx - p.px), [0.0, 0.05, 0.08], 0.42);
  }

  // --- Les troupes et les bêtes ---------------------------------------------------------------

  /** L'angle sous lequel l'œil voit quelqu'un tourné vers `cap` : 0 de face, π/2 vers la droite. */
  angleVu(cap) {
    const { az } = this.tour, dx = Math.cos(cap), dz = Math.sin(cap);
    return Math.atan2(dx * Math.cos(az) - dz * Math.sin(az), dx * Math.sin(az) + dz * Math.cos(az));
  }

  majTroupes() {
    const { rendu, monde } = this;
    this.vivants = this.devant || [];   // celles qu'on voyait à l'image d'avant : qui tombe garde sa pose et son cap (etatDuCorps)
    this.devant = [];   // celles du cadre : leurs barres de vie, et ce que le doigt peut toucher
    for (const u of monde.units) {
      if (!this.seVoit(u)) continue;
      if (!this.dansLeCadre(u.x / TILE, 0.7, u.y / TILE, u.def.naval ? 3.5 : 1.6)) { if (u.def.naval) { const o = this.objets.get(u); if (o) { o.image = this.image; o.corps.visible = false; } } continue; }
      this.devant.push(u);
      const anim = rendu.animDe(u);
      if (u.def.naval) { this.majNavire(u, anim); if (u.passerelle) this.majPasserelle(u); }
      else this.majTroupe(u, anim);
      if (u.selected) {
        const c = u.playerIndex === monde.humanIndex ? [1, 1, 1] : monde.allies(u.playerIndex, monde.humanIndex) ? [0.62, 0.91, 0.87] : [1, 0.5, 0.5];
        const [a, b] = this.empreinte(u), n = u.def.naval ? 5 : 3;
        this.marquer(2, u.x, u.y, a + n, b + n, u._vue3d ? u._vue3d.cap : u.facing, c, 1, 2.2 / (b + n));
      }
    }
  }

  /** Les pas dans le sable et la poussière qu'ils soulèvent (js/traces.js) : les mêmes qu'en vue classique. */
  majTraces() {
    const { traces } = this.rendu, { x, z, d } = this.r, portee = (12 + d * 1.1) * TILE, X = x * TILE, Z = z * TILE;
    traces.parcourir(X - portee, Z - portee, X + portee, Z + portee, this.temps, (i, o) => {
      const [a, b] = tailleDe(traces.genre[i]), k = traces.k[i] * 1.35, [r, v, bl] = traces.sol[i].ombre, cap = traces.angle[i];
      this.marquer(5 + traces.genre[i], traces.x[i], traces.y[i], a * k, b * k, cap, [r / 255, v / 255, bl / 255], o * (traces.sol[i].creux || 1), 0, cap);
    });
    traces.parcourirPoussiere(this.temps, (n, px, py, rayon, o) => { const [r, v, b] = n.sol.poussiere; this.marquer(0, px, py, rayon * 1.2, rayon * 1.2, 0, [r / 255, v / 255, b / 255], o); });
  }

  /** L'emprise au sol d'une troupe, en long et en large. */
  empreinte(u) {
    if (u.def.naval) return [u.def.longueur * 0.53, u.radius * TAILLE_NAVIRES * 1.12];
    const [large, long] = EMPREINTES[u.def.class] || EMPREINTE_A_PIED, k = u.radius * TAILLE_TROUPES * grandeurDe(u);
    return [k * (large + long), k * large];
  }

  /** Le troupeau de cette espèce, dès que son modèle est là. */
  troupeau(aspect) {
    let t = this.troupeaux.get(aspect);
    const f = t ? null : this.formePrete(BETES[aspect]);
    if (f && f.gestes) this.troupeaux.set(aspect, t = new Troupeau(this, f));
    return t || null;
  }

  /** Le geste (le nom de sa planche) que montre ce clip d'une fiche. */
  nomDuGeste(def, clip) {
    const noms = (this.gestes ||= new WeakMap());
    if (!noms.has(clip)) for (const [nom, c] of Object.entries(def.clips)) noms.set(c, nom);
    return noms.get(clip);
  }

  /** L'étoffe et la matière de ces troupes-là, comme sourceDe : 0, l'image telle quelle, bleue ; 1, le rouge d'en face ; 2, la teinture du joueur. */
  campDe(joueur) { return this.rendu.teinture && joueur === this.monde.humanIndex ? 2 : this.monde.bordDe(joueur) === 0 ? 0 : 1; }

  /** De si loin (cases de jeu), les facettes d'une troupe seraient plus fines que les points de l'écran : sa version légère suffit. */
  deLoin(x, z) { const { r } = this; return r.K * this.densite / Math.hypot(x - r.px, r.py, z - r.pz) < FINESSE_TROUPE; }

  majTroupe(u, anim) {
    const { rendu, monde } = this, sprite = spriteDe(u.aspect || u.type, u.player.civ), [a, b] = this.empreinte(u), x = u.x / TILE, z = u.y / TILE;
    const grand = grandeurDe(u), e = u._os || (u._os = {});
    let cap = u.facing, ombre = false;
    const harde = u.isAnimal ? this.troupeau(u.aspect) : null, corps = u.isAnimal ? null : this.troupe(nomDeTroupe(u.type, u.player.civ));
    if (harde) {
      const { clip, image, angle } = poseBete(u, harde.clips, anim, rendu.horloge, positionImage), k = rendu.vueDe(u, angle, true), planche = sprite ? sprite.def.clips[clip.nom] : null;
      cap = u._vue3d.cap;
      ombre = !!(planche && sprite.def.ombre && this.ombreExacte(sprite.def.ombre, planche, planche.virage ? k : Math.round(k) % 8, image, x, z, 1, grand));
      harde.poser(e, clip.nom, partDe(clip, image), x, 0, z, cap, grand * TAILLE_TROUPES * METRE);
    } else if (corps) {
      // Le geste, son instant et le cap sont ceux de la vue classique. (Ses planches ne sont pas là ? Le modèle sait la durée de ses gestes.)
      const planche = !!sprite && !sprite.attente, def = planche ? sprite.def : corps.fiche, { clip, image, angle } = rendu.poseModele3D(u, planche ? sprite : { def }, anim), k = rendu.vueDe(u, angle, !!clip.virage);
      cap = u._vue3d.cap;
      const terre = rendu.sousTerre(u), planchette = hauteurSurLaPlanche(u), haut = planchette || altitudeDe(u, monde, rendu.horloge);
      ombre = planchette > 0 || (planche && !!def.ombre && this.ombreSuivie(e, def.ombre, clip, k, image, x, z, 1 - terre / SOUS_TERRE, grand));
      corps.poser(e, this.nomDuGeste(def, clip), partDe(clip, image), x, haut - terre / TILE, z, cap, grand * TAILLE_TROUPES * METRE, this.campDe(u.playerIndex), 1, this.toitDe(u, x, z, haut) + 0.12, this.deLoin(x, z));
      this.passer(u, e, x, z, grand);
    } else if (sprite) {
      const { clip, image, angle } = rendu.poseModele3D(u, sprite, anim);
      const k = rendu.vueDe(u, angle, !!clip.virage);
      cap = u._vue3d.cap;
      ombre = hauteurSurLaPlanche(u) || (sprite.def.ombre && this.ombreExacte(sprite.def.ombre, clip, k, image, x, z, 1 - rendu.sousTerre(u) / SOUS_TERRE, grand));
      this.corpsDe(u, this.sourceDe(clip, u.playerIndex), clip, image, cap, x, z, grand);
    }
    if (!ombre) this.marquer(0, u.x + 3, u.y + 1, a * 1.25, b * 1.25, cap, [0.03, 0.05, 0.03], 0.46);
    if (!(u.isAnimal && u.playerIndex < 0) && !hauteurSurLaPlanche(u) && !rendu.sousTerre(u) && !u.acteur) this.marquer(1, u.x, u.y, a, b, cap, rvb(u.player.color.main), 1, 2.7 / b);
  }

  /** Le modèle d'une troupe vient d'arriver : l'image qu'on en montrait s'efface sur son corps, au lieu de sauter de l'une à l'autre. */
  passer(u, e, x, z, grand) {
    const v = u._vue360, t = this.temps;
    if (v) { u._vue360 = null; if (v.dernier && t - v.t < 0.25) { e.quittee = v.dernier; e.passage = t; } }
    if (!e.quittee) return;
    const q = (t - e.passage) / PASSAGE, { clip, image, k } = e.quittee;
    if (q >= 0 && q < 1) this.vignette(this.sourceDe(clip, u.playerIndex), clip, k, image, x, z, 1 - q, grand); else e.quittee = null;
  }

  /** L'ombre exacte d'une troupe en volume : la vue la plus proche de son cap — la caméra n'y est pour rien. D'une vue à la suivante, un fondu très court. */
  ombreSuivie(e, ombre, clip, k, image, x, z, force, grand) {
    const o = e.ombre, t = this.temps;
    if (!o || t - o.t > 0.25) e.ombre = { clip, k, image, t, avant: null, debut: 0 };
    else {
      if (o.k !== k || o.clip !== clip) { o.avant = { clip: o.clip, k: o.k, image: o.image }; o.debut = t; }
      o.clip = clip; o.k = k; o.image = image; o.t = t;
    }
    const { avant, debut } = e.ombre, q = avant ? (t - debut) / 0.12 : 1;
    if (!(q >= 0 && q < 1)) { e.ombre.avant = null; return this.ombreExacte(ombre, clip, k, image, x, z, force, grand); }
    this.ombreExacte(ombre, avant.clip, avant.k, avant.clip === clip ? image : avant.image, x, z, force * (1 - q), grand);
    return this.ombreExacte(ombre, clip, k, image, x, z, force * q, grand);
  }

  /** La planche d'un geste aux couleurs de qui la porte (comme Renderer.poserImage3D). */
  sourceDe(clip, joueur) {
    const { rendu, monde } = this;
    return (c) => (rendu.teinture && joueur === monde.humanIndex ? c.variantes.teinte(rendu.teinture) : monde.bordDe(joueur) === 0 ? c.variantes.bleu : c.variantes.rouge);
  }

  /**
   * Le corps d'une troupe : la vue la plus proche de l'angle sous lequel on la voit. Quand on en change — elle pivote,
   * ou c'est la caméra —, la nouvelle se fond très vite sur l'ancienne, comme en vue classique.
   */
  corpsDe(u, source, clip, image, cap, x, z, grand) {
    const haut = (hauteurSurLaPlanche(u) || altitudeDe(u, this.monde, this.rendu.horloge)) - this.rendu.sousTerre(u) / TILE, toit = this.toitDe(u, x, z, haut);
    const pas = clip.virage ? 0.5 : 1, a = this.angleVu(cap) / DEMI_TOUR, t = this.temps;
    let v = u._vue360;
    if (!v || t - v.t > 0.25) v = u._vue360 = { k: null, t, avant: null, debut: 0, dernier: null };
    v.t = t;
    const ecart = (k) => { const d = ((a - k) % 8 + 12) % 8 - 4; return Math.abs(d); };
    if (v.k === null || !Number.isInteger(v.k / pas) || ecart(v.k) > pas * 0.5 + 0.12) v.k = ((Math.round(a / pas) * pas) % 8 + 8) % 8;
    if (v.dernier && v.dernier.k !== v.k) { v.avant = v.dernier; v.debut = t; }
    v.dernier = { clip, image, k: v.k };
    const q = v.avant ? (t - v.debut) / Math.max(0.09, pivotDe(u.def).fondu) : 1;
    if (!(q >= 0 && q < 1)) { v.avant = null; this.vignette(source, clip, v.k, image, x, z, 1, grand, haut, toit); return; }
    const ancienne = this.vignette(source, v.avant.clip, v.avant.k, v.avant.clip === clip ? image : v.avant.image, x, z, Math.min(1, 2 - 2 * q), grand, haut, toit);
    if (q > 0) this.vignette(source, clip, v.k, image, x, z, -Math.min(1, 2 * q), grand, haut, toit, ancienne);
  }

  /** Une image d'un geste, dressée. `force` négative : par-dessus une autre, `dessous` (ce qu'a rendu sa vignette : son haut, son bas). */
  vignette(source, clip, k, image, x, z, force, grand = 1, dy = 0, toit = Infinity, dessous = null) {
    const demi = !Number.isInteger(k);
    if (demi) { image *= clip.virage.images / clip.images; clip = clip.virage; k = Math.floor(k); }
    const miroir = k >= (clip.directions || 8);
    if (miroir) k = (demi ? 7 : 8) - k;
    const s = source(clip), l = force < 0 ? this.dessus(s) : this.dresses(s);
    if (!l) return null;
    const col = clip.colonnes[k], e = clip.hauteurMonde / clip.cellH / TILE * grand, W = s.width, H = s.height, i = rangImage(clip, image), h = clip.cellH;
    const c = Math.min(h, Math.max(0, clip.ancreY - toit * DRESSE / e));   // les lignes du haut de l'image que le toit cache
    const b = dy < 0 ? Math.max(c, clip.ancreY + dy / e) : h;               // … et celles du bas qui sont encore sous terre
    const sommet = (clip.ancreY - c) * e + Math.min(0, dy), etendue = [sommet, sommet - (b - c) * e];
    l.poser(x, Math.max(0, dy), z, force, (miroir ? col.x + col.l : col.x) / W, (i * h + c) / H, (miroir ? -col.l : col.l) / W, (b - c) / H, -(miroir ? col.l - col.ancre : col.ancre) * e, sommet, col.l * e, (b - c) * e);
    if (force < 0) l.t[3].array.set(dessous || etendue, 4 * (l.n - 1));
    return etendue;
  }

  /** L'ombre à la forme exacte du geste : celle de l'atelier, dépliée au sol. Rend faux si sa planche n'est pas encore relue. */
  ombreExacte(ombre, clip, k, image, x, z, force = 1, grand = 1) {
    if (!Number.isInteger(k)) { image *= clip.virage.images / clip.images; clip = clip.virage; k = Math.floor(k); }
    const o = clip.ombre, l = o ? this.lotDOmbres(ombre) : null;
    if (!l) return false;
    const e = grand / ombre.densite / TILE, col = o.colonnes[k];
    l.poser(x, z, 0, force, col.x / l.w, (o.y + rangImage(clip, image) * o.h) / l.h, col.l / l.w, o.h / l.h, -col.ancre * e, -o.ancreY * e / COUCHE, col.l * e, o.h * e / COUCHE);
    return true;
  }

  // --- Ce qui reste au sol : morts, carcasses, décombres, positions à prendre --------------------

  majRestes() {
    const { rendu, monde } = this;
    for (const fx of monde.effects) {
      if (fx.kind === 'rubble') {
        const s = fx.size * TILE * 0.5, f = 0.35 + clamp(fx.life / fx.max, 0, 1) * 0.4;
        for (let i = 0; i < 5; i++) this.marquer(0, fx.x + Math.cos(i * 2.1) * s * 0.55, fx.y + Math.sin(i * 1.7) * s * 0.55, s * 0.36, s * 0.3, i, [0.29, 0.26, 0.23], f);
      }
    }
    for (const fx of rendu.corpsATerre()) {
      const def = UNIT_TYPES[fx.type], x = fx.x / TILE, z = fx.y / TILE, { ecoule, force } = fx;
      if (def?.naval) { this.naufrage(fx.effet, def, ecoule); continue; }
      const civ = fx.civ || monde.players[fx.joueur]?.civ, sprite = spriteDe(fx.type, civ), corps = this.troupe(nomDeTroupe(fx.type, civ));
      if (corps) { this.corpsTombe(fx, corps, sprite, x, z); continue; }
      if (!sprite || sprite.attente) continue;
      const clip = sprite.def.clips.mort, image = positionImage(clip, ecoule);
      const vue = fx.vue >= 0 ? Math.round(fx.vue) % 8 : caseDirection(fx.facing, 8), cap = Math.PI / 2 - vue * DEMI_TOUR;
      if (sprite.def.ombre) this.ombreExacte(sprite.def.ombre, clip, vue, image, x, z, force);
      this.vignette(this.sourceDe(clip, fx.joueur), clip, ((Math.round(this.angleVu(cap) / DEMI_TOUR) % 8) + 8) % 8, image, x, z, force);
    }
    for (const res of this.carcasses || []) {
      if (!monde.map.resources.has(res.ty * monde.map.w + res.tx) && !res.amount) continue;
      const corps = corpsDe(res, monde.time + (rendu.sousPas || 0)), x = corps.x / TILE, z = corps.y / TILE, k = resteDe(res);
      if (!this.dansLeCadre(x, 0.2, z, 1.6)) continue;
      const sprite = spriteDe(corps.aspect), planche = sprite && !sprite.attente ? sprite.def.clips.mort : null, vue = caseDirection(corps.cap, 8), t = Math.min(corps.depuis, 60), harde = this.troupeau(corps.aspect);
      if (planche && sprite.def.ombre) this.ombreExacte(sprite.def.ombre, planche, vue, positionImage(planche, t), x, z, 1, k);
      if (harde) harde.poser(this.etatDeCarcasse(res), 'mort', partDe(harde.clips.mort, positionImage(harde.clips.mort, t)), x, 0, z, corps.cap, k * TAILLE_TROUPES * METRE);
      else if (planche) this.vignette(this.sourceDe(planche, -1), planche, ((Math.round(this.angleVu(corps.cap) / DEMI_TOUR) % 8) + 8) % 8, positionImage(planche, t), x, z, 1, k);
    }
    rendu.pouvoirs.marques(this);
    rendu.ossements.marques(this);
    // Mission d'histoire : le lieu qu'elle indique, et les feux sacrés, dressés face à nous.
    const mission = monde.scenario && monde.scenario.def.etapes && !rendu.enScene ? monde.scenario.reperes() : [];
    for (const l of mission) {
      const r = l.rayon * TILE, k = 0.5 + 0.5 * Math.sin(rendu.horloge * 2.6);
      this.marquer(4, l.x, l.y, r, r, 0, rvb(DORE_DU_REPERE), 0.1 + 0.07 * k);
      this.marquer(2, l.x, l.y, r, r, 0, rvb(DORE_DU_REPERE), 0.95, 2.8 / r);
    }
    for (const f of rendu.feuxSacres()) {
      const im = imagesDuFoyer(), i = im && (f.allume ? im.allume : im.eteint), l = i ? this.dresses(i) : null;
      if (l && monde.fog.explored[Math.floor(f.y / TILE) * monde.map.w + Math.floor(f.x / TILE)]) { const w = FOYER.l, h = w * i.height / i.width; l.poser(f.x / TILE, 0, f.y / TILE, 1, 0, 0, 1, 1, -w * FOYER.px, h * FOYER.py, w, h); }
    }
    const duree = monde.positions.length ? monde.mode.positions.prise * 20 : 0;
    for (const pos of monde.positions) {
      const c = rendu.couleurDePosition(pos.camp), r = monde.mode.positions.rayon * TILE, images = imagesDePosition(), im = images && (pos.camp === 0 ? images.bleu : pos.camp === 1 ? images.rouge : images.neutre);
      this.marquer(4, pos.x, pos.y, r, r, 0, rvb(c.main), 0.13);
      this.marquer(2, pos.x, pos.y, r, r, 0, rvb(c.light), pos.presents[0] > 0 && pos.presents[1] > 0 ? 0.4 : 0.85, 2.4 / r);
      if (pos.preneur >= 0 && pos.prise > 0) this.marquer(2, pos.x, pos.y, r, r, 0, rvb(monde.players[pos.preneur].color.main), 1, 6 / r, Math.min(1, pos.prise / duree));
      const l = im ? this.dresses(im) : null, w = 2.3, h = im ? w * im.height / im.width : 0;
      if (l) l.poser(pos.x / TILE, 0, pos.y / TILE, 1, 0, 0, 1, 1, -w * 0.43, h * 0.84, w, h);
    }
  }

  /** La même chose pour une bête abattue (js/betes.js, corpsDe). */
  etatDeCarcasse(res) {
    let e = this.tombes.get(res);
    if (!e) this.tombes.set(res, e = {});
    return e;
  }

  /** Une troupe en volume qui tombe, puis reste à terre, et s'efface point par point. Son ombre exacte est celle de la vue la plus proche. */
  corpsTombe(fx, corps, sprite, x, z) {
    const c = this.etatDuCorps(fx), mort = corps.clips.mort, planche = sprite && !sprite.attente ? sprite.def.clips.mort : null, t = c.taille;
    if (!mort || !this.dansLeCadre(x, 0.3, z, 1.8)) return;
    if (planche && sprite.def.ombre) this.ombreExacte(sprite.def.ombre, planche, caseDirection(c.cap, 8), positionImage(planche, fx.ecoule), x, z, fx.force, t);
    corps.poser(c.e, 'mort', partDe(planche || mort, positionImage(planche || mort, fx.ecoule)), x, 0, z, c.cap, t * TAILLE_TROUPES * METRE, this.campDe(fx.joueur), fx.force, Infinity, this.deLoin(x, z));
  }

  /** Ce qu'on retient d'un corps à terre d'une image à l'autre. Qui tombe sous nos yeux part de la pose et du cap qu'il avait ; sinon, de la vue notée à sa mort. */
  etatDuCorps(fx) {
    let c = this.tombes.get(fx.effet);
    if (!c) {
      const u = this.vivants.find((v) => v.dead && v.x === fx.x && v.y === fx.y && v.type === fx.type && v.playerIndex === fx.joueur);
      this.tombes.set(fx.effet, c = { e: u?._os || {}, cap: u?._vue3d ? u._vue3d.cap : fx.vue >= 0 ? Math.PI / 2 - fx.vue * DEMI_TOUR : fx.facing, taille: u ? grandeurDe(u) : 1 });
    }
    return c;
  }

  /** Un navire coule : il pique du nez et s'enfonce, la mer bouillonne au-dessus de lui. */
  naufrage(fx, def, t) {
    const duree = def.longueur > 120 ? 4.2 : 3, q = Math.min(1, t / duree), x = fx.x / TILE, z = fx.y / TILE;
    const cap = fx.vue >= 0 ? Math.PI / 2 - fx.vue * DEMI_TOUR : fx.facing;
    if (q < 1) {
      const o = this.objet(fx, this.navireDe(fx.type, this.monde.players[fx.joueur]?.civ), { mobile: true, sansOmbre: true });
      if (o) {
        this.placer(o, x, -(q * q * 0.8 + q * 0.2) * (o.f.r.max[1] * METRE * TAILLE_NAVIRES + 0.6), z, METRE * TAILLE_NAVIRES, Math.PI / 2 - cap, 0.42 * q * q, 0.16 * q);
        o.corps.material.uniforms.adverse.value = this.monde.bordDe(fx.joueur) === 0 ? 0 : 1;
      }
    }
    const force = t < duree ? Math.min(1, t * 2.5) : Math.max(0, 1 - (t - duree) / 1.6), c = Math.cos(cap), s = Math.sin(cap);
    for (let i = 0; i < 18; i++) {
      const a = alea(fx.x, i, 1) * Math.PI * 2, d = Math.sqrt(alea(fx.y, i, 2)), v = (t * (0.7 + alea(i, 3, 3)) + alea(i, 4, 4)) % 1, r = (6 + 12 * alea(i, 5, 5)) * (0.5 + 0.8 * v) * (def.longueur / 110);
      const l = Math.cos(a) * d * def.longueur * 0.55, m = Math.sin(a) * d * def.radius * TAILLE_NAVIRES * 1.3;
      this.marquer(3, fx.x + l * c - m * s, fx.y + l * s + m * c, r, r, 0, [0.92, 0.98, 1], force * (1 - v));
    }
  }

  /** Le bâtiment qu'on s'apprête à poser : son modèle, en transparence, vert ou rouge. */
  majFantome() {
    const g = this.rendu.ghost;
    if (!g) return;
    if (g.trace || BUILDING_TYPES[g.type].rempart) { this.remparts.apercu(g); return; }
    const def = BUILDING_TYPES[g.type], civ = this.monde.players[this.monde.humanIndex]?.civ, base = MODELES[g.type], nom = PREFIXES[civ] && this.registre[PREFIXES[civ] + base] ? PREFIXES[civ] + base : base;
    const sprite = spriteDe(def.rive ? PORTS[g.cap || 0] : g.type, civ), o = this.objet('fantome', nom, { sansOmbre: true });
    if (!o || !sprite || o.nom !== nom) return;
    this.placer(o, g.tx + def.size / 2, 0.05, g.ty + def.size / 2, BATI * 3 * sprite.def.largeurMonde / sprite.def.cellW, def.rive ? this.tourDuPort(g.cap) : 0);
    o.corps.material.uniforms.spectre.value = g.valid ? 1 : 2;
  }

  // --- Le calque : ce qui se lit à plat -------------------------------------------------------------

  /** Fait dessiner le Renderer sur une autre toile que la sienne. */
  surToile(ctx, echelle, dessin) {
    const { rendu } = this, avant = [rendu.ctx, rendu.versToile];
    rendu.ctx = ctx; rendu.versToile = { echelle, x: 0, y: 0 };
    ctx.save();
    try { dessin(ctx); } finally { ctx.restore(); [rendu.ctx, rendu.versToile] = avant; }
  }

  /**
   * Les coordonnées monde deviennent celles d'une pancarte dressée en (x, y), face à l'œil : le point (px, py) du dessin
   * tombe sur ce point du sol, à `haut` pixels monde au-dessus. Rend faux s'il est derrière l'œil.
   */
  dresser2d(x, y, haut = 0, px = x, py = y) {
    const p = this.tour.versEcran(x, y, haut, this.r), k = p.k * this.dpr;
    if (p.z < 0.4) return false;
    const X = p.x * this.dpr - px * k, Y = p.y * this.dpr - py * k;
    this.ctx.setTransform(k, 0, 0, k, X, Y);
    this.rendu.versToile = { echelle: k, x: X, y: Y };
    return true;
  }

  /** Les coordonnées monde à plat sur le sol, autour de (x, y). */
  coucher2d(x, y) {
    const s = this.tour.auSol(x, y, this.r), d = this.dpr;
    if (s.z < 0.4) return false;
    this.ctx.setTransform(s.a * d, s.b * d, s.c * d, s.d * d, s.e * d, s.f * d);
    return true;
  }

  /** Un trait qui suit le sol, d'un point à l'autre, en points d'écran. */
  tracerAuSol(points, ferme) {
    const { ctx } = this;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.beginPath();
    for (const [x, y] of points) { const p = this.tour.versEcran(x, y, 0, this.r); if (p.z < 0.4) return false; ctx.lineTo(p.x, p.y); }
    if (ferme) ctx.closePath();
    return true;
  }

  /**
   * D'ici, voit-on ce point (cases de jeu ; h : sa hauteur) ? On remonte vers l'œil jusqu'au-dessus des toits : un bâtiment, un mur ou un
   * arbre sur ce chemin le cache. Pour les barres de vie et les éclats, qui se dessinent par-dessus la scène et ne savent pas ce qu'elle cache.
   */
  enVue(x, z, h) {
    const { px, py, pz } = this.r, l = Math.hypot(px - x, pz - z) || 1, monte = (py - h) / l, dx = (px - x) / l, dz = (pz - z) / l, { map, remparts } = this.monde;
    if (!(monte > 0)) return true;
    const fin = Math.min(l, 9, (4.6 - h) / monte), pres = this.batisHauts.filter((b) => Math.abs(b.x - x) < fin + 3.5 && Math.abs(b.z - z) < fin + 3.5);
    for (let s = 0.3; s < fin; s += 0.25) {
      const X = x + dx * s, Z = z + dz * s, H = h + monte * s, tx = Math.floor(X), ty = Math.floor(Z);
      for (const { x: bx, z: bz, r } of pres) {
        const i = Math.floor((X - bx - r.x) * r.D), j = Math.floor((Z - bz - r.z) * r.D);
        if (i >= 0 && j >= 0 && i < r.w && j < r.h && r.hauts[j * r.w + i] > H + 0.1) return false;
      }
      if (!map.inBounds(tx, ty)) continue;
      const res = H > 0.5 && H < 3 && s > 0.6 ? map.resourceAt(tx, ty) : null;
      if (res && res.type === 'wood' && res.chute === undefined) return false;
      if (remparts.nombre && s > 0.5) { const m = remparts.en(tx, ty); if (m && !m.dead && m.complete && H < (this.remparts.haut(m) || 0) * 0.86) return false; }
    }
    return true;
  }

  /** Le toit qui cache ce qui le dépasse d'une troupe ; aucun pour celle qui vole (js/vol.js) : elle est au-dessus. */
  toitDe(u, x, z, haut) { return this.toits.length && !(u.def.vole && haut > 0) ? this.plafond(x, z) : Infinity; }

  /**
   * Le toit au-dessus de ces pieds (cases de jeu), ou Infinity. Les murs et les auvents débordent de l'emprise : une troupe qui les
   * longe passe dessous, et sa tête ne doit pas en sortir. Un vrai toit couvre tout autour d'elle ; un banc ou un buisson, non.
   */
  plafond(x, z) {
    for (const { b, e, tour, f } of this.toits) {
      const dx = (x - b.x / TILE) / e, dz = (z - b.y / TILE) / e;
      if (Math.abs(dx) > f.rayon || Math.abs(dz) > f.rayon) continue;
      if (!f.toits) {   // (une vingtaine de millisecondes : un modèle par image, pas tous ensemble)
        if (this.toitFait === this.image) continue;
        this.toitFait = this.image; f.toits = toitsDe(f.g.attributes.position.array, f.g.index.array, f.r.min, f.r.max);
      }
      const t = f.toits, c = Math.cos(tour), s = Math.sin(tour);
      const X = (dx * c - dz * s - t.x) / PAS_TOIT, Z = (dx * s + dz * c - t.z) / PAS_TOIT;
      const h = AUTOUR.map(([a, o]) => { const i = Math.floor(X + a), j = Math.floor(Z + o); return i < 0 || j < 0 || i >= t.w || j >= t.h ? 0 : t.hauts[j * t.w + i] * e; }).sort((p, q) => p - q);
      if (h[2] > 0.5) return h[2] - 0.2;   // (deux points sur neuf peuvent tomber dans le vide, le bord du toit ; et une image dressée est un peu avancée vers l'œil)
    }
    return Infinity;
  }

  /** Les bâtiments du cadre et ce qui s'y dresse (js/devant.js), pour enVue. */
  releverBatis() {
    this.batisHauts = [];
    for (const b of this.monde.buildings) {
      if (b.def.rempart || !this.seVoit(b)) continue;
      const d = dessinBatiment(b), c = d && (b.complete || d.chantier) && carteDe(b, d);
      if (c) this.batisHauts.push({ x: b.x / TILE, z: b.y / TILE, r: reliefDe(c, d.sprite.def) });
    }
  }

  dessinerCalque() {
    const { ctx, rendu, monde } = this;
    this.releverBatis();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, this.calque.width, this.calque.height);
    this.surToile(ctx, 1, () => {
      for (const b of monde.buildings) if (this.seVoit(b)) this.marquesDuBatiment(b);
      ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      const enVue = (x, y, h) => { const p = this.tour.versEcran(x, y, h, this.r); return p.z > 0.4 ? p : null; };
      rendu.sorts.dessinerSous(ctx, enVue); rendu.sorts.dessiner(ctx, enVue); rendu.pouvoirs.dessus(ctx, enVue); rendu.ossements.dessus(ctx, enVue); rendu.pouvoirs.auLoin(ctx, enVue);
      for (const u of this.devant) {
        const sprite = spriteDe(u.aspect || u.type, u.player.civ);
        if ((u.hp < u.maxHp || u.gatherAnim > 0 || (u.carry && u.carry.amount > 0.5)) && !this.enVue(u.x / TILE, u.y / TILE, u.def.naval ? 0.6 : 0.9)) continue;
        if (u.def.naval) {
          rendu.eclatsDeTravail(u, u.x, u.y, u.radius);
          const haut = (this.objets.get(u)?.haut || 1.6) * TILE;
          if (u.carry && u.carry.amount > 0.5 && u.def.peche && this.dresser2d(u.x, u.y, haut)) rendu.dessinerCharge(u, u.x, u.y, u.radius * 0.4);
          if (u.garrison && u.garrison.length > 0 && this.dresser2d(u.x, u.y, haut)) rendu.pastilleNombre(u.garrison.length, u.x, u.y - (u.hp < u.maxHp ? 16 : 8), u.player.color, 0.85);
          if (u.hp < u.maxHp && this.dresser2d(u.x, u.y, haut)) rendu.drawHealthBar(u.x, u.y - 4, u.radius * 1.7, u.hp / u.maxHp);
        } else if (sprite && (u.hp < u.maxHp || u.gatherAnim > 0 || (u.carry && u.carry.amount > 0.5))) {
          // (Le dessin de la vue classique a les pieds un peu au sud du point : `radius` × 0,45.) Un corps en volume se raccourcit vu de haut et
          // s'allonge vu de près du sol : ce qu'il porte au-dessus de la tête s'accroche au sommet de son corps, pas à celui d'une image dressée.
          const { repos } = sprite.def.clips, haut = u._os?.image === this.image ? repos.hauteurMonde * (repos.ancreY / repos.cellH) : 0;
          if (this.dresser2d(u.x, u.y, haut / DRESSE + altitudeDe(u, monde, rendu.horloge) * TILE, u.x, u.y + u.radius * 0.45 - haut)) rendu.dessinerMarques(u, sprite);
        }
      }
      for (const fx of monde.effects) {
        const plat = fx.kind === 'ping' || fx.kind === 'death';
        if (fx.kind !== 'eclair' && fx.kind !== 'balayage' && !plat) continue;
        if (fx.kind === 'eclair') {   // d'une troupe à l'autre : tracé à l'écran, entre les deux points
          if (!monde.isVisible(fx.x, fx.y)) continue;
          const a = this.tour.versEcran(fx.x, fx.y + 10, 14, this.r), b = this.tour.versEcran(fx.x2, fx.y2 + 10, 14, this.r);
          ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
          if (a.z > 0.4 && b.z > 0.4) dessinerEclair(ctx, a.x, a.y, b.x, b.y, fx.life / fx.max, a.k);
          continue;
        }
        if (plat ? this.coucher2d(fx.x, fx.y) : this.dresser2d(fx.x, fx.y, 0)) rendu.dessinerEffet(fx);
      }
      for (const p of rendu.particles) {
        p.vue ??= this.enVue(p.x0 / TILE, p.y0 / TILE, 0.4);   // (d'où elle part, une fois pour toutes : elle ne vit qu'un instant)
        if (p.vue && this.dresser2d(p.x0, p.y0, 6)) rendu.dessinerParticule(p);
      }
      ctx.globalAlpha = 1;
      this.empriseDuFantome();
      ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      rendu.drawSelectionBox();
    });
  }

  coins(x, y, w) { return [[x, y], [x + w, y], [x + w, y + w], [x, y + w]]; }

  marquesDuBatiment(b) {
    const { ctx, rendu, monde } = this, o = this.objets.get(b), haut = (this.remparts.haut(b) || (o && o.haut) || b.size * 0.9) * TILE, w = b.size * TILE, color = b.player.color;
    if (!this.dansLeCadre(b.x / TILE, 1, b.y / TILE, b.size)) return;
    if (!b.complete) {
      if (b.def.rempart && !b.fonde) { /* tracé au sol : ses piquets le disent */ } else if (this.dresser2d(b.x, b.y, haut + 8)) rendu.jaugeDeChantier(b, b.x - w * 0.4, b.y, w * 0.8, color);
    } else if (b.hp < b.maxHp && this.dresser2d(b.x, b.y, haut)) rendu.drawHealthBar(b.x, b.y - 6, w * 0.8, b.hp / b.maxHp);
    if (b.garrison && b.garrison.length > 0 && this.dresser2d(b.x, b.y, haut)) rendu.pastilleNombre(b.garrison.length, b.x + w * 0.36, b.y + 6, color, 0.85);
    if (b.verrouille && b.playerIndex === monde.humanIndex && this.dresser2d(b.x, b.y, haut)) rendu.pastilleCadenas(b.x, b.y - 4);
    if (!b.selected) return;
    ctx.strokeStyle = b.playerIndex === monde.humanIndex ? '#ffffff' : monde.allies(b.playerIndex, monde.humanIndex) ? '#9fe8dd' : '#ff8080';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    if (this.tracerAuSol(this.coins(b.tx * TILE, b.ty * TILE, w), true)) ctx.stroke();
    ctx.setLineDash([]);
    if (b.rally && b.playerIndex === monde.humanIndex) {
      ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 1.5;
      if (this.tracerAuSol([[b.x, b.y], [b.rally.x, b.rally.y]])) ctx.stroke();
      if (this.dresser2d(b.rally.x, b.rally.y)) rendu.drapeauDeRalliement(b.rally.x, b.rally.y);
    }
  }

  empriseDuFantome() {
    const g = this.rendu.ghost, { ctx } = this;
    if (!g) return;
    if (g.trace || g.plan) { this.remparts.casesDeLApercu(g); return; }
    const def = BUILDING_TYPES[g.type], w = def.size * TILE;
    if (!this.tracerAuSol(this.coins(g.tx * TILE, g.ty * TILE, w), true)) return;
    ctx.fillStyle = g.valid ? 'rgba(122,209,122,0.28)' : 'rgba(224,106,91,0.36)'; ctx.fill();
    ctx.strokeStyle = g.valid ? '#ffffff' : '#ff4d4d'; ctx.lineWidth = 2; ctx.stroke();
    if (!this.objets.get('fantome') && this.dresser2d(g.tx * TILE + w / 2, g.ty * TILE + w / 2)) this.rendu.dessinerIcone(def.icon, g.tx * TILE + w / 2, g.ty * TILE + w / 2, w * 0.5, 'rgba(20,28,38,0.85)');
  }

  // --- Sous le doigt --------------------------------------------------------------------------------------

  /** Ce que l'écran montre là : { x, y } en pixels monde, et `quoi` — une troupe, un bâtiment, un gisement, ou null pour le sol. */
  viser(sx, sy, { gisements = false } = {}) {
    const { monde } = this;
    const troupes = (this.devant || []).filter((u) => !u.dead).map((u) => {
      const s = spriteDe(u.aspect || u.type, u.player.civ), haut = u.def.naval ? (this.objets.get(u)?.haut || 1.6) * TILE * 0.5 : (s ? s.def.hauteurMonde || (s.def.clips ? s.def.clips.repos.hauteurMonde * 0.8 : 36) : 30);
      return { x: u.x, y: u.y, haut: haut * 0.86, large: u.def.naval ? u.def.longueur * 0.3 : Math.max(9, u.radius * 0.9), quoi: u };
    });
    const murs = monde.buildings.filter((b) => this.seVoit(b)).map((b) => {
      const w = b.size * TILE, haut = b.type === 'farm' ? 4 : this.remparts.haut(b) ? this.remparts.haut(b) * TILE * 0.8 : Math.min((this.objets.get(b)?.haut || b.size * 0.8) * TILE * 0.72, w * 1.1);
      return { x0: b.tx * TILE, y0: b.ty * TILE, x1: b.tx * TILE + w, y1: b.ty * TILE + w, haut, quoi: b };
    });
    const arbres = !gisements ? [] : [...monde.map.resources.values()].filter((r) => !r.gibier && this.connu(r.tx, r.ty) && this.dansLeCadre(r.tx + 0.5, 0.5, r.ty + 0.5, 1))
      .map((r) => ({ x: (r.tx + 0.5) * TILE, y: (r.ty + 0.5) * TILE, haut: r.type === 'wood' && r.chute === undefined ? 52 : 12, large: r.type === 'wood' ? 12 : 16, quoi: r }));
    return this.tour.viser(sx, sy, { troupes, murs, arbres });
  }
}

