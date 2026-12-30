# Version « histoire » (L'atelier de Ketto) : voix off, temps des scènes, légendes, musique traditionnelle.
import json, os, subprocess, numpy as np, soundfile as sf
import vo2
from vo2 import tts, speakable, process, SR, HERE, B, FRP

IMG = 'story/img/'
TEXTS = [
 'À Kinshasa, comme partout au Congo, des talents se lèvent chaque matin.',
 'Voici Ketto. Avec ses apprentis, elle fabrique des pupitres dans son atelier.',
 'Son rêve : grandir, créer des emplois et équiper les écoles du pays.',
 'Sous la vision de Son Excellence Monsieur le Président de la République, Chef de l’État, matérialisée par Son Excellence Madame la Première Ministre, Chef du Gouvernement, la RDC s’est dotée de la Loi n° 26/018 du 30 juin 2026 sur le Contenu local.',
 'Avec cette loi, le rêve de Ketto devient possible.',
 'L’atelier de Ketto se formalise pour saisir les nouvelles opportunités.',
 'Car désormais, les autorités contractantes intègrent le Contenu local dans la commande publique.',
 'Entreprises nationales et étrangères bâtissent des partenariats durables et partagent leur savoir-faire.',
 'Investisseurs, contribuez à l’émergence des petites et moyennes entreprises congolaises.',
 'Depuis le 30 décembre 2026, la loi est en vigueur. Faisons de cette réforme une réalité !',
 'Sous la coordination technique de Son Excellence Monsieur le Ministre de l’Entrepreneuriat et du Développement des Petites et Moyennes Entreprises, la régulation du Contenu local est confiée à l’ARMP dans le secteur public, et à l’ARSP dans le secteur privé.',
 'À l’image de Ketto, faisons grandir nos talents et nos entreprises.',
 'Le Contenu local : pour l’émergence de la classe moyenne, créons des champions nationaux.',
 'Un message de l’ARMP.']
# scènes : une par phrase (la dernière phrase = apparition du logo dans la scène finale)
SCENES = [
 ['photo', 0, 'st1', {'img': IMG + 's01_gare.png', 'clip': 'story/frames/s01_gare', 'kb': [1.04, 1.16, 0, -2, 0, -1]}],
 ['photo', 0, 'st2', {'img': IMG + 's02_ouverture.png', 'clip': 'story/frames/s02_ouverture', 'fade': True, 'kb': [1.14, 1.04, 0, 0, -1, 0]}],
 ['photo', 0, 'st3', {'img': IMG + 's03_atelier.png', 'clip': 'story/frames/s03_atelier', 'fade': True, 'kb': [1.05, 1.15, 1, -1, 0, 0]}],
 ['patronage', 0, 'st_pat', {'pmAt': 3.3, 'lawAt': 7.0}],
 ['photo', 0, 'st4', {'img': IMG + 's04_radio.png', 'clip': 'story/frames/s04_radio', 'fade': True, 'fx': 42, 'kb': [1.04, 1.18, 0, 1, 0, -1]}],
 ['photo', 0, 'st5', {'img': IMG + 's05_formalisation.png', 'clip': 'story/frames/s05_formalisation', 'fade': True, 'fx': 55, 'kb': [1.15, 1.05, -1, 0, 0, 0]}],
 ['commande', 0, 'st_cmd'],
 ['partenariats', 0, 'st_part'],
 ['investisseurs', 0, 'investisseurs'],
 ['date', 0, 'date'],
 ['coordination', 0, 'st_coo', {}],
 ['photo', 0, 'st_fin', {'img': IMG + 's06_ecole.png', 'clip': 'story/frames/s06_ecole', 'fade': True, 'fx': 50, 'kb': [1.02, 1.14, 0, 0, 0, -2]}],
 ['fin', 0, 'st_end', {}]]
TX = {
 'st1': {'kicker': 'Kinshasa · République démocratique du Congo', 'title': 'Des talents qui se lèvent chaque matin'},
 'st2': {'kicker': 'Ketto, menuisière', 'title': 'Un atelier, des apprentis, des pupitres'},
 'st3': {'kicker': 'Son ambition', 'title': 'Créer des emplois et <span class="hl">équiper les écoles</span>'},
 'st_pat': {'kicker': 'Sous la vision du Président de la République, Chef de l’État', 'l1': 'Loi n° 26/018 du 30 juin 2026', 'l2': 'sur le Contenu local',
            'n1': 'Félix-Antoine TSHISEKEDI TSHILOMBO', 'r1': 'Président de la République, Chef de l’État',
            'n2': 'Judith SUMINWA TULUKA', 'r2': 'Première Ministre, Chef du Gouvernement'},
 'st_coo': {'kicker': 'Sous la coordination technique', 'title': 'Ministre de l’Entrepreneuriat et du Développement des Petites et Moyennes Entreprises'},
 'st4': {'kicker': 'Loi n° 26/018 du 30 juin 2026', 'title': 'Le <span class="hl">Contenu local</span>, une chance pour Ketto'},
 'st5': {'kicker': 'Entrepreneurs congolais', 'title': 'Se formaliser pour <span class="hl">saisir les opportunités</span>'},
 'st_cmd': {'kicker': 'Commande publique', 'title': 'Les autorités contractantes intègrent le <span class="hl">Contenu local</span>',
            'lead': 'La commande publique au service de l’économie nationale.'},
 'st_part': {'kicker': 'Entreprises nationales et étrangères', 'title': 'Des <span class="hl">partenariats durables</span>',
             'lead': 'Transfert de savoir-faire et création de valeur en RDC.'},
 'st_end': {'s2': 'Pour l’<span class="r">émergence</span> de la classe moyenne,<br>créons des <span class="r">champions nationaux</span>.'},
 'st_fin': {'kicker': 'Ensemble', 'title': 'Faisons grandir nos <span class="hl">talents</span> et nos <span class="hl">entreprises</span>'},
}
CLONE = os.environ.get('VOIX_CLONE')  # dossier NN.wav de la voix clonée ; sinon synthèse Kokoro
CFG = dict(lead=1.0, pause=1.05, tail=3.2, lens=[1.2, 1.15, 1.1, 1.05])
DUR = 90

if __name__ == '__main__':
    vo2.VOICE = 'siwis'
    for ls in CFG['lens']:
        if CLONE:   # voix clonée (accord du titulaire) : une prise par phrase, générée hors ligne
            segs = []
            for i in range(len(TEXTS)):
                x, r = sf.read(os.path.join(CLONE, f'{i:02d}.wav'), dtype='float32')
                if x.ndim > 1: x = x.mean(1)
                idx = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, idx[0] - 240): idx[-1] + 1200]
                x = vo2.creneau(x, r, os.path.join(CLONE, f'{i:02d}.duree'))
                segs.append(np.interp(np.arange(0, len(x), r / SR), np.arange(len(x)), x).astype(np.float32))
        else:
            segs = [tts(speakable(t), ls) for t in TEXTS]
        starts = []; t = CFG['lead']; pause = CFG['pause']
        if CLONE: pause = min(pause, (DUR - CFG['lead'] - CFG['tail'] - sum(len(y) for y in segs) / SR) / (len(segs) - 1))   # reste sous 90 s
        for y in segs: starts.append(t); t += len(y) / SR + pause
        end = starts[-1] + len(segs[-1]) / SR
        if end <= DUR - CFG['tail']: break
    DUR = min(90, int(np.ceil(end + 5.5)))
    N = int(DUR * SR); vo = np.zeros(N, np.float32)
    for st, y in zip(starts, segs):
        i = int(st * SR); y = y[:max(0, N - i)]; vo[i:i + len(y)] += y
    vo /= np.abs(vo).max() + 1e-9
    vpath = os.path.join(HERE, 'voix_story90.wav'); process(vo, vpath)
    times = [[round(s - 0.05, 2), round(s + len(y) / SR + 0.35, 2)] for s, y in zip(starts, segs)]
    for j in range(len(times) - 1): times[j][1] = min(times[j][1], times[j + 1][0] - 0.02)
    times[-1][1] = min(times[-1][1], DUR - 0.2)
    sc = [0.0] + [round(starts[j] - 0.45, 2) for j in range(1, len(SCENES))]
    logoAt = round(starts[-1] - sc[-1] - 0.6, 2)
    fr = json.load(open(FRP, encoding='utf8'))
    for k in ['subtimes', 'scenetimes', 'sceneextra', 'durs', 'subs_vo', 'scenelist']: fr.setdefault(k, {})
    for j, S in enumerate(SCENES):
        if S[0] == 'coordination': S[3].update(vo2.cue_extra(starts[j], sc[j], fr.get('anim', 1.4)))
    subs, stimes = vo2.split_subs(TEXTS, times)
    fr['subtimes']['story90'] = stimes; fr['scenetimes']['story90'] = sc
    fr['sceneextra']['story90'] = {'logoAt': logoAt}; fr['durs']['story90'] = DUR
    fr['subs_vo']['story90'] = subs; fr['scenelist']['story90'] = SCENES
    fr['tx'].update(TX)
    json.dump(fr, open(FRP, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    # musique traditionnelle + mixage
    logo_abs = sc[-1] + logoAt + 0.4
    mp = os.path.join(HERE, 'trad_story90.wav')
    subprocess.run(['python3', os.path.join(B, 'music_trad.py'), str(DUR), json.dumps(sc[1:]), str(round(logo_abs, 2)), mp], check=True)
    m, _ = sf.read(mp, dtype='float32'); v, _ = sf.read(vpath, dtype='float32')
    n = min(len(m), len(v)); m = m[:n]; v = v[:n]
    act = np.zeros(n, np.float32)
    for a, b in times: act[int(max(0, a - 0.25) * SR):int(min(n / SR, b + 0.1) * SR)] = 1
    k = int(0.4 * SR); act = vo2.smooth(act, k); g = 1 - act * (1 - 10 ** (-10 / 20))
    sf.write(os.path.join(HERE, 'mix_story90.wav'), m * g[:, None] * 0.75 + v[:, None], SR)
    words = sum(len(t.split()) for t in TEXTS); speech = sum(len(y) for y in segs) / SR
    print(f'échelle {ls}, voix finit à {end:.1f}s, {words} mots, {words / speech * 60:.0f} mots/min')
    print('scènes', sc, 'logoAt', logoAt)
