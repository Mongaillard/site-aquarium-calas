import { readFileSync } from 'node:fs';

const pages = JSON.parse(readFileSync(new URL('./pages.json', import.meta.url), 'utf8'));

export default {
  particulier: [
    { titre: 'Accueil', url: '/particuliers/' },
    { titre: 'Nos expériences', url: '/particuliers/experiences/' },
    { titre: 'Décors', url: '/particuliers/decors/' },
    ...(pages.options ? [{ titre: 'Options', url: '/particuliers/options/' }] : []),
    { titre: 'L’Instant', url: '/l-instant/' },
    { titre: 'Contact', url: '/particuliers/contact/' },
  ],
  entreprise: [
    { titre: 'Accueil', url: '/entreprises/' },
    { titre: 'Nos expériences', url: '/entreprises/experiences/' },
    { titre: 'Décors', url: '/entreprises/decors/' },
    ...(pages.personnalisation ? [{ titre: 'Personnalisation', url: '/entreprises/personnalisation/' }] : []),
    { titre: 'Contact', url: '/entreprises/contact/' },
  ],
  devis: { particulier: '/particuliers/devis/', entreprise: '/entreprises/devis/' },
};
