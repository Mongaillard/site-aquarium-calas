const TZ = 'Europe/Zurich';
/** "2027-06-26" → "samedi 26 juin 2027" */
export const dateLongue = (iso) => iso ? new Intl.DateTimeFormat('fr-CH', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso + 'T12:00:00Z')) : '';
/** Date du jour à Genève, au format AAAA-MM-JJ */
export const aujourdhui = () => new Intl.DateTimeFormat('en-CA', { timeZone: TZ }).format(new Date());
export const ajouterJours = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
export const dateCourte = (iso) => iso ? new Intl.DateTimeFormat('fr-CH', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso.slice(0, 10) + 'T12:00:00Z')) : '';
