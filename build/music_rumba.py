# Musique rythmée d'inspiration rumba / sebene congolaise (composition originale, synthèse).
# Usage : python3 music_rumba.py <durée> '<[temps des coupes]>' <temps logo> <sortie.wav>
import numpy as np, sys, json, wave
SR = 48000
rng = np.random.default_rng(7)

def ks(freq, dur, bright=0.5, decay=0.996, amp=1.0):
    """Corde pincée Karplus-Strong vectorisée par périodes."""
    OS = 4; SRo = SR * OS
    n = int(dur * SRo); N = max(2, int(round(SRo / freq - 0.5)))
    buf = rng.uniform(-1, 1, N)
    # excitation adoucie (médiator) : filtrage passe-bas de l'excitation
    for _ in range(int((1 - bright) * 4)): buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n + N); out[:N] = buf
    i = N
    while i < n + N:
        prev = out[i - N:i]
        blk = decay ** (1 / OS) * 0.5 * (prev + np.concatenate(([out[i - N - 1] if i - N - 1 >= 0 else 0], prev[:-1])))
        m = min(N, n + N - i); out[i:i + m] = blk[:m]; i += m
    y = out[N:N + n] * amp
    y = y[:len(y) // OS * OS].reshape(-1, OS).mean(1)  # retour à 48 kHz
    n = len(y)
    env = np.minimum(1, np.arange(n) / (0.002 * SR)); env *= np.minimum(1, (n - np.arange(n)) / (0.02 * SR))
    return y * env

mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def synth(dur, cuts, logo_t, out):
    N = int(dur * SR); L = np.zeros(N); R = np.zeros(N)
    def add(sig, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i >= N or i < 0: return
        s = sig[:N - i] * g
        L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))
    bpm = 116; beat = 60 / bpm; bar = beat * 4; s16 = beat / 4
    # D G A G
    prog = [(50, [62, 66, 69]), (55, [62, 67, 71]), (57, [61, 64, 69]), (55, [62, 67, 71])]
    intro = 2 * bar
    end_groove = logo_t - 0.05
    nb = int(np.ceil(dur / bar)) + 1
    for b in range(nb):
        t0 = b * bar
        if t0 >= dur: break
        root, ch = prog[b % 4]
        full = t0 >= intro and t0 < end_groove
        build = 1.0 if t0 >= intro else 0.7
        # Guitare 1 (sebene) : arpège aigu en doubles croches, motif ondulant
        hi = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12]
        for k in range(16):
            t = t0 + k * s16
            if t >= end_groove: break
            acc = 1.0 if k % 4 == 0 else (0.75 if k % 2 == 0 else 0.6)
            add(ks(mf(hi[k % 8]), 0.5, bright=0.8, decay=0.994), t, 0.16 * acc * build, pan=0.35)
        # Guitare 2 : contre-chant en croches syncopées (accords brisés, médium)
        if t0 >= bar:
            for k, (off, note) in enumerate([(0.5, ch[0]), (1.5, ch[1]), (2, ch[2]), (2.75, ch[1]), (3.5, ch[0])]):
                t = t0 + off * beat
                if t >= end_groove: break
                add(ks(mf(note), 0.7, bright=0.6, decay=0.995), t, 0.14 * build, pan=-0.35)
        if not full: continue
        # Basse : motif rumba (1, 2&, 3, 4&) avec quinte
        for off, m in [(0, root - 12), (1.5, root - 12), (2, root - 5), (3.5, root - 12 + 7 - 12 + 12)]:
            t = t0 + off * beat
            bs = ks(mf(m), 0.6, bright=0.3, decay=0.998)
            bs = bs + 0.6 * np.sin(2 * np.pi * mf(m) * np.arange(len(bs)) / SR) * np.exp(-np.arange(len(bs)) / SR * 4)
            add(bs, t, 0.32)
        # Batterie
        for k in range(4):
            t = t0 + k * beat
            kt = np.arange(int(0.3 * SR)) / SR
            kick = np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-kt * 35)) / SR) * np.exp(-kt * 10)
            if k in (0, 2): add(kick, t, 0.5)
            if k == 3: add(kick, t + beat / 2, 0.35)
            if k in (1, 3):
                st = np.arange(int(0.18 * SR)) / SR
                sn = np.diff(rng.standard_normal(len(st)), prepend=0) * np.exp(-st * 22) + 0.4 * np.sin(2 * np.pi * 190 * st) * np.exp(-st * 30)
                add(sn, t, 0.16)
        # Charleston / shaker en doubles croches
        for k in range(16):
            ht = np.arange(int(0.05 * SR)) / SR
            hh = np.diff(rng.standard_normal(len(ht)), prepend=0) * np.exp(-ht * 70)
            add(hh, t0 + k * s16, 0.05 * (1.2 if k % 4 == 2 else 0.7), pan=0.2)
        # Congas (tumba / conga) motif tumbao
        for off, f, g in [(1.0, 200, .14), (1.5, 200, .1), (2.5, 260, .12), (3.0, 160, .14), (3.5, 160, .1)]:
            ct = np.arange(int(0.25 * SR)) / SR
            cg = np.sin(2 * np.pi * f * (1 + 0.15 * np.exp(-ct * 40)) * ct) * np.exp(-ct * 14)
            add(cg, t0 + off * beat, g, pan=-0.25)
        # Cloche (patenge) sur le 1 et le 3&
        for off in (0, 2.5):
            bt = np.arange(int(0.2 * SR)) / SR
            bell = (np.sin(2 * np.pi * 820 * bt) + 0.6 * np.sin(2 * np.pi * 1230 * bt)) * np.exp(-bt * 25)
            add(bell, t0 + off * beat, 0.04, pan=0.4)
    # Transitions : souffle filtré
    for c in cuts:
        if c < 0.5: continue
        wl = 0.6; wt = np.arange(int(wl * SR)) / SR; n = rng.standard_normal(len(wt))
        y = np.convolve(n, np.ones(12) / 12, 'same') * np.sin(np.pi * wt / wl) ** 2
        add(y, c - wl * 0.55, 0.25)
    # Accord final sur le logo (guitares + basse + impact)
    for m in (50, 57, 62, 66, 69, 74):
        add(ks(mf(m), dur - logo_t + 0.5, bright=0.7, decay=0.9993), logo_t + (m - 50) * 0.004, 0.16)
    it = np.arange(int(2.5 * SR)) / SR
    add(np.sin(2 * np.pi * (45 + 50 * np.exp(-it * 8)) * it) * np.exp(-it * 2), logo_t, 0.6)
    # léger écho (espace)
    d = int(0.18 * SR); L[d:] += 0.12 * R[:-d]; R[d:] += 0.12 * L[:-d]
    t = np.arange(N) / SR; fo = np.minimum(1, (dur - t) / 1.0); fi = np.minimum(1, t / 0.2)
    L *= fo * fi; R *= fo * fi
    m = max(np.abs(L).max(), np.abs(R).max()); L /= m * 1.12; R /= m * 1.12
    d = (np.stack([L, R], 1) * 32767).astype('<i2')
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

if __name__ == '__main__':
    synth(float(sys.argv[1]), json.loads(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
