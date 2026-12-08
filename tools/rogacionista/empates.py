# z-fighting visível no modelo (08/12/2026): faces coplanares de cores diferentes no ponto que a câmera vê. Os materiais do GLB
# são de dupla face (doubleSided) e o visualizador também força T.DoubleSide, então duas faces no mesmo plano com cores diferentes
# piscam no navegador. Método: a mesma cena montada três vezes (triângulos em ordem direta, invertida e embaralhada); o Embree
# devolve, num empate exato, uma face que depende da ordem; um raio com a mesma distância (±2 mm) e cor diferente (> 0,02 num
# canal) em alguma das ordens é um empate visível. Pode deixar de ver um empate (as três ordens podem escolher a mesma face), não
# inventa nenhum. Faces coplanares escondidas (fundo de uma caixa apoiada no piso) não aparecem, porque o raio não chega nelas.
# Agrupa por plano (eixo da normal e coordenada do ponto atingido, em cm) e par de cores (lineares, como no GLB), com um exemplo
# (ponto de vista e ponto atingido em u, v, z) para achar as peças no código.
# Carregamento do GLB copiado de compara_visivel.py (o mesmo de sobrepoe_raios.py e auditoria.py: instâncias e cores; sem vidro
# nem telas).
# Uso: empates.py modelo.glb [--res 0.5] [--extra "u,v,z;u,v,z"]   (sai com código 1 se houver empate visível)
import sys,json,struct,math,collections,numpy as np
import geo
import open3d as o3d
GLB=sys.argv[1];arg=sys.argv[2:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
RES=float(opc('--res','0.5'));EXTRA=opc('--extra','');TOL_T,TOL_C=.002,.02
FL={'fotos':(.55,.5,.5),'piso_bege':(.7,.62,.5),'piso_granilite':(.45,.4,.33),'piso_ceramica':(.68,.66,.62),'piso_mez':(.6,.52,.4),'piso_pastilha':(.75,.75,.8),'piso_sala':(.62,.56,.5)}
def cena(glb):
    b=open(glb,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
    def ac(i,tp):
        x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']]
        return np.frombuffer(bn,tp,x['count']*c,v.get('byteOffset',0)+x.get('byteOffset',0)).reshape(-1,c)
    def uvz(V):E,Z,N=V[:,0],V[:,1],-V[:,2];U,V_=geo.en_para_uv(E,N);return np.stack([U,V_,Z],1)  # inversa de geo.W3
    PV=[];PC=[]
    for no,m in zip(J['nodes'],J['meshes']):
        pr=m['primitives'][0]
        if m['name']=='vidro' or m['name'].startswith('tela_'):continue
        V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();T=V[I].reshape(-1,3,3)
        if 'COLOR_0' in pr['attributes']:C=ac(pr['attributes']['COLOR_0'],'f4');Cf=C[I].reshape(-1,3,C.shape[1]).mean(1)[:,:3]
        else:Cf=np.tile(np.array(FL.get(m['name'],(.5,.5,.5))),(len(T),1))
        if 'extensions' in no:
            ex=no['extensions']['EXT_mesh_gpu_instancing']['attributes'];Tr=ac(ex['TRANSLATION'],'f4');Ro=ac(ex['ROTATION'],'f4');L=[]
            for t_,r_ in zip(Tr,Ro):
                th=2*math.atan2(r_[1],r_[3]);c,s=math.cos(th),math.sin(th);X=T[...,0]*c+T[...,2]*s;Zz=-T[...,0]*s+T[...,2]*c;L.append(np.stack([X+t_[0],T[...,1]+t_[1],Zz+t_[2]],-1))
            T=np.concatenate(L);Cf=np.tile(Cf,(len(Tr),1))
        PV.append(uvz(T.reshape(-1,3)).reshape(-1,3,3));PC.append(Cf)
    TT=np.concatenate(PV).astype('f4');CC=np.concatenate(PC).astype('f4')
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(TT.reshape(-1,3)),o3d.core.Tensor(np.arange(len(TT)*3,dtype=np.uint32).reshape(-1,3)))
    return sc,CC,TT
_,CC,TT=cena(GLB)
def monta(T):
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(T.reshape(-1,3)),o3d.core.Tensor(np.arange(len(T)*3,dtype=np.uint32).reshape(-1,3)));return sc
p=np.random.default_rng(1).permutation(len(TT));ii=np.arange(len(TT))
ordens=[(monta(TT),ii),(monta(np.ascontiguousarray(TT[::-1])),ii[::-1]),(monta(np.ascontiguousarray(TT[p])),p)]
nrm=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nrm/=np.maximum(np.linalg.norm(nrm,axis=1),1e-12)[:,None]
nx,ny=int(round(360/RES)),int(round(180/RES));az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
pts=[(f'esfera {e}',geo.pose(e)) for e in geo.esferas_com_pose()]
for s in [s for s in EXTRA.split(';') if s.strip()]:
    u,v,z=map(float,s.split(','));pts.append((f'extra ({u:g}; {v:g}; {z:g})',(u,v,geo.AX,z)))
G=collections.Counter();por_pt={};ex={}
for nome,(u,v,h,z) in pts:
    D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');R=o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1))
    hs=[]
    for sc,ix in ordens:
        r=sc.cast_rays(R);t=r['t_hit'].numpy();pi=r['primitive_ids'].numpy().astype(np.int64);ok=np.isfinite(t);g=np.full(len(t),-1);g[ok]=ix[pi[ok]];hs.append((t,g))
    t0,g0=hs[0];emp=np.zeros(len(t0),bool);outro=np.full(len(t0),-1)
    for t1,g1 in hs[1:]:
        m=(g0>=0)&(g1>=0);m[m]=np.abs(t0[m]-t1[m])<=TOL_T;m[m]=np.abs(CC[g0[m]]-CC[g1[m]]).max(1)>TOL_C
        novo=m&~emp;outro[novo]=g1[novo];emp|=m
    if not emp.any():continue
    por_pt[nome]=int(emp.sum())
    P=np.array([u,v,z])+D[emp]*t0[emp][:,None];gi=g0[emp];gj=outro[emp];ax=np.abs(nrm[gi]).argmax(1)
    for a_,P_,i,j in zip(ax,P,gi,gj):
        k=('uvz'[a_],round(float(P_[a_]),2))+tuple(sorted([tuple(np.round(CC[i],3).tolist()),tuple(np.round(CC[j],3).tolist())]));G[k]+=1
        if k not in ex:ex[k]=(nome,[round(float(x),2) for x in P_])
tot=nx*ny
print(f'{len(por_pt)} de {len(pts)} pontos de vista com empate visível; {sum(por_pt.values())} raios ({RES}° por raio, {tot} raios por ponto)')
print(', '.join(f'{k} {n} ({100*n/tot:.2f}%)' for k,n in sorted(por_pt.items(),key=lambda x:-x[1])))
print('\nplano (eixo, coordenada) e par de cores lineares: raios; exemplo (ponto de vista, ponto atingido u, v, z)')
for k,n in G.most_common():print(f'  {k[0]} = {k[1]:g}  {k[2]} × {k[3]}: {n}; {ex[k][0]} em {ex[k][1]}')
sys.exit(1 if por_pt else 0)
