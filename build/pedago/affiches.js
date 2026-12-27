// node affiches.js [dossier] [apercu] — affiches A2 : PDF vectoriel + JPG (serveur web à la racine du dépôt, port 8765)
const { chromium } = require('playwright'), out = process.argv[2] || '../../livrables/pedagogie/affiches', ap = process.argv[3] === 'apercu', only = process.argv.slice(4), LG = process.env.LG || '';
(async () => {
  const b = await chromium.launch(), url = p => `http://localhost:8765/build/pedago/affiches.html?p=${p}${LG ? '&lang=' + LG : ''}`;
  const p0 = await b.newPage(); await p0.goto(url('')); await p0.waitForFunction('window.READY'); const ids = (await p0.evaluate('IDS')).filter(i => !only.length || only.includes(i));
  await Promise.all(ids.map(async (id, i) => {
    const p = await b.newPage({ viewport: { width: 1000, height: 1414 }, deviceScaleFactor: ap ? 1 : 2.4 }); p.on('pageerror', e => console.error(id, e.message));
    await p.goto(url(id)); await p.waitForFunction('window.READY'); await p.waitForTimeout(200);
    const f = `${out}/affiche_pedago_${id}${LG ? '_' + LG : ''}`; await p.screenshot({ path: f + '.jpg', type: 'jpeg', quality: 92 });
    if (!ap) { await p.addStyleTag({ content: '@page{size:420mm 594mm;margin:0}body{zoom:1.5874}html,body{width:1000px;height:1414px;overflow:hidden}' }); await p.pdf({ path: f + '.pdf', width: '420mm', height: '594mm', printBackground: true, pageRanges: '1' }); }
    await p.close();
  })); await b.close(); console.log(ids.join(' '));
})();
