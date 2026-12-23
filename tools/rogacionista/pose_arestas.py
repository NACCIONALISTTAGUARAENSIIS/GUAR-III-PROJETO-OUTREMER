# Ajuste fino da pose de uma esfera contra o modelo pelas arestas (23/12/2026): minimiza a média (cortada em CORTE graus) da distância das
# arestas visíveis do modelo às da foto, em u, v, rumo e, com --z, altura. Redesenha do ponto novo a cada volta, para as oclusões acompanharem.
# O que melhora só com a pose é erro da pose; o mínimo depende do modelo, logo não serve de prova independente de uma medida.
# Uso: pose_arestas.py O modelo.glb esferas [--z] [--raio-min m]     POSES=arquivo: ponto de partida
import sys,json,numpy as np,cv2,geo
import open3d as o3d
from cena_glb import cena
from scipy.optimize import minimize
O,GLB,ES=sys.argv[1:4];CZ='--z' in sys.argv;W_,H_=2000,1000;px=W_/360;CORTE=1.5;K=json.load(open(f'{O}/rog/ordem_folha.json'));sc,CC,TT=cena(GLB);cor=np.clip(CC**(1/2.2),0,1)*255
AZ,EL=np.meshgrid((np.arange(W_)+.5)/px-180,90-(np.arange(H_)+.5)/px)
def arestas(p,A,B):
    u,v,h,z=p;a,l=geo.foto_para_nivel(AZ.ravel(),EL.ravel(),A,B);D=geo.direcao(a,l,h).astype('f4');r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1)));t=r['t_hit'].numpy();ok=np.isfinite(t)
    im=np.full((H_*W_,3),(170,205,235),np.uint8);im[ok]=cor[r['primitive_ids'].numpy()[ok]].astype(np.uint8);g=cv2.medianBlur(cv2.cvtColor(im.reshape(H_,W_,3),cv2.COLOR_RGB2GRAY),3)
    em=cv2.Canny(g,25,70);_,lab,st,_=cv2.connectedComponentsWithStats(em,connectivity=8);em=(st[lab,cv2.CC_STAT_AREA]>=35)&(em>0);em[:int(H_*.12)]=0;em[int(H_*.88):]=0;y,x=np.nonzero(em);t=t.reshape(H_,W_)
    tt=np.stack([t[np.clip(y+b,0,H_-1),(x+a_)%W_] for b in (-1,0,1) for a_ in (-1,0,1)]);k=np.argmin(tt,0);d=tt[k,np.arange(len(x))];yy=np.clip(y+k//3-1,0,H_-1);xx=(x+k%3-1)%W_;q=np.isfinite(d);Q=np.array([u,v,z])+D.reshape(H_,W_,3)[yy,xx][q]*d[q][:,None];return Q[::max(1,len(Q)//25000)]
for e in [int(x) for x in ES.split(',')]:
    p0=np.array(geo.pose_teste(e));A,B=geo.inclinacao(e);ph=cv2.cvtColor(cv2.resize(cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg'),(W_,H_),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    ep=cv2.Canny(cv2.GaussianBlur(ph,(0,0),1.2),40,110);dt=np.minimum(cv2.distanceTransform(255-ep,cv2.DIST_L2,5)/px,CORTE).astype('f4')
    def custo(q,Q):
        p=p0+np.array([q[0]*.05,q[1]*.05,q[2]*.2,q[3]*.02 if CZ else 0]);a,l=geo.az_el_de(Q[:,0],Q[:,1],Q[:,2],*p);ap,lp=geo.nivel_para_foto(a,l,A,B)
        X=((np.asarray(ap)+180)*px-.5)%W_;Y=np.clip((90-np.asarray(lp))*px-.5,0,H_-1.001);x0=X.astype(int);y0=Y.astype(int);fx=X-x0;fy=Y-y0;x1=(x0+1)%W_
        return float(((dt[y0,x0%W_]*(1-fx)+dt[y0,x1]*fx)*(1-fy)+(dt[y0+1,x0%W_]*(1-fx)+dt[y0+1,x1]*fx)*fy).mean())
    n=4 if CZ else 3;q=np.zeros(4);Q=arestas(p0,A,B);c0=custo(q,Q)
    for _ in range(3):
        best=None
        for s in (np.zeros(4),q):
            r=minimize(lambda y:custo(np.r_[y,np.zeros(4-n)],Q),s[:n],method='Nelder-Mead',options=dict(initial_simplex=np.vstack([s[:n],s[:n]+np.eye(n)*2]),xatol=.02,fatol=1e-6))
            if best is None or r.fun<best.fun:best=r
        q=np.r_[best.x,np.zeros(4-n)];p=p0+np.array([q[0]*.05,q[1]*.05,q[2]*.2,q[3]*.02]);Q=arestas(p,A,B)
    c1=custo(q,Q);print(e,'u %+.3f v %+.3f rumo %+.2f z %+.3f'%tuple(p-p0),'custo %.4f -> %.4f'%(c0,c1),'pose',[round(float(x),3) for x in p],flush=True)
