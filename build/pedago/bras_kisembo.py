# Complète la manche et la main de Kisembo, coupées au bord gauche de l'image d'origine. usage : python3 bras_kisembo.py entree sortie
import sys, numpy as np, cv2
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32); H, W, _ = a.shape; M = 90
o = np.zeros((H, W + M, 4), np.float32); o[:, M:] = a
X = np.array([739, 800, 900, 1050, 1200, 1350, 1480, 1560, 1606]); Y = np.array([0, 17, 33, 47, 55, 56, 50, 44, 40.])
def P(x, y):
    t = np.arange(x[0], x[-1] + 1); v = np.interp(t, x, y); m = 25; v = np.convolve(np.pad(v, m, mode='edge'), np.ones(2 * m + 1) / (2 * m + 1), 'valid'); return lambda q: np.interp(q, t, v)
man = P(X, Y); main = P([1607, 1640, 1700, 1770, 1830, 1858], [16, 22, 27, 22, 10, 0.])
for y in range(739, 1859):
    s = y <= 1606; w = float(man(y) if s else main(y))
    if w < .5: continue
    n = int(np.ceil(w)) + 2; d = np.arange(1, n + 1); c = a[y, 3:3 + n * 2, :3]
    src = c[np.clip(d, 0, len(c) - 1)].copy()                                  # reflet du tissu ou de la peau, puis ombre vers le bord
    k = np.clip(d / max(w, 1), 0, 1)[:, None]; src *= 1 - (.13 if s else .22) * k ** 2
    lin = np.clip(1 - np.abs(d - (w - 1.5)) / 1.9, 0, 1)[:, None]; src = src * (1 - lin * .75) + np.array([[70, 72, 100]] if s else [[45, 22, 12]]) * lin * .75   # contour
    al = np.clip(w - d + .5, 0, 1) * 255
    o[y, M - d, :3] = src; o[y, M - d, 3] = al
    o[y, M:M + 3, :3] = a[y, 3, :3]; o[y, M:M + 3, 3] = 255
z = o[739:1859, :M + 4, :3].copy(); b = cv2.bilateralFilter(z, 7, 22, 5); o[739:1859, :M + 4, :3] = b
# bas de manche
yy = 1604; w = int(man(yy)); o[yy - 1:yy + 2, M - w:M + 3, :3] = o[yy - 1:yy + 2, M - w:M + 3, :3] * .45 + np.array([70, 72, 100]) * .55
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=95, method=6)
