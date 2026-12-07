// Démonstration sans serveur : les fonctions /api/* tournent dans le navigateur,
// les dossiers sont gardés dans le navigateur du visiteur, aucun e-mail n’est envoyé.
import demande from '../../netlify/functions/demande.mjs';
import contact from '../../netlify/functions/contact.mjs';
import disponibiliteApi from '../../netlify/functions/disponibilite.mjs';
import admin from '../../netlify/functions/admin.mjs';
import { creerDemandeDevis, creerMessageContact, modifierDossier, facturer, marquerPayee, noterEnvoiDevis, noterEnvoiFacture, ajouterBlocage } from '../../netlify/lib/dossiers.mjs';
import { aujourdhui, ajouterJours } from '../../netlify/lib/dates.mjs';
import { stockage } from '../../netlify/lib/stockage.mjs';

const script = document.currentScript;
const BASE = script ? script.src.replace(/assets\/js\/demo-api\.js.*$/, '') : './';

// ——— Données d’exemple (clients fictifs) ———
async function semer() {
  const s = await stockage();
  if (await s.lire('compteurs')) return;
  const j = (n) => ajouterJours(aujourdhui(), n);
  const base = (o) => ({ consentement: true, ...o });
  const creer = async (o) => (await creerDemandeDevis(base(o))).dossier;

  const mariage = await creer({
    univers: 'particulier',
    client: { prenom: 'Léa', nom: 'Martin', email: 'lea.martin@example.com', telephone: '079 000 00 01' },
    evenement: { type: 'Mariage', date: j(201), debut: '18:00', fin: '23:30', lieu: 'Domaine d’exemple, Nyon', km: 26, invites: 120 },
    selection: { formuleId: 'signature', decor: 'Mur de roses', optionIds: ['accessoires'] },
  });
  await noterEnvoiDevis(mariage, { envoye: true });
  await modifierDossier(mariage.id, { statut: 'accepte', notes: 'Acompte reçu. Accès au domaine par l’entrée de service.' });

  const pro = await creer({
    univers: 'entreprise',
    client: { prenom: 'Marc', nom: 'Rochat', email: 'marc.rochat@example.com', telephone: '079 000 00 02', societe: 'Société Exemple SA', fonction: 'Responsable événements' },
    evenement: { type: 'Soirée d’entreprise', date: j(12), debut: '19:00', fin: '00:00', lieu: 'Salle d’exemple, Genève', km: 4, invites: 180 },
    selection: { formuleId: 'signature', decor: 'Noir et or', optionIds: [] },
    projet: { branding: 'Logo sur les impressions', objectifs: 'Soirée de fin d’année de l’équipe.' },
  });
  await noterEnvoiDevis(pro, { envoye: true });
  await modifierDossier(pro.id, { statut: 'accepte' });
  const fp = await facturer(pro.id);
  if (fp.dossier) await noterEnvoiFacture(fp.dossier, { envoye: true });

  const anniv = await creer({
    univers: 'particulier',
    client: { prenom: 'Sophie', nom: 'Bernard', email: 'sophie.bernard@example.com', telephone: '079 000 00 03' },
    evenement: { type: 'Anniversaire', date: j(46), debut: '20:00', fin: '01:00', lieu: 'Lausanne', km: null, invites: 60 },
    selection: { formuleId: 'essentiel', decor: 'Terracotta', optionIds: [] },
  });
  await noterEnvoiDevis(anniv, { envoye: true });

  await creer({
    univers: 'particulier',
    client: { prenom: 'Julien', nom: 'Favre', email: 'julien.favre@example.com', telephone: '079 000 00 04' },
    evenement: { type: 'Mariage', date: j(201), debut: '17:00', fin: '23:00', lieu: 'Morges', km: 35, invites: 90 },
    selection: { formuleId: 'prestige', heures: 5, decor: 'Ivoire', optionIds: [] },
    message: 'Est-ce possible d’avoir l’hôte toute la soirée ?',
  });

  const passe = await creer({
    univers: 'particulier',
    client: { prenom: 'Nina', nom: 'Keller', email: 'nina.keller@example.com', telephone: '079 000 00 05' },
    evenement: { type: 'Baptême', date: j(3), debut: '14:00', fin: '18:00', lieu: 'Carouge', km: 3, invites: 40 },
    selection: { formuleId: 'essentiel', decor: 'Olive', optionIds: [] },
  });
  await modifierDossier(passe.id, { statut: 'accepte', evenement: { date: j(-24) } });
  const fpa = await facturer(passe.id);
  if (fpa.dossier) { await noterEnvoiFacture(fpa.dossier, { envoye: true }); await marquerPayee(passe.id, j(-10)); }

  await creerMessageContact({ nom: 'Claire Dubois', email: 'claire.dubois@example.com', telephone: '079 000 00 06', message: 'Bonjour, faites-vous les communions ? Merci de me rappeler.', consentement: 'oui', rappel: 'oui' });
  await ajouterBlocage(j(30), 'Vacances');
}
const pret = semer().catch((e) => console.error('Démo : données d’exemple non créées', e));

// ——— Les appels /api/* sont traités ici ———
const routes = [['/api/demande', demande], ['/api/contact', contact], ['/api/disponibilite', disponibiliteApi], ['/api/admin', admin]];
const fetchOrigine = window.fetch.bind(window);
window.fetch = async (entree, init = {}) => {
  const url = new URL(typeof entree === 'string' ? entree : entree.url, location.href);
  const i = url.pathname.lastIndexOf('/api/');
  if (i < 0) return fetchOrigine(entree, init);
  const chemin = url.pathname.slice(i);
  const route = routes.find(([p]) => chemin === p || chemin.startsWith(p + '/'));
  if (!route) return new Response('{"ok":false,"erreur":"Inconnu"}', { status: 404 });
  await pret;
  const methode = (init.method || 'GET').toUpperCase();
  const req = new Request('https://demo.linstant.local' + chemin + url.search, {
    method: methode, headers: init.headers || {}, body: methode === 'GET' || methode === 'HEAD' ? undefined : init.body,
  });
  try { return await route[1](req); } catch (e) {
    console.error(e);
    return new Response(JSON.stringify({ ok: false, erreur: 'Erreur de la démonstration' }), { status: 500 });
  }
};

// ——— Interface de la démonstration ———
const css = `
.demo-bandeau{position:fixed;left:12px;bottom:12px;z-index:9999;display:flex;gap:10px;align-items:center;flex-wrap:wrap;max-width:calc(100vw - 24px);padding:10px 14px;border-radius:12px;background:#1d1b18;color:#f4ecdc;font:14px/1.4 system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25)}
.demo-bandeau a,.demo-bandeau button{color:#1d1b18;background:#e9c46a;border:0;border-radius:8px;padding:8px 12px;font:600 14px system-ui,sans-serif;text-decoration:none;cursor:pointer;min-height:36px}
.demo-bandeau button.demo-fermer{background:transparent;color:#f4ecdc;padding:8px}
.demo-bandeau a:focus-visible,.demo-bandeau button:focus-visible{outline:2px solid #fff;outline-offset:2px}
.demo-boite{border:0;border-radius:14px;padding:0;max-width:min(860px,94vw);max-height:92vh;box-shadow:0 20px 60px rgba(0,0,0,.35)}
.demo-boite::backdrop{background:rgba(20,18,15,.6)}
.demo-boite__tete{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:14px 18px;background:#1d1b18;color:#f4ecdc;font:600 15px system-ui,sans-serif;position:sticky;top:0}
.demo-boite__tete button{background:#e9c46a;border:0;border-radius:8px;padding:8px 12px;font:600 14px system-ui,sans-serif;cursor:pointer}
.demo-boite__corps{padding:18px;font:15px/1.55 system-ui,sans-serif;color:#1d1b18;background:#fbf8f2}
.demo-boite__corps img{display:block;width:100%;height:auto;border:1px solid #ddd;margin-bottom:12px;background:#fff}
@media (max-width:600px){.demo-bandeau{left:8px;right:8px;bottom:76px;padding:8px 10px;font-size:13px}.demo-bandeau .demo-long{display:none}}
@media (min-width:601px){.demo-bandeau .demo-court{display:none}}
`;

function boite(titre, contenu) {
  const d = document.createElement('dialog');
  d.className = 'demo-boite';
  d.innerHTML = '<div class="demo-boite__tete"><span></span><button type="button">Fermer</button></div><div class="demo-boite__corps"></div>';
  d.querySelector('span').textContent = titre;
  d.querySelector('.demo-boite__corps').append(...contenu);
  d.querySelector('button').addEventListener('click', () => d.close());
  d.addEventListener('close', () => d.remove());
  document.body.append(d);
  d.showModal();
}
const p = (t) => { const e = document.createElement('p'); e.textContent = t; return e; };
const img = (src, alt) => { const e = document.createElement('img'); e.src = BASE + src; e.alt = alt; e.loading = 'lazy'; return e; };

function interceptions(e) {
  const a = e.target.closest && e.target.closest('a[href]');
  if (!a) return;
  const h = a.getAttribute('href');
  if (/devis\.pdf$/.test(h)) {
    e.preventDefault();
    boite('Exemple de devis (PDF)', [p('Sur le site en ligne, ce bouton ouvre le devis PDF de ce dossier. Voici un exemple généré par le site :'), img('assets/img/demo/devis-1.png', 'Exemple de devis PDF L’INSTANT')]);
  } else if (/facture\.pdf$/.test(h)) {
    e.preventDefault();
    boite('Exemple de facture avec QR-facture (PDF)', [p('Sur le site en ligne, ce bouton ouvre la facture PDF, avec la section de paiement QR-facture suisse. Voici un exemple :'), img('assets/img/demo/facture-1.png', 'Exemple de facture, page 1'), img('assets/img/demo/facture-2.png', 'Exemple de facture, section de paiement QR')]);
  } else if (/export\.csv$/.test(h)) {
    e.preventDefault();
    boite('Export CSV', [p('Sur le site en ligne, ce bouton télécharge tous les dossiers dans un fichier CSV lisible par Excel : numéros de devis et de facture, statut, client, date, lieu, formule, total, échéance, paiement.')]);
  } else if (/admin\/contenu/.test(h)) {
    e.preventDefault();
    boite('Contenu du site', [p('Sur le site en ligne, cet espace permet de modifier le site sans développeur : prix des formules, options (activer ou désactiver une prestation), décors, photos, FAQ, équipe, avis, coordonnées, IBAN et mentions légales.'), p('Chaque enregistrement republie le site en une à deux minutes. Il demande un compte GitHub autorisé, c’est pourquoi il n’est pas disponible dans cette démonstration.')]);
  }
}

function bandeau() {
  const style = document.createElement('style');
  style.textContent = css;
  document.head.append(style);
  document.addEventListener('click', interceptions, true);
  let ferme = false;
  try { ferme = sessionStorage.getItem('demo-bandeau') === 'ferme'; } catch (e) { /* rien */ }
  if (ferme) return;
  const estAdmin = /\/admin\//.test(location.pathname);
  const b = document.createElement('div');
  b.className = 'demo-bandeau';
  b.setAttribute('role', 'note');
  const t = document.createElement('span');
  const long = document.createElement('span'); long.className = 'demo-long';
  const court = document.createElement('span'); court.className = 'demo-court';
  long.textContent = estAdmin
    ? 'Démonstration : mot de passe « demo ». Les dossiers sont fictifs et restent dans votre navigateur.'
    : 'Démonstration : les demandes envoyées arrivent dans l’espace de gestion, aucun e-mail n’est envoyé.';
  court.textContent = estAdmin ? 'Démo : mot de passe « demo »' : 'Démo : aucun e-mail envoyé';
  t.append(long, court);
  const lien = document.createElement('a');
  lien.href = estAdmin ? BASE + 'index.html' : BASE + 'admin/index.html';
  lien.textContent = estAdmin ? 'Voir le site' : 'Espace de gestion';
  const x = document.createElement('button');
  x.type = 'button'; x.className = 'demo-fermer'; x.setAttribute('aria-label', 'Masquer ce bandeau'); x.textContent = '✕';
  x.addEventListener('click', () => { b.remove(); try { sessionStorage.setItem('demo-bandeau', 'ferme'); } catch (e) { /* rien */ } });
  b.append(t, lien, x);
  document.body.append(b);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bandeau); else bandeau();
