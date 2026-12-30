# Voix off témoin v2 : voix masculine grave (Piper « Tom », grave +EQ), débit posé, montage calé sur la voix.
import json, re, subprocess, os, numpy as np, soundfile as sf
from piper_voice import say
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..')
SR = 48000
ANIM = 1.4   # ralentissement des animations internes
src = open(os.path.join(B, 'spot.html'), encoding='utf8').read()
CUTS = {}
for cut in ['main90', 'tv30', 'caps15']:
    m = re.search(cut + r":\{dur:(\d+), scenes:\[([\s\S]*?)\n \], subs:\[([\s\S]*?)\n \]\}", src)
    CUTS[cut] = (int(m.group(1)), len(re.findall(r"\['\w+',[\d.]+,'", m.group(2))))
CUTS['tv30'] = (30, 6)
FRP = os.path.join(B, 'i18n/fr.json'); fr = json.load(open(FRP, encoding='utf8'))

TEXTS = {
 'main90': [
  'Le Congo est riche de ses ressources, de ses talents et de ses entreprises.',
  'Cette richesse doit devenir emplois, opportunités et prospérité pour notre nation.',
  'Sous la vision de Son Excellence Monsieur le Président de la République, Chef de l’État, matérialisée par Son Excellence Madame la Première Ministre, Chef du Gouvernement, la RDC s’est dotée de la Loi n° 26/018 du 30 juin 2026 sur le Contenu local.',
  'Le Contenu local, c’est promouvoir nos entreprises, valoriser nos compétences, produire localement, créer des emplois et transférer les technologies.',
  'Entrepreneurs congolais, de nouvelles opportunités s’offrent à vous : formalisez-vous et renforcez votre compétitivité.',
  'Autorités contractantes, intégrez le Contenu local dans la commande publique.',
  'Entreprises nationales et étrangères, respectez vos obligations et bâtissez des partenariats durables.',
  'Investisseurs, contribuez à l’émergence des petites et moyennes entreprises congolaises.',
  'Depuis le 30 décembre 2026, la loi est en vigueur. Faisons de cette réforme une réalité !',
  'Sous la coordination technique de Son Excellence Monsieur le Ministre de l’Entrepreneuriat et du Développement des Petites et Moyennes Entreprises, la régulation du Contenu local est confiée à l’ARMP dans le secteur public, et à l’ARSP dans le secteur privé.',
  'Ensemble, construisons une économie plus forte, plus inclusive et plus compétitive.',
  'Le Contenu local : pour l’émergence de la classe moyenne, créons des champions nationaux.',
  'Un message de l’ARMP.'],
 'tv30': [
  'Sous la vision du Président de la République, Chef de l’État, la République démocratique du Congo s’est dotée de la Loi sur le Contenu local.',
  'Entrepreneurs congolais, saisissez les nouvelles opportunités.',
  'Autorités contractantes, intégrez le Contenu local dans la commande publique.',
  'Investisseurs, contribuez à l’émergence des petites et moyennes entreprises congolaises.',
  'La loi est en vigueur : informez-vous auprès de l’ARMP et de l’ARSP.',
  'Pour l’émergence de la classe moyenne, créons des champions nationaux.'],
 'caps15': [
  'Entrepreneurs congolais, de nouvelles opportunités s’offrent à vous.',
  'La loi est entrée en vigueur le 30 décembre 2026.',
  'Pour l’émergence de la classe moyenne, créons des champions nationaux.'],
}
CFG = {'main90': dict(fixed=True, lead=0.8, pause=0.7, tail=3.0, lens=[1.15, 1.12, 1.09, 1.06]),
       'tv30':   dict(fixed=True, lead=0.5, pause=0.45, tail=1.78, lens=[1.1, 1.06, 1.03, 1.0]),
       'caps15': dict(fixed=True, lead=0.4, pause=0.5, tail=0.78, lens=[1.18, 1.14, 1.1, 1.06])}
# montage du spot TV avec voix : on ouvre directement sur la scène de la loi (6 scènes pour 6 phrases)
SCENELIST = {'tv30': [['patronage', 0, 'st_pat', {'lawAt': 2.6}], ['entrepreneurs', 0, 'tv_ent', {'stepsAt': [.9, 1.2, 1.5]}],
                      ['autorites', 0, 'tv_aut', {'first': .8, 'gap': .4}], ['investisseurs', 0, 'investisseurs'],
                      ['date', 0, 'tv_date'], ['fin', 0, 'fin', {}]]}

# spot 90 s : la scène de la loi devient la scène « Sous la vision du Président de la République » (logos officiels animés)
SCENELIST['main90'] = [['potentiel', 0, 'potentiel'], ['potentiel', 0, 'potentiel2'], ['patronage', 0, 'st_pat', {'pmAt': 3.3, 'lawAt': 7.0}],
                       ['piliers', 0, 'piliers', {'first': .9, 'gap': 1.1}],
                       ['entrepreneurs', 0, 'entrepreneurs', {'stepsAt': [2.7, 3.3, 3.9]}], ['autorites', 0, 'autorites', {'first': .9, 'gap': .45}],
                       ['partenariats', 0, 'partenariats'], ['investisseurs', 0, 'investisseurs'], ['date', 0, 'date'],
                       ['coordination', 0, 'st_coo', {}], ['ensemble', 0, 'ensemble'], ['fin', 0, 'fin', {}]]

SCENELIST['caps15'] = [['entrepreneurs', 0, 'cap_ent', {'stepsAt': [1.2, 1.55, 1.9]}], ['date', 0, 'cap_date'], ['fin', 0, 'fin', {}]]
# durées en temps d'animation (× ANIM) : tout doit être affiché avant la fin de la phrase

def speakable(t):
    for a, b in [('n° 26/018 du 30 juin 2026', 'numéro vingt-six barre zéro dix-huit, du trente juin deux mille vingt-six'),
                 ('n° 26/018', 'numéro vingt-six barre zéro dix-huit'),
                 ('1er janvier 2027', 'premier janvier deux mille vingt-sept'), (' — ', ', '), ('’', "'"), (' ;', ','),
                 ("L'ARMP", "l'arèmpé"), ("l'ARMP", "l'arèmpé"), ("L'ARSP", "l'arèsspé"), ("l'ARSP", "l'arèsspé"),  # « larèmpé » d'un trait, A devant, R lié au M (validé à l'écoute)
                 ('ARMP', 'A R M P'), ('ARSP', 'A R S P'), ('RDC', 'R D C'),
                 ('Kinshasa', 'Kinnchassa'), ('Ketto', 'Kéto')]:  # prononciations vérifiées sur la transcription phonétique
        t = t.replace(a, b)
    return t

CACHE = {}
VOICE = 'tom'
FX_ROCK = True
_K = None
def tts(text, ls):
    k = (text, ls)
    if k not in CACHE:
        if VOICE == 'siwis':
            global _K
            if _K is None:
                from kokoro_onnx import Kokoro
                _K = Kokoro(os.path.join(HERE, 'kokoro-v1.0.onnx'), os.path.join(HERE, 'voices-v1.0.bin'))
            x, sr = _K.create(text, voice='ff_siwis', speed=round(1 / ls, 3), lang='fr-fr'); x = np.asarray(x, np.float32)
        else:
            x, sr = say('tom', text, length=ls, noise=0.85, noisew=0.9)
        idx = np.where(np.abs(x) > 0.008)[0]; x = x[max(0, idx[0] - 300): idx[-1] + 900]
        xi = np.arange(0, len(x), sr / SR); CACHE[k] = np.interp(xi, np.arange(len(x)), x).astype(np.float32)
    return CACHE[k]

CLONE = os.environ.get('VOIX_CLONE')  # dossier <cut>_NN.wav de la voix clonée (accord du titulaire) ; sinon synthèse

def creneau(x, r, f):   # phrase remplacée : garde la durée exacte de l'ancienne (fichier .duree), pour ne pas décaler le montage
    if not os.path.exists(f): return x
    n = int(round(float(open(f).read()) * r)); return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x), x.dtype)])

def load_clone(cut, i, speed=1.0):
    x, r = sf.read(os.path.join(CLONE, f'{cut}_{i:02d}.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    idx = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, idx[0] - 240): idx[-1] + 1200]
    x = creneau(x, r, os.path.join(CLONE, f'{cut}_{i:02d}.duree'))
    if speed != 1.0:   # léger resserrement du débit, timbre conservé
        tmp = os.path.join(HERE, '_c.wav'); sf.write(tmp, x, r)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-af', f'atempo={speed}', tmp + '.wav'], check=True)
        x, r = sf.read(tmp + '.wav', dtype='float32'); os.remove(tmp); os.remove(tmp + '.wav')
    return np.interp(np.arange(0, len(x), r / SR), np.arange(len(x)), x).astype(np.float32)

def layout_clone(cut):
    c = CFG[cut]; dur = CUTS[cut][0]; n = len(TEXTS[cut])
    for speed in [1.0, 1.04, 1.08, 1.12, 1.16]:
        segs = [load_clone(cut, i, speed) for i in range(n)]
        speech = sum(len(y) for y in segs) / SR
        room = dur - c['tail'] - c['lead'] - speech
        if room >= (n - 1) * 0.42: break
    pause = min(c['pause'] * 1.4, max(0.25, room / max(1, n - 1)))
    starts = []; t = c['lead']
    for y in segs: starts.append(t); t += len(y) / SR + pause
    return speed, segs, starts, starts[-1] + len(segs[-1]) / SR, dur

def layout(cut):
    if CLONE: return layout_clone(cut)
    c = CFG[cut]; texts = TEXTS[cut]; dur0 = CUTS[cut][0]
    for ls in c['lens']:
        segs = [tts(speakable(t), ls) for t in texts]
        starts = []; t = c['lead']
        for y in segs: starts.append(t); t += len(y) / SR + c['pause']
        end = starts[-1] + len(segs[-1]) / SR
        dur = dur0 if c['fixed'] else round(end + c['tail'], 1)
        if end <= dur - c['tail']: break
    return ls, segs, starts, end, dur

def process(vo, out):
    tmp = out + '.raw.wav'; sf.write(tmp, vo, SR)
    fx = ("highpass=f=90,equalizer=f=250:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1.5:g=2,equalizer=f=10000:t=h:w=2000:g=1.5,"
          "acompressor=threshold=-20dB:ratio=3:attack=10:release=150:makeup=2,alimiter=limit=0.9")
    if CLONE:   # voix clonée : nettoyage léger, timbre d'origine conservé
        fx = ("highpass=f=70,equalizer=f=3000:t=q:w=1.5:g=1.5,"
              "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=2,alimiter=limit=0.9")
    elif VOICE == 'tom' and FX_ROCK:
        # voix d'homme « rock » : un peu plus grave, grain rauque doux (saturation tanh), chaleur et présence
        fx = ("rubberband=pitch=0.9:formant=preserved,highpass=f=60,"
              "equalizer=f=140:t=q:w=1:g=3,equalizer=f=400:t=q:w=1.2:g=-2,equalizer=f=2200:t=q:w=1.4:g=2.5,"
              "volume=1.8,asoftclip=type=tanh:output=0.9,aexciter=level_in=1:level_out=1:amount=1.5:drive=6:blend=0:freq=2500:ceil=12000,"
              "equalizer=f=9000:t=h:w=3000:g=-2,"
              "acompressor=threshold=-22dB:ratio=4:attack=6:release=120:makeup=3,alimiter=limit=0.85:level=0")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-af', fx, '-ar', str(SR), '-ac', '1', out], check=True)
    os.remove(tmp)

def music(dur, cuts, logo, out):
    subprocess.run(['python3', os.path.join(B, 'music.py'), str(dur), json.dumps(cuts), str(logo), out + '.raw.wav'], check=True, cwd=B)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out + '.raw.wav', '-ar', str(SR), out], check=True); os.remove(out + '.raw.wav')

def smooth(x, k):
    # moyenne glissante centrée (identique à np.convolve(x, ones(k)/k, 'same'), mais en temps linéaire)
    c = np.concatenate([[0.0], np.cumsum(np.pad(x.astype(np.float64), (k // 2, k - 1 - k // 2)))])
    return ((c[k:] - c[:-k]) / k).astype(np.float32)

BREAKS = ['République, Chef de l’État, ', 'Première Ministre, Chef du Gouvernement, ', 'Ministre de l’Entrepreneuriat ', 'Petites et Moyennes Entreprises, ']
def split_subs(texts, times, mx=118):
    # sous-titres trop longs : coupés aux virgules en répliques de 2 lignes au plus, minutage au prorata du texte
    subs, st = [], []
    def cut(txt, a, b):
        c = [i for i, ch in enumerate(txt) if ch in ',:' and 0.2 < i / len(txt) < 0.85]
        if len(txt) <= mx or not c: subs.append(txt); st.append([round(a, 2), round(b, 2)]); return
        i = min(c, key=lambda i: abs(i - len(txt) / 2)); m = a + (b - a) * (i + 1) / len(txt)
        cut(txt[:i + 1], a, m - 0.02); cut(txt[i + 1:].strip(), m, b)
    for t, (a, b) in zip(texts, times):   # coupes imposées d'abord (phrases protocolaires), puis automatiques
        cc = sorted(t.index(k) + len(k) for k in BREAKS if k in t); p = [0] + cc + [len(t)]
        for i, j in zip(p, p[1:]): cut(t[i:j].strip(), a + (b - a) * i / len(t), a + (b - a) * j / len(t) - (0.02 if j < len(t) else 0))
    return subs, st

# instants (s, dans la prise) où la voix dit « à l'ARMP » et « à l'ARSP » : déclenchent les deux cartes
CUES = dict(armp=9.66, arsp=11.5)
def cue_extra(start, sc_start, anim=ANIM, speed=1.0):
    return {'pAt': round((start + CUES['armp'] / speed - 0.35 - sc_start) / anim, 2), 'rAt': round((start + CUES['arsp'] / speed - 0.35 - sc_start) / anim, 2)}

if __name__ == '__main__':
    import sys
    ONLY = sys.argv[1:] or ['main90', 'tv30', 'caps15']
    R = {k: dict(fr.get(k, {})) for k in ['subtimes', 'scenetimes', 'sceneextra', 'durs']}
    SUBS = {}
    for cut in ONLY:
        ls, segs, starts, end, dur = layout(cut)
        N = int(dur * SR); vo = np.zeros(N, np.float32)
        for st, y in zip(starts, segs):
            i = int(st * SR); y = y[:max(0, N - i)]; vo[i:i + len(y)] += y
        vo /= np.abs(vo).max() + 1e-9
        vpath = os.path.join(HERE, f'voix_{cut}.wav'); process(vo, vpath)
        times = [[round(s - 0.05, 2), round(s + len(y) / SR + 0.35, 2)] for s, y in zip(starts, segs)]
        for j in range(len(times) - 1): times[j][1] = min(times[j][1], times[j + 1][0] - 0.02)
        times[-1][1] = min(times[-1][1], dur - 0.2)
        nsc = len(SCENELIST.get(cut, [])) or CUTS[cut][1]; sc = [0.0] + [round(starts[j] - 0.45, 2) for j in range(1, nsc)]
        extra = {}
        for j, S in enumerate(SCENELIST.get(cut, [])):
            if S[0] == 'coordination': S[3].update(cue_extra(starts[j], sc[j], speed=ls if CLONE else 1.0))
        if cut == 'main90': extra['logoAt'] = round(starts[-1] - sc[-1] - 0.6, 2)
        else: extra['logoAt'] = round(max(1.6, end - 0.4 - sc[-1]), 2)
        logo_abs = sc[-1] + extra['logoAt'] + 0.4
        mpath = os.path.join(HERE, f'musique_{cut}.wav'); music(dur, sc[1:], round(logo_abs, 2), mpath)
        # mix avec baisse de la musique sous la voix
        v, _ = sf.read(vpath, dtype='float32'); m, _ = sf.read(mpath, dtype='float32')
        n = min(len(v), len(m)); v = v[:n]; m = m[:n]
        act = np.zeros(n, np.float32)
        for a, b in times: act[int(max(0, a - 0.25) * SR):int(min(n / SR, b + 0.15) * SR)] = 1
        kk = int(0.4 * SR); act = smooth(act, kk)
        g = 1 - act * (1 - 10 ** (-13 / 20))
        mix = m * g[:, None] * 0.85 + v[:, None] * 1.0
        sf.write(os.path.join(HERE, f'mix2_{cut}.wav'), mix, SR)
        subs, stimes = split_subs(TEXTS[cut], times)   # sous-titres longs découpés
        SUBS[cut] = subs
        R['subtimes'][cut] = stimes; R['scenetimes'][cut] = sc; R['sceneextra'][cut] = extra; R['durs'][cut] = dur
        words = sum(len(t.split()) for t in TEXTS[cut]); speech = sum(len(y) for y in segs) / SR
        print(f'{cut}: durée {dur}s, voix finit à {end:.1f}s, échelle {ls}, {words} mots, débit {words / speech * 60:.0f} mots/min')
        print('   scènes', sc, extra)
    fr.update(R); fr['scenelist'] = dict(fr.get('scenelist', {}), **{k: SCENELIST[k] for k in ONLY if k in SCENELIST}); fr['subs_vo'] = dict(fr.get('subs_vo', {}), **{k: SUBS[k] for k in ONLY}); fr['anim'] = ANIM
    json.dump(fr, open(FRP, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
