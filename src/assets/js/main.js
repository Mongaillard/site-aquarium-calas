// L’INSTANT — comportements communs à toutes les pages publiques
{
  // Mesure d’audience sans cookie (GoatCounter), seulement si configurée dans les réglages
  const suivre = (nom) => {
    try { window.goatcounter && window.goatcounter.count && window.goatcounter.count({ path: 'evenement-' + nom, title: nom, event: true }); } catch (e) { /* rien */ }
  };
  window.linstantSuivi = suivre;
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-suivi]');
    if (el) suivre(el.dataset.suivi);
  });

  // Menu mobile
  const burger = document.querySelector('.burger');
  const nav = document.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', () => {
      const ouvert = burger.getAttribute('aria-expanded') !== 'true';
      burger.setAttribute('aria-expanded', String(ouvert));
      burger.setAttribute('aria-label', ouvert ? 'Fermer le menu' : 'Ouvrir le menu');
      nav.classList.toggle('ouvert', ouvert);
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('ouvert')) burger.click(); });
  }

  // Filtres de la galerie des décors
  const filtres = document.querySelectorAll('[data-filtre]');
  filtres.forEach((btn) => btn.addEventListener('click', () => {
    const f = btn.dataset.filtre;
    filtres.forEach((x) => x.setAttribute('aria-pressed', String(x === btn)));
    document.querySelectorAll('.carte-decor').forEach((c) => { c.hidden = f !== 'tous' && c.dataset.ambiance !== f; });
  }));

  // Vue agrandie d’un décor
  const dlg = document.querySelector('dialog.visionneuse');
  const donnees = document.getElementById('donnees-decors');
  if (dlg && donnees) {
    const decors = JSON.parse(donnees.textContent);
    const cta = dlg.querySelector('.visionneuse__cta');
    const base = cta.getAttribute('href');
    document.querySelectorAll('[data-decor]').forEach((btn) => btn.addEventListener('click', () => {
      const d = decors.find((x) => x.id === btn.dataset.decor);
      if (!d) return;
      dlg.querySelector('.visionneuse__img').replaceChildren(btn.querySelector('.scene-decor').cloneNode(true));
      dlg.querySelector('h3').textContent = d.nom;
      dlg.querySelector('.visionneuse__mots').textContent = d.disponible ? d.mots.join(' · ') : 'Momentanément indisponible';
      cta.hidden = !d.disponible;
      cta.setAttribute('href', base + '?decor=' + encodeURIComponent(d.nom));
      if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    }));
    dlg.querySelector('.visionneuse__fermer').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
  }

  // Formulaires de contact : envoi sans recharger la page
  document.querySelectorAll('form[data-envoi-api]').forEach((form) => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const erreur = form.querySelector('.form-erreur');
      if (!form.reportValidity()) return;
      const bouton = form.querySelector('[type=submit]');
      bouton.disabled = true;
      try {
        const corps = Object.fromEntries(new FormData(form));
        const rep = await fetch(form.dataset.envoiApi, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
        const res = await rep.json().catch(() => ({}));
        if (!rep.ok || !res.ok) throw new Error(res.erreur || 'Envoi impossible');
        suivre('contact-envoye');
        const merci = document.createElement('div');
        merci.className = 'envoi-ok';
        merci.innerHTML = '<svg class="ic" aria-hidden="true"><use href="#i-check"/></svg><h2>Merci, votre message est bien parti.</h2><p>Nous vous répondons sous 24 h.</p>';
        form.replaceChildren(merci);
      } catch (err) {
        erreur.textContent = 'Le message n’a pas pu être envoyé (' + err.message + '). Écrivez-nous directement à ' + form.dataset.email + '.';
        erreur.hidden = false;
        bouton.disabled = false;
      }
    });
  });
}
