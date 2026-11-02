# mapa retificado do teto: projeta a foto num plano horizontal z=Z (u,v)
import sys,json,math,numpy as np,cv2
O,e,Z,u0,u1,v0,v1,pxm,sai=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),*map(float,sys.argv[4:8]),int(sys.argv[8]),sys.argv[9]
A=json.load(open('data/rogacionista/ajuste_patio.json'));su,sv,sh=A['esferas'][str(e)]
k=json.load(open(f'{O}/rog/ordem_folha.json'))[e];im=cv2.imread(f'{O}/rog/eqr/{k}.jpg');H,W=im.shape[:2];AX=83.1
zc=1.75 if e<43 else 4.95
U,V=np.meshgrid(u0+(np.arange(int((u1-u0)*pxm))+.5)/pxm,v0+(np.arange(int((v1-v0)*pxm))+.5)/pxm);d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;la=np.arctan2(Z-zc,np.hypot(d0,d1));x=((az+180)/360*W).astype('f4');y=((np.pi/2-la)/np.pi*H).astype('f4');o=cv2.remap(im,x,y,cv2.INTER_LINEAR)
for t in range(int(u0),int(u1)+1):
    p=int((t-u0)*pxm);cv2.line(o,(p,0),(p,12 if t%5 else 30),(0,255,255),1)
    if t%5==0:cv2.putText(o,str(t),(p+2,44),0,.5,(0,255,255),1)
for t in range(int(v0),int(v1)+1):
    p=int((t-v0)*pxm);cv2.line(o,(0,p),(12 if t%5 else 30,p),(0,255,255),1)
    if t%5==0:cv2.putText(o,str(t),(32,p+5),0,.5,(0,255,255),1)
cv2.imwrite(sai,o,[cv2.IMWRITE_JPEG_QUALITY,88])
