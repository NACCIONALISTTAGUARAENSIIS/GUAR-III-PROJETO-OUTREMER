# A métrica da auditoria.py (arestas do modelo contra as da foto: mediana, p90 e fração abaixo de 1°), com o modelo desenhado por raios (23/12/2026).
# Mesmo tamanho de imagem, mesmas cores, mesmos limiares; muda só o desenho, que era por amostragem de pontos e levava minutos. Não ajusta pose (isso continua na auditoria.py).
# Uso: auditoria_raios.py O modelo.glb esferas|all [saida.json]     POSES=arquivo: poses de teste (geo.pose_teste). Várias esferas em paralelo: chamar com listas separadas.
import sys,json,numpy as np,cv2,geo
import open3d as o3d
from cena_glb import cena
O,GLB,ES=sys.argv[1:4];W_,H_=2000,1000;px=W_/360;K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,CC,TT=cena(GLB);R=[]
cor=(np.clip(CC**(1/2.2),0,1)*255)
AZ,EL=np.meshgrid((np.arange(W_)+.5)/px-180,90-(np.arange(H_)+.5)/px)
for e in ([int(x) for x in ES.split(',')] if ES!='all' else geo.esferas_com_pose()):
    u,v,h,z=geo.pose_teste(e);A,B=geo.inclinacao(e);a,l=geo.foto_para_nivel(AZ.ravel(),EL.ravel(),A,B);D=geo.direcao(a,l,h).astype('f4')
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1)));ok=np.isfinite(r['t_hit'].numpy())
    im=np.full((H_*W_,3),(170,205,235),np.uint8);im[ok]=cor[r['primitive_ids'].numpy()[ok]].astype(np.uint8);im=im.reshape(H_,W_,3)[...,::-1].copy()
    ph=cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),(W_,H_),interpolation=cv2.INTER_AREA)
    gm=cv2.medianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),3);em=cv2.Canny(gm,25,70);_,lab,st,_=cv2.connectedComponentsWithStats(em,connectivity=8);em=(st[lab,cv2.CC_STAT_AREA]>=35)&(em>0)
    ep=cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(ph,cv2.COLOR_BGR2GRAY),(0,0),1.2),40,110);dt=cv2.distanceTransform(255-ep,cv2.DIST_L2,3)/px
    em[:int(H_*.12)]=0;em[int(H_*.88):]=0;d=dt[em];x=np.nonzero(em)[1];s=[round(float(np.median(d[(x>=q*W_/12)&(x<(q+1)*W_/12)])),2) if ((x>=q*W_/12)&(x<(q+1)*W_/12)).any() else None for q in range(12)]
    R.append(dict(esfera=e,med=round(float(np.median(d)),3),p90=round(float(np.percentile(d,90)),2),frac1=round(float((d<1).mean()),3),media=round(float(np.minimum(d,5).mean()),4),setores=s));print(e,R[-1],flush=True)
if len(sys.argv)>4:json.dump(R,open(sys.argv[4],'w'))
