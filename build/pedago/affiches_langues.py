# Textes des affiches en lingala, kikongo et tshiluba → affiches_langues.json. PROJETS DE TRADUCTION : à faire relire par des locuteurs natifs.
# Une ligne : français | lingala | kikongo | tshiluba. Titres officiels et sigles gardés en français.
import json, os
T = '''Sous la vision du|Na makanisi ya|Na lukanu ya|Bilondeshile meji a
Matérialisée par la|Oyo ekokisami na|Yina ke lungisama na|Akumbajibua kudi
Sous la coordination technique du|Na boyangeli ya tekiniki ya|Na lutwadisu ya tekiniki ya|Ku bulombodi bua tekiniki bua
Pour l’émergence de la classe moyenne, créons des|Mpo ete classe moyenne ekola, tokela|Sambu classe moyenne kukula, beto basisa|Bua classe moyenne ikole, tufuke
champions nationaux|bachampions ya mboka|bachampions ya nsi|bachampions ba mu ditunga
La loi est en vigueur depuis le 30 décembre 2026|Mobeko ebandi kosala 30 sánzá ya 12, 2026|Nsiku me yantika kusala 30 ngonda ya 12, 2026|Mukenji mmutuadije mu 30 ngondo wa 12, 2026
Loi n° 26/018 du 30 juin 2026|Mobeko n° 26/018 ya 30 juin 2026|Nsiku n° 26/018 ya 30 juin 2026|Mukenji n° 26/018 wa 30 juin 2026
Le Contenu local,|Contenu local|Contenu local|Contenu local
c’est quoi ?|ezali nini?|kele nki?|ntshinyi?
Utiliser plus de biens et de services nationaux, et donner plus de place aux Congolais.|Kosalela mingi biloko mpe misala ya mboka, mpe kopesa bana Kongo esika mingi.|Kusadila mingi bima mpi bisalu ya nsi, mpi kupesa bana ya Kongo kisika mingi.|Kukuata mudimu ne bintu ne midimu ya mu ditunga, ne kupesha bena Kongo muaba wa bungi.
Les biens|Biloko|Bima|Bintu
Les services|Misala|Bisalu|Midimu
La main-d’œuvre|Basali|Bansadi|Bena mudimu
La technologie|Tekinoloji|Teknoloji|Teknoloji
Le capital|Mbongo|Mbongo|Makuta
Toutes les entreprises, dans tous les projets publics et privés|Bakompanyi nyonso, na misala nyonso ya Leta mpe ya bato|Bakompani yonso, na bisalu yonso ya Leta mpi ya bantu|Bakompanyi bonso, mu midimu yonso ya Mbulamatadi ne ya bantu
Votre guide|Motambwisi na bino|Ntwadisi na beno|Mulombodi wenu
Je prépare mon plan|Nabongisi mwango na ngai|Mu ke bongisa mwango na mono|Ndi ndongolola ndongoluelu wanyi
sur 3 ans|ya mibu 3|ya bamvula 3|wa bidimu 3
Chaque entreprise planifie son Contenu local.|Kompanyi nyonso ebongisi mwango ya Contenu local.|Konso kompani ke bongisa mwango ya Contenu local.|Kompanyi yonso udi ulongolola ndongoluelu wa Contenu local.
Dirigeant d’une grande entreprise|Mokambi ya kompanyi monene|Mfumu ya kompani ya nene|Mfumu wa kompanyi munene
Je dépose mon plan|Natindi mwango|Mu ke tinda mwango|Ndi ntuma ndongoluelu
au plus tard fin juin|liboso ya nsuka ya juin|na ntwala ya nsuka ya juin|kumpala kua ndekelu wa juin
L’Autorité l’étudie|Bakonzi batali|Bamfumu ke tala|Bakokeshi bakonkonona
en 45 jours ouvrables|na mikolo 45 ya mosala|na bilumbu 45 ya kisalu|mu matuku 45 a mudimu
Je rends compte|Napesi rapport|Mu ke pesa rapport|Ndi mfila luapolo
par un rapport chaque année|rapport moko na mobu|rapport mosi konso mvula|luapolo lumue tshidimu tshionso
Dans le plan : des cibles, des indicateurs, un calendrier et un budget|Na mwango: mikano, bilembo, manaka mpe mbongo|Na mwango: balukanu, bidimbu, manaka mpi mbongo|Mu ndongoluelu: bipatshila, bimanyinu, kalandrie ne makuta
J’achète d’abord|Nasombi liboso|Mu ke sumba ntete|Ndi nsumba kumpala
congolais|ya Kongo|ya Kongo|bia Kongo
Les biens et les services produits sur place passent en premier.|Biloko mpe misala oyo esalemi awa eyaka liboso.|Bima mpi bisalu yina me salama awa ke kwisa ntete.|Bintu ne midimu bienzela muaba eu bidi bianjila kumpala.
Menuisière, cheffe d’entreprise|Kabinda, mokambi ya kompanyi|Kabinda, mfumu ya kompani|Kabinda, mfumu wa kompanyi
Agriculture|Bilanga|Bilanga|Budimi
Mines|Mabanga ya motuya|Matadi ya ntalu|Mabue a mushinga
Bois|Mabaya|Mabaya|Mabaya
Pêche et élevage|Mbisi mpe bibwele|Mbisi mpi bitwisi|Mishipa ne nyama
Textile|Bilamba|Bilele|Bilamba
Matériaux|Biloko ya kotonga|Bima ya kutunga|Bintu bia kuibaka
Pour importer, il faut une dérogation.|Mpo na kokotisa, esengeli ndingisa.|Sambu na kukotisa, yo ke lomba nswa.|Bua kubueja, bidi bikengela dianyisha.
Des marchés réservés aux|Eteni ebombami mpo na|Kitini ya kubumba sambu na|Tshitupa tshilamina
entreprises congolaises|bakompanyi ya Kongo|bakompani ya Kongo|bakompanyi ba Kongo
Responsable des marchés publics|Mokambi ya mombongo ya Leta|Mfumu ya bamarché ya Leta|Mulombodi wa marchés publics
des marchés publics|ya mombongo ya Leta|ya bamarché ya Leta|ya marchés publics
la première année|na mobu ya liboso|na mvula ya ntete|mu tshidimu tshia kumpala
dès la deuxième année|kobanda mobu ya mibale|banda mvula ya zole|kubangila ku tshidimu tshibidi
La part se vérifie en montant et en nombre. Les grands projets sont découpés en lots.|Batalaka eteni na motuya mpe na motango. Misala minene ekabolami.|Bo ke tala kitini na mbongo mpi na ntalu. Bisalu ya nene me kabulwa.|Badi bakontolola tshitupa mu mushinga ne mu bungi. Midimu minene mikosolola.
Mon entreprise|Kompanyi na ngai|Kompani na mono|Kompanyi wanyi
est-elle|ezali|kele|udi
congolaise ?|ya Kongo?|ya Kongo?|wa Kongo?
La loi pose quatre conditions, toutes obligatoires.|Mobeko esengi makambo minei, nyonso esengeli.|Nsiku ke lomba mambu iya, yonso ya mfunu.|Mukenji udi ulomba malu anayi, onso adi akengela.
Un siège social|Biro monene|Biro ya nene|Biro munene
en République démocratique du Congo|na RDC|na RDC|mu RDC
51 % du capital|51 % ya mbongo|51 % ya mbongo|51 % wa makuta
au moins, détenu par des Congolais|to koleka, na maboko ya bana Kongo|to kuluta, na maboko ya bana ya Kongo|anyi kupita, mu bianza bia bena Kongo
Une direction|Bakambi mingi|Bantwadisi mingi|Bamfumu ba bungi
composée en majorité de Congolais|bana Kongo|bana ya Kongo|bena Kongo
Un personnel|Basali mingi|Bansadi mingi|Bena mudimu ba bungi
essentiellement congolais|bana Kongo|bana ya Kongo|bena Kongo
L’emploi :|Mosala:|Kisalu:|Mudimu:
les Congolais d’abord|bana Kongo liboso|bana ya Kongo ntete|bena Kongo kumpala
Jeune technicien|Elenge teknisien|Leke teknisien|Nsonga teknisien
des emplois non qualifiés, en priorité pour la communauté locale|ya misala oyo esengi boyekoli ya sipesiale te, liboso mpo na bato ya esika yango|ya bisalu ya kukonda kulonguka ya sipesiale, ntete sambu na bantu ya kisika yina|ya midimu kayiyi ilomba dilonga dia pa buayo, kumpala bua bena muaba au
au moins des emplois qualifiés et des postes de direction, en 3 ans|to koleka, ya misala ya mayele mpe ya bokambi, na mibu 3|to kuluta, ya bisalu ya mayele mpi ya lutwadisu, na bamvula 3|anyi kupita, ya midimu ya meji ne ya bulombodi, mu bidimu 3
Apprendre, maîtriser,|Koyekola, koyeba malamu,|Kulonguka, kuzaba mbote,|Kulonga, kumanya bimpe,
utiliser chez nous|kosalela awa na biso|kusadila awa na beto|kukuata nabi mudimu kuetu
Le transfert des connaissances, jusqu’à l’intelligence artificielle.|Kopesa mayele, kino na intelligence artificielle.|Kupesa mayele, tii na intelligence artificielle.|Kupetesha meji, too ne ku intelligence artificielle.
Laborantine|Mosali ya laboratware|Nsadi ya laboratware|Muena mudimu wa mu laboratware
Un plan de transfert|Mwango ya kopesa mayele|Mwango ya kupesa mayele|Ndongoluelu wa kupetesha meji
pour les entreprises étrangères des secteurs stratégiques|mpo na bakompanyi ya bapaya, na biteni ya ntina mingi|sambu na bakompani ya bansi ya nkaka, na bitini ya mfunu mingi|bua bakompanyi ba ku matunga makuabu, mu bitupa bia mushinga
Un volet formation|Eteni ya boyekoli|Kitini ya kulonguka|Tshitupa tshia dilonga
dans les contrats importants, publics et privés|na bakontra ya minene, ya Leta mpe ya bato|na bakontra ya nene, ya Leta mpi ya bantu|mu makontra manene, a Mbulamatadi ne a bantu
L’intelligence artificielle|Intelligence artificielle|Intelligence artificielle|Intelligence artificielle
exemple de savoir-faire à maîtriser au Congo|ndakisa ya mayele ya koyeba na Kongo|mbandu ya mayele ya kuzaba na Kongo|tshilejilu tshia meji a kumanya mu Kongo
Le capital s’ouvre|Mbongo efungwami|Mbongo me kangukila|Makuta mmunzuluka
aux Congolais|na bana Kongo|bana ya Kongo|kudi bena Kongo
La part minimale dépend du secteur.|Eteni ya moke, na mosala na mosala.|Kitini ya fioti, na konso kisalu.|Tshitupa tshikese, bilondeshile mudimu.
Transporteur|Mokumbi motuka|Ntambusi ya kaminyo|Muendeshi wa mashinyi
Hydrocarbures|Petrole na gaz|Petrole ti gaz|Petrole ne gaz
Industrie, BTP, santé, transport aérien|Izini, botongi, kolongono, mpepo|Izini, kutunga, mavimpi, avion|Izini, dibaka, makanda, ndeke
Agroalimentaire, commerce, transport terrestre|Bilei, mombongo, mituka|Madia, mumbongo, bakaminyo|Biakudia, mushinga, mashinyi
Énergie, eau, tourisme, matériaux|Mwinda, mai, botamboli, biloko ya kotonga|Mwinda, masa, kutambula, bima ya kutunga|Mwinya, mayi, luendu, bintu bia kuibaka
Exploitation agricole, artisanat|Bilanga, misala ya maboko|Bilanga, bisalu ya maboko|Budimi, midimu ya bianza
Forêt, pêche, élevage, médias|Zamba, mbisi, bibwele, bapanzi-sango|Mfinda, mbisi, bitwisi, nsangu|Mitshi, mishipa, nyama, ngumu
Petit commerce|Mombongo ya moke|Mumbongo ya fioti|Mushinga mukese
pour les travailleurs congolais de l’entreprise|mpo na basali ya Kongo ya kompanyi|sambu na bansadi ya Kongo ya kompani|bua bena mudimu ba Kongo ba kompanyi
Que faire|Tosala nini|Beto sala nki|Tuenze tshinyi
dès maintenant ?|banda sikoyo?|banda ntangu yai?|kubangila mpindieu?
Cinq actions pour mettre mon entreprise en règle.|Misala mitano mpo kompanyi na ngai etosa mobeko.|Mambu tanu sambu kompani na mono kulemfuka na nsiku.|Malu atanu bua kompanyi wanyi atumikile mukenji.
Préparer|Kobongisa|Kubongisa|Kulongolola
le premier plan sur trois ans (art. 10)|mwango ya liboso ya mibu misato (art. 10)|mwango ya ntete ya bamvula tatu (art. 10)|ndongoluelu wa kumpala wa bidimu bisatu (art. 10)
Auditer|Kotala|Kutala|Kukonkonona
les effectifs (art. 15)|motango ya basali (art. 15)|ntalu ya bansadi (art. 15)|bungi bua bena mudimu (art. 15)
Cartographier|Kokoma liste|Kusonika liste|Kufunda liste
les achats et les importations (art. 13)|bosombi mpe biloko ya mikili mosusu (art. 13)|kusumba mpi bima ya bansi ya nkaka (art. 13)|disumba ne bintu bia ku matunga (art. 13)
Organiser|Kopesa mayele|Kupesa mayele|Kupetesha meji
le transfert de technologies (art. 16 et 17)|ya tekinoloji (art. 16 na 17)|ya teknoloji (art. 16 ti 17)|a teknoloji (art. 16 ne 17)
Anticiper|Komibongisa|Kudibongisa|Kudilongolola
l’ouverture du capital (art. 22)|mpo na kofungola mbongo (art. 22)|sambu na kukangula mbongo (art. 22)|bua kunzulula makuta (art. 22)
Le Contenu local|Contenu local|Contenu local|Contenu local
en un coup d’œil|na mokuse|na nkufi|mu tshikoso
C’est quoi ? Cinq leviers nationaux à renforcer|Ezali nini? Makambo mitano ya mboka|Yo kele nki? Mambu tanu ya nsi|Ntshinyi? Malu atanu a mu ditunga
Les six principales obligations|Mikumba motoba ya ntina|Mikumba sambanu ya mfunu|Malu asambombo a kukumbaja
1. Planifier|1. Mwango|1. Mwango|1. Ndongoluelu
3 ans|mibu 3|bamvula 3|bidimu 3
la durée du plan de chaque entreprise|ntango ya mwango ya kompanyi nyonso|ntangu ya mwango ya konso kompani|matuku a ndongoluelu wa kompanyi yonso
2. Acheter congolais|2. Kosomba ya Kongo|2. Kusumba ya Kongo|2. Kusumba bia Kongo
D’abord ici|Awa liboso|Awa ntete|Muaba eu kumpala
3. Zone exclusive|3. Eteni ebombami|3. Kitini ya kubumba|3. Tshitupa tshilama
25 % puis 51 %|25 %, na nsima 51 %|25 %, na nima 51 %|25 %, pashishe 51 %
la part des marchés publics réservée aux entreprises congolaises|ya mombongo ya Leta mpo na bakompanyi ya Kongo|ya bamarché ya Leta sambu na bakompani ya Kongo|ya marchés publics bua bakompanyi ba Kongo
4. Employer|4. Mosala|4. Kisalu|4. Mudimu
au moins des emplois qualifiés et de direction, en 3 ans ; 100 % des non qualifiés|to koleka, ya misala ya mayele mpe ya bokambi, na mibu 3; 100 % ya misala mosusu|to kuluta, ya bisalu ya mayele mpi ya lutwadisu, na bamvula 3; 100 % ya bisalu ya nkaka|anyi kupita, ya midimu ya meji ne ya bulombodi, mu bidimu 3; 100 % ya midimu mikuabu
5. Transférer|5. Kopesa mayele|5. Kupesa mayele|5. Kupetesha meji
Technologies|Tekinoloji|Teknoloji|Teknoloji
Un plan de transfert pour les entreprises étrangères des secteurs stratégiques. Exemple : l’intelligence artificielle.|Mwango ya kopesa mayele mpo na bakompanyi ya bapaya, na biteni ya ntina. Ndakisa: intelligence artificielle.|Mwango ya kupesa mayele sambu na bakompani ya bansi ya nkaka, na bitini ya mfunu. Mbandu: intelligence artificielle.|Ndongoluelu wa kupetesha meji bua bakompanyi ba ku matunga makuabu, mu bitupa bia mushinga. Tshilejilu: intelligence artificielle.
6. Ouvrir le capital|6. Kofungola mbongo|6. Kukangula mbongo|6. Kunzulula makuta
aux travailleurs congolais, en plus de la part fixée par secteur|mpo na basali ya Kongo, likolo ya eteni ya mosala na mosala|sambu na bansadi ya Kongo, na zulu ya kitini ya konso kisalu|bua bena mudimu ba Kongo, pa mutu pa tshitupa tshia mudimu
Qui veille ?|Nani atalaka?|Nani ke tala?|Nganyi udi ukontolola?
L’ARMP pour le secteur public, l’ARSP pour le secteur privé (articles 4 et 5).|ARMP mpo na Leta, ARSP mpo na bakompanyi ya bato (article 4 na 5).|ARMP sambu na Leta, ARSP sambu na bakompani ya bantu (article 4 ti 5).|ARMP bua Mbulamatadi, ARSP bua bakompanyi ba bantu (article 4 ne 5).
L’État accompagne|Leta asalisaka|Leta ke sadisaka|Mbulamatadi udi wambuluisha
Mentorat, banques d’investissement, Fonds national, aide à la formalisation, allègements fiscaux (articles 19, 20, 25 à 28).|Lisungi ya bakompanyi ya minene, babanki ya investissement, Fonds ya mboka, lisalisi mpo na mibeko, bokiti ya mpako (article 19, 20, 25 kino 28).|Lusadisu ya bakompani ya nene, babanki ya investissement, Fonds ya nsi, lusadisu sambu na bansiku, kukulumusa mpaku (article 19, 20, 25 tii 28).|Diambuluisha dia bakompanyi banene, babanki ba investissement, Fonds wa ditunga, diambuluisha bua mikenji, dikepesha mpaku (article 19, 20, 25 too ne ku 28).
En cas de manquement|Soki moto atosi te|Kana muntu me lemfuka ve|Muntu yeye kayi mutumikile
Mise en demeure, puis sanctions jusqu’à 2 milliards de francs congolais (articles 31 et 36).|Likebisi na mokanda, na nsima bitumbu kino miliare 2 ya falanga ya Kongo (article 31 na 36).|Lukebisu na mukanda, na nima bitumbu tii bamiliare 2 ya bafalanga ya Kongo (article 31 ti 36).|Didimuija ku mukanda, pashishe manyoka too ne ku miliyare 2 ya falanga wa Kongo (article 31 ne 36).
Biens, services, main-d’œuvre, technologie et capital congolais|Biloko, misala, basali, tekinoloji mpe mbongo ya Kongo|Bima, bisalu, bansadi, teknoloji mpi mbongo ya Kongo|Bintu, midimu, bena mudimu, teknoloji ne makuta a Kongo
Élevage et pêche|Bibwele mpe mbisi|Bitwisi mpi mbisi|Nyama ne mishipa
Forêt et bois|Zamba mpe mabaya|Mfinda mpi mabaya|Mitshi ne mabaya
Agroalimentaire|Bilei|Madia|Biakudia
Énergie et eau|Mwinda mpe mai|Mwinda mpi masa|Mwinya ne mayi
Artisanat|Misala ya maboko|Bisalu ya maboko|Midimu ya bianza
Industrie|Izini|Izini|Izini
BTP, matériaux|Botongi|Kutunga|Dibaka
Transport|Mituka|Bakaminyo|Mashinyi
Commerce|Mombongo|Mumbongo|Mushinga
Tourisme|Botamboli|Kutambula|Luendu
Santé|Kolongono|Mavimpi|Makanda
Médias|Bapanzi-sango|Nsangu|Ngumu'''
D = {}
for l in T.split('\n'):
    c = l.split('|'); assert len(c) == 4, l; D[c[0]] = dict(zip(('ln', 'kg', 'lu'), c[1:]))
if __name__ == '__main__':
    json.dump(D, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'affiches_langues.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(len(D), 'textes')
