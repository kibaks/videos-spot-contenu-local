# python3 build/course/montage_v3.py <dossier : hd, suite, carte, scènes .mp4, m_*.mov, loi.wav> <sortie.mp4> : film complet (montage.json), motion design, voix, musique et effets
import sys,json,subprocess,glob,numpy as np
D,O=sys.argv[1:3]; J=json.load(open('build/course/montage.json')); V='build/tts/voix_clone_inst/'; DUR=J['dur']; SR=48000; n=int(DUR*SR); g=np.random.default_rng(2)
def lire(f,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
M=np.zeros((n,2),np.float32); FX=np.zeros(n,np.float32); VO=np.zeros(n,np.float32)
def pose(x,t,fi=.9,fo=.9):
    k=int(t*SR); x=x[:n-k]; e=np.ones(len(x)); a,b=int(fi*SR),int(fo*SR)
    if a: e[:a]=np.sin(np.linspace(0,1,a)*np.pi/2)
    if b: e[-b:]*=np.cos(np.linspace(0,1,b)*np.pi/2)
    M[k:k+len(x)]+=x*e[:,None]
H,S=D+'/hd.mp4',D+'/suite.mp4'; pose(lire(H,0,14.6),0,0,.7); pose(lire(S,0,10.1),13.9,.7,1); pose(lire(H,5,9.5),23.2); pose(lire(S,0,10.1),31.9); pose(lire(H,5,9.4),41.2); pose(lire(S,5.0,5.1),49.9,.8,.3)
def bande(x,a,b): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4),len(x))
def fx(x,t): k=int(t*SR); x=x[:n-k]; FX[k:k+len(x)]+=x
L=int(.62*SR); u=np.arange(L)/L
for c in J['coupes']: w=bande(g.standard_normal(L),500,5200); fx(w/np.abs(w).max()*np.sin(np.pi*u)**2.2*.17,c-.31)      # souffle du passage
def boum(t,a): z=np.arange(int(1.5*SR))/SR; fx(np.sin(2*np.pi*(38*z+3*(1-np.exp(-z*15))))*np.exp(-z*3)*a,t)
boum(J['impact'],.42); boum(J['carte']+6.3,.5); boum(J['fin']+1.5,.38)
for f,t in ((V+'caps15_00.wav',1.98),(V+'main90_11.wav',J['slogan']-.85),(D+'/loi.wav',J['loi']+.02),(V+'main90_12.wav',J['fin']+2.6)):
    v=lire(f).mean(1); v*=.155/np.sqrt((v[np.abs(v)>.02]**2).mean()); k=int(t*SR); VO[k:k+len(v)]+=v[:n-k]
a=np.convolve((np.abs(VO)>.01).astype(np.float32),np.ones(int(.35*SR),np.float32)/int(.35*SR),'same').clip(0,1); M*=.95*(1-.68*np.minimum(1,a*1.6))[:,None]; Y=np.tanh((M+FX[:,None]+VO[:,None])*1.1)*.92; k=int(.9*SR); Y[-k:]*=np.linspace(1,0,k)[:,None]; Y.astype(np.float32).tofile(D+'/son.f32')
N='fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,settb=AVTB'; I=[]; G=''
for i,(p,a,d) in enumerate(J['plans']):
    I+=['-i',f'{D}/{p}.mp4']; cr='crop=1236:696:108:0,' if p=='hd' else ''; G+=f"[{i}:v]trim={a}:{a+d},setpts=PTS-STARTPTS,{cr}unsharp=5:5:0.5:5:5:0,{N},tpad=stop_mode=clone:stop_duration=1,trim=0:{d},setpts=PTS-STARTPTS[c{i}];"
q=len(J['plans']); I+=['-i',D+'/carte.mp4']; G+=''.join(f'[c{i}]' for i in range(q))+f"concat=n={q}:v=1:a=0,{N}[f];[{q}:v]trim={J['carte_debut']},setpts=PTS-STARTPTS,eq=saturation=0.85:contrast=1.07:brightness=-0.01,colorbalance=rm=-0.03:bm=0.03,{N},tpad=stop_mode=clone:stop_duration=7[e];[f][e]xfade=transition=fade:duration={J['fondu']}:offset={J['carte']+J['carte_debut']},trim=0:{DUR}[v];"
T=[0,13,26,39]
for i,t in enumerate(T): I+=['-i',f'{D}/m_{t}.mov']; G+=f'[{q+1+i}:v]settb=AVTB,setpts=PTS-STARTPTS[o{i}];'
G+=''.join(f'[o{i}]' for i in range(4))+'concat=n=4:v=1:a=0,format=argb[o];[v][o]overlay=eof_action=pass:format=auto,format=yuv420p[z]'
I+=['-f','f32le','-ar','48000','-ac','2','-i',D+'/son.f32']; subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error',*I,'-filter_complex',G,'-map','[z]','-map',f'{q+5}:a','-t',str(DUR),'-c:v','libx264','-preset','fast','-crf','19','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',O],check=True); print('ok')
