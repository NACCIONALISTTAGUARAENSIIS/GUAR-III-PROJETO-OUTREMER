# Equivalência visível entre dois GLB do modelo: lança os mesmos raios equirretangulares nos dois, a partir das esferas
# (poses de geo.pose) e de pontos extras, e conta os raios cujo resultado muda: distância (|Δt| > TOL_T) ou cor do triângulo
# atingido (maior diferença de canal > TOL_C). Diferente de equivalencia.py (malha por malha, exige os mesmos triângulos),
# aqui só importa o que se vê: serve para refatorações que trocam faces escondidas (ex.: duas paredes sobrepostas por uma).
# Carregamento do GLB igual ao de sobrepoe_raios.py e auditoria.py (instâncias, cores; sem vidro nem telas).
# Os raios cobrem a esfera inteira (el de −89,9 a 89,9), sem inclinação (as duas cenas veem os mesmos raios, então a
# inclinação da foto não muda a comparação).
# Uso: compara_visivel.py antes.glb depois.glb [--res 0.25] [--esferas 0,1,...|todas] [--extra u,v,z;u,v,z...] [--img pasta]
#   --res: graus por raio (padrão 0,25°: 1440 × 720 raios por ponto de vista)
#   --extra: pontos de vista além das esferas (ex.: centro de cômodos sem foto)
#   --img: grava, para cada ponto com diferença, uma imagem equirretangular com os raios diferentes em magenta
# Empate coplanar: raio com a mesma distância nos dois e cor diferente, em que cada modelo tem, nessa distância (±TOL_T), uma
# face com a cor que o outro mostrou. Teste: cena só com os triângulos daquela cor (±TOL_C) e o mesmo raio; se acertar na mesma
# distância, a face existe ali. (list_intersections do Open3D 0.20 devolve só uma de duas faces exatamente coplanares, por isso
# não serve.) São faces coplanares de cores diferentes que já existiam (z-fighting):
# qual delas o raio devolve depende da ordem dos triângulos, que muda quando se acrescenta qualquer peça. Contam à parte e não
# fazem a saída falhar; os pontos de vista com empates também são listados (defeito pré-existente a corrigir).
# Imprime, por ponto de vista com diferença, a fração de raios, os grupos (componentes conexos) com az/el e a caixa (u,v,z)
# dos pontos atingidos antes e depois. Sai com código 1 se houver diferença.
import sys,json,struct,math,os,numpy as np
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
import open3d as o3d
from scipy import ndimage as ni
A_GLB,B_GLB=sys.argv[1],sys.argv[2];arg=sys.argv[3:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
RES=float(opc('--res','0.25'));ESF=opc('--esferas','todas');EXTRA=opc('--extra','');IMG=opc('--img','')
TOL_T,TOL_C=.002,.02
FL={'fotos':(.55,.5,.5),'piso_bege':(.7,.62,.5),'piso_granilite':(.45,.4,.33),'piso_ceramica':(.68,.66,.62),'piso_lajota30':(.8,.76,.68),'piso_mez':(.6,.52,.4),'piso_pastilha':(.75,.75,.8),'piso_sala':(.62,.56,.5)}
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
(SA,CA,TA),(SB,CB,TB)=cena(A_GLB),cena(B_GLB)
_sub={}
def tem_cor(qual,cor,o,D,t0):
    "para cada raio: o modelo qual ('A'/'B') tem face com a cor cor a até TOL_T da distância t0?"
    k=(qual,)+tuple(np.round(cor,3))
    if k not in _sub:
        if len(_sub)>=200:_sub.clear()  # 23/12/2026: sem limite, dois modelos muito diferentes acumulavam centenas de cenas e o Embree caía (falha de segmentação)
        CC,TT=(CA,TA) if qual=='A' else (CB,TB);sel=np.abs(CC-cor).max(1)<=TOL_C;T_=TT[sel]
        sc=o3d.t.geometry.RaycastingScene()
        if len(T_):sc.add_triangles(o3d.core.Tensor(T_.reshape(-1,3)),o3d.core.Tensor(np.arange(len(T_)*3,dtype=np.uint32).reshape(-1,3)))
        _sub[k]=sc
    R=np.concatenate([np.tile(np.asarray(o,'f4'),(len(D),1)),D.astype('f4')],1);t=_sub[k].cast_rays(o3d.core.Tensor(R))['t_hit'].numpy()
    return np.abs(t-t0)<=TOL_T
nx,ny=int(round(360/RES)),int(round(180/RES));az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9)
AZ,EL=np.meshgrid(az,el);ar,er=np.radians(AZ),np.radians(EL);D0=np.stack([np.cos(er)*np.cos(ar),np.cos(er)*np.sin(ar),np.sin(er)],-1).reshape(-1,3)
def raios(sc,CC,o,D):
    R=np.concatenate([np.tile(np.asarray(o,'f4'),(len(D),1)),D.astype('f4')],1);h=sc.cast_rays(o3d.core.Tensor(R))
    t=h['t_hit'].numpy();p=h['primitive_ids'].numpy().astype(np.int64);v=np.isfinite(t);c=np.zeros((len(t),3),'f4');c[v]=CC[p[v]];t=np.where(v,t,np.inf);return t,c
pts=[]
if ESF!='nenhuma':
    for e in (geo.esferas_com_pose() if ESF=='todas' else [int(x) for x in ESF.split(',')]):
        u,v,h,z=geo.pose(e);pts.append((f'esfera {e}',(u,v,z),h))
for k,s in enumerate([s for s in EXTRA.split(';') if s.strip()]):
    u,v,z=map(float,s.split(','));pts.append((f'extra {k} ({u:g}; {v:g}; {z:g})',(u,v,z),geo.AX))  # rumo = AX: az 0 aponta para +u
total=0;dif_pts=0;emp_pts=[]
for nome,o,h in pts:
    th=np.radians(AZ-geo.AX+h).ravel();D=np.stack([np.cos(er).ravel()*np.cos(th),np.cos(er).ravel()*np.sin(th),np.sin(er).ravel()],-1)
    ta,ca=raios(SA,CA,o,D);tb,cb=raios(SB,CB,o,D)
    fa,fb=np.isfinite(ta),np.isfinite(tb);dt=np.full(len(ta),np.inf);dt[fa&fb]=np.abs(ta[fa&fb]-tb[fa&fb]);dt[~fa&~fb]=0.  # um acerta e o outro não: inf
    m=(dt>TOL_T)|(np.abs(ca-cb).max(1)>TOL_C);total+=1
    so_cor=np.where(m&(dt<=TOL_T))[0]
    if len(so_cor):  # empate coplanar?
        emp=np.zeros(len(so_cor),bool);chave=np.round(np.concatenate([ca[so_cor],cb[so_cor]],1),3)
        for ch in np.unique(chave,axis=0):  # agrupa por par de cores (poucos)
            g=np.where((chave==ch).all(1))[0];j=so_cor[g]
            emp[g]=tem_cor('A',ch[3:],o,D[j],ta[j])&tem_cor('B',ch[:3],o,D[j],tb[j])
        if emp.any():emp_pts.append((nome,int(emp.sum())));m[so_cor[emp]]=False
    if not m.any():continue
    dif_pts+=1;M=m.reshape(ny,nx);lab,n=ni.label(M);sz=ni.sum(M,lab,range(1,n+1))
    print(f'{nome}: {m.sum()} raios diferentes ({m.mean()*100:.3f}%), {n} grupo(s)')
    o_=np.asarray(o)
    for g in np.argsort(-sz)[:6]:
        sel=(lab==g+1).ravel();Pa=o_+D[sel]*np.where(np.isfinite(ta[sel]),ta[sel],0)[:,None];Pb=o_+D[sel]*np.where(np.isfinite(tb[sel]),tb[sel],0)[:,None]
        ia=np.isfinite(ta[sel]);ib=np.isfinite(tb[sel])
        cx=lambda P,ok:('—' if not ok.any() else f'u {P[ok,0].min():.2f}..{P[ok,0].max():.2f} v {P[ok,1].min():.2f}..{P[ok,1].max():.2f} z {P[ok,2].min():.2f}..{P[ok,2].max():.2f}')
        dmax=np.nanmax(np.where(np.isfinite(dt[sel]),dt[sel],np.nan)) if np.isfinite(dt[sel]).any() else float('inf')
        print(f'   grupo {int(sz[g])} raios, az {AZ.ravel()[sel].min():.1f}..{AZ.ravel()[sel].max():.1f}, el {EL.ravel()[sel].min():.1f}..{EL.ravel()[sel].max():.1f}; |Δt| máx {dmax:.3f} m; antes: {cx(Pa,ia)}; depois: {cx(Pb,ib)}')
    if IMG:
        import cv2;os.makedirs(IMG,exist_ok=True);im=(np.clip(cb.reshape(ny,nx,3)[...,::-1],0,1)*255).astype(np.uint8);im[M]=(255,0,255)
        cv2.imwrite(os.path.join(IMG,nome.replace(' ','_').replace(';','').replace('(','').replace(')','')+'.png'),im)
if emp_pts:print('\nempates coplanares (faces coplanares de cores diferentes nos dois modelos; não contam): '+', '.join(f'{n} {k}' for n,k in emp_pts))
print(f'\n{dif_pts} de {total} pontos de vista com diferença (tolerâncias: |Δt| {TOL_T} m, cor {TOL_C})')
sys.exit(1 if dif_pts else 0)
