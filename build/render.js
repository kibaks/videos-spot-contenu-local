// usage: node render.js <cut> <fmt> <out.mp4|stills> [times...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const [,, cut, fmt, out, ...times] = process.argv;
const FPS = 25;
const SZ = {'16x9':[1920,1080],'9x16':[1080,1920],'1x1':[1080,1080]}[fmt];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: SZ[0], height: SZ[1] } });
  p.on('pageerror', e => console.error('PAGEERR', e.message));
  await p.goto(`http://localhost:8765/build/spot.html?cut=${cut}&fmt=${fmt}&lang=${process.env.SPOT_LANG||'fr'}${process.env.SPOT_TEL?'&tel=1':''}`);
  await p.waitForFunction('window.READY===true');
  await p.waitForTimeout(300);
  const dur = await p.evaluate('window.DURATION');
  const stage = await p.$('#stage');
  if (out === 'stills') {
    for (const t of times) { await p.evaluate(t => seek(+t), t); await stage.screenshot({ path: `/tmp/st_${process.env.SPOT_TEL?'tel_':''}${process.env.SPOT_LANG||'fr'}_${cut}_${fmt}_${t}.jpg`, type:'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const ff = spawn('ffmpeg', ['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-',
    '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r',String(FPS),'-movflags','+faststart', out], { stdio: ['pipe','inherit','inherit'] });
  const N = Math.round((+process.env.FIN || dur) * FPS);   // DEBUT et FIN : refaire seulement un passage
  for (let i = Math.round((+process.env.DEBUT || 0) * FPS); i < N; i++) {
    await p.evaluate(t => seek(t), i / FPS);
    const buf = await stage.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 250 === 0) console.log(cut, fmt, i, '/', N);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await b.close(); console.log('done', out);
})();
