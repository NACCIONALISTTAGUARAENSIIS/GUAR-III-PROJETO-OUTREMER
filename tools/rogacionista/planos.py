# Regulariza a profundidade: piso, teto e paredes viram planos exatos; o resto (objetos) mantém a profundidade DAP.
import json,math,sys,numpy as np,cv2
sys.path.insert(0,sys.argv[2]);from comum import *
O=sys.argv[1];B=Base(O);a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a);rel=[];PL={}
def picos(val,peso,bin_=.05,minpeso=.8,sep=.25,maxn=14,lim=30):
    h,e=np.histogram(val,bins=np.arange(-lim,lim+bin_,bin_),weights=peso);h=cv2.GaussianBlur(h.astype('f4').reshape(1,-1),(0,0),1.).ravel();P=[];o=np.argsort(-h)
    for i in o[:400]:
        if h[i]<minpeso/4 or len(P)>=maxn:break
        c=e[i]+bin_/2
        if all(abs(c-q)>sep for q in P):
            ar=h[max(0,i-2):i+3].sum()
            if ar>=minpeso:P.append(float(c))
    return P
for k in B.lista:
    n=B.lista.index(k);d=B.dep(k);H,W=d.shape;LO,LA=grade(H,W);x,y,z,h=B.pose(k);dx,dy,dz=raios(LO,LA,h);du=dx*ux+dy*uy;dv=dx*vx+dy*vy;al=B.alt(k);U,V,Z=d*du,d*dv,d*dz;area=(d*d*np.cos(LA))*(2*np.pi/W)*(np.pi/H);rot=np.zeros((H,W),np.int32);cand=np.full((H,W),np.inf,'f4');dz_=np.where(np.abs(dz)<1e-3,1e-3,dz)
    T=[]
    # piso
    t=-al/dz_;ok=(dz<-.05)&(np.abs(t-d)<.10*t+.06);cand[ok]=t[ok];rot[ok]=1;T.append(('piso',-al))
    # teto: picos de altura para cima
    up=(dz>.08)&(Z>.2)&(d<35);ct=picos(Z[up],area[up],minpeso=2.,sep=.3,maxn=4,lim=14) if up.sum()>50 else [];L=2
    for c in ct:
        t=c/dz_;er=np.abs(t-d);ok=(dz>.05)&(er<.09*t+.06)&(er<np.abs(cand-d));cand[ok]=t[ok];rot[ok]=L;T.append(('teto',c));L+=1
    # paredes
    livre=(rot==0)&(d<30)&(np.abs(dz)<.75)
    pu=picos(U[livre],area[livre]);pv=picos(V[livre],area[livre])
    for nome,lst,dd in (('u',pu,du),('v',pv,dv)):
        dd_=np.where(np.abs(dd)<1e-3,1e-3,dd)
        for c in lst:
            t=c/dd_;er=np.abs(t-d);ok=(t>0)&(er<.08*t+.06)&(er<np.abs(cand-d))&(np.abs(dz)<.92);cand[ok]=t[ok];rot[ok]=L;T.append((nome,c));L+=1
    # limpa rótulos: ilhas pequenas de plano errado e de "objeto" dentro de plano voltam ao plano vizinho
    from scipy import ndimage as ni
    rot2=cv2.medianBlur(rot.astype('f4'),3).astype(np.int32)
    for lab in np.unique(rot2[rot2>0]):
        cc,nc=ni.label(rot2==lab)
        if nc:
            ta=np.bincount(cc.ravel());peq=np.isin(cc,np.flatnonzero(ta<140))&(cc>0);rot2[peq]=0
    cc,nc=ni.label(rot2==0);ta=np.bincount(cc.ravel());peq=np.isin(cc,np.flatnonzero(ta<260))&(cc>0)
    if peq.any():
        fundo=~((rot2>0));semzero=rot2.copy();semzero[peq]=0;_,ind=ni.distance_transform_edt(semzero==0,return_indices=True);rot2[peq]=semzero[ind[0][peq],ind[1][peq]]
    dep=d.copy();pl=rot2>0;planos=[]
    for i,(nm,c) in enumerate(T):
        dd=dz_ if nm in('piso','teto') else (du if nm=='u' else dv);dd=np.where(np.abs(dd)<1e-3,1e-3,dd);tt=c/dd;planos.append(np.where(tt>0,tt,np.inf));m=rot2==(i+1)
        if m.any():dep[m]=np.where(tt[m]>0,tt[m],d[m])
    # camada de fundo: atrás de cada objeto, o primeiro plano além da profundidade do objeto
    fd=dep.copy();ob=~pl
    if planos and ob.any():
        Pz=np.stack(planos,0);Pz=np.where(Pz>=d[None]*.97,Pz,np.inf);mi=Pz.min(0);fd[ob]=np.where(np.isfinite(mi[ob]),mi[ob],d[ob])
    np.save(f'{B.R}/reg/{n}_fundo.npy',np.clip(fd,.15,60).astype('f4'));np.save(f'{B.R}/reg/{n}_obj.npy',ob.astype('u1'))
    dep=np.clip(dep,.15,60).astype('f4');np.save(f'{B.R}/reg/{n}.npy',dep);fr=float((area*pl).sum()/area.sum());med=float(np.median(np.abs(dep-d)[pl]/d[pl])) if pl.any() else 0;rel.append((B.cat[k]['i'],B.cat[k]['amb'][:12],round(fr,2),round(med,3),len(pu),len(pv),len(ct)));sel=rot2>0;aru=[float(area[rot2==(i+1)].sum()) for i in range(len(T))];PL[k]=dict(teto=ct,u=[[c,a_] for (nm,c),a_ in zip(T,aru) if nm=='u'],v=[[c,a_] for (nm,c),a_ in zip(T,aru) if nm=='v'],fr=fr)
json.dump(PL,open(B.R+'/planos.json','w'))
A=np.array([r[2:] for r in rel]);print('fração plana por área: mediana',round(float(np.median(A[:,0])),2),'p10',round(float(np.percentile(A[:,0],10)),2),'; mudança relativa mediana',round(float(np.median(A[:,1])),3));print('piores:',sorted(rel,key=lambda r:r[2])[:6])
