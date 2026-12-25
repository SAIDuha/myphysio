'use strict';
(() => {
  const z = Outils.$('apercu'), m = JSON.parse(z.dataset.bh); let p;
  document.querySelectorAll('[name=ambiance]').forEach((r) => r.addEventListener('change', () => { const o = { ambiance: r.value }; document.body.classList.toggle('h', r.value === 'h'); if (p) p.change(m, o); else p = Bonhomme.pose(z, m, { ...o, anime: true, piece: true }); }));
})();
