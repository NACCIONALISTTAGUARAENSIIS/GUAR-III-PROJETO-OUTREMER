# Uma parede (plano u ou v constante) retificada por várias esferas, uma tira por esfera, com o modelo embaixo (23/12/2026). Mesmo eixo horizontal
# em todas: peça fora de alinhamento entre tiras é erro de pose ou do plano; alinhada entre as fotos e fora no modelo é erro da peça.
# Uso: parede_retificada.py O modelo.glb saida.jpg u|v coord a0 a1 z0 z1 esf[@arquivo_de_poses],... [px/m]    (a1 < a0 inverte o sentido)
import sys,json,os,numpy as np,cv2,geo
import open3d as o3d
from cena_glb import cena
O,GLB,SAI,EX=sys.argv[1:5];c,a0,a1,z0,z1=map(float,sys.argv[5:10]);ES=sys.argv[10].split(',');PM=float(sys.argv[11]) if len(sys.argv)>11 else 70
K=json.load(open(f'{O}/rog/ordem_folha.json'));W,H=int(abs(a1-a0)*PM),int((z1-z0)*PM);Q,Z=np.meshgrid(a0+(np.arange(W)+.5)/W*(a1-a0),z1-(np.arange(H)+.5)/PM);U,V=(np.full_like(Q,c),Q) if EX=='u' else (Q,np.full_like(Q,c));T=[]
sc,C,_=cena(GLB)
def grade(I,t):
    for m in range(int(np.ceil(min(a0,a1))),int(max(a0,a1))+1):
        x=int((m-a0)/(a1-a0)*W);cv2.line(I,(x,0),(x,H),(0,0,255) if m%5==0 else (0,200,255),1);
        if m%5==0:cv2.putText(I,str(m),(x+2,H-4),0,.4,(0,0,255),1)
    cv2.putText(I,t,(4,14),0,.45,(0,0,255),1);return I
for q in ES:
    e,_,arq=q.partition('@');e=int(e);p=geo.pose_teste(e)
    if arq:
        d=json.load(open(arq))
        if str(e) in d:p=d[str(e)]
    u,v,h,z=p;im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');h_,w_=im.shape[:2];a,l=geo.nivel_para_foto(*geo.az_el_de(U,V,Z,u,v,h,z),*geo.inclinacao(e));T.append(grade(cv2.remap(im,(((a+180)/360*w_)%w_).astype('f4'),((90-l)/180*h_).astype('f4'),cv2.INTER_AREA,borderMode=cv2.BORDER_WRAP),q.split('/')[-1]))
# modelo: raios perpendiculares ao plano, partindo de 2,5 m na frente (lado da primeira esfera)
s0=geo.pose_teste(int(ES[0].split('@')[0]));k=0 if EX=='u' else 1;sg=np.sign(s0[k]-c);Po=np.stack([U,V,Z],-1).reshape(-1,3).copy();Po[:,k]+=sg*1.2;D=np.zeros_like(Po);D[:,k]=-sg
r=sc.cast_rays(o3d.core.Tensor(np.concatenate([Po,D],1).astype('f4')));ok=np.isfinite(r['t_hit'].numpy());M=np.full((W*H,3),230,np.uint8);M[ok]=(np.clip(C[r['primitive_ids'].numpy()[ok]]**(1/2.2),0,1)*255)[:,::-1];T.append(grade(M.reshape(H,W,3).copy(),'modelo'))
cv2.imwrite(SAI,np.vstack(T),[cv2.IMWRITE_JPEG_QUALITY,88])
