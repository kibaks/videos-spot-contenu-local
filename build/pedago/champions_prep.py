# python3 champions_prep.py icones planche.png sortie.webp   : 16 icônes 3D détourées du noir et recentrées (grille 4 × 4)
# python3 champions_prep.py portrait entree.png sortie.webp  : contour nettoyé d'un portrait détouré (le visage n'est pas modifié)
import sys, cv2, numpy as np
from PIL import Image
q, e, s = sys.argv[1:4]
if q == 'icones':
    im = np.array(Image.open(e).convert('RGB')); n = im.shape[0]; c = n // 4; mx = im.max(2); m = (mx > 20).astype('uint8')
    f = np.pad(1 - m, 1, constant_values=1); cv2.floodFill(f, None, (0, 0), 2); plein = (f[1:-1, 1:-1] != 2).astype('uint8')
    k, lab, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(plein, np.ones((5, 5), 'uint8'))); al = cv2.GaussianBlur(cv2.erode(plein, np.ones((3, 3), 'uint8')).astype(np.float32), (0, 0), .9)
    out = np.zeros((n, n, 4), np.uint8); cel = {}
    for i in range(1, k):
        if st[i, 4] > (n / 1024) ** 2 * 60: cel.setdefault((int(ce[i][1] // c), int(ce[i][0] // c)), []).append(i)
    for (r, l), L in cel.items():
        M = np.isin(lab, L); y, x = np.where(M); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; z = np.dstack([im[y0:y1, x0:x1], (al[y0:y1, x0:x1] * M[y0:y1, x0:x1] * 255).astype('uint8')])
        g = min(c * .84 / (x1 - x0), c * .8 / (y1 - y0), 1.12); z = np.array(Image.fromarray(z).resize((int((x1 - x0) * g), int((y1 - y0) * g)), Image.LANCZOS)); h, w = z.shape[:2]; a, b = r * c + int(c * .94) - h, l * c + (c - w) // 2; out[a:a + h, b:b + w] = z
    print(len(cel), 'icônes'); Image.fromarray(out).save(s, quality=94, method=6)
else:
    im = np.array(Image.open(e)).astype(np.float32); a = np.clip((im[..., 3] / 255 - .3) / .62, 0, 1); d = (im[..., 3] > 250).astype(np.float32); d = cv2.erode(d, np.ones((3, 3)))
    b = cv2.GaussianBlur(im[..., :3] * d[..., None], (0, 0), 2.2); n = cv2.GaussianBlur(d, (0, 0), 2.2)[..., None]; c = np.where((d < .5)[..., None] & (n > .03), b / np.maximum(n, .03), im[..., :3])
    Image.fromarray(np.dstack([c, cv2.GaussianBlur(a, (0, 0), .5) * 255]).clip(0, 255).astype('uint8')).save(s, quality=96, method=6)
