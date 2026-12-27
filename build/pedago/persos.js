// Troupe de personnages de la campagne pédagogique « Contenu local » — dessin vectoriel original, articulé.
// perso(nom, {pose…}) → chaîne SVG (<g>), pieds en (0,0), environ 760 unités de haut. Sert aux affiches, au film et au PowerPoint.
(function (root) {
  const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  const mix = (a, b, k) => '#' + hex(a).map((v, i) => Math.round(v + (hex(b)[i] - v) * k).toString(16).padStart(2, '0')).join('');
  const dk = (c, k = .22) => mix(c, '#1a0f1e', k), lt = (c, k = .2) => mix(c, '#ffffff', k);
  const f = n => (+n).toFixed(1);
  const B = '#1d4d93', N = '#0f2c5c', G = '#eac653', G3 = '#f4a72c', R = '#e1000d', W = '#ffffff';
  let UID = 0;

  const CAST = {
    kalala: { nom: 'Kalala', role: 'Votre guide', peau: '#7a4a2e', carr: 80, tenue: 'blazer', c1: B, c2: '#f4f7fc', bas: '#26334d', cheveux: 'court', hc: '#1b1413', barbe: 1, lunettes: 1 },
    mputu: { nom: 'Mputu', role: 'Menuisière, cheffe d’entreprise', peau: '#8a5433', carr: 66, f: 1, tenue: 'tablier', c1: G3, c2: '#23406f', bas: '#2f5597', cheveux: 'foulard', hc: '#1b1413' },
    luzolo: { nom: 'Luzolo', role: 'Responsable des marchés publics', peau: '#6b3f27', carr: 64, f: 1, tenue: 'wax', c1: '#b3122a', c2: G, bas: '#1c2740', cheveux: 'chignon', hc: '#17100f' },
    lokwa: { nom: 'Lokwa', role: 'Jeune technicien', peau: '#5c3622', carr: 76, tenue: 'gilet', c1: '#3b78c4', c2: G3, bas: '#35415c', cheveux: 'casque', hc: '#17100f' },
    bahati: { nom: 'Bahati', role: 'Chef d’une grande entreprise', peau: '#6f4329', carr: 88, tenue: 'costume', c1: '#3c4356', c2: '#f7f9fd', bas: '#323848', cheveux: 'gris', hc: '#2a2424', moustache: 1 },
    kavira: { nom: 'Kavira', role: 'Cultivatrice de café', carr: 71 }, kasongo: { nom: 'Kasongo', role: 'Transporteur', carr: 77 }, kisembo: { nom: 'Kisembo', role: 'Laborantine', carr: 83 }
  };

  // membre effilé à bouts ronds
  function limb(a, b, wa, wb, fill) {
    const an = Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI / 2, c = Math.cos(an), s = Math.sin(an);
    return `<path d="M${f(a[0] + c * wa)} ${f(a[1] + s * wa)}L${f(b[0] + c * wb)} ${f(b[1] + s * wb)}A${f(wb)} ${f(wb)} 0 0 0 ${f(b[0] - c * wb)} ${f(b[1] - s * wb)}L${f(a[0] - c * wa)} ${f(a[1] - s * wa)}A${f(wa)} ${f(wa)} 0 0 0 ${f(a[0] + c * wa)} ${f(a[1] + s * wa)}Z" fill="${fill}"/>`;
  }
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  // coude : deux os, pli vers l'extérieur
  function elbow(s, h, sx, l1, l2) {
    let dx = h[0] - s[0], dy = h[1] - s[1], d = Math.hypot(dx, dy); const mx = (l1 + l2) * .995;
    if (d > mx) { h = [s[0] + dx / d * mx, s[1] + dy / d * mx]; dx = h[0] - s[0]; dy = h[1] - s[1]; d = mx; }
    const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), q = Math.sqrt(Math.max(0, l1 * l1 - a * a));
    const m = [s[0] + dx * a / d, s[1] + dy * a / d], c = [1, -1].map(k => [m[0] - k * q * dy / d, m[1] + k * q * dx / d]);
    const sc = p => p[0] * sx * .22 + p[1] - (p[0] * sx < s[0] * sx - 6 ? 400 : 0);
    return [sc(c[0]) > sc(c[1]) ? c[0] : c[1], h];
  }

  // mains : dessinées doigts vers +x, pouce vers -y (sx = -1 retourne)
  function hand(kind, p, ang, sx, skin, k = 1) {
    const d = dk(skin, .28), l = lt(skin, .1), st = `stroke="${d}" stroke-width="2.2" stroke-linecap="round" fill="none"`;
    const F = (x1, y1, x2, y2, w = 5.6) => limb([x1, y1], [x2, y2], w, w * .88, skin);
    let g = '';
    if (kind === 'ouverte') g = F(4, -8, 14, -27, 6) + F(20, -10, 41, -14) + F(22, -3, 46, -4) + F(21, 4, 43, 6) + F(18, 10, 36, 14, 5) + `<path d="M-6 -13C6 -18 22 -17 26 -8L25 9C20 17 6 17 -6 13Z" fill="${skin}"/><path d="M26 -8.5 30 -9.5M27 .6 32 .8M25 9 28 9.6" ${st}/>`;
    else if (kind === 'point') g = F(18, -7, 47, -9, 5.8) + `<path d="M-6 -13C6 -18 20 -18 26 -9C31 0 28 13 18 16C8 18 0 15 -6 13Z" fill="${skin}"/><path d="M12 -2C19 -3 25 -1 28 2M12 6C18 5 23 7 26 9" ${st}/>` + F(6, -9, 21, -2, 5.6);
    else if (kind === 'pouce') g = F(8, -8, 12, -33, 6.6) + `<path d="M-6 -13C6 -17 22 -16 27 -9C31 0 29 12 20 16C8 18 0 15 -6 13Z" fill="${skin}"/><path d="M14 -6H27M13 1H29M14 8H27" ${st}/>`;
    else if (kind === 'prise') g = `<path d="M-6 -13C6 -18 20 -18 26 -9C31 0 28 13 18 16C8 18 0 15 -6 13Z" fill="${skin}"/><path d="M10 -8C18 -10 25 -8 28 -4M10 0C18 -2 25 0 29 3M10 8C17 6 23 8 26 11" ${st}/>`;
    else g = F(6, -7, 22, -13, 5.4) + F(18, -5, 33, -3, 5.6) + F(18, 3, 34, 5, 5.6) + `<path d="M-6 -13C6 -17 20 -15 25 -7L25 9C18 16 6 16 -6 13Z" fill="${skin}"/><path d="M18 -1 31 1.5" ${st}/>`;
    return `<g transform="translate(${f(p[0])},${f(p[1])}) rotate(${f(ang * 180 / Math.PI)}) scale(${k},${(sx > 0 ? 1 : -1) * k})">${g}</g>`;
  }

  // accessoires tenus (origine = paume)
  const OBJ = {
    dossier: (o) => `<g transform="rotate(${o.r || -8})"><rect x="-62" y="-84" width="124" height="158" rx="10" fill="#8b5a2b"/><rect x="-53" y="-70" width="106" height="136" rx="4" fill="#fff"/><rect x="-24" y="-94" width="48" height="22" rx="7" fill="#aab6cb"/><circle cy="-86" r="5" fill="#5d6b85"/>${[0, 1, 2, 3].map(i => `<rect x="-42" y="${-48 + i * 28}" width="15" height="15" rx="4" fill="#dfe9f7" stroke="${B}" stroke-width="2.5"/>${i < (o.n ?? 4) ? `<path d="M-39 ${-40 + i * 28}l4 5 9-11" fill="none" stroke="${R}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>` : ''}<rect x="-18" y="${-45 + i * 28}" width="${[58, 46, 54, 38][i]}" height="8" rx="4" fill="#b9c8e2"/>`).join('')}</g>`,
    tablette: (o) => `<g transform="rotate(${o.r || 6})"><rect x="-70" y="-52" width="140" height="104" rx="12" fill="#1a2338"/><rect x="-61" y="-43" width="122" height="86" rx="5" fill="#eaf2fd"/><rect x="-46" y="4" width="16" height="26" fill="${B}"/><rect x="-24" y="-10" width="16" height="40" fill="${G3}"/><rect x="-2" y="-22" width="16" height="52" fill="${B}"/><rect x="20" y="-34" width="16" height="64" fill="${R}"/></g>`,
    cv: (o) => `<g transform="rotate(${o.r || -6})"><rect x="-50" y="-70" width="100" height="136" rx="7" fill="#fff" stroke="#c9d6ec" stroke-width="3"/><circle cx="-22" cy="-42" r="14" fill="${G3}"/><path d="M-40 -16c2-14 34-14 36 0z" fill="${B}"/><rect x="6" y="-52" width="32" height="8" rx="4" fill="${N}"/><rect x="6" y="-36" width="24" height="6" rx="3" fill="#b9c8e2"/>${[0, 1, 2, 3].map(i => `<rect x="-36" y="${2 + i * 14}" width="${[72, 60, 68, 40][i]}" height="6" rx="3" fill="#b9c8e2"/>`).join('')}</g>`,
    maillet: (o) => `<g transform="rotate(${o.r || -20})"><rect x="-7" y="-96" width="14" height="130" rx="6" fill="#c98d4c"/><rect x="-40" y="-132" width="80" height="46" rx="9" fill="#8b5a2b"/><rect x="-40" y="-132" width="80" height="14" rx="7" fill="#a8713a"/></g>`,
    panier: (o) => `<g transform="translate(0,34)"><g transform="translate(0,-34)"><circle cx="-34" cy="-24" r="19" fill="#d8392b"/><path d="M-34 -42c2-8 8-10 13-10" stroke="#3f7d3a" stroke-width="5" fill="none"/><path d="M-12 -14C-10 -62 6 -72 14 -70 22 -58 20 -30 12 -10z" fill="${G}"/><path d="M4 -12C10 -54 26 -64 34 -60 38 -48 34 -26 26 -8z" fill="${G3}"/><ellipse cx="46" cy="-20" rx="17" ry="21" fill="#5a9a46"/></g><path d="M-74 -46H74L58 34Q56 42 47 42H-47Q-56 42 -58 34Z" fill="#c98d4c"/><path d="M-70 -28H70M-66 -8H66M-62 12H62" stroke="#a8713a" stroke-width="5"/><path d="M-40 -46-32 42M0 -46V42M40 -46 32 42" stroke="#a8713a" stroke-width="5"/><rect x="-80" y="-54" width="160" height="16" rx="8" fill="#a8713a"/></g>`,
    porte_voix: (o) => `<g transform="rotate(${o.r || -14})"><path d="M-8 -18 74 -58V58L-8 18Z" fill="${G3}"/><rect x="-44" y="-19" width="40" height="38" rx="9" fill="${R}"/><ellipse cx="74" cy="0" rx="13" ry="58" fill="${dk(G3, .3)}"/><rect x="-24" y="14" width="16" height="40" rx="7" fill="#8f0710"/></g>`,
    pancarte: (o) => `<g transform="rotate(${o.r || 0})"><rect x="-7" y="-60" width="14" height="150" rx="6" fill="#a8713a"/><rect x="-105" y="-190" width="210" height="142" rx="16" fill="#fff" stroke="${B}" stroke-width="9"/><text x="0" y="-92" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="78" fill="${R}">${o.t || '51 %'}</text></g>`
  };

  const DEC = { pancarte: 0, dossier: 46, tablette: 56, cv: 38, panier: 74 };   // la main tient l'accessoire par le bord

  function tete(c, o, id) {
    const s = c.peau, d = dk(s, .24), dd = dk(s, .5), L = o.look || 0, bl = o.blink || 0, F = c.f;
    const ex = 25, X = L * 9, op = o.mouth || 0, sm = o.smile ?? .8;
    const jaw = F ? 'M-56 -40C-58 -84 58 -84 56 -40C58 -4 46 34 22 54C10 64 -10 64 -22 54C-46 34 -58 -4 -56 -40Z' : 'M-59 -42C-62 -88 62 -88 59 -42C61 -2 54 36 30 56C14 67 -14 67 -30 56C-54 36 -61 -2 -59 -42Z';
    let g = '';
    // arrière de la chevelure
    if (c.cheveux === 'chignon') g += `<circle cx="0" cy="-112" r="37" fill="${c.hc}"/><path d="M-24 -128c10-12 34-14 46 0M-30 -112c14-10 44-12 60 0" stroke="${lt(c.hc, .2)}" stroke-width="3.4" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="-34" rx="66" ry="58" fill="${c.hc}"/><rect x="-26" y="-92" width="52" height="13" rx="6.5" fill="${G}"/>`;
    // oreilles
    for (const q of [-1, 1]) { const x = q * (F ? 56 : 60) + X * -.35; g += `<ellipse cx="${f(x)}" cy="-8" rx="11" ry="16" fill="${s}"/><path d="M${f(x + q * 3)} -16c${q * -7} 3 ${q * -7} 12 ${q * -1} 16" stroke="${d}" stroke-width="2.6" fill="none"/>`; if (F) g += `<circle cx="${f(x + q * 2)}" cy="19" r="11" fill="none" stroke="${G}" stroke-width="4.4"/>`; }
    g += `<ellipse cx="0" cy="-58" rx="57" ry="44" fill="${c.cheveux === 'foulard' ? G : c.hc}"/><path d="${jaw}" fill="${s}"/><clipPath id="${id}j"><path d="${jaw}"/></clipPath>`;
    // modelé : ombre côté droit, lumière front et joue
    g += `<g clip-path="url(#${id}j)"><path d="M34 -100C52 -40 50 24 6 76H90V-100Z" fill="${d}" opacity=".34"/><ellipse cx="-20" cy="-46" rx="30" ry="15" fill="${lt(s, .32)}" opacity=".28"/>
      <ellipse cx="${-36 + X}" cy="14" rx="15" ry="10" fill="#d9583f" opacity=".2"/><ellipse cx="${36 + X}" cy="14" rx="15" ry="10" fill="#d9583f" opacity=".22"/>`;
    if (c.barbe) g += `<path d="M-66 -10C-56 2 -50 10 -44 16C-32 12 -22 ${13} -14 ${14}Q0 9 14 14C22 13 32 12 44 16C50 10 56 2 66 -10V84H-66Z" fill="${c.hc}" opacity=".93"/><path d="M-23 24C-14 15 14 15 23 24C26 38 16 50 0 50C-16 50 -26 38 -23 24Z" fill="${s}" transform="translate(${X * .6},0)"/>`;
    g += '</g>';
    // yeux
    const eo = Math.max(.06, 1 - bl);
    for (const q of [-1, 1]) {
      const x = q * ex + X, y = -12;
      g += `<g transform="translate(${f(x)},${y})"><g transform="scale(1,${f(eo * 100) / 100})"><ellipse rx="12" ry="11.6" fill="#fff"/><circle cx="${f(L * 4)}" cy=".6" r="7.8" fill="#2b1710"/><circle cx="${f(L * 4 + 2.6)}" cy="-2.6" r="2.6" fill="#fff"/></g>
        <path d="M-13.4 ${f(-3 + bl * 4)}C-9 ${f(-14 + bl * 17)} 9 ${f(-14 + bl * 17)} 13.4 ${f(-3 + bl * 4)}" stroke="#1d0f0c" stroke-width="${F ? 4.4 : 3.6}" fill="none" stroke-linecap="round"/>${F ? `<path d="M${q * 12.5} -5l${q * 6.5} -5M${q * 9} -9.5l${q * 5} -6" stroke="#1d0f0c" stroke-width="2.8" stroke-linecap="round"/>` : ''}</g>`;
      const by = -35 - (o.brow || 0) * 7, fr = o.frown || 0;
      g += `<path d="M${f(x - q * 14)} ${f(by + 3 + fr * 7)}Q${f(x)} ${f(by - 5)} ${f(x + q * 15)} ${f(by + 4 - fr * 2)}" stroke="${c.cheveux === 'gris' ? '#4a4142' : c.hc}" stroke-width="${F ? 4.6 : 6.6}" fill="none" stroke-linecap="round"/>`;
    }
    // nez
    g += `<path d="M${f(-11 + X * 1.4)} 11C${f(-13 + X * 1.4)} 4 ${f(-5 + X * 1.4)} 3 ${f(X * 1.4)} 8C${f(5 + X * 1.4)} 3 ${f(13 + X * 1.4)} 4 ${f(11 + X * 1.4)} 11C${f(8 + X * 1.4)} 16 ${f(-8 + X * 1.4)} 16 ${f(-11 + X * 1.4)} 11Z" fill="${d}" opacity=".62"/><path d="M${f(-3 + X * 1.5)} -8Q${f(-5 + X * 1.5)} 1 ${f(-3 + X * 1.5)} 5" stroke="${lt(s, .3)}" stroke-width="3.6" opacity=".4" fill="none" stroke-linecap="round"/>`;
    // bouche
    const mw = 17 + sm * 4 - op * 4, my = 30, mc = sm * 7, lip = c.f ? '#a3323a' : mix(s, '#7a2323', .4), mx = X * .9;
    if (op > .1) { const h = 5 + op * 17; g += `<g transform="translate(${f(mx)},${my})"><path d="M${f(-mw)} ${f(-mc * .4)}Q0 ${f(mc * .5 - 2)} ${f(mw)} ${f(-mc * .4)}Q${f(mw * .8)} ${f(h)} 0 ${f(h + 2)}Q${f(-mw * .8)} ${f(h)} ${f(-mw)} ${f(-mc * .4)}Z" fill="#4a1014" stroke="${lip}" stroke-width="5" stroke-linejoin="round"/><clipPath id="${id}m"><path d="M${f(-mw)} ${f(-mc * .4)}Q0 ${f(mc * .5 - 2)} ${f(mw)} ${f(-mc * .4)}Q${f(mw * .8)} ${f(h)} 0 ${f(h + 2)}Q${f(-mw * .8)} ${f(h)} ${f(-mw)} ${f(-mc * .4)}Z"/></clipPath><g clip-path="url(#${id}m)"><rect x="-24" y="-9" width="48" height="${f(11 + op * 3)}" fill="#fff"/><ellipse cy="${f(h + 4)}" rx="12" ry="${f(3 + op * 6)}" fill="#d85c63"/></g></g>`; }
    else if (sm > .55) g += `<g transform="translate(${f(mx)},${my})"><path d="M${f(-mw)} -4Q0 4 ${f(mw)} -4Q${f(mw * .62)} 13 0 13Q${f(-mw * .62)} 13 ${f(-mw)} -4Z" fill="#fff" stroke="${lip}" stroke-width="4.2" stroke-linejoin="round"/></g>`;
    else g += `<path d="M${f(-15 + mx)} ${f(my + 3 - sm * 5)}Q${f(mx)} ${f(my + 1 + (sm - .15) * 18)} ${f(15 + mx)} ${f(my + 3 - sm * 5)}" stroke="${lip}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
    if (c.moustache) g += `<path d="M${f(mx)} 18C${f(-10 + mx)} 14 ${f(-24 + mx)} 18 ${f(-27 + mx)} 27C${f(-17 + mx)} 25 ${f(-8 + mx)} 25 ${f(mx)} 23C${f(8 + mx)} 25 ${f(17 + mx)} 25 ${f(27 + mx)} 27C${f(24 + mx)} 18 ${f(10 + mx)} 14 ${f(mx)} 18Z" fill="#8d8a90"/>`;
    // coiffures
    if (c.cheveux === 'court') g += `<path d="M-61 -34C-70 -104 -34 -116 2 -114C42 -114 69 -98 61 -34C56 -52 54 -62 46 -68C20 -76 -20 -76 -46 -68C-54 -62 -57 -50 -61 -34Z" fill="${c.hc}"/><path d="M-44 -92C-24 -104 14 -106 36 -98" stroke="${lt(c.hc, .22)}" stroke-width="5" stroke-linecap="round" fill="none" opacity=".6"/>`;
    if (c.cheveux === 'gris') g += `<path d="M-61 -28C-69 -96 -40 -106 0 -107C40 -106 69 -96 61 -28C57 -44 54 -56 45 -66C18 -78 -18 -78 -45 -66C-54 -56 -57 -44 -61 -28Z" fill="${c.hc}"/><path d="M-61 -28C-65 -58 -62 -76 -54 -86C-52 -72 -50 -66 -47 -64C-54 -56 -57 -44 -61 -28ZM61 -28C65 -58 62 -76 54 -86C52 -72 50 -66 47 -64C54 -56 57 -44 61 -28Z" fill="#a9a6ad"/>`;
    if (c.cheveux === 'chignon') g += `<path d="M-58 -28C-66 -96 -30 -100 0 -100C30 -100 66 -96 58 -28C52 -54 34 -72 8 -76C-16 -70 -48 -58 -58 -28Z" fill="${c.hc}"/><path d="M8 -76C-10 -84 -34 -78 -48 -60M8 -76C24 -86 44 -76 52 -58" stroke="${lt(c.hc, .2)}" stroke-width="3" fill="none" stroke-linecap="round"/>`;
    if (c.cheveux === 'foulard') g += `<path d="M18 -118C2 -156 44 -170 52 -140C78 -160 98 -124 62 -106Z" fill="url(#${id}w)"/><path d="M18 -118C2 -156 44 -170 52 -140C78 -160 98 -124 62 -106Z" fill="${N}" opacity=".18"/><path d="M-60 -36C-76 -118 -30 -132 8 -130C54 -128 74 -100 60 -36C48 -66 26 -74 0 -74C-28 -74 -48 -64 -60 -36Z" fill="url(#${id}w)"/><path d="M-60 -36C-48 -64 -28 -74 0 -74C26 -74 48 -66 60 -36L62 -50C52 -82 24 -90 0 -90C-28 -90 -54 -78 -63 -52Z" fill="${G}"/><path d="M14 -128C-4 -114 -34 -106 -62 -78M30 -127C36 -112 50 -100 64 -84" stroke="${N}" stroke-width="3.4" opacity=".5" fill="none"/><ellipse cx="38" cy="-118" rx="16" ry="12" fill="${G}"/>`;
    if (c.cheveux === 'casque') g += `<path d="M-60 -30C-62 -44 -60 -56 -54 -62H54C60 -56 62 -44 60 -30C54 -44 52 -50 48 -54H-48C-52 -50 -54 -44 -60 -30Z" fill="${c.hc}"/><path d="M-66 -58C-68 -128 -28 -140 0 -140C28 -140 68 -128 66 -58Z" fill="${G}"/><path d="M34 -132C56 -120 66 -96 66 -58H40C46 -90 44 -114 34 -132Z" fill="${dk(G, .3)}" opacity=".45"/><path d="M-13 -139H13L16 -60H-16Z" fill="${lt(G, .3)}"/><path d="M-80 -58C-50 -76 50 -76 80 -58C84 -48 74 -46 66 -48C40 -58 -40 -58 -66 -48C-74 -46 -84 -48 -80 -58Z" fill="${dk(G, .12)}"/>`;
    if (c.lunettes) g += `<g transform="translate(${f(X)},-11)" fill="rgba(255,255,255,.13)" stroke="#141c2e" stroke-width="4.6"><rect x="-44" y="-17" width="37" height="33" rx="12"/><rect x="7" y="-17" width="37" height="33" rx="12"/><path d="M-7 -4Q0 -9 7 -4M-44 -6L${f(-60 - X)} -9M44 -6L${f(60 - X)} -9" fill="none"/></g>`;
    return g;
  }

  function buste(c, id) {
    const w = c.carr, F = c.f, a = c.c1, b = c.c2, t = F ? w - 15 : w - 9, hp = F ? w - 3 : w - 11;
    const P = `M${-w + 20} -546C${-w + 2} -542 ${-w - 5} -528 ${-w - 4} -504L${-t} -424C${-t - 1} -396 ${-hp - 2} -362 ${-hp} -318H${hp}C${hp + 2} -362 ${t + 1} -396 ${t} -424L${w + 4} -504C${w + 5} -528 ${w - 2} -542 ${w - 20} -546C24 -556 -24 -556 ${-w + 20} -546Z`;
    let g = `<clipPath id="${id}b"><path d="${P}"/></clipPath><path d="${P}" fill="${c.tenue === 'wax' ? `url(#${id}w)` : a}"/><g clip-path="url(#${id}b)">`;
    const om = `<path d="M34 -560C54 -470 40 -400 50 -310H130V-560Z" fill="#0a1430" opacity=".17"/>`;
    if (c.tenue === 'blazer' || c.tenue === 'costume') {
      g += `<path d="M-30 -560H30L6 -392H-6Z" fill="${b}"/>`;
      if (c.tenue === 'costume') g += `<path d="M-9 -540H9L6 -522 12 -420 0 -400 -12 -420 -6 -522Z" fill="${R}"/><path d="M-9 -540H9L6 -522H-6Z" fill="#a8000a"/>`;
      g += om + `<path d="M-30 -560L-62 -520 -42 -500 -54 -482 -2 -388 -2 -400Z" fill="${dk(a, .2)}"/><path d="M30 -560L62 -520 42 -500 54 -482 2 -388 2 -400Z" fill="${dk(a, .3)}"/><path d="M0 -390V-310" stroke="${dk(a, .45)}" stroke-width="3"/><circle cx="-1" cy="-376" r="5" fill="${c.tenue === 'blazer' ? G : dk(a, .5)}"/><circle cx="-1" cy="-346" r="5" fill="${c.tenue === 'blazer' ? G : dk(a, .5)}"/>`;
      g += c.tenue === 'blazer' ? `<g transform="translate(46,-466)"><circle r="13" fill="#fff"/><path d="M0 -8 9 7H4L0 -1-4 7H-9Z" fill="${B}"/><path d="M0 2 3 7H-3Z" fill="${R}"/></g>` : `<path d="M34 -462H62L58 -450H38Z" fill="#fff"/>`;
      g += `<path d="M${-hp + 6} -356h34M${hp - 40} -356h34" stroke="${dk(a, .42)}" stroke-width="4" stroke-linecap="round"/>`;
    }
    if (c.tenue === 'tablier') g += om + `<path d="M-34 -560L-38 -488M34 -560L38 -488" stroke="${b}" stroke-width="13"/><path d="M-42 -490H42C44 -456 54 -430 78 -420V-300H-78V-420C-54 -430 -44 -456 -42 -490Z" fill="${b}"/><path d="M4 -490H42C44 -456 54 -430 78 -420V-300H16Z" fill="#0a1430" opacity=".18"/><rect x="-30" y="-474" width="30" height="24" rx="4" fill="${dk(b, .25)}"/><rect x="-24" y="-490" width="6" height="30" rx="2" fill="${G}"/><path d="M-14 -484l6 0 2 24-10 0z" fill="#c98d4c"/><path d="M-32 -390H32V-356Q32 -340 16 -340H-16Q-32 -340 -32 -356Z" fill="${dk(b, .22)}"/>`;
    if (c.tenue === 'gilet') g += `<path d="M-26 -560L0 -520 26 -560Z" fill="${lt(a, .35)}"/><path d="M-120 -570H-30L-8 -480V-300H-120ZM120 -570H30L8 -480V-300H120Z" fill="${b}"/>` + om + `<path d="M-120 -440H-8V-416H-120ZM8 -440H120V-416H8ZM-120 -372H-8V-348H-120ZM8 -372H120V-348H8Z" fill="#eef4d8"/><path d="M-56 -570-44 -440M56 -570 44 -440" stroke="#eef4d8" stroke-width="15"/><path d="M-8 -480V-300M8 -480V-300" stroke="${dk(b, .3)}" stroke-width="3"/>`;
    if (c.tenue === 'wax') g += om + `<path d="M-32 -560C-26 -506 26 -506 32 -560Z" fill="${c.peau}"/><path d="M-34 -556C-26 -500 26 -500 34 -556" fill="none" stroke="${G}" stroke-width="7"/><path d="M-90 -432H90V-412H-90Z" fill="${G}"/><circle cx="0" cy="-422" r="13" fill="${N}"/>`;
    return g + '</g>';
  }

  function jambes(c) {
    const p = c.bas, h = c.carr, d = dk(p, .26), F = c.f; let g = '';
    const shoe = (x, q) => `<path d="M${x - 24} -4C${x - 26} -28 ${x - 14} -34 ${x} -34C${x + 14} -34 ${x + 26} -28 ${x + 24} -4Q${x + 24} 2 ${x + 18} 2H${x - 18}Q${x - 24} 2 ${x - 24} -4Z" transform="translate(${q * 7},0)" fill="${c.tenue === 'gilet' ? '#a8713a' : '#1a1f2e'}"/><rect x="${x - 25 + q * 7}" y="-5" width="50" height="8" rx="4" fill="#0c101a"/>`;
    if (c.tenue === 'wax') {
      const s = c.peau; g += limb([-22, -170], [-24, -30], 17, 11, s) + limb([22, -170], [24, -30], 17, 11, dk(s, .1)) + `<path d="M-42 -4C-44 -22 -34 -34 -24 -34S-6 -22 -8 -4L-14 2H-38ZM8 -4C6 -22 14 -34 24 -34S44 -22 42 -4L38 2H14Z" fill="#b3122a"/>`;
      g += `<path d="M${-h + 5} -330H${h - 5}C${h + 8} -270 ${h - 6} -190 ${h - 16} -150H${-h + 16}C${-h + 6} -190 ${-h - 8} -270 ${-h + 5} -330Z" fill="${p}"/><path d="M14 -330H${h - 5}C${h + 8} -270 ${h - 6} -190 ${h - 16} -150H22Z" fill="#070c1a" opacity=".28"/>`; return g;
    }
    const e = h - 11 - (F ? -7 : 0);
    g += shoe(-32, -1) + shoe(32, 1) + `<path d="M${-e} -334H8L-6 -190 -12 -22H-54C-58 -120 ${-e - 4} -240 ${-e} -334Z" fill="${p}"/><path d="M${e} -334H-8L6 -190 12 -22H54C58 -120 ${e + 4} -240 ${e} -334Z" fill="${d}"/><path d="M0 -300V-236" stroke="${dk(p, .5)}" stroke-width="3"/>`;
    if (c.tenue === 'tablier') g += `<path d="M${-e + 3} -326H${e - 3}L${e - 8} -206Q0 -194 ${-e + 8} -206Z" fill="${c.c2}"/><path d="M12 -326H${e - 3}L${e - 8} -206Q${e / 2} -199 20 -200Z" fill="#0a1430" opacity=".18"/>`;
    return g;
  }

  /* options : g / d = main [x,y] côté gauche / droit de l'image ; mg / md = forme de main ; og / od = accessoire [nom,{…}] ;
     look, blink, mouth, smile, brow, frown, tilt, breath, derriere ('g'|'d'|'gd') ; ombre:false ; mi:true = coupé à la taille */
  function perso(nom, o = {}) {
    const c = CAST[nom], id = 'p' + (++UID) + '_', w = c.carr, br = o.breath || 0, sh = c.f ? 14 : 17;
    const SL = c.tenue === 'tablier' ? .42 : c.tenue === 'wax' ? .5 : 1.62;       // longueur de manche (0-1 bras, 1-2 avant-bras)
    const slv = c.tenue === 'wax' ? `url(#${id}w)` : c.c1;
    const WG = [[-w + 6, -520 - br * 3], [w - 6, -520 - br * 3]], H = [o.g || [-w - 34, -300], o.d || [w + 34, -300]];
    const arm = i => {
      const sx = i ? 1 : -1, s = WG[i], l1 = 116, l2 = 104, [e, h] = elbow(s, H[i], sx, l1, l2), ang = o[i ? 'ad' : 'ag'] ?? Math.atan2(h[1] - e[1], h[0] - e[0]);
      const col = i ? dk(c.c1, .14) : c.c1, sk = i ? dk(c.peau, .1) : c.peau, k = c.f ? .92 : 1, A = 22 * k, E = 18 * k, P = 13 * k, sv = c.tenue === 'wax' ? slv : col; let g = '';
      const obj = o[i ? 'od' : 'og'], hk = o[i ? 'md' : 'mg'] || (obj ? 'prise' : 'repos');
      const dir = [Math.cos(ang), Math.sin(ang)], pm = [h[0] + dir[0] * 12, h[1] + dir[1] * 12];
      const HD = hand(hk, h, ang, (i ? -1 : 1) * (o[i ? 'pd' : 'pg'] ? -1 : 1), sk, (c.f ? .95 : 1.06)), flip = o[i ? 'fd' : 'fg'];
      g += limb(s, e, A, E, SL < 1 ? sk : sv) + limb(e, h, E, P, sk);
      if (SL < 1) { const q = lerp(s, e, SL); g += limb(s, q, A + 3, A + 2, sv); if (c.tenue === 'wax') { const q2 = lerp(s, e, SL + .02); g += limb(q2, lerp(s, e, SL + .06), A + 2, A + 2, G); } }
      else { const q = lerp(e, h, SL - 1 + .2); if (c.tenue !== 'gilet') g += limb(e, lerp(e, h, SL - 1 + .3), E, P + 3, c.c2); g += limb(e, q, E, P + 4, sv) + `<path d="M${f(e[0] - 7)} ${f(e[1] - 5)}q7 6 14 1" stroke="${dk(c.c1, .4)}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".6"/>`; }
      const OB = obj ? `<g transform="translate(${f(pm[0])},${f(pm[1])})${flip ? ' scale(-1,1)' : ''} translate(${(i ? -1 : 1) * (DEC[obj[0]] || 0)},0)">${OBJ[obj[0]](obj[1] || {})}</g>` : '';
      return g + OB + HD;
    };
    const B0 = o.derriere || '';
    let wax = '';
    if (c.tenue === 'wax' || c.cheveux === 'foulard') {
      const [a, b, d] = c.cheveux === 'foulard' ? [B, G, '#ffffff'] : [c.c1, G, N];
      wax = `<pattern id="${id}w" width="46" height="46" patternUnits="userSpaceOnUse" patternTransform="rotate(18)"><rect width="46" height="46" fill="${a}"/><circle cx="23" cy="23" r="15" fill="${b}"/><circle cx="23" cy="23" r="9.5" fill="${d}"/><circle cx="23" cy="23" r="4.5" fill="${a}"/><path d="M0 0l9 0-9 9zM46 0v9l-9-9zM0 46v-9l9 9zM46 46h-9l9-9z" fill="${b}"/></pattern>`;
    }
    let g = `<defs>${wax}</defs>`;
    if (o.ombre !== false && !o.mi) g += `<ellipse cx="6" cy="2" rx="${w + 42}" ry="15" fill="#0a1f43" opacity=".2"/>`;
    if (B0.includes('g')) g += arm(0); if (B0.includes('d')) g += arm(1);
    if (!o.mi) g += jambes(c);
    g += `<g transform="translate(0,${f(-br * 2)})">`;
    g += buste(c, id) + '</g>';
    // cou, puis col
    const ny = -br * 3; g += `<g transform="translate(0,${f(ny)})"><path d="M${-sh - 6} -576L${-sh - 9} -548Q0 -522 ${sh + 9} -548L${sh + 6} -586Z" fill="${dk(c.peau, .18)}"/>`;
    if (c.tenue === 'blazer' || c.tenue === 'costume') g += `<path d="M-27 -562 0 -530 -20 -510 -38 -548ZM27 -562 0 -530 20 -510 38 -548Z" fill="${c.c2}" stroke="#cfd9ea" stroke-width="2"/>`;
    if (c.tenue === 'gilet') g += `<path d="M-28 -560 0 -526 -22 -512 -38 -548ZM28 -560 0 -526 22 -512 38 -548Z" fill="${lt(c.c1, .25)}"/>`;
    if (c.tenue === 'tablier') g += `<path d="M-30 -552Q0 -520 30 -552" fill="none" stroke="${dk(c.c1, .25)}" stroke-width="7" stroke-linecap="round"/>`;
    g += '</g>';
    const tl = o.tilt || 0; g += `<g transform="translate(0,${f(-622 + ny)}) rotate(${f(tl)} 0 60)">${tete(c, o, id)}</g>`;
    if (!B0.includes('g')) g += arm(0); if (!B0.includes('d')) g += arm(1);
    return g;
  }

  // poses de base (mélangeables dans le film)
  const POSES = {
    repos: {}, bras_ouverts: { g: [-185, -400], mg: 'ouverte', d: [185, -400], md: 'ouverte' },
    presente_d: { d: [200, -470], md: 'ouverte', g: [-70, -330] }, presente_g: { g: [-200, -470], mg: 'ouverte', d: [70, -330] },
    montre_d: { d: [205, -560], md: 'point', g: [-96, -318] }, montre_g: { g: [-205, -560], mg: 'point', d: [96, -318] },
    salut: { d: [168, -640], md: 'ouverte', ad: -1.45, pd: 1, g: [-96, -318] }, pouce: { d: [132, -548], md: 'pouce', ad: 3.3, g: [-96, -318] },
    dossier: { g: [-52, -400], og: ['dossier', {}], d: [96, -318] }
  };
  root.PERSO = { perso, CAST, POSES, OBJ, mix, dk, lt, limb, C: { B, N, G, G3, R, W } };
  if (typeof module !== 'undefined') module.exports = root.PERSO;
})(typeof window !== 'undefined' ? window : globalThis);
