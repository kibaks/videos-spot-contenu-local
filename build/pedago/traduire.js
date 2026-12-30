// ?lang=ln|kg|lu : remplace chaque texte français de l'affiche par sa traduction (affiches_langues.json), puis ajuste les tailles. &final=1 : sans la mention « traduction à valider ».
window.TRADUIRE = async () => {
  const q = new URLSearchParams(location.search), l = q.get('lang'); if (!l) return; document.documentElement.lang = { ln: 'ln', kg: 'ktu', lu: 'lua' }[l];
  const D = await (await fetch(new URL('affiches_langues.json', location.href))).json(), et = { ln: 'na', kg: 'ti', lu: 'ne' }[l], a = { ln: 'kino', kg: 'tii', lu: 'too ne ku' }[l], manque = [], w = document.createTreeWalker(document.getElementById('s'), NodeFilter.SHOW_TEXT), N = []; while (w.nextNode()) N.push(w.currentNode);
  for (const n of N) { const t = n.data.replace(/\u00a0/g, ' ').trim(); if (!t || n.parentElement.closest('.inst') || /^[\d\s.,%+]+$/.test(t) || /armp|@|^\+243|^Président de|^Première|^Ministre de|^(Paki|Selemani|Ketto|Ndongala|Lokwa|Kisembo|Kasongo)$/.test(t)) continue;
    let r = D[t]?.[l]; if (r === undefined && /^Articles? /.test(t)) r = t.replace(/^Articles?/, 'Article').replace(/ et /g, ` ${et} `).replace(/ à /g, ` ${a} `); if (r === undefined) { manque.push(t); continue; }
    n.data = (/^\s/.test(n.data) ? ' ' : '') + r.replace(/ %/g, '\u00a0%').replace(/\(art[^)]*\)/g, m => m.replace(/ /g, '\u00a0')) + (/\s$/.test(n.data) ? ' ' : ''); }
  if (!q.get('final')) { const p = document.querySelector('.pied .r')?.parentElement; if (p) p.insertAdjacentHTML('beforeend', '<div style="font-size:.78em;font-weight:600;color:#6b7280;line-height:1.3">Projet : traduction à valider</div>'); }
  // ajustements : une ligne qui dépasse est réduite, jamais coupée
  const fit = (e, max, min = .5) => { let f = parseFloat(getComputedStyle(e).fontSize), f0 = f; while (e.scrollWidth > max && f > f0 * min) e.style.fontSize = (f -= .5) + 'px'; };
  for (const e of document.querySelectorAll('.devise')) { const s = e.querySelector('span'); let f = parseFloat(getComputedStyle(e).fontSize); while (s.offsetWidth > e.clientWidth - 120 && f > 12) e.style.fontSize = (f -= .5) + 'px'; }
  for (const e of document.querySelectorAll('.lev div,.ia div,.hero h1')) fit(e, e.clientWidth);
  return manque;
};
