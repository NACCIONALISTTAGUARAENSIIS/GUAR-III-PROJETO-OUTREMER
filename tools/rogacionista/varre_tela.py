# Varredura estéreo de uma tela: retifica as esferas 29 e 30 em planos paralelos (eixo=c), filtra só linhas diagonais finas (Gabor a 45° e 135°) e mede a correlação. A tela coincide no plano onde está.
# Uso: varre_tela.py O eixo c0 c1 passo a0 a1 z0 z1 [lambda_m]. lambda é o período esperado da tela no plano.
import sys,json,numpy as np,cv2
O,eixo=sys.argv[1],sys.argv[2];c0,c1,dc,a0,a1,z0,z1=map(float,sys.argv[3:10]);LB=float(sys.argv[10]) if len(sys.argv)>10 else .12;S=120
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (29,30)}
lam=LB*S/1.41;GB=[cv2.getGaborKernel((31,31),lam/2.5,t,lam,1.,0) for t in (np.pi/4,3*np.pi/4)];GB=[k-k.mean() for k in GB]
def ret(e,c):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=IM[e];H,W=im.shape;Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S);U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);return [cv2.filter2D(g,-1,k) for k in GB]
r=[]
for c in np.arange(c0,c1+1e-6,dc):
    A,B=ret(29,float(c)),ret(30,float(c));k=np.mean([np.corrcoef(a.ravel(),b.ravel())[0,1] for a,b in zip(A,B)]);r.append((float(c),k));print(f'{c:6.2f} {k:.3f}')
print('melhor',max(r,key=lambda x:x[1]))
