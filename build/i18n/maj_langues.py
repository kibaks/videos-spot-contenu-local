"""Aligne ln/sw/lu/kg sur la version française actuelle (vision, coordination technique, 30 décembre 2026,
nouvelle devise, coordonnées de l'ARMP), puis régénère sous-titres, textes de voix off et tableau de validation.
  python3 maj_langues.py          textes de ce fichier -> json + livrables
  python3 maj_langues.py sorties  livrables seulement (après import des corrections des traducteurs)
PROJETS DE TRADUCTION — À FAIRE VALIDER PAR DES TRADUCTEURS NATIFS. Les titres officiels des autorités restent en français.
"""
import json, os, re, sys
import xlsx_io
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '../../livrables/langues')
h = lambda x: f'<span class="hl">{x}</span>'
r = lambda x: f'<span class="r">{x}</span>'
PR = 'Son Excellence Monsieur le Président de la République, Chef de l’État'
PM = 'Son Excellence Madame la Première Ministre, Chef du Gouvernement'
MIN = 'Son Excellence Monsieur le Ministre de l’Entrepreneuriat'
MIN2 = 'et du Développement des Petites et Moyennes Entreprises,'
T = {}
T['ln'] = dict(date='30 sánzá ya zomi na mibale 2026', mois='ZOMI NA MIBALE', des='Kobanda', juin='ya 30 sánzá ya motóbá 2026', na='na ntina na Contenu local', loi='Mobeko n° 26/018',
  vision='Na makanisi ya', coord='Na boyangeli ya tekiniki', inv=f'Bosalisa {h("PME ya Kongo")} na kokola.',
  dev=('Mpo ete classe moyenne ekola, tokela bachampions ya mboka.', f'Mpo ete {r("classe moyenne")} ekola,<br>tokela {r("bachampions ya mboka")}.'),
  # texte resserré pour tenir dans 90, 30 et 15 s : identique à ce que dit la voix lingala (tts/vo_ln.py)
  main90=['Kongo etondi na bozwi, na mayele mpe na bakompanyi ya makasi.',
   'Bozwi oyo esengeli kopesa misala mpe bolamu na biso nyonso.',
   f'Na makanisi ya {PR},', f'oyo ekokisami na {PM},',
   'Kongo ezwi Mobeko n° 26/018 ya 30 sánzá ya motóbá 2026 na ntina na Contenu local.',
   'Contenu local ezali kotombola bakompanyi mpe mayele na biso,', 'kobimisa biloko awa, mpe kopesa misala.',
   'Bato ya mombongo, makoki ya sika ezali mpo na bino.', 'Bosala mombongo na mibeko.',
   'Bakonzi oyo basombaka mpo na Leta, na bosombi na bino, bokotisa Contenu local.',
   'Bakompanyi ya mboka mpe ya mikili mosusu, botosa mibeko, mpe bosala elongo.',
   'Bato oyo batiaka mbongo, bosalisa bakompanyi ya mike mpe ya katikati ya Kongo.',
   'Kobanda mokolo ya {D}, tomibongisa malamu.',
   f'Na boyangeli ya tekiniki ya {MIN}', MIN2,
   'Contenu local ekotambwisama na ARMP na eteni ya Leta, mpe na ARSP na eteni ya bakompanyi ya bato.',
   'Elongo, totonga nkita ya makasi mpo na bato nyonso.',
   'Contenu local: {v}', 'Liteya ya ARMP.'],
  tv30=['Na makanisi ya Président de la République, Chef de l’État,', 'Kongo ezwi Mobeko na ntina na Contenu local.',
   'Bato ya mombongo, bozwa makoki ya sika.', 'Bakonzi ya Leta, na bosombi na bino, bokotisa Contenu local.',
   'Bato ya mbongo, bosalisa bakompanyi ya mike mpe ya katikati.', 'Kobanda mokolo ya {D}, botuna ARMP mpe ARSP.', '{V}'],
  caps15=['Bato ya mombongo, bozwa makoki ya sika.', 'Mobeko ekobanda mokolo ya {D}.', '{V}'])
T['sw'] = dict(date='tarehe 30 Desemba 2026', mois='DESEMBA', des='Kuanzia', juin='ya tarehe 30 Juni 2026', na='kuhusu Contenu local', loi='Sheria N° 26/018',
  vision='Chini ya maono ya', coord='Chini ya uratibu wa kiufundi', inv=f'Changieni katika kuibuka kwa {h("PME za Kikongomani")}.',
  dev=('Kwa kuibuka kwa tabaka la kati, tuunde mabingwa wa ndani.', f'Kwa kuibuka kwa {r("tabaka la kati")},<br>tuunde {r("mabingwa wa ndani")}.'),
  main90=['Kongo ni tajiri kwa rasilimali zake, vipaji vyake na makampuni yake.',
   'Utajiri huu lazima ugeuke kuwa ajira, fursa na ustawi kwa taifa letu.',
   f'Chini ya maono ya {PR},', f'yanayotekelezwa na {PM},',
   'DRC imejipatia Sheria N° 26/018 ya tarehe 30 Juni 2026 kuhusu Contenu local.',
   'Contenu local ni kukuza makampuni yetu, kuthamini ujuzi wetu,',
   'kuzalisha ndani, kuunda ajira na kuhamisha teknolojia.',
   'Wajasiriamali wa Kikongomani, fursa mpya zinawasubiri:',
   'rasimisheni shughuli zenu na imarisheni ushindani wenu.',
   'Mamlaka za ununuzi, jumuisheni Contenu local katika ununuzi wa umma.',
   'Makampuni ya kitaifa na ya kigeni, tekelezeni wajibu wenu na jengeni ushirikiano endelevu.',
   'Wawekezaji, changieni katika kuibuka kwa makampuni madogo na ya kati ya Kikongomani.',
   'Kuanzia {D}, tujiandae kuyafanya mageuzi haya kuwa kweli.',
   f'Chini ya uratibu wa kiufundi wa {MIN}', MIN2,
   'usimamizi wa Contenu local umekabidhiwa ARMP katika sekta ya umma, na ARSP katika sekta binafsi.',
   'Pamoja, tujenge uchumi wenye nguvu zaidi, jumuishi zaidi na wenye ushindani zaidi.',
   'Contenu local: {v}', 'Ujumbe kutoka ARMP.'],
  tv30=['Chini ya maono ya Président de la République, Chef de l’État,', 'Jamhuri ya Kidemokrasia ya Kongo imejipatia Sheria kuhusu Contenu local.',
   'Wajasiriamali wa Kikongomani, changamkieni fursa mpya.', 9, 11, 'Kuanzia {D}, pateni habari kwa ARMP na ARSP.', '{V}'],
  caps15=['Wajasiriamali wa Kikongomani, fursa mpya zinawasubiri.', 'Sheria inaanza kutumika: {D}.', '{V}'])
T['kg'] = dict(date='30 ngonda ya kumi na zole 2026', mois='KUMI NA ZOLE', des='Banda', juin='ya 30 ngonda ya sambanu 2026', na='sambu na Contenu local', loi='Nsiku N° 26/018',
  vision='Na lukanu ya', coord='Na lutwadisu ya tekiniki', inv=f'Beno sadisa {h("PME ya Kongo")} na kukula.',
  dev=('Sambu classe moyenne kukula, beto basisa bachampions ya nsi.', f'Sambu {r("classe moyenne")} kukula,<br>beto basisa {r("bachampions ya nsi")}.'),
  main90=['Kongo kele nsi ya kimvwama: bima ya ntoto, mayele mpi bakompani na yandi.',
   'Kimvwama yai fwete kukuma bisalu, mabaku mpi luzingu ya mbote sambu na nsi na beto.',
   f'Na lukanu ya {PR},', f'yina {PM}, ke lungisa,',
   'RDC me baka Nsiku N° 26/018 ya 30 ngonda ya sambanu 2026 sambu na Contenu local.',
   'Contenu local kele kutombula bakompani na beto, kupesa ntalu na mayele na beto,',
   'kusala bima awa, kubasisa bisalu mpi kupesa mayele ya teknoloji.',
   'Ba-entrepreneurs ya Kongo, mabaku ya mpa me kangukila beno:',
   'beno kotisa bisalu na beno na nsiku mpi beno kumisa ngolo na beno na zandu.',
   'Bamfumu yina ke sumbaka sambu na Leta, beno kotisa Contenu local na kusumba ya Leta.',
   'Bakompani ya nsi mpi ya bansi ya nkaka, beno lemfuka na mikumba na beno mpi beno sala kuwakana ya ntangu mingi.',
   'Bantu ke tulaka mbongo, beno sadisa bakompani ya fioti mpi ya kati-kati ya Kongo na kukula.',
   'Banda {D}, beto kudibongisa sambu nsoba yai kukuma kieleka.',
   f'Na lutwadisu ya tekiniki ya {MIN}', MIN2,
   'kutambusa Contenu local me pesama na ARMP na kitini ya Leta, mpi na ARSP na kitini ya bakompani ya bantu.',
   'Kintwadi, beto tunga mambu ya mbongo ya ngolo mingi, sambu na bantu yonso mpi ya kununga na zandu.',
   'Contenu local: {v}', 'Nsangu ya ARMP.'],
  tv30=['Na lukanu ya Président de la République, Chef de l’État,', 'Repubilika Demokratiki ya Kongo me baka Nsiku sambu na Contenu local.',
   'Ba-entrepreneurs ya Kongo, beno baka mabaku ya mpa.', 9, 11, 'Banda {D}, beno zaba mambu na ARMP mpi na ARSP.', '{V}'],
  caps15=['Ba-entrepreneurs ya Kongo, mabaku ya mpa me kangukila beno.', 'Nsiku ke yantika kusala: {D}.', '{V}'])
T['lu'] = dict(date='30 ngondo wa dikumi ne ibidi 2026', mois='DIKUMI NE IBIDI', des='Kubangila ku', juin='wa 30 ngondo wa isambombo 2026', na='bua Contenu local', loi='Mukenji N° 26/018',
  vision='Bilondeshile meji a', coord='Ku bulombodi bua tekiniki', inv=f'Ambuluishayi {h("PME ya Kongo")} bua ikole.',
  dev=('Bua classe moyenne ikole, tufuke bachampions ba mu ditunga.', f'Bua {r("classe moyenne")} ikole,<br>tufuke {r("bachampions ba mu ditunga")}.'),
  main90=['Kongo udi ne bupeta bua bintu bia mu buloba, bua meji ne bua bakompanyi bende.',
   'Bupeta ebu budi ne bua kulua midimu, mpunga ne diakalenga bua ditunga dietu.',
   f'Bilondeshile meji a {PR},', f'adi {PM}, ukumbaja,',
   'RDC mmuangate Mukenji N° 26/018 wa 30 ngondo wa isambombo 2026 bua Contenu local.',
   'Contenu local ndi kubandisha bakompanyi betu, kunemeka meji etu,',
   'kuenza bintu muaba eu, kufuka midimu ne kupetesha meji a teknoloji.',
   'Ba-entrepreneurs ba Kongo, mpunga mipiamipia idi bua nuenu:',
   'enzayi midimu yenu mu mikenji ne koleshayi bukole buenu mu tshisalu.',
   'Bakokeshi badi basumba bua Mbulamatadi, bueleshayi Contenu local mu kusumba kua Mbulamatadi.',
   'Bakompanyi ba mu ditunga ne ba ku matunga makuabu, nemekayi mikenji ne enzayi diumvuangana dia matuku a bungi.',
   'Bena kuteka makuta, ambuluishayi bakompanyi bakese ne ba munkatshi ba Kongo bua bakole.',
   'Kubangila ku {D}, tudilongolole bua dishintuluka edi dikale dia bulelela.',
   f'Ku bulombodi bua tekiniki bua {MIN}', MIN2,
   'bulombodi bua Contenu local mbupesha ARMP mu tshitupa tsha Mbulamatadi, ne ARSP mu tshitupa tsha bakompanyi ba bantu.',
   'Pamue, tuibake makuta a ditunga a bukole bupite, bua bantu bonso ne bua kutshimuna mu tshisalu.',
   'Contenu local: {v}', 'Muyuki wa ARMP.'],
  tv30=['Bilondeshile meji a Président de la République, Chef de l’État,', 'Republiki Demokratiki wa Kongo mmuangate Mukenji bua Contenu local.',
   'Ba-entrepreneurs ba Kongo, angatayi mpunga mipiamipia.', 9, 11, 'Kubangila ku {D}, manyayi malu kudi ARMP ne ARSP.', '{V}'],
  caps15=['Ba-entrepreneurs ba Kongo, mpunga mipiamipia idi bua nuenu.', 'Mukenji udi utuadija: {D}.', '{V}'])

CUTS = ('main90', 'tv30', 'caps15'); fr = json.load(open(f'{D}/fr.json', encoding='utf8'))
maj = lambda o: json.loads(re.sub(r'(?<![A-Za-zÀ-ÿ])contenu local', 'Contenu local', json.dumps(o, ensure_ascii=False)))
f = lambda x: '%02d:%02d:%02d,%03d' % (int(x // 3600), int(x // 60) % 60, int(x) % 60, round(x * 1000) % 1000)

def textes():
    for l, t in T.items():
        o = maj(json.load(open(f'{D}/{l}.json', encoding='utf8'))); tx, ui = o['tx'], o['ui']
        d = t['dev'][0]; rep = lambda s: s.replace('{D}', t['date']).replace('{V}', d).replace('{v}', d[0].lower() + d[1:])
        S = {c: [rep(t['main90'][s] if isinstance(s, int) else s) for s in t[c]] for c in CUTS}
        for c in CUTS: assert len(S[c]) == len(fr['subs_vo'][c]), (l, c, len(S[c]))
        o['subs'] = S
        if not o.get('voix'):   # une langue qui a sa propre voix garde ses minutages (tts/vo_ln.py)
         for k in ('durs', 'scenelist', 'scenetimes', 'sceneextra', 'subtimes'): o[k] = {c: fr[k][c] for c in CUTS if c in fr[k]}
        ui['cal'] = dict(month=t['mois'], day='30', ord='', year='2026')
        ui['fin'].update(s2=t['dev'][1], site=fr['ui']['fin']['site'], contact=fr['ui']['fin']['contact'])
        tx['investisseurs']['title'] = t['inv']
        for k in ('date', 'tv_date', 'cap_date'): tx[k]['title'] = re.sub(r'<span class="hl">.*?</span>', h(t['date']), tx[k]['title'])
        P = fr['tx']['st_pat']; tx['st_pat'] = dict(kicker=f'{t["vision"]} Président de la République, Chef de l’État', l1=t['loi'], l2=f'{t["juin"]}<br>{t["na"]}', **{k: P[k] for k in ('n1', 'r1', 'n2', 'r2')})
        tx['st_coo'] = dict(kicker=t['coord'], title=fr['tx']['st_coo']['title'])
        json.dump(o, open(f'{D}/{l}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

def sorties():
    for l, name in xlsx_io.LG:
        o = json.load(open(f'{D}/{l}.json', encoding='utf8')); p = f'{OUT}/{name}/sous-titres'
        for c in CUTS:
            L = list(zip(o['subtimes'][c], fr['subs_vo'][c], o['subs'][c]))
            open(f'{p}/{c}_{l}.srt', 'w', encoding='utf8').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{t}\n' for i, ((a, b), _, t) in enumerate(L)))
            open(f'{p}/{c}_{l}_texte_voix_off.txt', 'w', encoding='utf8').write(f'{name} — PROJET DE TRADUCTION À FAIRE VALIDER PAR UN TRADUCTEUR NATIF\n' + ''.join(f'\n[{f(a)} → {f(b)}]\nFR : {x}\n{l.upper()} : {t}\n' for (a, b), x, t in L))
    xlsx_io.export()

if __name__ == '__main__':
    if sys.argv[1:] != ['sorties']: textes()
    sorties()
