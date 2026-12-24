# Ressaltos no piso (24/12/2026): faces horizontais, à vista, entre 3 e 50 cm acima do piso de quem olha, agrupadas pela linha do gerador que as desenhou.
# Motivo: a cobertura antiga da varanda furava o piso da biblioteca e formava um estrado falso junto às estantes; intrusao.py não viu, porque só olha as salas cadastradas como célula.
# Cada grupo é para triar contra a foto: banco, base de pilar e degrau são reais; peça de outro ambiente que sobe pelo piso é defeito.
# Uso: ressalto_piso.py base.npz [--pontos arquivo "u,v,z;..."; só os da altura de pessoa nos dois pisos, z 1,59 a 1,63 e 4,9 a 5,35] [--min m2]     (base.npz de base_origem.py; quadro do gerador, por isso pose_gerador)
import sys,pickle,collections,numpy as np,open3d as o3d,geo
b=sys.argv[1];P=np.load(b)['P'];OR=pickle.load(open(b+'.orig.pkl','rb'));OR=OR[0] if isinstance(OR,tuple) and len(OR)!=len(P) else OR
assert len(OR)==len(P),(len(OR),len(P))
MIN=float(sys.argv[sys.argv.index('--min')+1]) if '--min' in sys.argv else .1
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(P.reshape(-1,3).astype('f4')),o3d.core.Tensor(np.arange(len(P)*3).reshape(-1,3).astype('u4')))
VP=[('e%d'%e,)+tuple(geo.pose_gerador(e)[i] for i in(0,1,3)) for e in geo.esferas_com_pose() if e]  # quadro do gerador
if '--pontos' in sys.argv:
    for q in open(sys.argv[sys.argv.index('--pontos')+1]).read().replace('\n',';').split(';'):
        if q.strip():
                u,v,z=map(float,q.split(','))
                if abs(z-1.61)<.02 or 4.9<z<5.35:VP.append(('(%g;%g;%g)'%(u,v,z),u,v,z))
az,el=np.meshgrid(np.arange(-180,180,1.),np.arange(-88,-3,1.));az,el=np.radians(az.ravel()),np.radians(el.ravel());D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],1)
G=collections.defaultdict(lambda:[set(),collections.Counter(),[]])
SP=[]
for nome,u,v,z in VP:
    R=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile([u,v,z],(len(D),1)),D],1).astype('f4')));t=R['t_hit'].numpy();k=R['primitive_ids'].numpy();ok=np.isfinite(t);t,k,X=t[ok],k[ok],np.array([u,v,z])+t[ok,None]*D[ok]
    # piso de quem olha: 0 ou 3,406 m quando a câmera está à altura de pessoa num dos dois níveis (o tripé vai de 1,75 a 1,865 m; a altura fixa de 1,80 dava ressaltos falsos de 5 a 7 cm);
    # fora disso (rampa, escada, patamar), a cota de 2 cm com mais raios em faces para cima, de 0,9 a 2,3 m abaixo. base.npz não traz os pisos com textura: sem o nível nominal, em cima o piso sairia no fundo da laje.
    if 1.4<=z<=2.:piso=0.
    elif 4.9<=z<=5.4:piso=3.406
    else:
        c_=X[(abs(n[k][:,2])>.95)&(X[:,2]>z-2.3)&(X[:,2]<z-.9),2]
        if not len(c_):SP.append(nome);continue
        w=collections.Counter(np.round(c_/.02).astype(int)).most_common(1)[0][0];piso=float(np.median(c_[abs(c_/.02-w)<=1]))
    h=X[:,2]-piso;m=(abs(n[k][:,2])>.95)&(h>.03)&(h<.5)
    for i,x,hh in zip(k[m],X[m],h[m]):
        o=OR[i];key=next((ln for fn,ln in o if fn=='<module>'),o[-1][1] if o else 0);g=G[key];g[0].add((round(x[0]*10),round(x[1]*10),round(piso,1)));g[1][nome]+=1;g[2].append((x[0],x[1],hh))
L=sorted(G.items(),key=lambda t:-len(t[1][0]))
print(len(VP),'pontos de vista (',len(SP),'sem piso até 2,3 m abaixo, fora da conta: vãos de telhado e maciços);',len(L),'linhas do gerador com ressalto à vista')
for ln,(c,vp,x) in L:
    a=len(c)*.01
    if a<MIN:continue
    x=np.array(x);print(f'linha {ln:5d}  {a:6.2f} m²  h {x[:,2].min():.2f}..{x[:,2].max():.2f}  u {x[:,0].min():.1f}..{x[:,0].max():.1f} v {x[:,1].min():.1f}..{x[:,1].max():.1f}  vistas {len(vp)}: '+' '.join(k_ for k_,_ in vp.most_common(4)))
