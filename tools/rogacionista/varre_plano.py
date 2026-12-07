# Varredura de plano entre duas esferas: acha a posição de um plano vertical pela concordância das duas fotos retificadas nele.
# Uso: varre_plano.py O e1 e2 eixo(u|v) c0 c1 passo a0 a1 z0 z1 [px_m]. eixo=u: planos u=c, a ao longo de v; eixo=v: planos v=c, a ao longo de u.
# Imprime a correlação do gradiente por c e o deslocamento residual (em metros, ao longo de a e de z) no melhor plano.
import sys,json,numpy as np,cv2
O,e1,e2,eixo=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];c0,c1,dc,a0,a1,z0,z1=map(float,sys.argv[5:12]);S=int(sys.argv[12]) if len(sys.argv)>12 else 30
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
def ret(e,c,im):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];H,W=im.shape[:2];Nx,Ny=int((a1-a0)*S),int((z1-z0)*S);X,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S,z1-(np.arange(Ny)+.5)/S)
    U,V=(np.full_like(X,c),X) if eixo=='u' else (X,np.full_like(X,c));d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(Z-zc,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r)
    return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def grad(g):
    g=cv2.GaussianBlur(g,(0,0),1.);return np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))
I1=cv2.imread(f'{O}/rog/eqr/{K[e1]}.jpg',0).astype('f4');I2=cv2.imread(f'{O}/rog/eqr/{K[e2]}.jpg',0).astype('f4')
res=[]
for c in np.arange(c0,c1+1e-6,dc):
    A,B=grad(ret(e1,float(c),I1)),grad(ret(e2,float(c),I2));n=np.corrcoef(A.ravel(),B.ravel())[0,1];res.append((float(c),float(n)));print(f'{c:.2f} {n:.3f}')
c=max(res,key=lambda r:r[1])[0];A,B=grad(ret(e1,c,I1)),grad(ret(e2,c,I2))
(dx,dz),_=cv2.phaseCorrelate(A.astype('f8'),B.astype('f8'));print(f'melhor {c:.2f} deslocamento a {dx/S:.3f} m, z {dz/S:.3f} m')
