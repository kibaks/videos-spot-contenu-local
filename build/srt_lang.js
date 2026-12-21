const fs=require('fs');
const s=fs.readFileSync('spot.html','utf8');
const CUTS=eval('('+s.match(/const CUTS = (\{[\s\S]*?\n\});/)[1]+')');
const ts=x=>{const ms=Math.round(x*1000);const h=Math.floor(ms/3600000),mi=Math.floor(ms/60000)%60,se=Math.floor(ms/1000)%60,r=ms%1000;return `${String(h).padStart(2,'0')}:${String(mi).padStart(2,'0')}:${String(se).padStart(2,'0')},${String(r).padStart(3,'0')}`};
for(const lg of ['ln','sw','lu','kg']){
  const L=JSON.parse(fs.readFileSync(`i18n/${lg}.json`)); const dir=`../livrables/langues/${L.name}/sous-titres`; fs.mkdirSync(dir,{recursive:true});
  for(const [k,c] of Object.entries(CUTS)){
    const sub=L.subs[k];
    fs.writeFileSync(`${dir}/${k}_${lg}.srt`, c.subs.map((x,i)=>`${i+1}\n${ts(x[0])} --> ${ts(x[1])}\n${sub[i]}\n`).join('\n'));
    fs.writeFileSync(`${dir}/${k}_${lg}_texte_voix_off.txt`, `${L.name} — PROJET DE TRADUCTION À FAIRE VALIDER PAR UN TRADUCTEUR NATIF\n\n`+c.subs.map((x,i)=>`[${ts(x[0])} → ${ts(x[1])}]\nFR : ${JSON.parse(fs.readFileSync('i18n/fr.json')).subs[k][i]}\n${lg.toUpperCase()} : ${sub[i]}`).join('\n\n')+'\n');
  }
}
console.log('ok');
