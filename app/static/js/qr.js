'use strict';
(() => {
  const z = document.querySelector('[data-relie]');
  const voir = async () => {
    try {
      const r = await fetch(z.dataset.relie);
      if (r.ok && (await r.json()).relie) { document.getElementById('t').textContent = "C'est bon, la page est ouverte"; z.querySelector('.qr').style.opacity = '.25'; return; }
      if (r.status === 401) return;
    } catch (e) { /* pas de réseau : on réessaie */ }
    setTimeout(voir, 3000);
  };
  setTimeout(voir, 3000);
})();
