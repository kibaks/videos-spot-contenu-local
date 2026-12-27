// Personnages générés (illustrations IA de personnes fictives, assets/pedago/*.webp) et leur jeu : tête, paupières, lèvres, respiration.
// Repères en unités du dessin d'origine (1024 de haut) : cx = axe du corps, men = menton, hw = demi-largeur de tête, y = yeux [x, y], b = bouche [x, y, demi-largeur].
(function () {
  const F = {
    kalala_montre: { w: 493, cx: 221, men: 268, hw: 90, y: [[185, 160], [244.5, 154]], r: [12.5, 6.5], b: [221, 219.5, 29], v: -3 },
    kalala_doigt: { w: 512, cx: 250, men: 269, hw: 90, y: [[223, 155.5], [282, 162]], r: [12.5, 6.5], b: [251, 214, 27], v: 4 },
    kalala_ouvert: { w: 505, cx: 245, men: 271, hw: 90, y: [[216, 161], [275, 161]], r: [12.5, 6.5], b: [245.5, 221.5, 23], v: 0 },
    mputu_pouce: { w: 485, cx: 236, men: 289, hw: 124, y: [[209, 185], [267, 195.6]], r: [16, 9] },
    mputu_montre: { w: 657, cx: 222, men: 287, hw: 122, y: [[191.4, 193], [250, 185.5]], r: [16, 9] },
    mputu_panier: { w: 459, cx: 224, men: 289, hw: 122, y: [[196, 185.5], [254.5, 196]], r: [16, 9] },
    luzolo_montre: { w: 774, cx: 278, men: 286, hw: 96, y: [[249, 185], [314, 192]], r: [17, 10] },
    luzolo_doigt: { w: 590, cx: 281, men: 286, hw: 96, y: [[251, 186], [318, 193]], r: [17, 10] },
    lokwa_salut: { w: 661, cx: 346, men: 284, hw: 112, y: [[308, 176], [371, 168.7]], r: [14.5, 8] },
    lokwa_pouce: { w: 649, cx: 321, men: 284, hw: 112, y: [[283, 175.7], [349, 171]], r: [14.5, 8] },
    bahati_tablette: { w: 587, cx: 311, men: 263, hw: 94, y: [[286, 144.5], [348.5, 148.6]], r: [15, 7.5] },
    bahati_montre: { w: 882, cx: 294, men: 278, hw: 94, y: [[264, 160], [327, 163.6]], r: [15, 7.5] },
    kavira_pose: { w: 485, cx: 254, men: 296, hw: 108, y: [[221, 187], [284, 186]], r: [16, 8.5] },
    kasongo_pose: { w: 479, cx: 240, men: 267, hw: 92, y: [[206, 151], [272, 154]], r: [15, 8] },
    kisembo_pose: { w: 436, cx: 188, men: 291, hw: 86, y: [[163, 183.5], [224, 191]], r: [15.5, 9] }
  };
  const base = '../../assets/pedago/', src = k => `${base}${k}.webp`, K = 2, P = {};
  const toile = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
  async function charge(noms = Object.keys(F)) {
    for (const k of noms) {
      const m = F[k], im = new Image(); im.src = src(k); await im.decode(); const W = im.width, H = im.height, yo = (m.y[0][1] + m.y[1][1]) / 2;
      // masque de la tête : large au-dessus des yeux, en ellipse jusqu'au menton
      const masque = (dx, bas, flou) => { const [c, x] = toile(W, H); x.filter = `blur(${flou * K}px)`; x.fillStyle = '#000'; x.beginPath(); x.moveTo((m.cx - m.hw - dx) * K, -40); x.lineTo((m.cx + m.hw + dx) * K, -40); x.lineTo((m.cx + m.hw + dx) * K, (yo + 12) * K); x.ellipse(m.cx * K, (yo + 12) * K, (m.hw + dx) * K, (bas - yo - 12) * K, 0, 0, Math.PI); x.closePath(); x.fill(); return c; };
      const [tete, a] = toile(W, H); a.drawImage(im, 0, 0); a.globalCompositeOperation = 'destination-in'; a.drawImage(masque(0, m.men + 7, 1.6), 0, 0);
      const [corps, b] = toile(W, H); b.drawImage(im, 0, 0); b.globalCompositeOperation = 'destination-out'; const [tr, t] = toile(W, H); t.drawImage(masque(8, m.men + 40, 1), 0, 0); t.globalCompositeOperation = 'destination-out';
      const g = t.createLinearGradient(0, (m.men - 74) * K, 0, (m.men - 52) * K); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, '#000'); t.fillStyle = g; t.fillRect(0, 0, W, H); b.drawImage(tr, 0, 0);
      const px = (x, y) => { const d = a.getImageData(Math.round(x * K) - 2, Math.round(y * K) - 1, 5, 3).data; let s = [0, 0, 0]; for (let i = 0; i < 15; i++) for (let j = 0; j < 3; j++) s[j] += d[i * 4 + j] / 15; return s; };
      const o = { m, tete, corps, W, H, lid: m.y.map(e => px(e[0], e[1] - m.r[1] - 2.5)) };
      if (m.b) { // mâchoire mobile : de la commissure au menton, bords fondus
        const [bx, by, r] = m.b, [c, x] = toile(W, H); x.drawImage(im, 0, 0); x.globalCompositeOperation = 'destination-in'; const [q, z] = toile(W, H); z.filter = `blur(${3.5 * K}px)`; z.beginPath(); z.moveTo((bx - r - 12) * K, (by - 14) * K); z.lineTo((bx + r + 12) * K, (by - 14) * K); z.quadraticCurveTo((bx + r + 14) * K, (m.men - 4) * K, bx * K, (m.men + 4) * K); z.quadraticCurveTo((bx - r - 14) * K, (m.men - 4) * K, (bx - r - 12) * K, (by - 14) * K); z.fill(); x.drawImage(q, 0, 0);
        x.globalCompositeOperation = 'destination-out'; x.beginPath(); levre(x, m, 0); x.lineTo((bx + r + 40) * K, (by - 40) * K); x.lineTo((bx - r - 40) * K, (by - 40) * K); x.closePath(); x.fill(); o.machoire = c;
      }
      P[k] = o;
    }
  }
  // ligne des lèvres (gauche → droite), creusée au centre selon le sourire
  function levre(x, m, d) { const [bx, by, r] = m.b, v = m.v || 0, cr = m.cr || 0; x.moveTo((bx - r - 40) * K, (by - 8 - v) * K); x.lineTo((bx - r) * K, (by - 4 - v / 1.5) * K); x.quadraticCurveTo(bx * K, (by + 4 + d) * K, (bx + r) * K, (by - 4 + v / 1.5) * K); x.lineTo((bx + r + 40) * K, (by - 8 + v) * K); }
  // dessine : (x, bas) = axe du corps et bord inférieur ; h = hauteur de l'image ; o : tilt (degrés), blink, mouth (0–1), alpha, sway
  function dessine(ctx, k, x, bas, h, o = {}) {
    const p = P[k]; if (!p) return; const m = p.m, s = h / p.H, [tmp, c] = dessine.t || (dessine.t = toile(1800, 2100)); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 1800, 2100);
    c.drawImage(p.corps, 0, 0); c.save(); c.translate(m.cx * K, (m.men + 6) * K); c.rotate((o.tilt || 0) * Math.PI / 180); c.translate(-m.cx * K, -(m.men + 6) * K + (o.dy || 0) * K); c.drawImage(p.tete, 0, 0);
    const bl = o.blink || 0; if (bl > .05) m.y.forEach((e, i) => { const [ex, ey] = e, [rx, ry] = m.r, an = Math.atan2(m.y[1][1] - m.y[0][1], m.y[1][0] - m.y[0][0]), l = p.lid[i]; c.save(); c.translate(ex * K, ey * K); c.rotate(an); c.beginPath(); c.ellipse(0, 0, rx * K, ry * K, 0, 0, 7); c.clip(); c.fillStyle = `rgb(${l.map(v => Math.round(v * .93))})`; const yb = (-ry + 2 * ry * bl * .92) * K; c.beginPath(); c.moveTo(-rx * K, -ry * K); c.lineTo(rx * K, -ry * K); c.lineTo(rx * K, yb - 3 * K); c.quadraticCurveTo(0, yb + 3 * K, -rx * K, yb - 3 * K); c.fill(); c.strokeStyle = '#1a100c'; c.lineWidth = 2.2 * K; c.beginPath(); c.moveTo(-rx * K, yb - 3 * K); c.quadraticCurveTo(0, yb + 3 * K, rx * K, yb - 3 * K); c.stroke(); c.restore(); });
    const mo = o.mouth || 0; if (p.machoire && mo > .06) { const d = mo * ({ kalala_montre: 9.5, kalala_doigt: 5 }[k] || 3.2), [bx, by, r] = m.b, v = m.v || 0;
      c.fillStyle = '#3a0f10'; const q = k === 'kalala_montre' ? 1 : .74; c.beginPath(); c.moveTo((bx - r * q) * K, (by - 4 * q * q - v / 1.5 * q) * K); c.quadraticCurveTo(bx * K, (by + 4) * K, (bx + r * q) * K, (by - 4 * q * q + v / 1.5 * q) * K); c.quadraticCurveTo(bx * K, (by + 4 + d * 2.2) * K, (bx - r * q) * K, (by - 4 * q * q - v / 1.5 * q) * K); c.fill();
      c.save(); c.beginPath(); c.rect(0, 0, 1800, 2100); c.drawImage(p.machoire, 0, d * K); c.restore(); }
    c.restore();
    ctx.save(); ctx.globalAlpha = o.alpha ?? 1; ctx.translate(x, bas); ctx.rotate((o.sway || 0) * Math.PI / 180); ctx.scale(1, 1 + (o.breath || 0) * .0045); if (o.ombre !== 0) { ctx.shadowColor = 'rgba(8,20,48,.34)'; ctx.shadowBlur = 26; ctx.shadowOffsetY = 8; ctx.shadowOffsetX = 5; }
    ctx.drawImage(tmp, 0, 0, p.W, p.H, -m.cx * K * s, -h, p.W * s, h); ctx.restore();
  }
  // image fixe pour les affiches (SVG)
  const fixe = (k, x, bas, h, o = {}) => { const m = F[k], s = h / 1024; return `<image href="${src(k)}" x="${(x - m.cx * s).toFixed(1)}" y="${(bas - h).toFixed(1)}" width="${(m.w * s).toFixed(1)}" height="${h}"${o.ombre === 0 ? '' : ' style="filter:drop-shadow(5px 8px 9px rgba(8,20,48,.32))"'}/>`; };
  window.FIG = { F, charge, dessine, fixe, src };
})();
