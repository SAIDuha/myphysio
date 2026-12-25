'use strict';
(() => {
  const { lis, $, cree, simple, attente } = Outils, tous = lis().map((p) => ({ ...p, c: simple(p.n) }));
  const F = [['tous', 'Tous', () => true], ['jour', "Aujourd'hui", (p) => p.j], ['mal', 'Ont eu mal', (p) => p.e === 'mal'], ['rien', "N'ont rien fait", (p) => p.e === 'rien']];
  let filtre = 'tous', lettre = '', page = 0;
  const dessine = () => {
    const q = simple($('q').value.trim()), choisi = F.find((f) => f[0] === filtre), base = tous.filter(choisi[2]);
    const vus = base.filter((p) => (!q || p.c.includes(q)) && (!lettre || p.c[0] === lettre));
    $('filtres').replaceChildren(...F.map((f) => cree('button', { class: 'puce', 'aria-pressed': String(f[0] === filtre), clic: () => { filtre = f[0]; lettre = ''; page = 0; dessine(); } }, f[1] + ' ', cree('span', {}, tous.filter(f[2]).length))));
    $('lettres').replaceChildren(...'abcdefghijklmnopqrstuvwxyz'.split('').map((l) => cree('button', { 'aria-pressed': String(l === lettre), 'aria-label': 'Lettre ' + l.toUpperCase(), disabled: !base.some((p) => p.c[0] === l), clic: () => { lettre = lettre === l ? '' : l; page = 0; dessine(); } }, l.toUpperCase())));
    const large = innerWidth > 999, corps = document.querySelector('.corps'), haut = innerHeight - corps.getBoundingClientRect().top - scrollY - document.querySelector('.pied').offsetHeight - 24;
    const taille = Math.max(3, Math.floor(haut / (large ? 62 : 58))) * (large ? 2 : 1), n = Math.max(1, Math.ceil(vus.length / taille));
    page = Math.min(page, n - 1);
    $('rangs').replaceChildren(...vus.slice(page * taille, (page + 1) * taille).map((p) => cree('a', { class: 'rang', href: '/patients/' + p.i }, cree('b', {}, p.n + ' ', cree('small', {}, p.l)), cree('span', { class: 'tag ' + p.e }, p.t))));
    $('vide').hidden = vus.length > 0; $('pages').style.visibility = n > 1 ? '' : 'hidden';
    $('page').textContent = (page + 1) + ' sur ' + n; $('avant').disabled = !page; $('apres').disabled = page >= n - 1;
    $('titre').textContent = tous.length + (tous.length > 1 ? ' patients' : ' patient');
  };
  $('q').addEventListener('input', () => { page = 0; lettre = ''; dessine(); });
  $('avant').onclick = () => { page--; dessine(); }; $('apres').onclick = () => { page++; dessine(); };
  addEventListener('resize', attente(dessine, 120)); dessine();
})();
