// Synchronisation labiale de Kalala : mots prononcés (minutage de film.json) → sons → formes de lèvres → dessin de la planche
// Formes : 1 fermée (m b p, silence) · 2 entrouverte (é i, consonnes) · 3 ouverte (a è) · 6 arrondie (o eu) · 7 serrée (ou u) · 8 dents sur la lèvre (f v)
(function () {
  const RG = [[/^(eaux|eau|aux|au)/, '6'], [/^(oui)/, '72'], [/^(oi)/, '73'], [/^(ou)/, '7'], [/^(oeu|eu)/, '6'], [/^(on|om)(?![aeiouy])/, '6'], [/^(an|am|en|em)(?![aeiouynm])/, '3'], [/^(ien)(?![aeiouynm])/, '23'], [/^(ain|ein|in|im|un)(?![aeiouynm])/, '3'],
    [/^(ai|ei)/, '3'], [/^(e)(?=(ss|tt|ll|rr|x|r[^aeiouy]|s[^aeiouy]|c[^aeiouyhlr]))/, '3'], [/^(qu|gu)(?=[eiy])/, 'c'], [/^(ph)/, '8'], [/^[fv]+/, '8'], [/^[mbp]+/, '1'], [/^(ch|gn|th)/, 'c'], [/^(ui)/, '72'], [/^u/, '7'], [/^o/, '6'], [/^a/, '3'], [/^[eiy]/, '2'], [/^h/, ''], [/^[cdgjklnqrstxzw]/, 'c']];
  // découpe un mot (sans accents) en sons : [forme, rang de la lettre]
  const RB = [[/^(ng|ny|nk|nt|nd|ns|nz)/, 'c'], [/^(mb|mp)/, '1'], [/^(mv|mf)/, '8'], [/^[fv]+/, '8'], [/^[mbp]+/, '1'], [/^[uw]/, '7'], [/^o/, '6'], [/^a/, '3'], [/^e/, '2'], [/^[iy]/, '2'], [/^h/, ''], [/^[a-z]/, 'c']]; let BA = 0;   // langues bantoues : écriture régulière
  function sons(mot) {
    if (BA) { const r = []; let i = 0; while (i < mot.length) for (const [e, v] of RB) { const q = mot.slice(i).match(e); if (q) { if (v) r.push([v, i]); i += q[0].length; break; } } return r.length ? r : [['c', 0]]; }
    if (mot.length === 1) return [[{ a: '3', o: '6' }[mot] || 'c', 0]]; if (mot === 'armp') return [['3', 0], ['c', 1], ['1', 2], ['2', 3]];
    const n = mot.length, m = mot.replace(/(.{2,})ent$/, (x, r) => /(devr|occup|respect)/.test(mot) ? r : x).replace(/([^aeiou])es?$/, '$1').replace(/(.{2,}?)[stdxpz]+$/, '$1'), r = []; let i = 0;
    while (i < m.length) { let k = 0; for (const [e, v] of RG) { const q = m.slice(i).match(e); if (q) { [...v].forEach((c, z) => r.push([c, Math.min(i + (z ? q[0].length - 1 : 0), n - 1)])); i += q[0].length; k = 1; break; } } if (!k) i++; } return r.length ? r : [['c', 0]];
  }
  const L = {}; let D, LT;
  // suite [début, forme] de chaque phrase : chaque son est placé sur sa lettre, à 20 ms près
  function piste(id) {
    if (L[id]) return L[id]; const E = D.env[id] || [], en = t => E[Math.max(0, Math.min(E.length - 1, Math.round(t * 25)))] || 0, S = []; for (const [w, ts] of LT[id] || []) for (const [c, i] of sons(w)) S.push([ts[i], c]);
    const o = [[-1, '1']]; S.forEach(([t, c], i) => { const p = i ? S[i - 1][0] : -1, pr = Math.max((p + t) / 2, t - .07), sv = i + 1 < S.length ? S[i + 1][0] : 1e9; let f = c === 'c' ? '2' : c; if (f === '3' && Math.max(en(t), en(t + .04)) < .22) f = '2'; o.push([pr, f]); if (sv - t > .3) o.push([t + .17, '1']); });
    const r = []; for (const x of o) { const p = r[r.length - 1]; if (p && p[1] === x[1]) continue; if (p && x[0] - p[0] < .045) { if (p[1] === '1' || p[1] === '8') { x[0] = p[0] + .05; r.push(x); } else { p[1] = x[1]; const q = r[r.length - 2]; if (q && q[1] === p[1]) r.pop(); } continue; } r.push(x); } return L[id] = r;
  }
  // clé du dessin au temps u (secondes dans la phrase) : passage en trois images d'une forme à l'autre
  function cle(id, u) {
    const P = piste(id); let i = P.length - 1; while (i > 0 && u < P[i][0] - .05) i--; const b = P[i][1], a = i ? P[i - 1][1] : '1', q = Math.max(0, Math.min(1, (u - P[i][0] + .05) / .11)); let k = Math.round(q * 4) / 4;
    if (k === 0) return a + a + 0; if (k === 1 || a === b) return b + b + 0; return a < b ? a + b + k * 100 : b + a + (1 - k) * 100;
  }
  window.LEV = { prepare: async (d, lg = 'fr', v = '') => { D = d; BA = lg !== 'fr'; LT = await (await fetch(`levres_temps${BA ? '_' + lg : ''}${v}.json`)).json(); }, brut: (d, l) => { D = d; LT = l; }, sons, piste, a: (t, items) => { for (const x of items) if (t >= x.v0 && t <= x.v1 + .1 && x.id !== 'f2') return cle(x.id, t - x.v0) || '110'; return '110'; } };
})();
