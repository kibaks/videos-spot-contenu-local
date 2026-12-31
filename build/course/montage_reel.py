# python3 build/course/montage_reel.py <dossier de travail : hd.mp4 suite.mp4 carte.mp4 fin.jpg loi.wav> <sortie.mp4> : montage du film réaliste, voix, sous-titres, écran de fin
import sys,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
D,O=sys.argv[1:3]; V='build/tts/voix_clone_inst/'; f=TTFont('build/node_modules/@fontsource/poppins/files/poppins-latin-600-normal.woff2'); f.flavor=None; f.save(D+'/m/p.ttf'); F=ImageFont.truetype(D+'/m/p.ttf',44)
S=[(2.4,6.3,'Entrepreneurs congolais,|de nouvelles opportunités s’offrent à vous.'),(12.5,16.9,'Le Contenu local : pour l’émergence de la classe moyenne,|créons des champions nationaux.'),(21.6,23.7,'La loi est déjà entrée en vigueur.'),(23.7,25.2,'Appliquons-la maintenant !')]
for i,(a,b,t) in enumerate(S):
    I=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(I); L=t.split('|'); y=1010-66*len(L); X=430 if a>20 else 960
    for l in L: w=d.textlength(l,font=F); d.rounded_rectangle((X-w/2-24,y,X+w/2+24,y+65),10,fill=(10,31,67,225)); d.text((X,y+31),l,font=F,fill='white',anchor='mm'); y+=66
    I.save(f'{D}/m/s{i}.png')
N='fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,settb=AVTB'; U='unsharp=5:5:0.45:5:5:0'
G=f"""[0:v]split=3[x1][x2][x3];[x1]trim=0:9.0417,setpts=PTS-STARTPTS,crop=1344:756,{U},{N}[a];
[x2]trim=9.0417:11.95,setpts=PTS-STARTPTS,crop=806:454:302:'6+t/2.9*150',{N},unsharp=7:7:0.7:5:5:0[b];
[x3]trim=12.1:15.05,setpts=PTS-STARTPTS,crop=1344:756,{U},{N}[c];[1:v]trim=0:3.5,setpts=PTS-STARTPTS,crop=1344:756,{U},{N}[d];
[a][b][c][d]concat=n=4:v=1:a=0,{N}[f];[2:v]eq=saturation=0.82:contrast=1.07:brightness=-0.015,colorbalance=rm=-0.03:bm=0.03,{N}[e];[f][e]xfade=transition=fade:duration=0.7:offset=17.7[g];[3:v]{N}[h];[g][h]xfade=transition=fade:duration=0.5:offset=25.2[v0];"""
for i,(a,b,_) in enumerate(S): G+=f"[v{i}][{4+i}:v]overlay=enable='between(t,{a},{b})'[v{i+1}];"
# son : musique de Canva prolongée jusqu'à la fin, baissée sous la voix
import numpy as np
def lire(f,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
SR=48000; n=int(29.4*SR); M=np.zeros((n,2),np.float32); VO=np.zeros(n,np.float32)
def pose(x,t,fi=0,fo=0):
    k=int(t*SR); x=x[:n-k]; e=np.ones(len(x)); a,b=int(fi*SR),int(fo*SR)
    if a: e[:a]=np.sin(np.linspace(0,1,a)*np.pi/2)
    if b: e[-b:]*=np.cos(np.linspace(0,1,b)*np.pi/2)
    M[k:k+len(x)]+=x*e[:,None]
pose(lire(D+'/hd.mp4',0,14.6),0,0,.7); pose(lire(D+'/suite.mp4',0,10.1),13.9,.7,1.2); pose(lire(D+'/hd.mp4',9.1,5.2)*.8,22.9,1.1,.4); pose(lire(D+'/hd.mp4',9.1,1.5)*0,28)
for f,t in ((V+'caps15_00.wav',2.45),(V+'main90_11.wav',12.55),(D+'/loi.wav',21.65),(V+'main90_12.wav',26.3)):
    v=lire(f).mean(1); v*=.15/np.sqrt((v[np.abs(v)>.02]**2).mean()); k=int(t*SR); VO[k:k+len(v)]+=v[:n-k]
act=np.convolve((np.abs(VO)>.01).astype(np.float32),np.ones(int(.35*SR),np.float32)/int(.35*SR),'same').clip(0,1); M*=.95*(1-.68*np.minimum(1,act*1.6))[:,None]; Y=np.tanh((M+VO[:,None])*1.1)*.92; Y[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]; Y.astype(np.float32).tofile(D+'/m/son.f32')
I=['-i',D+'/hd.mp4','-i',D+'/suite.mp4','-i',D+'/carte.mp4','-loop','1','-t','4.2','-i',D+'/fin.jpg']+sum((['-i',f'{D}/m/s{i}.png'] for i in range(4)),[])+['-f','f32le','-ar','48000','-ac','2','-i',D+'/m/son.f32']
subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error',*I,'-filter_complex',G.replace('\n','').rstrip(';'),'-map',f'[v{len(S)}]','-map','8:a','-t','29.4','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',O],check=True); print('ok')
