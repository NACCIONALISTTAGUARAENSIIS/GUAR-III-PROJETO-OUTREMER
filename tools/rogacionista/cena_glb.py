# Carregamento de um GLB do gerador para raios (open3d), em (u, v, z): triângulos e cor média por triângulo (linear, como no GLB),
# com as instâncias (EXT_mesh_gpu_instancing) expandidas; sem vidro nem telas. Pisos texturizados levam a cor média de FL.
# Era um trecho de empates.py lido com exec pelas ferramentas que o reutilizam; passou a módulo em 09/12/2026.
# cena(glb) → (cena de raios, cores, triângulos); monta(T) → cena só com os triângulos T.
import json,struct,math,numpy as np
import geo
import open3d as o3d
FL={'fotos':(.55,.5,.5),'piso_bege':(.7,.62,.5),'piso_granilite':(.45,.4,.33),'piso_ceramica':(.68,.66,.62),'piso_lajota30':(.8,.76,.68),'piso_mez':(.6,.52,.4),'piso_pastilha':(.75,.75,.8),'piso_sala':(.62,.56,.5)}
NOME=[]  # malha de cada triângulo da última chamada de cena() (frestas.py)
def cena(glb,tudo=False,fora=()):
    "tudo=True inclui vidro e telas (frestas.py: o visualizador as desenha); fora = prefixos de nomes de malha a deixar de fora (21/12/2026: ceu_foto.py sem telas)"
    b=open(glb,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
    def ac(i,tp):
        x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']]
        return np.frombuffer(bn,tp,x['count']*c,v.get('byteOffset',0)+x.get('byteOffset',0)).reshape(-1,c)
    def uvz(V):E,Z,N=V[:,0],V[:,1],-V[:,2];U,V_=geo.en_para_uv(E,N);return np.stack([U,V_,Z],1)  # inversa de geo.W3
    PV=[];PC=[];NOME.clear()
    for no,m in zip(J['nodes'],J['meshes']):
        pr=m['primitives'][0]
        if not tudo and (m['name']=='vidro' or m['name'].startswith('tela_')):continue
        if any(m['name'].startswith(f) for f in fora):continue
        V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();T=V[I].reshape(-1,3,3)
        if 'COLOR_0' in pr['attributes']:C=ac(pr['attributes']['COLOR_0'],'f4');Cf=C[I].reshape(-1,3,C.shape[1]).mean(1)[:,:3]
        else:Cf=np.tile(np.array(FL.get(m['name'],(.5,.5,.5))),(len(T),1))
        if 'extensions' in no:
            ex=no['extensions']['EXT_mesh_gpu_instancing']['attributes'];Tr=ac(ex['TRANSLATION'],'f4');Ro=ac(ex['ROTATION'],'f4');L=[]
            for t_,r_ in zip(Tr,Ro):
                th=2*math.atan2(r_[1],r_[3]);c,s=math.cos(th),math.sin(th);X=T[...,0]*c+T[...,2]*s;Zz=-T[...,0]*s+T[...,2]*c;L.append(np.stack([X+t_[0],T[...,1]+t_[1],Zz+t_[2]],-1))
            T=np.concatenate(L);Cf=np.tile(Cf,(len(Tr),1))
        PV.append(uvz(T.reshape(-1,3)).reshape(-1,3,3));PC.append(Cf);NOME.extend([m['name']]*len(T))
    TT=np.concatenate(PV).astype('f4');CC=np.concatenate(PC).astype('f4')
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(TT.reshape(-1,3)),o3d.core.Tensor(np.arange(len(TT)*3,dtype=np.uint32).reshape(-1,3)))
    return sc,CC,TT
def monta(T):
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(np.ascontiguousarray(T).reshape(-1,3)),o3d.core.Tensor(np.arange(len(T)*3,dtype=np.uint32).reshape(-1,3)));return sc
