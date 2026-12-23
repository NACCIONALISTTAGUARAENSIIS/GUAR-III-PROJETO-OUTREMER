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
# Carregamento do GLB em cena_glb.py (copiado de compara_visivel.py; o mesmo de sobrepoe_raios.py e auditoria.py: instâncias e cores; sem vidro
# nem telas).
# --visor-linear (10/12/2026): a tolerância de distância passa a ser a do buffer de profundidade LINEAR (o do visualizador até
# 10/12/2026: near 0,05, far 400 e 24 bits; um degrau vale d²/(0,05·2^24), cerca de 1 mm a 30 m e 12 mm a 100 m), com 3 degraus e no
# mínimo 2 mm. Foi assim que apareceram as tampas de verso 3 mm atrás das fotos, que piscavam de longe (a placa "COLÉGIO ROGACIONISTA"
# sumia a 100 m no Chrome). Desde 10/12/2026 o visualizador usa logarithmicDepthBuffer (degrau ≈ (1+d)·ln(401)/2^24, 36 µm a 100 m),
# e a tolerância padrão de 2 mm já cobre o que pisca nele.
# Uso: empates.py modelo.glb [--por-cor] [--res 0.5] [--extra "u,v,z;u,v,z"] [--visor-linear] [--sem-esferas] [--so 1,2,3: só essas esferas, para dividir em processos]   (sai com código 1 se houver empate visível)
import sys,collections,numpy as np
import geo
import open3d as o3d
from cena_glb import cena,monta
GLB=sys.argv[1];arg=sys.argv[2:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
RES=float(opc('--res','0.5'));EXTRA=opc('--extra','');TOL_T,TOL_C=.002,.02;VISOR='--visor-linear' in arg;SO=[x for x in opc('--so','').split(',') if x]
_,CC,TT=cena(GLB)
nrm=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nrm/=np.maximum(np.linalg.norm(nrm,axis=1),1e-12)[:,None]
nx,ny=int(round(360/RES)),int(round(180/RES));az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
pts=[] if '--sem-esferas' in arg else [(f'esfera {e}',geo.pose(e)) for e in geo.esferas_com_pose() if not SO or str(e) in SO]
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
if '--por-cor' not in arg:
    # 23/12/2026: método rápido (padrão), com o mesmo raio e a mesma tolerância. As cores são numeradas em binário; para cada bit, o raio que bateu numa cor de bit 0 é lançado de novo só contra as
    # cores de bit 1, e vice-versa. Duas cores diferentes diferem em algum bit, então ~20 cenas fazem o que eram centenas (uma por cor; --por-cor refaz assim, para conferir).
    # list_intersections foi testado e recusado: quando duas faces coplanares caem na mesma distância, às vezes devolve só uma (5 045 raios em vez de 5 309 no cel168)
    for b_ in range(int(cid.max()).bit_length()):
        for lado in (0,1):
            fora=np.where((cid>>b_)&1==lado)[0];j=np.where((hc>>b_)&1!=lado)[0]
            if not len(fora) or not len(j):continue
            sc=monta(TT[fora])
            for a_ in range(0,len(j),2000000):
                k_=j[a_:a_+2000000];r=sc.cast_rays(o3d.core.Tensor(np.concatenate([O_[K[k_]],D[k_]],1)));t1=r['t_hit'].numpy()
                tol=np.maximum(TOL_T,3*T0[k_]**2/(.05*2**24)) if VISOR else TOL_T;m=np.where(np.abs(t1-T0[k_])<=tol)[0];g=fora[r['primitive_ids'].numpy()[m].astype(np.int64)];i_=G0[k_[m]]
                m_=(np.abs(CC[g]-CC[i_]).max(1)>TOL_C)&(np.abs((nrm[g]*nrm[i_]).sum(1))>.999);emp[k_[m[m_]]]=True;outro[k_[m[m_]]]=g[m_]
for c in np.unique(hc) if '--por-cor' in arg else ():
    j=ordem[lim[c]:lim[c+1]];cor=CC[np.where(cid==c)[0][0]];fora=np.where(np.abs(CC-cor).max(1)>TOL_C)[0]
    r=monta(TT[fora]).cast_rays(o3d.core.Tensor(np.concatenate([O_[K[j]],D[j]],1)))
    t1=r['t_hit'].numpy();tol=np.maximum(TOL_T,3*T0[j]**2/(.05*2**24)) if VISOR else TOL_T;m=np.abs(t1-T0[j])<=tol;o_=np.full(len(j),-1);o_[m]=fora[r['primitive_ids'].numpy()[m].astype(np.int64)]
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
