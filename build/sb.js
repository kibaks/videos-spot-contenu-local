const { chromium } = require('playwright');
const rows=require('./dossier/rows.json');
(async()=>{
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1920,height:1080}});
  await p.goto('http://localhost:8765/build/spot.html?cut=main90&fmt=16x9'); await p.waitForFunction('window.READY===true');
  for(const [k,t] of rows){ await p.evaluate(t=>seek(t),t); await p.screenshot({path:`dossier/sb/${k}.jpg`,type:'jpeg',quality:82}); }
  await p.goto('http://localhost:8765/build/dossier/dossier.html'); await p.waitForTimeout(800);
  await p.pdf({path:'../livrables/Dossier_production_spot_contenu_local_ARMP.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
  await b.close();
})();
