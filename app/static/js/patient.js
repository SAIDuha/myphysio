'use strict';
(() => {
  const { lis, $, cree } = Outils, D = lis(), X = D.exercices, app = $('app'), CLE = 'amine' + location.pathname.slice(-12);
  const T = {
    fr: { marque: 'MyPhysio', bonjour: 'Bonjour ', duree: (n, m) => `${n} mouvement${n > 1 ? 's' : ''}, ${m} minutes`, go: 'Commencer', reprend: 'Reprendre', serie: 'Série', sur: 'sur', fois: 'fois', tenir: (s) => `tenir ${s} secondes`, bravo: 'Bravo, soufflez un peu', faite: 'Série terminée', suivant: 'Mouvement suivant', fin: 'Terminer', stop: "J'ai mal, je m'arrête", retour: 'Retour',
      comment: "C'était comment ?", avis: ['Facile', 'Difficile', 'Douloureux'], quel: 'Sur quel mouvement ?', attention: "Ne le refaites pas avant d'en avoir parlé avec Amine.", envoyer: 'Envoyer à Amine', envoye: "C'est envoyé", verra: 'Amine verra votre réponse avant le prochain rendez-vous.', urgent: "Amine ne lit pas ces réponses en direct. Si la douleur est forte ou nouvelle, appelez-le ou appelez un médecin. En urgence, faites le 112.", revoir: 'Revoir mes exercices', reseau: 'Pas de réseau. Réessayez dans un instant.', vide: "Vos exercices arrivent bientôt.", vie: 'Vie privée',
      rythme: { tous: 'Tous les jours', deux: '1 jour sur 2', semaine: '2 fois par semaine' } },
    de: { marque: 'MyPhysio', bonjour: 'Hallo ', duree: (n, m) => `${n} Übung${n > 1 ? 'en' : ''}, ${m} Minuten`, go: 'Los geht’s', reprend: 'Weiter', serie: 'Satz', sur: 'von', fois: 'Mal', tenir: (s) => `${s} Sekunden halten`, bravo: 'Super, kurz durchatmen', faite: 'Satz fertig', suivant: 'Nächste Übung', fin: 'Fertig', stop: 'Ich habe Schmerzen, ich höre auf', retour: 'Zurück',
      comment: 'Wie war es?', avis: ['Leicht', 'Anstrengend', 'Schmerzhaft'], quel: 'Bei welcher Übung?', attention: 'Machen Sie diese Übung erst wieder, wenn Sie mit Amine gesprochen haben.', envoyer: 'An Amine senden', envoye: 'Gesendet', verra: 'Amine sieht Ihre Antwort vor dem nächsten Termin.', urgent: 'Amine liest diese Antworten nicht sofort. Bei starken oder neuen Schmerzen rufen Sie ihn oder einen Arzt an. Im Notfall: 112.', revoir: 'Meine Übungen ansehen', reseau: 'Kein Netz. Bitte gleich noch einmal versuchen.', vide: 'Ihre Übungen kommen bald.', vie: 'Datenschutz',
      rythme: { tous: 'Jeden Tag', deux: 'Jeden zweiten Tag', semaine: 'Zweimal pro Woche' } }
  };
  const E = { ecran: 'accueil', i: 0, serie: 0, langue: D.langue, avis: null, quel: null, envoi: null, bravo: false };
  try { const m = JSON.parse(sessionStorage.getItem(CLE)); if (m && m.n === X.length && m.i < X.length) Object.assign(E, { i: m.i, serie: m.serie, langue: m.langue }); } catch (e) { /* sans mémoire, on repart du début */ }
  const garde = () => { try { sessionStorage.setItem(CLE, JSON.stringify({ i: E.i, serie: E.serie, langue: E.langue, n: X.length })); } catch (e) { /* rien */ } };
  const va = (x) => { Object.assign(E, x); garde(); rend(); scrollTo(0, 0); };
  let fig, verrou;
  const ecranAllume = async (oui) => { try { if (oui && !verrou && navigator.wakeLock) verrou = await navigator.wakeLock.request('screen'); else if (!oui && verrou) { await verrou.release(); verrou = null; } } catch (e) { verrou = null; } };
  /* de face, la gauche du bonhomme est à droite de l'écran : on retourne le dessin quand il faut */
  const miroir = (x) => x.cote && ((x.mouvement.vue === 'cote' && (x.mouvement.visage === undefined || x.mouvement.visage === 1)) ? x.cote === 'gauche' : x.cote === 'droite');
  const petit = (x) => { if (x.version !== 'facile') return x.mouvement; return Object.assign({}, x.mouvement, { b: Bonhomme.melange(Bonhomme.complete(x.mouvement), 0.6) }); };
  const barre = (t) => cree('div', { class: 'barre' }, cree('div', { class: 'marque' }, t.marque), cree('div', { class: 'langues' }, ['fr', 'de'].map((l) => cree('button', { 'aria-pressed': String(l === E.langue), 'aria-label': l === 'fr' ? 'Français' : 'Deutsch', clic: () => va({ langue: l }) }, l.toUpperCase()))));
  const scene = (x, anime) => { const z = cree('div', { class: 'piecep' }); if (x) fig = Bonhomme.pose(z, petit(x), { piece: true, anime, ambiance: D.ambiance, t: 0, ombre: false, miroir: miroir(x), lent: x.version === 'lent' }); return z; };
  /* la vidéo quand elle existe ; si elle ne se charge pas, le dessin prend sa place */
  const film = (x, joue = true) => {
    const a = '/static/video/' + x.film, v = document.createElement('video'), z = cree('div', { class: 'film' }, v);
    v.muted = v.loop = v.playsInline = true; v.autoplay = joue; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-label', x.nom[E.langue]);
    v.poster = a + '.jpg?v=' + D.version; v.src = a + '.mp4?v=' + D.version; if (x.version === 'lent') v.onloadedmetadata = () => { v.playbackRate = 0.6; };
    v.onerror = () => { x.film = null; if (z.isConnected) rend(); };
    if (!joue) { v.preload = 'none'; return z; }
    z.onclick = () => { if (v.paused) v.play(); else v.pause(); };
    requestAnimationFrame(() => { const p = v.play(); if (p) p.catch(() => { /* économie de batterie : la première image reste, un appui lance */ }); });
    return z;
  };
  const minutes = () => Math.max(1, Math.round(X.reduce((s, x) => s + x.series * (x.fois * ((x.version === 'lent' ? 8 : 4) + x.tenu) + 25), 0) / 60));

  const ECRANS = {
    accueil: (t) => [cree('div', { class: 'mur' }, barre(t), cree('h1', {}, t.bonjour + D.prenom), !X.length ? film({ film: 'squat', nom: {}, version: '' }, false) : (X[E.i] || X[0]).film ? film(X[E.i] || X[0], false) : scene(X[E.i] || X[0], false)),
      cree('div', { class: 'panneau' }, cree('div', { class: 'in' }, X.length ? [cree('p', { style: 'font-size:20px;font-weight:700' }, t.duree(X.length, minutes()) + '. ' + t.rythme[D.rythme] + '.'),
        cree('ul', { class: 'doses' }, X.map((x) => cree('li', {}, cree('span', {}, x.nom[E.langue]), cree('b', {}, `${x.series} × ${x.fois}`)))),
        cree('button', { class: 'btn', clic: () => { ecranAllume(true); va({ ecran: 'exercice', bravo: false }); } }, E.i || E.serie ? t.reprend : t.go), cree('a', { class: 'stop', href: '/confidentialite', style: 'text-decoration:none' }, t.vie)] : cree('p', { style: 'font-size:22px;font-weight:700;padding-bottom:40px' }, t.vide)))],
    exercice: (t) => {
      const x = X[E.i], dernierS = E.serie >= x.series - 1, dernierX = E.i >= X.length - 1, details = [x.details[E.langue], x.tenu && t.tenir(x.tenu)].filter(Boolean).join(', ');
      const avance = () => { if (!dernierS) va({ serie: E.serie + 1, bravo: true }); else if (!dernierX) va({ i: E.i + 1, serie: 0, bravo: false }); else { ecranAllume(false); va({ ecran: 'ressenti', avis: null, quel: null, envoi: null }); } };
      return [cree('div', { class: 'mur' }, barre(t), cree('h1', { class: 'ex' }, x.nom[E.langue]), x.film ? film(x) : scene(x, true)),
        cree('div', { class: 'panneau' }, cree('div', { class: 'in' }, x.film ? cree('div', { class: 'ligne1' }, cree('span', {}, cree('strong', {}, x.fois), t.fois), cree('span', {}, `${t.serie} ${E.serie + 1} ${t.sur} ${x.series}`)) : cree('div', { class: 'nb' }, cree('strong', {}, x.fois), cree('span', {}, t.fois, cree('br'), `${t.serie} ${E.serie + 1} ${t.sur} ${x.series}`)),
          cree('div', { class: 'barres', 'aria-hidden': 'true' }, X.map((y, k) => cree('i', { class: k < E.i || (k === E.i && dernierS) ? 'on' : '', style: k === E.i && !dernierS ? 'opacity:' + (0.35 + 0.65 * E.serie / x.series) : '' }))),
          cree('p', { class: 'consigne', 'aria-live': 'polite' }, details && cree('b', {}, details), E.bravo ? t.bravo + '. ' + x.consigne[E.langue] : x.consigne[E.langue]),
          cree('button', { class: 'btn', clic: avance }, !dernierS ? t.faite : dernierX ? t.fin : t.suivant),
          cree('button', { class: 'stop', clic: () => { ecranAllume(false); va({ ecran: 'ressenti', avis: 'mal', quel: x.id, envoi: null }); } }, t.stop)))];
    },
    ressenti: (t) => {
      const err = cree('p', { class: 'erreur', role: 'alert' }), pret = E.avis && (E.avis !== 'mal' || E.quel);
      const b = cree('button', { class: 'btn', disabled: !pret, clic: async () => {
        b.disabled = true; E.envoi = E.envoi || (Date.now().toString(36) + Math.random().toString(36).slice(2, 12));
        try { const r = await fetch(D.envoi, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ avis: E.avis, exercice: E.avis === 'mal' ? E.quel : null, envoi: E.envoi }) }); if (!r.ok) throw 0; va({ ecran: 'envoye', i: 0, serie: 0 }); } catch (e) { err.textContent = t.reseau; b.disabled = false; }
      } }, t.envoyer);
      return [cree('div', { class: 'ress' }, cree('div', { class: 'in' }, barre(t), cree('h1', { class: 'ex' }, t.comment),
        cree('div', { class: 'avis' }, ['facile', 'difficile', 'mal'].map((a, k) => cree('button', { style: 'background:' + ['#9ED8C6', '#FFB52E', '#E8432D'][k], 'aria-pressed': String(E.avis === a), clic: () => va({ avis: a }) }, t.avis[k]))),
        E.avis === 'mal' && [cree('p', { style: 'font-weight:700;font-size:20px' }, t.quel), cree('div', { class: 'quel' }, X.map((x) => cree('button', { class: 'puce', style: 'white-space:normal;text-align:left', 'aria-pressed': String(E.quel === x.id), clic: () => va({ quel: x.id }) }, x.nom[E.langue]))), cree('p', { style: 'margin:4px 0 14px' }, cree('b', {}, t.attention), ' ', t.urgent)],
        err, b, cree('button', { class: 'stop', clic: () => va({ ecran: 'exercice' }) }, t.retour)))];
    },
    envoye: (t) => [cree('div', { class: 'mur' }, barre(t), cree('h1', {}, t.envoye), film({ film: 'squat', nom: {}, version: '' }, false)),
      cree('div', { class: 'panneau' }, cree('div', { class: 'in' }, cree('p', { style: 'font-size:21px;margin-bottom:16px' }, t.verra, E.avis === 'mal' ? ' ' + t.urgent : ''), cree('button', { class: 'btn', clic: () => va({ ecran: 'accueil' }) }, t.revoir)))]
  };
  /* le personnage commence toujours sous le titre, même quand il tient sur deux lignes */
  const cale = () => { const h = app.querySelector('.mur h1'), z = app.querySelector('.film'); if (h && z) z.style.setProperty('--tete', Math.round(h.getBoundingClientRect().bottom - z.parentNode.getBoundingClientRect().top + 14) + 'px'); };
  addEventListener('resize', cale); if (document.fonts) { document.fonts.ready.then(cale); document.fonts.addEventListener('loadingdone', cale); }
  const rend = () => { if (fig) { fig.arrete(); fig = null; } document.documentElement.lang = E.langue;
    const photo = E.ecran === 'envoye' || !X.length || !!(X[E.i] || X[0] || {}).film, tc = document.querySelector('meta[name=theme-color]');
    document.body.classList.toggle('photo', photo); if (tc) { tc.dataset.d = tc.dataset.d || tc.content; tc.content = photo ? '#E1C0B7' : tc.dataset.d; }
    app.replaceChildren(...ECRANS[E.ecran](T[E.langue])); cale(); };
  rend();
})();
