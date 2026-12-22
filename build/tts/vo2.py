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
  'C’est pourquoi la RDC s’est dotée de la Loi n° 26/018 du 30 juin 2026 sur le contenu local.',
  'Le contenu local, c’est promouvoir nos entreprises, valoriser nos compétences, produire localement, créer des emplois et transférer les technologies.',
  'C’est aussi faire de la commande publique un moteur de développement.',
  'Entrepreneurs congolais, de nouvelles opportunités s’offrent à vous : formalisez-vous et renforcez votre compétitivité.',
  'Autorités contractantes, intégrez le contenu local dans la commande publique.',
  'Entreprises nationales et étrangères, respectez vos obligations et bâtissez des partenariats durables.',
  'Investisseurs, investissez durablement et grandissez avec le Congo.',
  'À compter du 1er janvier 2027, préparons-nous à faire de cette réforme une réalité.',
  'L’ARMP régule le contenu local dans le secteur public ; l’ARSP, dans le secteur privé.',
  'Ensemble, construisons une économie plus forte, plus inclusive et plus compétitive.',
  'Le contenu local : nos talents, nos entreprises, notre avenir.',
  'Un message de l’ARMP.'],
 'tv30': [
  'Le contenu local : produire localement, employer localement, créer de la valeur en RDC.',
  'Entrepreneurs congolais, saisissez les nouvelles opportunités.',
  'Autorités contractantes, intégrez le contenu local dans la commande publique.',
  'Investisseurs, grandissez avec le Congo.',
  'Dès le 1er janvier 2027, informez-vous auprès de l’ARMP et de l’ARSP.',
  'Le contenu local : nos talents, nos entreprises, notre avenir.'],
 'caps15': [
  'Entrepreneurs congolais, de nouvelles opportunités s’offrent à vous.',
  'Entrée en vigueur : le 1er janvier 2027.',
  'Le contenu local : nos talents, nos entreprises, notre avenir.'],
}
CFG = {'main90': dict(fixed=True, lead=0.8, pause=0.7, tail=3.0, lens=[1.15, 1.12, 1.09, 1.06]),
       'tv30':   dict(fixed=True, lead=0.5, pause=0.45, tail=2.2, lens=[1.1, 1.06, 1.03, 1.0]),
       'caps15': dict(fixed=True, lead=0.4, pause=0.5, tail=1.2, lens=[1.18, 1.14, 1.1, 1.06])}
# montage du spot TV avec voix : on ouvre directement sur la scène de la loi (6 scènes pour 6 phrases)
SCENELIST = {'tv30': [['loi', 0, 'loi'], ['entrepreneurs', 0, 'tv_ent', {'stepsAt': [1.4, 1.9, 2.4]}],
                      ['autorites', 0, 'tv_aut', {'first': .8, 'gap': .4}], ['investisseurs', 0, 'investisseurs'],
                      ['date', 0, 'tv_date'], ['fin', 0, 'fin', {}]]}

def speakable(t):
    for a, b in [('n° 26/018 du 30 juin 2026', 'numéro vingt-six barre zéro dix-huit, du trente juin deux mille vingt-six'),
                 ('n° 26/018', 'numéro vingt-six barre zéro dix-huit'),
                 ('1er janvier 2027', 'premier janvier deux mille vingt-sept'), (' — ', ', '), ('’', "'"), (' ;', ','),
                 ("L'ARMP", "l'arèmpé"), ("l'ARMP", "l'arèmpé"), ("L'ARSP", "l'arèsspé"), ("l'ARSP", "l'arèsspé"),  # « larèmpé » d'un trait, A devant, R lié au M (validé à l'écoute)
                 ('ARMP', 'A R M P'), ('ARSP', 'A R S P'), ('RDC', 'R D C'),
                 ('Kinshasa', 'Kinnchassa'), ('Mputu', 'Mpoutou')]:  # prononciations vérifiées sur la transcription phonétique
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

def layout(cut):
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
    if VOICE == 'tom' and FX_ROCK:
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

if __name__ == '__main__':
    import sys
    ONLY = sys.argv[1:] or ['main90', 'tv30', 'caps15']
    R = {k: dict(fr.get(k, {})) for k in ['subtimes', 'scenetimes', 'sceneextra', 'durs']}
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
        nsc = CUTS[cut][1]; sc = [0.0] + [round(starts[j] - 0.45, 2) for j in range(1, nsc)]
        extra = {}
        if cut == 'main90': extra['logoAt'] = round(starts[13] - sc[-1] - 0.6, 2)
        else: extra['logoAt'] = round(max(1.6, end + 0.1 - sc[-1]), 2)
        logo_abs = sc[-1] + extra['logoAt'] + 0.4
        mpath = os.path.join(HERE, f'musique_{cut}.wav'); music(dur, sc[1:], round(logo_abs, 2), mpath)
        # mix avec baisse de la musique sous la voix
        v, _ = sf.read(vpath, dtype='float32'); m, _ = sf.read(mpath, dtype='float32')
        n = min(len(v), len(m)); v = v[:n]; m = m[:n]
        act = np.zeros(n, np.float32)
        for a, b in times: act[int(max(0, a - 0.25) * SR):int(min(n / SR, b + 0.15) * SR)] = 1
        kk = int(0.4 * SR); act = np.convolve(act, np.ones(kk) / kk, 'same')
        g = 1 - act * (1 - 10 ** (-13 / 20))
        mix = m * g[:, None] * 0.85 + v[:, None] * 1.0
        sf.write(os.path.join(HERE, f'mix2_{cut}.wav'), mix, SR)
        R['subtimes'][cut] = times; R['scenetimes'][cut] = sc; R['sceneextra'][cut] = extra; R['durs'][cut] = dur
        words = sum(len(t.split()) for t in TEXTS[cut]); speech = sum(len(y) for y in segs) / SR
        print(f'{cut}: durée {dur}s, voix finit à {end:.1f}s, échelle {ls}, {words} mots, débit {words / speech * 60:.0f} mots/min')
        print('   scènes', sc, extra)
    fr.update(R); fr['scenelist'] = SCENELIST; fr['subs_vo'] = dict(fr.get('subs_vo', {}), **{k: TEXTS[k] for k in ONLY}); fr['anim'] = ANIM
    json.dump(fr, open(FRP, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
