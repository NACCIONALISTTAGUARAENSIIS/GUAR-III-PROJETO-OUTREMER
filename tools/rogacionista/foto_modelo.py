# Foto em cima, modelo embaixo, na mesma perspectiva (23/12/2026). Folha de conferência: uma coluna por vista, uma linha dupla por argumento. O modelo é desenhado por raios, sem o visualizador.
# Uso: foto_modelo.py O modelo.glb saida.jpg "esfera,az,el,abertura/esfera,az,el,abertura/..." ["..."]     (az e el da foto nivelada, em graus; todas as linhas com o mesmo número de vistas)
import sys,json,numpy as np,cv2,geo
import open3d as o3d
from cena_glb import cena
O,GLB,SAI=sys.argv[1:4];K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,C,_=cena(GLB);N=460;L=[];X,Y=np.meshgrid(np.linspace(-1,1,N),np.linspace(1,-1,N))
for linha in sys.argv[4:]:
    R=[]
    for q in linha.split('/'):
        e,az,el,fv=map(float,q.split(','));e=int(e);u,v,h,z=geo.pose_teste(e);f=1/np.tan(np.radians(fv/2));el=np.radians(el)
        fr,ci=f*np.cos(el)-Y*np.sin(el),f*np.sin(el)+Y*np.cos(el);a=az+np.degrees(np.arctan2(X,fr));l=np.degrees(np.arctan2(ci,np.hypot(X,fr)))
        x,y=geo.nivel_para_foto(a,l,*geo.inclinacao(e));im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=im.shape[:2]
        I=cv2.remap(im,(((x+180)/360*W)%W).astype('f4'),((90-y)/180*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        D=np.asarray(geo.direcao(a.ravel(),l.ravel(),h)).reshape(-1,3);r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile([u,v,z],(len(D),1)),D],1).astype('f4')))
        ok=np.isfinite(r['t_hit'].numpy());M=np.full((N*N,3),235,'u1');M[ok]=(np.clip(C[r['primitive_ids'].numpy()[ok].astype(np.int64)]**(1/2.2),0,1)*255)[:,::-1]
        cv2.putText(I,q,(6,20),0,.55,(0,0,255),2);R.append(np.vstack([I,M.reshape(N,N,3)]))
    L.append(np.hstack(R))
cv2.imwrite(SAI,np.vstack(L))
