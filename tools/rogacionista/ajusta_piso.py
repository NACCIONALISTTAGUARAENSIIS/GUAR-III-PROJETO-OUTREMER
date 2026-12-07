# Afina a inclinação das esferas 29 e 30 e a altura da câmera pela concordância das duas plantas do piso. Mede o campo de deslocamento em janelas e procura (dA,dB) de cada esfera.
# Uso: ajusta_piso.py O. A diferença entre as duas é bem determinada; a soma é fixada mantendo a menor mudança total.
import sys,json,numpy as np,cv2
from scipy.optimize import minimize
O=sys.argv[1];u0,u1,v0,v1=-4.,22.,26.5,46.5;S=24
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
IM={e:cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4') for e in (29,30)}
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S)
def pl(e,dA,dB,zc=None,du=0,dv=0):
    su,sv,sh,z=PE[str(e)];z=zc or z;su+=du;sv+=dv;Ai,Bi=INC[str(e)]['A']+dA,INC[str(e)]['B']+dB;im=IM[e];H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(-z,np.hypot(d0,d1)));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR)
N=96;han=cv2.createHanningWindow((N,N),cv2.CV_64F)
def campo(A,B):
    R=[]
    for y in range(0,Ny-N,N//2):
        for x in range(0,Nx-N,N//2):
            (dx,dy),r=cv2.phaseCorrelate(A[y:y+N,x:x+N].astype('f8'),B[y:y+N,x:x+N].astype('f8'),han)
            if r>.3 and abs(dx)<24 and abs(dy)<24:R.append((x,y,dx/S,dy/S))
    return np.array(R)
def custo(p):
    a=campo(pl(29,p[0],p[1]),pl(30,p[2],p[3]));return float(np.sqrt(np.mean(a[:,2]**2+a[:,3]**2))) if len(a)>10 else 9.
f0=custo([0,0,0,0]);print('rms inicial',round(f0,3))
r=minimize(custo,[.1,.1,-.1,-.1],method='Powell',options=dict(xtol=.02,ftol=.002,maxfev=120))
p=r.x;print('rms final',round(r.fun,3),'dA29 dB29 dA30 dB30',np.round(p,3));print('avaliações',r.nfev)
a=campo(pl(29,p[0],p[1]),pl(30,p[2],p[3]));print('média du,dv',round(float(a[:,2].mean()),3),round(float(a[:,3].mean()),3),'janelas',len(a))
json.dump(dict(rms0=f0,rms=r.fun,dA29=p[0],dB29=p[1],dA30=p[2],dB30=p[3]),open(f'{O}/cmp/ajuste_piso.json','w'))
