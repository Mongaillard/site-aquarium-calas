// ---------------------------------------------------------------------------
// Le dossier signé d'une partie : ce que le relais garde quand elle est finie,
// pour pouvoir la rejouer et en recalculer le résultat (serveur/rejouer.mjs).
//
// La signature (HMAC-SHA-256) prouve que le dossier vient bien du relais et que
// personne n'y a touché depuis. Son secret n'est jamais dans le code : c'est
// une variable du serveur (SECRET_DOSSIERS). Sans secret, le dossier est gardé
// non signé — il suffit pour comprendre une panne, pas pour un classement.
// ---------------------------------------------------------------------------

const octets = (s) => new TextEncoder().encode(s);
const enHexa = (tampon) => [...new Uint8Array(tampon)].map((o) => o.toString(16).padStart(2, '0')).join('');
const cle = (secret, usage) => crypto.subtle.importKey('raw', octets(secret), { name: 'HMAC', hash: 'SHA-256' }, false, [usage]);

/** Rend { dossier, signature } en un texte JSON. Le dossier y est lui-même un texte : c'est ce texte-là, au signe près, qui est signé. */
export async function sceller(dossier, secret = '') {
  const texte = JSON.stringify(dossier);
  return JSON.stringify({ dossier: texte, signature: secret ? enHexa(await crypto.subtle.sign('HMAC', await cle(secret, 'sign'), octets(texte))) : null });
}

/** Relit un dossier scellé. `sur` : la signature est la bonne ; null : il n'y a pas de secret pour le dire, ou pas de signature. */
export async function ouvrir(scelle, secret = '') {
  const { dossier, signature } = JSON.parse(scelle);
  let sur = null;
  if (secret && typeof signature === 'string' && /^[0-9a-f]{64}$/.test(signature)) {
    const brut = Uint8Array.from(signature.match(/../g), (h) => parseInt(h, 16));
    sur = await crypto.subtle.verify('HMAC', await cle(secret, 'verify'), brut, octets(dossier));
  } else if (secret) sur = false;
  return { dossier: JSON.parse(dossier), sur };
}
