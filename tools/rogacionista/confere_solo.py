# Conferência do chão (revestimentos, regra 9 do ESTADO, etapa 3). Roda o gerador instrumentado (cada triângulo com a linha de
# origem) e, para cada nível do mosaico (z desenhado), lista:
#  1) degrau sem face na borda: vértice de triângulo de fora do mosaico a menos de DIST (2 cm) da borda da área coberta, com z na
#     faixa do nível (± SOLO_DZ) mas diferente do desenhado (> 0,2 mm). Conta faces voltadas para cima (pisos, rampas) com qualquer
#     dz e as demais só com a base acima do chão (base abaixo fica enterrada). Aponta frestas por onde o raio rasante passa;
#  2) objeto flutuando: triângulo de fora do mosaico cujo vértice mais baixo fica 0,2 mm a SOLO_DZ acima do chão desenhado, sobre
#     área coberta (cilindro inclinado aparece com metade da base acima: conferir a peça, não o triângulo);
#  3) face coplanar: triângulo de fora do mosaico voltado para cima no plano do nível (todos os vértices a < 0,2 mm) e sobre o
#     mosaico (empate certo, visível ou não das esferas), com raio vertical do alto até o centro: "coberto" se a primeira face
#     estiver acima de 1 mm (base de sólido com a ordem dos vértices invertida), "À VISTA" se não.
# Uso (da raiz do repositório): confere_solo.py O saida pecas.csv   (como modelo_patio.py; CACHE=arquivo.pkl reaproveita a rodada)
import sys,os,inspect,pickle,collections,numpy as np
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
from shapely import union_all,points,distance,contains_xy,polygons
import open3d as o3d
DIST=float(os.environ.get('DIST','.02'))
L_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modelo_patio.py'),encoding='utf-8').read().split('\n')
def _pilha():return tuple(f.lineno for f in inspect.stack()[2:9] if f.filename.endswith('modelo_patio.py'))[:4]
a_='for q in T_:k=len(TV);';i_=[i for i,l in enumerate(L_) if a_ in l];assert len(i_)==1,'tri() mudou no gerador';L_[i_[0]]=L_[i_[0]].replace(a_,'for q in T_:ORIG.append(_PILHA());k=len(TV);')  # 23/12/2026: uma origem por triângulo GRAVADO, não por chamada: tri() corta na divisa do prédio e a lista ficava curta
L_[0]='ORIG=[];'+L_[0]
d0=L_.index('def desenha_solo():')+1;d1=d0
while d1<len(L_) and (L_[d1].startswith((' ','#')) or not L_[d1].strip()):d1+=1
CACHE=os.environ.get('CACHE')
if CACHE and os.path.exists(CACHE):TV,ORIG,FEITO,NIV,DZ=pickle.load(open(CACHE,'rb'))
else:
    sys.argv=['modelo_patio.py']+sys.argv[1:4];g={'__name__':'__main__','_PILHA':_pilha}
    exec(compile('\n'.join(L_),'modelo_patio.py','exec'),g)
    TV=np.array(g['TV']);ORIG=g['ORIG'];FEITO=g['SOLO_FEITO'];NIV=g['SOLO_NIV'];DZ=g['SOLO_DZ']
    if CACHE:pickle.dump((TV,ORIG,FEITO,NIV,DZ),open(CACHE,'wb'))
E,Z,N=TV[:,0],TV[:,1],-TV[:,2];U,V=geo.en_para_uv(E,N);P=np.stack([U,V,Z],1).reshape(-1,3,3)
assert len(P)==len(ORIG),(len(P),len(ORIG))
fora=np.array([not (o and d0<=o[0]<=d1) for o in ORIG]);nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);cima=nn[:,2]>1e-12
cimaR=nn[:,2]>.1*np.linalg.norm(nn,axis=1);zmin=P[:,:,2].min(1)
print('mosaico: linhas',d0,'a',d1,'de modelo_patio.py;',int((~fora).sum()),'triângulos de',len(ORIG),'; níveis (registrados → desenhado):',', '.join(f'{a:.4f}..{b:.4f} → {c:.4f}' for a,b,c in NIV))
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(P.reshape(-1,3).astype('f4')),o3d.core.Tensor(np.arange(len(P)*3,dtype=np.uint32).reshape(-1,3)))
R1=collections.defaultdict(lambda:[0,set(),[]]);R2=collections.defaultdict(lambda:[0,set(),[]]);R3=[]
def ex(r,q,dz):
    r[0]+=1;r[1].add(round(float(dz),4))
    if len(r[2])<2:r[2].append(tuple(round(float(x),3) for x in q))
for a,b,zn in NIV:
    M=union_all([p for _,z,p in FEITO if a-1e-9<=z<=b+1e-9]);Ub=M.boundary
    Q=P[fora].reshape(-1,3);idx=np.repeat(np.where(fora)[0],3)
    m=(Q[:,2]>a-DZ)&(Q[:,2]<b+DZ)&(np.abs(Q[:,2]-zn)>2e-4)&(cimaR[idx]|(Q[:,2]>zn))
    if m.any():
        k=distance(points(Q[m][:,:2]),Ub)<DIST
        for q,i in zip(Q[m][k],idx[m][k]):ex(R1[(round(zn,4),ORIG[i],'cima' if cimaR[i] else 'lado')],q,q[2]-zn)
    k=np.where(fora&(zmin-zn>2e-4)&(zmin-zn<=DZ))[0]
    if len(k):
        lo=P[k,:,2].argmin(1);q=P[k,lo];den=contains_xy(M.buffer(-.002),q[:,0],q[:,1])
        for i,qq in zip(k[den],q[den]):ex(R2[(round(zn,4),ORIG[i])],qq,qq[2]-zn)
    k=np.where(fora&cima&(np.abs(P[:,:,2]-zn).max(1)<2e-4))[0];G=collections.defaultdict(list)
    for i in k:G[ORIG[i]].append(i)
    for o,L in G.items():
        T=union_all(polygons(P[L][:,:,:2]));ar=T.intersection(M).area
        if ar<=1e-6:continue
        c=P[L].mean(1);r=sc.cast_rays(o3d.core.Tensor(np.concatenate([c[:,:2],np.full((len(L),1),zn+20.),np.tile([0,0,-1.],(len(L),1))],1).astype('f4')))
        vis=int(((zn+20-r['t_hit'].numpy())<=zn+.001).sum());R3.append((zn,o,len(L),ar,vis,T.bounds))
print(f'\n1) degrau sem face na borda do mosaico: {len(R1)} grupos (nível, origem, tipo): vértices, dz, exemplos')
for (zn,o,t),(c,dz,e) in sorted(R1.items(),key=lambda kv:(kv[0][0],-kv[1][0])):print(f'   nível {zn:<7} {t} linhas {o}  {c:5} vértices  dz {sorted(dz)[:5]}  ex {e}')
print(f'\n2) objeto acima do chão desenhado: {len(R2)} grupos (nível, origem): triângulos, dz, exemplos')
for (zn,o),(c,dz,e) in sorted(R2.items(),key=lambda kv:(kv[0][0],-kv[1][0])):print(f'   nível {zn:<7} linhas {o}  {c:5} tri  dz {sorted(dz)[:5]}  ex {e}')
print(f'\n3) face de fora do mosaico no plano dele e sobre ele: {len(R3)} grupos; À VISTA = centro visto de cima')
for zn,o,n_,ar,vis,b in R3:print(f'   nível {zn:<7} linhas {o}  {n_} tri, {ar:.3f} m² sobre o mosaico, u {b[0]:.2f}..{b[2]:.2f} v {b[1]:.2f}..{b[3]:.2f}: '+(f'{vis} À VISTA' if vis else 'coberto'))
sys.exit(1 if any(r[4] for r in R3) else 0)
