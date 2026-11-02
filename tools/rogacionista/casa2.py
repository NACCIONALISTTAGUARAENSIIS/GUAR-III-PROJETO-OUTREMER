# Pose relativa com câmeras niveladas: giro vertical e direção do deslocamento por votação (Hough), depois refino geral.
import json,sys,os,math,time,numpy as np,cv2
O=sys.argv[1];cv2.setNumThreads(2);inv=json.load(open(f'{O}/rog/inventario.json'));ids=list(inv);kx=107000;ky=110600
P={k:np.array([inv[k]['lon']*kx,inv[k]['lat']*ky]) for k in ids};L={k:inv[k]['level'][1] for k in ids}
pares=set()
for a in ids:
    me=sorted((np.linalg.norm(P[a]-P[b]),b) for b in ids if b!=a and L[b]==L[a]);ou=sorted((np.linalg.norm(P[a]-P[b]),b) for b in ids if L[b]!=L[a])
    for d,b in me[:10]:
        if d<30:pares.add(tuple(sorted((a,b))))
    for d,b in ou[:4]:
        if d<22:pares.add(tuple(sorted((a,b))))
    for b in inv[a]['links']:
        if b in inv:pares.add(tuple(sorted((a,b))))
pares=sorted(pares);print('pares',len(pares),flush=True)
F={}
def carrega(k):
    if k not in F:
        z=np.load(f'{O}/rog/sfm/{k}.npz');F[k]=(z['b'].astype('f8'),z['d'].astype('f4'))
    return F[k]
fl=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=48))
def norm_e(x1,x2):
    A=np.c_[x2[:,0,None]*x1,x2[:,1,None]*x1,x2[:,2,None]*x1];_,V=np.linalg.eigh(A.T@A);E=V[:,0].reshape(3,3);U,S,Vt=np.linalg.svd(E);return U@np.diag([1,1,0])@Vt
def erro(E,x1,x2):
    Ex1=x1@E.T;Etx2=x2@E;num=np.abs((x2*Ex1).sum(1));return np.maximum(num/np.maximum(np.linalg.norm(Ex1,axis=1),1e-9),num/np.maximum(np.linalg.norm(Etx2,axis=1),1e-9))
def Ry(t):
    c,s=math.cos(t),math.sin(t);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def hough(x1,x2):
    "melhor giro e direção horizontal"
    best=(0,0,0)
    for yaw in range(0,360):
        n=np.cross(x1@Ry(math.radians(yaw)).T,x2);fi=np.degrees(np.arctan2(-n[:,0],n[:,2]))%180;h=np.bincount((fi/1.5).astype(int)%120,minlength=120);h=h+np.roll(h,1);k=int(h.argmax())
        if h[k]>best[0]:best=(int(h[k]),yaw,(k-.0)*1.5)
    return best
def pose3(x1,x2,yaw,rng,it=400):
    "deslocamento livre (entre níveis) com giro dado"
    n=np.cross(x1@Ry(math.radians(yaw)).T,x2);nn=np.linalg.norm(n,axis=1);n=n/np.maximum(nn[:,None],1e-9);best=0;bq=None
    for _ in range(it):
        a,b=rng.integers(len(n),size=2);t=np.cross(n[a],n[b]);m=np.linalg.norm(t)
        if m<1e-3:continue
        q=np.abs(n@(t/m))<math.sin(math.radians(.4));k=int(q.sum())
        if k>best:best,bq=k,q
    return best,bq
TH=math.radians(.3);rng=np.random.default_rng(0);res={};t0=time.time();indir=f'{O}/rog/sfm/casados2';os.makedirs(indir,exist_ok=True)
def C(k):
    h=math.radians(inv[k]['head'][0]);return np.array([[math.cos(h),-math.sin(h),0],[0,0,-1],[math.sin(h),math.cos(h),0]])
for n,(a,b) in enumerate(pares):
    xa,da=carrega(a);xb,db=carrega(b);m=fl.knnMatch(da,db,k=2);c=[(p[0].queryIdx,p[0].trainIdx,p[0].distance) for p in m if len(p)==2 and p[0].distance<.85*p[1].distance]
    if len(c)<25:res[f'{a}|{b}']=dict(cand=len(c),inl=0);continue
    c=np.array(c);ia,ib=c[:,0].astype(int),c[:,1].astype(int);o=np.argsort(c[:,2]);_,u=np.unique(ib[o],return_index=True);keep=o[u];ia,ib=ia[keep],ib[keep];x1,x2=xa[ia],xb[ib]
    mesmo=L[a]==L[b]
    if mesmo:
        vot,yaw,fi=hough(x1,x2);f=math.radians(fi+.75);t=np.array([math.cos(f),0,math.sin(f)]);nv=np.cross(x1@Ry(math.radians(yaw)).T,x2);nv/=np.maximum(np.linalg.norm(nv,axis=1,keepdims=True),1e-9);q0=np.abs(nv@t)<math.sin(math.radians(1.2))
    else:
        Rp=C(b)@C(a).T;y0=int(round(math.degrees(math.atan2(Rp[0,2],Rp[0,0]))));bb=(0,None,0)
        for yaw in range(y0-60,y0+61,1):
            k,q=pose3(x1,x2,yaw,rng,150)
            if k>bb[0]:bb=(k,q,yaw)
        vot,q0,yaw=bb
    if vot<15 or q0 is None or q0.sum()<12:res[f'{a}|{b}']=dict(cand=len(x1),inl=int(vot));continue
    # refino: giro fixo → geral, com limiar justo
    E=norm_e(x1[q0],x2[q0]);q=erro(E,x1,x2)<TH
    for _ in range(3):
        if q.sum()<10:break
        E=norm_e(x1[q],x2[q]);q=erro(E,x1,x2)<TH
    if q.sum()<12:res[f'{a}|{b}']=dict(cand=len(x1),inl=int(q.sum()));continue
    U,_,Vt=np.linalg.svd(E);W=np.array([[0,-1,0],[1,0,0],[0,0,1.]]);cs=[]
    for Rr in (U@W@Vt,U@W.T@Vt):
        if np.linalg.det(Rr)<0:Rr=-Rr
        for t in (U[:,2],-U[:,2]):
            y1=x1[q];y2=x2[q];Ry1=y1@Rr.T;c12=(Ry1*y2).sum(1);den=1-c12**2+1e-9;tr=(Ry1*t).sum(1);t2=(y2*t).sum(1);l1=(t2*c12-tr)/den;l2=(t2-tr*c12)/den;cs.append((int(((l1>0)&(l2>0)).sum()),Rr,t))
    ok,Rr,t=max(cs,key=lambda z:z[0])
    res[f'{a}|{b}']=dict(cand=len(x1),inl=int(q.sum()),frente=ok,votos=int(vot),R=Rr.tolist(),t=t.tolist())
    np.savez_compressed(f'{indir}/{n}.npz',ia=ia[q],ib=ib[q],a=a,b=b)
    if n%20==0:
        print(n,'t',int(time.time()-t0),'s',a[-6:],b[-6:],'cand',len(x1),'inl',int(q.sum()),flush=True);json.dump(res,open(f'{O}/rog/sfm/pares.json','w'))
    if len(F)>14:
        for k in list(F)[:6]:
            if k not in (a,b):F.pop(k)
json.dump(res,open(f'{O}/rog/sfm/pares.json','w'));print('fim',flush=True)
