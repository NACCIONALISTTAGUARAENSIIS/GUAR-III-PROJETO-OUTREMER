# Classifica as mudanças de cor entre dois GLB (mesmo raio, mesma distância ±0,5 m, |Δcor| > 0,02):
#  E  = em A o raio caía num empate (face coplanar de outra cor a ±2 mm, método do empates.py) e B mostra a outra cor: empate resolvido
#  E? = empate em A, mas B mostra uma terceira cor
#  N  = sem empate em A. Esses são reclassificados pelo que se vê DE CIMA no ponto que B atinge (raio vertical, de 5 cm acima):
#     P = em A, de cima, a cor já era a de B: a planta não mudou, a diferença oblíqua vem da altura (pedaço a 1-4 mm que baixou,
#         paralaxe) ou da face lateral de 2-4 mm da caixa fina que saiu
#     T = em A, de cima, há empate: resolvido
#     R = em A, de cima, outra cor sem empate: a planta mudou de fato (listados, para justificar um a um)
#     L = (antes dos outros) em A o raio batia na face lateral, quase vertical, de uma caixa fina rente ao chão (2-4 mm)
#     D = R em que o ponto atingido andou 3 mm ou mais (o chão baixou e o raio rasante foi mais longe)
#     W = R ou D em que, em B, o raio bate numa face vertical rente ao chão (base de parede ou objeto agora à vista)
# Pontos de vista: as esferas com pose e os extras (centros de cômodo). Comparação de duas rodadas do gerador (ESTADO, regra 9).
# Uso: classifica_cor.py A.glb B.glb "u,v,z;..."
import sys,numpy as np,open3d as o3d,geo,collections
from cena_glb import cena,monta
A,B=sys.argv[1],sys.argv[2];EX=[tuple(map(float,p.split(','))) for p in sys.argv[3].split(';') if p.strip()] if len(sys.argv)>3 else []
RES=.5;nx,ny=int(360/RES),int(180/RES);az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
pts=[('esfera %d'%e,)+tuple(geo.pose(e)) for e in geo.esferas_com_pose()]+[('extra (%g; %g; %g)'%p,p[0],p[1],geo.AX,p[2]) for p in EX]
(scA,CA,TA),(scB,CB,TB)=cena(A),cena(B)
nA=np.cross(TA[:,1]-TA[:,0],TA[:,2]-TA[:,0]);nA/=np.maximum(np.linalg.norm(nA,axis=1),1e-12)[:,None]
O=[];D=[];T0=[];G0=[];CBh=[];K=[];IB=[]
for k,(nome,u,v,h,z) in enumerate(pts):
    Dk=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');R=o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(Dk),1)),Dk],1))
    ra=scA.cast_rays(R);rb=scB.cast_rays(R);ta=ra['t_hit'].numpy();tb=rb['t_hit'].numpy();ia=ra['primitive_ids'].numpy().astype(np.int64);ib=rb['primitive_ids'].numpy().astype(np.int64)
    ok=np.isfinite(ta)&np.isfinite(tb)&(np.abs(ta-tb)<=.5);ok[ok]&=np.abs(CA[ia[ok]]-CB[ib[ok]]).max(1)>.02
    O.append(np.tile([u,v,z],(ok.sum(),1)));D.append(Dk[ok]);T0.append(ta[ok]);G0.append(ia[ok]);CBh.append(CB[ib[ok]]);IB.append(ib[ok]);K.append(np.full(ok.sum(),k))
O=np.concatenate(O).astype('f4');D=np.concatenate(D);T0=np.concatenate(T0);G0=np.concatenate(G0);CBh=np.concatenate(CBh);K=np.concatenate(K);IB=np.concatenate(IB);nB=np.cross(TB[:,1]-TB[:,0],TB[:,2]-TB[:,0]);nB/=np.maximum(np.linalg.norm(nB,axis=1),1e-12)[:,None]
_,cid=np.unique(np.round(CA,3),axis=0,return_inverse=True);cid=cid.ravel();hc=cid[G0];outro=np.full(len(T0),-1)
for c in np.unique(hc):
    j=np.where(hc==c)[0];cor=CA[np.where(cid==c)[0][0]];fora=np.where(np.abs(CA-cor).max(1)>.02)[0]
    r=monta(TA[fora]).cast_rays(o3d.core.Tensor(np.concatenate([O[j],D[j]],1)));t1=r['t_hit'].numpy();m=np.abs(t1-T0[j])<=.002
    o_=np.full(len(j),-1);o_[m]=fora[r['primitive_ids'].numpy()[m].astype(np.int64)];m[m]=np.abs((nA[G0[j[m]]]*nA[o_[m]]).sum(1))>.999;outro[j[m]]=o_[m]
P=O+D*T0[:,None];cl=np.where(outro<0,'N',np.where(np.abs(CA[np.maximum(outro,0)]-CBh).max(1)<=.02,'E','E?'))
print('total',len(T0),dict(collections.Counter(cl.tolist())))
if len(T0)==0:sys.exit()  # 10/12/2026: nenhuma mudança de cor; antes quebrava no concatenate abaixo
f=lambda c:tuple(round(float(x),2) for x in c)
# ponto atingido em B (mesma direção)
tb_=[];
for i0 in range(0,len(T0),200000):
    r=scB.cast_rays(o3d.core.Tensor(np.concatenate([O[i0:i0+200000],D[i0:i0+200000]],1)));tb_.append(r['t_hit'].numpy())
PB=O+D*np.concatenate(tb_)[:,None]
n_=np.where(cl=='N')[0];Q=PB[n_].copy();Q[:,2]+=.05;Dd=np.tile(np.array([0,0,-1.],'f4'),(len(n_),1))
r=scA.cast_rays(o3d.core.Tensor(np.concatenate([Q.astype('f4'),Dd],1)));tv=r['t_hit'].numpy();iv=r['primitive_ids'].numpy().astype(np.int64);okv=np.isfinite(tv)
CAt=np.zeros((len(n_),3),'f4');CAt[okv]=CA[iv[okv]];sub=np.full(len(n_),'R',dtype=object)
sub[okv&(np.abs(CAt-CBh[n_]).max(1)<=.02)]='P'
_,cid2=np.unique(np.round(CA,3),axis=0,return_inverse=True);cid2=cid2.ravel()
for c in np.unique(cid2[iv[okv]]):
    j=np.where(okv&(cid2[np.where(okv,iv,0)]==c)&(sub=='R'))[0]
    if not len(j):continue
    cor=CA[np.where(cid2==c)[0][0]];fora=np.where(np.abs(CA-cor).max(1)>.02)[0]
    rr=monta(TA[fora]).cast_rays(o3d.core.Tensor(np.concatenate([Q[j].astype('f4'),Dd[j]],1)));m=np.abs(rr['t_hit'].numpy()-tv[j])<=.002;sub[j[m]]='T'
lat=(np.abs(nA[G0[n_]][:,2])<.1)&(np.abs((O+D*T0[:,None])[n_][:,2])<.02)&(sub!='P');sub[lat]='L'  # L: em A o raio batia na face lateral (2-4 mm) de uma caixa fina que virou revestimento
dd=np.linalg.norm((O+D*T0[:,None])[n_]-PB[n_],axis=1);sub[(sub=='R')&(dd>=.003)]='D'  # D: o ponto atingido mudou de lugar (o chão baixou 1 a 11 mm e o raio rasante foi mais longe, ou bateu na base agora descoberta de uma parede ou objeto)
sub[np.isin(sub,['R','D'])&(np.abs(nB[IB[n_]][:,2])<.1)&(PB[n_][:,2]<.025)]='W'  # W: em B o raio bate numa face vertical rente ao chão (base de parede ou de objeto que o piso, ao baixar, deixou à vista)
cl=cl.astype(object);cl[n_]=sub
print('N reclassificados:',dict(collections.Counter(sub.tolist())))
for c_ in ('E?','R','D','W','L','P'):
    G=collections.defaultdict(list)
    for i in np.where(cl==c_)[0]:
        zb='chão' if abs(P[i,2])<.02 else ('z %.1f'%P[i,2]);G[(pts[K[i]][0],f(CA[G0[i]]),f(CBh[i]),zb)].append(i) if c_ not in ('P','L','D','W') else G[('todas',f(CA[G0[i]]),f(CBh[i]),zb)].append(i)
    print(f'--- {c_}: {sum(len(v) for v in G.values())} raios em {len(G)} grupos')
    for key,L in sorted(G.items(),key=lambda kv:-len(kv[1]))[:60]:
        Pi=P[L];print(f'  {len(L):6} {key[0]:22} {key[1]} -> {key[2]}  {key[3]}  u {Pi[:,0].min():.2f}..{Pi[:,0].max():.2f} v {Pi[:,1].min():.2f}..{Pi[:,1].max():.2f} z {Pi[:,2].min():.3f}..{Pi[:,2].max():.3f}')
