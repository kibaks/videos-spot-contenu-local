# Incruste un visuel dans un décor à fond vert : perspective, plis et ombres du support conservés.
# usage : python3 mockups.py <decor.png> <visuel.jpg> <sortie.jpg> [ombrage 0-1] [arrondi]
import sys, cv2, numpy as np
dec, art, out = sys.argv[1:4]; k = float(sys.argv[4]) if len(sys.argv) > 4 else .8
S = 2
im = cv2.imread(dec); im = cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4); f = im.astype(np.float32)
b, g, r = cv2.split(f); green = g - np.maximum(r, b)
m = (green > 45).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m); i = 1 + np.argmax(st[1:, 4])
main = (lab == i).astype(np.uint8); main = cv2.morphologyEx(main, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
hull = cv2.convexHull(max(cv2.findContours(main, 0, 2)[0], key=cv2.contourArea)); e = .01
while True:
    q = cv2.approxPolyDP(hull, e * cv2.arcLength(hull, True), True)
    if len(q) <= 4: break
    e *= 1.15
assert len(q) == 4, len(q)
if len(sys.argv) > 5: q = cv2.boxPoints(cv2.minAreaRect(hull))[:, None]   # écran à coins arrondis : rectangle englobant
q = q[:, 0].astype(np.float32); c = q.mean(0); s = q.sum(1); d = q[:, 0] - q[:, 1]
quad = np.float32([q[s.argmin()], q[d.argmax()], q[s.argmax()], q[d.argmin()]])
print('quad', (quad / S).round().tolist(), 'ratio %.3f' % ((np.linalg.norm(quad[1] - quad[0]) + np.linalg.norm(quad[2] - quad[3])) / (np.linalg.norm(quad[3] - quad[0]) + np.linalg.norm(quad[2] - quad[1]))))
if out == '-': sys.exit()
quad = c + (quad - c) * (1 + 3 / np.linalg.norm(quad - c, axis=1, keepdims=True))   # déborde d'1 px sous le cadre
a = cv2.imread(art); h, w = a.shape[:2]
sc = max(np.linalg.norm(quad[1] - quad[0]) / w, np.linalg.norm(quad[3] - quad[0]) / h) * 1.05
if sc < 1: a = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
W = cv2.warpPerspective(a, cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad), (im.shape[1], im.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
poly = np.zeros(m.shape, np.uint8); cv2.fillConvexPoly(poly, quad.round().astype(int), 1)
al = np.clip((green - 12) / 60, 0, 1) * cv2.dilate(poly, np.ones((5, 5), np.uint8))   # clé douce : ce qui passe devant reste devant
al = np.where(cv2.erode(poly, np.ones((9, 9), np.uint8)) & (green > 30), 1, al); al = cv2.GaussianBlur(al.astype(np.float32), (0, 0), .8)[..., None]
L = cv2.GaussianBlur(np.where(main > 0, g, np.median(g[main > 0])), (0, 0), 6); L = L / np.percentile(L[main > 0], 90)
W = W * (1 - k + k * np.clip(L, .5, 1.08))[..., None] * .97
dt = cv2.distanceTransform(poly, cv2.DIST_L2, 5); W *= (1 - .30 * np.exp(-dt / (max(im.shape[:2]) * .0055)))[..., None]   # ombre du cadre sur le visuel
sp = np.clip(g - np.maximum(r, b) * 1.03, 0, None) * np.where((green > 45) | (cv2.dilate(main, np.ones((61, 61), np.uint8)) > 0), 1, 0)   # reflets verts neutralisés
f[..., 1] -= sp
o = f * (1 - al) + W * al
cv2.imwrite(out, np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(out, o.shape[1], o.shape[0])
