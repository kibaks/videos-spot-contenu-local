# Dossier de production (version 2). Textes et temps lus dans ../i18n/fr.json, images tirées des vidéos livrées.
#   python3 gen.py && node sb.js     (serveur « python3 -m http.server 8765 » à la racine du dépôt)
import html, json, os, subprocess
F = json.load(open('../i18n/fr.json', encoding='utf8')); V = '../../livrables'
H = f'{V}/videos_histoire/ARMP_ContenuLocal_histoire_Mputu_16x9.mp4'; M = f'{V}/videos_explicatifs/ARMP_ContenuLocal_explicatif_main90_16x9.mp4'
VIS = ('La vision', 'Portrait du Chef de l’État en grand, puis de la Première Ministre et référence de la Loi, chacun au moment où la voix les nomme. Photos officielles, non retouchées.', 'SOUS LA VISION DU PRÉSIDENT DE LA RÉPUBLIQUE, CHEF DE L’ÉTAT — Loi n° 26/018 du 30 juin 2026 sur le Contenu local')
INV = ('Investisseurs', 'Courbe de croissance dorée, globe, jeune pousse.', 'INVESTISSEURS — Contribuez à l’émergence des PME congolaises.')
DAT = ('Entrée en vigueur', 'Calendrier « 30 décembre 2026 » qui bascule, rayons dorés.', 'ENTRÉE EN VIGUEUR — À compter du 30 décembre 2026')
COO = ('Coordination technique et régulation', 'Portrait et logo du Ministère, puis deux cartes : ARMP (secteur public) et ARSP (secteur privé).', 'SOUS LA COORDINATION TECHNIQUE — Ministre de l’Entrepreneuriat et du Développement des Petites et Moyennes Entreprises')
FIN = ('Devise et signature', 'Devise en Cinzel et Poppins, ruban or ; puis logo officiel de l’ARMP, site et coordonnées.', 'LE CONTENU LOCAL — Pour l’émergence de la classe moyenne, créons des champions locaux. armp-rdc.cd · armpdg@armp-rdc.cd · +243 891 350 000')
# une entrée par scène du montage : (titre, action, texte à l'écran, seconde de l'image)
MAIN = [
 ('Potentiel national', 'Carte de la RDC tracée en or ; les villes s’allument.', 'Un pays riche de ses ressources, de ses talents et de ses entreprises.', 4),
 ('Ambition', 'Même carte, zoom lent ; pulsations sur les villes.', 'NOTRE AMBITION — Transformer cette richesse en emplois, en opportunités et en prospérité.', 8.5),
 (*VIS, 25),
 ('Le Contenu local, c’est…', 'Cinq cartes : entreprises congolaises, compétences nationales, production locale, emplois, transfert de technologies.', 'Promouvoir, valoriser, encourager, créer, transférer.', 34.2),
 ('Entrepreneurs', 'Histogramme montant et flèche de croissance ; trois étapes cochées.', 'De nouvelles opportunités s’offrent à vous.', 41.3),
 ('Autorités contractantes', 'Dossier « Commande publique » ; exigences du Contenu local cochées.', 'Intégrez les exigences du Contenu local dans la commande publique.', 45.7),
 ('Partenariats', 'Deux cercles, entreprises nationales et étrangères, qui se rejoignent : « Valeur créée en RDC ».', 'Respectez vos obligations, développez des partenariats durables.', 51.3),
 (*INV, 56.5), (*DAT, 62), (*COO, 74.8),
 ('Ensemble', 'La carte se couvre d’un réseau qui relie les provinces.', 'Construisons une économie congolaise — Plus forte · Plus inclusive · Plus compétitive.', 80),
 (*FIN, 89)]
STORY = [
 ('Kinshasa au matin', 'Gare centrale, puis immeuble Sozacom.', 'Des talents qui se lèvent chaque matin', 2),
 ('Mputu, menuisière', 'Mputu ouvre son atelier et accueille ses apprentis.', 'Un atelier, des apprentis, des pupitres', 7),
 ('Son ambition', 'Travail du bois à l’atelier.', 'Créer des emplois et équiper les écoles', 12),
 (*VIS, 30),
 ('L’espoir', 'Mputu apprend la nouvelle à la radio.', 'Le Contenu local, une chance pour Mputu', 34),
 ('Se formaliser', 'Mputu dépose son dossier.', 'Se formaliser pour saisir les opportunités', 38),
 ('Commande publique', 'Immeubles et grue dessinés au trait.', 'Les autorités contractantes intègrent le Contenu local', 43),
 ('Partenariats', 'Deux cercles qui se rejoignent.', 'Des partenariats durables', 49.5),
 (*INV, 55.5), (*DAT, 61.5), (*COO, 74.5),
 ('À l’école', 'Mputu devant une classe équipée de pupitres.', 'Faisons grandir nos talents et nos entreprises', 78),
 (*FIN, 89)]
tc = lambda x: f'{int(x // 60):02d}:{int(round(x)) % 60:02d}'; tcd = lambda x: f'{int(x // 60):02d}:{x % 60:04.1f}'
def sb(cut, rows, vid, p):
    T = F['scenetimes'][cut] + [F['durs'][cut]]; assert len(rows) == len(T) - 1, (cut, len(rows), len(T)); o = ''
    for i, (t, a, e, s) in enumerate(rows):
        assert T[i] < s < T[i + 1], (cut, t, s); j = f'sb/{p}{i:02d}.jpg'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(s), '-i', vid, '-frames:v', '1', '-vf', 'scale=960:-1', '-q:v', '4', j], check=True)
        o += f'<tr><td class="tc">{tc(T[i])}–{tc(T[i+1])}</td><td><img src="{j}"></td><td><b>{html.escape(t)}</b><br>{html.escape(a)}</td><td>{html.escape(e)}</td></tr>'
    return o
vo = lambda c: ''.join(f"<tr><td class='tc'>{tcd(a)} → {tcd(b)}</td><td>{html.escape(t)}</td></tr>" for (a, b), t in zip(F['subtimes'][c], F['subs_vo'][c]))
R = {'{{SB}}': sb('main90', MAIN, M, 'm'), '{{SBH}}': sb('story90', STORY, H, 'h'), '{{VO}}': vo('main90'), '{{VOH}}': vo('story90'), '{{VO30}}': vo('tv30'), '{{VO15}}': vo('caps15')}
t = open('tpl.html', encoding='utf8').read()
for k, v in R.items(): assert k in t, k; t = t.replace(k, v)
open('dossier.html', 'w', encoding='utf8').write(t)
