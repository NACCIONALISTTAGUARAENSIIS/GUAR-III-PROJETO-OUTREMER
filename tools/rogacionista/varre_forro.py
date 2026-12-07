# Altura do forro por estéreo: retifica duas esferas em planos horizontais z e mede a concordância das arestas; o forro e as vigas coincidem na altura certa.
# Uso: varre_forro.py O e1 e2 u0 u1 v0 v1 z0 z1 passo
import sys,json,numpy as np,cv2
O,e1,e2=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);u0,u1,v0,v1,z0,z1,dz=map(float,sys.argv[4:11]);S=40
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (e1,e2)}
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S)
def pl(e,z):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=IM[e];H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);g=cv2.GaussianBlur(g,(0,0),1.2);return np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))
r=[]
for z in np.arange(z0,z1+1e-6,dz):
    a,b=pl(e1,float(z)),pl(e2,float(z));c=float(np.corrcoef(a.ravel(),b.ravel())[0,1]);r.append((float(z),c));print(f'{z:.2f} {c:.3f}')
print('melhor',max(r,key=lambda x:x[1]))
