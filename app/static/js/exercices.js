'use strict';
(() => {
  const { lis, $, cree, simple, attente } = Outils, D = lis(), FONDS = ['#9ED8C6', '#FFB52E', '#A9D3F5', '#C7B2F2', '#FF9468', '#CFE06A'];
  const tous = D.exos.map((x) => ({ ...x, c: simple(x.n + ' ' + x.z) }));
  const HAUT = { Cou: 6, 'Épaule': 18, 'Coude et main': 30, Dos: 42, Hanche: 54, Genou: 68, 'Cheville et pied': 82 };
  let zone = '', page = 0; const pris = new Set();
  const debout = { vue: 'cote', a: { s: [195, 65], h: [195, 150], fa: [200, 278], fb: [188, 278], m: [204, 139] }, b: {} };
  const photos = tous.length > 0 && tous.every((x) => x.p); if (photos) { document.querySelector('.exos').classList.add('photos'); $('zones2').classList.add('oui'); }
  if (!photos) Bonhomme.pose($('fig'), debout, { ambiance: D.ambiance, ombre: false, t: 0 });
  const bouton = (z) => cree('button', { class: 'puce', 'aria-pressed': String(z === zone), clic: () => { zone = zone === z ? '' : z; page = 0; dessine(); } }, z + ' ', cree('span', {}, tous.filter((x) => x.z === z).length));
  const dessine = () => {
    const q = simple($('q').value.trim()), vus = tous.filter((x) => (!zone || x.z === zone) && q.split(/\s+/).every((m) => x.c.includes(m))), large = innerWidth > 999;
    const zones = D.zones.filter((z) => tous.some((x) => x.z === z));
    [...$('silhouette').querySelectorAll('button')].forEach((b) => b.remove());
    if (large && !photos) zones.forEach((z, i) => { const b = bouton(z); b.style.top = z in HAUT ? HAUT[z] + '%' : ''; if (!(z in HAUT)) { b.style.left = '-14px'; b.style.top = z === 'Respiration' ? '30%' : '68%'; } $('silhouette').append(b); });
    else $('zones2').replaceChildren(...zones.map(bouton));
    const cadres = $('cadres'), zoneH = innerHeight - document.querySelector('.corps').getBoundingClientRect().top - scrollY - document.querySelector('.pied').offsetHeight - 26;
    const total = large ? innerWidth - (photos ? 112 : 490) : innerWidth - 34, larg = (k) => total / k - 14, haut = (k) => (larg(k) - 40) * 0.865 + (photos ? 116 : large ? 88 : 94), rangs = (k) => Math.floor((zoneH + 14) / (haut(k) + 14));
    let l = large ? Math.max(2, Math.floor(total / (photos ? 270 : 185))) : 2;
    if (large && rangs(l) < 2 && !photos) { let k = l; while (rangs(k) < 2 && larg(k + 1) >= 138) k++; if (rangs(k) >= 2) l = k; }
    if (large && photos) while (rangs(l) < 1 && l < 9) l++;
    const taille = Math.max(1, rangs(l)) * l, n = Math.max(1, Math.ceil(vus.length / taille));
    page = Math.min(page, n - 1);
    cadres.style.gridTemplateColumns = `repeat(${l},minmax(0,1fr))`;
    cadres.replaceChildren(...vus.slice(page * taille, (page + 1) * taille).map((x) => {
      const fig = cree('span', { style: 'display:block' }, x.p && cree('img', { src: '/static/video/' + x.p + '-v.jpg', alt: '' })), deja = D.deja.includes(x.id), dose = `${x.s} × ${x.f}` + (x.t ? `, ${x.t} s` : '');
      const dedans = [cree('span', { class: 'toile', style: 'background:' + FONDS[D.zones.indexOf(x.z) % 6] }, fig), cree('b', {}, x.n), cree('small', {}, deja ? 'Déjà dans le programme' : dose)];
      const c = D.pour ? cree('button', { class: 'cadre', 'aria-pressed': String(pris.has(x.id)), disabled: deja, clic: () => { pris.has(x.id) ? pris.delete(x.id) : pris.size + D.deja.length < 12 && pris.add(x.id); c.setAttribute('aria-pressed', String(pris.has(x.id))); compte(); } }, dedans)
        : x.p ? cree('div', { class: 'cadre' }, dedans) : cree('a', { class: 'cadre', href: '/atelier/' + x.id, style: 'text-decoration:none' }, dedans);
      if (x.p) return c;
      const p = Bonhomme.pose(fig, x.m, { ambiance: D.ambiance });
      c.addEventListener('pointerenter', () => p.change(0, { anime: true })); c.addEventListener('pointerleave', () => p.change(0, { anime: false }));
      return c;
    }));
    $('vide').hidden = vus.length > 0; if (!tous.length) document.querySelector('.exos').hidden = true; $('pages').style.visibility = n > 1 ? '' : 'hidden';
    $('page').textContent = (page + 1) + ' sur ' + n; $('avant').disabled = !page; $('apres').disabled = page >= n - 1;
  };
  const compte = () => { const b = $('accrocher'); if (!b) return; const n = pris.size; b.disabled = !n && !D.deja.length; b.textContent = n ? `Ajouter ${n > 1 ? 'les ' + n : "l'exercice"}` : D.deja.length ? 'Revenir' : 'Choisissez'; };
  if ($('accrocher')) $('accrocher').onclick = () => { location.href = D.programme + (pris.size ? '?plus=' + [...pris].join(',') : ''); };
  $('q').addEventListener('input', () => { page = 0; dessine(); });
  $('avant').onclick = () => { page--; dessine(); }; $('apres').onclick = () => { page++; dessine(); };
  addEventListener('resize', attente(dessine, 120)); dessine(); compte();
})();
