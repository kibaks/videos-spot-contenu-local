import json, subprocess, numpy as np, soundfile as sf, os
SR=48000; fr=json.load(open('i18n/fr.json',encoding='utf8'))
os.makedirs('../livrables/videos_musique_rythmee',exist_ok=True)
for cut in ['main90','tv30','caps15']:
    dur=fr['durs'][cut]; sc=fr['scenetimes'][cut]; logo=sc[-1]+fr['sceneextra'][cut]['logoAt']+0.4
    subprocess.run(['python3','music_rumba.py',str(dur),json.dumps(sc[1:]),str(round(logo,2)),f'tts/rumba_{cut}.wav'],check=True)
    m,_=sf.read(f'tts/rumba_{cut}.wav',dtype='float32'); v,_=sf.read(f'tts/voix_{cut}.wav',dtype='float32')
    n=min(len(m),len(v)); m=m[:n]; v=v[:n]
    act=np.zeros(n,np.float32)
    for a,b in fr['subtimes'][cut]: act[int(max(0,a-0.25)*SR):int(min(n/SR,b+0.1)*SR)]=1
    k=int(0.35*SR); act=np.convolve(act,np.ones(k)/k,'same'); g=1-act*(1-10**(-11/20))
    sf.write(f'tts/mixr_{cut}.wav', m*g[:,None]*0.8+v[:,None], SR)
    out=f'../livrables/audio/mix_voix_chaleureuse_musique_rythmee_{cut}.wav'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'tts/mixr_{cut}.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',out],check=True)
    subprocess.run(['cp',f'tts/rumba_{cut}.wav',f'../livrables/audio/musique_rythmee_seule_{cut}.wav'])
    for fmt in ['16x9','9x16','1x1']:
        src=f'../livrables/videos_voix_chaleureuse/ARMP_ContenuLocal_{cut}_{fmt}_voix_chaleureuse.mp4'
        dst=f'../livrables/videos_musique_rythmee/ARMP_ContenuLocal_{cut}_{fmt}_rythme.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',src,'-i',out,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',dst],check=True)
    print(cut,'ok, logo à',round(logo,2),'s')
