# Planta do chão vista de cima: raio vertical de z0 para baixo em cada célula de PX m; cor do primeiro triângulo (sRGB);
# magenta onde não acha nada; cinza escuro onde a primeira face é voltada para baixo (o raio começou dentro de um sólido: base
# de parede ou objeto; não se vê de lugar nenhum e fica fora da comparação). Dois GLB lado a lado e, embaixo, as diferenças (vermelho: cor mudou; amarelo: altura mudou > 0,5 mm).
# Uso: planta_chao.py A.glb B.glb u0 u1 v0 v1 z0 saida.png [px=0.05]
import sys,numpy as np,open3d as o3d,cv2
from cena_glb import cena
A,B=sys.argv[1:3];u0,u1,v0,v1,z0=map(float,sys.argv[3:8]);sai=sys.argv[8];px=float(sys.argv[9]) if len(sys.argv)>9 else .05
uu=np.arange(u0,u1,px)+px/2;vv=np.arange(v0,v1,px)+px/2;U,V=np.meshgrid(uu,vv);n=U.size
R=o3d.core.Tensor(np.stack([U.ravel(),V.ravel(),np.full(n,z0),np.zeros(n),np.zeros(n),-np.ones(n)],1).astype('f4'))
out=[]
for g in (A,B):
    sc,CC,TT=cena(g);r=sc.cast_rays(R);t=r['t_hit'].numpy();i=r['primitive_ids'].numpy().astype(np.int64);ok=np.isfinite(t)
    nz=np.zeros(n);N_=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nz[ok]=N_[i[ok],2]
    c=np.zeros((n,3));c[ok]=np.clip(CC[i[ok]],0,1)**(1/2.2);c[~ok]=(1,0,1);c[ok&(nz<0)]=(.25,.25,.25);out.append((c.reshape(U.shape+(3,)),np.where(ok&(nz>=0),z0-t,np.nan).reshape(U.shape),(ok&(nz<0)).reshape(U.shape)))
(ca,za,da),(cb,zb,db)=out;dentro=da|db;dif=np.ones(U.shape+(3,))*.9
dif[np.abs(zb-za)>5e-4]=(1,.85,0);dif[(np.abs(cb-ca).max(-1)>.03)&~dentro]=(.85,0,0);dif[np.isnan(zb)&~np.isnan(za)&~dentro]=(1,0,1);dif[dentro]=(.25,.25,.25)
img=np.concatenate([np.concatenate([ca,np.ones((ca.shape[0],4,3)),cb],1),np.concatenate([dif,np.ones((ca.shape[0],4,3)),dif*0+1],1)],0)
cv2.imwrite(sai,(img[::-1,:,::-1]*255).astype(np.uint8))  # v cresce para baixo na figura? v é sul: linha 0 = v0 (norte) em cima depois de inverter
print('células',n,'dentro de sólido (fora da comparação)',int(dentro.sum()),'cor mudou',int(((np.abs(cb-ca).max(-1)>.03)&~dentro).sum()),'altura mudou',int((np.abs(zb-za)>5e-4).sum()),'furo novo',int((np.isnan(zb)&~np.isnan(za)&~dentro).sum()),'furo antigo tapado',int((~np.isnan(zb)&np.isnan(za)&~dentro).sum()))
import collections
m=(np.abs(cb-ca).max(-1)>.03)&~dentro;G=collections.defaultdict(list)
for y,x in zip(*np.where(m)):G[(tuple(np.round(ca[y,x],2).tolist()),tuple(np.round(cb[y,x],2).tolist()))].append((U[y,x],V[y,x],za[y,x],zb[y,x]))
print('transições de cor vistas de cima (sRGB), área em m², caixa e z antes/depois:')
for k,L in sorted(G.items(),key=lambda kv:-len(kv[1]))[:40]:
    L=np.array(L);md=L[len(L)//2];print(f'  ex ({md[0]:.2f}; {md[1]:.2f})  {len(L)*px*px:8.2f} m²  {k[0]} -> {k[1]}  u {L[:,0].min():.2f}..{L[:,0].max():.2f} v {L[:,1].min():.2f}..{L[:,1].max():.2f} z {np.nanmin(L[:,2]):.4f}..{np.nanmax(L[:,2]):.4f} -> {np.nanmin(L[:,3]):.4f}..{np.nanmax(L[:,3]):.4f}')
