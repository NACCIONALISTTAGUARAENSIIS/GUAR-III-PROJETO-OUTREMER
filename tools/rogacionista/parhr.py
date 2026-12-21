# Uso: parhr.py O GLB esfera a0 a1 e0 e1 saida [largura=900] (21/12/2026): recorte da foto na resolução original × modelo por raios (com vidro e telas), mesma moldura
import sys,json,cv2,numpy as np,open3d as o3d,geo,cena_glb
O,G=sys.argv[1:3];e=int(sys.argv[3]);a0,a1,e0,e1=map(float,sys.argv[4:8]);sai=sys.argv[8];Wd=int(sys.argv[9]) if len(sys.argv)>9 else 900
K=json.load(open(f'{O}/rog/ordem_folha.json'));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
span=(a1-a0)%360 or 360;Hd=int(Wd*(e1-e0)/span)
ap=a0+(np.arange(Wd)+.5)/Wd*span;ep=e1-(np.arange(Hd)+.5)/Hd*(e1-e0);AP,EP=np.meshgrid(ap,ep);AP=(AP+180)%360-180
x,y=geo.foto_px(AP,EP,W,H);F=cv2.remap(im,(x%W).astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR)
sc,CC,TT=cena_glb.cena(G,tudo=True);u,v,h,z=geo.pose(e);A,B=geo.inclinacao(e);az,el=geo.foto_para_nivel(AP,EP,A,B);D=geo.direcao(az,el,h).reshape(-1,3)
R=sc.cast_rays(o3d.core.Tensor(np.c_[np.tile([u,v,z],(len(D),1)),D].astype('f4')));t=R['t_hit'].numpy();g=R['primitive_ids'].numpy();ok=np.isfinite(t)
N=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
M=np.tile(np.array([.92,.82,.66]),(len(D),1));gg=g[ok];c=np.clip(CC[gg],0,1)**(1/2.2);sh=.6+.4*np.abs((N[gg]*D[ok]).sum(1));M[ok]=(c*sh[:,None])[:,::-1];M=(M.reshape(Hd,Wd,3)*255).astype(np.uint8)
for I in (F,M):
    for a in range(int(np.ceil(a0)),int(a0+span)+1):
        if a%5==0:
            xx=int(((a-a0)%360)/span*Wd);cv2.line(I,(xx,Hd-10),(xx,Hd),(0,255,0),1);cv2.putText(I,str((a+180)%360-180),(xx+2,Hd-2),0,.35,(0,255,0),1)
    for q in range(int(np.ceil(e0)),int(e1)+1):
        if q%5==0:
            yy=int((e1-q)/(e1-e0)*Hd);cv2.line(I,(0,yy),(8,yy),(0,255,255),1);cv2.putText(I,str(q),(10,yy+4),0,.35,(0,255,255),1)
cv2.imwrite(sai,np.concatenate([F,M],0))
