# recorte da foto aérea em coordenadas do MODELO (u_mod = u_foto - 3.4), v na horizontal: aerea_recorte.py O ano u0 u1 v0 v1 saida escala
import sys,cv2,numpy as np
O=sys.argv[1];sys.argv=sys.argv[1:];an=sys.argv[1];u0,u1,v0,v1=map(float,sys.argv[2:6]);K=int(sys.argv[7]);DU=3.4
im=cv2.imread(f'{O}/rog/aerea2_{an}.png');v,u=np.meshgrid(np.arange(v0,v1,1/K),np.arange(u0,u1,1/K))
F=cv2.remap(im,((u+DU+60)*20-.5).astype('f4'),((v+85)*20-.5).astype('f4'),cv2.INTER_CUBIC)
for q in range(int(np.ceil(u0)),int(u1)+1):
    y=int((q-u0)*K);cv2.line(F,(0,y),(F.shape[1],y),(0,255,255) if q%5==0 else (0,130,130),1);cv2.putText(F,'u%d'%q,(2,y-2),0,.4,(0,255,255),1)
for q in range(int(np.ceil(v0)),int(v1)+1):
    x=int((q-v0)*K);c=(0,255,0) if q%5==0 else (0,110,0);cv2.line(F,(x,0),(x,F.shape[0]),c,1)
    if q%5==0:cv2.putText(F,'v%d'%q,(x+2,F.shape[0]-4),0,.45,(0,255,0),1)
cv2.imwrite(sys.argv[6],F)
