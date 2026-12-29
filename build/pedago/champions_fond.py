# Prolonge le décor (fond et sol) sur les côtés et en haut : python3 champions_fond.py entree sortie echelle gauche droite haut
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32); k = int(sys.argv[3]); h, w = im.shape[:2]; L, R, T = [int(v) * k for v in sys.argv[4:7]]; rng = np.random.default_rng(3)
def cote(b, n):   # moyenne du bord, lissée en hauteur, avec un grain léger
    c = cv2.GaussianBlur(b.mean(1, keepdims=True), (1, 0) if 0 else (1, 31 * k | 1), 0); return np.repeat(c, n, 1)
g, d = im[:, :14 * k], im[:, -14 * k:]; m = np.linspace(1, 0, 150 * k)[None, :, None]
z = 150 * k; a, b = cote(g, L + z), cote(d, R + z); o = np.concatenate([a[:, :L], im, b[:, :R]], 1)
# fondu vers le bord, sauf sur la coupe, les lettres et le drapeau (couleur différente du fond)
gar = lambda v, r: cv2.GaussianBlur(cv2.erode((np.abs(v - r).max(2) < 30).astype(np.float32), np.ones((9 * k, 9 * k))), (0, 0), 5 * k)[..., None]
v = o[:, L:L + z]; q = m * gar(v, a[:, :z]); o[:, L:L + z] = v * (1 - q) + a[:, :z] * q; v = o[:, L + w - z:L + w]; q = m[:, ::-1] * gar(v, b[:, :z]); o[:, L + w - z:L + w] = v * (1 - q) + b[:, :z] * q
if T: haut = np.repeat(cv2.GaussianBlur(o[:10 * k].mean(0, keepdims=True), (201 * k | 1, 1), 0), T, 0); o = np.concatenate([haut, o], 0)
if T: m = np.linspace(1, 0, 40 * k)[:, None, None]; o[T:T + 40 * k] = o[T:T + 40 * k] * (1 - m) + haut[:1] * m
o += cv2.GaussianBlur(rng.normal(0, 1.6, o.shape[:2]).astype(np.float32), (0, 0), .7 * k)[..., None] * 1.4
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
