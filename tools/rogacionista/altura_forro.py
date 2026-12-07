# Mapa de altura do forro do corredor por estéreo: para cada janela de 0,5 m em v, a altura z em que as plantas de duas esferas coincidem (correlação do gradiente 2D, janela u entre as paredes).
# Uso: altura_forro.py O e1 e2 v0 v1 [z0 z1]
import sys,json,numpy as np,cv2
O,e1,e2=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);v0,v1=float(sys.argv[4]),float(sys.argv[5]);z0,z1=(float(x) for x in sys.argv[6:8]) if len(sys.argv)>7 else (2.6,3.7);S=60;u0,u1=-18.9,-15.1;JW=.6
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (e1,e2)}
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S)
def pl(e,z):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=IM[e];H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);g=cv2.GaussianBlur(g,(0,0),1.);return g-cv2.GaussianBlur(g,(0,0),6)
zs=np.arange(z0,z1+1e-6,.025);A={z:pl(e1,float(z)) for z in zs};B={z:pl(e2,float(z)) for z in zs};n=int(JW*S)
for y in range(0,Ny-n+1,n//2):
    r=[(float(np.corrcoef(A[z][y:y+n].ravel(),B[z][y:y+n].ravel())[0,1]),z) for z in zs];c,z=max(r);srt=sorted(x[0] for x in r)
    print(f'v {v0+(y+n/2)/S:6.2f}  z {z:4.2f}  corr {c:.2f}  2º {srt[-2]:.2f}'+('  *' if c>.35 else ''))
