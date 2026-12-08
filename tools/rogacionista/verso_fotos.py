# Verso de foto: acusa superfície com foto ("imagem real recuada", painel "vista pela janela", janela da escada...) vista pelo lado
# de trás. O GLB é doubleSided e o visualizador força as duas faces, então quem olha por trás vê a foto espelhada.
# Entrada: o GLB e o superficies_foto.json que modelo_patio.py grava ao lado dele (uma entrada por superfície, na ordem dos quads
# da malha 'fotos', com 'frente' = normal do lado de onde a foto vale; None quando não se sabe, e essas ficam fora).
# Pontos de vista: as esferas (geo.pose), os --extra e uma grade sobre o terreno inteiro (u −30 a 50, v −50 a 60, a cada 3 m, em
# z 1,6, 4,5, 10 e 25 m). Ponto dentro de sólido não vê nada (o raio bate na face de dentro), então a grade não precisa de máscara.
# Alvos: grade de pontos sobre cada superfície (a cada 0,25 m, sem a borda de 2 cm). Para cada ponto de vista do lado de trás
# (produto escalar com 'frente' < 0), raio até o alvo; o verso está visível se o primeiro acerto (sem vidro nem telas, que são
# transparentes) é a própria malha 'fotos' na distância do alvo (±3 mm).
# Uso: verso_fotos.py modelo.glb superficies_foto.json [--extra u,v,z;u,v,z...]
# Imprime, por superfície com verso visível, quantos pares (ponto de vista, alvo) e os pontos de vista com mais alvos.
# Superfície sem lado conhecido (letreiros, murais) é acusada se for vista pelos dois lados. Sai com código 1 se houver algum.
import sys,json,struct,math,numpy as np
import geo
import open3d as o3d
GLB,JS=sys.argv[1],sys.argv[2];arg=sys.argv[3:]
EXTRA=arg[arg.index('--extra')+1] if '--extra' in arg else ''
def cena(glb):
    b=open(glb,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
    def ac(i,tp):
        x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']]
        return np.frombuffer(bn,tp,x['count']*c,v.get('byteOffset',0)+x.get('byteOffset',0)).reshape(-1,c)
    def uvz(V):E,Z,N=V[:,0],V[:,1],-V[:,2];U,V_=geo.en_para_uv(E,N);return np.stack([U,V_,Z],1)
    PV=[];NM=[];LOC=[]
    for no,m in zip(J['nodes'],J['meshes']):
        if m['name']=='vidro' or m['name'].startswith('tela_'):continue
        pr=m['primitives'][0];V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();T=V[I].reshape(-1,3,3)
        if 'extensions' in no:
            ex=no['extensions']['EXT_mesh_gpu_instancing']['attributes'];Tr=ac(ex['TRANSLATION'],'f4');Ro=ac(ex['ROTATION'],'f4');L=[]
            for t_,r_ in zip(Tr,Ro):
                th=2*math.atan2(r_[1],r_[3]);c,s=math.cos(th),math.sin(th);X=T[...,0]*c+T[...,2]*s;Zz=-T[...,0]*s+T[...,2]*c;L.append(np.stack([X+t_[0],T[...,1]+t_[1],Zz+t_[2]],-1))
            T=np.concatenate(L)
        PV.append(uvz(T.reshape(-1,3)).reshape(-1,3,3));NM+=[m['name']]*len(T);LOC+=list(range(len(T)))
    TT=np.concatenate(PV).astype('f4');sc=o3d.t.geometry.RaycastingScene()
    sc.add_triangles(o3d.core.Tensor(TT.reshape(-1,3)),o3d.core.Tensor(np.arange(len(TT)*3,dtype=np.uint32).reshape(-1,3)))
    return sc,np.array(NM),np.array(LOC)
sc,NM,LOC=cena(GLB);SFJ=json.load(open(JS))
eh_foto=NM=='fotos';quad=np.where(eh_foto,LOC//2,-1)
assert (quad.max()+1)==len(SFJ),('superficies_foto.json não corresponde à malha fotos',quad.max()+1,len(SFJ))
VP=[(f'esfera {e}',np.array([geo.pose(e)[i] for i in (0,1,3)])) for e in geo.esferas_com_pose()]
VP+=[(f'extra ({s})',np.array([float(x) for x in s.split(',')])) for s in EXTRA.split(';') if s.strip()]
for z in (1.6,4.5,10.,25.):
    for u in np.arange(-30.,50.01,3.):
        for v in np.arange(-50.,60.01,3.):VP.append((f'grade ({u:g}; {v:g}; {z:g})',np.array([u,v,z])))
PO=np.array([p for _,p in VP]);ruim=0;sem_frente=0;dois=[]
def vistos(k,T,fr):
    "pares (ponto de vista, alvo) do lado oposto a fr que veem a superfície k"
    iv,it=np.nonzero((PO[:,None,:]-T[None])@fr<0)
    if not len(iv):return iv
    O=PO[iv];D=T[it]-O;L=np.linalg.norm(D,axis=1);D/=L[:,None]
    h=sc.cast_rays(o3d.core.Tensor(np.concatenate([O,D],1).astype('f4')));t=h['t_hit'].numpy();p=h['primitive_ids'].numpy().astype(np.int64)
    ok=np.isfinite(t);ok[ok]=(np.abs(t[ok]-L[ok])<.003)&(quad[p[ok]]==k);return iv[ok]
for k,f in enumerate(SFJ):
    p0,ea,eb=(np.array(f[c]) for c in ('p0','ea','eb'));La,Lb=np.linalg.norm(ea),np.linalg.norm(eb)
    a_=np.linspace(.02/La,1-.02/La,max(2,int(La/.25)+1));b_=np.linspace(.02/Lb,1-.02/Lb,max(2,int(Lb/.25)+1))
    A,B=np.meshgrid(a_,b_);T=(p0+A.reshape(-1,1)*ea+B.reshape(-1,1)*eb)
    if f['frente'] is None:  # lado desconhecido: acusa se for vista pelos dois lados (um deles é o espelhado)
        sem_frente+=1;n_=np.cross(ea,eb);n_/=np.linalg.norm(n_);v1,v2=vistos(k,T,n_),vistos(k,T,-n_)
        if len(v1) and len(v2):dois.append(f"{f['nome']} ({len(v2)} e {len(v1)} pares)")
        continue
    iv=vistos(k,T,np.array(f['frente']))  # (ponto de vista, alvo) do lado de trás que acertam a foto
    if not len(iv):continue
    ruim+=1;import collections;c=collections.Counter(iv)
    print(f"{f['nome']} (quad {k}; de {np.round(p0,2).tolist()} a {np.round(p0+ea+eb,2).tolist()}): {len(iv)} pares, {len(c)} pontos de vista; maiores:",
          '; '.join(f'{VP[i][0]} {n}' for i,n in c.most_common(4)))
print(f'{len(SFJ)} superfícies com foto, {sem_frente} sem lado conhecido; {ruim} com verso visível de {len(VP)} pontos de vista')
print(f'sem lado conhecido e vistas pelos dois lados: {len(dois)}',*dois,sep='\n  ')
sys.exit(1 if ruim or dois else 0)
