# python3 champions_vif.py <entrée.jpg> <sortie.jpg> : bleu du décor plus vif et lumineux ; or et drapeau inchangés
import sys,cv2,numpy as np
I=cv2.imread(sys.argv[1]); out=np.empty_like(I)
for y in range(0,I.shape[0],512):
    h,s,v=np.moveaxis(cv2.cvtColor(I[y:y+512].astype(np.float32)/255,cv2.COLOR_BGR2HSV),2,0)
    sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    w=sm(h,210,217)*(1-sm(h,240,255))*sm(s,.45,.75); n=np.dstack([h*0+219,np.clip(s*1.02,0,.97),1-(1-v)**2.7]).astype(np.float32); n[...,0]=h+(219-h)*.8
    a=I[y:y+512].astype(np.float32)/255; b=cv2.cvtColor(n,cv2.COLOR_HSV2BGR); out[y:y+512]=np.clip((a+(b-a)*w[...,None])*255,0,255)
cv2.imwrite(sys.argv[2],out,[cv2.IMWRITE_JPEG_QUALITY,92])
