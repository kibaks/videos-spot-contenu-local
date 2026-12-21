const fs=require('fs');
const s=fs.readFileSync('spot.html','utf8');
const m=s.match(/const CUTS = (\{[\s\S]*?\n\});/);
const CUTS=eval('('+m[1]+')');
const ts=x=>{const ms=Math.round(x*1000);const h=Math.floor(ms/3600000),mi=Math.floor(ms/60000)%60,se=Math.floor(ms/1000)%60,r=ms%1000;return `${String(h).padStart(2,'0')}:${String(mi).padStart(2,'0')}:${String(se).padStart(2,'0')},${String(r).padStart(3,'0')}`};
for(const [k,c] of Object.entries(CUTS)){
  const out=c.subs.map((x,i)=>`${i+1}\n${ts(x[0])} --> ${ts(x[1])}\n${x[2]}\n`).join('\n');
  fs.writeFileSync(`../livrables/sous-titres/${k}_fr.srt`, out);
  fs.writeFileSync(`../livrables/sous-titres/${k}_texte_voix_off.txt`, c.subs.map(x=>x[2]).join('\n\n')+'\n');
  console.log(k, c.subs.map(x=>x[2]).join(' ').split(/\s+/).length,'mots');
}
