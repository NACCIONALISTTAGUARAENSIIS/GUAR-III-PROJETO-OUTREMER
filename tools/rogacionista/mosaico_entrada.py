# Planta única do piso da entrada, em (u,v) absolutos: cada ponto vem da foto mais próxima. Se as poses estiverem certas, rejuntes e faixa tátil continuam de uma foto para outra.
import sys,json,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,u0,u1,v0,v1,S,sai=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]),sys.argv[7];RMAX=float(sys.argv[8]) if len(sys.argv)>8 else 6.
K=json.load(open(f'{O}/rog/ordem_folha.json'));PO=json.load(open('data/rogacionista/poses_entrada.json'));AX=geo.AX
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);o=np.zeros((Ny,Nx,3),'u1');best=np.full((Ny,Nx),1e9)
for k,(su,sv,h,H0) in PO.items():
    if H0>4:continue  # andar superior
    e=int(k);a,b=geo.inclinacao(k);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');HH,W=im.shape[:2];d0=U-su;d1=V-sv;D=np.hypot(d0,d1);az=(np.degrees(np.arctan2(d1,d0))+AX-h+180)%360-180;el=-np.degrees(np.arctan2(H0,D));az2,el2=geo.nivel_para_foto(az,el,a,b);m=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*HH).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);up=(D<best)&(D<RMAX);o[up]=m[up];best[up]=D[up]
for t in range(int(u0),int(u1)+1):
    p=int((t-u0)*S);cv2.line(o,(p,0),(p,Ny),(0,255,255) if t%5==0 else (0,150,150),1);cv2.putText(o,str(t),(p+2,12),0,.42,(0,255,255),1)
for t in range(int(v0),int(v1)+1):
    p=int((t-v0)*S);cv2.line(o,(0,p),(Nx,p),(255,255,0) if t%5==0 else (150,150,0),1);cv2.putText(o,str(t),(2,p-2),0,.42,(255,255,0),1)
for k,(su,sv,h,H0) in PO.items():
    c=(int((su-u0)*S),int((sv-v0)*S));cv2.circle(o,c,5,(0,0,255),2);cv2.putText(o,k,(c[0]+6,c[1]-4),0,.5,(0,0,255),1)
cv2.imwrite(sai,o,[cv2.IMWRITE_JPEG_QUALITY,88]);print(o.shape)
