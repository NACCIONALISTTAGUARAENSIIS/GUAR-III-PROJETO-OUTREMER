# Planta do piso da quadra com as poses atuais: para cada ponto usa a esfera mais próxima, com linhas de grade. Uso: planta_piso.py O u0 u1 v0 v1 px_m saida [grade]
import sys,json,numpy as np,cv2
O=sys.argv[1];u0,u1,v0,v1=map(float,sys.argv[2:6]);S=int(sys.argv[6]);sai=sys.argv[7];gr=len(sys.argv)<=8 or sys.argv[8]!='0'
K=json.load(open(f'{O}/rog/ordem_folha.json'));INC=json.load(open('data/rogacionista/inclinacao.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'));AX=83.1
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v0+(np.arange(Ny)+.5)/S);o=np.zeros((Ny,Nx,3),'u1');best=np.full((Ny,Nx),1e9)
for e in (29,30):
    su,sv,sh,zc=PE[str(e)];Ai,Bi=INC[str(e)]['A'],INC[str(e)]['B'];im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];d0=U-su;d1=V-sv;D=np.hypot(d0,d1);az=(np.degrees(np.arctan2(d1,d0))+AX-sh+180)%360-180;el=np.degrees(np.arctan2(-zc,D));r=np.radians(az);az2=az+np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r));el2=el+Bi*np.cos(r)-Ai*np.sin(r);I=cv2.remap(im,((az2+180)/360*W).astype('f4'),((90-el2)/180*H).astype('f4'),cv2.INTER_CUBIC);m=D<best;o[m]=I[m];best[m]=D[m]
if gr:
    for t in np.arange(np.ceil(u0),u1+.01):
        x=int((t-u0)*S);cv2.line(o,(x,0),(x,Ny),(255,255,255) if t%5==0 else (150,150,150),1);cv2.putText(o,str(int(t)),(x+2,11),0,.38,(0,255,255),1)
    for t in np.arange(np.ceil(v0),v1+.01):
        y=int((t-v0)*S);cv2.line(o,(0,y),(Nx,y),(255,255,255) if t%5==0 else (150,150,150),1);cv2.putText(o,str(int(t)),(2,y-2),0,.38,(255,255,0),1)
cv2.imwrite(sai,o,[cv2.IMWRITE_JPEG_QUALITY,88])
