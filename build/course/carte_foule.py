# python3 build/course/carte_foule.py : modèle de la carte de la RDC formée par la foule, vue du ciel (contour exact de assets/rdc.json), drapeau unique au centre
import json,random,math,re
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
d=json.load(open('assets/rdc.json'))['d']; R=max([[tuple(map(float,p)) for p in re.findall(r'(-?[\d.]+),(-?[\d.]+)',s)] for s in re.split('[Mm]',d) if s],key=len); xs=[p[0] for p in R]; ys=[p[1] for p in R]
S=2; W,H=1344*S,768*S; k=690*S/(max(ys)-min(ys)); ox=(W-(max(xs)-min(xs))*k)/2; P=[(ox+(x-min(xs))*k,39*S+(y-min(ys))*k) for x,y in R]; rng=np.random.default_rng(3)
g=lambda a,b,m: np.asarray(Image.fromarray((rng.random((b,a))*255).astype('uint8')).resize((W,H),m),float)/255
im=Image.fromarray(np.clip(np.array([168,92,54.])[None,None]*(0.86+.2*g(168,96,3)+.1*g(W//4,H//4,2))[...,None],0,255).astype('uint8')); m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon(P,fill=255); M=np.asarray(m); pts=[]; st=6.6*S
for y in np.arange(0,H,st):
    for x in np.arange(0,W,st):
        X=x+rng.normal(0,st*.22); Y=y+rng.normal(0,st*.22)
        if 0<=int(X)<W and 0<=int(Y)<H and M[int(Y),int(X)]: pts.append((X,Y))
cx,cy=np.mean(pts,0); pts=[p for p in pts if math.hypot(p[0]-cx,p[1]-cy)>34*S]
sh=Image.new('L',(W,H)); ds=ImageDraw.Draw(sh)
for X,Y in pts: ds.line((X,Y,X+7*S,Y+4*S),fill=130,width=3*S)
im=Image.composite(Image.new('RGB',(W,H),(60,28,18)),im,sh.filter(ImageFilter.GaussianBlur(S*.7))); D=ImageDraw.Draw(im); C=[(236,236,232),(40,78,150),(240,196,40),(236,118,34),(44,128,66),(196,40,44),(120,60,140),(64,66,76),(150,190,220),(20,40,90)]
for X,Y in pts:
    r=2.3*S; D.ellipse((X-r*1.25,Y-r*.9,X+r*1.25,Y+r*.9),fill=C[rng.integers(len(C))]); D.ellipse((X-r*.6,Y-r*.7,X+r*.6,Y+r*.5),fill=(38,24,20))
fl=Image.open('assets/course/ref_drapeau.png').convert('RGB').resize((56*S,42*S)); D.line((cx,cy+8*S,cx,cy-48*S),fill=(120,84,48),width=2*S); im.paste(fl,(int(cx+S),int(cy-48*S))); D.ellipse((cx-4*S,cy+2*S,cx+4*S,cy+9*S),fill=(29,77,170))
im.resize((1344,768),1).save('assets/course/ref_carte_foule.jpg',quality=93); print(len(R),'points',len(pts),'personnes')
