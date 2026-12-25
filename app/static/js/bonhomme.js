/* Le bonhomme : un squelette de quelques points, habillé et animé par le code.
   Un mouvement = { vue, a: position de départ, b: position d'arrivée, acc: accessoires, cadre: zoom, ... } */
(function (racine) {
  'use strict';
  const T = (haut, manche, short, shortB, chaus, chausB, chaise, peau, peauB, ombre) => ({ haut, manche, short, shortB, chaus, chausB, chaise, peau, peauB, ombre, cheveux: '#1D1226' });
  const TENUES = {
    f: T('#2B45D4', '#2239B5', '#231942', '#170F30', '#FFFFFF', '#E4D9D0', '#E8432D', '#A8623C', '#874A2B', '#231942'),
    h: T('#FFB52E', '#EBA01A', '#231942', '#170F30', '#FFFFFF', '#E4D9D0', '#FFF5E9', '#D99A6C', '#B87B50', '#FFFFFF')
  };
  const n1 = (v) => (Math.round(v * 10) / 10).toString();
  const P = (q) => n1(q[0]) + ' ' + n1(q[1]);
  const boud = (a, b, r1, r2) => {
    const d = Math.max(Math.hypot(b[0] - a[0], b[1] - a[1]), Math.abs(r1 - r2) + 0.1);
    const o = Math.atan2(b[1] - a[1], b[0] - a[0]), f = Math.acos((r1 - r2) / d);
    const q = (c, r, w) => n1(c[0] + r * Math.cos(w)) + ' ' + n1(c[1] + r * Math.sin(w));
    return 'M' + q(a, r1, o + f) + 'A' + r1 + ' ' + r1 + ' 0 ' + (f < Math.PI / 2 ? 1 : 0) + ' 1 ' + q(a, r1, o - f) +
      'L' + q(b, r2, o - f) + 'A' + r2 + ' ' + r2 + ' 0 ' + (f > Math.PI / 2 ? 1 : 0) + ' 1 ' + q(b, r2, o + f) + 'Z';
  };
  const rond = (c, r) => boud(c, [c[0] + 0.2, c[1]], r, r);
  const mel = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const melange = (m, t) => {
    const v = {};
    for (const k in m.a) {
      const x = m.a[k], y = m.b[k] === undefined ? x : m.b[k];
      v[k] = Array.isArray(x) ? x.map((e, i) => e + (y[i] - e) * t) : x + (y - x) * t;
    }
    return v;
  };
  const tourne = (p, deg) => { const w = deg * Math.PI / 180, c = Math.cos(w), s = Math.sin(w); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; };
  const plus = (a, b) => [a[0] + b[0], a[1] + b[1]];
  /* articulation (genou, coude) entre deux points, segments de longueur l */
  const plier = (a, b, l, sens) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], v = Math.hypot(dx, dy) || 1;
    const d = Math.min(v * 1.06, 2 * l - 0.03), ux = dx / v, uy = dy / v, k = Math.sqrt(Math.max(0, l * l - (d * d) / 4)) * sens;
    return [a[0] + ux * v / 2 + uy * k, a[1] + uy * v / 2 - ux * k];
  };
  const borne = (a, b, max) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); return d <= max ? b : mel(a, b, max / d); };
  const piece = (d, f, extra) => '<path d="' + d + '" fill="' + f + '"' + (extra || '') + '/>';
  const trait = (d, c, w) => '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>';

  const accessoires = (m, v, c, devant) => (m.acc || []).map((x) => {
    const k = x[0], av = ['elastique', 'baton', 'haltere', 'lien', 'balle', 'caisse'].includes(k);
    if (av !== devant) return '';
    if (k === 'chaise') return trait(x[1] === 2 ? 'M112 150V288M112 243H200M194 243V288' : 'M90 170V288M90 243H165M160 243V288', c.chaise, 8);
    if (k === 'chaisef') return trait('M160 238V288M240 238V288M154 238H246', c.chaise, 8);
    if (k === 'mur') return '<rect x="' + x[1] + '" y="-20" width="12" height="310" rx="4" fill="' + c.chaise + '"/>';
    if (k === 'marche') return '<rect x="' + x[1] + '" y="' + x[2] + '" width="' + x[3] + '" height="' + (291 - x[2]) + '" rx="4" fill="' + c.chaise + '"/>';
    if (k === 'coussin') return '<rect x="' + x[1] + '" y="' + x[2] + '" width="' + x[3] + '" height="' + x[4] + '" rx="' + Math.min(x[4] / 2, 12) + '" fill="#9ED8C6"/>';
    if (k === 'table') return '<rect x="' + x[1] + '" y="' + x[2] + '" width="' + x[3] + '" height="12" rx="5" fill="' + c.chaise + '"/>';
    if (k === 'elastique') return trait('M' + x[2] + ' ' + x[3] + 'L' + P(v[x[1]]), '#0F5B4A', 5);
    if (k === 'lien') return trait('M' + P(v[x[1]]) + 'L' + P(v[x[2]]), '#0F5B4A', 5);
    if (k === 'baton') return v.hg ? trait('M' + P(mel(v.hg, v.hd, -0.15)) + 'L' + P(mel(v.hg, v.hd, 1.15)), '#0F5B4A', 7) : piece(rond(v.m, 6), '#0F5B4A');
    if (k === 'haltere') return [v.m, v.hg, v.hd].filter(Boolean).map((q) => piece(boud([q[0] - 11, q[1]], [q[0] + 11, q[1]], 8, 8), '#0F5B4A')).join('');
    if (k === 'balle') return piece(rond([x[1], x[2]], x[3]), '#E8432D');
    if (k === 'caisse') return '<rect x="' + n1(v.m[0] - 10) + '" y="' + n1(v.m[1] - 14) + '" width="44" height="34" rx="4" fill="#E39A5C"/>';
    return '';
  }).join('');

  /* ---------- vue de côté ---------- */
  const cote = (m, v, c, h) => {
    const n = Math.hypot(v.s[0] - v.h[0], v.s[1] - v.h[1]) || 1, u0 = [(v.s[0] - v.h[0]) / n, (v.s[1] - v.h[1]) / n];
    const dir = m.visage === -1 ? -1 : 1, w0 = [-u0[1] * dir, u0[0] * dir];
    const te = (v.te || 0) * dir, u = tourne(u0, te), w = tourne(w0, te);
    const base = plus(v.s, [u0[0] * 14, u0[1] * 14]), av = 4 + (v.av || 0);
    const tt = plus(base, [u[0] * 27 + w0[0] * av, u[1] * 27 + w0[1] * av]);
    const pt = (a, b) => P([tt[0] + u[0] * a + w[0] * b, tt[1] + u[1] * a + w[1] * b]), pq = (a, b) => [tt[0] + u[0] * a + w[0] * b, tt[1] + u[1] * a + w[1] * b];
    const sw = dir > 0 ? 0 : 1, sb = 1 - sw;
    const jambe = (f0, genou, sens, pas) => {
      const f = borne(v.h, f0, genou ? 999 : 130), g = genou || plier(v.h, f, 65, sens), l = Math.hypot(f[0] - g[0], f[1] - g[1]) || 1;
      const air = Math.max(0, Math.min(1, (270 - f[1]) / 30)), sx = (f[0] - g[0]) / l, sy = (f[1] - g[1]) / l;
      const q = pas !== undefined ? [Math.cos(pas * Math.PI / 180), Math.sin(pas * Math.PI / 180)] : [sy * air + (1 - air), -sx * air];
      const bas = pas !== undefined ? 0 : 1 - air;
      return { peau: boud(v.h, g, 15, 11.5) + boud(g, f, 11.5, 7), short: boud(v.h, mel(v.h, g, 0.62), 18, 15.5),
        chaus: boud([f[0] - q[0] * 3, f[1] + 3 * bas - q[1] * 3], [f[0] + q[0] * 19, f[1] + 5 * bas + q[1] * 19], 9.5, 7) };
    };
    const A = jambe(v.fa, v.ka, m.ga || 1, v.pa), B = jambe(v.fb, v.kb, m.gb || m.ga || 1, v.pb);
    const ep = [v.s[0] - u0[0] * 4, v.s[1] - u0[1] * 4], sens = m.ba || -1;
    const bras = (main, coude) => { const mm = borne(ep, main, coude ? 999 : 76), co = coude || plier(ep, mm, 38, sens); return [boud(ep, co, 9, 7.5) + boud(co, mm, 7.5, 5.5) + rond(mm, 7.5), co]; };
    const mb = v.mb || [v.m[0] + 9, v.m[1] + 3], b1 = bras(v.m, v.ca), b2 = bras(mb, v.cb || (v.mb ? undefined : v.ca));
    const mil = plus(mel(v.s, v.h, 0.5), [w0[0] * (v.co || 0), w0[1] * (v.co || 0)]), rs = h ? 22.5 : 20;
    const torse = v.co ? boud(v.s, mil, rs, 19) + boud(mil, v.h, 19, 17.5) : boud(v.s, v.h, rs, 17.5);
    const ventre = v.v ? piece(rond(plus(mel(v.s, v.h, 0.58), [w0[0] * v.v, w0[1] * v.v]), 17), c.haut) : '';
    let tete;
    if (m.visage === 0) {
      tete = piece(rond(tt, 19), c.peau) + piece('M' + pt(3, 19) + 'A19.5 19.5 0 0 0 ' + pt(3, -19) + 'Q' + pt(9, 0) + ' ' + pt(3, 19) + 'Z', c.cheveux) + (h ? '' : piece(rond(pq(21, 0), 8), c.cheveux)) + piece(rond(pq(-5, 0), 2.2), c.peauB);
    } else {
      tete = piece(rond(tt, 19), c.peau) + piece(boud(pq(0, 12), pq(-3, 20), 5, 3), c.peau) + (h
        ? piece('M' + pt(11, 17) + 'A20.5 20.5 0 0 ' + sw + ' ' + pt(-3, -20) + 'L' + pt(-3, -9) + 'Q' + pt(7, -9) + ' ' + pt(9, 1) + 'Z', c.cheveux) +
          piece('M' + pt(-4, 19.6) + 'A20 20 0 0 ' + sb + ' ' + pt(-15, -13) + 'Q' + pt(-3, -8) + ' ' + pt(1, -5) + 'Q' + pt(-7, 2) + ' ' + pt(-7, 10) + 'Z', c.cheveux)
        : piece('M' + pt(13, 15) + 'A20.5 20.5 0 0 ' + sw + ' ' + pt(-10, -18) + 'Q' + pt(-6, -4) + ' ' + pt(4, -2) + 'Q' + pt(8, 10) + ' ' + pt(13, 15) + 'Z', c.cheveux) + piece(rond(pq(13, -18), 9), c.cheveux));
    }
    return piece(b2[0], c.peauB) + piece(B.peau, c.peauB) + piece(B.short, c.shortB) + piece(B.chaus, c.chausB) +
      piece(boud(v.s, tt, h ? 12 : 10, h ? 11 : 9), c.peau) + tete +
      piece(A.peau, c.peau) + piece(A.chaus, c.chaus) + piece(A.short, c.short) + ventre + piece(torse, c.haut) +
      piece(b1[0], c.peau) + piece(boud(ep, mel(ep, b1[1], 0.6), 11, 10), c.manche);
  };

  /* ---------- vue de face ---------- */
  const face = (m, v, c, h) => {
    const ti = v.ti || 0, tr = v.tr || 0, lar = (h ? 31 : 27) * (1 - 0.32 * Math.abs(tr)), e = v.ep || 0;
    const o = (x, y) => plus(v.b, tourne([x, y], ti)), eg = o(-lar, -78 - e), ed = o(lar, -78 - e), mil = o(0, -80);
    const te = ti + (v.te || 0), ro = Math.max(-1, Math.min(1, (v.ro || 0) + tr * 0.7));
    const tt = plus(plus(mil, tourne([0, -14], ti)), tourne([0, -26], te)), q = (x, y) => plus(tt, tourne([x, y], te));
    const jambe = (cx, f0, genou, sens) => {
      const hh = o(cx, 2), f = borne(hh, f0, genou ? 999 : 122), g = genou || mel(plier(hh, f, 61, -sens), mel(hh, f, 0.5), 0.45);
      return [boud(hh, g, 15, 11.5) + boud(g, f, 11.5, 7.5), boud(hh, mel(hh, g, 0.62), 17, 15), boud([f[0], f[1] - 1], [f[0] + sens * -4, f[1] + 4], 9, 9)];
    };
    const G = jambe(-13, v.fg, v.kg, 1), D = jambe(13, v.fd, v.kd, -1);
    const bras = (ep, main, coude, sens) => { const mm = borne(ep, main, coude ? 999 : 76), co = coude || plier(ep, mm, 38, sens); return [boud(ep, co, 9, 7.5) + boud(co, mm, 7.5, 5.5) + rond(mm, 7.5), boud(ep, mel(ep, co, 0.55), 11, 10)]; };
    const bg = bras(eg, v.hg, v.cg, 1), bd = bras(ed, v.hd, v.cd, -1);
    const bb = piece(bg[0], c.peau) + piece(bd[0], c.peau) + piece(bg[1], c.manche) + piece(bd[1], c.manche);
    const torse = boud(eg, ed, 12, 12) + boud(o(-lar + 8, -70 - e), o(-10, -6), 16, 13) + boud(o(lar - 8, -70 - e), o(10, -6), 16, 13) + boud(o(0, -62), o(0, -8), 20, 15);
    const ventre = v.v ? piece(boud(o(0, -34), o(0, -22), 20 + v.v, 18 + v.v), c.haut) : '';
    const x = ro * 9, chv = 'M' + P(q(-19.5, 2)) + 'A19.8 19.8 0 1 1 ' + P(q(19.5, 2)) + 'Q' + P(q(15 + x * 0.6, -9)) + ' ' + P(q(x, -10)) + 'Q' + P(q(-15 + x * 0.6, -9)) + ' ' + P(q(-19.5, 2)) + 'Z';
    const tete = piece(boud(mil, tt, h ? 11 : 9, h ? 11 : 9), c.peauB) + (h ? '' : piece(rond(q(-x * 0.7, -22), 9), c.cheveux)) + piece(rond(tt, 19) + rond(q(-19 + Math.max(0, x) * 1.2, 2), 4) + rond(q(19 + Math.min(0, x) * 1.2, 2), 4), c.peau) +
      (h ? piece('M' + P(q(-19.3, 1)) + 'A19.6 19.6 0 0 0 ' + P(q(19.3, 1)) + 'Q' + P(q(17, 9)) + ' ' + P(q(x + 8, 8.5)) + 'Q' + P(q(x, 6.5)) + ' ' + P(q(x - 8, 8.5)) + 'Q' + P(q(-17, 9)) + ' ' + P(q(-19.3, 1)) + 'Z', c.cheveux) + piece(boud(q(x - 3, 12), q(x + 3, 12), 1.5, 1.5), c.peau) : '') + piece(chv, c.cheveux) + piece(boud(q(x * 1.5, 0), q(x * 1.5 + ro * 2, 4), 2, 3), c.peauB);
    return piece(G[0] + D[0], c.peau) + piece(G[2], c.chaus) + piece(D[2], c.chaus) + (m.bd ? bb : '') + piece(G[1], c.short) + piece(D[1], c.short) + piece(boud(o(-8, 0), o(8, 0), 16, 16), c.short) + ventre + piece(torse, c.haut) + (m.bt ? bb : '') + tete + (m.bd || m.bt ? '' : bb);
  };

  /* ---------- la main vue de face ---------- */
  const main = (m, v, c) => {
    const la = v.la === undefined ? 1 : v.la, pg = [200, 226], o = (x, y) => plus(pg, tourne([x * la, y], v.inc || 0));
    const L = [58, 66, 62, 48], X = [-27, -9, 9, 27], e = v.e || 0, dos = la < 0;
    const doigts = v.d.map((k, i) => { const a = (i - 1.5) * e, b = o(X[i], -78), f = plus(b, tourne([Math.sin(a * Math.PI / 180) * L[i] * k * la, -Math.cos(a * Math.PI / 180) * L[i] * k], v.inc || 0)); return [b, f, k]; });
    const pb = o(-34, -26), pm = v.pt ? o(v.pt[0] * 0.5 - 24, v.pt[1] * 0.5 - 20) : o(-62, -58), pf = v.pt ? o(v.pt[0], v.pt[1]) : o(-78, -84);
    const bord = (d, f) => '<path d="' + d + '" fill="none" stroke="' + c.peauB + '" stroke-width="3"/>' + piece(d, f);
    const pouce = bord(boud(pb, pm, 14, 11) + boud(pm, pf, 11, 9), dos ? c.peauB : c.peau);
    const doigt = (d) => bord(boud(d[0], d[1], 10.5, 9), d[2] < 0.7 ? c.peauB : c.peau) + (dos && d[2] > 0.6 ? piece(rond(mel(d[0], d[1], 0.96), 4.5), '#FFFFFF', ' opacity=".55"') : '');
    return piece(boud([200, 340], pg, 30, 23), c.peau) + piece(boud([200, 350], [200, 306], 35, 35), c.haut) + (dos ? pouce : '') + doigts.filter((d) => d[2] >= 0.7).map(doigt).join('') +
      piece(boud(o(-24, -14), o(-24, -72), 17, 13) + boud(o(24, -14), o(24, -72), 17, 13) + boud(o(0, -14), o(0, -74), 26, 22), c.peau) +
      doigts.filter((d) => d[2] < 0.7).map(doigt).join('') + (dos ? '' : pouce);
  };
  /* ---------- le poignet vu de côté ---------- */
  const poignet = (m, v, c) => {
    const p = [196, 170 + (v.y || 0)], an = v.an || 0, cu = (v.cu || 0) * 80, o = (x, y) => plus(p, tourne([x, y], an));
    const chaine = (dy, l, r) => { let q = o(58, dy), a = an, d = ''; [0.42, 0.32, 0.26].forEach((k, i) => { a += cu * (i ? 1.05 : 0.95); const z = plus(q, tourne([l * k, 0], a)); d += boud(q, z, r - i, r - 1 - i); q = z; }); return d; };
    const po = o(26 + (v.po || 0), 26), pe = o(62 - Math.max(0, cu) * 0.12, 30);
    return piece(boud([30, 166], p, 27, 19), c.peau) + piece(boud([-10, 166], [70, 166], 32, 31), c.haut) + piece(chaine(-3, 66, 10), c.peauB) +
      piece(boud(p, o(48, 0), 20, 19), c.peau) + piece(chaine(2, 72, 11), c.peau) + piece(boud(o(14, 12), po, 11, 10) + boud(po, pe, 10, 8), c.peau) + piece(rond(o(14, 12), 11), c.peau);
  };
  /* ---------- le pied vu de côté, puis de face ---------- */
  const pied = (m, v, c) => {
    const an = v.an || 0, sol = m.appui ? 268 : 0, bal = tourne([74, 38], an), ch = m.appui ? [250 - bal[0], sol - bal[1]] : [168 + (v.x || 0), 196], o = (x, y) => plus(ch, tourne([x, y], an));
    const b = o(74, 38), go = plus(b, tourne([26, 1], an + (v.or || 0) - (m.appui ? an : 0)));
    const gn = [ch[0] + (v.lx || 0), ch[1] - 230];
    return piece(boud(gn, ch, 34, 19), c.peau) + piece(rond(o(-14, 28), 18) + boud(ch, o(-10, 18), 19, 20) + boud(ch, b, 20, 13) + boud(o(-14, 32), b, 14, 12), c.peau) + piece(boud(b, go, 12, 9), c.peau) + piece(rond(go, 3.5), '#FFFFFF', ' opacity=".5"');
  };
  const piedface = (m, v, c) => {
    const ch = [200, 186], o = (x, y) => plus(ch, tourne([x, y], v.inc || 0)), sx = v.dx || 0;
    return piece(boud([200, -40], ch, 36, 20), c.peau) + piece(boud(ch, o(sx, 40), 21, 27) + boud(o(-9 + sx, 62), o(9 + sx, 62), 24, 24), c.peau) +
      [-28, -14, -1, 12, 24].map((x, i) => piece(rond(o(x + sx, 82 - Math.abs(i - 1) * 2), i === (m.miroir ? 4 : 0) ? 10 : 8), c.peauB)).join('');
  };
  const VUES = { cote, face, main, poignet, pied, piedface };
  const GROS = ['main', 'poignet', 'pied', 'piedface'];

  /* si une articulation n'est placée que d'un côté du mouvement, on calcule l'autre */
  const complets = new WeakMap();
  const complete = (m) => {
    if (GROS.includes(m.vue)) return m;
    if (complets.has(m)) return complets.get(m);
    const r = Object.assign({}, m, { a: Object.assign({}, m.a), b: Object.assign({}, m.b) }), pt = Array.isArray;
    const naturel = (v, k) => {
      if (m.vue === 'cote') {
        const n = Math.hypot(v.s[0] - v.h[0], v.s[1] - v.h[1]) || 1, ep = [v.s[0] - (v.s[0] - v.h[0]) / n * 4, v.s[1] - (v.s[1] - v.h[1]) / n * 4];
        if (k === 'mb') return [v.m[0] + 9, v.m[1] + 3];
        if (k === 'ka') return plier(v.h, borne(v.h, v.fa, 130), 65, m.ga || 1);
        if (k === 'kb') return plier(v.h, borne(v.h, v.fb, 130), 65, m.gb || m.ga || 1);
        const main = k === 'ca' ? v.m : pt(v.mb) ? v.mb : [v.m[0] + 9, v.m[1] + 3];
        return plier(ep, borne(ep, main, 76), 38, m.ba || -1);
      }
      const lar = 28 * (1 - 0.32 * Math.abs(v.tr || 0)), g = k[1] === 'g', o = (x, y) => plus(v.b, tourne([x, y], v.ti || 0));
      const o1 = k[0] === 'k' ? o(g ? -13 : 13, 2) : o(g ? -lar : lar, -78 - (v.ep || 0)), l = k[0] === 'k' ? 61 : 38;
      const bout = borne(o1, v[(k[0] === 'k' ? 'f' : 'h') + k[1]], 2 * l);
      return k[0] === 'k' ? mel(plier(o1, bout, l, g ? -1 : 1), mel(o1, bout, 0.5), 0.45) : plier(o1, bout, l, g ? 1 : -1);
    };
    ['mb', 'ka', 'kb', 'ca', 'cb', 'kg', 'kd', 'cg', 'cd'].forEach((k) => {
      if (pt(r.a[k]) && !pt(r.b[k])) r.b[k] = naturel(r.b, k);
      else if (pt(r.b[k]) && !pt(r.a[k])) r.a[k] = naturel(r.a, k);
    });
    complets.set(m, r);
    return r;
  };

  const dessin = (brut, t, ambiance, opts) => {
    const m = complete(brut), h = ambiance === 'h', c = TENUES[h ? 'h' : 'f'], v = melange(m, t), o = opts || {};
    let ombre = '';
    if (o.ombre && !GROS.includes(m.vue)) { const z = Object.fromEntries(Object.keys(c).map((k) => [k, c.ombre])); ombre = '<g opacity=".16">' + VUES[m.vue](m, melange(m, 1 - Math.round(t)), z, h) + '</g>'; }
    const corps = accessoires(m, v, c, false) + ombre + VUES[m.vue](m, v, c, h) + accessoires(m, v, c, true);
    const tourneMoi = (d) => (o.miroir ? '<g transform="translate(400 0) scale(-1 1)">' + d + '</g>' : d);
    if (!m.cadre) return tourneMoi(corps);
    const k = 400 / m.cadre[2];
    return tourneMoi('<g transform="scale(' + n1(k * 100) / 100 + ') translate(' + -m.cadre[0] + ' ' + -m.cadre[1] + ')">' + corps + '</g>');
  };
  const estGros = (m) => GROS.includes(m.vue) || !!m.cadre;

  /* avancement : départ, montée, pause, retour, pause */
  const doux = (x) => x * x * (3 - 2 * x);
  const temps = (s, tenu) => {
    const p = tenu ? 1.6 : 0.45, R = 1.4 + p + 1.7 + 0.45, u = s % R;
    return u < 1.4 ? doux(u / 1.4) : u < 1.4 + p ? 1 : u < 3.1 + p ? 1 - doux((u - 1.4 - p) / 1.7) : 0;
  };
  const calme = () => racine.matchMedia && racine.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- le salon ---------- */
  const R = (x, y, w, h, f, r) => '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r || 0) + '" fill="' + f + '"/>';
  const plante = (x, y, k, f, t, pot) => '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + trait('M0-46C-3-90 0-120 5-146', t, 5) +
    piece('M5-142C-20-152-34-138-36-118C-12-114 0-124 5-142ZM4-116C26-132 42-124 52-110C36-96 14-100 4-116ZM1-86C-20-98-38-88-44-70C-22-64-6-70 1-86ZM2-70C24-88 40-80 48-66C32-54 12-56 2-70Z', f) + piece('M-24-48H24L16 0H-16Z', pot) + '</g>';
  const salon = (amb) => amb === 'h'
    ? '<g transform="translate(248 60)">' + R(0, 0, 130, 170, '#FFF5E9') + R(9, 9, 112, 152, '#FF9468') + '<circle cx="80" cy="84" r="24" fill="#FFE3A0"/>' + piece('M9 116Q46 82 78 108T121 96V161H9Z', '#9C2F55') + piece('M9 138Q60 116 121 134V161H9Z', '#231942') + trait('M65 9V161M9 80H121', '#FFF5E9', 6) + R(-8, 166, 146, 11, '#FFF5E9') + '</g>' +
      trait('M44 392V142', '#FFF5E9', 5) + piece('M10 150L25 98H63L78 150Z', '#E8432D') + '<ellipse cx="200" cy="392" rx="186" ry="26" fill="#E8432D"/><ellipse cx="200" cy="392" rx="158" ry="20" fill="#B9331F"/>' + plante(366, 372, 0.8, '#9ED8C6', '#07382D', '#2B45D4')
    : '<g transform="translate(250 54)">' + piece('M0 192V62A62 62 0 0 1 124 62V192Z', '#FFF5E9') + piece('M10 184V62A52 52 0 0 1 114 62V184Z', '#A9D3F5') + '<circle cx="78" cy="70" r="20" fill="#FFB52E"/>' + piece('M10 156Q46 118 78 146T114 134V184H10Z', '#0F5B4A') + trait('M62 12V184M10 102H114', '#FFF5E9', 6) + R(-8, 186, 140, 11, '#FFF5E9') + '</g>' +
      trait('M44 392V142', '#231942', 5) + piece('M10 150L25 98H63L78 150Z', '#FFB52E') + '<ellipse cx="200" cy="392" rx="186" ry="26" fill="#FFB52E"/><ellipse cx="200" cy="392" rx="158" ry="20" fill="#F28C28"/>' + plante(366, 372, 0.8, '#0F5B4A', '#0A4437', '#FFF5E9');
  const canape = '<g transform="translate(28 66) scale(.78)">' + R(40, 236, 400, 130, '#0F5B4A', 26) + R(20, 278, 64, 110, '#0A4437', 22) + R(396, 278, 64, 110, '#0A4437', 22) + R(78, 306, 324, 62, '#17705C', 14) + R(52, 384, 12, 20, '#231942') + R(416, 384, 12, 20, '#231942') + '<g transform="rotate(-8 130 276)">' + R(96, 244, 68, 64, '#FFB52E', 12) + '</g><g transform="rotate(9 350 278)">' + R(318, 248, 64, 60, '#9ED8C6', 12) + '</g></g>';

  let suite = 0;
  /* place un bonhomme dans un élément ; rend { change, arrete } */
  const pose = (el, mouvement, opts) => {
    const o = Object.assign({ ambiance: 'f', anime: false, piece: false, ombre: true, fond: '#9ED8C6', sofa: false }, opts), id = 'bh' + (++suite);
    let m = mouvement, amb = o.ambiance, debut = 0, img = 0, g, actif = true;
    const cadre = () => {
      const gros = estGros(m);
      if (o.piece) {
        el.innerHTML = '<svg viewBox="0 0 400 440" aria-hidden="true" class="salon-svg">' + salon(amb) + (o.sofa ? canape : '') + (gros
          ? '<clipPath id="' + id + '"><rect x="52" y="86" width="296" height="237" rx="6"/></clipPath><rect x="38" y="72" width="324" height="265" rx="10" fill="#FFF5E9"/><rect x="52" y="86" width="296" height="237" rx="6" fill="' + (amb === 'h' ? '#A9D3F5' : '#9ED8C6') + '"/><g clip-path="url(#' + id + ')"><g class="bh" transform="translate(52 86) scale(.74)"></g></g>'
          : '<g class="bh" transform="translate(0 99)"></g>') + '</svg>';
      } else el.innerHTML = '<svg viewBox="' + (gros ? '0 0 400 320' : '0 -26 400 346') + '" aria-hidden="true" class="bh-svg"><clipPath id="' + id + '"><rect width="400" height="320"/></clipPath>' + (gros ? '<g clip-path="url(#' + id + ')"><g class="bh"></g></g>' : '<g class="bh"></g>') + '</svg>';
      g = el.querySelector('.bh');
    };
    const fixe = () => { g.innerHTML = dessin(m, o.t === undefined ? 1 : o.t, amb, { ombre: o.ombre && !estGros(m), miroir: o.miroir }); };
    const pas = (now) => { if (!actif || !el.isConnected) return; debut = debut || now; g.innerHTML = dessin(m, temps((now - debut) / (o.lent ? 2000 : 1000), m.tenu), amb, { miroir: o.miroir }); img = racine.requestAnimationFrame(pas); };
    const lance = () => { racine.cancelAnimationFrame(img); debut = 0; cadre(); if (o.anime && !calme()) img = racine.requestAnimationFrame(pas); else fixe(); };
    lance();
    return { change: (x, y) => { m = x || m; if (y) Object.assign(o, y), amb = o.ambiance; lance(); }, arrete: () => { actif = false; racine.cancelAnimationFrame(img); }, svg: () => el.querySelector('svg') };
  };
  /* <div data-bh='{...}' data-anime data-piece data-ambiance="h"> */
  const partout = (r) => (r || document).querySelectorAll('[data-bh]').forEach((el) => {
    if (el.dataset.pret) return; el.dataset.pret = 1;
    pose(el, JSON.parse(el.dataset.bh), { anime: 'anime' in el.dataset, piece: 'piece' in el.dataset, sofa: 'sofa' in el.dataset, ambiance: el.dataset.ambiance || 'f' });
  });
  racine.Bonhomme = { dessin, pose, partout, melange, complete, oublie: (m) => complets.delete(m), plier, borne, temps, TENUES };
  if (racine.document) document.addEventListener('DOMContentLoaded', () => partout());
})(typeof window === 'undefined' ? globalThis : window);
