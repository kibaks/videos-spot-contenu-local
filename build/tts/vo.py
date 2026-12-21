# Voix off témoin (synthèse Kokoro, voix ff_siwis) calée sur le montage.
# Produit : mix_<cut>.wav (musique + voix, musique baissée sous la voix), mix_<cut>_voix_seule.wav
# et écrit dans ../i18n/fr.json les temps réels des sous-titres et des scènes (subtimes / scenetimes).
import json, re, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR = 48000
src = open('../spot.html', encoding='utf8').read()
CUTS = {}
for cut in ['main90', 'tv30', 'caps15']:
    m = re.search(cut + r":\{dur:(\d+), scenes:\[([\s\S]*?)\n \], subs:\[([\s\S]*?)\n \]\}", src)
    scenes = [float(x) for x in re.findall(r"\['\w+',([\d.]+),'", m.group(2))]
    wins = [(float(a), float(b)) for a, b in re.findall(r"\[([\d.]+),([\d.]+),'", m.group(3))]
    CUTS[cut] = (int(m.group(1)), scenes, wins)
fr = json.load(open('../i18n/fr.json', encoding='utf8'))
# phrase -> scène (index de la phrase qui ouvre chaque scène)
SCENE_SENT = {'main90': list(range(13)), 'tv30': list(range(7)), 'caps15': [0, 1, 2]}
CFG = {'main90': dict(gap=0.3, tail=2.2, speeds=[1.0, 1.04, 1.08, 1.12]),
       'tv30':   dict(gap=0.15, tail=0.45, speeds=[1.08, 1.12, 1.16, 1.2, 1.24]),
       'caps15': dict(gap=0.15, tail=0.35, speeds=[1.1, 1.14, 1.18, 1.22, 1.26])}

def speakable(t):
    for a, b in [('n° 26/018', 'numéro vingt-six, zéro dix-huit'), ('30 juin 2026', 'trente juin deux mille vingt-six'),
                 ('1er janvier 2027', 'premier janvier deux mille vingt-sept'), (' — ', ', '), ('’', "'"), (' ;', ','),
                 ('ARMP', 'a erre emme pé'), ('ARSP', 'a erre esse pé'), ('RDC', 'erre dé cé')]:
        t = t.replace(a, b)
    return t

k = Kokoro('kokoro-v1.0.onnx', 'voices-v1.0.bin')
CACHE = {}
def tts(text, speed):
    key = (text, speed)
    if key not in CACHE:
        s, sr = k.create(text, voice='ff_siwis', speed=speed, lang='fr-fr')
        s = np.asarray(s, dtype=np.float32)
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else s
        x = np.arange(len(s)); xi = np.arange(0, len(s), sr / SR)
        CACHE[key] = np.interp(xi, x, s).astype(np.float32)
    return CACHE[key]

def layout(cut):
    dur, scenes, wins = CUTS[cut]; c = CFG[cut]; texts = fr['subs'][cut]
    for sp in c['speeds']:
        segs = [tts(speakable(t), sp) for t in texts]
        starts = []; prev = -1
        for (a, b), y in zip(wins, segs):
            st = max(a, prev + c['gap']); starts.append(st); prev = st + len(y) / SR
        if prev <= dur - c['tail']:
            break
    else:
        starts = []; prev = -1
        for (a, b), y in zip(wins, segs):
            st = prev + 0.08 if starts else a; starts.append(st); prev = st + len(y) / SR
    return sp, segs, starts

def build(cut):
    dur, scenes, wins = CUTS[cut]
    sp, segs, starts = layout(cut)
    N = int(dur * SR); vo = np.zeros(N, np.float32); times = []
    for st, y in zip(starts, segs):
        i = int(st * SR); y = y[:max(0, N - i)]; vo[i:i + len(y)] += y
        times.append([round(st - 0.05, 2), round(st + len(y) / SR + 0.3, 2)])
    for j in range(len(times) - 1): times[j][1] = min(times[j][1], times[j + 1][0] - 0.02)
    times[-1][1] = min(times[-1][1], dur - 0.2)
    sc = []
    for j, sidx in enumerate(SCENE_SENT[cut]):
        t = 0.0 if j == 0 else round(starts[sidx] - 0.35, 2)
        if sc: t = max(t, sc[-1] + 2.0)
        sc.append(t)
    extra = {}
    if cut == 'main90':
        extra['logoAt'] = round(starts[13] - sc[-1] - 0.45, 2)
    return sp, vo, times, sc, extra, segs, starts

def mix(cut, music_wav, out):
    sp, vo, times, sc, extra, segs, starts = build(cut)
    m, sr = sf.read(music_wav, dtype='float32'); N = len(vo); m = m[:N]
    act = np.zeros(N, np.float32)
    for a, b in times: act[int(max(0, a - 0.2) * SR):int(min(N / SR, b + 0.1) * SR)] = 1
    kk = int(0.35 * SR); act = np.convolve(act, np.ones(kk) / kk, 'same')
    g = 1 - act * (1 - 10 ** (-12 / 20))
    vo_n = vo / (np.abs(vo).max() + 1e-9) * 0.9
    sf.write(out, m * g[:, None] * 0.9 + vo_n[:, None], SR)
    sf.write(out.replace('.wav', '_voix_seule.wav'), vo_n, SR)
    end = starts[-1] + len(segs[-1]) / SR
    return sp, times, sc, extra, end

if __name__ == '__main__':
    ST, SC, EX = {}, {}, {}
    for cut, mw in [('main90', '../audio/m90_raw.wav'), ('tv30', '../audio/m30_raw.wav'), ('caps15', '../audio/m15_raw.wav')]:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mw, '-ar', '48000', 'tmp_m.wav'], check=True)
        sp, times, sc, extra, end = mix(cut, 'tmp_m.wav', f'mix_{cut}.wav')
        ST[cut], SC[cut], EX[cut] = times, sc, extra
        print(cut, 'débit', sp, 'fin de la voix', round(end, 2), '/', CUTS[cut][0], 's')
        print('  scènes', CUTS[cut][1], '->', sc, extra)
    fr['subtimes'] = ST; fr['scenetimes'] = SC; fr['sceneextra'] = EX
    json.dump(fr, open('../i18n/fr.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
