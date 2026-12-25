'use strict';
window.Outils = {
  lis: () => JSON.parse(document.getElementById('donnees').textContent),
  $: (id) => document.getElementById(id),
  cree: (nom, attributs, ...enfants) => {
    const e = document.createElement(nom);
    for (const [k, v] of Object.entries(attributs || {})) {
      if (k === 'clic') e.addEventListener('click', v);
      else if (k === 'style') e.style.cssText = v;
      else if (v !== false && v !== null && v !== undefined) e.setAttribute(k, v === true ? '' : v);
    }
    enfants.flat().forEach((c) => c !== null && c !== undefined && c !== false && e.append(c));
    return e;
  },
  simple: (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').replace(/ß/g, 'ss').toLowerCase(),
  envoie: async (url, corps) => {
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRF': document.body.dataset.csrf || '' }, body: JSON.stringify(corps) });
    if (r.status === 401) { location.reload(); throw new Error('connexion'); }
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.erreur || "Ça n'a pas marché. Réessayez.");
    return j;
  },
  attente: (f, ms) => { let t; return () => { clearTimeout(t); t = setTimeout(f, ms); }; }
};
if ('serviceWorker' in navigator && window.isSecureContext) navigator.serviceWorker.register('/sw.js').catch(() => {});
let invite;
window.addEventListener('beforeinstallprompt', (e) => {
  const b = document.getElementById('installer');
  if (!b) return;
  e.preventDefault(); invite = e; b.hidden = false; document.getElementById('installe').textContent = "Installez l'application pour l'ouvrir d'un geste.";
  b.onclick = () => { invite.prompt(); b.hidden = true; };
});
document.addEventListener('DOMContentLoaded', () => { const r = document.getElementById('reessayer'); if (r) r.onclick = () => location.reload(); });
