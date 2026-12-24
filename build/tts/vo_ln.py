# Voix off LINGALA (projet, à faire valider par un locuteur natif). Écrit seulement i18n/ln.json et tts/mix_ln_<cut>.wav.
# 1. phrases lingala : modèle libre multilingual-tts/VITS-OpenBible-Lingala (CC BY-SA 4.0), un fichier par fragment ;
# 2. titres officiels, n° de la loi, « Contenu local », « ARMP », « ARSP » : repris des prises françaises déjà validées ;
# 3. chaque phrase est assemblée, puis portée au timbre du titulaire (Chatterbox VC, accord donné) ; 4. montage et mixage.
#   LN_DIR=<dossier de travail> python3 vo_ln.py assemble   →  phrases/<cut>_NN.wav + reperes.json   (puis conversion → phrases_vc/)
#   LN_DIR=<dossier de travail> python3 vo_ln.py mix
import json, os, sys, types, numpy as np, soundfile as sf
sys.modules.setdefault('piper_voice', types.SimpleNamespace(say=None))   # voix Piper inutile ici
import vo2
D = os.environ['LN_DIR']; HERE = vo2.HERE; SR = 48000; LNP = os.path.join(HERE, '../i18n/ln.json'); FRV = os.path.join(HERE, 'voix_clone_inst')
# coupes relevées sur le signal (énergie et sifflantes) : les minutages de Whisper sont environ 0,15 s en retard
CLF, CLD = ('main90_02', 15.855, 16.72), ('main90_11', .215, 1.06)     # « Contenu local » : fin, début de phrase
PR, PM, LOI = ('main90_02', .885, 4.52), ('main90_02', 5.51, 9.33), ('main90_02', 11.69, 15.58)
MI1, MI2 = ('main90_09', 1.605, 4.42), ('main90_09', 4.42, 6.74)
ARMP, ARSP, CM = ('main90_12', .865, 1.42), ('tv30_04', 4.265, 4.80), ('main90_11', 2.165, 2.88)
PRC = ('tv30_00', .785, 2.96)   # « Président de la République, Chef de l'État »
DEV = ['f/mpoete', CM, 'f/ekola']
# une phrase = une liste de lignes de sous-titres ; une ligne = une liste de fragments (texte lingala ou extrait français) ; nombre = silence
S = {
 'main90': [[['b/m0']], [['b/m1']], [['b/m2a', PR, .2], ['b/m2b', PM, .25], ['b/m2c', LOI, 'b/m2d', CLF]], [[CLD, 'b/m3a', .2], ['b/m3b']],
            [['b/m4a', .3], ['b/m4b']], [['b/m5', CLF]], [['f/m6']], [['b/m7']], [['f/m8x']],
            [['f/m9a', MI1], [MI2, .2], [CLD, 'f/m9b', ARMP, 'f/m9b2', .2, 'f/m9c', ARSP, 'f/m9c2']], [['b/m10']], [[CLD, .15] + DEV], [['f/m12', ARMP]]],
 'tv30': [[['b/m2a', PRC, .2], ['b/m2c', 'b/m2d', CLF]], [['b/t1']], [['f/t2', CLF]], [['f/t3']], [['f/t4', ARMP, 'f/mpe', ARSP]], [DEV]],
 'caps15': [[['b/t1']], [['b/c1']], [DEV]]}
SL = {'main90': [['potentiel', 0, 'potentiel'], ['potentiel', 0, 'potentiel2'], ['patronage', 0, 'st_pat', {}], ['piliers', 0, 'piliers', {'first': .7, 'gap': .85}],
                 ['entrepreneurs', 0, 'entrepreneurs', {'stepsAt': [2.1, 2.55, 3.0]}], ['autorites', 0, 'autorites', {'first': .9, 'gap': .45}], ['partenariats', 0, 'partenariats'],
                 ['investisseurs', 0, 'investisseurs'], ['date', 0, 'date'], ['coordination', 0, 'st_coo', {}], ['ensemble', 0, 'ensemble'], ['fin', 0, 'fin', {}]],
      'tv30': [['patronage', 0, 'st_pat', {}], ['entrepreneurs', 0, 'tv_ent', {'stepsAt': [.6, .85, 1.1]}], ['autorites', 0, 'tv_aut', {'first': .7, 'gap': .35}], ['investisseurs', 0, 'investisseurs'], ['date', 0, 'tv_date'], ['fin', 0, 'fin', {}]],
      'caps15': [['entrepreneurs', 0, 'cap_ent', {'stepsAt': [1.0, 1.3, 1.6]}], ['date', 0, 'cap_date'], ['fin', 0, 'fin', {}]]}
CFG = {'main90': (.7, .36, 2.4), 'tv30': (.4, .3, 1.8), 'caps15': (.5, .45, 1.4)}   # début, pause mini, fin
DUR = {'main90': 90, 'tv30': 30, 'caps15': 15}

def rs(x, r): return np.interp(np.arange(0, len(x), r / SR), np.arange(len(x)), x).astype(np.float32)
def frag(k):
    if isinstance(k, str): x, r = sf.read(f'{D}/{k}_vn.wav', dtype='float32')
    else:
        x, r = sf.read(f'{FRV}/{k[0]}.wav', dtype='float32'); x = x if x.ndim == 1 else x.mean(1)
        def creux(t):   # coupe au creux d'énergie le plus proche
            t = min(t, len(x) / r - .02)
            c = [(np.sqrt(np.mean(x[max(0, int((u - .01) * r)):int((u + .01) * r) + 1] ** 2)), u) for u in np.arange(max(0, t - .015), min(len(x) / r, t + .016), .005)]
            return min(c)[1]
        x = x[int(creux(k[1]) * r):int(creux(k[2]) * r)]
    x = rs(x, r); a = np.abs(x); i = np.where(a > .02 * a.max())[0]; x = x[max(0, i[0] - 480):i[-1] + 1440].copy()
    x *= .09 / np.sqrt(np.mean(x[np.abs(x) > .05 * a.max()] ** 2)); n = 384; w = np.linspace(0, 1, n); x[:n] *= w; x[-n:] *= w[::-1]
    return x

def assemble():
    os.makedirs(f'{D}/phrases', exist_ok=True); R = {}
    for c, P in S.items():
        for i, lines in enumerate(P):
            y = [np.zeros(4800, np.float32)]; t = 4800; L = []
            for ln in lines:
                m = []
                for k in ln:
                    if isinstance(k, float): x = np.zeros(int(k * SR), np.float32)
                    else: x = np.concatenate([frag(k), np.zeros(int(.045 * SR), np.float32)]); m.append(t / SR)
                    y.append(x); t += len(x)
                L.append(m + [t / SR])
            y.append(np.zeros(4800, np.float32)); y = np.concatenate(y); sf.write(f'{D}/phrases/{c}_{i:02d}.wav', np.clip(y, -.99, .99), SR); R[f'{c}_{i:02d}'] = dict(L=L, d=len(y) / SR)
        print(c, 'parole', round(sum(R[k]['d'] - .2 for k in R if k.startswith(c)), 1), 's')
    json.dump(R, open(f'{D}/reperes.json', 'w'))

def mix():
    R = json.load(open(f'{D}/reperes.json')); o = json.load(open(LNP, encoding='utf8')); vo2.CLONE = f'{D}/phrases_vc'
    for c, P in S.items():
        lead, pm, tail = CFG[c]; dur = DUR[c]; n = len(P)
        for sp in [1.0, 1.03, 1.06, 1.09, 1.12, 1.15]:
            seg = [vo2.load_clone(c, i, sp) for i in range(n)]; room = dur - lead - tail - sum(map(len, seg)) / SR
            if room >= (n - 1) * pm: break
        pause = min(.9, room / (n - 1)); st = []; t = lead
        for y in seg: st.append(t); t += len(y) / SR + pause
        end = st[-1] + len(seg[-1]) / SR; assert end < dur - .8, (c, end)
        vo = np.zeros(int(dur * SR), np.float32)
        for s, y in zip(st, seg): i = int(s * SR); vo[i:i + len(y)] += y[:len(vo) - i]
        vo /= np.abs(vo).max(); vp = f'{D}/voix_{c}.wav'; vo2.process(vo, vp)
        at = lambda i, j, k: st[i] + (R[f'{c}_{i:02d}']['L'][j][k] - .1) / sp     # instant du fragment k de la ligne j
        times = []
        for i, lines in enumerate(P):
            for j in range(len(lines)): times.append([round(at(i, j, 0) - .05, 2), round(at(i, j, -1) + (.3 if j == len(lines) - 1 else 0), 2)])
        for a, b in zip(times, times[1:]): a[1] = round(min(a[1], b[0] - .02), 2)
        times[-1][1] = min(times[-1][1], dur - .2)
        sl = json.loads(json.dumps(SL[c])); sc = [0.0] + [round(st[j] - .45, 2) for j in range(1, len(sl))]; A = vo2.ANIM; rel = lambda t, j: round((t - .3 - sc[j]) / A, 2)
        for j, s in enumerate(sl):
            if s[2] == 'st_pat': s[3] = {'pmAt': rel(at(j, 1, 0), j), 'lawAt': rel(at(j, 2, 0), j)} if c == 'main90' else {'lawAt': rel(at(j, 1, 0), j)}
            if s[2] == 'st_coo': s[3] = {'pAt': rel(at(j, 2, 2), j), 'rAt': rel(at(j, 2, 5), j)}
        ex = {'logoAt': round(st[-1] - sc[-1] - .6 if c == 'main90' else max(1.6, end - .4 - sc[-1]), 2)}
        mp = f'{D}/musique_{c}.wav'; vo2.music(dur, sc[1:], round(sc[-1] + ex['logoAt'] + .4, 2), mp)
        v, _ = sf.read(vp, dtype='float32'); m, _ = sf.read(mp, dtype='float32'); N = min(len(v), len(m)); act = np.zeros(N, np.float32)
        for a, b in times: act[int(max(0, a - .25) * SR):int(min(N / SR, b + .15) * SR)] = 1
        g = 1 - vo2.smooth(act, int(.4 * SR)) * (1 - 10 ** (-13 / 20)); sf.write(f'{HERE}/mix_ln_{c}.wav', m[:N] * g[:, None] * .85 + v[:N, None], SR)
        assert len(times) == len(o['subs'][c]), (c, len(times), len(o['subs'][c]))
        for k, val in dict(subtimes=times, scenetimes=sc, sceneextra=ex, scenelist=sl, durs=dur).items(): o[k][c] = val
        print(f'{c}: vitesse {sp}, pause {pause:.2f}, fin {end:.1f}/{dur}', sc, [s[3] for s in sl if s[2] in ('st_pat', 'st_coo')], ex)
    o['voix'] = 'ln'; json.dump(o, open(LNP, 'w', encoding='utf8'), ensure_ascii=False, indent=1)   # « voix » : minutages propres, ne plus recopier ceux du français

if __name__ == '__main__': {'assemble': assemble, 'mix': mix}[sys.argv[1]]()
