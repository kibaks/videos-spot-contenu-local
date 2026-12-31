# python3 build/course/carte_film.py <sortie.mp4> [t image.png] : vue du drone à la verticale, la foule arrive de tous les côtés et forme la carte exacte de la RDC autour d'un seul drapeau
import json,math,re,sys,subprocess
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2
import os; VT=bool(os.environ.get('VERT')); W,H,FPS,DUR=(1080,1920,24,8.0) if VT else (1920,1080,24,8.0); MY=770 if VT else H/2; SW,SH=(1900,3100) if VT else (2600,1500); rng=np.random.default_rng(7)
d=json.load(open('assets/rdc.json'))['d']; R=max([[tuple(map(float,p)) for p in re.findall(r'(-?[\d.]+),(-?[\d.]+)',s)] for s in re.split('[Mm]',d) if s],key=len); xs=[p[0] for p in R]; ys=[p[1] for p in R]
K=(985 if VT else 900)/(max(ys)-min(ys)); P=[((x-(max(xs)+min(xs))/2)*K,(y-(max(ys)+min(ys))/2)*K) for x,y in R]   # monde centré, 1 unité = 1 px à l'échelle 1
m=Image.new('L',(1300,1200)); ImageDraw.Draw(m).polygon([(x+650,y+600) for x,y in P],fill=255); M=np.asarray(m); T=[]; st=10.2
for y in np.arange(-560,560,st*.9):
    for x in np.arange(-640,640,st):
        X=x+rng.normal(0,2.1); Y=y+rng.normal(0,2.1)
        if 0<=int(X+650)<1300 and 0<=int(Y+600)<1200 and M[int(Y+600),int(X+650)]: T.append((X,Y))
T=np.array(T); C0=np.array([20.,-40.]); r=np.hypot(*(T-C0).T); T=T[r>64]; r=r[r>64]; N=len(T)
a=np.arctan2(T[:,1]-C0[1],T[:,0]-C0[0])+rng.normal(0,.28,N); DEP=T+np.stack([np.cos(a),np.sin(a)],1)*(rng.uniform(760,1500,N))[:,None]; t0=rng.uniform(-2.6,1.2,N)+r/900; dur=rng.uniform(3.2,4.2,N)   # arrivées étalées, de tous les côtés
COL=[(250,248,240),(66,122,214),(250,208,56),(255,132,48),(70,170,96),(224,58,56),(156,84,184),(128,132,146),(176,214,240),(48,84,170),(204,150,92),(246,150,164)]; ci=rng.integers(len(COL),size=N); ph=rng.random(N); peau=rng.integers(3,size=N)
g=lambda a,b,_v=VT: np.asarray(Image.fromarray((rng.random((a,b) if _v else (b,a))*255).astype('uint8')).resize((SW,SH),3),float)/255
sol=.80+.22*g(12,7)+.14*g(60,35)+.10*g(320,185)+.08*g(1300,750); SOL=Image.fromarray(np.clip(np.array([158,86,50.])[None,None]*sol[...,None]+np.array([10,4,0]),0,255).astype('uint8')); D=ImageDraw.Draw(SOL,'RGBA')
for _ in range(1500):   # herbes sèches et petits cailloux
    x,y=rng.uniform(0,SW),rng.uniform(0,SH); q=rng.uniform(1,3.4); D.ellipse((x,y,x+q*1.5,y+q),fill=(96,70,36,90) if rng.random()<.6 else (196,136,92,90))
for _ in range(46):    # arbustes, loin de la carte
    ang=rng.uniform(0,6.28); x,y=(SW/2+math.cos(ang)*rng.uniform(400,900),SH/2+(rng.uniform(-900,-590) if math.sin(ang)<0 else rng.uniform(640,1150))) if VT else (1300+math.cos(ang)*rng.uniform(980,1290),750+math.sin(ang)*rng.uniform(640,745)); q=rng.uniform(12,30); D.ellipse((x-q+q*.9,y-q*.7+q*.5,x+q*1.9,y+q*1.3),fill=(50,24,14,120))
    for _ in range(26): u,v=rng.normal(0,q*.45,2); w=q*rng.uniform(.2,.45); k=int(rng.uniform(-14,22)); D.ellipse((x+u-w,y+v-w,x+u+w,y+v+w),fill=(62+k,78+k,34+k//2,255))
cache={}
def perso(c,o,f,s,p):   # une personne vue d'en haut : ombre longue, épaules, bras et jambes qui alternent, tête
    k=(c,o,f,s,p)
    if k in cache: return cache[k]
    z=4; e=s*z/20.; n=int(math.ceil(17*s/20*2))|1; I=Image.new('RGBA',(n*z,n*z)); O=Image.new('L',(n*z,n*z)); th=o*math.pi/8; ux,uy=math.cos(th),math.sin(th); vx,vy=-uy,ux; cx=cy=n*z/2-2*e
    q=lambda u,v:(cx+(ux*u+vx*v)*e,cy+(uy*u+vy*v)*e); do=ImageDraw.Draw(O); do.line([q(0,0),(cx+11*e,cy+6.5*e)],fill=120,width=int(3.4*e)); do.ellipse((cx+9*e,cy+4.8*e,cx+13*e,cy+8.4*e),fill=120)
    I=Image.composite(Image.new('RGBA',I.size,(38,16,10,150)),I,O.filter(ImageFilter.GaussianBlur(e*.8))); d=ImageDraw.Draw(I); pc=[(74,46,32),(92,58,40),(58,36,26)][p]; w=[0,1,0,-1][f] if f<4 else 0; cc=COL[c]; fc=tuple(int(x*.62) for x in cc)
    for sg in(1,-1): x,y=q(2.6*w*sg,1.1*sg); d.ellipse((x-1.2*e,y-1.2*e,x+1.2*e,y+1.2*e),fill=(34,34,46,255))
    d.polygon([q(-1.3,-3),q(1.3,-3),q(1.6,0),q(1.3,3),q(-1.3,3),q(-1.7,0)],fill=cc+(255,)); d.line([q(-1.2,-2.6),q(-1.2,2.6)],fill=fc+(255,),width=max(1,int(.8*e)))
    for sg in(1,-1): x,y=q(-2*w*sg+.6,3.1*sg); d.line([q(0,2.7*sg),(x,y)],fill=cc+(255,),width=int(1.5*e)); d.ellipse((x-.7*e,y-.7*e,x+.7*e,y+.7*e),fill=pc+(255,))
    x,y=q(.4,0); d.ellipse((x-1.3*e,y-1.3*e,x+1.3*e,y+1.3*e),fill=(34,24,20,255)); d.ellipse((x-1.0*e,y-1.2*e,x+.5*e,y+.2*e),fill=(52,38,32,255))
    A=np.asarray(I.resize((n,n),Image.LANCZOS),np.float32); r=(A[...,:3],A[...,3:]/255,n); cache[k]=r; return r
FL=np.asarray(Image.open('assets/course/ref_drapeau.png').convert('RGB').resize((960,720),Image.LANCZOS),np.float32)
def drapeau(t,L):   # tissu vu de haut : bord fixé au mât, plis qui courent vers le bout, lumière et ombre des plis, transparence au soleil
    h=int(L*.70); Hh=int(h*1.75); xx,yy=np.meshgrid(np.arange(L,dtype=np.float32),np.arange(Hh,dtype=np.float32)); u=xx/L; am=u**.75; ph=u*8.2-t*7.0
    dy=L*(.050*np.sin(ph)+.020*np.sin(ph*1.9+1.3+yy/h*1.6))*am+L*.10*u**1.6; hh=h*(1-.07*u+.03*np.sin(ph+.8)*am); v=(yy-L*.10-dy)/hh; uu=u+.018*np.sin(ph+yy/h*2.2)*am
    A=np.clip((np.minimum(v,1-v))*hh+.5,0,1)*np.clip((.985+.012*np.sin(ph*.5+yy/h*5)-u)*L,0,1); S=cv2.remap(FL,np.clip(uu,0,1)*(FL.shape[1]-1),np.clip(v,0,1).astype(np.float32)*(FL.shape[0]-1),cv2.INTER_AREA if L<400 else cv2.INTER_LINEAR)
    pli=np.cos(ph+yy/h*1.1)*am+.35*np.cos(ph*2.1+yy/h*2.6)*am; lum=.93+.30*pli-.10*u; o=np.clip(S*lum[...,None]+np.maximum(0,pli-.75)[...,None]*70,0,255); return Image.fromarray(np.dstack([o,A*255]).astype('uint8'))
VI=np.linspace(-1,1,W)[None]**2*.55+np.linspace(-1,1,H)[:,None]**2*.45; VI=(1-.34*VI)[...,None]; LU=(1+.13*(np.linspace(1,-1,W)[None]*.5+np.linspace(1,-1,H)[:,None]*.5))[...,None]*np.array([1.05,1.0,.93]); sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def image(t):
    z=1.75-.75*float(sm(np.array(t/5.4))); s=round(20*z*.98/1)/1.; dr=(math.sin(t*.7)*5,math.cos(t*.55)*4); ox,oy=W/2+dr[0]*z-20*(z-1),MY+dr[1]*z+40*(z-1)
    im=SOL.transform((W,H),Image.AFFINE,(1/z,0,SW/2-ox/z,0,1/z,SH/2-oy/z),Image.BICUBIC); F=np.asarray(im,np.float32).copy()
    u=(t-t0)/dur; e=1-(1-np.clip(u,0,1))**1.7; X=DEP+(T-DEP)*e[:,None]; v=T-DEP; o=np.round(np.arctan2(v[:,1],v[:,0])/(math.pi/8)).astype(int)%16; fin=u>=1; o2=np.round(np.arctan2(C0[1]-T[:,1],C0[0]-T[:,0])/(math.pi/8)).astype(int)%16; o=np.where(fin,o2,o); f=np.where(fin,4,((t*2.9+ph)*4).astype(int)%4)
    sx=X[:,0]*z+ox; sy=X[:,1]*z+oy; ok=(sx>-40)&(sx<W+40)&(sy>-40)&(sy<H+40)
    def pose(c,oo,ff,p,px,py):
        A,al,n=perso(c,oo,ff,s,p); x0=int(round(px-n/2)); y0=int(round(py-n/2)); a,b,c1,d1=max(0,x0),max(0,y0),min(W,x0+n),min(H,y0+n)
        if a<c1 and b<d1: q=al[b-y0:d1-y0,a-x0:c1-x0]; Z=F[b:d1,a:c1]; Z+=(A[b-y0:d1-y0,a-x0:c1-x0]-Z)*q
    for i in np.where(ok)[0][np.argsort(sy[ok])]: pose(int(ci[i]),int(o[i]),int(f[i]),int(peau[i]),sx[i],sy[i])
    I=Image.fromarray(np.clip(F,0,255).astype('uint8')); cx,cy=C0[0]*z+ox,C0[1]*z+oy; k=2; L=int(150*z*k); fl=drapeau(t,L); hm=118*z   # mât vu légèrement de biais, drapeau en haut
    # ombre portée : le mât puis le drapeau, couchés sur le sol dans le sens du soleil
    om=Image.new('L',(W,H)); dd=ImageDraw.Draw(om); sx,sy=.86*hm,.50*hm; dd.line((cx,cy,cx+sx,cy+sy),fill=150,width=max(2,int(3.2*z))); a=fl.split()[3]; q=150*z; e1=(.96,.10); e2=(-.86*.72,-.50*.72)   # axes au sol : largeur du tissu, hauteur du mât
    hf=q*.70; M=np.array([[e1[0],-e2[0]*(1) ],[e1[1],-e2[1]]]); inv=np.linalg.inv(M)*k; ax,ay=cx+sx,cy+sy; ho=a.height/k; o0=(ax,ay); c=(-inv[0]@np.array(o0),-inv[1]@np.array(o0)); om=Image.fromarray(np.maximum(np.asarray(om),(np.asarray(a.transform((W,H),Image.AFFINE,(inv[0,0],inv[0,1],c[0],inv[1,0],inv[1,1],c[1]),Image.BICUBIC))*.52).astype('uint8')))
    I=Image.composite(Image.new('RGB',(W,H),(40,16,9)),I,om.filter(ImageFilter.GaussianBlur(1.5*z))); F=np.asarray(I,np.float32).copy(); s0=s; s=round(20*z*1.25); pose(1,14,4,0,cx-11*z,cy+5*z); s=s0
    I=Image.fromarray(np.clip(F,0,255).astype('uint8')); big=I.crop((int(cx-20*z),int(cy-hm-40*z),int(cx+190*z),int(cy+12*z))); b0=big.size; big=big.resize((b0[0]*k,b0[1]*k),Image.BICUBIC); dd=ImageDraw.Draw(big); gx=(cx-int(cx-20*z))*k; gy=(cy-int(cy-hm-40*z))*k; tx,ty=gx+4*z*k,gy-hm*k
    big.paste(fl,(int(tx),int(ty-150*z*k*.10+4*z*k)),fl); w0=max(3,int(4.4*z*k)); dd.line((gx,gy,tx,ty-5*z*k),fill=(120,82,44),width=w0); dd.line((gx-w0*.2,gy,tx-w0*.2,ty-5*z*k),fill=(214,168,108),width=max(1,int(w0*.38))); dd.ellipse((tx-3.4*z*k,ty-11*z*k,tx+3.4*z*k,ty-4*z*k),fill=(236,190,92)); dd.ellipse((gx-7*z*k,gy-3*z*k,gx+7*z*k,gy+4*z*k),fill=(122,58,30)); I.paste(big.resize(b0,Image.LANCZOS),(int(cx-20*z),int(cy-hm-40*z)))
    F=np.asarray(I,np.float32)*VI*LU; F=F+np.random.default_rng(int(t*FPS)).normal(0,3.2,(H,W,1)); return np.clip(F,0,255).astype('uint8')
if __name__=='__main__':
    if len(sys.argv)>3: Image.fromarray(image(float(sys.argv[2]))).save(sys.argv[3]); print(N,'personnes'); sys.exit()
    from multiprocessing import Pool
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
    with Pool(3) as p:
        for i,F in enumerate(p.imap(image,[i/FPS for i in range(int(DUR*FPS))],chunksize=4)):
            ff.stdin.write(F.tobytes())
            if i%48==0: print(i,flush=True)
    ff.stdin.close(); ff.wait(); print('CARTE FINIE',flush=True)
