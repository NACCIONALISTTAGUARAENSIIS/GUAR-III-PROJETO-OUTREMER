# (20/12/2026) o que cada raio atinge e de que linha do gerador veio. Uso: quem_raio.py base.npz esfera|u,v,z  "az,el;az,el;..." [rumo h se ponto]
import sys,pickle,numpy as np,open3d as o3d,geo
B=np.load(sys.argv[1]);P=B['P'];C=B['C'];OR=pickle.load(open(sys.argv[1]+'.orig.pkl','rb'))
L0=open('tools/rogacionista/modelo_patio.py',encoding='utf-8').read().split('\n')
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(P.reshape(-1,3)),o3d.core.Tensor(np.arange(len(P)*3,dtype=np.uint32).reshape(-1,3)))
if ',' in sys.argv[2]:u,v,z=map(float,sys.argv[2].split(','));h=float(sys.argv[4]) if len(sys.argv)>4 else 0.;A_=B_=0
else:u,v,h,z=geo.pose(int(sys.argv[2]));A_,B_=geo.inclinacao(int(sys.argv[2]))
for s in sys.argv[3].split(';'):
    azp,elp=map(float,s.split(','));az,el=geo.foto_para_nivel(azp,elp,A_,B_);d=geo.direcao(az,el,h)
    r=sc.cast_rays(o3d.core.Tensor(np.array([[u,v,z,*d]],'f4')));t=float(r['t_hit'].numpy()[0])
    if not np.isfinite(t):print(f'az {azp:7.1f} el {elp:5.1f}: céu');continue
    g=int(r['primitive_ids'].numpy()[0]);p=np.array([u,v,z])+t*d;ch=[x for x in OR[g] if x[0] not in ('tri','quad')];top=[x for x in OR[g] if x[0]=='<module>']
    ln=top[0][1] if top else OR[g][-1][1]
    print(f'az {azp:7.1f} el {elp:5.1f}: t {t:5.2f} em ({p[0]:.2f}; {p[1]:.2f}; {p[2]:.2f}) cor {np.round(C[g]**(1/2.2),2)} {ch[:3]} | L{ln}: {L0[ln-1].strip()[:110]}')
