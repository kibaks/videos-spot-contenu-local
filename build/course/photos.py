# Hugging Face Jobs : transforme les images de composition en photographies réalistes (Qwen-Image-Edit), sans changer le cadrage ni le drapeau
import os, time, torch, io, urllib.request
from PIL import Image
from diffusers import QwenImageEditPlusPipeline
B = 'https://raw.githubusercontent.com/kibaks/videos-spot-contenu-local/main/assets/course/'
lire = lambda n: Image.open(io.BytesIO(urllib.request.urlopen(B + n).read())).convert('RGB')
O = '/out/course_paki/photos'; os.makedirs(O, exist_ok=True)
mid = os.environ.get('MODELE', 'Qwen/Qwen-Image-Edit-2511')
pipe = QwenImageEditPlusPipeline.from_pretrained(mid, torch_dtype=torch.bfloat16).to('cuda')
BASE = ('Convert this illustration into a real photograph of real human beings, shot on a full-frame DSLR by a news photographer: true human skin with pores, '
        'light sweat and natural imperfections, real hair, real woven fabric with creases, real asphalt, natural sunrise light, realistic contrast, subtle film grain. '
        'No drawing, no outlines, no cartoon, no 3D render. Keep exactly the same framing, poses, clothes and positions. ')
DRAP = ('Keep the national flag exactly as it is: sky blue cloth, one single yellow five-pointed star near the top next to the pole, one diagonal red band edged with yellow, real fabric folds. '
        'His hand is tightly closed around the wooden flagpole with all fingers wrapped around it. ')
T = {'profil': BASE + DRAP + 'The background is a real Kinshasa street blurred by the panning camera, with plain walls.',
     'groupe': BASE + DRAP + 'Each person has a different, ordinary, real Congolese face. Remove all writing, slogans and painted murals from the buildings: plain concrete facades.',
     'foule': BASE + DRAP + 'Every person in the crowd is a different, ordinary, real Congolese person. Remove all writing, banners and slogans: plain concrete facades and no street banners.',
     'sol': BASE + 'Real scuffed brown leather shoes and real navy wool trousers. Remove the painted flag from the building: plain concrete facade.'}
for n, p in T.items():
    im = lire(f'reel/src_{n}.jpg')
    for g in (11, 42):
        t0 = time.time(); r = pipe(image=[im], prompt=p, negative_prompt='illustration, drawing, cartoon, anime, painting, 3d render, cgi, outlines, plastic skin, text, letters, logo, deformed hands, extra fingers',
                                   true_cfg_scale=4.0, guidance_scale=1.0, num_inference_steps=40, height=928, width=1664, generator=torch.Generator('cpu').manual_seed(g)).images[0]
        r.save(f'{O}/{n}_{g}.png'); print('photo', n, g, round(time.time() - t0), 's', flush=True)
print('PHOTOS FINIES', flush=True)
