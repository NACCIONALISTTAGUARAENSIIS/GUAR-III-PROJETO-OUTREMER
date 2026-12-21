# Peças que atravessam outras à vista (20/12/2026). O empates.py acha faces coplanares, o frestas.py acha vãos cercados de peças;
# nenhum acha uma peça que passa por dentro de outra (um corrimão que fura uma rampa, uma viga que sai do outro lado de uma parede).
# Critério: os triângulos A e B se cruzam (cada um tem vértices dos dois lados do plano do outro, a mais de EPS, e o trecho comum
# na reta de interseção passa de 5 mm), e A é VISTO DOS DOIS LADOS do plano de B, a 2 cm da linha de corte, de algum ponto de vista
# (raio que chega ao ponto sem bater antes em nada). Uma peça só encostada ou embutida (pé de pilar dentro da laje) não passa: o
# lado de dentro fica escondido. Os pares vêm da base de origem (base_origem.py: cada triângulo com a linha do gerador).
# Uso: atravessa.py base.npz modelo.glb pontos.txt [saida.txt]   (pontos.txt: "u,v,z;u,v,z;..." ou um por linha)
import sys,pickle,collections,numpy as np,open3d as o3d
from cena_glb import cena
B=np.load(sys.argv[1]);P=B['P'].astype(np.float64);C=B['C'];OR=pickle.load(open(sys.argv[1]+'.orig.pkl','rb'))
L0=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read().split('\n')
PTS=np.array([[float(x) for x in s.split(',')] for s in open(sys.argv[3]).read().replace('\n',';').split(';') if s.strip()])
EPS=.002;CEL=.3;N=len(P)
def topo(o):
    t=[x for x in o if x[0]=='<module>'];return t[0][1] if t else o[-1][1]
TOP=np.array([topo(o) for o in OR]);CH={};CID=np.array([CH.setdefault(o,len(CH)) for o in OR])
# corrida = triângulos consecutivos da mesma cadeia (a mesma chamada ou o mesmo laço): não se cruzam entre si de propósito
RUN=np.cumsum(np.r_[1,(CID[1:]!=CID[:-1]).astype(int)])
lo=P.min(1);hi=P.max(1);i0=np.floor(lo/CEL).astype(np.int64);i1=np.floor(hi/CEL).astype(np.int64);nc=np.prod(i1-i0+1,1)
GR=nc>3000;print('triângulos',N,'grandes (mais de 3000 células)',GR.sum())
# pares por grade (triângulos comuns)
idx=np.where(~GR)[0];ent_t=[];ent_c=[]
for t in idx:
    a,b=i0[t],i1[t];g=np.stack(np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1),np.arange(a[2],b[2]+1),indexing='ij'),-1).reshape(-1,3)
    ent_c.append(g);ent_t.append(np.full(len(g),t))
ent_c=np.concatenate(ent_c);ent_t=np.concatenate(ent_t);key=(ent_c[:,0]*1000003+ent_c[:,1])*1000033+ent_c[:,2];o=np.argsort(key,kind='stable');key=key[o];ent_t=ent_t[o]
cut=np.r_[0,np.where(np.diff(key))[0]+1,len(key)];pares=set()
PA=[];PB=[]
for s,e in zip(cut[:-1],cut[1:]):
    if e-s<2:continue
    tt=ent_t[s:e];a,b=np.triu_indices(len(tt),1);PA.append(tt[a]);PB.append(tt[b])
PA=np.concatenate(PA);PB=np.concatenate(PB)
pp=np.unique(np.stack([np.minimum(PA,PB),np.maximum(PA,PB)],1),axis=0)
# grandes contra todos, por caixa envolvente
gr=np.where(GR)[0];L=[pp]
for t in gr:
    ok=np.all(lo<=hi[t]+EPS,1)&np.all(hi>=lo[t]-EPS,1);ok[t]=False;j=np.where(ok)[0];L.append(np.stack([np.minimum(j,t),np.maximum(j,t)],1))
pp=np.unique(np.concatenate(L),axis=0);pp=pp[RUN[pp[:,0]]!=RUN[pp[:,1]]];print('pares candidatos',len(pp))
def nrm(T):n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1);return n/np.maximum(l,1e-12)[:,None],l
def corte(T,n,d):
    "pontos onde as arestas de T cruzam o plano (n, d): dois por triângulo (os que atravessam)"
    D=np.einsum('kij,kj->ki',T,n)+d[:,None];out=np.full((len(T),2,3),np.nan);c=np.zeros(len(T),int)
    for a,b in ((0,1),(1,2),(2,0)):
        s=(D[:,a]*D[:,b]<0);f=np.where(s,D[:,a]/np.where(s,D[:,a]-D[:,b],1),0);p=T[:,a]+(T[:,b]-T[:,a])*f[:,None]
        for k in (0,1):
            w=s&(c==k);out[w,k]=p[w]
        c+=s
    return out,c,D
RES=[]
for s in range(0,len(pp),400000):
    q=pp[s:s+400000];A=P[q[:,0]];Bt=P[q[:,1]];nA,lA=nrm(A);nB,lB=nrm(Bt);ok=(lA>1e-9)&(lB>1e-9)
    dA=-np.einsum('ij,ij->i',nA,A[:,0]);dB=-np.einsum('ij,ij->i',nB,Bt[:,0])
    sA,cA,DA=corte(A,nB,dB);sB,cB,DB=corte(Bt,nA,dA)
    ok&=(DA.max(1)>EPS)&(DA.min(1)<-EPS)&(DB.max(1)>EPS)&(DB.min(1)<-EPS)&(cA==2)&(cB==2)
    Dl=np.cross(nA,nB);ln=np.linalg.norm(Dl,axis=1);ok&=ln>.02;Dl=Dl/np.maximum(ln,1e-12)[:,None]
    ta=np.einsum('kij,kj->ki',np.nan_to_num(sA),Dl);tb=np.einsum('kij,kj->ki',np.nan_to_num(sB),Dl)
    a0,a1=ta.min(1),ta.max(1);b0,b1=tb.min(1),tb.max(1);t0=np.maximum(a0,b0);t1=np.minimum(a1,b1);ok&=(t1-t0)>.005
    w=np.where(ok)[0]
    if not len(w):continue
    base=np.nan_to_num(sA[w,0]);bt=ta[w,0]
    p0=base+Dl[w]*(t0[w]-bt)[:,None];p1=base+Dl[w]*(t1[w]-bt)[:,None]
    RES.append(np.c_[q[w],p0,p1,nA[w],nB[w]])
R=np.concatenate(RES) if RES else np.zeros((0,14));print('pares que se cruzam',len(R))
# grupos: (linha de A, linha de B) ordenadas e célula de 0,25 m do meio do corte
mid=(R[:,2:5]+R[:,5:8])/2;ia=R[:,0].astype(int);ib=R[:,1].astype(int)
gk=collections.defaultdict(list)
for k in range(len(R)):
    la,lb=TOP[ia[k]],TOP[ib[k]];c=tuple(np.floor(mid[k]/.25).astype(int));gk[(min(la,lb),max(la,lb),c)].append(k)
print('grupos',len(gk))
# visibilidade
sc,_,_=cena(sys.argv[2])
def visto(Q):
    "para cada ponto, quantos pontos de vista o veem (raio chega a menos de 4 mm dele) e o mais próximo deles (índice em PTS)"
    n=np.zeros(len(Q),int);mp=np.full(len(Q),-1);md=np.full(len(Q),1e9)
    for iv,v in enumerate(PTS):
        d=Q-v;l=np.linalg.norm(d,axis=1);d=d/l[:,None];r=sc.cast_rays(o3d.core.Tensor(np.c_[np.tile(v,(len(Q),1)),d].astype('f4')));t=r['t_hit'].numpy()
        ok=(np.abs(t-l)<.004);n+=ok;w=ok&(l<md);mp[w]=iv;md[w]=l[w]
    return n,mp
def lados(T,nT,nX,m,dseg):
    "dois pontos em T, um de cada lado do plano de normal nX, a 2 cm da linha de corte (que passa por m na direção dseg)"
    w=np.cross(nT,dseg);w/=np.maximum(np.linalg.norm(w,axis=1),1e-12)[:,None];w*=np.sign(np.einsum('ij,ij->i',w,nX))[:,None]
    return m+.02*w,m-.02*w
reps=[];chaves=list(gk)
for kk in chaves:
    ks=gk[kk];L_=np.linalg.norm(R[ks,5:8]-R[ks,2:5],axis=1);reps.append(ks[int(np.argmax(L_))])
reps=np.array(reps);m=mid[reps];dseg=R[reps,5:8]-R[reps,2:5];dseg/=np.linalg.norm(dseg,axis=1)[:,None]
nA=R[reps,8:11];nB=R[reps,11:14]
qa1,qa2=lados(None,nA,nB,m,dseg);qb1,qb2=lados(None,nB,nA,m,dseg)
def dentro(T,Q):
    v0=T[:,1]-T[:,0];v1=T[:,2]-T[:,0];v2=Q-T[:,0];d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1)
    den=d00*d11-d01*d01;b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den;return (b>=-1e-6)&(c>=-1e-6)&(b+c<=1+1e-6)
TA=P[ia[reps]];TB=P[ib[reps]]
okA=dentro(TA,qa1)&dentro(TA,qa2);okB=dentro(TB,qb1)&dentro(TB,qb2)
print('vendo',len(reps),'grupos de',len(PTS),'pontos de vista')
(va1,pa1),(va2,pa2),(vb1,pb1),(vb2,pb2)=visto(qa1),visto(qa2),visto(qb1),visto(qb2)
va1[~okA]=0;va2[~okA]=0;vb1[~okB]=0;vb2[~okB]=0
fura=np.maximum(np.minimum(va1,va2),np.minimum(vb1,vb2))
import json
J=[]
for j in np.argsort(-fura):
    if fura[j]==0:break
    a_,b_=int(ia[reps[j]]),int(ib[reps[j]]);ladoA=min(va1[j],va2[j])>=min(vb1[j],vb2[j])
    q1,q2,p1,p2=(qa1[j],qa2[j],pa1[j],pa2[j]) if ladoA else (qb1[j],qb2[j],pb1[j],pb2[j])
    J.append(dict(vistos=int(fura[j]),m=m[j].round(3).tolist(),la=int(TOP[a_]),lb=int(TOP[b_]),fura='A' if ladoA else 'B',q1=q1.round(3).tolist(),q2=q2.round(3).tolist(),
                  v1=PTS[p1].round(2).tolist(),v2=PTS[p2].round(2).tolist(),pares=len(gk[chaves[j]]),ca=np.round(C[a_]**(1/2.2),2).tolist(),cb=np.round(C[b_]**(1/2.2),2).tolist()))
json.dump(J,open((sys.argv[4] if len(sys.argv)>4 else 'atravessa')+'.json','w'))
out=open(sys.argv[4],'w') if len(sys.argv)>4 else sys.stdout
o=np.argsort(-fura);n_=0
for j in o:
    if fura[j]==0:break
    n_+=1;kk=chaves[j];a,b=ia[reps[j]],ib[reps[j]]
    quem='A fura B' if min(va1[j],va2[j])>=min(vb1[j],vb2[j]) else 'B fura A'
    print(f'{n_:4d} vistos {fura[j]:4d} (A {va1[j]}/{va2[j]}, B {vb1[j]}/{vb2[j]}) {quem} em ({m[j][0]:.2f}; {m[j][1]:.2f}; {m[j][2]:.2f}) pares {len(gk[kk])}',file=out)
    print(f'      A L{TOP[a]} cor {np.round(C[a]**(1/2.2),2)} {[x for x in OR[a] if x[0] not in ("tri","quad")][:3]}: {L0[TOP[a]-1].strip()[:120]}',file=out)
    print(f'      B L{TOP[b]} cor {np.round(C[b]**(1/2.2),2)} {[x for x in OR[b] if x[0] not in ("tri","quad")][:3]}: {L0[TOP[b]-1].strip()[:120]}',file=out)
print('grupos com peça vista dos dois lados do corte:',n_,'de',len(reps))
