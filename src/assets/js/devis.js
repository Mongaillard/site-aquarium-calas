// Simulateur de devis : étapes, estimation en direct, sauvegarde du brouillon, envoi.
import { calculerDevis, formaterChf } from './devis-calc.js';

const form = document.getElementById('simulateur');
if (form) {
  const univers = form.dataset.univers;
  const catalogue = JSON.parse(document.getElementById('catalogue').textContent);
  const cle = 'linstant-devis-' + univers;
  const etapes = [...form.querySelectorAll('.etape')];
  const navBtns = [...document.querySelectorAll('.etapes-nav [data-aller]')];
  const $ = (id) => document.getElementById(id);
  let courante = 1;
  let maxAtteinte = 1;
  let commence = false;
  let envoye = false;

  const stockage = {
    lire() { try { return JSON.parse(sessionStorage.getItem(cle) || 'null'); } catch (e) { return null; } },
    ecrire(v) { try { sessionStorage.setItem(cle, JSON.stringify(v)); } catch (e) { /* navigation privée */ } },
    vider() { try { sessionStorage.removeItem(cle); } catch (e) { /* rien */ } },
  };

  // Date minimale : aujourd’hui (date locale)
  const auj = new Date();
  const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  if ($('date')) $('date').min = iso(auj);

  // ——— Lecture de la sélection ———
  const valeur = (nom) => { const el = form.elements[nom]; return el ? (el.value || '') : ''; };
  const selection = () => ({
    univers,
    formuleId: valeur('formule'),
    heures: valeur('heures_hote'),
    km: valeur('distance_km'),
    optionIds: [...form.querySelectorAll('input[name=options]:checked')].map((c) => c.dataset.id),
  });

  // ——— Sauvegarde du brouillon (les données ne se perdent pas en revenant en arrière) ———
  const sauver = () => {
    const champs = {};
    for (const el of form.elements) {
      if (!el.name || el.type === 'hidden' || el.name === 'bot-field') continue;
      if (el.type === 'radio') { if (el.checked) champs[el.name] = el.value; }
      else if (el.type === 'checkbox') { (champs[el.name] ||= []); if (el.checked) champs[el.name].push(el.value); }
      else champs[el.name] = el.value;
    }
    stockage.ecrire({ champs, maxAtteinte, courante });
  };
  const restaurer = () => {
    const s = stockage.lire();
    const params = new URLSearchParams(location.search);
    if (s) {
      for (const [nom, v] of Object.entries(s.champs)) {
        const els = form.querySelectorAll(`[name="${CSS.escape(nom)}"]`);
        els.forEach((el) => {
          if (el.type === 'radio') el.checked = el.value === v;
          else if (el.type === 'checkbox') el.checked = Array.isArray(v) && v.includes(el.value);
          else el.value = v;
        });
      }
      maxAtteinte = s.maxAtteinte || 1;
      courante = s.courante || 1;
    }
    const f = params.get('formule');
    if (f) { const r = form.querySelector(`input[name=formule][value="${CSS.escape(f)}"]`); if (r) r.checked = true; }
    const d = params.get('decor');
    if (d) { const r = form.querySelector(`input[name=decor][value="${CSS.escape(d)}"]`); if (r) r.checked = true; }
  };

  // ——— Étapes ———
  const valider = (n) => {
    const champs = [...etapes[n - 1].querySelectorAll('input, select, textarea')].filter((el) => el.name !== 'bot-field');
    const invalide = champs.find((el) => !el.checkValidity());
    if (invalide) { invalide.reportValidity(); invalide.focus({ preventScroll: false }); return false; }
    return true;
  };
  const afficher = (n, focus = true) => {
    courante = n;
    maxAtteinte = Math.max(maxAtteinte, n);
    etapes.forEach((e, i) => { e.hidden = i !== n - 1; });
    navBtns.forEach((b) => {
      const k = Number(b.dataset.aller);
      b.disabled = k > maxAtteinte;
      b.toggleAttribute('aria-current', k === n);
      if (k === n) b.setAttribute('aria-current', 'step');
      b.parentElement.classList.toggle('fait', k < n);
    });
    if (focus) {
      document.querySelector('.etapes-nav').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      etapes[n - 1].querySelector('legend').setAttribute('tabindex', '-1');
      etapes[n - 1].querySelector('legend').focus({ preventScroll: true });
    }
    sauver();
  };
  form.addEventListener('click', (e) => {
    if (e.target.closest('[data-suivant]')) { if (valider(courante)) afficher(courante + 1); }
    if (e.target.closest('[data-precedent]')) afficher(courante - 1);
  });
  navBtns.forEach((b) => b.addEventListener('click', () => {
    const k = Number(b.dataset.aller);
    if (k <= maxAtteinte && (k < courante || valider(courante))) afficher(k);
  }));

  // ——— Estimation en direct ———
  const ligneHtml = (l) => {
    const li = document.createElement('li');
    if (l.type === 'inclus') li.className = 'inclus';
    const gauche = document.createElement('span');
    gauche.textContent = l.libelle;
    if (l.detail) { const s = document.createElement('small'); s.textContent = l.detail; gauche.append(s); }
    const droite = document.createElement('span');
    droite.className = 'montant';
    droite.textContent = l.type === 'inclus' ? 'Inclus' : l.montant == null ? (l.detail || 'Sur devis') : (l.aPartirDe ? 'dès ' : '') + formaterChf(l.montant);
    if (l.montant == null && l.detail) gauche.querySelector('small').remove();
    li.append(gauche, droite);
    return li;
  };
  let dernierCalcul = null;
  const majRecap = () => {
    const sel = selection();
    const r = calculerDevis(sel, catalogue);
    dernierCalcul = r;
    const ul = $('recap-lignes');
    if (!r.formule) {
      const li = document.createElement('li'); li.className = 'recap__vide'; li.textContent = 'Choisissez une formule pour voir votre estimation.';
      ul.replaceChildren(li);
      $('recap-total').textContent = '—';
      $('recap-mobile-total').textContent = '—';
    } else {
      ul.replaceChildren(...r.lignes.map(ligneHtml));
      const total = (r.aPartirDe ? 'dès ' : '') + formaterChf(r.total);
      $('recap-total').textContent = total;
      $('recap-mobile-total').textContent = total;
    }
    $('recap-total-label').textContent = 'Total estimé';
    const ac = $('recap-aconfirmer');
    ac.hidden = !r.formule || !r.aConfirmer.length;
    ac.textContent = r.aConfirmer.length ? 'À confirmer dans le devis : ' + r.aConfirmer.join(', ') + '.' : '';

    // Options déjà comprises dans la formule choisie
    form.querySelectorAll('[data-inclus]').forEach((l) => l.classList.toggle('choix--inclus', !!sel.formuleId && l.dataset.inclus.split(' ').includes(sel.formuleId)));
    const bloc = $('bloc-heures');
    if (bloc) bloc.classList.toggle('visible', sel.formuleId === 'prestige');
  };

  // ——— Disponibilité de la date ———
  const infoDate = document.createElement('p');
  infoDate.className = 'aide';
  infoDate.setAttribute('aria-live', 'polite');
  $('date')?.parentElement.append(infoDate);
  const verifierDate = async () => {
    const d = valeur('date');
    infoDate.textContent = '';
    if (!d) return;
    try {
      const rep = await fetch('/api/disponibilite?date=' + encodeURIComponent(d));
      if (!rep.ok) return;
      const { statut } = await rep.json();
      infoDate.textContent = statut === 'libre' ? 'Bonne nouvelle : cette date est libre pour le moment.'
        : statut === 'reserve' ? 'Cette date est déjà réservée. Envoyez quand même votre demande : nous vous proposerons une solution.'
        : statut === 'bloque' ? 'Nous ne sommes pas disponibles à cette date. Contactez-nous pour en parler.'
        : 'Cette date fait déjà l’objet d’une demande : réservez vite.';
    } catch (e) { /* disponibilité non consultable (aperçu hors ligne) */ }
  };
  $('date')?.addEventListener('change', verifierDate);
  $('date')?.addEventListener('input', verifierDate);

  form.addEventListener('input', () => { commence = true; majRecap(); sauver(); });
  form.addEventListener('change', () => { majRecap(); sauver(); });

  // ——— Envoi ———
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    for (let n = 1; n <= etapes.length; n++) {
      if (!valider(n)) { if (n !== courante) { afficher(n); valider(n); } return; }
    }
    const erreur = $('erreur-envoi');
    erreur.hidden = true;
    const bouton = form.querySelector('[type=submit]');
    bouton.disabled = true;
    const donnees = Object.fromEntries([...new FormData(form)].filter(([k]) => k !== 'options'));
    const corps = {
      univers,
      botField: donnees['bot-field'] || '',
      evenement: {
        type: donnees.type_evenement, date: donnees.date, debut: donnees.heure_debut, fin: donnees.heure_fin,
        lieu: donnees.lieu, km: donnees.distance_km, invites: donnees.invites,
      },
      selection: { ...selection(), decor: donnees.decor },
      client: {
        prenom: donnees.prenom, nom: donnees.nom, email: donnees.email, telephone: donnees.telephone,
        societe: donnees.societe || '', fonction: donnees.fonction || '',
      },
      projet: { branding: donnees.branding || '', collecte: donnees.collecte_donnees || '', objectifs: donnees.objectifs || '' },
      message: donnees.message || '',
      consentement: donnees.consentement === 'oui',
      newsletter: donnees.newsletter === 'oui',
      estimationAffichee: dernierCalcul ? dernierCalcul.total : null,
    };
    try {
      const rep = await fetch('/api/demande', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
      const res = await rep.json().catch(() => ({}));
      if (!rep.ok || !res.ok) throw new Error(res.erreur || 'service indisponible');
      envoye = true;
      stockage.vider();
      window.linstantSuivi && window.linstantSuivi('devis-envoye-' + univers);
      const ok = document.createElement('div');
      ok.className = 'envoi-ok panneau';
      ok.innerHTML = '<svg class="ic" aria-hidden="true"><use href="#i-check"/></svg><h2></h2><p class="l1"></p><p class="l2"></p>';
      ok.querySelector('h2').textContent = 'Merci ' + corps.client.prenom + ', votre demande est enregistrée.';
      ok.querySelector('.l1').textContent = res.devisEnvoye
        ? `Votre devis n° ${res.numero} vient de vous être envoyé par e-mail à ${corps.client.email}.`
        : `Votre demande n° ${res.numero} est bien arrivée. Nous vous envoyons votre devis sous 24 h.`;
      ok.querySelector('.l2').textContent = 'Il s’agit d’une estimation : votre date est réservée quand vous acceptez le devis.';
      form.querySelector('.simulateur__etapes').replaceChildren(ok);
      ok.scrollIntoView({ block: 'start' });
    } catch (err) {
      erreur.textContent = `Votre demande n’a pas pu être envoyée (${err.message}). Vos réponses sont conservées : réessayez dans un instant, ou écrivez-nous à ${form.dataset.email}.`;
      erreur.hidden = false;
      bouton.disabled = false;
    }
  });

  window.addEventListener('pagehide', () => {
    if (commence && !envoye) window.linstantSuivi && window.linstantSuivi(`devis-abandon-${univers}-etape-${courante}`);
  });

  restaurer();
  majRecap();
  afficher(Math.min(courante, maxAtteinte), false);
  verifierDate();
}
