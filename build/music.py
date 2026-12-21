import numpy as np, sys, json, wave
from numpy.fft import rfft, irfft
SR=44100
def synth(dur, cuts, logo_t, out, seed=1):
    rng=np.random.default_rng(seed)
    N=int(dur*SR); L=np.zeros(N); R=np.zeros(N)
    bpm=96; beat=60/bpm; bar=beat*4
    # D A Bm G  (midi)
    prog=[(50,[62,66,69]),(45,[61,64,69]),(47,[62,66,71]),(43,[62,67,71])]
    mf=lambda m:440*2**((m-69)/12)
    t_all=np.arange(N)/SR
    def add(sig,start,gain=1.0,pan=0.0):
        i=int(start*SR); 
        if i>=N: return
        s=sig[:N-i]*gain
        L[i:i+len(s)]+=s*(1-pan)/1.0 if pan>0 else s
        R[i:i+len(s)]+=s*(1+pan) if pan<0 else s
    nb=int(np.ceil(dur/bar))+1
    end_hit=logo_t
    for b in range(nb):
        t0=b*bar
        if t0>=dur: break
        root,ch=prog[b%4]
        # intensity curve
        inten=min(1,0.45+0.55*t0/max(dur*0.35,1))
        # PAD
        ln=bar+0.6; tt=np.arange(int(ln*SR))/SR
        env=np.minimum(1,tt/0.5)*np.minimum(1,(ln-tt)/0.6)
        pad=np.zeros_like(tt)
        for m in ch+[root+12]:
            for det in (-0.08,0.0,0.08):
                f=mf(m)*2**(det/12)
                for h in range(1,7):
                    pad+=np.sin(2*np.pi*f*h*tt+rng.random()*6)/(h**1.6)
        pad*=env/40
        add(pad,t0,0.55*inten)
        # BASS
        if t0>=bar*1:
            for k in (0,2.5):
                bt=np.arange(int(beat*2*SR))/SR
                f=mf(root-12)
                bs=(np.sin(2*np.pi*f*bt)+0.3*np.sin(4*np.pi*f*bt))*np.exp(-bt*2.2)*np.minimum(1,bt/0.01)
                add(bs,t0+k*beat,0.32*inten)
        # PLUCK arpeggio (8ths)
        arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12,ch[0]+24,ch[2]+12,ch[1]+12,ch[2]+12]
        for k,m in enumerate(arp):
            st=t0+k*beat/2
            pt=np.arange(int(0.9*SR))/SR; f=mf(m)
            pl=(np.sin(2*np.pi*f*pt)+0.35*np.sin(4*np.pi*f*pt)+0.12*np.sin(6*np.pi*f*pt))*np.exp(-pt*5)*np.minimum(1,pt/0.004)
            add(pl,st,0.11*(0.8+0.2*(k%2==0)),pan=0.3 if k%2 else -0.3)
        # DRUMS after intro
        if t0>=bar*2 and t0<end_hit-0.1:
            for k in range(4):
                st=t0+k*beat
                if k in (0,2):
                    kt=np.arange(int(0.35*SR))/SR
                    f=45+80*np.exp(-kt*30)
                    kk=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-kt*9)
                    add(kk,st,0.55*inten)
                if k in (1,3):
                    ct=np.arange(int(0.25*SR))/SR
                    cn=rng.standard_normal(len(ct)); cn=np.diff(cn,prepend=0)
                    add(cn*np.exp(-ct*18)*0.12,st,0.5*inten)
                ht=np.arange(int(0.08*SR))/SR
                hn=np.diff(rng.standard_normal(len(ht)),prepend=0)
                add(hn*np.exp(-ht*60)*0.05,st+beat/2,inten)
    # whooshes before cuts
    for c in cuts:
        if c<0.5: continue
        wl=0.7; wt=np.arange(int(wl*SR))/SR
        n=rng.standard_normal(len(wt))
        # moving bandpass via FFT chunks approx: simple lowpass sweep using cumulative smoothing
        a=np.exp(-2*np.pi*(300+3000*np.sin(np.pi*wt/wl))/SR)
        y=np.zeros_like(n); acc=0
        for i in range(len(n)): acc=a[i]*acc+(1-a[i])*n[i]; y[i]=acc
        env=np.sin(np.pi*wt/wl)**2
        add(y*env*0.9,c-wl*0.55,0.6)
    # logo impact
    it=np.arange(int(3.5*SR))/SR
    boom=np.sin(2*np.pi*(40+60*np.exp(-it*8))*it)*np.exp(-it*1.6)
    add(boom,end_hit,0.7)
    # final sustained chord after logo
    ct=np.arange(int((dur-end_hit+0.5)*SR))/SR
    ln=ct[-1]
    env=np.minimum(1,ct/0.05)*np.exp(-ct*0.35)*np.minimum(1,(ln-ct)/1.0)
    ch=np.zeros_like(ct)
    for m in (50,57,62,66,69,74):
        for h in range(1,6): ch+=np.sin(2*np.pi*mf(m)*h*ct)/(h**1.8)
    add(ch*env/8,end_hit,0.6)
    # stop music bed at end hit (fade pad/drums) -> apply ducking before hit
    # reverb
    irl=int(1.8*SR); ir_t=np.arange(irl)/SR
    def rev(x,s):
        ir=np.random.default_rng(s).standard_normal(irl)*np.exp(-ir_t*3.2); ir[0]=0
        n=1<<int(np.ceil(np.log2(len(x)+irl)))
        return irfft(rfft(x,n)*rfft(ir,n),n)[:len(x)]
    L2=L+0.06*rev(L,3); R2=R+0.06*rev(R,4)
    # fades
    fo=np.minimum(1,(dur-t_all)/1.2); fi=np.minimum(1,t_all/0.3)
    L2*=fo*fi; R2*=fo*fi
    m=max(np.abs(L2).max(),np.abs(R2).max()); L2/=m*1.12; R2/=m*1.12
    d=(np.stack([L2,R2],1)*32767).astype('<i2')
    with wave.open(out,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
if __name__=='__main__':
    dur=float(sys.argv[1]); cuts=json.loads(sys.argv[2]); logo=float(sys.argv[3]); synth(dur,cuts,logo,sys.argv[4])
