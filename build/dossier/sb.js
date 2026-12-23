// dossier.html -> PDF A4 (les images du storyboard sont extraites des vidéos par gen.py)
const { chromium } = require('playwright');
(async()=>{
  const b=await chromium.launch(); const p=await b.newPage();
  await p.goto('http://localhost:8765/build/dossier/dossier.html',{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
  const ko=await p.evaluate(()=>[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src)); if(ko.length) throw new Error('images manquantes : '+ko);
  await p.pdf({path:'../../livrables/Dossier_production_spot_contenu_local_ARMP.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
  await b.close();
})();
