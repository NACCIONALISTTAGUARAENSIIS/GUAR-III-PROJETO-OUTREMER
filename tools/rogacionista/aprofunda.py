# Aberturas novas entre dois GLB: raios (esferas com pose e extras) que em B vão mais fundo que em A (t_B > t_A + LIM) ou
# que acertavam em A e não acertam em B. Pega o que classifica_cor.py não pega: uma fresta que mostra, mais atrás, uma face
# da mesma cor (etapa 3, parte 2: a parede da portaria encurtada 8 cm abriu frestas acima do peitoril, cor igual dos dois lados).
# Agrupa pelo ponto atingido em A (células de 0,1 m) e imprime, por grupo, raios, pontos de vista, profundidade a mais e onde B bate.
# Uso: aprofunda.py A.glb B.glb ["u,v,z;..." extras] [LIM em m, padrão 0,05] [grupos a listar]
# Todo grupo listado tem de ser explicado: peça que saiu ou encolheu de propósito (diga qual) ou abertura a fechar.
import sys,numpy as np,open3d as o3d,geo,collections
from cena_glb import cena
A,B=sys.argv[1],sys.argv[2];EX=[tuple(map(float,p.split(','))) for p in sys.argv[3].split(';') if p.strip()] if len(sys.argv)>3 else []
LIM=float(sys.argv[4]) if len(sys.argv)>4 else .05
RES=.5;nx,ny=int(360/RES),int(180/RES);az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
pts=[('esfera %d'%e,)+tuple(geo.pose(e)) for e in geo.esferas_com_pose()]+[('extra (%g; %g; %g)'%p,p[0],p[1],geo.AX,p[2]) for p in EX]
(scA,CA,TA),(scB,CB,TB)=cena(A),cena(B)
G=collections.defaultdict(lambda:[0,set(),[],[]]);tot=0
for nome,u,v,h,z in pts:
    D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');R=o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1))
    ta=scA.cast_rays(R)['t_hit'].numpy();tb=scB.cast_rays(R)['t_hit'].numpy()
    m=np.isfinite(ta)&((~np.isfinite(tb))|(tb>ta+LIM))
    if not m.any():continue
    tot+=int(m.sum());PA=np.array([u,v,z])+D[m]*ta[m,None];tbm=np.where(np.isfinite(tb[m]),tb[m],np.inf);PB=np.array([u,v,z])+D[m]*np.where(np.isfinite(tbm),tbm,0)[:,None]
    for pa,pb,dt in zip(PA,PB,tbm-ta[m]):
        k=tuple(np.round(pa/.1).astype(int));g=G[k];g[0]+=1;g[1].add(nome.split(' (')[0]);g[2].append(dt);g[3].append(pb if np.isfinite(dt) else None)
print('raios que aprofundam mais de %.2f m: %d em %d células de 0,1 m'%(LIM,tot,len(G)))
# junta células vizinhas (mesmo componente) para ler por lugar
ks=list(G);idx={k:i for i,k in enumerate(ks)};pai=list(range(len(ks)))
def acha(i):
    while pai[i]!=i:pai[i]=pai[pai[i]];i=pai[i]
    return i
for k in ks:
    for d in ((1,0,0),(0,1,0),(0,0,1)):
        q=(k[0]+d[0],k[1]+d[1],k[2]+d[2])
        if q in idx:pai[acha(idx[k])]=acha(idx[q])
C=collections.defaultdict(list)
for k in ks:C[acha(idx[k])].append(k)
L=[]
for c,kk in C.items():
    n=sum(G[k][0] for k in kk);P=np.array(kk)*.1;dts=np.concatenate([G[k][2] for k in kk]);pv=set().union(*[G[k][1] for k in kk])
    pbs=[p for k in kk for p in G[k][3] if p is not None];fin=dts[np.isfinite(dts)]
    L.append((n,P,fin,len(dts)-len(fin),pv,np.array(pbs) if pbs else None))
for n,P,fin,ninf,pv,pbs in sorted(L,key=lambda x:-x[0])[:int(sys.argv[5]) if len(sys.argv)>5 else 40]:
    s='%6d raios  A em u %.1f..%.1f v %.1f..%.1f z %.1f..%.1f'%(n,P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max())
    if len(fin):s+='  a mais: mediana %.2f m (máx %.2f)'%(np.median(fin),fin.max())
    if ninf:s+='  %d sem acerto em B'%ninf
    if pbs is not None:s+='  B em u %.2f..%.2f v %.2f..%.2f'%(pbs[:,0].min(),pbs[:,0].max(),pbs[:,1].min(),pbs[:,1].max())
    print(s,' ',', '.join(sorted(pv,key=lambda x:(len(x),x))[:6])+(' …' if len(pv)>6 else ''))
