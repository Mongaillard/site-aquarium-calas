export const json = (donnees, statut = 200, entetes = {}) =>
  new Response(JSON.stringify(donnees), { status: statut, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...entetes } });

export const erreur = (message, statut = 400) => json({ ok: false, erreur: message }, statut);

/** Lit un corps JSON ou application/x-www-form-urlencoded. */
export async function lireCorps(req) {
  const type = req.headers.get('content-type') || '';
  if (type.includes('application/json')) return { json: true, corps: await req.json().catch(() => ({})) };
  const texte = await req.text();
  return { json: false, corps: Object.fromEntries(new URLSearchParams(texte)) };
}

/** Nettoie une chaîne saisie par un visiteur. */
export const propre = (v, max = 500) => String(v ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').trim().slice(0, max);
export const emailValide = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
export const dateValide = (v) => /^\d{4}-\d{2}-\d{2}$/.test(v) && !Number.isNaN(Date.parse(v));
