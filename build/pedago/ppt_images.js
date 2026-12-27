// node ppt_images.js <dossier> — images de la présentation (personnages, décors, icônes, logos) à partir des mêmes dessins que le film
const { chromium } = require('playwright'), fs = require('fs'), out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1400, height: 1400 } }); p.on('pageerror', e => console.error(e.message));
  await p.goto('http://localhost:8765/build/pedago/film.html?cut=film&fmt=16x9'); await p.waitForFunction('window.READY');
  const L = await p.evaluate(async () => {
    const R = {}, { ic, D, at } = KIT, { B, N, G, G3, R: Rg } = PERSO.C;
    const rend = async (w, h, svg, bg) => { const i = new Image(); i.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${svg}</svg>`))); await i.decode(); const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.drawImage(i, 0, 0); return c.toDataURL('image/png'); };
    for (const k in FIG.F) { const i = new Image(); i.src = FIG.src(k); await i.decode(); const c = document.createElement('canvas'), s = 1150 / i.height; c.width = i.width * s; c.height = 1150; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, 1150); R['p_' + k] = c.toDataURL('image/png'); }
    for (const k of ['panier', 'conteneur']) { const i = new Image(); i.src = `../../assets/pedago/${k}.webp`; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); R[k] = c.toDataURL('image/png'); }
    for (const k in D) R['d_' + k] = await rend(786, 1500, `<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe0f7"/><stop offset="1" stop-color="#e6effb"/></linearGradient></defs><rect width="786" height="1500" fill="url(#a)"/><g opacity=".8">${at(393 + ({ atelier: 330, marche: 180, chantier: 60, bureau: 190 }[k] || 0), 1360, 1.5, D[k]())}</g><rect y="1360" width="786" height="140" fill="#b4c8e6"/>`);
    for (const k in D) R['l_' + k] = await rend(1065, 780, `<rect width="1065" height="780" fill="#d9e6f8"/><g opacity=".7">${at(532, 720, 1.35, D[k]())}</g><rect y="720" width="1065" height="60" fill="#b4c8e6"/>`);
    R.fond_bleu = await rend(1920, 1080, `<defs><radialGradient id="b" cx=".35" cy=".25" r="1"><stop offset="0" stop-color="#2a63b5"/><stop offset=".5" stop-color="${B}"/><stop offset="1" stop-color="${N}"/></radialGradient></defs><rect width="1920" height="1080" fill="url(#b)"/><g opacity=".13">${at(960, 1000, 2, D.ville())}</g><rect y="1000" width="1920" height="80" fill="#0b2450"/>`);
    const C = { B: [B, '#fff'], R: [Rg, '#fff'], O: [G3, N], G: [G, N] };
    for (const n of Object.keys(KIT.IC)) for (const c in C) R[`i_${n}_${c}`] = await rend(256, 256, KIT.pastille(n, 128, 128, 124, C[c][0], C[c][1]));
    const bug = async (src, w, h) => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(i, 0, 0, w, h); return c.toDataURL('image/png'); };
    R.logo = await bug(BUGS['../../assets/officiel/armp_couleur_bug.svg'], 870, 300);
    for (const [k, f] of [['logo_officiel', 'armp_officiel_primature'], ['logo_arsp', 'arsp'], ['logo_blanc', 'armp_blanc_charte']]) { const i = new Image(); i.src = `../../assets/officiel/${f}.svg`; await i.decode(); R[k] = await bug(i.src, 1400, Math.round(1400 * i.naturalHeight / i.naturalWidth)); }
    return R;
  });
  for (const k in L) fs.writeFileSync(`${out}/${k}.png`, Buffer.from(L[k].split(',')[1], 'base64')); console.log(Object.keys(L).length, 'images', Object.keys(L).filter(k => k.endsWith('_B')).map(k => k.slice(2, -2)).join(' ')); await b.close();
})();
