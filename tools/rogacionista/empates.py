# z-fighting visível no modelo (08/12/2026): faces coplanares de cores diferentes no ponto que a câmera vê. Os materiais do GLB
# são de dupla face (doubleSided) e o visualizador também força T.DoubleSide, então duas faces no mesmo plano com cores diferentes
# piscam no navegador. Método (refeito em 08/12/2026): para cada raio, a primeira face na cena inteira; depois, para cada cor
# atingida, a mesma cena sem os triângulos dessa cor (±0,02 por canal), e os raios que tinham batido nela são lançados de novo: se
# acertam outra face paralela (|cos| > 0,999) na mesma distância (±2 mm), há ali uma face coplanar de outra cor, um empate visível. Não depende da ordem dos
# triângulos. Até 08/12/2026 o método era a cena em três ordens (direta, invertida, embaralhada), comparando a face devolvida; ele
# podia deixar de ver empates, e deixou: no modelo do passo 1 do modelo celular as três ordens escolheram a mesma face na laje dupla
# de z = 3,2 do corredor oeste (166 846 raios num modelo, nenhum no seguinte, com as duas faces ainda lá). Faces coplanares
# escondidas (fundo de uma caixa apoiada no piso) não aparecem, porque o raio não chega nelas.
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
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(np.ascontiguousarray(T).reshape(-1,3)),o3d.core.Tensor(np.arange(len(T)*3,dtype=np.uint32).reshape(-1,3)));return sc
nrm=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nrm/=np.maximum(np.linalg.norm(nrm,axis=1),1e-12)[:,None]
nx,ny=int(round(360/RES)),int(round(180/RES));az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
pts=[(f'esfera {e}',geo.pose(e)) for e in geo.esferas_com_pose()]
for s in [s for s in EXTRA.split(';') if s.strip()]:
    u,v,z=map(float,s.split(','));pts.append((f'extra ({u:g}; {v:g}; {z:g})',(u,v,geo.AX,z)))
# 1) primeira face de cada raio, na cena inteira
sc0=monta(TT);Os=[];Ds=[];Ts=[];Gs=[];Ks=[]
for k,(nome,(u,v,h,z)) in enumerate(pts):
    D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');r=sc0.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(np.array([u,v,z],'f4'),(len(D),1)),D],1)))
    t=r['t_hit'].numpy();ok=np.isfinite(t);Ds.append(D[ok]);Ts.append(t[ok]);Gs.append(r['primitive_ids'].numpy()[ok].astype(np.int64));Ks.append(np.full(ok.sum(),k,np.int32))
del sc0
D=np.concatenate(Ds);T0=np.concatenate(Ts);G0=np.concatenate(Gs);K=np.concatenate(Ks);del Ds,Ts,Gs,Ks
O_=np.array([[u,v,z] for _,(u,v,h,z) in pts],'f4')
# 2) para cada cor atingida: a mesma cena sem os triângulos dessa cor (±TOL_C); se o raio acerta outra face na mesma distância
#    (±TOL_T), há ali uma face coplanar de outra cor: empate, qualquer que seja a ordem dos triângulos
_,cid=np.unique(np.round(CC,3),axis=0,return_inverse=True);cid=cid.ravel();hc=cid[G0];ordem=np.argsort(hc,kind='stable');lim=np.searchsorted(hc[ordem],np.arange(cid.max()+2))
emp=np.zeros(len(T0),bool);outro=np.full(len(T0),-1)
for c in np.unique(hc):
    j=ordem[lim[c]:lim[c+1]];cor=CC[np.where(cid==c)[0][0]];fora=np.where(np.abs(CC-cor).max(1)>TOL_C)[0]
    r=monta(TT[fora]).cast_rays(o3d.core.Tensor(np.concatenate([O_[K[j]],D[j]],1)))
    t1=r['t_hit'].numpy();m=np.abs(t1-T0[j])<=TOL_T;o_=np.full(len(j),-1);o_[m]=fora[r['primitive_ids'].numpy()[m].astype(np.int64)]
    m[m]=np.abs((nrm[G0[j[m]]]*nrm[o_[m]]).sum(1))>.999  # paralela: exclui o raio que passa rente à quina de duas faces
    emp[j[m]]=True;outro[j[m]]=o_[m]
G=collections.Counter(K[emp].tolist());por_pt={pts[k][0]:n for k,n in G.items()};G=collections.Counter();ex={}
e=np.where(emp)[0];P=O_[K[e]]+D[e]*T0[e][:,None];gi=G0[e];gj=outro[e];ax=np.abs(nrm[gi]).argmax(1)
for a_,P_,i,j,k in zip(ax,P,gi,gj,K[e]):
    q=('uvz'[a_],round(float(P_[a_]),2))+tuple(sorted([tuple(np.round(CC[i],3).tolist()),tuple(np.round(CC[j],3).tolist())]));G[q]+=1
    if q not in ex:ex[q]=(pts[k][0],[round(float(x),2) for x in P_])
tot=nx*ny
print(f'{len(por_pt)} de {len(pts)} pontos de vista com empate visível; {sum(por_pt.values())} raios ({RES}° por raio, {tot} raios por ponto)')
print(', '.join(f'{k} {n} ({100*n/tot:.2f}%)' for k,n in sorted(por_pt.items(),key=lambda x:-x[1])))
print('\nplano (eixo, coordenada) e par de cores lineares: raios; exemplo (ponto de vista, ponto atingido u, v, z)')
for k,n in G.most_common():print(f'  {k[0]} = {k[1]:g}  {k[2]} × {k[3]}: {n}; {ex[k][0]} em {ex[k][1]}')
sys.exit(1 if por_pt else 0)
