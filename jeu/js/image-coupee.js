// ---------------------------------------------------------------------------
// L'image coupée : s'apercevoir que le navigateur a vidé les toiles du jeu.
//
// Safari (et l'application iPhone) calcule les images dans un processus à part.
// Quand ce processus meurt — mémoire à court, page longtemps cachée, téléphone
// débordé — Safari le relance et rend toutes les toiles 2D VIDES, sans le dire à
// la page (WebKit, RemoteRenderingBackendProxy::gpuProcessConnectionDidClose).
// Ce qui vient droit d'un fichier s'affiche encore, ce que le jeu avait peint
// d'avance (sol, brouillard, mini-carte, troupes teintes) reste noir ou absent.
//
// Seules les toiles WebGL sont prévenues (« webglcontextlost »). On en garde donc
// une d'un point, pour l'alarme, et à côté une toile 2D peinte d'avance : si elle
// est vide alors qu'une toile neuve se peint bien, toutes les autres le sont aussi.
// ---------------------------------------------------------------------------

const COTE = 16;
/** Une image qui se fait attendre plus que cela (ms), page visible : on vérifie aussi. */
const TROU = 2000;
/** Combien de fois on redemande une alarme perdue pour une autre raison. */
const ALARMES = 3;
// Un processus d'image bloqué (et non mort) n'est remplacé par iOS qu'au bout d'une minute ou plus, et rien n'annonce son
// remplaçant : tant que la toile témoin est vide, on regarde chaque seconde, puis de moins en moins souvent, dix minutes durant.
const REGARDS = 130, prochainRegard = (n) => (n < 10 ? 1000 : 5000);
/** De même pour une alarme qu'on ne peut pas reposer tout de suite. */
const POSES = 8, prochainePose = (n) => 3000 * 2 ** n;

/** Une petite toile pleine. Sans « willReadFrequently » : elle doit vivre là où vivent celles du jeu. */
function toilePeinte(doc) {
  const c = doc.createElement('canvas');
  c.width = c.height = COTE;
  const g = c.getContext('2d');
  g.fillStyle = '#3c78b4';
  g.fillRect(0, 0, COTE, COTE);
  return c;
}

/** La toile est-elle vide ? (La transparence seule compte : certains navigateurs brouillent les couleurs relues.) */
const estVide = (toile) => toile.getContext('2d').getImageData(COTE / 2, COTE / 2, 1, 1).data[3] === 0;

/**
 * Surveille l'image. `surCoupure()` est appelée une fois, quand les toiles ont été vidées et que le navigateur sait de
 * nouveau peindre. Ne coûte rien tant que rien n'arrive : la toile témoin n'est relue qu'après une alarme, un retour à la
 * page ou un long trou entre deux images. Rend `{ verifier, image, arreter }` ; `image(maintenant)` se dit à chaque image.
 */
export function surveillerLImage({ surCoupure, doc = document, attendre = setTimeout }) {
  let temoin = null, alarme = null, alarmes = 0, refus = 0, finie = false, enRoute = false, derniere = 0;
  try { temoin = toilePeinte(doc); } catch { /* pas de toile : rien à surveiller */ }

  const verifier = (n = 0) => {
    if (finie || !temoin) return;
    let vide = false, neuve = null;
    try { vide = estVide(temoin); neuve = vide ? toilePeinte(doc) : null; } catch { vide = true; }
    if (!vide) { enRoute = false; return; }
    let peint = false;
    try { peint = !!neuve && !estVide(neuve); } catch { /* le processus se relance encore */ }
    if (peint) { finie = true; surCoupure(); return; }
    // (Rien ne se peint encore : on laisse le navigateur se relever.)
    enRoute = n < REGARDS;
    if (enRoute) attendre(() => verifier(n + 1), prochainRegard(n));
  };
  const bientot = () => { if (!enRoute && !finie) { enRoute = true; attendre(() => { enRoute = false; verifier(); }, 150); } };

  const poserLAlarme = () => {
    if (finie || alarmes >= ALARMES) return;
    try {
      const c = doc.createElement('canvas'); c.width = c.height = 1;
      if (!c.getContext('webgl', { antialias: false, depth: false, stencil: false, powerPreference: 'low-power' })) {
        // (Jamais eue : cet appareil n'a pas de WebGL. Perdue : le navigateur n'est pas encore relevé, on la redemande.)
        if (alarmes && refus < POSES) attendre(poserLAlarme, prochainePose(refus++));
        return;
      }
      alarmes++; refus = 0;
      // (Gardée en vie : une toile oubliée ne préviendrait plus.)
      alarme = c;
      c.addEventListener('webglcontextlost', () => { if (alarme !== c) return; alarme = null; bientot(); attendre(poserLAlarme, 3000); });
    } catch { /* sans WebGL, restent le retour à la page et les trous */ }
  };
  poserLAlarme();

  const retour = () => { if (doc.visibilityState !== 'hidden') { derniere = 0; bientot(); } };
  doc.addEventListener('visibilitychange', retour);
  doc.addEventListener('resume', retour);

  return {
    verifier,
    image(maintenant) {
      if (derniere && maintenant - derniere > TROU) bientot();
      derniere = maintenant;
    },
    arreter() {
      finie = true; alarme = null;
      doc.removeEventListener('visibilitychange', retour);
      doc.removeEventListener('resume', retour);
    },
  };
}

// --- La reprise, d'une page à la suivante ---------------------------------------

const CLE = 'aem.image-coupee';
/** Deux réparations plus proches que cela (ms) : la seconde attend un geste du joueur, au lieu de recharger sans fin. */
export const REPOS = 120000;

const rangement = () => { try { return sessionStorage; } catch { return null; } };

/** Peut-on recharger la page de soi-même ? Pas si elle vient de l'être pour la même raison. */
export function reparationPermise(maintenant = Date.now(), store = rangement()) {
  try { return !(maintenant - Number(JSON.parse(store.getItem(CLE) || '{}').quand || -Infinity) < REPOS); } catch { return !!store; }
}

/** Avant de recharger : ce que la page suivante doit rouvrir. Rend faux si l'appareil ne retient rien. */
export function noterLaReparation(reprise, maintenant = Date.now(), store = rangement()) {
  try { store.setItem(CLE, JSON.stringify({ quand: maintenant, reprise })); return true; } catch { return false; }
}

// Le téléphone peut aussi tuer la page entière (WebKit le fait quand le processus graphique meurt pour de bon) : Safari et
// l'application la rechargent aussitôt, sans qu'une ligne ait pu s'exécuter. On garde donc, pendant la partie, où en est le
// regard ; ce rangement-là ne survit qu'à un rechargement du même onglet, jamais à une nouvelle ouverture du jeu.
const CLE_REPERE = 'aem.repere';
/** Au-delà (ms), la page n'a pas été rechargée dans la foulée : c'est l'accueil qui propose de reprendre. */
const FRAICHEUR = 60000;

/** Toutes les quelques secondes, en partie : ce qu'il faudrait rouvrir (null : rien, la partie ne s'enregistre pas). */
export function garderLeRepere(repere, maintenant = Date.now(), store = rangement()) {
  try { if (repere) store.setItem(CLE_REPERE, JSON.stringify({ h: maintenant, repere })); else store.removeItem(CLE_REPERE); } catch { /* sans lui, l'accueil propose de reprendre */ }
}

/** Au chargement qui suit une coupure en pleine partie : ce qu'il faut rouvrir, ou null. Ne se lit qu'une fois. */
export function repereApresCoupure(maintenant = Date.now(), store = rangement()) {
  try {
    const garde = JSON.parse(store.getItem(CLE_REPERE) || 'null');
    store.removeItem(CLE_REPERE);
    return garde && garde.repere && maintenant - garde.h < FRAICHEUR ? { ...garde.repere, coupee: true } : null;
  } catch { return null; }
}

/** Au chargement : ce qu'il faut rouvrir, ou null. Ne se lit qu'une fois ; l'heure, elle, reste. */
export function repriseApresReparation(store = rangement()) {
  try {
    const note = JSON.parse(store.getItem(CLE) || 'null');
    if (!note || !note.reprise) return null;
    store.setItem(CLE, JSON.stringify({ quand: note.quand }));
    return note.reprise;
  } catch { return null; }
}
