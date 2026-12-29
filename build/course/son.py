# python3 son.py <musique.wav> <voix.wav> <sortie.wav> : musique, foulées calées sur l'image (2,7 par seconde), foule qui grossit, acclamation, voix
import sys,numpy as np,soundfile as sf
SR=48000; D=31; N=D*SR; g=np.random.default_rng(4); t=np.arange(N)/SR
def lire(f):
    x,r=sf.read(f,dtype='float32'); x=x if x.ndim==1 else x.mean(1); return np.interp(np.arange(0,len(x),r/SR),np.arange(len(x)),x).astype('float32')
def bande(x,a,b):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4); return np.fft.irfft(X,len(x)).astype('float32')
m=lire(sys.argv[1]); m=np.pad(m,(0,max(0,N-len(m))))[:N]; m*=.1/np.sqrt((m**2).mean()); v=lire(sys.argv[2]); a=np.abs(v)>.02; v*=.13/np.sqrt((v[a]**2).mean())
pas=np.zeros(N,'float32'); L=int(.16*SR); e=np.exp(-np.arange(L)/SR*34)
def frappe(f): return (np.sin(2*np.pi*f*np.arange(L)/SR)*e+bande(g.standard_normal(L).astype('float32'),200,2600)*e*.6)
for i in range(int(22*2.7)):
    s=i/2.7; masse=np.interp(s,[0,4,15,20,22],[1,3,34,40,6]); vol=np.interp(s,[0,15.6,20.5,22],[.5,.5,.28,0])
    for q in range(int(masse)):
        k=int((s+(0 if q==0 else g.normal(0,.045)))*SR)
        if 0<=k<N-L: pas[k:k+L]+=frappe(g.uniform(55,95))*vol*(1 if q==0 else .3)
foule=bande(g.standard_normal(N).astype('float32'),350,1900); foule/=np.abs(foule).max(); foule*=(1+.35*np.sin(2*np.pi*.9*t)*np.sin(2*np.pi*2.3*t))*np.interp(t,[0,5,15,22.5,23.6,25.6,27,31],[0,.03,.13,.1,.42,.36,.08,.0])
duck=np.ones(N); k0=int(26.05*SR); duck[k0-6000:k0+len(v)]=.38; duck=np.convolve(duck,np.ones(4800)/4800,'same'); y=m*duck+pas*.33+foule*duck*.8; y[k0:k0+len(v)]+=v[:N-k0]
y*=np.interp(t,[0,.4,30.2,31],[0,1,1,0]); y=np.tanh(y*1.15)*.9; sf.write(sys.argv[3],y.astype('float32'),SR); print('son',round(float(np.abs(y).max()),2))
