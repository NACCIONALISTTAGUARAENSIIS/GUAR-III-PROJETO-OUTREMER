# Campo de deslocamento entre as plantas de duas esferas no piso (z=z0): mede o erro relativo das poses.
# Uso: campo_piso.py O e1 e2 u0 u1 v0 v1 [z] [px_m] [janela_px]. Ajusta translação, rotação e escala por mínimos quadrados e imprime o resíduo.
# **Limite (22/12/2026):** só aceita deslocamentos de até 1/4 da janela. Serve para medir o resíduo de poses já certas, não para achar erro de pose: com erro maior, devolve
# coincidências perto de zero. Foi assim que 28 e 32 "concordavam a menos de 1 cm" estando a 1,4 m uma da outra. Para achar erro, corr_piso.py.
import sys,json,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,e1,e2=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);u0,u1,v0,v1=map(float,sys.argv[4:8]);z0=float(sys.argv[8]) if len(sys.argv)>8 else 0.;S=int(sys.argv[9]) if len(sys.argv)>9 else 30;NJ=int(sys.argv[10]) if len(sys.argv)>10 else 128
K=json.load(open(f'{O}/rog/ordem_folha.json'));AX=geo.AX
def pl(e):
    su,sv,sh,zc=geo.pose(e);Ai,Bi=geo.inclinacao(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape;Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(z0-zc,np.hypot(d0,d1)));az2,el2=geo.nivel_para_foto(az,el,Ai,Bi)
    return cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR)
A,B=pl(e1),pl(e2);N=NJ;pts=[]
han=cv2.createHanningWindow((N,N),cv2.CV_64F)
for y in range(0,A.shape[0]-N,N//2):
    for x in range(0,A.shape[1]-N,N//2):
        a,b=A[y:y+N,x:x+N].astype('f8'),B[y:y+N,x:x+N].astype('f8')
        (dx,dy),r_=cv2.phaseCorrelate(a,b,han)
        if r_>.2 and abs(dx)<N/4 and abs(dy)<N/4:pts.append((u0+(x+N/2)/S,v0+(y+N/2)/S,dx/S,dy/S,r_))
p=np.array(pts);print('janelas',len(p));
for r_ in p:print(f'{r_[0]:6.1f} {r_[1]:6.1f}  du {r_[2]:+.2f} dv {r_[3]:+.2f}  r {r_[4]:.2f}')
if len(p)>=3:
    print('média du %.3f dv %.3f; mediana du %.3f dv %.3f; n %d'%(p[:,2].mean(),p[:,3].mean(),np.median(p[:,2]),np.median(p[:,3]),len(p)))
if len(p)>=6:
    X=np.zeros((2*len(p),4));Y=np.zeros(2*len(p));uc,vc=p[:,0].mean(),p[:,1].mean()
    for i,r_ in enumerate(p):
        X[2*i]=[1,0,-(r_[1]-vc),r_[0]-uc];X[2*i+1]=[0,1,r_[0]-uc,r_[1]-vc];Y[2*i],Y[2*i+1]=r_[2],r_[3]
    s,res,_,_=np.linalg.lstsq(X,Y,rcond=None);print('du0 %.3f dv0 %.3f rot %.3f° esc %.4f; centro %.1f %.1f; resíduo rms %.3f'%(s[0],s[1],np.degrees(s[2]),s[3],uc,vc,np.sqrt(np.mean((X@s-Y)**2))))
