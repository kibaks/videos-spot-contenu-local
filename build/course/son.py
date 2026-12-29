# python3 son.py <musique.wav> <voix.wav> <sortie.wav> : musique, foulées calées sur l'image (2,7 par seconde), foule qui grossit, acclamation, voix
import sys,numpy as np,soundfile as sf
CIN=len(sys.argv)>4   # 4e argument « cinema » : minutage du montage en plans
SR=48000; D=28 if CIN else 31; N=D*SR; g=np.random.default_rng(4); t=np.arange(N)/SR
def lire(f):
    x,r=sf.read(f,dtype='float32'); x=x if x.ndim==1 else x.mean(1); return np.interp(np.arange(0,len(x),r/SR),np.arange(len(x)),x).astype('float32')
def bande(x,a,b):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4); return np.fft.irfft(X,len(x)).astype('float32')
m=lire(sys.argv[1]); m=np.pad(m,(0,max(0,N-len(m))))[:N]; m*=.1/np.sqrt((m**2).mean()); v=lire(sys.argv[2]); a=np.abs(v)>.02; v*=.13/np.sqrt((v[a]**2).mean())
pas=np.zeros(N,'float32'); L=int(.16*SR); e=np.exp(-np.arange(L)/SR*34)
def frappe(f): return (np.sin(2*np.pi*f*np.arange(L)/SR)*e+bande(g.standard_normal(L).astype('float32'),200,2600)*e*.6)
if CIN:
    for h in (.42,1.18):   # pas au ras du sol
        L2=int(.5*SR); e2=np.exp(-np.arange(L2)/SR*11); k=int(h*SR); pas[k:k+L2]+=(np.sin(2*np.pi*(38+50*np.exp(-np.arange(L2)/SR*20))*np.arange(L2)/SR)*1.7+bande(g.standard_normal(L2).astype('float32'),300,5000)*.8)*e2
    for i in range(int(1.92*2.75)+1,int(19*2.75)):
        s=i/2.75; masse=np.interp(s,[1.9,5.4,9.6,12.6,17,19],[1,1,9,36,40,4]); vol=np.interp(s,[1.9,12.6,17,19],[.75,.55,.25,0])
        for q in range(int(masse)):
            k=int((s+(0 if q==0 else g.normal(0,.045)))*SR)
            if 0<=k<N-L: pas[k:k+L]+=frappe(g.uniform(55,95))*vol*(1 if q==0 else .3)
    foule=bande(g.standard_normal(N).astype('float32'),350,1900); foule/=np.abs(foule).max(); foule*=(1+.35*np.sin(2*np.pi*.9*t)*np.sin(2*np.pi*2.3*t))*np.interp(t,[0,5.4,9.5,9.8,12.4,13.2,19.3,20.6,22.6,24,28],[0,.02,.08,.26,.32,.1,.1,.42,.36,.08,0])
    souf=bande(g.standard_normal(N).astype('float32'),180,1400); souf/=np.abs(souf).max(); clo=sum(np.exp(-((t-c)/w)**2)*a for c,w,a in ((1.9,.16,.5),(3.0,.12,.3),(3.75,.12,.3),(5.4,.16,.45),(9.6,.18,.5),(12.5,.34,1.),(22.8,.3,.5))); clap=souf*(.05*np.interp(t,[1.9,2.2,9.4,9.8],[0,1,1,0])*(1+np.sin(2*np.pi*3.5*t)))   # passages et drapeau dans le vent
    boum=np.zeros(N,'float32')
    for h,a in ((9.6,.5),(12.62,.9),(19.65,.8),(24.75,.7)): L3=int(1.6*SR); k=int(h*SR); z=np.arange(min(L3,N-k))/SR; boum[k:k+len(z)]+=np.sin(2*np.pi*(34*z+3.2*(1-np.exp(-z*14))))*np.exp(-z*2.9)*a
    k0=int(22.95*SR); duck=np.ones(N); duck[k0-6000:k0+len(v)]=.38; duck=np.convolve(duck,np.ones(4800)/4800,'same'); y=m*duck+pas*.33+foule*duck*.8+souf*clo*.5+clap+boum*.38*duck; y[k0:k0+len(v)]+=v[:N-k0]*1.15
else:
    for i in range(int(22*2.7)):
        s=i/2.7; masse=np.interp(s,[0,4,15,20,22],[1,3,34,40,6]); vol=np.interp(s,[0,15.6,20.5,22],[.5,.5,.28,0])
        for q in range(int(masse)):
            k=int((s+(0 if q==0 else g.normal(0,.045)))*SR)
            if 0<=k<N-L: pas[k:k+L]+=frappe(g.uniform(55,95))*vol*(1 if q==0 else .3)
    foule=bande(g.standard_normal(N).astype('float32'),350,1900); foule/=np.abs(foule).max(); foule*=(1+.35*np.sin(2*np.pi*.9*t)*np.sin(2*np.pi*2.3*t))*np.interp(t,[0,5,15,22.5,23.6,25.6,27,31],[0,.03,.13,.1,.42,.36,.08,.0])
    duck=np.ones(N); k0=int(26.05*SR); duck[k0-6000:k0+len(v)]=.38; duck=np.convolve(duck,np.ones(4800)/4800,'same'); y=m*duck+pas*.33+foule*duck*.8; y[k0:k0+len(v)]+=v[:N-k0]
y*=np.interp(t,[0,.4,D-.8,D],[0,1,1,0]); y=np.tanh(y*1.15)*.9; sf.write(sys.argv[3],y.astype('float32'),SR); print('son',round(float(np.abs(y).max()),2))
