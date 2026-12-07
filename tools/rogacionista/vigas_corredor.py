# Vigas transversais do corredor: perfil ao longo de v (mediana em u entre as paredes) das plantas em altura z, para pares de esferas; a altura certa da face de baixo é a que alinha os perfis. Imprime z e as bordas.
# Uso: vigas_corredor.py O e1 e2 v0 v1 [z0 z1 passo]
import sys,json,numpy as np,cv2
O,e1,e2=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);v0,v1=float(sys.argv[4]),float(sys.argv[5]);z0,z1,dz=(float(x) for x in sys.argv[6:9]) if len(sys.argv)>8 else (2.6,3.6,.02);S=50;u0,u1=-18.7,-15.4
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (e1,e2)}
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S)
def perf(e,z):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=IM[e];H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);p=np.median(g,axis=1);return np.gradient(cv2.GaussianBlur(p[None],(0,0),1.5)[0])
best=None
for z in np.arange(z0,z1+1e-6,dz):
    a,b=perf(e1,float(z)),perf(e2,float(z));c=float(np.corrcoef(a,b)[0,1])
    if best is None or c>best[0]:best=(c,float(z),a,b)
c,z,a,b=best;print(f'melhor z {z:.2f} corr {c:.3f}')
g=np.abs(a)+np.abs(b);pk=[i for i in range(3,len(g)-3) if g[i]==g[max(0,i-8):i+9].max() and g[i]>np.percentile(g,85)]
print('bordas (v, sinal e1, sinal e2):',[(round(v0+(i+.5)/S,2),int(np.sign(a[i])),int(np.sign(b[i]))) for i in pk])
