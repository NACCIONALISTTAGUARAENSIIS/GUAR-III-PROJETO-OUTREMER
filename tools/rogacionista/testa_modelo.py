# Testes automáticos do modelo do piloto Rogacionista.
# 1) código anulado: comentário de fim de linha que engole código (qualquer chamada, atribuição, for ou if que o Python aceite depois de um ';')
# 2) peças soltas: voxeliza o GLB (0,15 m), junta voxels vizinhos e lista os grupos que não tocam o chão nem outra peça
# 3) lajes em balanço: placas horizontais (voxels com vazio 2 acima e 2 abaixo) acima de 1 m, de mais de 1 m²,
#    cujos pontos de apoio (encosto em parede, pilar, viga ou tirante) ficam todos numa linha só (desvio < 0,25 m
#    no eixo menor) enquanto a placa avança mais de 1 m para fora dessa linha. São candidatas: marquises e beirais são
#    balanços de verdade; lajes presas só pela borda numa parede, não.
# Uso: testa_modelo.py modelo.glb [voxel=0.15]. Sai com código 1 se achar código anulado.
import sys,json,struct,math,ast,io,tokenize,numpy as np
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
from scipy import ndimage as ni
GLB=sys.argv[1];VX=float(sys.argv[2]) if len(sys.argv)>2 else .15
falhas=0
import glob
def anulado(txt):
    "trechos de código dentro de comentários de fim de linha: cada parte entre ';' que o Python aceita como chamada, atribuição, for ou if. 24/12/2026: antes era uma lista fixa de funções, sem tel_rib, e um telhado de 37 x 8,5 m engolido por um comentário passou com 0"
    R=[]
    for t in tokenize.generate_tokens(io.StringIO(txt).readline):
        if t.type!=tokenize.COMMENT or not t.line[:t.start[1]].strip():continue
        for p in t.string.split(';')[1:]:
            p=p.split('  # ')[0].strip()
            try:n=ast.parse(p).body
            except (SyntaxError,ValueError):continue
            if any(isinstance(x,(ast.Assign,ast.AugAssign,ast.For,ast.If)) or isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) for x in n):R.append((t.start[0],p[:120]))
    return R
assert anulado("a(1);b(2)  # nota;tel_rib(1.,2.)\n") and anulado("a(1)  # nota;x=3\n") and not anulado("a(1);tel_rib(2)  # nota; a telha (v 1) fica; empatava\n")
for arq in ['tools/rogacionista/modelo_patio.py']+sorted(set(glob.glob('tools/rogacionista/*.py'))-set(glob.glob('tools/rogacionista/modelo_patio*.py'))):
    for n,p in anulado(open(arq).read()):print(f'CÓDIGO ANULADO {arq} linha {n}: {p}');falhas+=1
print('código anulado:',falhas)
g=open(GLB,'rb').read();jl=struct.unpack('<I',g[12:16])[0];J=json.loads(g[20:20+jl]);B=g[20+jl+8:]
ux,uy,vx,vy=geo.UX,geo.UY,geo.VX,geo.VY
def ac(i,t,n):
    X=J['accessors'][i];V=J['bufferViews'][X['bufferView']];return np.frombuffer(B,t,X['count']*n,V['byteOffset']).reshape(-1,n)
pts=[]
for m in J['meshes']:
    if m['name'] in('piso_aereo',):continue
    p=m['primitives'][0];P=ac(p['attributes']['POSITION'],'f4',3).astype('f8');I=ac(p['indices'],'u4',1).ravel();T=P[I].reshape(-1,3,3)
    U=T[...,0]*ux-T[...,2]*uy;V=T[...,0]*vx-T[...,2]*vy;Z=T[...,1];Q=np.stack([U,V,Z],-1)
    e=np.maximum(np.linalg.norm(Q[:,1]-Q[:,0],axis=1),np.maximum(np.linalg.norm(Q[:,2]-Q[:,1],axis=1),np.linalg.norm(Q[:,0]-Q[:,2],axis=1)))
    k=np.clip(np.ceil(e/(VX*.7)).astype(int),1,400)
    for kk in np.unique(k):
        sel=Q[k==kk];a,b=np.meshgrid(np.arange(kk+1),np.arange(kk+1));m_=(a+b)<=kk;a=a[m_]/kk;b=b[m_]/kk
        pts.append((sel[:,None,0]*(1-a-b)[None,:,None]+sel[:,None,1]*a[None,:,None]+sel[:,None,2]*b[None,:,None]).reshape(-1,3))
X=np.concatenate(pts);X=X[(X[:,2]>-.5)&(X[:,2]<20)]
lo=X.min(0);idx=np.floor((X-lo)/VX).astype(int);sh=idx.max(0)+1
vol=np.zeros(sh,bool);vol[idx[:,0],idx[:,1],idx[:,2]]=True
raw=vol.copy()
vol=ni.binary_dilation(vol,np.ones((3,3,3),bool))
lab,n=ni.label(vol,np.ones((3,3,3),bool))
chao=int(np.floor((0.05-lo[2])/VX))
ok=set(np.unique(lab[:,:,:max(chao,1)+1]))-{0}
print('grupos:',n,'apoiados no chão:',len(ok))
sl=ni.find_objects(lab);soltos=[]
for i,s in enumerate(sl,1):
    if i in ok or s is None:continue
    c=int((lab[s]==i).sum());b0=lo+np.array([s[0].start,s[1].start,s[2].start])*VX;b1=lo+np.array([s[0].stop,s[1].stop,s[2].stop])*VX
    soltos.append((c,b0,b1))
soltos.sort(key=lambda x:-x[0])
for c,b0,b1 in soltos[:40]:print(f'SOLTO {c:6d} voxels  u {b0[0]:7.2f}..{b1[0]:7.2f}  v {b0[1]:7.2f}..{b1[1]:7.2f}  z {b0[2]:5.2f}..{b1[2]:5.2f}')
print('grupos soltos:',len(soltos))
def sh(a,dk):
    b=np.zeros_like(a)
    if dk>0:b[:,:,:-dk]=a[:,:,dk:]
    else:b[:,:,-dk:]=a[:,:,:dk]
    return b
P=raw&~sh(raw,2)&~sh(raw,-2);P[:,:,:int(np.ceil((1.0-lo[2])/VX))]=False
apoio=P&ni.binary_dilation(raw&~P,np.ones((3,3,3),bool))
lp,nl=ni.label(P,np.ones((3,3,3),bool));bal=[]
for i,s_ in enumerate(ni.find_objects(lp),1):
    m=lp[s_]==i;c=m.sum()
    if c*VX*VX<1.0 or (s_[2].stop-s_[2].start)*VX>.6:continue  # só placas horizontais (escadas e rampas ficam de fora)
    q=np.argwhere(m)[:,:2]*VX;a=np.argwhere(apoio[s_]&m)[:,:2]*VX
    if len(a)<3:bal.append((c,s_,0,'sem apoio lateral'));continue
    mu=a.mean(0);w,V=np.linalg.eigh(np.cov((a-mu).T));mi=V[:,0]
    if math.sqrt(max(w[0],0))<.25:
        dd=(q-mu)@mi;av=max(dd.max(),-dd.min())
        if av>1.0:bal.append((c,s_,av,'apoio numa linha só'))
bal.sort(key=lambda x:-x[0])
for c,s_,av,t in bal:
    b0=lo+np.array([s_[0].start,s_[1].start,s_[2].start])*VX;b1=lo+np.array([s_[0].stop,s_[1].stop,s_[2].stop])*VX
    print(f'BALANÇO {c*VX*VX:6.1f} m²  avança {av:4.1f} m  u {b0[0]:7.2f}..{b1[0]:7.2f}  v {b0[1]:7.2f}..{b1[1]:7.2f}  z {b0[2]:5.2f}..{b1[2]:5.2f}  ({t})')
print('lajes em balanço (candidatas):',len(bal))
sys.exit(1 if falhas else 0)
