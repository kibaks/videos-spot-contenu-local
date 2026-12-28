// node rendu.js <montage> <16x9|9x16|4x3> <sortie.mp4 | images dossier t1 t2 … | reperes sortie.json>   (serveur web à la racine, port 8765)
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs');
const [, , cut, fmt, out, ...a] = process.argv, FPS = 25, [W, H] = { '9x16': [1080, 1920], '4x3': [1440, 1080] }[fmt] || [1920, 1080];
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H } }); p.on('pageerror', e => console.error('ERREUR', e.message));
  await p.goto(`http://localhost:8765/build/pedago/film.html?cut=${cut}&fmt=${fmt}${process.env.LG ? '&lang=' + process.env.LG : ''}${process.env.V3 ? '&v=3' : ''}`); await p.waitForFunction('window.READY', null, { timeout: 30000 });
  const m = await p.evaluate('MANQUE'); if (m.length) console.log('mots non trouvés :', m.join(' '));
  const st = await p.$('#stage'), dur = await p.evaluate('DURATION');
  if (out === 'images') { const sc = await p.evaluate('SCENES'); const ts = a.length > 1 ? a.slice(1).map(Number) : sc.map((s, i) => (sc[i + 1] ? sc[i + 1].t0 : dur) - .55); for (const t of ts) { await p.evaluate(t => seek(t), t); await p.waitForTimeout(40); await st.screenshot({ path: `${a[0]}/${cut}_${fmt}_${t.toFixed(1).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 85 }); } }
  else if (out === 'reperes') fs.writeFileSync(a[0], JSON.stringify(await p.evaluate('reperes()')));
  else {
    const [d, f] = a.length ? a.map(Number) : [0, dur], ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', FPS, out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = Math.round(d * FPS); i < Math.round(f * FPS); i++) { await p.evaluate(t => seek(t), i / FPS); const s = await st.screenshot({ type: 'jpeg', quality: 93 }); if (!ff.stdin.write(s)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 250 === 0) console.log(cut, fmt, i, '/', Math.round(f * FPS)); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('fait', out);
  }
  await b.close();
})();
