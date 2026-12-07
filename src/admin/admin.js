// Espace de gestion L’INSTANT : tableau de bord, calendrier, demandes, dossiers, devis et factures.
const vue = document.getElementById('vue');
const etat = { dossiers: [], refs: null, blocages: [], mois: null, jourChoisi: null, filtres: { q: '', statut: '', type: '' } };

// ——— Outils ———
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const chf = (n) => n == null ? '—' : n.toLocaleString('fr-CH', { minimumFractionDigits: Number.isInteger(n) ? 0 : 2, maximumFractionDigits: 2 }) + ' CHF';
const isoLocal = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const auj = () => isoLocal(new Date());
const dateFr = (iso, opts = { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }) => iso ? new Date(iso.slice(0, 10) + 'T12:00:00').toLocaleDateString('fr-CH', opts) : '—';
const dateHeure = (iso) => iso ? new Date(iso).toLocaleString('fr-CH', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '';
const statutHtml = (s) => `<span class="statut" style="--c:var(--s-${esc(s)})">${esc(etat.refs?.statuts[s] || s)}</span>`;
const RESERVANT = ['accepte', 'facture', 'payee'];
const EN_ATTENTE = ['nouvelle', 'devis_envoye'];

function toast(message, erreur = false) {
  const t = document.getElementById('toast');
  t.textContent = message;
  t.className = 'toast' + (erreur ? ' toast--erreur' : '');
  t.hidden = false;
  clearTimeout(toast.minuteur);
  toast.minuteur = setTimeout(() => { t.hidden = true; }, erreur ? 6000 : 3000);
}

async function api(chemin, { methode = 'GET', corps } = {}) {
  const rep = await fetch('/api/admin/' + chemin, {
    method: methode, credentials: 'same-origin',
    headers: corps ? { 'Content-Type': 'application/json' } : {},
    body: corps ? JSON.stringify(corps) : undefined,
  });
  if (rep.status === 401 && chemin !== 'connexion') { afficherConnexion(); throw new Error('Session expirée, reconnectez-vous.'); }
  const res = await rep.json().catch(() => ({ ok: false, erreur: 'Réponse illisible du serveur' }));
  if (!rep.ok || !res.ok) throw new Error(res.erreur || 'Erreur ' + rep.status);
  return res;
}

async function action(fn, succes) {
  try { const r = await fn(); if (succes) toast(succes); return r; } catch (e) { toast(e.message, true); return null; }
}

// ——— Connexion ———
function afficherConnexion() {
  document.getElementById('app').hidden = true;
  document.getElementById('ecran-connexion').hidden = false;
  document.getElementById('mdp').focus();
}
document.getElementById('form-connexion').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = document.getElementById('erreur-connexion');
  err.hidden = true;
  try {
    await api('connexion', { methode: 'POST', corps: { motDePasse: document.getElementById('mdp').value } });
    document.getElementById('mdp').value = '';
    demarrer();
  } catch (ex) { err.textContent = ex.message; err.hidden = false; }
});
document.getElementById('deconnexion').addEventListener('click', async () => { await api('deconnexion', { methode: 'POST' }).catch(() => {}); afficherConnexion(); });

async function charger() {
  const [d, b] = await Promise.all([api('dossiers'), api('blocages')]);
  etat.dossiers = d.dossiers;
  etat.blocages = b.liste;
  const n = etat.dossiers.filter((x) => x.statut === 'nouvelle').length;
  const p = document.getElementById('compteur-nouvelles');
  p.textContent = n; p.hidden = !n;
}

async function demarrer() {
  try {
    await api('moi');
    etat.refs = await api('references');
    await charger();
  } catch (e) { afficherConnexion(); return; }
  document.getElementById('ecran-connexion').hidden = true;
  document.getElementById('app').hidden = false;
  router();
}

// ——— Navigation par ancre (#tableau, #calendrier, #demandes, #dossier-<id>, #nouveau) ———
function router() {
  const h = location.hash.slice(1) || 'tableau';
  const nom = h.startsWith('dossier-') ? 'demandes' : h;
  document.querySelectorAll('.barre nav a[data-vue]').forEach((a) => a.toggleAttribute('aria-current', a.dataset.vue === nom));
  if (h.startsWith('dossier-')) return vueDossier(h.slice(8));
  ({ tableau: vueTableau, calendrier: vueCalendrier, demandes: vueDemandes, nouveau: vueNouveau }[h] || vueTableau)();
  vue.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', router);

// ——— Tableau de bord ———
function vueTableau() {
  const ds = etat.dossiers;
  const devis = ds.filter((d) => d.type === 'devis');
  const a = auj();
  const dans30 = isoLocal(new Date(Date.now() + 30 * 864e5));
  const annee = a.slice(0, 4);
  const nouvelles = ds.filter((d) => d.statut === 'nouvelle');
  const attente = devis.filter((d) => d.statut === 'devis_envoye');
  const avenir = devis.filter((d) => RESERVANT.includes(d.statut) && d.date >= a).sort((x, y) => x.date.localeCompare(y.date));
  const mois30 = avenir.filter((d) => d.date <= dans30);
  const caAvenir = avenir.reduce((s, d) => s + (d.total || 0), 0);
  const encaisse = devis.filter((d) => d.statut === 'payee' && (d.date || '').startsWith(annee)).reduce((s, d) => s + (d.total || 0), 0);
  const impayees = devis.filter((d) => d.statut === 'facture');
  const retard = impayees.filter((d) => d.echeance && d.echeance < a);
  const aFacturer = devis.filter((d) => d.statut === 'accepte' && d.date < a);
  const aConfirmer = devis.filter((d) => EN_ATTENTE.includes(d.statut) && d.aConfirmer);
  const rappels = ds.filter((d) => d.type === 'contact' && d.statut === 'nouvelle');
  const r = etat.refs.reglages;
  const lien = (d, sous) => `<li><a href="#dossier-${esc(d.id)}"><span>${esc(d.client)}${d.societe ? ' · ' + esc(d.societe) : ''}<small>${sous}</small></span>${statutHtml(d.statut)}</a></li>`;
  const aFaire = [
    ...nouvelles.map((d) => lien(d, d.type === 'contact' ? 'Message à traiter' : `Demande du ${dateFr(d.date)} · ${d.devisEnvoye ? 'devis envoyé automatiquement' : 'devis à envoyer'}`)),
    ...aConfirmer.filter((d) => d.statut !== 'nouvelle').map((d) => lien(d, `${d.aConfirmer} montant(s) à confirmer dans le devis`)),
    ...aFacturer.map((d) => lien(d, `Événement passé le ${dateFr(d.date)} : à facturer`)),
    ...retard.map((d) => lien(d, `Facture ${esc(d.facture)} en retard depuis le ${dateFr(d.echeance)}`)),
  ];
  vue.innerHTML = `
    <div class="entete-vue"><div><h1>Tableau de bord</h1><p>${dateFr(a, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</p></div>
      <div class="actions"><a class="b b--plein" href="#nouveau">Nouveau dossier</a><a class="b" href="/api/admin/export.csv">Exporter (CSV)</a></div></div>
    ${!r.emailConfigure ? '<p class="alerte">Envoi d’e-mails pas encore configuré : les devis ne partent pas automatiquement. Ajoutez la clé RESEND_API_KEY dans Netlify (voir le guide).</p>' : ''}
    ${r.ibanAFournir ? '<p class="alerte">IBAN de démonstration : renseignez le vrai IBAN dans « Contenu du site » avant d’envoyer une facture.</p>' : ''}
    <div class="grille grille--kpi">
      <a class="carte kpi${nouvelles.length ? ' kpi--alerte' : ''}" href="#demandes" data-filtre-statut="nouvelle"><span>Nouvelles demandes</span><strong>${nouvelles.length}</strong><small>dont ${rappels.length} message(s)</small></a>
      <a class="carte kpi" href="#demandes" data-filtre-statut="devis_envoye"><span>Devis en attente de réponse</span><strong>${attente.length}</strong><small>${chf(attente.reduce((s, d) => s + (d.total || 0), 0))}</small></a>
      <a class="carte kpi" href="#calendrier"><span>Événements dans les 30 jours</span><strong>${mois30.length}</strong><small>${avenir.length} réservés à venir</small></a>
      <div class="carte kpi"><span>Chiffre d’affaires réservé à venir</span><strong>${chf(caAvenir)}</strong><small>${chf(encaisse)} encaissés en ${annee}</small></div>
      <a class="carte kpi${retard.length ? ' kpi--alerte' : ''}" href="#demandes" data-filtre-statut="facture"><span>Factures impayées</span><strong>${impayees.length}</strong><small>${chf(impayees.reduce((s, d) => s + (d.total || 0), 0))}${retard.length ? ` · ${retard.length} en retard` : ''}</small></a>
    </div>
    <div class="grille grille--2">
      <section class="carte"><h2>À faire</h2>${aFaire.length ? `<ul class="liste">${aFaire.join('')}</ul>` : '<p class="vide">Rien en attente. Les nouvelles demandes du site apparaîtront ici.</p>'}</section>
      <section class="carte"><h2>Prochains événements</h2>${avenir.length ? `<ul class="liste">${avenir.slice(0, 8).map((d) => `<li><a href="#dossier-${esc(d.id)}"><span><strong>${dateFr(d.date)}</strong> · ${esc(d.client)}<small>${esc(d.typeEvenement)} · ${esc(d.lieu)} · ${esc(d.formule)}</small></span><span>${chf(d.total)}</span></a></li>`).join('')}</ul>` : '<p class="vide">Aucun événement réservé pour le moment.</p>'}</section>
    </div>`;
  vue.querySelectorAll('[data-filtre-statut]').forEach((el) => el.addEventListener('click', () => { etat.filtres = { q: '', statut: el.dataset.filtreStatut, type: '' }; }));
}

// ——— Calendrier ———
function vueCalendrier() {
  if (!etat.mois) { const d = new Date(); etat.mois = new Date(d.getFullYear(), d.getMonth(), 1); }
  const m = etat.mois;
  const premier = new Date(m.getFullYear(), m.getMonth(), 1);
  const debut = new Date(premier);
  debut.setDate(1 - ((premier.getDay() + 6) % 7)); // lundi
  const parDate = {};
  for (const d of etat.dossiers) if (d.date && d.type === 'devis' && !['refuse', 'annule'].includes(d.statut)) (parDate[d.date] ||= []).push(d);
  const blocages = Object.fromEntries(etat.blocages.map((b) => [b.date, b.motif]));
  const cap = etat.refs.reglages.capaciteParJour;
  const a = auj();
  let cases = '';
  for (let i = 0; i < 42; i++) {
    const j = new Date(debut); j.setDate(debut.getDate() + i);
    const iso = isoLocal(j);
    const evts = (parDate[iso] || []).sort((x, y) => RESERVANT.includes(y.statut) - RESERVANT.includes(x.statut));
    const reserves = evts.filter((d) => RESERVANT.includes(d.statut)).length;
    const conflit = reserves > cap || (reserves >= cap && evts.length > reserves) || (blocages[iso] && evts.length);
    const cls = ['cal__case', j.getMonth() !== m.getMonth() && 'cal__case--hors', iso === a && 'cal__case--auj', blocages[iso] && 'cal__case--bloque', conflit && 'cal__case--conflit'].filter(Boolean).join(' ');
    cases += `<button type="button" class="${cls}" data-jour="${iso}" aria-pressed="${etat.jourChoisi === iso}" aria-label="${dateFr(iso, { weekday: 'long', day: 'numeric', month: 'long' })}${evts.length ? ', ' + evts.length + ' dossier(s)' : ''}${conflit ? ', conflit' : ''}">
      <span class="cal__num">${j.getDate()}</span>
      ${blocages[iso] ? `<span class="cal__bloc">Bloqué : ${esc(blocages[iso])}</span>` : ''}
      ${evts.slice(0, 3).map((d) => `<span class="cal__evt" style="--c:var(--s-${esc(d.statut)})">${esc(d.debut)} ${esc(d.client)}</span>`).join('')}
      ${evts.length > 3 ? `<span class="cal__bloc">+ ${evts.length - 3} autre(s)</span>` : ''}
    </button>`;
  }
  const titre = m.toLocaleDateString('fr-CH', { month: 'long', year: 'numeric' });
  vue.innerHTML = `
    <div class="entete-vue"><div><h1>Calendrier</h1><p>Demandes et réservations par date d’événement. Cliquez sur un jour pour le détail, pour bloquer la date ou créer un dossier.</p></div></div>
    <div class="cal-entete">
      <button class="b" type="button" data-mois="-1" aria-label="Mois précédent">‹</button>
      <h2 aria-live="polite">${esc(titre)}</h2>
      <button class="b" type="button" data-mois="1" aria-label="Mois suivant">›</button>
      <button class="b" type="button" data-mois="0">Aujourd’hui</button>
    </div>
    <p class="legende">${['nouvelle', 'devis_envoye', 'accepte', 'facture', 'payee'].map(statutHtml).join('')}<span class="statut" style="--c:var(--terra)">Conflit de date</span></p>
    <div class="cal" role="grid">${['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'].map((n) => `<div class="cal__jour-nom">${n}</div>`).join('')}${cases}</div>
    <div class="cal-detail" id="cal-detail"></div>`;
  vue.querySelectorAll('[data-mois]').forEach((b) => b.addEventListener('click', () => {
    const k = Number(b.dataset.mois);
    const d = new Date();
    etat.mois = k === 0 ? new Date(d.getFullYear(), d.getMonth(), 1) : new Date(m.getFullYear(), m.getMonth() + k, 1);
    vueCalendrier();
  }));
  vue.querySelectorAll('[data-jour]').forEach((b) => b.addEventListener('click', () => { etat.jourChoisi = b.dataset.jour; vueCalendrier(); document.getElementById('cal-detail').scrollIntoView({ block: 'nearest' }); }));
  if (etat.jourChoisi) detailJour(etat.jourChoisi, parDate[etat.jourChoisi] || [], blocages[etat.jourChoisi]);
}

function detailJour(iso, evts, bloque) {
  const zone = document.getElementById('cal-detail');
  zone.innerHTML = `<section class="carte"><h2>${dateFr(iso, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</h2>
    ${evts.length ? `<ul class="liste">${evts.map((d) => `<li><a href="#dossier-${esc(d.id)}"><span>${esc(d.debut)}–${esc(d.fin)} · ${esc(d.client)}${d.societe ? ' · ' + esc(d.societe) : ''}<small>${esc(d.typeEvenement)} · ${esc(d.lieu)} · ${esc(d.formule)} · ${chf(d.total)}</small></span>${statutHtml(d.statut)}</a></li>`).join('')}</ul>` : '<p class="vide">Aucun dossier ce jour-là.</p>'}
    <div class="actions" style="margin-top:14px">
      ${bloque ? `<button class="b" type="button" id="debloquer">Débloquer la date (${esc(bloque)})</button>` : `<input id="motif" placeholder="Motif (vacances, entretien…)" style="max-width:260px"><button class="b" type="button" id="bloquer">Bloquer cette date</button>`}
      <a class="b b--plein" href="#nouveau" id="nouveau-jour">Nouveau dossier à cette date</a>
    </div></section>`;
  zone.querySelector('#bloquer')?.addEventListener('click', async () => {
    const r = await action(() => api('blocages', { methode: 'POST', corps: { date: iso, motif: zone.querySelector('#motif').value } }), 'Date bloquée : elle apparaît comme indisponible sur le site.');
    if (r) { etat.blocages = r.liste; vueCalendrier(); }
  });
  zone.querySelector('#debloquer')?.addEventListener('click', async () => {
    const r = await action(() => api('blocages', { methode: 'DELETE', corps: { date: iso } }), 'Date débloquée.');
    if (r) { etat.blocages = r.liste; vueCalendrier(); }
  });
  zone.querySelector('#nouveau-jour').addEventListener('click', () => { etat.dateNouveau = iso; });
}

// ——— Liste des demandes ———
function vueDemandes() {
  const f = etat.filtres;
  vue.innerHTML = `
    <div class="entete-vue"><div><h1>Demandes et dossiers</h1><p>Toutes les demandes du site, les devis et les factures.</p></div>
      <div class="actions"><a class="b b--plein" href="#nouveau">Nouveau dossier</a><a class="b" href="/api/admin/export.csv">Exporter (CSV)</a></div></div>
    <div class="filtres">
      <input type="search" id="f-q" placeholder="Rechercher un nom, une société, un n°…" value="${esc(f.q)}" aria-label="Rechercher">
      <select id="f-statut" aria-label="Statut"><option value="">Tous les statuts</option>${Object.entries(etat.refs.statuts).map(([k, v]) => `<option value="${k}"${f.statut === k ? ' selected' : ''}>${esc(v)}</option>`).join('')}</select>
      <select id="f-type" aria-label="Type"><option value="">Devis et messages</option><option value="devis"${f.type === 'devis' ? ' selected' : ''}>Devis</option><option value="contact"${f.type === 'contact' ? ' selected' : ''}>Messages de contact</option></select>
    </div>
    <div class="tableau-defile"><table><thead><tr><th>N°</th><th>Reçu le</th><th>Client</th><th>Événement</th><th>Formule</th><th class="n">Total</th><th>Statut</th></tr></thead><tbody id="lignes"></tbody></table></div>`;
  const remplir = () => {
    const q = f.q.toLowerCase();
    const liste = etat.dossiers.filter((d) => (!f.statut || d.statut === f.statut) && (!f.type || d.type === f.type)
      && (!q || [d.client, d.societe, d.email, d.devis, d.facture, d.lieu].join(' ').toLowerCase().includes(q)));
    document.getElementById('lignes').innerHTML = liste.length ? liste.map((d) => `<tr data-id="${esc(d.id)}" tabindex="0">
      <td>${esc(d.facture || d.devis || 'Message')}</td><td>${dateHeure(d.creeLe)}</td>
      <td><strong>${esc(d.client)}</strong>${d.societe ? `<p class="petit">${esc(d.societe)}</p>` : ''}</td>
      <td>${d.date ? dateFr(d.date) : '—'}<p class="petit">${esc(d.typeEvenement)}</p></td>
      <td>${esc(d.formule)}</td><td class="n">${chf(d.total)}${d.aConfirmer ? '<p class="petit">+ à confirmer</p>' : ''}</td><td>${statutHtml(d.statut)}</td></tr>`).join('')
      : '<tr><td colspan="7" class="vide">Aucun dossier ne correspond.</td></tr>';
  };
  remplir();
  const maj = () => { f.q = document.getElementById('f-q').value; f.statut = document.getElementById('f-statut').value; f.type = document.getElementById('f-type').value; remplir(); };
  ['f-q', 'f-statut', 'f-type'].forEach((id) => document.getElementById(id).addEventListener('input', maj));
  const ouvrir = (e) => { const tr = e.target.closest('tr[data-id]'); if (tr) location.hash = 'dossier-' + tr.dataset.id; };
  document.getElementById('lignes').addEventListener('click', ouvrir);
  document.getElementById('lignes').addEventListener('keydown', (e) => { if (e.key === 'Enter') ouvrir(e); });
}

// ——— Dossier ———
async function vueDossier(id) {
  vue.innerHTML = '<p class="vide">Chargement du dossier…</p>';
  let d;
  try { d = (await api('dossiers/' + id)).dossier; } catch (e) { vue.innerHTML = `<p class="erreur">${esc(e.message)}</p><p><a href="#demandes">Retour à la liste</a></p>`; return; }
  const c = d.client, e = d.evenement, v = d.devis, fa = d.facture;
  const memeJour = etat.dossiers.filter((x) => x.id !== d.id && x.type === 'devis' && x.date && x.date === e.date && !['refuse', 'annule'].includes(x.statut));
  const opt = (id2) => etat.refs.catalogue.options.find((o) => o.id === id2)?.nom || id2;
  const formule = etat.refs.formules.find((f) => f.id === d.selection?.formuleId)?.nom || '';
  vue.innerHTML = `
    <p><a href="#demandes">← Toutes les demandes</a></p>
    <div class="dossier-entete">
      <div><h1>${esc([c.prenom, c.nom].filter(Boolean).join(' '))}${c.societe ? ' · ' + esc(c.societe) : ''} ${statutHtml(d.statut)}</h1>
      <p class="petit">${d.type === 'contact' ? 'Message de contact' : 'Devis ' + esc(v.numero) + (v.revision > 1 ? ' (version ' + v.revision + ')' : '')}${fa ? ' · Facture ' + esc(fa.numero) : ''} · reçu le ${dateHeure(d.creeLe)} · univers ${esc(d.univers)}</p></div>
    </div>
    <div class="barre-actions">
      <label for="statut" class="visuellement-cache">Statut</label>
      <select id="statut">${Object.entries(etat.refs.statuts).map(([k, l]) => `<option value="${k}"${d.statut === k ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>
      ${v ? `<a class="b" href="/api/admin/dossiers/${esc(d.id)}/devis.pdf" target="_blank" rel="noopener">Voir le devis (PDF)</a>
      <button class="b${v.envoyeLe ? '' : ' b--plein'}" type="button" data-act="envoyer-devis">${v.envoyeLe ? 'Renvoyer le devis' : 'Envoyer le devis'}</button>` : ''}
      ${v && !fa ? '<button class="b b--terra" type="button" data-act="facturer">Transformer en facture</button>' : ''}
      ${fa ? `<a class="b" href="/api/admin/dossiers/${esc(d.id)}/facture.pdf" target="_blank" rel="noopener">Voir la facture (PDF)</a>
      <button class="b${fa.envoyeeLe ? '' : ' b--plein'}" type="button" data-act="envoyer-facture">${fa.envoyeeLe ? 'Renvoyer la facture' : 'Envoyer la facture'}</button>
      ${fa.payeeLe ? '' : '<button class="b" type="button" data-act="payee">Marquer comme payée</button>'}` : ''}
      <a class="b" href="mailto:${esc(c.email)}">Écrire au client</a>${c.telephone ? `<a class="b" href="tel:${esc(c.telephone.replace(/\s/g, ''))}">Appeler</a>` : ''}
    </div>
    ${memeJour.length ? `<div class="conflit"><strong>Même date :</strong> ${memeJour.map((x) => `<a href="#dossier-${esc(x.id)}">${esc(x.client)}</a> (${esc(etat.refs.statuts[x.statut])})`).join(', ')}. Capacité : ${etat.refs.reglages.capaciteParJour} photobooth par jour.</div>` : ''}
    <div class="grille grille--2">
      <section class="carte"><h2>Client</h2>
        <div class="champs" data-groupe="client">
          ${[['prenom', 'Prénom'], ['nom', 'Nom'], ['email', 'E-mail'], ['telephone', 'Téléphone'], ['societe', 'Entreprise'], ['fonction', 'Fonction']].map(([k, l]) => `<div><label for="c-${k}">${l}</label><input id="c-${k}" data-champ="${k}" value="${esc(c[k])}"></div>`).join('')}
        </div>
      </section>
      <section class="carte"><h2>Événement</h2>
        <div class="champs" data-groupe="evenement">
          <div><label for="e-type">Type</label><input id="e-type" data-champ="type" value="${esc(e.type)}"></div>
          <div><label for="e-date">Date</label><input id="e-date" type="date" data-champ="date" value="${esc(e.date)}"></div>
          <div><label for="e-debut">Début</label><input id="e-debut" type="time" data-champ="debut" value="${esc(e.debut)}"></div>
          <div><label for="e-fin">Fin</label><input id="e-fin" type="time" data-champ="fin" value="${esc(e.fin)}"></div>
          <div class="large"><label for="e-lieu">Lieu</label><input id="e-lieu" data-champ="lieu" value="${esc(e.lieu)}"></div>
          <div><label for="e-invites">Invités</label><input id="e-invites" type="number" data-champ="invites" value="${esc(e.invites ?? '')}"></div>
          <div><label>Distance indiquée</label><input value="${e.km == null ? 'non indiquée' : esc(e.km) + ' km'}" disabled></div>
        </div>
        <div class="actions" style="margin-top:12px"><button class="b b--plein" type="button" data-act="enregistrer-infos">Enregistrer client et événement</button></div>
      </section>
    </div>
    ${d.type === 'devis' ? `
    <div class="grille grille--2" style="margin-top:16px">
      <section class="carte"><h2>Choix du client</h2>
        <dl class="infos"><dt>Formule</dt><dd>${esc(formule)}${d.selection?.heures && d.selection.formuleId === 'prestige' ? ' · ' + esc(d.selection.heures) + ' h d’hôte' : ''}</dd>
        <dt>Décor</dt><dd>${esc(d.selection?.decor || '—')}</dd>
        <dt>Options</dt><dd>${(d.selection?.optionIds || []).map((o) => esc(opt(o))).join(', ') || '—'}</dd>
        ${d.univers === 'entreprise' ? `<dt>Marque</dt><dd>${esc(d.projet?.branding || '—')}</dd><dt>Collecte e-mails</dt><dd>${esc(d.projet?.collecte || '—')}</dd><dt>Objectifs</dt><dd>${esc(d.projet?.objectifs || '—')}</dd>` : ''}
        <dt>Message</dt><dd>${esc(d.message || '—')}</dd><dt>Nouvelles</dt><dd>${d.newsletter ? 'Accepte de recevoir des nouvelles' : 'Non'}</dd></dl>
      </section>
      <section class="carte"><h2>Notes internes</h2><textarea id="notes" aria-label="Notes internes" placeholder="Visibles uniquement par l’équipe">${esc(d.notes)}</textarea>
        <div class="actions" style="margin-top:10px"><button class="b" type="button" data-act="notes">Enregistrer les notes</button></div></section>
    </div>
    <section class="carte" style="margin-top:16px"><h2>${fa ? 'Lignes de la facture (verrouillées)' : 'Lignes du devis'}</h2>
      ${fa ? '' : '<p class="petit" style="margin:-6px 0 10px">Ajustez les montants « à confirmer », ajoutez un supplément ou une remise (montant négatif), puis enregistrez et renvoyez le devis.</p>'}
      <div class="tableau-defile"><table class="lignes-devis"><thead><tr><th>Désignation</th><th>Détail</th><th>Inclus</th><th class="n">Montant CHF</th><th></th></tr></thead><tbody id="lignes-devis"></tbody></table></div>
      <div class="total-devis"><span>Total</span><strong id="total-devis"></strong></div>
      ${fa ? '' : '<div class="actions" style="margin-top:12px"><button class="b" type="button" data-act="ajouter-ligne">Ajouter une ligne</button><button class="b b--plein" type="button" data-act="enregistrer-lignes">Enregistrer le devis</button></div>'}
    </section>` : `
    <section class="carte" style="margin-top:16px"><h2>Message</h2><p>${esc(d.message).replace(/\n/g, '<br>')}</p>${d.rappel ? '<p><strong>Souhaite être rappelé(e).</strong></p>' : ''}
      <h2 style="margin-top:16px">Notes internes</h2><textarea id="notes" aria-label="Notes internes">${esc(d.notes)}</textarea>
      <div class="actions" style="margin-top:10px"><button class="b" type="button" data-act="notes">Enregistrer les notes</button><a class="b b--plein" href="#nouveau" id="convertir">Créer un devis pour ce contact</a></div></section>`}
    <section class="carte" style="margin-top:16px"><h2>Historique</h2>
      <ul class="liste historique">${(d.historique || []).slice().reverse().map((h) => `<li><div class="ligne"><span>${esc(h.quoi)}<time>${dateHeure(h.le)}</time></span></div></li>`).join('')}</ul>
      <div class="actions" style="margin-top:14px"><button class="b b--danger" type="button" data-act="supprimer">Supprimer définitivement ce dossier</button></div>
    </section>`;

  // Lignes du devis
  let lignes = v ? v.lignes.map((l) => ({ ...l })) : [];
  const verrou = !!fa;
  const dessinerLignes = () => {
    const tb = document.getElementById('lignes-devis');
    if (!tb) return;
    tb.innerHTML = lignes.map((l, i) => `<tr data-i="${i}">
      <td><input data-k="libelle" value="${esc(l.libelle)}" aria-label="Désignation" ${verrou ? 'disabled' : ''}></td>
      <td><input data-k="detail" value="${esc(l.detail)}" aria-label="Détail" ${verrou ? 'disabled' : ''}></td>
      <td><input type="checkbox" data-k="inclus" ${l.type === 'inclus' ? 'checked' : ''} aria-label="Inclus" ${verrou ? 'disabled' : ''} style="width:auto;min-height:0"></td>
      <td class="n"><input class="montant" type="number" step="0.05" data-k="montant" value="${l.montant ?? ''}" placeholder="À confirmer" aria-label="Montant" ${verrou || l.type === 'inclus' ? 'disabled' : ''}></td>
      <td>${verrou ? '' : `<button class="b b--lien" type="button" data-suppr="${i}">Retirer</button>`}</td></tr>`).join('');
    const total = lignes.reduce((s, l) => s + (typeof l.montant === 'number' ? l.montant : 0), 0);
    const manquants = lignes.filter((l) => l.montant == null && l.type !== 'inclus').length;
    document.getElementById('total-devis').textContent = chf(Math.round(total * 20) / 20) + (manquants ? ` + ${manquants} à confirmer` : '');
  };
  dessinerLignes();
  document.getElementById('lignes-devis')?.addEventListener('input', (ev) => {
    const tr = ev.target.closest('tr[data-i]'); if (!tr) return;
    const l = lignes[Number(tr.dataset.i)]; const k = ev.target.dataset.k;
    if (k === 'montant') l.montant = ev.target.value === '' ? null : Number(ev.target.value);
    else if (k === 'inclus') { l.type = ev.target.checked ? 'inclus' : 'option'; if (ev.target.checked) l.montant = 0; dessinerLignes(); return; }
    else l[k] = ev.target.value;
    const total = lignes.reduce((s, x) => s + (typeof x.montant === 'number' ? x.montant : 0), 0);
    const manquants = lignes.filter((x) => x.montant == null && x.type !== 'inclus').length;
    document.getElementById('total-devis').textContent = chf(Math.round(total * 20) / 20) + (manquants ? ` + ${manquants} à confirmer` : '');
  });
  document.getElementById('lignes-devis')?.addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-suppr]'); if (!b) return;
    lignes.splice(Number(b.dataset.suppr), 1); dessinerLignes();
  });

  const recharger = async (nouveau) => { await charger(); if (nouveau) vueDossier(id); };
  document.getElementById('statut').addEventListener('change', async (ev) => {
    if (await action(() => api('dossiers/' + id, { methode: 'PATCH', corps: { statut: ev.target.value } }), 'Statut mis à jour.')) recharger(true);
  });
  document.getElementById('convertir')?.addEventListener('click', () => { etat.prerempli = { client: c, evenement: e, univers: d.univers }; });
  vue.querySelectorAll('[data-act]').forEach((b) => b.addEventListener('click', async () => {
    const act = b.dataset.act;
    b.disabled = true;
    let ok = null;
    if (act === 'enregistrer-infos') {
      const lire = (g) => Object.fromEntries([...vue.querySelectorAll(`[data-groupe="${g}"] [data-champ]`)].map((i) => [i.dataset.champ, i.value]));
      ok = await action(() => api('dossiers/' + id, { methode: 'PATCH', corps: { client: lire('client'), evenement: lire('evenement') } }), 'Informations enregistrées.');
    } else if (act === 'notes') {
      ok = await action(() => api('dossiers/' + id, { methode: 'PATCH', corps: { notes: document.getElementById('notes').value } }), 'Notes enregistrées.');
    } else if (act === 'ajouter-ligne') {
      lignes.push({ type: 'option', libelle: 'Nouvelle ligne', detail: '', montant: 0 }); dessinerLignes(); b.disabled = false; return;
    } else if (act === 'enregistrer-lignes') {
      ok = await action(() => api('dossiers/' + id, { methode: 'PATCH', corps: { lignes } }), 'Devis enregistré. Pensez à le renvoyer au client.');
    } else if (act === 'envoyer-devis') {
      ok = await action(() => api(`dossiers/${id}/devis/envoyer`, { methode: 'POST' }), `Devis envoyé à ${c.email}.`);
    } else if (act === 'facturer') {
      if (confirmerAction(b, 'Confirmer : créer la facture ?')) ok = await action(() => api(`dossiers/${id}/facture`, { methode: 'POST' }), 'Facture créée. Vous pouvez la vérifier puis l’envoyer.');
      else { b.disabled = false; return; }
    } else if (act === 'envoyer-facture') {
      ok = await action(() => api(`dossiers/${id}/facture/envoyer`, { methode: 'POST' }), `Facture envoyée à ${c.email}.`);
    } else if (act === 'payee') {
      ok = await action(() => api(`dossiers/${id}/payee`, { methode: 'POST', corps: { date: auj() } }), 'Paiement enregistré.');
    } else if (act === 'supprimer') {
      if (confirmerAction(b, 'Cliquez encore pour supprimer définitivement')) {
        if (await action(() => api('dossiers/' + id, { methode: 'DELETE' }), 'Dossier supprimé.')) { await charger(); location.hash = 'demandes'; }
      }
      b.disabled = false; return;
    }
    b.disabled = false;
    if (ok) recharger(true);
  }));
}

// Double clic de confirmation (pas de boîte de dialogue système)
function confirmerAction(bouton, texte) {
  if (bouton.dataset.confirme === '1') return true;
  bouton.dataset.confirme = '1';
  bouton.dataset.texte = bouton.textContent;
  bouton.textContent = texte;
  setTimeout(() => { bouton.dataset.confirme = ''; bouton.textContent = bouton.dataset.texte; }, 4000);
  return false;
}

// ——— Nouveau dossier (réservation prise par téléphone, salon…) ———
function vueNouveau() {
  const pre = etat.prerempli || {};
  etat.prerempli = null;
  const date = etat.dateNouveau || pre.evenement?.date || '';
  etat.dateNouveau = null;
  const cat = etat.refs.catalogue;
  const univers = pre.univers || 'particulier';
  vue.innerHTML = `
    <div class="entete-vue"><div><h1>Nouveau dossier</h1><p>Pour une demande reçue par téléphone, e-mail ou sur un salon. Le devis est calculé avec les tarifs du site, vous pourrez l’ajuster ensuite.</p></div></div>
    <form class="carte" id="form-nouveau">
      <div class="champs">
        <div><label for="n-univers">Univers</label><select id="n-univers" name="univers"><option value="particulier">Particulier</option><option value="entreprise"${univers === 'entreprise' ? ' selected' : ''}>Entreprise</option></select></div>
        <div><label for="n-prenom">Prénom</label><input id="n-prenom" name="prenom" value="${esc(pre.client?.prenom)}"></div>
        <div><label for="n-nom">Nom *</label><input id="n-nom" name="nom" required value="${esc(pre.client?.nom)}"></div>
        <div><label for="n-societe">Entreprise</label><input id="n-societe" name="societe" value="${esc(pre.client?.societe)}"></div>
        <div><label for="n-email">E-mail</label><input id="n-email" name="email" type="email" value="${esc(pre.client?.email)}"></div>
        <div><label for="n-tel">Téléphone</label><input id="n-tel" name="telephone" value="${esc(pre.client?.telephone)}"></div>
        <div><label for="n-type">Type d’événement</label><input id="n-type" name="type" value="${esc(pre.evenement?.type)}"></div>
        <div><label for="n-date">Date</label><input id="n-date" name="date" type="date" value="${esc(date)}"></div>
        <div><label for="n-debut">Début</label><input id="n-debut" name="debut" type="time"></div>
        <div><label for="n-fin">Fin</label><input id="n-fin" name="fin" type="time"></div>
        <div class="large"><label for="n-lieu">Lieu</label><input id="n-lieu" name="lieu" value="${esc(pre.evenement?.lieu)}"></div>
        <div><label for="n-km">Distance depuis Genève (km)</label><input id="n-km" name="km" type="number" min="0"></div>
        <div><label for="n-invites">Invités</label><input id="n-invites" name="invites" type="number" min="0"></div>
        <div><label for="n-formule">Formule</label><select id="n-formule" name="formuleId">${etat.refs.formules.map((f) => `<option value="${esc(f.id)}"${f.id === 'signature' ? ' selected' : ''}>${esc(f.nom)}</option>`).join('')}</select></div>
        <div><label for="n-heures">Heures d’hôte (Prestige)</label><input id="n-heures" name="heures" type="number" min="0" value="5"></div>
        <div><label for="n-decor">Décor</label><select id="n-decor" name="decor"><option value="">À définir</option>${etat.refs.decors.map((x) => `<option>${esc(x)}</option>`).join('')}</select></div>
        <div class="large"><span style="font-size:.85rem;color:var(--gris)">Options</span><div class="cases">${cat.options.map((o) => `<label><input type="checkbox" name="options" value="${esc(o.id)}">${esc(o.nom)}</label>`).join('')}</div></div>
        <div class="large"><label for="n-notes">Notes internes</label><textarea id="n-notes" name="notes"></textarea></div>
      </div>
      <div class="actions" style="margin-top:14px"><button class="b b--plein" type="submit">Créer le dossier et le devis</button></div>
    </form>`;
  document.getElementById('form-nouveau').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const fd = new FormData(ev.target);
    const g = (k) => fd.get(k) || '';
    const corps = {
      univers: g('univers'),
      client: { prenom: g('prenom'), nom: g('nom'), email: g('email'), telephone: g('telephone'), societe: g('societe') },
      evenement: { type: g('type'), date: g('date'), debut: g('debut'), fin: g('fin'), lieu: g('lieu'), km: g('km'), invites: g('invites') },
      selection: { formuleId: g('formuleId'), heures: g('heures'), decor: g('decor'), optionIds: fd.getAll('options') },
      notes: g('notes'),
    };
    const r = await action(() => api('dossiers', { methode: 'POST', corps }), 'Dossier créé.');
    if (r) { await charger(); location.hash = 'dossier-' + r.dossier.id; }
  });
}

demarrer();
