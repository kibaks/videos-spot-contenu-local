# python3 build/course/scenes_photo.py <birefnet.onnx> <dossier> : anime les photos (assets/course/scenes) : profondeur entre sujet et fond, poussière, brume et lumière qui bougent
import sys,os,subprocess,math,numpy as np
from PIL import Image,ImageFilter
W,H,FPS=1920,1080,24; M,O=sys.argv[1:3]; SRC='assets/course/scenes/'
#      durée, centre du mouvement, zoom fond, zoom sujet, glissement x, pas (px), poussière (couleur, force), brume
C={'mine':(2.7,(.66,.70),(1.02,1.05),(1.02,1.13),-14,3.2,(255,190,130),.30,.10),'okapi':(2.7,(.6,.35),(1.03,1.09),(1.03,1.12),26,0,(255,236,170),.34,.12),'parc':(3.0,(.62,.3),(1.13,1.02),None,-34,0,(255,225,180),.12,.16),'plante':(2.9,(.50,.42),(1.02,1.06),(1.02,1.10),-22,0,(255,205,150),.26,.10)}
def masque(n):
    p=f'{O}/{n}_m.png'
    if not os.path.exists(p):
        import onnxruntime as ort; s=ort.InferenceSession(M); I=Image.open(SRC+n+'.jpg').convert('RGB'); x=(np.asarray(I.resize((1024,1024)),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]; y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[-1][0,0]
        y=1/(1+np.exp(-y)) if y.min()<0 or y.max()>1 else y; Image.fromarray((y*255).astype('uint8')).resize(I.size,3).save(p)
    return Image.open(p)
def prep(n):
    I=Image.open(SRC+n+'.jpg').convert('RGB'); r=max(W/I.width,H/I.height); q=(round(I.width*r)+2,round(I.height*r)+2); m=masque(n).resize(q,3).filter(ImageFilter.GaussianBlur(1.2)) if C[n][3] else None
    return I.resize(q,Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,55,2)),m
g=np.random.default_rng(5); BR=Image.fromarray((g.random((9,20))*255).astype('uint8')).resize((3400,1080),3).filter(ImageFilter.GaussianBlur(30)); PT=[(g.uniform(0,W),g.uniform(0,H),g.uniform(1.2,4.6),g.uniform(-40,60),g.uniform(-46,-6),g.uniform(.25,1),g.uniform(0,6.3)) for _ in range(150)]
def fond(I,m):   # le fond sans le sujet, pour ne pas voir de double quand le sujet avance
    import cv2; k=4; q=(I.width//k,I.height//k); K=cv2.dilate((np.asarray(m.resize(q))>20).astype('uint8')*255,np.ones((9,9),np.uint8)); x=cv2.inpaint(np.asarray(I.resize(q)),K,7,cv2.INPAINT_TELEA); R=I.copy(); R.paste(Image.fromarray(x).resize(I.size,3).filter(ImageFilter.GaussianBlur(3)),(0,0),Image.fromarray(K).resize(I.size,3).filter(ImageFilter.GaussianBlur(5))); return R
def aff(I,z,c,dx,dy): ox,oy=c[0]*W,c[1]*H; return I.transform((W,H),Image.AFFINE,(1/z,0,ox-(ox+dx)/z,0,1/z,oy-(oy+dy)/z),Image.BICUBIC)
def rendre(n):
    d,c,z1,z2,gl,pas,co,fo,br=C[n]; I,m=prep(n); FO=fond(I,m) if m else I; N=int(d*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',f'{O}/s_{n}.mp4'],stdin=subprocess.PIPE)
    from PIL import ImageDraw
    for i in range(N):
        u=i/(N-1); t=i/FPS; e=u; a=aff(FO,z1[0]+(z1[1]-z1[0])*e,c,gl*(e-.5),0)
        if m: z=z2[0]+(z2[1]-z2[0])*e; by=-abs(math.sin(t*math.pi*2.0))*pas; bx=gl*(e-.5)*1.7; a.paste(aff(I,z,c,bx,by),(0,0),aff(m,z,c,bx,by))
        F=np.asarray(a,np.float32); x=int(40+t*70); B=np.asarray(BR.crop((x,0,x+W,H)),np.float32)[...,None]/255; F=F+(255-F)*np.clip(B-.42,0,1)*br*2*np.array(co)/255
        L=Image.new('L',(W,H)); dr=ImageDraw.Draw(L)
        for (px,py,r,vx,vy,al,f) in PT: X=(px+vx*t)%W; Y=(py+vy*t+6*math.sin(t*1.7+f))%H; dr.ellipse((X-r,Y-r,X+r,Y+r),fill=int(255*al*fo*(.65+.35*math.sin(t*3+f))))
        P=np.asarray(L.filter(ImageFilter.GaussianBlur(1.6)),np.float32)[...,None]/255; F=F+(np.array(co,np.float32)-F*.3)*P; F*=1+.035*math.sin(t*1.9+1); p.stdin.write(np.clip(F,0,255).astype('uint8').tobytes())
    p.stdin.close(); p.wait(); print(n,N,flush=True)
if __name__=='__main__':
    from multiprocessing import Pool
    [masque(n) for n in C if C[n][3]]
    with Pool(4) as p: p.map(rendre,sys.argv[3:] or list(C))
