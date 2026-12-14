# orto_piso.py $O GLB esferas u0 u1 v0 v1 px_por_m saida.png [z=0] [dmax=9] (14/12/2026): ortofoto do plano z pelas fotos (em cada ponto,
# a esfera mais próxima que o vê sem obstáculo no modelo, a menos de dmax m e abaixo de el −8°), com as bordas de cor do modelo visto de cima
# (raios verticais de z+0,3) em verde; ao lado, o modelo visto de cima. Norte (v maior) em cima; grade de 1 m, branca a cada 5 m.
# Serve para ler bordas de faixas e pisos em metros, com a mesma moldura para foto e modelo. Pessoas e sombras aparecem achatadas no plano.
import sys,json,numpy as np,open3d as o3d,cv2
import geo
from cena_glb import cena,monta
a=sys.argv[1:];O=a.pop(0);K=json.load(open(f'{O}/rog/ordem_folha.json'))
G=a[0];ES=[int(x) for x in a[1].split(',')];u0,u1,v0,v1=map(float,a[2:6]);S=float(a[6]);sai=a[7]
Z=float(a[8]) if len(a)>8 else 0.;DM=float(a[9]) if len(a)>9 else 9.
_,CC,TT=cena(G);sc=monta(TT)
Nx,Ny=int((u1-u0)*S),int((v1-v0)*S);U,V=np.meshgrid(u0+(np.arange(Nx)+.5)/S,v1-(np.arange(Ny)+.5)/S)  # v1 na linha de cima
P=np.stack([U.ravel(),V.ravel(),np.full(U.size,Z)],1).astype('f4')
out=np.zeros((U.size,3),'u1');best=np.full(U.size,1e9);quem=np.full(U.size,-1)
for e in ES:
    u,v,h,z=geo.pose(e);o=np.array([u,v,z],'f4');d=P-o;L=np.linalg.norm(d,axis=1);D=d/L[:,None]
    el=np.degrees(np.arcsin(D[:,2]));ok=(L<DM)&(el<-8)&(L<best)
    if not ok.any():continue
    k=np.where(ok)[0];r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o,(len(k),1)),D[k]],1)));t=r['t_hit'].numpy()
    hz=z+D[k,2]*t;vis=(t>=L[k]-.15)|(hz<Z+.1)|~np.isfinite(t);k=k[vis]
    A,B=geo.inclinacao(e);az,el_=geo.az_el_de(P[k,0],P[k,1],P[k,2],u,v,h,z);azp,elp=geo.nivel_para_foto(az,el_,A,B)
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2];x,y=geo.foto_px(azp,elp,W,H)
    out[k]=im[np.clip(np.asarray(y).astype(int),0,H-1),np.clip(np.asarray(x).astype(int),0,W-1)];best[k]=L[k];quem[k]=e
foto=out.reshape(Ny,Nx,3)
R=np.concatenate([P[:,:2],np.full((len(P),1),Z+.3),np.tile([0,0,-1.],(len(P),1))],1).astype('f4');r=sc.cast_rays(o3d.core.Tensor(R))
t=r['t_hit'].numpy();g=r['primitive_ids'].numpy();m=np.zeros((len(P),3));okm=np.isfinite(t);m[okm]=CC[g[okm]]**(1/2.2);mod=(np.clip(m,0,1)*255).astype('u1').reshape(Ny,Nx,3)[...,::-1].copy()
cid=np.where(okm,(np.round(CC[g]*50)@np.array([1,100,10000])).astype(np.int64),-1).reshape(Ny,Nx)
bd=np.zeros((Ny,Nx),bool);bd[:,1:]|=cid[:,1:]!=cid[:,:-1];bd[1:,:]|=cid[1:,:]!=cid[:-1,:]
ov=foto.copy();ov[bd]=(0,255,0)
for img in (ov,mod):
    for tt in np.arange(np.ceil(u0),u1+.01):
        xx=int((tt-u0)*S);cv2.line(img,(xx,0),(xx,Ny),(255,255,255) if tt%5==0 else (120,120,120),1);cv2.putText(img,str(int(tt)),(xx+2,11),0,.35,(0,255,255),1)
    for tt in np.arange(np.ceil(v0),v1+.01):
        yy=int((v1-tt)*S);cv2.line(img,(0,yy),(Nx,yy),(255,255,255) if tt%5==0 else (120,120,120),1);cv2.putText(img,str(int(tt)),(2,yy-2),0,.35,(255,255,0),1)
cv2.imwrite(sai,np.concatenate([ov,np.full((Ny,6,3),0,'u1'),mod],1));print('esferas usadas',{int(e):int((quem==e).sum()) for e in ES if (quem==e).any()})
