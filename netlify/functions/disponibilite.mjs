// GET /api/disponibilite?date=AAAA-MM-JJ : libre / demande / reserve / bloque (aucune donnée client).
import { json, erreur } from '../lib/http.mjs';
import { disponibilite } from '../lib/dossiers.mjs';

export default async (req) => {
  const date = new URL(req.url).searchParams.get('date') || '';
  const statut = await disponibilite(date);
  if (!statut) return erreur('Date invalide');
  return json({ date, statut }, 200, { 'Cache-Control': 'public, max-age=60' });
};

export const config = { path: '/api/disponibilite' };
