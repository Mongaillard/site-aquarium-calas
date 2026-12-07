// Stockage des dossiers : Netlify Blobs en production, fichiers JSON en local (LINSTANT_STOCKAGE=fichiers).
import { mkdir, readFile, writeFile, readdir, unlink } from 'node:fs/promises';
import { join } from 'node:path';

function stockageFichiers(dossier) {
  const chemin = (cle) => join(dossier, encodeURIComponent(cle) + '.json');
  return {
    async lire(cle) {
      try { return JSON.parse(await readFile(chemin(cle), 'utf8')); } catch (e) { return null; }
    },
    async ecrire(cle, valeur) {
      await mkdir(dossier, { recursive: true });
      await writeFile(chemin(cle), JSON.stringify(valeur, null, 2));
    },
    async supprimer(cle) { try { await unlink(chemin(cle)); } catch (e) { /* déjà absent */ } },
    async lister(prefixe) {
      try {
        const noms = await readdir(dossier);
        return noms.filter((n) => n.endsWith('.json')).map((n) => decodeURIComponent(n.slice(0, -5))).filter((c) => c.startsWith(prefixe));
      } catch (e) { return []; }
    },
  };
}

async function stockageBlobs() {
  const { getStore } = await import('@netlify/blobs');
  const store = getStore({ name: 'linstant', consistency: 'strong' });
  return {
    lire: (cle) => store.get(cle, { type: 'json' }),
    ecrire: (cle, valeur) => store.setJSON(cle, valeur),
    supprimer: (cle) => store.delete(cle),
    async lister(prefixe) {
      const { blobs } = await store.list({ prefix: prefixe });
      return blobs.map((b) => b.key);
    },
  };
}

let instance;
export async function stockage() {
  if (!instance) {
    instance = process.env.LINSTANT_STOCKAGE === 'fichiers'
      ? stockageFichiers(process.env.LINSTANT_DOSSIER_DONNEES || join(process.cwd(), '.donnees', 'stockage'))
      : await stockageBlobs();
  }
  return instance;
}
