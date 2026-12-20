# ret_modelo.py GLB esfera v=VAL|u=VAL a0 a1 z0 z1 px_m saida (14/12/2026): o modelo na mesma moldura de retifica_plano.py (plano v ou u
# constante, a outra coordenada de a0 a a1, z de z0 a z1): em cada ponto do plano, a cor da primeira peça no raio da esfera até ele. Lado a lado com a saída do
# retifica_plano.py da mesma esfera, mostra em metros onde as bordas do modelo e da foto discordam (a moldura é a mesma; a paralaxe também)
import sys,numpy as np,open3d as o3d,cv2,geo
from cena_glb import cena,monta
G,e,pl=sys.argv[1],int(sys.argv[2]),sys.argv[3];a0,a1,z0,z1,S_=map(float,sys.argv[4:9]);sai=sys.argv[9]
_,CC,TT=cena(G);sc=monta(TT);EIXO,V=pl.split('=')[0],float(pl.split('=')[1]);assert EIXO in ('u','v'),pl  # até 14/12/2026 (tarde) todo plano era lido como v=VAL, mesmo quando escrito u=VAL
Nx,Ny=int((a1-a0)*S_),int((z1-z0)*S_);U,Z=np.meshgrid(a0+(np.arange(Nx)+.5)/S_,z1-(np.arange(Ny)+.5)/S_)
P=np.stack([U.ravel(),np.full(U.size,V),Z.ravel()],1) if EIXO=='v' else np.stack([np.full(U.size,V),U.ravel(),Z.ravel()],1);u,v,h,z=geo.pose(e);o=np.array([u,v,z]);D=P-o;D/=np.linalg.norm(D,axis=1)[:,None]
r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o,(len(P),1)),D],1).astype('f4')));g=r['primitive_ids'].numpy();ok=np.isfinite(r['t_hit'].numpy())
c=np.zeros((len(P),3));c[ok]=CC[g[ok]]**(1/2.2);im=(np.clip(c,0,1)*255).astype('u1').reshape(Ny,Nx,3)[...,::-1].copy()
for t in np.arange(np.ceil(a0),a1+.01):x=int((t-a0)*S_);cv2.line(im,(x,0),(x,8),(0,0,255),1);cv2.putText(im,str(int(t)),(x+2,10),0,.35,(0,0,255),1)
for t in np.arange(np.ceil(z0*2)/2,z1+.01,.5):y=int((z1-t)*S_);cv2.line(im,(0,y),(8,y),(0,0,255),1);cv2.putText(im,f'{t:.1f}',(10,y+4),0,.35,(0,0,255),1)
cv2.imwrite(sai,im)
