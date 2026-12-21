# Musique traditionnelle instrumentale d'inspiration congolaise (composition originale, synthèse) :
# likembe (lamellophone) en ostinato pentatonique 12/8, ngoma (tambours), hochet, clave en bois, nappe douce.
# Usage : python3 music_trad.py <durée> '<[temps des coupes]>' <temps logo> <sortie.wav>
import numpy as np, sys, json, wave
SR = 48000
rng = np.random.default_rng(11)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def likembe(f, dur=1.4, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    # lame métallique : partiels inharmoniques + léger grésillement (capsules de métal)
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
         + 0.35 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 6)
         + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 18)
         + 0.08 * np.sin(2 * np.pi * f * 8.9 * t) * np.exp(-t * 30))
    buzz = rng.standard_normal(len(t)) * np.exp(-t * 9) * 0.05 * (1 + np.sin(2 * np.pi * f * t))
    y = (y + buzz) * np.minimum(1, t / 0.003)
    return y * amp

def ngoma(kind):
    t = np.arange(int(0.45 * SR)) / SR
    if kind == 'bass':
        return np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 25)) * t) * np.exp(-t * 7)
    if kind == 'open':
        return (np.sin(2 * np.pi * (170 + 30 * np.exp(-t * 40)) * t) * np.exp(-t * 11)
                + 0.3 * np.sin(2 * np.pi * 340 * t) * np.exp(-t * 20))
    n = rng.standard_normal(len(t)); n = np.diff(n, prepend=0)   # slap
    return (n * np.exp(-t * 45) * 0.6 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 35) * 0.5)

def clave():
    t = np.arange(int(0.12 * SR)) / SR
    return (np.sin(2 * np.pi * 1900 * t) + 0.5 * np.sin(2 * np.pi * 2900 * t)) * np.exp(-t * 60)

def hochet():
    t = np.arange(int(0.09 * SR)) / SR
    n = np.diff(rng.standard_normal(len(t)), prepend=0)
    return n * np.sin(np.pi * t / t[-1]) * 0.5

def synth(dur, cuts, logo_t, out):
    N = int(dur * SR); L = np.zeros(N); R = np.zeros(N)
    def add(sig, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i >= N or i < 0: return
        s = sig[:N - i] * g
        L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))
    pulse = 0.2; cyc = 12 * pulse            # 12/8, ~ 100 noires pointées/min
    P = [62, 64, 66, 69, 71]                  # pentatonique de ré : ré mi fa# la si
    # deux mains du likembe qui s'entrecroisent (graves / aigus), 12 pulsations
    low = [0, None, 3, None, 0, None, 2, None, 3, None, 1, None]
    high = [None, 4, None, 2, None, 4, None, 3, None, 2, None, 4]
    # cycle harmonique implicite : variation de la main gauche toutes les 2 mesures
    shifts = [0, 0, -2, -2, 1, 1, 0, -1]
    bell = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1]   # motif de cloche 12/8 classique
    intro = 2 * cyc; end = logo_t - 0.05
    nb = int(np.ceil(dur / cyc)) + 1
    for b in range(nb):
        t0 = b * cyc
        if t0 >= end: break
        sh = shifts[(b // 2) % len(shifts)]
        for k in range(12):
            t = t0 + k * pulse
            if t >= end: break
            sw = 0.012 if k % 2 else 0.0     # léger balancement
            if low[k] is not None:
                m = P[(low[k] + sh) % 5] - 12 + (12 if (low[k] + sh) >= 5 else 0)
                add(likembe(mf(m)), t + sw, 0.22, pan=-0.2)
            if high[k] is not None:
                add(likembe(mf(P[high[k]] + 12), 1.0), t + sw, 0.14, pan=0.25)
            if t0 >= intro:
                if bell[k]: add(clave(), t, 0.05, pan=0.35)
                add(hochet(), t + sw, 0.06 if k % 3 == 0 else 0.035, pan=-0.35)
        if t0 >= intro:
            # ngoma : basse sur 1 et 7, tons ouverts et claqués
            for k, kind, g in [(0, 'bass', .45), (6, 'bass', .35), (3, 'open', .18), (4, 'open', .14),
                               (9, 'slap', .12), (10, 'open', .16), (11, 'slap', .08)]:
                if t0 + k * pulse < end: add(ngoma(kind), t0 + k * pulse, g)
        # nappe douce (bourdon ré-la) pour lier
        ln = cyc + 0.6; tt = np.arange(int(ln * SR)) / SR
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (ln - tt) / 0.8)
        pad = sum(np.sin(2 * np.pi * mf(m) * tt) for m in (38, 45, 50)) * env / 3
        add(pad, t0, 0.07)
    # transitions : souffle doux
    for c in cuts:
        if c < 0.5: continue
        wl = 0.7; wt = np.arange(int(wl * SR)) / SR
        y = np.convolve(rng.standard_normal(len(wt)), np.ones(20) / 20, 'same') * np.sin(np.pi * wt / wl) ** 2
        add(y, c - wl * 0.55, 0.18)
    # final : likembe en arpège + ngoma grave sur le logo
    for i, m in enumerate([50, 57, 62, 66, 69, 74]):
        add(likembe(mf(m), 3.0), logo_t + i * 0.09, 0.2)
    add(ngoma('bass'), logo_t, 0.6)
    # espace (réverbération légère)
    d1, d2 = int(0.11 * SR), int(0.23 * SR)
    L2 = L.copy(); R2 = R.copy()
    L2[d1:] += 0.18 * R[:-d1]; R2[d2:] += 0.18 * L[:-d2]
    L, R = L2, R2
    t = np.arange(N) / SR; fo = np.minimum(1, (dur - t) / 1.2); fi = np.minimum(1, t / 0.3)
    L *= fo * fi; R *= fo * fi
    m = max(np.abs(L).max(), np.abs(R).max()); L /= m * 1.12; R /= m * 1.12
    d = (np.stack([L, R], 1) * 32767).astype('<i2')
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

if __name__ == '__main__':
    synth(float(sys.argv[1]), json.loads(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
