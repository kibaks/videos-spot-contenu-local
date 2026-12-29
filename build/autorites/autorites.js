// Bloc des trois autorités : TOUJOURS ensemble, dans l'ordre protocolaire. Source unique pour toutes les affiches et présentations.
// AUTORITES(taille, { fonce, u }) : taille = diamètre d'un médaillon (px, ou toute unité CSS via u). Largeur ≈ 5,5 × taille, hauteur ≈ 1,55 × taille.
// Les photos officielles sont seulement cadrées, jamais retouchées : [fichier, largeur/hauteur, centre du visage x, y, hauteur du visage, fonction].
(() => {
  const base = new URL('../../assets/officiel/', document.currentScript.src).href;
  const A = [['president.jpg', 860 / 934, .515, .215, .215, 'Président de la<br>République'], ['premiere_ministre.jpg', 860 / 934, .504, .275, .345, 'Première<br>Ministre'], ['ministre.jpg', 375 / 533, .566, .512, .215, 'Ministre de<br>l’Entrepreneuriat']];
  window.AUTORITES = (d, { fonce = false, u = 'px' } = {}) => `<div class="autorites" style="position:relative;display:flex;font-size:${d}${u};line-height:1;flex:none">
<i style="position:absolute;left:.9em;right:.9em;top:.48em;height:.04em;background:#f2bd35"></i>${A.map(([f, r, x, y, v, t]) => { const h = .56 / v; return `<div style="width:1.83em;position:relative">
<div style="width:1em;height:1em;margin:0 auto;border-radius:50%;overflow:hidden;position:relative;background:#1d4d93;box-shadow:0 0 0 .045em #f2bd35"><img src="${base}${f}" style="position:absolute;max-width:none;height:${h}em;width:${h * r}em;left:${.5 - x * h * r}em;top:${.47 - y * h}em"></div>
<div style="font-family:P,Poppins,sans-serif;font-weight:600;font-size:.192em;line-height:1.22;text-align:center;margin-top:.55em;color:${fonce ? '#fff' : '#0f2c5c'};white-space:nowrap">${t}</div></div>`; }).join('')}</div>`;
})();
