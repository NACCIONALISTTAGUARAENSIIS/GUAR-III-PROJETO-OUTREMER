# Mapa do topo do modelo visto de cima, comparado entre duas versões (24/12/2026). Uso: mapa_topo.py ANTES.glb DEPOIS.glb [passo m = .1] [tolerância m = .03]
# Um raio vertical por célula em todo o lote. Lista as manchas em que a cota do primeiro acerto mudou mais que a tolerância, com área, caixa e cotas medianas, e à parte as que perderam cobertura
# (desceram mais de 0,5 m). Serve para telhado perdido ou sobrando: dentro do prédio o forro o esconde das esferas, e a conta de pontos de vista diferentes do compara_visivel não o distingue de outra mudança
# Sai com código 1 se alguma mancha de mais de 1 m² perdeu cobertura
import sys,json,struct,numpy as np,open3d as o3d,geo
from scipy import ndimage as ni
PA=float(sys.argv[3]) if len(sys.argv)>3 else .1;TOL=float(sys.argv[4]) if len(sys.argv)>4 else .03
def cena(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[20+n+8:];S=o3d.t.geometry.RaycastingScene();L=[]
    def ac(i,tp,k):x=J['accessors'][i];return np.frombuffer(bn,tp,x['count']*k,J['bufferViews'][x['bufferView']]['byteOffset']).reshape(-1,k)
    for no in J['nodes']:
        if 'mesh' not in no or 'extensions' in no:continue  # carteiras instanciadas: sempre sob telhado
        m=J['meshes'][no['mesh']]
        for p in m['primitives']:
            V=ac(p['attributes']['POSITION'],'f4',3);E,Z,N=V[:,0],V[:,1],-V[:,2];Q=np.stack([E*geo.UX+N*geo.UY,E*geo.VX+N*geo.VY,Z],1).astype('f4');L.append((Q.min(0),Q.max(0)))
            S.add_triangles(Q,ac(p['indices'],'u4',1).reshape(-1,3))
    return S,np.min([q[0] for q in L],0),np.max([q[1] for q in L],0)
(A,a0,a1),(B,b0,b1)=(cena(f) for f in sys.argv[1:3]);lo,hi=np.minimum(a0,b0),np.maximum(a1,b1);T=float(hi[2])+1
us,vs=(np.arange(lo[i]+PA/2+.0037,hi[i],PA) for i in (0,1));U,W=np.meshgrid(us,vs,indexing='ij')
r=np.stack([U.ravel(),W.ravel(),np.full(U.size,T),*np.zeros((2,U.size)),-np.ones(U.size)],1).astype('f4')
za,zb=(np.nan_to_num(T-s.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy().reshape(U.shape),neginf=-9.) for s in (A,B))
d=zb-za;lb,n=ni.label(np.abs(d)>TOL,np.ones((3,3)));R=[]
for k,s in enumerate(ni.find_objects(lb),1):
    m=lb[s]==k;R.append((m.sum()*PA*PA,us[s[0]][[0,-1]],vs[s[1]][[0,-1]],np.median(za[s][m]),np.median(zb[s][m]),(d[s][m]<-.5).sum()*PA*PA))
R.sort(key=lambda t:-t[0]);p=sum(1 for t in R if t[5]>1)
print(f'{U.size} raios verticais; {n} manchas com topo diferente (> {TOL} m), {sum(t[0] for t in R):.1f} m²; {p} perderam mais de 1 m² de cobertura')
for a,u,v,x,y,q in R[:40]:
    if a>=.05:print(f'  {a:7.2f} m²  u {u[0]:.2f}..{u[1]:.2f}  v {v[0]:.2f}..{v[1]:.2f}  z {x:.2f} -> {y:.2f}'+(f'  PERDEU COBERTURA {q:.1f} m²' if q>1 else ''))
sys.exit(p>0)
