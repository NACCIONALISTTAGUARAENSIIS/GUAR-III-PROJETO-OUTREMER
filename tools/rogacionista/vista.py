# (20/12/2026) render simples (raios) do GLB, sem vidro e telas, de um olho para um alvo, com marcas; usado nas pranchas de triagem
import numpy as np,open3d as o3d,cv2
from cena_glb import cena
class Vista:
    def __init__(s,glb):s.sc,s.CC,s.TT=cena(glb);s.N=np.cross(s.TT[:,1]-s.TT[:,0],s.TT[:,2]-s.TT[:,0]);s.N/=np.maximum(np.linalg.norm(s.N,axis=1),1e-12)[:,None]
    def img(s,olho,alvo,fov=60,W=420,H=300,marcas=()):
        olho=np.asarray(olho,float);f=np.asarray(alvo,float)-olho;f/=np.linalg.norm(f);up=np.array([0,0,1.]);r=np.cross(f,up)
        if np.linalg.norm(r)<1e-6:r=np.array([1.,0,0])
        r/=np.linalg.norm(r);u=np.cross(r,f);k=np.tan(np.radians(fov/2));xs=(np.arange(W)+.5)/W*2-1;ys=(np.arange(H)+.5)/H*2-1
        X,Y=np.meshgrid(xs*k,-ys*k*H/W);D=f+X[...,None]*r+Y[...,None]*u;D/=np.linalg.norm(D,axis=-1)[...,None]
        R=s.sc.cast_rays(o3d.core.Tensor(np.c_[np.tile(olho,(W*H,1)),D.reshape(-1,3)].astype('f4')));t=R['t_hit'].numpy();g=R['primitive_ids'].numpy()
        im=np.tile(np.array([.92,.82,.66]),(W*H,1))  # céu em azul-claro (BGR)
        ok=np.isfinite(t);gg=g[ok];c=np.clip(s.CC[gg],0,1)**(1/2.2);sh=.55+.45*np.abs((s.N[gg]*D.reshape(-1,3)[ok]).sum(1));im[ok]=(c*sh[:,None])[:,::-1]
        im=(im.reshape(H,W,3)*255).astype(np.uint8)
        def px(p):
            d=np.asarray(p,float)-olho;z=d@f
            if z<=0:return None
            return int(((d@r)/z/k+1)/2*W),int((1-(d@u)/z/k*W/H)/2*H)
        for p,cor,rr in marcas:
            q=px(p)
            if q:cv2.circle(im,q,rr,cor,2)
        return im
