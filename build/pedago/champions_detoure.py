# python3 champions_detoure.py : détoure la coupe, les lettres et le drapeau (champions_portrait_hd.jpg) et isole le reflet au sol → assets/pedago/champions_objet.webp, champions_reflet.webp
import cv2,numpy as np
A='../../assets/pedago/'; I=cv2.imread(A+'champions_portrait_hd.jpg'); X0,X1,Y0,Y1=900,3100,1900,4672; C=I[Y0:Y1,X0:X1]; BAS=4085-Y0
h,w=C.shape[:2]; k=3; s=cv2.resize(C,(w//k,h//k),interpolation=cv2.INTER_AREA); f=s.astype(int); b,g,r=f[...,0],f[...,1],f[...,2]; bas=BAS//k
chaud=(r-b>14)&(r>26); ciel=(b>185)&(g>105); M=np.full(s.shape[:2],cv2.GC_PR_BGD,np.uint8); M[(b>r*2+18)&(b<135)&(g<62)]=cv2.GC_BGD
pr=cv2.morphologyEx((chaud|ciel).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); M[pr>0]=cv2.GC_PR_FGD; M[cv2.erode((chaud|ciel).astype(np.uint8),np.ones((3,3),np.uint8))>0]=cv2.GC_FGD; M[bas+6:]=cv2.GC_BGD
# drapeau : contour relevé à la main (plis sombres de la même teinte que le fond)
DR=np.array([(1283,374),(1300,362),(1380,366),(1400,372),(1424,385),(1455,382),(1500,400),(1545,440),(1590,510),(1625,590),(1650,640),(1690,720),(1725,805),(1740,835),(1772,865),(1766,880),(1700,885),(1660,870),(1640,840),(1632,770),(1600,640),(1470,622),(1440,560),(1420,510),(1408,450),(1395,420),(1380,412),(1300,412),(1285,400)],float); DR=((DR-[924,0])/.42/k).astype(np.int32); z=np.zeros(s.shape[:2],np.uint8); cv2.fillPoly(z,[DR],1)
M[(cv2.dilate(z,np.ones((7,7),np.uint8))>0)&(M!=1)]=cv2.GC_PR_FGD; M[cv2.erode(z,np.ones((9,9),np.uint8))>0]=cv2.GC_FGD
xx=np.arange(w); LB=np.interp(xx,[0,148,252,1700,2200],[2150,2156,2172,2112,2112]); yy=np.arange(h)[:,None]  # ligne de base des lettres
cv2.grabCut(s,M,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); m=((M==1)|(M==3)).astype(np.uint8)
n,L,T,_=cv2.connectedComponentsWithStats(m); m=(L==1+np.argmax(T[1:,4])).astype(np.uint8)
# trous sombres ou reflets bleus à l'intérieur de l'objet : rebouchés s'ils sont petits
n,L,T,_=cv2.connectedComponentsWithStats(1-m); 
for i in range(1,n):
    if T[i,4]<700: m[L==i]=1
# affinage du bord en pleine définition : filtre guidé
G=cv2.cvtColor(C,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; p=cv2.resize(m.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR); R=9; bl=lambda x:cv2.blur(x,(2*R+1,2*R+1)); mi,mp=bl(G),bl(p); a=(bl(G*p)-mi*mp)/(bl(G*G)-mi*mi+2e-4); q=np.clip(bl(a)*G+bl(mp-a*mi),0,1)
al=np.clip((cv2.GaussianBlur(p,(0,0),4.2)*.9+q*.1-.45)/.28,0,1); al*=np.clip((LB[None,:]+3-yy)/3,0,1)
# couleur du bord : reprise à l'intérieur de l'objet (pas de liseré bleu nuit)
d=(al>.97).astype(np.uint8); F=C.copy(); fl=C.astype(np.float32)*d[...,None]; W=d.astype(np.float32); B1=cv2.GaussianBlur(fl,(0,0),4); W1=cv2.GaussianBlur(W,(0,0),4)[...,None]; bord=(al<.97)&(W1[...,0]>.02); F[bord]=np.clip((B1/np.maximum(W1,1e-3))[bord],0,255)
cv2.imwrite(A+'champions_objet.webp',np.dstack([F,(al*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,95])
# reflet : lumière ajoutée par l'objet au sol, sans le fond
H0=2085; rf=C[H0:].astype(np.float32); ref=np.median(I[Y0+H0:Y1,300:700].astype(np.float32),1,keepdims=True); rf=np.maximum(rf-cv2.GaussianBlur(ref,(1,31),0)-9,0)*1.06; x=np.arange(w); fx=np.clip((x-20)/170,0,1)*np.clip((w-120-x)/230,0,1); y=np.arange(rf.shape[0]); fy=np.clip(1-(y-90)/(rf.shape[0]-100),0,1)**.8
rf*=(fx[None,:]*fy[:,None]*np.clip((y[:,None]+H0-LB[None,:])/5,0,1))[...,None]; rf=cv2.GaussianBlur(rf,(0,0),1.5); cv2.imwrite(A+'champions_reflet.webp',np.clip(rf,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93]); print(w,h,BAS,rf.shape)
t=np.full_like(C,255)*0+np.array([255,0,255],np.uint8); v=(F*al[...,None]+t*(1-al[...,None])).astype(np.uint8); cv2.imwrite('/tmp/claude-0/s/055834469970/scratchpad/ch/cut.jpg',cv2.resize(np.hstack([v[:2240],C[:2240]]),None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))
