'use strict';
(() => {
  const { lis, $, cree, envoie, attente } = Outils, D = lis(), FONDS = ['#9ED8C6', '#FFB52E', '#A9D3F5', '#C7B2F2', '#FF9468', '#CFE06A'];
  let L = D.lignes, rythme = D.rythme, page = 0, sale = location.search.includes('plus=');
  const pas = (x, k, max, mots) => {
    const n = cree('strong', {}, x[k]), mot = cree('i', { style: 'font-style:normal' }, mots[x[k] > 1 ? 1 : 0]);
    const va = (d) => { x[k] = Math.min(max, Math.max(1, x[k] + d)); n.textContent = x[k]; mot.textContent = mots[x[k] > 1 ? 1 : 0]; sale = true; };
    return cree('div', {}, cree('button', { 'aria-label': 'Moins de ' + mots[1], clic: () => va(-1) }, '−'), cree('span', { 'aria-live': 'polite' }, n, mot), cree('button', { 'aria-label': 'Plus de ' + mots[1], clic: () => va(1) }, '+'));
  };
  const choix = (x, k, options, nom) => { const s = cree('select', { 'aria-label': nom }, options.map(([v, t]) => cree('option', { value: v, selected: x[k] === v }, t))); s.onchange = () => { x[k] = s.value; sale = true; }; return s; };
  const dessine = () => {
    const large = innerWidth > 999, dispo = innerHeight - document.querySelector('.corps').getBoundingClientRect().top - scrollY - document.querySelector('.pied').offsetHeight - 24, parLigne = Math.max(1, Math.floor((innerWidth - 96) / 316));
    const taille = large ? parLigne * Math.max(1, Math.floor(dispo / 410)) : Math.max(2, Math.floor((dispo + 12) / 160)), n = Math.max(1, Math.ceil(L.length / taille));
    page = Math.max(0, Math.min(page, n - 1));
    $('prog').replaceChildren(...L.slice(page * taille, (page + 1) * taille).map((x) => {
      const fig = cree('div', {}, x.p && cree('img', { src: '/static/video/' + x.p + '-v.jpg', alt: '' }));
      const c = cree('section', { class: 'cadre' }, cree('div', { class: 'toile', style: 'background:' + FONDS[L.indexOf(x) % 6] }, fig),
        cree('div', { class: 'haut' }, cree('h2', {}, x.n), cree('button', { class: 'txt', 'aria-label': 'Retirer ' + x.n, clic: () => { L = L.filter((y) => y !== x); sale = true; dessine(); } }, 'Retirer')),
        cree('div', { class: 'pas' }, pas(x, 's', 10, ['série', 'séries']), pas(x, 'f', 60, ['fois', 'fois'])),
        cree('div', { class: 'selects' }, x.u && choix(x, 'cote', [['', 'Les 2 côtés'], ['droite', 'Côté droit'], ['gauche', 'Côté gauche']], 'Côté'), choix(x, 'version', x.v.map((v) => [v, D.versions[v]]), 'Version')));
      if (!x.p) Bonhomme.pose(fig, x.m, { ambiance: D.ambiance });
      return c;
    }));
    document.querySelectorAll('#rythme button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.r === rythme)));
    $('pages').hidden = n < 2; $('page').textContent = (page + 1) + ' sur ' + n; $('avant').disabled = !page; $('apres').disabled = page >= n - 1; $('donner').disabled = !L.length;
  };
  document.querySelectorAll('#rythme button').forEach((b) => { b.onclick = () => { rythme = b.dataset.r; sale = true; dessine(); }; });
  $('avant').onclick = () => { page--; dessine(); }; $('apres').onclick = () => { page++; dessine(); };
  const corps = () => ({ rythme, lignes: L.map((x) => ({ id: x.id, s: x.s, f: x.f, cote: x.cote, version: x.version })) });
  const garde = async (suite) => {
    $('donner').disabled = true;
    try { const r = await envoie(location.pathname, corps()); sale = false; location.href = suite || r.suite; } catch (e) { $('donner').disabled = false; $('donner').textContent = 'Réessayer'; }
  };
  $('donner').onclick = () => garde();
  $('plus').onclick = (e) => { if (sale && L.length) { e.preventDefault(); garde(D.retour); } };
  addEventListener('beforeunload', (e) => { if (sale) e.preventDefault(); });
  addEventListener('resize', attente(dessine, 120)); dessine();
})();
