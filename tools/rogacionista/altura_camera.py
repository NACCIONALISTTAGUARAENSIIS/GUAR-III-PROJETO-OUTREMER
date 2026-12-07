# Altura de câmera de uma esfera do andar de cima pelo piso do térreo: a planta do piso vista de cima muda de escala com a altura suposta da câmera; a altura certa é a que faz a planta coincidir com a de uma esfera do térreo (câmera a 1,75 m).
# Uso: altura_camera.py O e_alta e_terreo u0 u1 v0 v1 [z0 z1 passo]. Imprime correlação e deslocamento por altura, e o melhor valor. Poses das esferas do pátio e do mezanino vêm de ajuste_patio.json.
import sys,json,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
O,ea,et=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);u0,u1,v0,v1=map(float,sys.argv[4:8]);z0,z1,dz=(float(x) for x in sys.argv[8:11]) if len(sys.argv)>10 else (4.5,5.5,.05);S=40
K=json.load(open(f'{O}/rog/ordem_folha.json'));AX=geo.AX
def pose(e):return geo.pose(e)[:3]
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S)
def pl(e,zc):
    su,sv,sh=pose(e);Ai,Bi=geo.inclinacao(e);im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg',0).astype('f4');H,W=im.shape;d0=U-su;d1=V-sv;az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(-zc,np.hypot(d0,d1)));az2,el2=geo.nivel_para_foto(az,el,Ai,Bi);g=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_LINEAR);g=cv2.GaussianBlur(g,(0,0),1.);return (g-cv2.GaussianBlur(g,(0,0),8)).astype('f8')
B=pl(et,1.75);han=cv2.createHanningWindow((Nx,Ny),cv2.CV_64F);R=[]
for z in np.arange(z0,z1+1e-6,dz):
    a=pl(ea,float(z));(dx,dy),r=cv2.phaseCorrelate(a,B,han);c=float(np.corrcoef(a.ravel(),B.ravel())[0,1]);R.append((r,float(z),dx/S,dy/S,c));print(f'z {z:.2f}  resposta {r:.3f}  corr direta {c:.3f}  deslocamento du {dx/S:+.2f} dv {dy/S:+.2f}')
b=max(R);print(f'melhor z {b[1]:.2f} (resposta {b[0]:.3f}), deslocamento du {b[2]:+.2f} dv {b[3]:+.2f}; piso de cima = z − 1,75 = {b[1]-1.75:.2f} m')
