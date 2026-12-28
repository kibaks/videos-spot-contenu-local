const fs=require('fs'); const s=fs.readFileSync('spot.html','utf8');
const TX=eval('('+s.match(/const TX = (\{[\s\S]*?\n\});/)[1]+')');
for (const m of s.matchAll(/^TX\.(\w+)=(\{.*\});$/gm)) TX[m[1]]=eval('('+m[2]+')');
delete TX.regulateurs; delete TX.fin;
const CUTS=eval('('+s.match(/const CUTS = (\{[\s\S]*?\n\});/)[1]+')');
const subs={}; for(const [k,c] of Object.entries(CUTS)) subs[k]=c.subs.map(x=>x[2]);
const ui={
 tag:'Contenu local · Loi n° 26/018',
 badges:['Mines','Agriculture','Énergie','Forêts','Talents'],
 doc:['RÉPUBLIQUE DÉMOCRATIQUE','DU CONGO','LOI N° 26/018','du 30 juin 2026','sur le contenu local'],
 pil:['Entreprises congolaises','Compétences nationales','Production locale','Emplois','Transfert de technologies'],
 aut:{h1:'Commande publique',h2:'Secteur public',req:'EXIGENCES DU CONTENU LOCAL',items:['Entreprises congolaises','Emplois et compétences locales','Biens et services locaux']},
 part:{a:['Entreprises','nationales'],b:['Entreprises','étrangères'],label:'Valeur créée en RDC'},
 cal:{month:'JANVIER',ord:'er'},
 reg:{pub:'Secteur public',pubScope:'Marchés publics, partenariats public-privé, conventions et tout projet du secteur public',pubFull:'Autorité de Régulation<br>des Marchés Publics',priv:'Secteur privé',privScope:'Tout ce qui relève du secteur privé',privFull:'Autorité de Régulation de la<br>Sous-traitance dans le secteur Privé'},
 fin:{s1:'Le contenu local',s2:'nos <span class="r">talents</span>, nos <span class="r">entreprises</span>, notre <span class="r">avenir</span>.',msg:'Un message de l’Autorité de Régulation des Marchés Publics'},
 draft:''
};
fs.writeFileSync('i18n/fr.json',JSON.stringify({lang:'fr',name:'Français',ui,tx:TX,subs},null,1));
console.log(Object.keys(TX).join(','), Object.entries(subs).map(([k,v])=>k+':'+v.length).join(' '));
