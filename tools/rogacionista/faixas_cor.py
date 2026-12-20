# faixas_cor.py GLB $O esferas [dmax] (14/12/2026): cor RELATIVA das faixas de parede (dado, parede, faixa alta) na foto.
# Para cada esfera, os raios que batem em faces verticais do modelo até dmax (padrão 8 m) são separados pela cor da peça
# (dado, parede e alta pela altura acima do piso do andar, ver classe()) e agrupados por plano da face (eixo e coordenada a 0,1 m) e
# trecho de 1 m ao longo dele. Em cada grupo com dado ou alta E parede (≥ 20 raios cada), a razão foto(faixa)/foto(parede)
# compara as duas faixas sob a mesma luz e a mesma exposição; a mediana absoluta da foto não serve para isso, porque o mesmo
# branco sai 0,5 numa parede à sombra e 0,85 noutra ao sol (foi assim que o dado entrou com 0,53-0,66 e ficou escuro demais).
# Saída: uma linha por grupo e, no fim, a razão mediana por plano e esfera e a do modelo (cor da faixa / cor da parede).
import sys,json,collections,numpy as np,cv2,geo,open3d as o3d
from cena_glb import cena
GLB,O=sys.argv[1],sys.argv[2];ESF=[int(x) for x in sys.argv[3].split(',')];DMAX=float(sys.argv[4]) if len(sys.argv)>4 else 8.
FF_=geo.FF  # piso do andar de cima (3,37)
sc,CC,TT=cena(GLB);K=json.load(open(f'{O}/rog/ordem_folha.json'));RES=.3
S=np.rint(CC.astype(np.float64)**(1/2.2)*100).astype(int);N_=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-12
# Classe pela ALTURA acima do piso do andar (0 ou FF): dado 0,10-0,95, parede 1,15-2,25, alta 2,48-2,90 (só no térreo); a cor só diz
# se a peça é parede: múltiplo (fator 0,8 a 1,05, o sombreamento do gerador) de uma das cores de parede, com resíduo < 0,015.
# (Até o cel68 a classe era a cor exata; no cel69 o dado do térreo virou parede × 0,94, que a cor não separa de parede sombreada.)
# (20/12/2026: a lista só tinha as cores do cel69; a faixa alta do térreo E do cel70, (0,73; 0,71; 0,67), ficava fora e o plano u 14
#  saía com 3 trechos de janela da esfera 12 em vez dos 5 a 13 das esferas 9, 10, 12, 14 e 16. Nova cor de faixa = nova linha aqui.)
FAM=np.array([(.62,.59,.55),(.86,.85,.84),(.66,.64,.58),  # dado escuro, parede, faixa alta antiga
              (.81,.8,.79),(.75,.73,.68),(.73,.71,.67),(.79,.73,.68),(.79,.78,.77)])  # FAIXA de modelo_patio.py (cel70): todas têm de estar aqui
Sf=CC.astype(np.float64)**(1/2.2);eh=np.zeros(len(Sf),bool)
for c in FAM:
    f=(Sf@c)/(c@c);eh|=(f>.8)&(f<1.05)&(np.abs(Sf-f[:,None]*c).max(1)<.015)
def classe(zr,nivel):
    if .10<zr<.95:return 'dado'
    if 1.15<zr<2.25:return 'par'
    if nivel==0 and 2.48<zr<2.90:return 'alta'
    return ''
nx,ny=int(360/RES),int(180/RES);az=-180+(np.arange(nx)+.5)*RES;el=np.clip(90-(np.arange(ny)+.5)*RES,-89.9,89.9);AZ,EL=np.meshgrid(az,el)
G=collections.defaultdict(lambda:collections.defaultdict(list))
for e in ESF:
    u,v,h,z=geo.pose(e);D=geo.direcao(AZ.ravel(),EL.ravel(),h)
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile([u,v,z],(len(D),1)),D],1).astype('f4')));t=r['t_hit'].numpy();ip=r['primitive_ids'].numpy().astype(np.int64)
    ok=np.isfinite(t)&(t<DMAX);ip[~ok]=0;ok&=eh[ip]&(np.abs(N_[ip,2])<.1)
    if not ok.any():continue
    sel=np.where(ok)[0];P=np.array([u,v,z])+D[sel]*t[sel,None];n=N_[ip[sel]]
    im=cv2.imread(f'{O}/rog/eqr/{K[e]}.jpg')[...,::-1];H,W=im.shape[:2];A,B=geo.inclinacao(e)
    af,ef=geo.nivel_para_foto(AZ.ravel()[sel],EL.ravel()[sel],A,B)
    x=((np.asarray(af)+180)/360*W).astype(int)%W;y=np.clip(((90-np.asarray(ef))/180*H).astype(int),0,H-1);c=im[y,x]/255.
    for p,nn,cc,cm in zip(P,n,c,Sf[ip[sel]]):
        nv=int(p[2]>FF_-.05);k=classe(p[2]-nv*FF_,nv)
        if not k:continue
        ax='u' if abs(nn[0])>abs(nn[1]) else 'v';co=p[0] if ax=='u' else p[1];al=p[1] if ax=='u' else p[0]
        G[(e,ax,round(co,1),int(np.floor(al)),nv)][k].append(cc);G[(e,ax,round(co,1),int(np.floor(al)),nv)][k+'_m'].append(cm)
R=collections.defaultdict(lambda:collections.defaultdict(list))
for g,d in sorted(G.items()):
    if len(d['par'])<20:continue
    mp=np.median(d['par'],0)
    for k in ('dado','alta'):
        if len(d[k])>=20:
            mk=np.median(d[k],0);q=mk/np.maximum(mp,1e-3);qm=np.median(d[k+'_m'],0)/np.maximum(np.median(d['par_m'],0),1e-3);R[(g[1],g[2],g[4])][(g[0],k)].append(np.concatenate([q,qm]))
            print('esf %2d %s=%5.1f trecho %3d nível %d  %-4s n %4d/%4d  foto %s  parede %s  razão foto %s  modelo %s'%(g[0],g[1],g[2],g[3],g[4],k,len(d[k]),len(d['par']),np.round(mk,2),np.round(mp,2),np.round(q,2),np.round(qm,2)))
print('\n== razão mediana por plano (eixo, coordenada, nível 0 térreo / 1 andar de cima) e esfera: foto e modelo nos mesmos trechos')
for pl in sorted(R):
    for (e,k),L in sorted(R[pl].items()):m_=np.median(L,0);print('%s=%5.1f nível %d  esf %2d  %-4s trechos %2d  razão foto %s  modelo %s'%(pl[0],pl[1],pl[2],e,k,len(L),np.round(m_[:3],2),np.round(m_[3:],2)))
