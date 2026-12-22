# Planche d'ensemble des visuels et mises en situation.
from PIL import Image
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../livrables/visuels'))
rows=[['mockups/mockup_panneau_6x3.jpg','mockups/mockup_panneau_startups.jpg'],['mockups/mockup_mobilier_urbain.jpg','mockups/mockup_mobilier_urbain_startups.jpg','mockups/mockup_rollup.jpg','mockups/mockup_smartphone.jpg'],['mockups/mockup_conference.jpg','mockups/mockup_affiche_patronage.jpg','mockups/mockup_affiche_comprendre.jpg'],
 ['affiches/affiche_patronage.jpg','affiches/affiche_opportunites.jpg','affiches/affiche_startups.jpg','affiches/affiche_comprendre.jpg'],['reseaux/post_patronage_1080x1350.png','reseaux/post_opportunites_1080x1350.png','reseaux/post_startups_1080x1350.png','reseaux/story_1080x1920.png'],['grand_format/panneau_4x3.jpg','grand_format/banderole_5x1.jpg']]
W,g=3000,30; out=[]
for r in rows:
    a=[Image.open(f).convert('RGB') for f in r]; h=int((W-g*(len(a)+1))/sum(i.width/i.height for i in a)); out.append(([i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in a],h))
o=Image.new('RGB',(W,sum(h for _,h in out)+g*(len(out)+1)),'#e9edf3'); y=g
for a,h in out:
    x=g
    for i in a: o.paste(i,(x,y)); x+=i.width+g
    y+=h+g
o.save('planche_visuels.jpg',quality=90); print(o.size)
