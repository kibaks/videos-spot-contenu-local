# Film pédagogique : montage calé sur la voix, minutage des mots, amplitude (bouche de Kalala), musique et mixage.
#   PED=<dossier de travail : textes.json, voix/*.wav> python3 voix_film.py mots     → mots.json (transcription, contrôle du texte)
#   PED=… python3 voix_film.py montage                                               → film.json
#   PED=… ALIGNEUR=<modèle mms-300m-1130-forced-aligner> python voix_film.py lettres   → levres_temps.json (lèvres de Kalala)
#   PED=… python3 voix_film.py mix                                                   → <PED>/mix_<montage>.wav
# Les prises de voix (titulaire d'accord) ne sont jamais versionnées.
import json, os, re, subprocess, sys, unicodedata, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ['PED']; SR = 48000; OUT = os.path.join(HERE, 'film.json')
INST = os.path.join(HERE, '../tts/voix_clone_inst')
T = json.load(open(f'{D}/textes.json', encoding='utf8')); TX = {k: t for k, t, _ in T}
PRISE = json.load(open(f'{D}/prises.json')) if os.path.exists(f'{D}/prises.json') else {}   # prise retenue par phrase (0 par défaut)
TX.update(f1='Le Contenu local : pour l’émergence de la classe moyenne, créons des champions nationaux.', f2='Un message de l’ARMP.')
# LG=ln|sw|kg|lu : même montage dans une autre langue ; textes dans <PED>/lang/textes.json, voix dans <PED>/lang/vc ou <PED>/lang/sw
LG = os.environ.get('LG', ''); S_ = '_' + LG if LG else ''; TEMPS = os.path.join(HERE, f'levres_temps{S_}.json')
if LG:
    L_ = json.load(open(f'{D}/lang/textes.json', encoding='utf8'))[LG]; MARQ = {k: d for k, _, d in L_}; T = [(k, a, re.sub(r'\{\w+\}', '', d)) for k, a, d in L_]; TX = {k: a for k, a, _ in T}; OUT = os.path.join(HERE, f'film_{LG}.json')
SC = {'intro': ['p00'], 'def': ['p01'], 'qui': ['p02'], 'entreprise': ['p03', 'p04'], 'marches': ['p05'], 'emploi': ['p06', 'p07'], 'achats': ['p08'], 'plan': ['p09'],
      'capital': ['p10'], 'sanctions': ['p11'], 'aide': ['p12'], 'date': ['p13'], 'fin': ['f1', 'f2']}
CUTS = {'film': list(SC), 'cap_entreprise': ['entreprise', 'date', 'fin'], 'cap_marches': ['marches', 'date', 'fin'], 'cap_emploi': ['emploi', 'date', 'fin'],
        'cap_achats': ['achats', 'date', 'fin'], 'cap_plan': ['plan', 'capital', 'date', 'fin']}

# FILM=v3 : film organisé par obligations, avec les articles de la loi (film_v3.json, scenes_v3.js)
if os.environ.get('FILM') == 'v3':
    OUT = os.path.join(HERE, 'film_v3.json'); TEMPS = os.path.join(HERE, 'levres_temps_v3.json')
    SC = {'intro': ['p00'], 'defloi': ['q00'], 'def3': ['q01'], 'qui': ['p02'], 'autorite': ['q03'], 'regul': ['q04'], 'sommaire': ['q05'], 'national': ['q06'], 'triennal': ['q07'], 'achats': ['p08'], 'marches': ['p05'], 'entreprise': ['p03', 'p04'], 'elig': ['q12'], 'emploi': ['p06', 'p07'],
          'techno': ['q14'], 'capital': ['p10'], 'accomp': ['q16'], 'sanctions': ['p11'], 'pratique': ['q18'], 'date': ['p13'], 'fin': ['f1', 'f2']}
    CUTS = {'film': list(SC), 'cap_definition': ['defloi', 'def3', 'qui', 'date', 'fin'], 'cap_plan': ['national', 'triennal', 'date', 'fin'], 'cap_achats': ['achats', 'date', 'fin'], 'cap_marches': ['marches', 'date', 'fin'], 'cap_entreprise': ['entreprise', 'elig', 'date', 'fin'],
            'cap_emploi': ['emploi', 'date', 'fin'], 'cap_technologies': ['techno', 'date', 'fin'], 'cap_capital': ['capital', 'date', 'fin'], 'cap_pratique': ['pratique', 'date', 'fin']}

def chemin(k):
    if LG: return next(p for p in (f'{D}/lang/vc/{LG}_{k}.wav', f'{D}/lang/{LG}/{k}_{PRISE.get(LG + k, 0)}.wav') if os.path.exists(p))
    return f'{INST}/main90_{ {"f1": 11, "f2": 12}[k]}.wav' if k[0] == 'f' else f'{D}/voix/{k}_{PRISE.get(k, 0)}.wav'
DUREE = json.load(open(f'{D}/duree.json')) if os.path.exists(f'{D}/duree.json') else {}
FIN = {k: w[-1][1][-1] for k, w in json.load(open(TEMPS)).items()} if LG and os.path.exists(TEMPS) else {}
def voix(k):
    x, r = sf.read(chemin(k), dtype='float32'); x = x if x.ndim == 1 else x.mean(1)
    i = np.where(np.abs(x) > .012)[0]; a, b = max(0, i[0] - int(.02 * r)), min(len(x), i[-1] + int(.08 * r))
    M = json.load(open(f'{D}/mots.json')) if os.path.exists(f'{D}/mots.json') else {}
    if LG:
        if FIN.get(k) and sys.argv[1] != 'lettres': b = min(b, a + int((FIN[k] + .3) * r))
    elif k in M and M[k]: b = min(b, int((M[k][-1][2] + .3) * r))      # coupe les bruits parasites après le dernier mot
    y = x[a:b].copy(); n = int(.03 * r); y[-n:] *= np.linspace(1, 0, n); y = np.interp(np.arange(0, len(y), r / SR), np.arange(len(y)), y).astype(np.float32)
    act = np.abs(y) > .02; y = y * (.085 / np.sqrt((y[act] ** 2).mean()))
    if k in DUREE: n = int(round(DUREE[k] * SR)); y = y[:n] if len(y) >= n else np.concatenate([y, np.zeros(n - len(y), y.dtype)])   # phrase remplacée : même créneau que l'ancienne
    return y, a / r
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('’', "'").replace("'", ' ').replace('-', ' ')) if not unicodedata.combining(c)))

if sys.argv[1] == 'mots':
    from faster_whisper import WhisperModel
    m = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=3, local_files_only=True); P = f'{D}/mots.json'; M = json.load(open(P)) if os.path.exists(P) else {}
    for k in sys.argv[2:] or [k for k in TX if k not in M and os.path.exists(chemin(k))]:
        x, r = sf.read(chemin(k), dtype='float32'); x = x if x.ndim == 1 else x.mean(1); x = np.interp(np.arange(0, len(x), r / 16000), np.arange(len(x)), x).astype(np.float32)
        s, _ = m.transcribe(x, language='fr', beam_size=5, word_timestamps=True); w = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for g in s for x in (g.words or [])]
        M[k] = w; print(k, ' '.join(x[0] for x in w), flush=True); json.dump(M, open(P, 'w'), ensure_ascii=False)
if sys.argv[1] == 'montage':
    if LG:
        LT = json.load(open(TEMPS)); cues = {}; f_ = lambda s: norm(re.sub(r'\{\w+\}', '', s)).split()
        for k, d in MARQ.items(): cues[k] = {m.group(1): round(LT[k][len(f_(d[:m.start()]))][1][0], 2) for m in re.finditer(r'\{(\w+)\}', d)}
    M = json.load(open(f'{D}/mots.json')); env = {}; mots = {}; dur = {}
    PARLE = {k: s for k, _, s in T}
    for k in TX:
        y, off = voix(k); dur[k] = len(y) / SR; n = SR // 25; e = np.array([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(0, len(y), n)])
        e = np.clip((e - .012) / .16, 0, 1) ** .7; e = np.convolve(np.pad(e, 1, mode='edge'), [.22, .56, .22], 'valid'); env[k] = [round(float(v), 2) for v in e]
        if LG: continue
        # mots du texte dit, alignés sur la transcription (repères par position quand elle diverge)
        W = [[x, a - off, b - off] for w, a, b in M[k] for x in norm(w).split()]; S = norm(PARLE.get(k, TX[k])).split()
        import difflib
        t = {}
        for a, b, c in difflib.SequenceMatcher(None, S, [w[0] for w in W], autojunk=False).get_matching_blocks():
            for i in range(c): t[a + i] = W[b + i][1]
        t.setdefault(0, 0); ks = sorted(t); mots[k] = [[s, round(max(0, float(np.interp(i, ks + [len(S)], [t[j] for j in ks] + [dur[k]]))), 2)] for i, s in enumerate(S)]
    cuts = {}
    for c, L in CUTS.items():
        t = 0; items = []; scenes = []
        for j, s in enumerate(L):
            scenes.append(dict(n=s, t0=round(max(0, t), 2))); t += .75 if j == 0 else .8
            for q, k in enumerate(SC[s]):
                if q: t += .35
                items.append(dict(id=k, v0=round(t, 3), v1=round(t + dur[k], 3), txt=TX[k])); t += dur[k]
            t += {'fin': 2.2, 'date': .9, 'entreprise': .9}.get(s, .6)
        cuts[c] = dict(dur=round(np.ceil(t * 25) / 25, 2), scenes=scenes, items=items); print(c, cuts[c]['dur'], 's')
    json.dump(dict(cuts=cuts, env=env, mots=mots, **({'cues': cues} if LG else {})), open(OUT, 'w', encoding='utf8'), ensure_ascii=False)
if sys.argv[1] == 'lettres':      # place chaque lettre sur le son (alignement CTC, modèle MMS multilingue) → levres_temps.json
    import torch, torchaudio; from transformers import Wav2Vec2ForCTC
    torch.set_num_threads(4); A = os.environ['ALIGNEUR']; m = Wav2Vec2ForCTC.from_pretrained(A).eval(); VO = json.load(open(A + '/vocab.json')); O = {}; dit = {k: s for k, _, s in T}
    for k in TX:
        y, _ = voix(k); x = np.interp(np.arange(0, len(y), SR / 16000), np.arange(len(y)), y).astype(np.float32); x = (x - x.mean()) / (x.std() + 1e-7); mots = norm(dit.get(k, TX[k])).split(); L = [c for w in mots for c in w]
        with torch.inference_mode(): e = torch.log_softmax(m(torch.from_numpy(x)[None]).logits, -1)
        ali, sc = torchaudio.functional.forced_align(e, torch.tensor([[VO[c] for c in L]], dtype=torch.int32), blank=0); sp = torchaudio.functional.merge_tokens(ali[0], sc[0].exp()); r = len(x) / 16000 / e.shape[1]; assert len(sp) == len(L), k
        i = 0; W = []
        for w in mots: W.append([w, [round((s.start + s.end) / 2 * r, 3) for s in sp[i:i + len(w)]]]); i += len(w)
        O[k] = W; print(k, round(float(np.mean([s.score for s in sp])), 2), W[0], W[-1], flush=True)
    json.dump(O, open(TEMPS, 'w'), ensure_ascii=False)
if sys.argv[1] == 'mix':
    J = json.load(open(OUT, encoding='utf8')); RP = f'{D}/reperes{S_}.json'; PO = json.load(open(RP)) if os.path.exists(RP) else {}
    for c in sys.argv[2:] or CUTS:
        C = J['cuts'][c]; n = int(C['dur'] * SR); v = np.zeros(n, np.float32); act = np.zeros(n, np.float32)
        for i in C['items']:
            y, _ = voix(i['id']); a = int(i['v0'] * SR); y = y[:n - a]; v[a:a + len(y)] += y; act[max(0, a - SR // 4):a + len(y) + SR // 8] = 1
        w = f'{D}/_{LG}{c}'; sf.write(w + 'v.wav', v, SR)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w + 'v.wav', '-af', 'highpass=f=70,equalizer=f=3000:t=q:w=1.5:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=2,alimiter=limit=0.9', '-ar', str(SR), w + 'p.wav'], check=True)
        subprocess.run(['python3', os.path.join(HERE, '../music_trad.py'), str(C['dur']), json.dumps([s['t0'] for s in C['scenes'][1:]]), str(round(C['items'][-1]['v0'], 2)), w + 'm.wav'], check=True, cwd=os.path.join(HERE, '..'))
        p, _ = sf.read(w + 'p.wav', dtype='float32'); m, _ = sf.read(w + 'm.wav', dtype='float32'); m = m if m.ndim == 2 else np.stack([m, m], 1); q = min(n, len(m), len(p))
        cs = np.cumsum(np.pad(act, (9600, 9601))); g = (cs[19200:19200 + q] - cs[:q]) / 19200; g = 1 - np.clip(g, 0, 1) * (1 - 10 ** (-11 / 20))
        fx = np.zeros(q, np.float32); tt = np.arange(int(.16 * SR)) / SR
        for t in PO.get(c, []):      # apparition d'une carte : petit son boisé discret
            y = (np.sin(2 * np.pi * (520 + 380 * np.exp(-tt * 60)) * tt) * np.exp(-tt * 34)).astype(np.float32) * .1; a = int(t * SR); y = y[:max(0, q - a)]; fx[a:a + len(y)] += y
        sf.write(w + 'x.wav', m[:q] * g[:, None] * .7 + (p[:q] + fx)[:, None], SR)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w + 'x.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', f'{D}/mix{S_}_{c}.wav'], check=True)
        for e in 'vpmx': os.remove(f'{w}{e}.wav')
        print('mix', c, C['dur'])
