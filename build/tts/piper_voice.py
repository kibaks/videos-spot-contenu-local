import numpy as np, soundfile as sf, os, wave, io
from piper import PiperVoice
from piper.config import SynthesisConfig
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voices')
DEF={'tom':('vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx',None),
     'gilles':('vits-piper-fr_FR-gilles-low/fr_FR-gilles-low.onnx',None),
     'pierre':('vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx',1)}
_c={}
def say(name,text,length=1.0,noise=0.667,noisew=0.8):
    if name not in _c: _c[name]=PiperVoice.load(os.path.join(V,DEF[name][0]))
    v=_c[name]
    cfg=SynthesisConfig(speaker_id=DEF[name][1], length_scale=length, noise_scale=noise, noise_w_scale=noisew)
    chunks=list(v.synthesize(text, syn_config=cfg))
    x=np.concatenate([c.audio_float_array for c in chunks]).astype(np.float32)
    return x, chunks[0].sample_rate
def f0(x,sr):
    fr=int(0.04*sr); hop=int(0.01*sr); out=[]
    for i in range(0,len(x)-fr,hop):
        w=x[i:i+fr]
        if np.sqrt((w**2).mean())<0.02: continue
        w=w-w.mean(); ac=np.correlate(w,w,'full')[fr-1:]
        lo,hi=int(sr/300),int(sr/60); j=lo+np.argmax(ac[lo:hi])
        if ac[j]>0.3*ac[0]: out.append(sr/j)
    return np.median(out) if out else 0
if __name__=='__main__':
    T="Le Congo est riche de ses ressources, de ses talents, de ses compétences et du potentiel de ses entreprises. Ensemble, construisons une économie congolaise plus forte."
    for n in DEF:
        x,sr=say(n,T); sf.write(f'/tmp/ech_{n}.wav',x,sr)
        print(n, sr, round(len(x)/sr,2),'s', 'F0 médiane', round(f0(x,sr)),'Hz')
