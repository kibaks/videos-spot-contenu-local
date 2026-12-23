// node build.js apercu|png|pdf [id…]   (serveur http sur 8765 à la racine du dépôt)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const mode=process.argv[2], OUT=process.env.OUT||path.join(__dirname,'../../livrables/visuels');
const D={affiche_patronage:['affiches',3508],affiche_opportunites:['affiches',3508],affiche_comprendre:['affiches',3508],panneau_6x3:['grand_format',4000],panneau_4x3:['grand_format',4000],sucette_120x176:['grand_format',3000],rollup_85x200:['grand_format',2550],banderole_5x1:['grand_format',5000],fond_scene_6x3:['grand_format',4000],affiche_startups:['affiches',3508],panneau_startups_6x3:['grand_format',4000],post_startups_1080x1350:['reseaux',1080],post_patronage_1080x1350:['reseaux',1080],post_opportunites_1080x1350:['reseaux',1080],story_1080x1920:['reseaux',1080]};
const ids=process.argv.slice(3).length?process.argv.slice(3):Object.keys(D);
(async()=>{const b=await chromium.launch();
 const one=async id=>{const [dir,px]=D[id], u=`http://localhost:8765/build/visuels/visuels.html?p=${id}${process.env.R?'&r='+process.env.R:''}`;
  if(mode==='pdf'){ if(dir==='reseaux')return; const p=await b.newPage(); p.on('pageerror',e=>console.log(id,'ERR',e.message)); await p.goto(u+'&b=5'); await p.waitForFunction('window.READY'); const [w,h]=await p.evaluate('window.SIZE');
    await p.pdf({path:`${OUT}/${dir}/${id}.pdf`,width:w+'px',height:h+'px',printBackground:true,pageRanges:'1'}); await p.close(); console.log(id,'pdf'); return; }
  const p0=await b.newPage(); p0.on('pageerror',e=>console.log(id,'ERR',e.message)); await p0.goto(u); await p0.waitForFunction('window.READY'); const [w,h]=await p0.evaluate('window.SIZE'); const er=await p0.evaluate('window.ERR'); if(er)console.log(id,'IMG',er); await p0.close();
  const W=mode==='apercu'?700:px; const c=await b.newContext({viewport:{width:Math.round(w),height:Math.round(h)},deviceScaleFactor:W/w}); const p=await c.newPage(); await p.goto(u); await p.waitForFunction('window.READY');
  const f=mode==='apercu'?`${OUT}/ap_${id}.jpg`:`${OUT}/${dir}/${id}.${dir==='reseaux'?'png':'jpg'}`; await p.locator('#sheet').screenshot(f.endsWith('jpg')?{path:f,type:'jpeg',quality:mode==='apercu'?85:92}:{path:f}); await c.close(); console.log(id,W);};
 const LOT=+(process.env.LOT||3); for(let i=0;i<ids.length;i+=LOT) await Promise.all(ids.slice(i,i+LOT).map(one));
 await b.close();})();
