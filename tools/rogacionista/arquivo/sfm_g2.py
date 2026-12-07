# Rumos globais por consenso, posições por direções + Google, depois ajuste de feixes (bundle adjustment) nas direções dos pontos.
import json,math,sys,glob,collections,numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
O=sys.argv[1];inv=json.load(open(f'{O}/rog/inventario.json'));ids=list(inv);ix={k:i for i,k in enumerate(ids)};N=len(ids)
cat={c['id']:c for c in json.load(open(f'{O}/rog/catalogo.json'))}
la0=np.mean([v['lat'] for v in inv.values()]);lo0=np.mean([v['lon'] for v in inv.values()]);kx=111320*math.cos(math.radians(la0));ky=110600
G=np.array([[(inv[k]['lon']-lo0)*kx,(inv[k]['lat']-la0)*ky] for k in ids]);LV=np.array([inv[k]['level'][1] for k in ids]);hg=np.array([inv[k]['head'][0] for k in ids],float)
def C(h):
    h=math.radians(h);return np.array([[math.cos(h),-math.sin(h),0],[0,0,-1],[math.sin(h),math.cos(h),0]])
wrap=lambda d:(d+180)%360-180
E=[];rej=0
for n,v in json.load(open(f'{O}/rog/sfm/pares.json')).items():
    if 'R' not in v or v['inl']<15:continue
    a,b=n.split('|');R=np.array(v['R']);psi=math.degrees(math.atan2(R[0,2],R[0,0]));psg=wrap(hg[ix[a]]-hg[ix[b]])
    if abs(wrap(psi-psg))>60:rej+=1;continue
    E.append(dict(a=ix[a],b=ix[b],R=R,t=np.array(v['t']),inl=v['inl'],psi=psi))
print('arestas',len(E),'rejeitadas por giro incoerente (simetria)',rej,'entre níveis',sum(LV[e['a']]!=LV[e['b']] for e in E))
Fm={v['id']:v for v in json.load(open(f'{O}/rog/esferas_f.json'))}
hm=np.array([wrap(hg[i]-Fm[ids[i]]['delta']) for i in range(N)]);cm=np.array([Fm[ids[i]]['conf'] for i in range(N)])
h=hg.copy();WG=.3;WM=2.;w=np.ones(len(E))
for it in range(60):
    A=np.zeros((N,N));y=np.zeros(N)
    for e,wi in zip(E,w):
        q=wi*math.sqrt(e['inl']);r=wrap(h[e['b']]-h[e['a']]+e['psi']);A[e['a'],e['a']]+=q;A[e['b'],e['b']]+=q;A[e['a'],e['b']]-=q;A[e['b'],e['a']]-=q;y[e['a']]+=q*r;y[e['b']]-=q*r
    for i in range(N):
        A[i,i]+=WG;y[i]-=WG*wrap(h[i]-hg[i])
        if cm[i]:
            r=((h[i]-hm[i]+45)%90)-45
            if abs(r)<12:A[i,i]+=WM;y[i]-=WM*r
    h=h+np.clip(np.linalg.solve(A+1e-6*np.eye(N),y),-10,10)
    res=np.array([abs(wrap(h[e['b']]-h[e['a']]+e['psi'])) for e in E]);w=1/(1+(res/3)**2)
boas=res<5;print('arestas coerentes (<5°):',int(boas.sum()),'de',len(E));dif=np.array([wrap(h[i]-hg[i]) for i in range(N)])
print('rumo final − Google: |d|<5°',int((abs(dif)<5).sum()),' 5–15°',int(((abs(dif)>=5)&(abs(dif)<15)).sum()),' 15–30°',int(((abs(dif)>=15)&(abs(dif)<30)).sum()),' ≥30°',int((abs(dif)>=30).sum()))
apoio=np.zeros(N,int)
for e,b in zip(E,boas):
    if b:apoio[e['a']]+=1;apoio[e['b']]+=1
print('esferas sem aresta coerente:',int((apoio==0).sum()),[cat[ids[i]]['i'] for i in np.flatnonzero(apoio==0)])
# teste independente: só SIFT (sem paredes) contra correção das paredes
h2=hg.copy();w2=np.ones(len(E))
for it in range(40):
    A=np.zeros((N,N));y=np.zeros(N)
    for e,wi in zip(E,w2):
        q=wi*math.sqrt(e['inl']);r=wrap(h2[e['b']]-h2[e['a']]+e['psi']);A[e['a'],e['a']]+=q;A[e['b'],e['b']]+=q;A[e['a'],e['b']]-=q;A[e['b'],e['a']]-=q;y[e['a']]+=q*r;y[e['b']]-=q*r
    for i in range(N):
        A[i,i]+=WG;y[i]-=WG*wrap(h2[i]-hg[i])
    h2=h2+np.clip(np.linalg.solve(A+1e-6*np.eye(N),y),-10,10);res2=np.array([abs(wrap(h2[e['b']]-h2[e['a']]+e['psi'])) for e in E]);w2=1/(1+(res2/3)**2)
ds=np.array([wrap(h2[i]-hg[i]) for i in range(N)]);dm=np.array([wrap(hm[i]-hg[i]) for i in range(N)]);s=(apoio>=2)&cm&(np.abs(dm)>=3)
print('TESTE sem paredes: esferas com apoio ≥2 e correção de parede ≥3°:',int(s.sum()),'; concordam (|ΔSIFT−Δparede|<6°, mod 90):',int((np.abs(((ds-dm)[s]+45)%90-45)<6).sum()))
for i in np.argsort(-abs(dif))[:12]:print('  ',cat[ids[i]]['i'],cat[ids[i]]['amb'],'N',LV[i],'final',round(float(dif[i]),1),'só SIFT',round(float(ds[i]),1),'parede',round(float(dm[i]),1),'apoio',int(apoio[i]))
# posições: direções das arestas boas + Google fraco
Rw=[C(h[i]) for i in range(N)];EE=[e for e,b in zip(E,boas) if b]
h_final=h.copy()
def dirw(e):
    d=Rw[e['b']].T@e['t'];return d/np.linalg.norm(d)  # p_a−p_b ∝ d (com sinal)
p=np.c_[G,LV*3.2];w=np.ones(len(EE));LAM=.03
for it in range(25):
    A=[];y=[]
    for e,wi in zip(EE,w):
        d=dirw(e);Q=np.eye(3)-np.outer(d,d);row=np.zeros((3,3*N));row[:,3*e['a']:3*e['a']+3]=Q;row[:,3*e['b']:3*e['b']+3]=-Q;A.append(row*wi*math.sqrt(e['inl']));y.append(np.zeros(3))
    pri=np.zeros((3*N,3*N));pri[np.arange(3*N),np.arange(3*N)]=LAM*np.tile([1,1,.3],N);A.append(pri);y.append(np.tile([0,0,0],N)*0+pri@np.c_[G,LV*3.2].ravel())
    A=np.vstack(A);y=np.concatenate(y);p=np.linalg.lstsq(A,y,rcond=None)[0].reshape(-1,3)
    ang=[]
    for e in EE:
        d=dirw(e);dd=p[e['a']]-p[e['b']];n_=np.linalg.norm(dd)+1e-9;ang.append(math.degrees(math.acos(np.clip(d@dd/n_,-1,1))))
    ang=np.array(ang);w=1/(1+(ang/8)**2)
print('direções: erro mediano',round(float(np.median(ang)),1),'°; p90',round(float(np.percentile(ang,90)),1))
# trilhas
F={k:np.load(f'{O}/rog/sfm/{k}.npz')['b'].astype('f8') for k in ids}
pai={}
def fd(x):
    pai.setdefault(x,x)
    while pai[x]!=x:pai[x]=pai[pai[x]];x=pai[x]
    return x
pok=set((e['a'],e['b']) for e in EE)
for f in glob.glob(f'{O}/rog/sfm/casados2/*.npz'):
    z=np.load(f);a,b=ix[str(z['a'])],ix[str(z['b'])]
    if (a,b) not in pok:continue
    for i,j in zip(z['ia'].tolist(),z['ib'].tolist()):
        A,B=fd((a,i)),fd((b,j))
        if A!=B:pai[A]=B
tr=collections.defaultdict(list)
for x in list(pai):tr[fd(x)].append(x)
trilhas=[]
for t in tr.values():
    d={}
    bad=False
    for s,i in t:
        if s in d:bad=True
        d[s]=i
    if not bad and 2<=len(d)<=12:trilhas.append(sorted(d.items()))
print('trilhas',len(trilhas),'observações',sum(len(t) for t in trilhas))
def tri(t,p,Rw):
    A=np.zeros((3,3));b=np.zeros(3)
    for s,i in t:
        d=Rw[s].T@F[ids[s]][i];Q=np.eye(3)-np.outer(d,d);A+=Q;b+=Q@p[s]
    return np.linalg.solve(A+1e-9*np.eye(3),b)
X=np.array([tri(t,p,Rw) for t in trilhas])
# limpeza por erro e ângulo
def angerr(X,t,p,Rw):
    return [math.degrees(math.acos(np.clip((Rw[s].T@F[ids[s]][i])@((X-p[s])/np.linalg.norm(X-p[s])),-1,1))) for s,i in t]
kp=[]
for j,t in enumerate(trilhas):
    er=angerr(X[j],t,p,Rw)
    if max(er)<2 and np.linalg.norm(X[j]-p[t[0][0]])<40:kp.append(j)
trilhas=[trilhas[j] for j in kp];X=X[kp];print('após limpeza',len(trilhas))
# BA: por esfera 3 giros + 3 posição, com um prior fraco em Google para fixar escala e origem
obs=[(s,j,F[ids[s]][i]) for j,t in enumerate(trilhas) for s,i in t];S=np.array([o[0] for o in obs]);J=np.array([o[1] for o in obs]);B=np.array([o[2] for o in obs]);Nx=len(X)
def rodr(r):
    th=np.linalg.norm(r,axis=1,keepdims=True)+1e-12;k=r/th;c=np.cos(th)[...,None];s=np.sin(th)[...,None];K=np.zeros((len(r),3,3));K[:,0,1]=-k[:,2];K[:,0,2]=k[:,1];K[:,1,0]=k[:,2];K[:,1,2]=-k[:,0];K[:,2,0]=-k[:,1];K[:,2,1]=k[:,0];return np.eye(3)[None]+s*K+(1-c)*K@K
R0=np.array(Rw);P0=np.c_[G,LV*3.2];RES=lambda q:None
def f(q):
    r=q[:3*N].reshape(-1,3);pp=q[3*N:6*N].reshape(-1,3);Xx=q[6*N:].reshape(-1,3);RR=rodr(r)@R0;d=Xx[J]-pp[S];v=np.einsum('nij,nj->ni',RR[S],d);v/=np.linalg.norm(v,axis=1,keepdims=True);e=v-B;pri=(pp-P0)[:,:2].ravel()*.01;return np.r_[e.ravel()*57.3,pri]
n0=6*N+3*Nx;m=3*len(S)+2*N;Sp=lil_matrix((m,n0),dtype=int)
for o,(s,j) in enumerate(zip(S,J)):
    for k in range(3):
        Sp[3*o+k,3*s:3*s+3]=1;Sp[3*o+k,3*N+3*s:3*N+3*s+3]=1;Sp[3*o+k,6*N+3*j:6*N+3*j+3]=1
for i in range(N):
    Sp[3*len(S)+2*i,3*N+3*i]=1;Sp[3*len(S)+2*i+1,3*N+3*i+1]=1
q0=np.r_[np.zeros(3*N)+1e-6,p.ravel(),X.ravel()]
sol=least_squares(f,q0,jac_sparsity=Sp,loss='soft_l1',f_scale=.3,max_nfev=25,tr_solver='lsmr',verbose=0)
q=sol.x;r=q[:3*N].reshape(-1,3);pp=q[3*N:6*N].reshape(-1,3);Xx=q[6*N:].reshape(-1,3);RR=rodr(r)@R0
d=Xx[J]-pp[S];v=np.einsum('nij,nj->ni',RR[S],d);v/=np.linalg.norm(v,axis=1,keepdims=True);err=np.degrees(np.arccos(np.clip((v*B).sum(1),-1,1)))
print('BA: erro mediano',round(float(np.median(err)),3),'° p90',round(float(np.percentile(err,90)),3),'°; custo',round(sol.cost,1))
obs_s=np.bincount(S,minlength=N)
np.savez(f'{O}/rog/sfm/poses.npz',ids=np.array(ids),R=RR,p=pp,X=Xx,S=S,J=J,err=err,apoio=apoio,obs=obs_s,dif=dif,hg=hg,G=G,LV=LV)
print('obs por esfera: min',int(obs_s.min()),'mediana',int(np.median(obs_s)),'esferas <30:',int((obs_s<30).sum()))
# medidas: altura da câmera e diferença entre níveis (a escala vem das bases do Google)
Gp=np.c_[G];pH=pp[:,:2];m1=pH.mean(0);m2=G.mean(0);k=(((pH-m1)*(G-m2)).sum())/((pH-m1)**2).sum();e=np.linalg.norm(k*(pH-m1)+m2-G,axis=1);print('escala BA/Google',round(float(k),3),'; resíduo posição Google: mediana',round(float(np.median(e)),2),'m p90',round(float(np.percentile(e,90)),2),'máx',round(float(e.max()),2))
tilt=np.degrees(np.arccos(np.clip(-RR[:,1,2],-1,1)));print('inclinação da câmera: mediana',round(float(np.median(tilt)),2),'° p90',round(float(np.percentile(tilt,90)),2))
for n in (0,1):
    z=pp[LV==n,2];ob=obs_s[LV==n];print(f'nível {n}: z câmera mediana {np.median(z[ob>=15]):.2f} desvio {np.std(z[ob>=15]):.2f} (n={int((ob>=15).sum())})')
zh=[];
for i in range(N):
    idx=np.flatnonzero(S==i);Pt=Xx[J[idx]]-pp[i];hz=np.hypot(Pt[:,0],Pt[:,1]);s_=(Pt[:,2]<-.6)&(hz<9);
    if s_.sum()>=6:
        v=Pt[s_,2];hh,ed=np.histogram(v,bins=np.arange(-4,-.5,.04));pk=ed[hh.argmax()]+.02;near=np.abs(v-pk)<.08
        if near.sum()>=5:zh.append((i,-float(np.median(v[near])),int(near.sum())))
zh=np.array(zh)
if len(zh):print('altura da câmera (pontos triangulados no chão, escala Google): n',len(zh),'mediana',round(float(np.median(zh[:,1])),3),'p25',round(float(np.percentile(zh[:,1],25)),3),'p75',round(float(np.percentile(zh[:,1],75)),3),' com ≥10 pontos:',round(float(np.median(zh[zh[:,2]>=10,1])),3) if (zh[:,2]>=10).any() else '')
dz=[]
for e in EE:
    if LV[e['a']]!=LV[e['b']]:
        a,b=(e['a'],e['b']) if LV[e['a']]==1 else (e['b'],e['a']);dz.append((round(float(pp[a,2]-pp[b,2]),2),e['inl'],cat[ids[a]]['i'],cat[ids[b]]['i']))
print('Δz câmeras entre níveis por aresta:',dz)
np.savez(f'{O}/rog/sfm/poses.npz',ids=np.array(ids),R=RR,p=pp,X=Xx,S=S,J=J,err=err,apoio=apoio,obs=obs_s,dif=dif,hg=hg,G=G,LV=LV,hf=h_final,k=k)
