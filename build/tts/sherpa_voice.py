import sherpa_onnx, numpy as np, soundfile as sf, os
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voices')
DEF={
 'tom':   dict(model='vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx', tokens='vits-piper-fr_FR-tom-medium/tokens.txt', data='vits-piper-fr_FR-tom-medium/espeak-ng-data', sid=0),
 'gilles':dict(model='vits-piper-fr_FR-gilles-low/fr_FR-gilles-low.onnx', tokens='vits-piper-fr_FR-gilles-low/tokens.txt', data='vits-piper-fr_FR-gilles-low/espeak-ng-data', sid=0),
 'pierre':dict(model='vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx', tokens='vits-piper-fr_FR-upmc-medium/tokens.txt', data='vits-piper-fr_FR-upmc-medium/espeak-ng-data', sid=1),
 'css10': dict(model='vits-coqui-fr-css10/model.onnx', tokens='vits-coqui-fr-css10/tokens.txt', data='', sid=0),
}
_c={}
def engine(name):
    if name not in _c:
        d=DEF[name]
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=os.path.join(V,d['model']), tokens=os.path.join(V,d['tokens']), data_dir=os.path.join(V,d['data']) if d['data'] else '', length_scale=1.0, noise_scale=0.667, noise_scale_w=0.8)
        cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=vits, num_threads=4, provider='cpu'), max_num_sentences=1)
        _c[name]=sherpa_onnx.OfflineTts(cfg)
    return _c[name]
def say(name,text,speed=1.0):
    a=engine(name).generate(text, sid=DEF[name]['sid'], speed=speed)
    return np.array(a.samples,dtype=np.float32), a.sample_rate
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
