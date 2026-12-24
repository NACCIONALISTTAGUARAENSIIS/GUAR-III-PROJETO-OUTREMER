# Sobreposição com oclusão por lançamento de raios (Open3D RaycastingScene, Embree em CPU).
# Cada pixel do recorte da foto equirretangular vira um raio (com a inclinação de inclinacao.json desfeita); o raio
# devolve o triângulo do modelo que aquele pixel vê e a distância. Arestas visíveis = vizinhos que mudam de plano
# (normal > 8° ou plano deslocado), de profundidade (contorno, salto relativo > 3%) ou de cor (só cor: ciano).
# Diferente de sobrepoe.py (todas as arestas, inclusive as escondidas), aqui só aparece o que a câmera veria,
# e dobras de mesma cor (forro branco) aparecem porque vêm da geometria, não da cor renderizada.
# Também mede, para as arestas geométricas, a distância (em graus) até a aresta Canny mais próxima da foto, e mais três
# números (07/12/2026, crítica externa: graus sozinhos misturam perto e longe):
#  - a mesma distância em metros, na profundidade da aresta: graus × π/180 × t (t = distância do raio até o modelo);
#  - o erro das junções: cantos das arestas do modelo (Shi-Tomasi sobre a imagem das arestas) até o canto mais próximo da
#    foto (Shi-Tomasi sobre a foto), em graus e em metros;
#  - o acaso: as mesmas medidas, em graus, para pontos sorteados no recorte. Como a foto tem arestas e cantos por toda parte
#    (textura), a distância "ao mais próximo" é pequena até para pontos ao acaso; o modelo só está bem colocado se ficar bem
#    abaixo do acaso. O acaso fica só em graus: em metros dependeria da profundidade dos pontos sorteados (o piso perto da
#    câmera domina o sorteio), que não é a das arestas.
# POSES=arquivo.json no ambiente: usa poses alternativas (teste de hipótese), no formato de poses_entrada.json.
# Uso: sobrepoe_raios.py O modelo.glb esfera az0 az1 el0 el1 saida [escala=1]   (az da foto, como em sobrepoe.py)
# Precisa do Open3D: PYTHONPATH com a pasta onde ele foi instalado (ver docs, "Sobreposição com oclusão").
import sys,json,struct,math,os,numpy as np,cv2
import geo  # geometria canônica (inclinação exata, rumo do eixo, poses)
import open3d as o3d
O,GLB,e=sys.argv[1],sys.argv[2],int(sys.argv[3]);a0,a1,e0,e1=map(float,sys.argv[4:8]);SAI=sys.argv[8];ESC=float(sys.argv[9]) if len(sys.argv)>9 else 1.
AX=geo.AX
Ai,Bi=geo.inclinacao(e)
su,sv,sh,zc=geo.pose_teste(e)  # POSES=arquivo: poses alternativas (teste); senão a regra única de geo.pose
K=json.load(open(f'{O}/rog/ordem_folha.json'));ph=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=ph.shape[:2]
# --- modelo (mesmo carregamento de auditoria.py: instâncias, cores; sem vidro nem telas)
b=open(GLB,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
def ac(i,tp):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']];return np.frombuffer(bn,tp,x['count']*c,v['byteOffset']).reshape(-1,c)
def uvz(V):E,Z,N=V[:,0],V[:,1],-V[:,2];U,V_=geo.en_para_uv(E,N);return np.stack([U,V_,Z],1)  # inversa de geo.W3
FL={'fotos':(.55,.5,.5),'piso_bege':(.7,.62,.5),'piso_granilite':(.45,.4,.33),'piso_ceramica':(.68,.66,.62),'piso_lajota30':(.8,.76,.68),'piso_mez':(.6,.52,.4),'piso_pastilha':(.75,.75,.8),'piso_sala':(.62,.56,.5)}
PV=[];PC=[]
for no,m in zip(J['nodes'],J['meshes']):
    pr=m['primitives'][0]
    if m['name']=='vidro' or m['name'].startswith('tela_'):continue
    V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();T=V[I].reshape(-1,3,3)
    if 'COLOR_0' in pr['attributes']:C=ac(pr['attributes']['COLOR_0'],'f4');Cf=C[I].reshape(-1,3,3).mean(1)
    else:Cf=np.tile(np.array(FL.get(m['name'],(.5,.5,.5))),(len(T),1))
    if 'extensions' in no:
        ex=no['extensions']['EXT_mesh_gpu_instancing']['attributes'];Tr=ac(ex['TRANSLATION'],'f4');Ro=ac(ex['ROTATION'],'f4');L=[]
        for t_,r_ in zip(Tr,Ro):
            th=2*math.atan2(r_[1],r_[3]);c,s=math.cos(th),math.sin(th);X=T[...,0]*c+T[...,2]*s;Zz=-T[...,0]*s+T[...,2]*c;L.append(np.stack([X+t_[0],T[...,1]+t_[1],Zz+t_[2]],-1))
        T=np.concatenate(L);Cf=np.tile(Cf,(len(Tr),1))
    PV.append(uvz(T.reshape(-1,3)).reshape(-1,3,3));PC.append(Cf[:,:3])
TT=np.concatenate(PV).astype('f4');CC=np.concatenate(PC).astype('f4')
nrm=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);ln=np.linalg.norm(nrm,axis=1);ok=ln>1e-10;TT,CC,nrm=TT[ok],CC[ok],nrm[ok]/ln[ok,None]
cen=TT.mean(1);off=(nrm*cen).sum(1)
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(TT.reshape(-1,3)),o3d.core.Tensor(np.arange(len(TT)*3,dtype=np.uint32).reshape(-1,3)))
# --- raios dos pixels do recorte
x0,x1=int((a0+180)/360*W),int((a1+180)/360*W);y0,y1=int((90-e1)/180*H),int((90-e0)/180*H)
nx,ny=int((x1-x0)*ESC),int((y1-y0)*ESC);xs=x0+(np.arange(nx)+.5)/ESC;ys=y0+(np.arange(ny)+.5)/ESC;X,Y=np.meshgrid(xs,ys)
azp=X/W*360-180;elp=90-Y/H*180
az,el=geo.foto_para_nivel(azp,elp,Ai,Bi)  # inversa exata da inclinação (geo.py)
th=np.radians(az-AX+sh);er=np.radians(el);D=np.stack([np.cos(er)*np.cos(th),np.cos(er)*np.sin(th),np.sin(er)],-1).reshape(-1,3).astype('f4')
R=np.concatenate([np.tile(np.array([su,sv,zc],'f4'),(len(D),1)),D],1)
hit=sc.cast_rays(o3d.core.Tensor(R));t=hit['t_hit'].numpy().reshape(ny,nx);pid=hit['primitive_ids'].numpy().astype(np.int64).reshape(ny,nx)
vaz=~np.isfinite(t);pid[vaz]=-1;t[vaz]=1e4
Nm=np.where(vaz[...,None],0,nrm[np.clip(pid,0,None)]);Of=np.where(vaz,0,off[np.clip(pid,0,None)]);Cm=np.where(vaz[...,None],0,CC[np.clip(pid,0,None)])
def borda(sl0,sl1):
    p0,p1=pid[sl0],pid[sl1];dif=p0!=p1
    ang=(Nm[sl0]*Nm[sl1]).sum(-1);pl=(ang<math.cos(math.radians(8)))|(np.abs(Of[sl0]-Of[sl1])>.02)
    dep=np.abs(t[sl0]-t[sl1])/np.minimum(t[sl0],t[sl1])>.03
    cor=np.abs(Cm[sl0]-Cm[sl1]).max(-1)>.12
    return dif&(pl|dep|(vaz[sl0]!=vaz[sl1])),dif&cor&~(pl|dep)
g1,c1=borda((slice(None),slice(0,-1)),(slice(None),slice(1,None)));g2,c2=borda((slice(0,-1),slice(None)),(slice(1,None),slice(None)))
G=np.zeros((ny,nx),bool);Cb=np.zeros((ny,nx),bool);G[:,:-1]|=g1;G[:-1,:]|=g2;Cb[:,:-1]|=c1;Cb[:-1,:]|=c2;Cb&=~G
crop=cv2.resize(ph[y0:y1,x0:x1],(nx,ny),interpolation=cv2.INTER_AREA if ESC<1 else cv2.INTER_CUBIC)
# distância das arestas geométricas do modelo até as arestas da foto (em graus)
gp=cv2.GaussianBlur(cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY),(0,0),1.2);ep=cv2.Canny(gp,30,90);dt=cv2.distanceTransform(255-ep,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)/(W/360*ESC)  # euclidiana exata (antes máscara 3×3, aproximada)
m=G&(np.abs(90-Y/H*180)<75);dv=dt[m];dm=np.radians(dv)*t[m]
pxg=W/360*ESC;val=~vaz&(np.abs(90-Y/H*180)<75);rng=np.random.default_rng(0)
iv=np.flatnonzero(val.ravel());sor=rng.choice(iv,min(len(iv),max(2000,int(m.sum()))),replace=False) if len(iv) else iv
dv_a=dt.ravel()[sor]
# junções: cantos do desenho das arestas do modelo × cantos da foto
from scipy.spatial import cKDTree
md=max(3,int(.4*pxg))
cm_=cv2.goodFeaturesToTrack((G*255).astype(np.uint8),500,.2,md,blockSize=5);cf_=cv2.goodFeaturesToTrack(gp,6000,.01,max(2,md//2),blockSize=5)
J_={}
if cm_ is not None and cf_ is not None:
    cm_=cm_.reshape(-1,2);cf_=cf_.reshape(-1,2);xi=np.clip(cm_[:,0].astype(int),0,nx-1);yi=np.clip(cm_[:,1].astype(int),0,ny-1);bom=val[yi,xi]
    cm_,xi,yi=cm_[bom],xi[bom],yi[bom];kd=cKDTree(cf_)
    dj=kd.query(cm_)[0]/pxg;dja=kd.query(np.stack([sor%nx,sor//nx],1)+.5)[0]/pxg
    J_=dict(n=len(cm_),graus=float(np.median(dj)) if len(dj) else float('nan'),metros=float(np.median(np.radians(dj)*t[yi,xi])) if len(dj) else float('nan'),acaso_graus=float(np.median(dja)))
out=crop.copy();out[Cb]=(255,255,0);out[G]=(0,255,0)
if J_:
    for x_,y_ in cm_:cv2.circle(out,(int(x_),int(y_)),max(2,md//2),(0,0,255),1)
cv2.imwrite(SAI,out,[cv2.IMWRITE_JPEG_QUALITY,90])
np.savez_compressed(os.path.splitext(SAI)[0]+'_buf.npz',t=t.astype('f4'),pid=pid.astype('i4'),G=G,x0=x0,y0=y0,esc=ESC)
print(f'esfera {e}: {len(TT)} triângulos, {nx}x{ny} raios; arestas do modelo a mediana {np.median(dv):.2f}° (p75 {np.percentile(dv,75):.2f}°) da aresta mais próxima da foto; {SAI}')
print(f'  em metros, na profundidade da aresta: mediana {np.median(dm):.3f} m (p75 {np.percentile(dm,75):.3f} m); acaso {np.median(dv_a):.2f}° (modelo/acaso {np.median(dv)/np.median(dv_a):.2f})')
if J_:print(f"  junções: {J_['n']} cantos do modelo; até o canto da foto mais próximo, mediana {J_['graus']:.2f}° / {J_['metros']:.3f} m; acaso {J_['acaso_graus']:.2f}° (modelo/acaso {J_['graus']/J_['acaso_graus']:.2f}; vermelho na imagem)")
json.dump(dict(esfera=e,graus_mediana=float(np.median(dv)),graus_p75=float(np.percentile(dv,75)),metros_mediana=float(np.median(dm)),metros_p75=float(np.percentile(dm,75)),acaso_graus=float(np.median(dv_a)),juncoes=J_),open(os.path.splitext(SAI)[0]+'_metricas.json','w'),indent=1)
