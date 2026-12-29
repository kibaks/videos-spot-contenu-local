# python3 cinema.py <sortie.mp4> <drone.mp4> [t1 t2 … → images] : première partie du spot en calques (caméra, parallaxe, foulée, flou de mouvement), puis étalonnage de l'ensemble
import cv2, numpy as np, sys, os, subprocess, math
H_ = os.path.dirname(os.path.abspath(__file__)); R3 = os.environ.get('STYLE') == '3d'; A = H_ + ('/../../assets/course/plans3d/' if R3 else '/../../assets/course/plans/');   # STYLE=3d : personnages et décors en images de synthèse réalistes
FPS = 25; V = os.environ.get('FMT') == '9x16'; W, H = (1080, 1920) if V else (1920, 1080);   # FMT=9x16 : version téléphone, plans recadrés
cv2.setNumThreads(2); rng = np.random.default_rng(3)
T1, T2, T3, T4 = 1.92, 5.4, 9.6, 12.6; DR = 15.4; FIN = T4 + DR   # fins des plans : ras du sol, profil, groupe, foule ; puis drone et signature
cl = lambda v, a=0., b=1.: max(a, min(b, v)); ph = lambda t, a, b: cl((t - a) / (b - a)); es = lambda k: k * k * (3 - 2 * k); eo = lambda k: 1 - (1 - k) ** 3; ei = lambda k: k ** 3; mx = lambda a, b, k: a + (b - a) * k
im = lambda n: cv2.imread(A + n).astype('float32') / 255; ms = lambda n: cv2.imread(A + n, 0).astype('float32') / 255
def plaque(I, M, d=15, r=9, flou=0):   # décor sans les personnages : comblement puis adoucissement
    k = cv2.dilate((M > .04).astype('uint8'), np.ones((d, d), 'uint8')); s = cv2.resize((I * 255).astype('uint8'), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); q = cv2.inpaint(s, cv2.resize(k, (s.shape[1], s.shape[0]), interpolation=cv2.INTER_NEAREST), r, cv2.INPAINT_TELEA)
    q = cv2.GaussianBlur(cv2.resize(q, (I.shape[1], I.shape[0]), interpolation=cv2.INTER_CUBIC).astype('float32') / 255, (0, 0), 7); m = cv2.GaussianBlur(k.astype('float32'), (0, 0), 6)[..., None]; o = I * (1 - m) + q * m; return cv2.GaussianBlur(o, (0, 0), flou) if flou else o
def pose(F, L, a, x, y, s, r=0, ax=None, ay=None, al=1., fl=1, fx=0, fy=0):   # calque L (alpha a) posé : ancre (ax, ay) en (x, y), échelle, rotation, miroir, flou directionnel
    h, w = a.shape; ax = w / 2 if ax is None else ax; ay = h if ay is None else ay; c, q = math.cos(r) * s, math.sin(r) * s
    M = np.float32([[c * fl, -q, x - c * fl * ax + q * ay], [q * fl, c, y - q * fl * ax - c * ay]]); p = np.array([[0, 0], [w, 0], [0, h], [w, h]]) @ M[:, :2].T + M[:, 2]; m = int(8 + abs(fx) + abs(fy))
    x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - m, 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + m, [W, H]);
    if x1 - x0 < 2 or y1 - y0 < 2: return
    M[:, 2] -= [x0, y0]; z = (int(x1 - x0), int(y1 - y0)); fi = cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA; PL = cv2.warpAffine(L * a[..., None], M, z, flags=fi); PA = cv2.warpAffine(a, M, z, flags=fi)
    if fx > 1 or fy > 1: k = (int(fx) | 1, int(fy) | 1); PL, PA = cv2.blur(PL, k), cv2.blur(PA, k)
    PA = np.clip(PA, 0, 1)[..., None] * al; R = F[y0:y1, x0:x1]; R *= 1 - PA; R += np.clip(PL, 0, 1) * al
def cadre(I, z, cx=.5, cy=.5, r=0, dx=0, dy=0):   # caméra : zoom z autour de (cx, cy)
    h, w = I.shape[:2]; s = max(W / w, H / h) * z; c, q = math.cos(r) * s, math.sin(r) * s; X, Y = cx * w, cy * h; tx = cl(W * cx + dx, W - (w - X) * s, X * s); ty = cl(H * cy + dy, H - (h - Y) * s, Y * s)
    return cv2.warpAffine(I, np.float32([[c, -q, tx - c * X + q * Y], [q, c, ty - q * X - c * Y]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
# drapeau national exact, ondulé, éclairé ; miroir=True : revers du tissu (hampe à droite, étoile près de la hampe)
FL = cv2.resize(cv2.imread(H_ + '/../../assets/course/ref_drapeau.png'), (720, 540), interpolation=cv2.INTER_AREA).astype('float32') / 255
def drapeau(t, miroir):
    h, w = 540, 720; m = 90; yy, xx = np.mgrid[0:h + 2 * m, 0:w].astype('float32'); k = xx / w; am = np.minimum(1, k * 2.4); p = k * 8.2 - t * 11 + yy * .0022; dy = np.sin(p) * 34 * am + np.sin(p * 1.9 + 1) * 10 * am + k * 34; dx = np.cos(p) * 13 * am
    X, Y = xx + dx, yy - m - dy; o = cv2.remap(FL, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = np.clip(np.minimum(np.minimum(X + 1, w - X - 6), np.minimum(Y, h - Y)), 0, 1.5) / 1.5
    o = o * (1 + .3 * np.cos(p) * am + .1 * np.cos(p * 1.9 + 1) * am)[..., None] * np.float32([.86, .95, 1.06]); a = a.astype('float32'); return (o[:, ::-1].copy(), a[:, ::-1].copy()) if miroir else (o, a)
_u = np.linspace(-1, 1, 40); _v = np.clip(1 - np.abs(_u + .25) * .95, .12, 1)[None, :, None]; BOIS = np.repeat(np.float32([.16, .33, .56]) * (.45 + .95 * _v), 400, 0).astype('float32'); BOIS *= (1 + .07 * np.sin(np.arange(400) / 23.)[:, None, None] + .04 * np.sin(np.arange(400) / 5.)[:, None, None]).astype('float32')
_m = np.pad(np.ones((400, 40), 'float32'), ((0, 0), (4, 4))); BOIS = np.pad(BOIS, ((0, 0), (4, 4), (0, 0)), mode='edge')
def hampe(F, x1, y1, x2, y2, e):   # hampe en bois : cylindre éclairé, bords lissés, pommeau doré
    L = math.hypot(x2 - x1, y2 - y1) or 1; nx, ny = (y2 - y1) / L * e / 2, -(x2 - x1) / L * e / 2; M = cv2.getAffineTransform(np.float32([[4, 0], [44, 0], [4, 400]]), np.float32([[x1 - nx, y1 - ny], [x1 + nx, y1 + ny], [x2 - nx, y2 - ny]]))
    a0, b0, a1, b1 = max(0, int(min(x1, x2) - e - 4)), max(0, int(min(y1, y2) - 4)), min(W, int(max(x1, x2) + e + 4)), min(H, int(max(y1, y2) + 4))
    if a1 - a0 < 2 or b1 - b0 < 2: return
    S2 = 3; M = M - np.float32([[0, 0, a0], [0, 0, b0]]); M = M * S2; z = ((a1 - a0) * S2, (b1 - b0) * S2); o = lambda I: cv2.resize(cv2.warpAffine(I, M, z, flags=cv2.INTER_LINEAR), (a1 - a0, b1 - b0), interpolation=cv2.INTER_AREA); A_ = o(_m)[..., None]; R = F[b0:b1, a0:a1]; R *= 1 - A_; R += o(BOIS * _m[..., None])
    grain(F, x1, y1, int(e * .85), .9, (.3, .62, .9))
def ombre(F, x, y, rx, ry, k=.55, fl=9):   # ombre portée douce : seule la zone au sol est assombrie
    m = int(fl * 3 + 4); x0, x1, y0, y1 = max(0, int(x - rx - m)), min(W, int(x + rx + m)), max(0, int(y - ry - m)), min(H, int(y + ry + m))
    if x1 - x0 > 2 and y1 - y0 > 2: o = np.zeros((y1 - y0, x1 - x0), 'float32'); cv2.ellipse(o, (int(x - x0), int(y - y0)), (int(rx), int(ry)), 0, 0, 360, 1., -1, cv2.LINE_AA); F[y0:y1, x0:x1] *= 1 - cv2.GaussianBlur(o, (0, 0), fl)[..., None] * k * np.float32([.8, .92, 1.])
# poussière dorée : particules en trois profondeurs
PO = rng.random((260, 6)); DISQ = {}
def disque(r):
    if r not in DISQ: g = np.zeros((3 * r + 9,) * 2, 'float32'); cv2.circle(g, (g.shape[0] // 2,) * 2, max(1, int(r * .8)), 1., -1, cv2.LINE_AA); DISQ[r] = cv2.GaussianBlur(g, (0, 0), max(.6, r * .2))
    return DISQ[r]
def grain(F, x, y, r, a, c=(.45, .74, 1.)):
    d = disque(int(max(1, r))); n = d.shape[0]; x, y = int(x - n / 2), int(y - n / 2); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + n), min(H, y + n)
    if x1 > x0 and y1 > y0: F[y0:y1, x0:x1] += d[y0 - y:y1 - y, x0 - x:x1 - x, None] * np.float32(c) * a
def poussiere(F, t, q=1., vx=-260, vy=-26):
    for p in PO[:int(260 * min(1, q))]: z = .25 + p[2] ** 2 * 2.6; x = (p[0] * W * 1.3 + vx * z * t) % (W * 1.3) - W * .15; y = (p[1] * H * 1.2 + vy * z * t + math.sin(t * 1.3 + p[3] * 9) * 22 * z) % (H * 1.2) - H * .1; grain(F, x, y, 1 + z * z * 3.2, (.55 if z < 1 else .1) * q * (.5 + .5 * math.sin(t * 2.4 + p[4] * 6.3) ** 2))
def eclats(F, t, x, y, n=70, g=1):   # impact du pied : terre et poussière projetées
    if not 0 < t < .8: return
    r = np.random.default_rng(abs(int(x))); V = r.random((n, 4))
    for v in V: a = math.pi * (.08 + .84 * v[0]); s = (260 + 900 * v[1] ** 2) * g; px, py = x + math.cos(a) * s * t, y - math.sin(a) * s * t * .75 + 900 * t * t; grain(F, px, py, 2 + v[2] * 6 * g, (1 - t / .8) * cl(t / .1) * .55, (.1, .2, .32) if v[3] > .3 else (.35, .65, .9))
    for v in V[:16]: grain(F, x + (v[0] - .5) * 560 * g * (t + .25), y - v[1] * 170 * t * g, 46 + 190 * t * g, .05 * cl(t / .15) * (1 - t / .8), (.45, .68, .9))
def soleil(F, x, y, f):   # halo et rayons
    yy, xx = np.mgrid[0:H // 6, 0:W // 6].astype('float32'); dx, dy = xx * 6 - x, yy * 6 - y; d = np.sqrt(dx * dx + dy * dy) + 1; an = np.arctan2(dy, dx); g = (np.exp(-d / 210) * .85 + np.exp(-d / 760) * .28) * (1 + .16 * np.sin(an * 9 + f * 3) + .1 * np.sin(an * 17 - f * 2)); F += cv2.resize(g, (W, H))[..., None] * np.float32([.22, .56, 1.]) * f
def secousse(t, hits, a=22):
    s = sum(math.exp(-(t - h) * 9) * math.sin((t - h) * 62) for h in hits if t > h); return s * a * .6, s * a
# ---- plan 1 : ras du sol
SP = im('solvide.jpg')
if R3: S, SM = im('jambe.jpg')[:, 480:1010], np.clip((ms('jambe_m.png')[:, 480:1010] - .3) / .55, 0, 1); JX, JY = 265, 821
else: S, SM = im('sol.jpg'), ms('sol_m.png'); SM[:, :780] = 0; JX, JY = 1115, 612
SP = cv2.addWeighted(SP, .75, cv2.GaussianBlur(SP, (0, 0), 3), .25, 0)
IMP = [.42, 1.18]
def plan1(t):
    dx, dy = secousse(t, IMP); F = cadre(SP, 1.22 - .12 * es(ph(t, 0, T1)), .5, .6, dx * .0004, dx, dy); s = (1.78 if V else 1.26) if R3 else 2.36 if V else 1.7; SX = (730, 350) if V else (1430, 520); SO = 1440 if V else 1012
    for i, h in enumerate(IMP):
        d = t - h; fl = 1 if i == 0 else -1; X = SX[i]
        if d < -.3 or d > .75: continue
        if d < 0: k = ei(1 + d / .3); y, x, z, b = mx(-760 * (1.4 if V else 1), 0, k), X - fl * 60 * (1 - k), s * mx(.86, 1, k), 70 * (1 - k * .5)
        elif d < .2: y, x, z, b = 0, X, s, 0
        else: k = ei(ph(d, .2, .6)); y, x, z, b = -1050 * (1.4 if V else 1) * k, X + fl * 280 * k, s * (1 + .9 * k), 150 * k
        if y > -80: ombre(F, x + dx, SO - 4 + dy, 300 * z / s, 40, .8, 16)
        pose(F, S, SM, x + dx, SO + y + dy, z, 0, JX, JY, 1, fl, 0, b)
    for q, h in enumerate(IMP): eclats(F, t - h, SX[q] - 230 * s * (1 if R3 else .54), SO - 12, 60, 1.3); eclats(F, t - h, SX[q] + 230 * s * (1 if R3 else .54), SO - 12, 60, 1.3)
    soleil(F, ((652, 1023) if R3 else (560, 985))[not V] + dx, ((842, 474) if R3 else (905, 505))[not V] + dy, .3); return F
# ---- plan 2 : travelling latéral, foulée de huit poses
GP = im('cote.jpg') if R3 else plaque(im('profil.jpg'), ms('profil_m.png'), 21, 12); PAN = np.concatenate([GP, GP[:, ::-1], GP], 1); PAN = cv2.resize(PAN[:, :3072] if V else PAN, None, fx=2.34 if V else 1.5, fy=2.34 if V else 1.5, interpolation=cv2.INTER_CUBIC)
PAS = 2.75
# pantin articulé : pièces découpées, joints arrondis, foulée calculée (angles en degrés, vers l'avant positif)
PI_, PM_ = im('pantin.jpg'), np.clip((ms('pantin_m.png') - .35) / .5, 0, 1); PI_ = PI_ * np.float32([.97, 1., 1.04])
me = np.zeros(PM_.shape, 'float32'); cv2.ellipse(me, (147, 372), (57, 71), 0, 0, 360, 0. if R3 else 1., -1); me = cv2.GaussianBlur(me, (0, 0), 3)[..., None]; PI_ = PI_ * (1 - me) + np.median(PI_[455:520, 150:230].reshape(-1, 3), 0) * me   # emmanchure comblée au tissu
def piece(x, y, w, h, cap=0, bas=0):   # cap : hauteur de l'ellipse de coupe du haut, remplacée par le tissu ; bas : bout inférieur arrondi
    m = 10; I, a = PI_[y - m:y + h + m, x - m:x + w + m].copy(), PM_[y - m:y + h + m, x - m:x + w + m].copy()
    if cap:
        L = m + cap + 5; src = I[L:2 * L][::-1]; I[:L] = src[:L]; b = a[L + 4] > .5; xs = np.where(b)[0]; a0, a1 = xs[0], xs[-1]; c, rr = (a0 + a1) / 2, (a1 - a0) / 2; yy, xx = np.mgrid[0:L, 0:a.shape[1]]; a[:L] = np.clip(rr - np.sqrt((xx - c) ** 2 + (np.maximum(0, L - yy) * rr / (L - m)) ** 2) + .5, 0, 1)
        for q in range(L): k = np.where(a[q] > .5)[0]; I[q] = I[L + 3] if len(k) else I[q]
        I[:L + 2] = cv2.GaussianBlur(I[:L + 14], (0, 0), 2)[:L + 2]
    if bas: xs = np.where(a[-m - 12] > .5)[0]; c, rr = (xs[0] + xs[-1]) / 2, (xs[-1] - xs[0]) / 2; Y = a.shape[0] - m - rr; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; a = np.where(yy > Y, a * np.clip(rr - np.sqrt((xx - c) ** 2 + (yy - Y) ** 2) + .5, 0, 1), a)
    return np.dstack([I, np.ones(a.shape, 'float32')]).astype('float32'), a.astype('float32'), x - m, y - m
if R3: TORSE, BRAS, AVB, CUI, TIB, PIED = piece(22, 42, 308, 712), piece(402, 312, 110, 431, 0, 1), piece(626, 351, 118, 427, 42), piece(849, 308, 148, 455, 46, 1), piece(1096, 355, 113, 408, 38), piece(1306, 665, 209, 107)
else: TORSE, BRAS, AVB, CUI, TIB, PIED = piece(66, 77, 321, 662), piece(471, 313, 106, 398, 68, 1), piece(679, 346, 91, 369, 52), piece(876, 278, 144, 459, 62, 1), piece(1097, 346, 111, 370, 52), piece(1297, 632, 190, 107)
CLE = np.array([0, .12, .30, .42, .55, .68, .80, .92]); HA, GE, CH = [32, 12, -22, -14, 14, 44, 54, 42], [14, 38, 14, 62, 106, 98, 62, 20], [-10, 2, 56, 84, 96, 56, 12, -14]
def cyc(V_, f):   # interpolation périodique lissée
    f %= 1; X = np.concatenate([CLE - 1, CLE, CLE + 1]); Y = np.tile(V_, 3).astype(float); i = int(np.searchsorted(X, f, 'right') - 1); h = X[i + 1] - X[i]; u = (f - X[i]) / h; m0 = (Y[i + 1] - Y[i - 1]) / (X[i + 1] - X[i - 1]); m1 = (Y[i + 2] - Y[i]) / (X[i + 2] - X[i]); return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + h * m0 * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + h * m1 * u * u * (u - 1)
# repères des articulations : hanche, épaules, puis (haut, échelle) des pièces, semelle
RE = dict(h=(200, 668), ep=(92, 396), el=(182, 402), b=(456, 352, .82), a=(685, 392, .77), c=(924, 345, 1.), t=(1152, 395, 1.), p=(1360, 690), ic=1.8, it=.5, so=((-50, 81), (66, 83), (153, 76))) if R3 else dict(h=(245, 655), ep=(146, 376), el=(232, 385), b=(528, 350, .8), a=(727, 378, .82), c=(953, 330, .93), t=(1160, 385, 1.), p=(1342, 650), ic=3.4, it=2.3, so=((-42, 86), (60, 88), (138, 80)))
LC, LT, LB_, LA = (376., 342., 338 * .82, 345 * .77) if R3 else (378 * .93, 315., 322 * .8, 282 * .82); di = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))
def jambe(f):   # genou, cheville, angles, profondeur de la semelle sous la hanche
    h, g, c = cyc(HA, f), cyc(GE, f), cyc(CH, f); kx, ky = (v * LC for v in di(h)); ax, ay = kx + LT * di(h - g)[0], ky + LT * di(h - g)[1]; q = math.radians(c); prof = max(ay + px * math.sin(q) + py * math.cos(q) for px, py in RE['so']); return kx, ky, ax, ay, h, h - g, c, prof
def bassin(f):   # hauteur du bassin au-dessus du sol : appui, puis vol
    f %= .5
    if f <= .3: return jambe(f)[7]
    u = (f - .3) / .2; return mx(jambe(.3)[7], jambe(0)[7], u) + 4 * 46 * u * (1 - u)
def pantin(C4, t, x, sol, k):
    f = (t * PAS / 2) % 1; HX, HY = x, sol - bassin(f) * k; lean = 8 + 1.6 * math.sin(4 * math.pi * f); rl = math.radians(lean); tw = 5 * math.cos(2 * math.pi * (f - .8))
    P_ = lambda pc, jx, jy, x_, y_, a, e=1., o=1.: pose(C4, pc[0] * np.float32([o, o, o, 1]), pc[1], x_, y_, k * e, math.radians(a), jx - pc[2], jy - pc[3])
    loc = lambda X, Y: (HX + ((X - RE['h'][0]) * math.cos(rl) - (Y - RE['h'][1]) * math.sin(rl)) * k, HY + ((X - RE['h'][0]) * math.sin(rl) + (Y - RE['h'][1]) * math.cos(rl)) * k)
    def leg(ph_, o, dx):
        kx, ky, ax, ay, a, b, c, _ = jambe(ph_); P_(PIED, *RE['p'], HX + (dx + ax) * k, HY + ay * k, c, 1, o); P_(TIB, *RE['t'][:2], HX + (dx + kx) * k, HY + ky * k, -b + RE['it'], RE['t'][2], o); P_(CUI, *RE['c'][:2], HX + dx * k, HY, -a - RE['ic'], RE['c'][2], o)
    # main au drapeau : bras éloigné, tendu vers l'avant, presque immobile
    ex, ey = loc(RE['el'][0] + tw, RE['el'][1]); a1 = 34 + 3 * math.sin(4 * math.pi * f); a2 = a1 + 92; gx, gy = ex + LB_ * di(a1)[0] * k, ey + LB_ * di(a1)[1] * k; mx_, my_ = gx + LA * di(a2)[0] * k, gy + LA * di(a2)[1] * k
    yield mx_, my_
    leg(f + .5, .66, 8); P_(BRAS, *RE['b'][:2], ex, ey, -a1, RE['b'][2], .7); P_(AVB, *RE['a'][:2], gx, gy, -a2, RE['a'][2], .74)
    leg(f, 1., -6); P_(TORSE, *RE['h'], HX, HY, lean); sx, sy = loc(RE['ep'][0] - tw, RE['ep'][1]); b1 = -4 - 40 * math.cos(2 * math.pi * (f - .82)); b2 = b1 + 92 + 16 * math.sin(math.radians(b1) * 2); P_(BRAS, *RE['b'][:2], sx, sy, -b1, RE['b'][2], 1.); P_(AVB, *RE['a'][:2], sx + LB_ * di(b1)[0] * k, sy + LB_ * di(b1)[1] * k, -b2, RE['a'][2], 1.)
def coureur(F, t, x, y, s, ho=0):
    k = s * (.284 if R3 else .302); som = None
    for q, dt in enumerate((-.007, -.0035, 0., .0035, .007)):   # flou de mouvement : cinq sous-images
        C4 = np.zeros((H, W, 4), 'float32'); g = pantin(C4, t + dt, x, y, k); m_ = next(g)
        if q == 0: som = C4
        if dt == 0: main = m_
        for _ in g: pass
        if q: som += C4
    fx, fy = main; hp = 830 * k; D, DA = drapeau(t, True); pt = (fx + 10 * k, fy - hp); pose(F, D, DA, pt[0] + 3, pt[1] + 8, 1.24 * k, -.04, 720, 90, 1, 1, 5); hampe(F, pt[0], pt[1], fx - 6 * k, fy + 230 * k, max(6, 19 * k))
    f = (t * PAS / 2) % .5; vol = max(0., math.sin(math.pi * (f - .3) / .2)) if f > .3 else 0; ombre(F, x + 20 * k, y + 3, 270 * k * (1 - .2 * vol), 26 * k, .66 - .2 * vol, 9); som /= 5; F *= 1 - np.clip(som[..., 3:], 0, 1); F += som[..., :3]
def plan2(t):
    d = t - T1; z = mx(1.0, 1.05, es(ph(d, 0, 3.5))); off = (1960 if R3 else 1650) + d * 170 if V else 30 + d * 128; bob = math.sin(t * PAS * math.pi * 2) * 3; F = np.empty((H, W, 3), 'float32'); y0 = int((50 if V else 100) + bob); V_ = PAN[y0:y0 + H, int(off):int(off) + W]; F[:] = cv2.blur(cv2.blur(V_, (55, 1)), (35, 1)); YR = 1498 if V else 960; yr = YR - y0   # chaussée : défilement plus rapide, très flou
    if yr < H: r = PAN[YR:YR + H - yr, int(d * 1350):][:, :W]; F[yr:] = cv2.blur(r, (161, 3))
    F = cv2.GaussianBlur(F, (0, 0), 2.2); xx = mx(610, 690, es(ph(d, 0, 2.6))) if V else mx(700, 1010, es(ph(d, 0, 2.6))); coureur(F, t, xx, 1610 if V else 985, mx(1.98, 2.08, ph(d, 0, 3.5)) if V else mx(1.72, 1.8, ph(d, 0, 3.5)))
    F = cadre(F, z, .5, .55); soleil(F, *((3023 - off, 895) if V else (1938 - off, 506)) if R3 else ((2600 - off, 860) if V else (1690 - off, 360)), .13 if R3 and V else .24 if R3 else .3)
    for q in range(2):   # avant-plan : poteaux et feuillages flous qui balaient l'image
        px = (1700 if V else 2500) + q * 2300 - d * 3000
        if -200 < px < W + 130: a, b = max(0, int(px - 140)), min(W, int(px + 230)); u = (np.arange(a, b) - px) / 70.; al = np.clip(np.minimum(u + 1.5, 2.2 - u) / 1.5, 0, 1) ** 2 * .7; F[:, a:b] = F[:, a:b] * (1 - al[None, :, None]) + np.float32([.04, .06, .075]) * al[None, :, None]
    poussiere(F, t, .8, -900, -10); return F
# ---- plan 3 : face caméra, les métiers arrivent un à un
RU = im('rue.jpg'); q_ = np.zeros_like(RU)
for z_ in np.linspace(1, 1.14, 15): q_ += cv2.warpAffine(RU, np.float32([[z_, 0, 768 * (1 - z_)], [0, z_, 424 * (1 - z_)]]), (1536, 864), borderMode=cv2.BORDER_REFLECT)
mr = np.clip((np.mgrid[0:864, 0:1536][0] - (500 if R3 else 470)) / 90., 0, 1)[..., None].astype('float32'); RU = cv2.GaussianBlur(RU, (0, 0), 2.6) * (1 - mr) + q_ / 15 * mr   # route filée par la vitesse, fond légèrement flou
GI, GMK = im('gens.jpg'), ms('gens_m.png'); GENS = []
for x_, y_, w_, h_ in ((138, 14, 150, 407), (501, 15, 160, 406), (868, 13, 173, 402), (1230, 13, 186, 408), (120, 441, 175, 406), (486, 445, 180, 404), (864, 440, 170, 409), (1231, 441, 177, 405)) if R3 else ((129, 5, 158, 419), (486, 2, 170, 420), (867, 5, 183, 417), (1246, 9, 182, 414), (128, 439, 172, 410), (487, 441, 169, 408), (867, 437, 169, 413), (1245, 438, 168, 410)):
    a_ = np.clip((GMK[max(0, y_ - 3):y_ + h_ + 3, x_ - 6:x_ + w_ + 6] - .3) / .55, 0, 1); hd = a_[:60].sum(0); GENS.append((GI[max(0, y_ - 3):y_ + h_ + 3, x_ - 6:x_ + w_ + 6] * np.float32([.94, 1., 1.06]), a_, float((hd * np.arange(len(hd))).sum() / hd.sum()), h_ + 2))
# place dans le groupe : (personnage, décalage x, profondeur), du plus proche au plus lointain par ordre d'arrivée
PLACE = [(0, -330, .80), (1, 335, .80), (3, 610, .70), (2, -600, .70), (4, 835, .61), (5, -825, .61), (7, 190, .60), (6, -185, .60)]
FA, FM = im('face.jpg'), ms('face_m.png'); FA = FA * np.float32([.96, 1., 1.05]); PK = []
def tranche(x0, x1, cx): return FA[80:780, x0:x1].copy(), np.clip((FM[80:780, x0:x1] - .3) / .55, 0, 1), cx - x0
def tranche3(x0, x1, cx): c = 690 / 812; q = lambda M: cv2.resize(M[15:832, x0:x1], None, fx=c, fy=c, interpolation=cv2.INTER_AREA); return q(FA), np.clip((q(FM) - .3) / .55, 0, 1), (cx - x0) * c
P1, P2 = (tranche3(255, 624, 434), tranche3(920, 1257, 1100)) if R3 else (tranche(40, 325, 178), tranche(424, 700, 562)); MAIN = (-81, 547) if R3 else (-66, 530)
_g = np.mgrid[0:P2[1].shape[0], 0:P2[1].shape[1]].astype('float32'); POING = np.clip((1.12 - np.sqrt(((_g[1] - P2[2] - MAIN[0] - (2 if R3 else 0)) / (31 if R3 else 26)) ** 2 + ((_g[0] - 692 + MAIN[1]) / (30 if R3 else 27)) ** 2)) * 9, 0, 1).astype('float32')   # doigts refermés sur la hampe
def jambes(P):   # jambes miroir sous la ceinture, veste conservée par-dessus
    I, a, cx = P; y = 288; bleu = cv2.GaussianBlur((((I[..., 0] - I[..., 2]) > .2) & (a > .5)).astype('float32'), (0, 0), 1.2); haut = a.copy(); haut[y:] *= np.clip(bleu[y:] * 1.6, 0, 1); haut[375:] = 0; haut[y:375, int(cx + 98):] = a[y:375, int(cx + 98):]; bas = a.copy(); bas[:y - 6] = 0; bas[y - 6:375, :int(cx - 76)] = 0; bas[y - 6:375, int(cx + 76):] = 0; bas[y - 6:375] *= 1 - np.clip(bleu[y - 6:375] * 1.4, 0, 1); return haut, bas
J1, J2 = jambes(P1), jambes(P2)
if V: PLACE = [(0, -330, .84), (1, 330, .84), (3, 410, .66), (2, -410, .66), (4, 215, .55), (5, -215, .55), (7, 420, .49), (6, -420, .49)]
def foulee(I, a, cx, f, hy=.53):   # jambes vues de face : la jambe levée monte puis revient au sol, l'autre pousse ; continu d'un pas à l'autre
    h, w = a.shape; yh = int(h * hy); g = a[:, :int(cx)].sum(1), a[:, int(cx):].sum(1); yb = [int(np.where(v > 3)[0].max()) if (v > 3).any() else h - 1 for v in g]; pl = max(yb); ks = []
    for q in (0, 1): r0 = (yb[q] - yh) / (pl - yh); ks.append((.93 + .07 * math.sin(math.pi * f)) / r0 if yb[q] == pl else (.93 - (.93 - min(.8, r0)) * math.sin(math.pi * f) ** .8) / r0)
    yy, xx = np.mgrid[0:h, 0:w].astype('float32'); m = np.clip((xx - cx) / 10 + .5, 0, 1); k = ks[0] * (1 - m) + ks[1] * m; Y = np.where(yy > yh, yh + (yy - yh) / k, yy).astype('float32'); return cv2.remap(I, xx, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), cv2.remap(a, xx, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def paki(F, t, x, y, s):
    k = t * PAS; f = k % 1; pas = int(k) % 2; saut = -abs(math.cos(math.pi * f)) ** 1.5 * 13 * s; Y = y + saut; X = x + math.sin(k * math.pi) * 5 * s
    fx, fy = X + MAIN[0] * s, Y - MAIN[1] * s; D, DA = drapeau(t, False); top = (fx + 16 * s, fy - 365 * s); pose(F, D, DA, top[0] + 3, top[1] + 10 * s, (.6 if V else mx(.46, .52, cl(1.8 - s))), .03, 0, 90);     I, a, cx = P1; Lj, aj = foulee(I, J1[1], cx, f, .56); pose(F, Lj, aj, X, Y, s, 0, cx, 692, 1, -1 if pas else 1)
    for q, al in ((pas, 1.),) + (((1 - pas, 1 - f / .16),) if f < .16 else ()): I, a, cx = (P1, P2)[q]; pose(F, I, (J1, J2)[q][0], X, Y, s, 0, cx, 692, al)
    bx, by = fx - 7 * s, fy + 215 * s; ombre(F, (fx + bx) / 2 + 9 * s, fy + 90 * s, 7 * s, 95 * s, .3, 6 * s); hampe(F, top[0], top[1], bx, by, 11.5 * s); I, a, cx = P2; pose(F, I, a * POING, X, Y, s, 0, cx, 692)
def plan3(t):
    d = t - T2; k = es(ph(d, 0, 2.7)); z = mx(1.55, 1., k); F = cadre(RU, mx(1.34, 1.05, es(ph(d, 0, 4.2))), .4 if V else .5, .5, 0, math.sin(t * 2.1) * 4, math.sin(t * PAS * 2 * math.pi) * 3); X0 = W / 2; Y0 = mx(2450, 1650, k) if V else mx(1650, 1052, k)
    soleil(F, *(((357, 722) if V else (716, 406)) if R3 else ((250, 690) if V else (690, 330))), .34)
    for n in range(7, -1, -1):
        i, ox, pr = PLACE[n]; L, a, ax, ay = GENS[i]; e = eo(ph(d, .5 + n * .3, 1.2 + n * .3))
        if e <= 0: continue
        p = t * PAS + i * .43; f = p % 1; fl = 1 if int(p) % 2 == 0 else -1; q = (1.95 if V else 1.72) * pr * z; sa = -abs(math.cos(math.pi * f)) ** 1.5 * 11 * q; x = X0 + (ox + (1 if ox > 0 else -1) * 620 * (1 - e)) * z; y = Y0 - (1 - pr) * (900 if V else 560) * z
        ombre(F, x, y - 2 * q, 74 * q * (1 - .25 * abs(math.cos(math.pi * f))), 10 * q, .66 - .22 * abs(math.cos(math.pi * f)), 7); L_, a_ = foulee(L * mx(1.12, 1, pr), a, ax, f); pose(F, L_, a_, x, y + sa, q, math.sin(math.pi * p) * .012, ax, ay, 1, fl, 110 * (1 - e))
        if f < .13: L_, a_ = foulee(L * mx(1.12, 1, pr), a, ax, 1.); pose(F, L_, a_, x, y + sa, q, 0, ax, ay, .6 * (1 - f / .13), -fl)
        F = F * (1 - .035) + np.float32([.42, .68, .98]) * .035   # brume entre les rangs
    ombre(F, X0, Y0 + 2, 180 * z, 22 * z, .7, 11)
    paki(F, t, X0, Y0, (1.34 if V else 1.12) * z); poussiere(F, t, .9, 40, -60); eclats(F, (t * PAS % 1) / PAS, X0 + (60 if int(t * PAS) % 2 else -60), Y0 - 8, 22, .5); return F
# ---- plan 4 : la foule
K = im('rue.jpg') if R3 else im('foule.jpg'); yy, xx = np.mgrid[0:864, 0:1536].astype('float32'); KD = np.clip((yy - 250) / 520, 0, 1) ** 1.4; KF = cv2.GaussianBlur(np.pad(np.ones((400, 350), 'float32'), ((0, 464), (590, 596))), (0, 0), 16); KU = np.clip((xx - 600) / 340, 0, 1)
if R3:
    FO = []; rf = np.random.default_rng(11); PH = 10; CACHE = {}
    for n in range(24):   # rangs, du plus lointain au plus proche
        pr = .06 + .8 * (n / 23) ** 1.75; nb = int((1500 if V else 2500) / (150 * 1.18 * pr * 1.9)) + 2
        for m_ in range(nb): x_ = (m_ - (nb - 1) / 2 + rf.uniform(-.28, .28)) * 150 * 1.18; pv = pr * rf.uniform(.86, 1.16); FO.append((pv, x_ * pr * 1.9, int(rf.integers(0, 8)), rf.random() * 2, rf.uniform(.8, 1.12), rf.uniform(-9, 9)))
    FO.sort(key=lambda v: v[0])
    def fiche(i, f, q):   # personnage i, phase f, taille q : mis en réserve
        c = (i, f, q)
        if c not in CACHE: L, a, ax, ay = GENS[i]; I, A_ = foulee(L, a, ax, f / PH); e = q / 100; CACHE[c] = cv2.resize(I * A_[..., None], None, fx=e, fy=e, interpolation=cv2.INTER_AREA), cv2.resize(A_, None, fx=e, fy=e, interpolation=cv2.INTER_AREA), ax * e, ay * e
        return CACHE[c]
def foule3d(t):
    d = t - T3; k = es(ph(d, 0, 2.7)); z = mx(1., .86, k) if V else mx(1., .7, k); cam = mx(1.06, 1.5, k); HZ = mx(850, 560, k) if V else mx(500, 235, k); U_ = 795 * z; X0 = W / 2   # grue : la caméra monte à une fois et demie la taille des coureurs
    e = (H / 864) * mx(1.1, 1.02, k); px = (614 if V else 768); F = cv2.warpAffine(RU, np.float32([[e, 0, X0 - px * e], [0, e, HZ + 14 - 470 * e]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    soleil(F, X0 + (582 - px) * e, HZ + 14 - 140 * e, .38)
    for pr, x_, i, dp, lu, dy_ in FO:
        x, y = X0 + x_ * z, HZ + cam * U_ * pr + dy_ * pr; q = max(6, int(100 * 1.9 * pr * z / 3) * 3)
        if x < -160 or x > W + 160: continue
        p = t * PAS + dp; f = p % 1; I, a, ax, ay = fiche(i, int(f * PH), q); y -= abs(math.cos(math.pi * f)) ** 1.5 * 13 * pr
        if pr > .22: ombre(F, x, y, 80 * pr * 1.9 * z, 10 * pr * 1.9 * z, .5, 5)
        if int(p) % 2: I, a, ax = I[:, ::-1], a[:, ::-1], a.shape[1] - ax
        X_, Y_ = int(x - ax), int(y - ay); x0, y0, x1, y1 = max(0, X_), max(0, Y_), min(W, X_ + a.shape[1]), min(H, Y_ + a.shape[0])
        if x1 > x0 and y1 > y0: A_ = a[y0 - Y_:y1 - Y_, x0 - X_:x1 - X_, None]; br = .62 * (1 - pr) ** 2.2; R = F[y0:y1, x0:x1]; R *= 1 - A_; R += I[y0 - Y_:y1 - Y_, x0 - X_:x1 - X_] * lu * (1 - br) + A_ * np.float32([.36, .6, .9]) * br
    yp = HZ + cam * U_ * 1.04; ombre(F, X0, yp + 2, 185 * z, 22 * z, .7, 10); paki(F, t, X0, yp, 1.2 * z); poussiere(F, t, 1, 60, -90); return envol(F, d)
def envol(F, d):   # la caméra s'élève : zoom flou
    q = ei(ph(d, 2.45, 3.0))
    if q > 0:
        G_ = np.zeros_like(F)
        for i in range(14): s = 1 + q * .5 * i / 13; G_ += cv2.warpAffine(F, np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H))
        F = G_ / 14 + q * q * np.float32([.35, .6, .8])
    return F
def plan4(t):
    if R3: return foule3d(t)
    d = t - T3; p = t * PAS * math.pi; b = np.abs(np.sin(p + np.sin(xx / 95 + yy * .004) * 1.1)) * 11 * KD; w = np.sin(KU * 7.5 - t * 11) * 9 * np.minimum(1, KU * 2) * KF; I = cv2.remap(K, xx + np.sin(p + yy / 200) * 2.5 * KD, yy + b * (1 - KF) + 5 * KF * abs(math.sin(p)) + w, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); I *= (1 + .15 * np.cos(KU * 7.5 - t * 11) * KF)[..., None]
    z = mx(1.24, 1.02, es(ph(d, 0, 2.7))) if V else mx(1.32, 1.03, es(ph(d, 0, 2.7))); F = cadre(I, z, .505 if V else .52, mx(.5, .42, es(ph(d, 0, 3))), 0, math.sin(t * 5) * 3, 0); soleil(F, W * .505 + 545 * z if V else W * .52 + (1015 - 798) * W / 1536 * z, 300 if V else 160, .42); poussiere(F, t, 1, 60, -90)
    return envol(F, d)
# ---- étalonnage : halo des hautes lumières, contraste, vignette, grain
yv, xv = np.mgrid[0:H, 0:W].astype('float32'); VI = (1 - .42 * np.clip((((xv - W / 2) / (W * .62)) ** 2 + ((yv - H / 2) / (H * .66)) ** 2) - .25, 0, 1))[..., None]; GR = rng.normal(0, .013, (H + 64, W + 64, 1)).astype('float32')
def etal(F, n, f=1.):
    F = np.clip(F, 0, 1.6); p = cv2.resize(np.clip(F - .72, 0, 1), (W // 8, H // 8), interpolation=cv2.INTER_AREA); F = F + cv2.resize(cv2.GaussianBlur(p, (0, 0), 14), (W, H)) * .55 * f; F = F / (1 + np.maximum(0, F - .85) * .6); L = F.mean(2, keepdims=True); F = F + (np.float32([.035, .008, -.012]) * (1 - np.clip(L * 2.4, 0, 1)) + np.float32([-.02, .008, .028]) * np.clip(L * 1.6 - .5, 0, 1)) * f; F = np.clip(F, 0, 1); F = F * (1 - .16 * f) + (F * F * (3 - 2 * F)) * .16 * f; g = np.random.default_rng(n).integers(0, 64, 2)
    return (np.clip(F * (1 - (1 - VI) * f) + GR[g[0]:g[0] + H, g[1]:g[1] + W], 0, 1) * 255).astype('uint8')
def image(t, n, drone=None):
    if t < T4: F = plan1(t) if t < T1 else plan2(t) if t < T2 else plan3(t) if t < T3 else plan4(t); f = 1.
    else: F = drone.astype('float32') / 255; f = 1 - .75 * ph(t, T4 + 10.2, T4 + 10.8); F = F + max(0, 1 - (t - T4) / .4) ** 2 * np.float32([.35, .6, .8])
    for c in (T1, T2, T3):   # éclair doux sur les coupes
        if 0 <= t - c < .14: F = F * 1.0 + (1 - (t - c) / .14) * .28
    return etal(F * cl(t / .35), n, f)
if __name__ == '__main__':
    out, dr = sys.argv[1:3]
    if len(sys.argv) > 3 and sys.argv[3] != 'segment':
        for t in sys.argv[3:]: t = float(t); cv2.imwrite(f'{out}/{t:05.2f}.jpg', image(t, int(t * 25)), [1, 90])
    else:
        a, b = (float(v) for v in sys.argv[4:6]) if len(sys.argv) > 3 else (0, FIN); cap = cv2.VideoCapture(dr) if b > T4 else None; n0 = round(T4 * FPS); i0 = round(a * FPS)
        if cap and i0 > n0: cap.set(cv2.CAP_PROP_POS_FRAMES, i0 - n0)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-threads', '2', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(i0, round(b * FPS)): ff.stdin.write(image(i / FPS, i, cap.read()[1] if i >= n0 else None).tobytes())
        ff.stdin.close(); ff.wait(); print('segment', a, b, flush=True)
