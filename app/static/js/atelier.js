'use strict';
(() => {
  const { lis, $, cree, envoie } = Outils, D = lis(), m = JSON.parse(JSON.stringify(Bonhomme.complete(D.mouvement))), f = $('f'), plan = $('plan');
  const GROS = ['main', 'poignet', 'pied', 'piedface'], gros = GROS.includes(m.vue);
  const POINTS = { cote: ['s', 'h', 'ka', 'kb', 'fa', 'fb', 'ca', 'cb', 'm', 'mb'], face: ['b', 'kg', 'kd', 'fg', 'fd', 'cg', 'cd', 'hg', 'hd'] }[m.vue] || [];
  const CURS = { cote: [['te', 'Tête', -40, 40], ['av', 'Menton', -10, 14], ['co', 'Dos rond', -30, 30], ['v', 'Ventre', 0, 20]], face: [['ti', 'Pencher', -30, 30], ['te', 'Tête', -35, 35], ['ro', 'Regard', -1, 1], ['tr', 'Buste', -1, 1], ['ep', 'Épaules', -5, 16], ['v', 'Ventre', 0, 12]],
    main: [['e', 'Écart', 0, 18], ['inc', 'Incliner', -35, 35], ['la', 'Paume', -1, 1]], poignet: [['an', 'Poignet', -80, 80], ['cu', 'Doigts', -0.5, 1]], pied: [['an', 'Cheville', -40, 50], ['or', 'Orteils', -50, 50], ['x', 'Avancer', -60, 60]], piedface: [['inc', 'Tourner', -35, 35], ['dx', 'Décaler', -12, 12]] }[m.vue];
  ['nom_fr', 'nom_de', 'consigne_fr', 'consigne_de', 'zone', 'series', 'fois', 'tenu'].forEach((k) => { f.elements[k].value = D[k]; });
  ['un_cote', 'elastique', 'charge'].forEach((k) => { f.elements[k].checked = D[k]; });
  /* une main du fond qui suit l'autre devient un point à part entière */
  if (m.vue === 'cote') ['a', 'b'].forEach((t) => { if (!Array.isArray(m[t].mb)) m[t].mb = [m[t].m[0] + 9, m[t].m[1] + 3]; });
  let temps = 'a', bouge = 0, pris = null, sale = false;
  const cadre = m.cadre; if (cadre) delete m.cadre; if (gros) plan.setAttribute('viewBox', '0 0 400 320');
  const rend = (t) => {
    const v = m[temps];
    plan.innerHTML = '<rect x="0" y="288" width="400" height="40" fill="#5FB39C"/>' + Bonhomme.dessin(m, t === undefined ? (temps === 'a' ? 0 : 1) : t, 'f', {}) + (t === undefined ? POINTS.filter((k) => Array.isArray(v[k])).map((k) => `<circle class="poi${pris === k ? ' on' : ''}" data-k="${k}" cx="${v[k][0]}" cy="${v[k][1]}" r="9"/>`).join('') : '');
  };
  const curseurs = () => $('curs').replaceChildren(...CURS.map(([k, n, a, b]) => { const i = cree('input', { type: 'range', min: a, max: b, step: b - a > 5 ? 1 : 0.05 }); i.value = m[temps][k] || (k === 'la' ? 1 : 0); i.oninput = () => { m[temps][k] = +i.value; const o = temps === 'a' ? 'b' : 'a'; if (m[o][k] === undefined) m[o][k] = k === 'la' ? 1 : 0; sale = true; arrete(); rend(); }; return cree('label', {}, n, i); }));
  const arrete = () => { cancelAnimationFrame(bouge); bouge = 0; $('voir').setAttribute('aria-pressed', 'false'); };
  const choisit = (t) => { temps = t; arrete(); $('pa').setAttribute('aria-pressed', String(t === 'a')); $('pb').setAttribute('aria-pressed', String(t === 'b')); curseurs(); rend(); };
  const ici = (e) => { const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(plan.getScreenCTM().inverse()); return [Math.max(-20, Math.min(420, Math.round(p.x))), Math.max(-26, Math.min(286, Math.round(p.y)))]; };
  plan.addEventListener('pointerdown', (e) => {
    if (bouge) return; const p = ici(e), v = m[temps]; let d = 26;
    POINTS.forEach((k) => { if (Array.isArray(v[k])) { const x = Math.hypot(v[k][0] - p[0], v[k][1] - p[1]); if (x < d) { d = x; pris = k; } } });
    if (pris) { plan.setPointerCapture(e.pointerId); rend(); }
  });
  plan.addEventListener('pointermove', (e) => { if (!pris) return; m[temps][pris] = ici(e); sale = true; Bonhomme.oublie(m); rend(); });
  ['pointerup', 'pointercancel'].forEach((n) => plan.addEventListener(n, () => { pris = null; if (!bouge) rend(); }));
  $('pa').onclick = () => choisit('a'); $('pb').onclick = () => choisit('b');
  $('copie').onclick = () => { m.b = JSON.parse(JSON.stringify(m.a)); sale = true; Bonhomme.oublie(m); choisit('b'); };
  $('voir').onclick = () => { if (bouge) return choisit(temps); const d = performance.now(); $('voir').setAttribute('aria-pressed', 'true'); const p = (n) => { rend(Bonhomme.temps((n - d) / 1000, +f.elements.tenu.value)); bouge = requestAnimationFrame(p); }; bouge = requestAnimationFrame(p); };
  if ($('base')) $('base').onchange = () => { location.href = '/atelier?base=' + $('base').value; };
  const garde = async (valider) => {
    if (!f.reportValidity()) return;
    const d = { valider, mouvement: cadre ? { ...m, cadre } : m };
    new FormData(f).forEach((v, k) => { d[k] = v; }); ['un_cote', 'elastique', 'charge'].forEach((k) => { d[k] = f.elements[k].checked; });
    try { const r = await envoie(location.pathname, d); sale = false; location.href = r.suite; } catch (e) { $('err').textContent = e.message; }
  };
  $('valider').onclick = () => garde(true); if ($('garder')) $('garder').onclick = () => garde(false);
  f.addEventListener('input', () => { sale = true; });
  addEventListener('beforeunload', (e) => { if (sale) e.preventDefault(); });
  choisit('a');
})();
