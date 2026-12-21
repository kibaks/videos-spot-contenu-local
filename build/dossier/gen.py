import html, json, re
subs = {}
src=open('../spot.html',encoding='utf8').read()
rows = [
 ('00:00–00:06','potentiel',4.5,'Potentiel national','Carte de la RDC tracée en or ; 14 villes de différentes provinces s’allument (Kinshasa, Lubumbashi, Goma, Kisangani, Mbuji-Mayi…) ; pictos Mines, Agriculture, Énergie, Forêts, Talents.','RÉPUBLIQUE DÉMOCRATIQUE DU CONGO — Un pays riche de ses ressources, de ses talents et de ses entreprises.','Nappe d’ouverture, arpèges piano'),
 ('00:06–00:13','ambition',10.5,'Ambition','Même carte, zoom lent ; pulsations sur les villes.','NOTRE AMBITION — Transformer cette richesse en emplois, en opportunités et en prospérité.','Entrée basse + whoosh'),
 ('00:13–00:20','loi',17.5,'La réforme','Document officiel « Loi n° 26/018 du 30 juin 2026 sur le contenu local » ; l’emblème ARMP tombe comme un sceau.','UNE RÉFORME STRUCTURANTE — Produire localement, employer localement et créer davantage de valeur en RDC (Axe 1).','Entrée rythmique'),
 ('00:20–00:29','piliers',28,'Le contenu local, c’est…','5 cartes animées : Entreprises congolaises · Compétences nationales · Production locale · Emplois · Transfert de technologies, synchronisées avec la voix off.','Promouvoir, valoriser, encourager, créer, transférer.','Accent à chaque carte'),
 ('00:29–00:34','commande',32.5,'Commande publique','Infrastructures dessinées au trait (immeubles, grue, pont).','COMMANDE PUBLIQUE — Un véritable moteur de développement économique (Axe 3).','Whoosh'),
 ('00:34–00:42','entrepreneurs',41,'Opportunités PME','Histogramme montant + flèche de croissance ; 3 étapes cochées.','ENTREPRENEURS CONGOLAIS — 01 Formalisez · 02 Développez · 03 Renforcez (Axe 2).','Coches synchronisées'),
 ('00:42–00:47','autorites',46.5,'Autorités contractantes','Dossier « Commande publique — Marchés publics · PPP » ; exigences du contenu local cochées.','AUTORITÉS CONTRACTANTES — Intégrez les exigences du contenu local dans la commande publique.',''),
 ('00:47–00:53','partenariats',52,'Partenariats','Deux cercles « Entreprises nationales » / « Entreprises étrangères » qui se rejoignent : « Valeur créée en RDC » (aucune opposition, conformément au § V du TDR).','Respectez vos obligations, développez des partenariats durables.',''),
 ('00:53–00:60','investisseurs',58.5,'Investissements','Courbe de croissance dorée, globe, jeune pousse.','INVESTISSEURS — Investir au Congo, c’est aussi grandir avec le Congo (Axe 5).',''),
 ('01:00–01:05','date',64.5,'Entrée en vigueur','Calendrier « 1er janvier 2027 » qui bascule, rayons dorés.','ENTRÉE EN VIGUEUR — Préparons-nous à faire de cette réforme une réalité.','Montée'),
 ('01:05–01:12','regulateurs',71.5,'Les régulateurs','Écran partagé : Secteur public (ARMP, logo officiel) / Secteur privé (ARSP, nom complet).','SECTEUR PUBLIC : ARMP — SECTEUR PRIVÉ : ARSP (Axe 7).',''),
 ('01:12–01:18','ensemble',77.3,'Ensemble','La carte se couvre d’un réseau reliant les provinces.','Construisons une économie congolaise — Plus forte · Plus inclusive · Plus compétitive.','Montée finale'),
 ('01:18–01:22','slogan',81.5,'Slogan','Slogan en Cinzel, ruban or (rappel du ruban de l’emblème).','LE CONTENU LOCAL — nos talents, nos entreprises, notre avenir.',''),
 ('01:22–01:30','signature',88,'Signature','Logo ARMP complet, « Un message de l’Autorité de Régulation des Marchés Publics », www.armp.cd.','Signature institutionnelle','Impact + accord final'),
]
m=re.search(r"main90:\{dur:90, scenes:\[[\s\S]*?subs:\[([\s\S]*?)\n \]\}",src)
vo=re.findall(r"\[([\d.]+),([\d.]+),'(.*?)'\]",m.group(1))
def tc(x):
    x=float(x); return f"{int(x//60):02d}:{x%60:04.1f}"
H=[]
H.append(open('style.css').read() if False else '')
sb=''.join(f"""<tr><td class="tc">{r[0]}</td><td><img src="sb/{r[1]}.jpg"></td><td><b>{r[3]}</b><br>{html.escape(r[4])}</td><td>{html.escape(r[5])}</td><td class="sm">{r[6]}</td></tr>""" for r in rows)
vot=''.join(f"<tr><td class='tc'>{tc(a)} → {tc(b)}</td><td>{html.escape(t)}</td></tr>" for a,b,t in vo)
open('rows.json','w').write(json.dumps([[r[1],r[2]] for r in rows]))
tpl=open('tpl.html',encoding='utf8').read()
open('dossier.html','w',encoding='utf8').write(tpl.replace('{{SB}}',sb).replace('{{VO}}',vot))
