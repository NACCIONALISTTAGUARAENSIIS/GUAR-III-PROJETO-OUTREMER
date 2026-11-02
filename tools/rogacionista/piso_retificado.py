# Mapa do chão em metros, a partir das fotos, com grade em (u,v); serve para ler juntas e faixa tátil.
import json,math,sys,numpy as np,cv2
sys.path.insert(0,sys.argv[1]+'/an');from comum import *
O,Z,ESF,SAI=sys.argv[1],float(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')],sys.argv[4];B=Base(O);A=json.load(open('data/rogacionista/ajuste_patio.json'));S=36;u0,u1,v0,v1=-8,17,-32,2;W,H=int((u1-u0)*S),int((v1-v0)*S);I,J=np.meshgrid(u0+(np.arange(W)+.5)/S,v0+(np.arange(H)+.5)/S);best=np.full((H,W),1e9);out=np.zeros((H,W,3),'u1')
for e in ESF:
    k=B.o[e];im=cv2.imread(f'{B.R}/eqr/{k}.jpg');lum=im.mean(2);g=im[lum>np.percentile(lum,90)].mean(0);im=np.clip(im*(1+.75*(g.mean()/g-1)),0,255).astype('u1');su,sv,sh=A['esferas'][str(e)];zc=B.zcam(k);du,dv=I-su,J-sv;hz=np.hypot(du,dv);az=(np.degrees(np.arctan2(dv,du))+AX-sh+180)%360-180;la=np.arctan2(Z-zc,hz);Hh,Ww=im.shape[:2];x=((np.radians(az)+np.pi)/(2*np.pi)*Ww).astype(int)%Ww;y=np.clip(((np.pi/2-la)/np.pi*Hh).astype(int),0,Hh-1);m=hz<best;best[m]=hz[m];out[m]=im[y[m],x[m]]
for u in range(-5,16,5):
    x=int((u-u0)*S);cv2.line(out,(x,0),(x,H),(0,255,255),1);cv2.putText(out,str(u),(x+2,12),0,.4,(0,255,255),1)
for v in range(-30,1,5):
    y=int((v-v0)*S);cv2.line(out,(0,y),(W,y),(255,255,0),1);cv2.putText(out,str(v),(2,y-2),0,.4,(255,255,0),1)
for e in ESF:
    su,sv,_=A['esferas'][str(e)];c=(int((su-u0)*S),int((sv-v0)*S));cv2.circle(out,c,5,(0,0,255),2);cv2.putText(out,str(e),(c[0]+6,c[1]),0,.4,(0,0,255),1)
cv2.imwrite(SAI,out,[cv2.IMWRITE_JPEG_QUALITY,88]);print(out.shape)
