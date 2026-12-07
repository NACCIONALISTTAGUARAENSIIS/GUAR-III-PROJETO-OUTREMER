# Ajuste por renderizar-e-comparar: os parâmetros de uma peça candidata (definida num arquivo de candidato) são
# otimizados para que as arestas visíveis do modelo, renderizado por lançamento de raios (Open3D) do ponto de cada
# esfera, coincidam com as arestas da foto. Custo simétrico (chamfer truncado em graus):
#   média sobre as arestas do modelo da distância à aresta da foto mais próxima
# + média sobre as arestas da foto (na região) da distância à aresta do modelo mais próxima.
# O segundo termo pune peça faltando; o primeiro, peça sobrando. Arestas da foto que não são do modelo (lâmpadas)
# somam uma constante e não mudam o mínimo.
# O cenário fixo é o GLB atual, sem os triângulos dentro de CAIXA_FORA (definida no candidato), mais a peça candidata.
# Saídas: parâmetros ótimos (Nelder-Mead em várias partidas), perfil do custo de cada parâmetro (±) para ver se o
# mínimo é bem definido, e a sobreposição final de cada esfera.
# Pose livre: se o candidato define pose_delta(p) -> {esfera: (du, dv, dz, drumo)}, os raios daquela esfera são refeitos
# a cada avaliação (ajuste de pose contra o modelo fixo, sem mexer na geometria).
# Uso: ajusta_render.py O modelo.glb candidato.py saida_dir
import sys,json,struct,math,os,importlib.util,numpy as np,cv2
from scipy.optimize import minimize
import open3d as o3d
O,GLB,CAND,SA=sys.argv[1:5];os.makedirs(SA,exist_ok=True);AX=83.1
sp=importlib.util.spec_from_file_location('cand',CAND);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
INC=json.load(open('data/rogacionista/inclinacao.json'));A_=json.load(open('data/rogacionista/ajuste_patio.json'));PE=json.load(open('data/rogacionista/poses_entrada.json'))
K=json.load(open(f'{O}/rog/ordem_folha.json'))
def pose(e):
    if str(e) in PE:u,v,h,z=PE[str(e)];return u,v,z,h
    u,v,h=A_['esferas'][str(e)];return u,v,(1.75 if e<43 else 5.12),h
b=open(GLB,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:]
def ac(i,tp):
    x=J['accessors'][i];v=J['bufferViews'][x['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[x['type']];return np.frombuffer(bn,tp,x['count']*c,v['byteOffset']).reshape(-1,c)
a=math.radians(AX);ux,uy=math.sin(a),math.cos(a);vx,vy=math.cos(a),-math.sin(a)
def uvz(V):E,Z,N=V[:,0],V[:,1],-V[:,2];return np.stack([E*ux+N*uy,E*vx+N*vy,Z],1)
PV=[]
for no,m in zip(J['nodes'],J['meshes']):
    pr=m['primitives'][0]
    if m['name']=='vidro' or m['name'].startswith('tela_') or 'extensions' in no:continue
    V=ac(pr['attributes']['POSITION'],'f4');I=ac(pr['indices'],'u4').ravel();PV.append(uvz(V[I]).reshape(-1,3,3))
TT=np.concatenate(PV)
bx=C.CAIXA_PERTO;k=((TT.max(1)>=np.array(bx[0::2]))&(TT.min(1)<=np.array(bx[1::2]))).all(1);TT=TT[k]  # só o entorno
FO=C.CAIXA_FORA if isinstance(C.CAIXA_FORA[0],(tuple,list)) else [C.CAIXA_FORA]  # uma caixa ou lista de caixas
dentro=np.zeros(len(TT),bool)
for fo in FO:dentro|=((TT.min(1)>=np.array(fo[0::2])-1e-3)&(TT.max(1)<=np.array(fo[1::2])+1e-3)).all(1)
TT=TT[~dentro].astype('f4')
print('triângulos fixos no entorno',len(TT),'(retirados',int(dentro.sum()),'dentro da caixa a substituir)')
def tri_cand(p):
    L=C.geom(p);return np.array(L,'f4').reshape(-1,3,3) if L else np.zeros((0,3,3),'f4')
# raios das esferas (fixos)
ESF=[]
for e,(a0,a1,e0,e1) in C.ESFERAS.items():
    su,sv,zc,sh=pose(e);Ai,Bi=(INC[str(e)]['A'],INC[str(e)]['B']);ph=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg');H,W=ph.shape[:2];ESC=C.ESCALA
    x0,x1=int((a0+180)/360*W),int((a1+180)/360*W);y0,y1=int((90-e1)/180*H),int((90-e0)/180*H);nx,ny=int((x1-x0)*ESC),int((y1-y0)*ESC)
    X,Y=np.meshgrid(x0+(np.arange(nx)+.5)/ESC,y0+(np.arange(ny)+.5)/ESC);azp=X/W*360-180;elp=90-Y/H*180;az,el=azp.copy(),elp.copy()
    for _ in range(6):r=np.radians(az);el=elp-(Bi*np.cos(r)-Ai*np.sin(r));az=azp-np.tan(np.radians(np.clip(el,-80,80)))*(Ai*np.cos(r)+Bi*np.sin(r))
    def raios(du=0.,dv=0.,dz=0.,dh=0.,az=az,el=el,su=su,sv=sv,zc=zc,sh=sh):
        th=np.radians(az-AX+sh+dh);er=np.radians(el);D=np.stack([np.cos(er)*np.cos(th),np.cos(er)*np.sin(th),np.sin(er)],-1).reshape(-1,3)
        return o3d.core.Tensor(np.concatenate([np.tile(np.array([su+du,sv+dv,zc+dz]),(len(D),1)),D],1).astype('f4'))
    R=raios()
    crop=cv2.resize(ph[y0:y1,x0:x1],(nx,ny),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY),(0,0),1.2)
    ep=cv2.Canny(g,C.CANNY[0],C.CANNY[1])>0;dpf=cv2.distanceTransform((~ep).astype(np.uint8)*255,cv2.DIST_L2,3)/(W/360*ESC)
    ESF.append(dict(e=e,R=R,raios=raios,nx=nx,ny=ny,crop=crop,ep=ep,dpf=dpf,pxg=W/360*ESC))
def render(p):
    Tc=tri_cand(p);T=np.concatenate([TT,Tc]) if len(Tc) else TT
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(T.reshape(-1,3)),o3d.core.Tensor(np.arange(len(T)*3,dtype=np.uint32).reshape(-1,3)))
    nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-12;of=(nr*T.mean(1)).sum(1);out=[]
    PD=C.pose_delta(p) if hasattr(C,'pose_delta') else {}
    for s in ESF:
        h=sc.cast_rays(s['raios'](*PD[s['e']]) if s['e'] in PD else s['R']);t=h['t_hit'].numpy().reshape(s['ny'],s['nx']);pid=h['primitive_ids'].numpy().astype(np.int64).reshape(s['ny'],s['nx'])
        vz=~np.isfinite(t);pid[vz]=-1;t=np.where(vz,1e4,t);Nm=nr[np.clip(pid,0,None)];Of=of[np.clip(pid,0,None)]
        G=np.zeros(t.shape,bool)
        for s0,s1,sl in (((slice(None),slice(0,-1)),(slice(None),slice(1,None)),(slice(None),slice(0,-1))),((slice(0,-1),slice(None)),(slice(1,None),slice(None)),(slice(0,-1),slice(None)))):
            d=(pid[s0]!=pid[s1])&(((Nm[s0]*Nm[s1]).sum(-1)<math.cos(math.radians(8)))|(np.abs(Of[s0]-Of[s1])>.02)|(np.abs(t[s0]-t[s1])/np.minimum(t[s0],t[s1])>.03)|(vz[s0]!=vz[s1]))
            G[sl]|=d
        out.append(G)
    return out
TR=C.TRUNC
def custo(p,detalhe=False):
    Gs=render(p);c=0.;det=[]
    for s,G in zip(ESF,Gs):
        dm=cv2.distanceTransform((~G).astype(np.uint8)*255,cv2.DIST_L2,3)/s['pxg']
        a=float(np.minimum(s['dpf'][G],TR).mean()) if G.any() else TR;b_=float(np.minimum(dm[s['ep']],TR).mean());c+=a+b_;det.append((s['e'],round(float(a),3),round(float(b_),3)))
    return (c,det,Gs) if detalhe else c
P0=np.array(C.INICIO,float);N_=C.NOMES
c0,d0,_=custo(P0,True);print('custo inicial %.4f'%c0,d0)
melhor=(c0,P0)
for k_ in range(C.PARTIDAS):
    p=P0+(np.random.default_rng(k_).normal(0,1,len(P0))*np.array(C.PASSO) if k_ else 0)
    r=minimize(custo,p,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([p]+[p+np.eye(len(p))[i]*C.PASSO[i] for i in range(len(p))]),xatol=.005,fatol=1e-4,maxfev=C.MAXFEV))
    print(f'partida {k_}: custo {r.fun:.4f} ', ' '.join(f'{nm}={x:.3f}' for nm,x in zip(N_,r.x)),flush=True)
    if r.fun<melhor[0]:melhor=(r.fun,r.x)
cf,pf=melhor;cF,dF,Gs=custo(pf,True);print('\nmelhor custo %.4f'%cF,dF)
print('perfil do custo por parâmetro (custo − mínimo para deslocamentos de −2, −1, +1, +2 passos de 0,5·PASSO):')
res={}
for i,nm in enumerate(N_):
    vals=[]
    for d in (-2,-1,1,2):
        q=pf.copy();q[i]+=d*.5*C.PASSO[i];vals.append(custo(q)-cF)
    print(f'  {nm:10s} = {pf[i]:7.3f}   '+'  '.join(f'{x:+.4f}' for x in vals));res[nm]=dict(valor=round(float(pf[i]),3),perfil=[round(float(x),4) for x in vals],passo=.5*C.PASSO[i])
json.dump(dict(custo=float(cF),detalhe=dF,parametros=res),open(f'{SA}/ajuste.json','w'),indent=1,ensure_ascii=False)
for s,G in zip(ESF,Gs):
    o=s['crop'].copy();o[G]=(0,255,0);cv2.imwrite(f"{SA}/esf{s['e']}.jpg",o,[cv2.IMWRITE_JPEG_QUALITY,88])
