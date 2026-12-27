# python3 levres_planche.py <assets/pedago/>  (à lancer dans un dossier qui contient t/hd/v1.png … v8.png, têtes détourées)
# Planche labiale → 6 positions + transitions (déformation par triangles des contours de lèvres), et têtes posées sur les 3 poses de Kalala
import numpy as np, cv2, json, sys
from PIL import Image
D=sys.argv[1]   # dossier assets/pedago/; K=2
SH={1:(0,0),2:(1,0),3:(1,0),6:(1,-1),7:(1,-1),8:(2,-1)}          # décalage du dessin dans chaque case
PT={1:[(146,282),(235,281),(163,275),(181,269),(190,273),(199,269),(218,274),(163,297),(190,305),(217,297),(170,285),(190,286.3),(210,285),(170,285.6),(190,287),(210,285.6),(150,283),(231,282),(133,283),(249,283),(190,363)],
2:[(147,282.5),(235,282),(163,271),(181,264),(191,268),(200,264),(219,271),(163,300),(190,310),(218,300),(170,281),(190,279.5),(210,281),(170,288),(190,291.5),(210,288),(152,283),(230,283),(133,283),(249,283),(190,363.5)],
3:[(145,281),(236,280),(161,266),(179,258.5),(190,262),(202,258.5),(220,266),(160,309),(190,322),(221,309),(168,275.5),(190,272.5),(212,275.5),(165,297.5),(190,305),(214,297.5),(149,281),(232,280.5),(131,277),(250,277),(190,372)],
6:[(157,292),(224,292),(165,277),(181,263.5),(190,268),(200,263.5),(215,277),(165,312),(190,324),(216,312),(178,284),(190,281.5),(202,284),(180,299),(190,302),(201,299),(173,291),(208,291),(141,286),(240,286),(190,372)],
7:[(159,291),(220,291),(166,277),(183,263),(190,267),(198,263),(213,277),(165,308),(190,320),(215,308),(187,287),(190,286),(194,287),(186,292),(190,295),(195,292),(183,289),(199,289),(144,286),(237,286),(190,369)],
8:[(149,288),(232,288),(163,274),(181,267),(190,271),(200,267),(219,274),(163,296),(190,300),(219,296),(167,283),(190,281),(214,283),(167,290),(190,292),(213,290),(151,288),(230,288),(134,283),(246,283),(190,369)]}
FIX=[(75,215),(305,215),(75,400),(305,400),(190,215),(75,300),(305,300),(190,398),(158,240),(223,240),(190,249),(105,300),(276,300),(105,250),(276,250),(130,398),(250,398)]
X0,Y0,W,H=75,215,230,185
def charge(i):
    im=np.asarray(Image.open(f't/hd/v{i}.png').convert('RGBA')).astype('float32'); sx,sy=SH[i]; return cv2.warpAffine(im,np.float32([[1,0,-sx*K],[0,1,-sy*K]]),(im.shape[1],im.shape[0]),borderMode=cv2.BORDER_REPLICATE)
I={i:charge(i) for i in PT}
def pts(i): p=list(PT[i]); c=p[20][1]; return np.float32(p+[(150,c-16),(231,c-16)]+FIX)*K
P={i:pts(i) for i in PT}
def tri(p):
    s=cv2.Subdiv2D((0,0,900,900)); [s.insert((float(a),float(b))) for a,b in p]; T=[]
    for t in s.getTriangleList():
        q=[int(np.argmin(((p-t[j:j+2])**2).sum(1))) for j in(0,2,4)]
        if all(np.abs(p[q[k]]-t[2*k:2*k+2]).max()<.6 for k in range(3)): T.append(q)
    return T
def warp(im,a,b,T,h,w):
    o=np.zeros((h,w,4),'float32')
    for t in T:
        M=cv2.getAffineTransform(a[t],b[t]); m=np.zeros((h,w),'uint8'); cv2.fillConvexPoly(m,np.round(b[t]*16).astype('int32'),1,cv2.LINE_8,4); x,y,ww,hh=cv2.boundingRect(b[t]); x0,y0=max(0,x-1),max(0,y-1); x1,y1=min(w,x+ww+2),min(h,y+hh+2)
        N=M.copy(); N[0,2]-=x0; N[1,2]-=y0; r=cv2.warpAffine(im,N,(x1-x0,y1-y0),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); s=m[y0:y1,x0:x1]>0; o[y0:y1,x0:x1][s]=r[s]
    return o
def masque(chin):      # visage sous les lunettes, jusqu'au contour de la barbe
    k=chin-363; g=[(80,232),(92,285),(107,309),(120,325+k*.35),(138,344+k*.8),(155,355+k),(172,363+k),(190,366+k),(209,363+k),(226,355+k),(243,344+k*.8),(261,325+k*.35),(274,309),(289,285),(301,232)]
    m=np.zeros((420*K,380*K),'float32'); cv2.fillPoly(m,[np.round(np.float32(g)*K).astype('int32')],1); m=cv2.GaussianBlur(m,(0,0),1.6*K/2+.6); y=np.arange(420*K)/K; return m*np.clip((y-226)/12,0,1)[:,None]
def sprite(i,j,a):
    h,w=I[1].shape[:2]
    if a==0: im=I[i]; c=PT[i][20][1]
    else:
        q=P[i]*(1-a)+P[j]*a; T=tri(q); s=a*a*(3-2*a); im=warp(I[i],P[i],q,T,h,w)*(1-s)+warp(I[j],P[j],q,T,h,w)*s; c=q[20][1]/K
    o=im.copy(); o[...,3]=im[...,3]*masque(c); return o[Y0*K:(Y0+H)*K,X0*K:(X0+W)*K]
if __name__=='__main__':
    F=[1,2,3,6,7,8]; L=[(i,i,0) for i in F]+[(i,j,a) for n,i in enumerate(F) for j in F[n+1:] for a in(.25,.5,.75)]; print(len(L),'dessins')
    # couleur de peau : alignée sur le dessin d'origine
    po=np.asarray(Image.open(D+'kalala_ouvert.webp').convert('RGB')).astype(float); e=((216+275)/2*2,161*2); front=po[int(e[1]-88):int(e[1]-62),int(e[0]-60):int(e[0]+60)].reshape(-1,3).mean(0)
    ref=I[1][int((189-68)*K):int((189-48)*K),int(145*K):int(237*K),:3].reshape(-1,3).mean(0); gain=front/ref; print('peau',front.round(),ref.round(),gain.round(2))
    col=8; A=np.zeros((((len(L)+col-1)//col)*H*K,col*W*K,4),'float32'); idx={}
    for n,(i,j,a) in enumerate(L):
        s=sprite(i,j,a); s[...,:3]*=gain; A[(n//col)*H*K:(n//col+1)*H*K,(n%col)*W*K:(n%col+1)*W*K]=s; idx[f'{i}{j}{int(a*100)}']=n
    Image.fromarray(A.clip(0,255).round().astype('uint8'),'RGBA').save('atlas.png'); json.dump(dict(idx=idx,col=col,w=W*K,h=H*K,x0=X0,y0=Y0),open('atlas.json','w'))
    # têtes de base posées sur chaque pose
    Y={'montre':((185,160),(244.5,154),268),'doigt':((223,155.5),(282,162),269),'ouvert':((216,161),(275,161),271)}; T={}
    tete=I[1].copy(); tete[...,:3]*=gain; h,w=tete.shape[:2]; yy,xx=np.mgrid[0:h,0:w]/K; cou=np.zeros((h,w),'float32')
    g=[(0,0),(380,0),(380,250),(310,250),(289,285),(278,309),(263,325),(243,344),(226,355),(209,363),(190,366),(172,363),(155,355),(138,344),(118,325),(103,309),(92,285),(70,250),(0,250)]; cv2.fillPoly(cou,[np.round(np.float32(g)*K).astype('int32')],1); cou=cv2.GaussianBlur(cou,(0,0),1.6); tete[...,3]*=cou
    for k,(g1,d1,men) in Y.items():
        im=np.asarray(Image.open(D+f'kalala_{k}.webp').convert('RGBA')).astype('float32'); a=np.float32([(145,189),(237,189)]); b=np.float32([g1,d1]); va,vb=a[1]-a[0],b[1]-b[0]; s=np.hypot(*vb)/np.hypot(*va); t=np.arctan2(vb[1],vb[0]); R=s*np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); o=b.mean(0)-R@a.mean(0); T[k]=[*map(float,R.ravel()),*map(float,o)]
        M=np.float32([[R[0,0],R[0,1],o[0]*K],[R[1,0],R[1,1],o[1]*K]]); q=tete.copy(); q[...,:3]*=q[...,3:]/255; q[...,3]=cv2.GaussianBlur(q[...,3],(0,0),.9); r=cv2.warpAffine(q,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
        cx=(g1[0]+d1[0])/2; al=im[...,3].copy(); Yy,Xx=np.mgrid[0:im.shape[0],0:im.shape[1]]/K; R3=im[...,0];B3=im[...,2];tissu=(im[...,:3].min(2)>150)|(B3>R3+12); al[(Yy<men-20)&(np.abs(Xx-cx)<118)&~tissu]=0; al[(Yy<men-46)&(np.abs(Xx-cx)<118)]=0; al=cv2.GaussianBlur(al,(0,0),1.0)*(al>0)+0*al if False else al
        # cou prolongé vers le haut, sous la mâchoire, à partir de la ligne de peau située juste sous le menton
        y1=int((men-19)*K); lig=im[y1+2]; peau=(lig[:,0]>lig[:,2]+25)&(lig[:,3]>200)&(np.abs(np.arange(im.shape[1])/K-cx)<70); xs=np.where(peau)[0]; xg,xd=xs.min(),xs.max()
        for y in range(int((men-38)*K),y1+2):
            td=np.where(tissu[y,xd-4:xd+44]&(im[y,xd-4:xd+44,3]>200))[0]; tg=np.where(tissu[y,xg-44:xg+5]&(im[y,xg-44:xg+5,3]>200))[0]; e=max(0,(y1-y)//2-6)
            xD=xd-4+td.min()+2 if len(td) else xd-e; xG=xg-44+tg.max()-2 if len(tg) else xg+e; lig2=lig.copy(); lig2[xd:]=lig[xd-2]; lig2[:xg]=lig[xg+2]
            z=slice(xG,xD+1); vide_=al[y,z]<250; im[y,z][vide_]=lig2[z][vide_]; al[y,z]=np.maximum(al[y,z],255)
        base=im[...,:3]*al[...,None]/255; oa=r[...,3:]/255; pm=r[...,:3]+base*(1-oa); fa=oa[...,0]+al/255*(1-oa[...,0]); out=np.dstack([pm/np.maximum(fa,1e-3)[...,None],fa*255]); Image.fromarray(out.clip(0,255).round().astype('uint8'),'RGBA').save(f'kalala_{k}_v.png')
    json.dump(T,open('poses.json','w')); pass
