# Logo « Contenu local ». python3 logo.py <police Cinzel 700, la police à empattements de la charte> <dossier de sortie> [index.html de l'application]
# Le C bleu, ouvert à droite, entoure la RDC et l'étoile du drapeau ; le L doré, droit, se tient à côté ; point rouge au bout du L.
import json, math, re, sys, os
from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen
# ORF : or foncé, lisible sur fond blanc
ICI = os.path.dirname(os.path.abspath(__file__)); POL, OUT = sys.argv[1:3]; APP = sys.argv[3] if len(sys.argv) > 3 else None
BLEU, NUIT, OR, ROUGE, ORF = '#1d4d93', '#0a2350', '#f2bd35', '#e1000d', '#b07a0c'; R, E, OUV = 102, 21, 47   # rayon et épaisseur du C, demi-ouverture en degrés
LX, LH, LB, LL = 236, 18, 222, 300   # L : axe du montant, haut, bas, bout du pied
LE = 316   # largeur de l'emblème
pts = [[float(v) for v in p.split(',')] for p in re.findall(r'[-\d.]+,[-\d.]+', json.load(open(f'{ICI}/../../assets/rdc.json'))['d'].split('Z')[0])]
def rdp(P, e):
    if len(P) < 3: return P
    (x1, y1), (x2, y2) = P[0], P[-1]; L = math.hypot(x2 - x1, y2 - y1) or 1e-9; D = [abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L if L > 1e-6 else math.hypot(x - x1, y - y1) for x, y in P]; k = max(range(len(P)), key=D.__getitem__)
    return rdp(P[:k + 1], e)[:-1] + rdp(P[k:], e) if D[k] > e else [P[0], P[-1]]
m = len(pts) // 2; pts = rdp(pts[:m + 1], 7)[:-1] + rdp(pts[m:] + pts[:1], 7)[:-1]
X, Y = [p[0] for p in pts], [p[1] for p in pts]; cx, cy = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2; k = 80 / max(math.hypot(x - cx, y - cy) for x, y in pts); P = [(120 + (x - cx) * k, 120 + (y - cy) * k) for x, y in pts]
n = len(P); mil = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); entre = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); f = lambda p: f'{p[0]:.1f} {p[1]:.1f}'
CARTE = 'M' + f(entre(P[0], P[1], .3)) + ''.join(f'L{f(entre(P[i % n], P[i - 1], .3))}Q{f(P[i % n])} {f(entre(P[i % n], P[(i + 1) % n], .3))}' for i in range(1, n + 1)) + 'Z'
pol = lambda a, r=R: (120 + r * math.sin(math.radians(a)), 120 - r * math.cos(math.radians(a)))
A2 = f'M{f(pol(OUV))}A{R} {R} 0 1 0 {f(pol(180 - OUV))}'; A1 = f'M{LX} {LH}V{LB}H{LL}'; PT = (LL, LB)
SX, SY, SR = 125, 117, 29; ETOILE = 'M' + 'L'.join(f((SX + (SR if i % 2 == 0 else SR * .42) * math.sin(math.pi * i / 5), SY - (SR if i % 2 == 0 else SR * .42) * math.cos(math.pi * i / 5))) for i in range(10)) + 'Z'
def emb(c1, c2, et=OR, cl=''): return f'<path class="cl-b" pathLength="100" d="{A2}" fill="none" stroke="{c1}" stroke-width="{E}" stroke-linecap="round"/><path class="cl-o" pathLength="100" d="{A1}" fill="none" stroke="{OR}" stroke-width="{E}" stroke-linecap="round" stroke-linejoin="round"/><path class="cl-c" pathLength="100" d="{CARTE}" fill="{c2}" stroke="{c2}" stroke-width="2.5" stroke-linejoin="round"/><path class="cl-e" d="{ETOILE}" fill="{et}" stroke="{et}" stroke-width="3" stroke-linejoin="round"/><g class="cl-p"><circle cx="{PT[0]:.1f}" cy="{PT[1]:.1f}" r="14.5" fill="{ROUGE}"/></g>'
T = TTFont(POL); G, CM = T.getGlyphSet(), T.getBestCmap(); U = T['head'].unitsPerEm
def mot(s, x, y, t, c, ls=0, cl=None):
    o = []
    for ch in s:
        g = CM[ord(ch)]; p = SVGPathPen(G, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); G[g].draw(TransformPen(p, (t / U, 0, 0, -t / U, x, y)))
        if p.getCommands(): o.append(p.getCommands()); 
        x += G[g].width * t / U + ls
    return (''.join(f'<path{(" class=%s style=--i:%d" % (cl, i)) if cl else ""} d="{d}"/>' for i, d in enumerate(o)) if cl else f'<path fill="{c}" d="{"".join(o)}"/>'), x
svg = lambda w, h, c, vb=None: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb or f"0 0 {w} {h}"}" role="img" aria-label="Contenu local">{c}</svg>\n'
def largeur(s, t, ls=0): return sum(G[CM[ord(c)]].width * t / U + ls for c in s) - ls
def or_(n, y1, y2, clair): c = ['#fff0b8', '#f6cf5e', '#e3a326', '#f8d977'] if clair else ['#d9a02b', '#b97f12', '#8f5d05', '#c08a1c']; return f'<linearGradient id="{n}" gradientUnits="userSpaceOnUse" x1="0" y1="{y1}" x2="0" y2="{y2}">' + ''.join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in zip((0, .42, .62, 1), c)) + '</linearGradient>'
def filet(x1, x2, y, c): m = (x1 + x2) / 2; return f'<path fill="{c}" d="M{x1:.1f} {y}L{m - 12:.1f} {y - 1.6}V{y + 1.6}ZM{x2:.1f} {y}L{m + 12:.1f} {y - 1.6}V{y + 1.6}Z"/><path fill="{ROUGE}" d="M{m:.1f} {y - 6}l6 6-6 6-6-6Z"/>'
def horizontal(c1, c2, clair):
    n = 'oc' if clair else 'of'; w = largeur('Contenu', 104, 1); esp = (w - 8 - largeur('LOCAL', 58)) / 4; a, _ = mot('Contenu', 350, 128, 104, f'url(#{n}1)', 1); b, _ = mot('LOCAL', 354, 194, 58, f'url(#{n}2)', esp)
    return svg(round(350 + w + 10), 240, f'<defs>{or_(n + "1", 52, 130, clair)}{or_(n + "2", 152, 196, clair)}</defs>' + emb(c1, c2) + a + b)
def vertical(c1, c2, clair):
    n = 'vc' if clair else 'vf'; w = largeur('Contenu local', 51, 1); a, _ = mot('Contenu local', 230 - w / 2, 308, 51, f'url(#{n})', 1); return svg(460, 350, f'<defs>{or_(n, 270, 310, clair)}</defs><g transform="translate({230 - LE / 2:.0f} 4)">{emb(c1, c2)}</g>' + a + filet(230 - w / 2 + 40, 230 + w / 2 - 40, 333, OR if clair else ORF))
def petit():  # onglet du navigateur : C et L seuls, avec l'étoile, lisibles en tout petit
    a = f'M{f(pol(44, 84))}A84 84 0 1 0 {f(pol(136, 84))}'; e = 'M' + 'L'.join(f((120 + (40 if i % 2 == 0 else 17) * math.sin(math.pi * i / 5), 123 - (40 if i % 2 == 0 else 17) * math.cos(math.pi * i / 5))) for i in range(10)) + 'Z'
    return svg(300, 300, f'<g transform="translate(-14 30)"><path d="{a}" fill="none" stroke="{BLEU}" stroke-width="38" stroke-linecap="round"/><path d="M222 38V202H290" fill="none" stroke="{OR}" stroke-width="38" stroke-linecap="round" stroke-linejoin="round"/><path d="{e}" fill="{BLEU}" stroke="{BLEU}" stroke-width="5" stroke-linejoin="round"/></g>')
os.makedirs(OUT, exist_ok=True); S = {'contenu_local_horizontal': horizontal(BLEU, BLEU, False), 'contenu_local_horizontal_blanc': horizontal('#ffffff', '#ffffff', True).replace(f'class="cl-e" d="{ETOILE}" fill="{OR}" stroke="{OR}"', f'class="cl-e" d="{ETOILE}" fill="{BLEU}" stroke="{BLEU}"'), 'contenu_local_vertical': vertical(BLEU, BLEU, False), 'contenu_local_vertical_blanc': vertical('#ffffff', '#ffffff', True).replace(f'class="cl-e" d="{ETOILE}" fill="{OR}" stroke="{OR}"', f'class="cl-e" d="{ETOILE}" fill="{BLEU}" stroke="{BLEU}"'), 'contenu_local_icone': petit(), 'contenu_local_embleme': svg(LE, 240, emb(BLEU, BLEU))}
for nom, s in S.items(): open(f'{OUT}/{nom}.svg', 'w', encoding='utf8').write(re.sub(r' (class="cl-\w"|pathLength="100")', '', s))
# --- Chargement animé : tout en CSS, visible avant même que l'application arrive.
LV = largeur('Contenu local', 51, 1); X0 = 230 - LV / 2; l2, _ = mot('Contenu local', X0, 308, 51, '', 1, 'cl-l'); plein, _ = mot('Contenu local', X0, 308, 51, '#fff', 1)
CSS = f"""#chargement{{position:fixed;inset:0;z-index:100;display:grid;place-items:center;background:radial-gradient(circle at 50% 42%,#2a63bd,#1d4d93 42%,#0a2350);transition:opacity .5s,visibility .5s}}#chargement svg{{width:min(23rem,72vw);overflow:visible}}#chargement.fini{{opacity:0;visibility:hidden}}#chargement.fini svg{{scale:1.12;transition:scale .5s ease-in}}
.cl-o,.cl-b{{stroke-dasharray:100 200;animation:cl-t 1.15s cubic-bezier(.6,0,.25,1) both}}.cl-o{{animation-delay:.75s;animation-duration:.95s}}@keyframes cl-t{{from{{stroke-dashoffset:100;opacity:0}}1%{{opacity:1}}to{{stroke-dashoffset:0}}}}
.cl-p{{animation:cl-r .01s 1.6s both}}@keyframes cl-r{{from{{opacity:0}}}}.cl-p circle{{transform-box:fill-box;transform-origin:center;animation:cl-z .35s 1.6s cubic-bezier(.2,1.7,.4,1) both,cl-b 1.5s 2.7s ease-in-out infinite}}@keyframes cl-z{{from{{scale:0}}}}@keyframes cl-b{{50%{{scale:1.28}}}}
.cl-c{{stroke-dasharray:100;animation:cl-c 1.2s .35s ease-in-out both,cl-f .5s 1.35s ease-out both}}@keyframes cl-c{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}@keyframes cl-f{{from{{fill-opacity:0}}}}
.cl-e{{transform-box:fill-box;transform-origin:center;animation:cl-e .7s 1.6s cubic-bezier(.2,1.7,.4,1) both}}@keyframes cl-e{{from{{transform:scale(0) rotate(-144deg)}}}}.cl-h{{transform-origin:120px 120px;animation:cl-h 1.1s 1.75s ease-out both}}@keyframes cl-h{{0%{{transform:scale(.6);opacity:0}}8%{{opacity:.6}}to{{transform:scale(1.42);opacity:0}}}}
.cl-s{{animation:cl-s 1s 2.35s ease-in-out both}}@keyframes cl-s{{from{{transform:translateX(-130px)}}to{{transform:translateX(560px)}}}}.cl-f{{transform-origin:230px 333px;animation:cl-f2 .6s 2s ease-out both}}@keyframes cl-f2{{from{{transform:scaleX(0)}}}}.cl-l{{fill:url(#cl-or);animation:cl-l .55s calc(1.45s + var(--i)*.045s) cubic-bezier(.2,.8,.2,1) both}}@keyframes cl-l{{from{{transform:translateY(34px);opacity:0}}}}@media(prefers-reduced-motion:reduce){{#chargement *{{animation:none!important}}.cl-h{{opacity:0}}}}"""
corps = emb('#ffffff', '#ffffff', BLEU); ANIM = f'<svg viewBox="0 0 460 350" aria-hidden="true"><g transform="translate({230 - LE / 2:.0f} 4)"><circle class="cl-h" cx="120" cy="120" r="104" fill="none" stroke="{OR}" stroke-width="4"/>{corps}</g><defs>{or_("cl-or", 270, 310, True)}<clipPath id="cl-m">{plein}</clipPath></defs>{l2}<g clip-path="url(#cl-m)"><path class="cl-s" d="M0 260h46l-26 60h-46Z" fill="#fff" opacity=".85"/></g><g class="cl-f">{filet(X0 + 40, 230 + LV / 2 - 40, 333, OR)}</g></svg>'
BLOC = f'<!--chargement--><style>{CSS}</style><div id="chargement" role="status" aria-label="Chargement en cours">{ANIM}</div><noscript><style>#chargement{{display:none}}</style></noscript><!--/chargement-->'
open(f'{ICI}/chargement.html', 'w', encoding='utf8').write(f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>Contenu local</title><body style="margin:0">{BLOC}</body></html>')
if APP:
    h = re.sub(r'<!--chargement-->.*?<!--/chargement-->', '', open(APP, encoding='utf8').read(), flags=re.S); open(APP, 'w', encoding='utf8').write(h.replace('<body>', '<body>' + BLOC, 1))
    import shutil; A = os.path.dirname(APP); shutil.copy(f'{OUT}/contenu_local_icone.svg', f'{A}/public/icone.svg'); shutil.copy(f'{OUT}/contenu_local_horizontal_blanc.svg', f'{A}/src/images/contenu-local-blanc.svg')
print('points de la carte', n, '; bloc', len(BLOC), 'octets')
