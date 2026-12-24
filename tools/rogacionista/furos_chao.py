# Furos no chão (13/12/2026). O empates.py só acha faces coplanares; um pedaço de chão que nunca foi registrado não empata com
# nada e passava por todos os testes. O lote do colégio (u −21,1 a 30,2, v −45,1 a 14) fica fora da foto aérea, então o chão dele
# vem só de revestimentos registrados; até o cel56 havia 204 m² sem chão no térreo do pavilhão oeste, 159 m² no bloco norte e
# faixas de 5 a 55 cm entre pisos, e vários se viam (a esfera 6 via o fundo pela porta, 2 082 raios). Duas medidas:
# 1) mapa: raios verticais de cima (z 2,2) a cada --passo m na grade, contra as faces horizontais (|nz| > 0,9) abaixo de 2 m;
#    lista os componentes sem chão (vizinhança de 8) que não tocam a borda da grade. Um ponto exatamente sobre uma aresta pode
#    falhar por arredondamento: componentes de uma célula só, isolados, são isso (ver no relatório).
# 2) escapes: dos pontos de vista (60 esferas e --extra), os raios abaixo do horizonte (el < −1°) que não batem em nada e cruzariam
#    z = 0 dentro do lote: é chão que falta e se vê. Os que saem do lote vão para o fim do terreno do modelo e são só contados.
# Cena de cena_glb.py (sem vidro nem telas: no visualizador o vidro é transparente).
# Raio isolado (até 2 raios de um ponto só numa célula de 1 m) costuma ser arredondamento numa aresta compartilhada entre dois
# revestimentos: no cel57, 6 raios em v −21 que 505 mil raios verticais a cada 0,1 mm não reproduziram. Não conta para o código de saída.
# Uso: furos_chao.py modelo.glb [--passo 0.05] [--res 0.5] [--extra "u,v,z;..."] [--sem-esferas] [--mapa saida.png]
#      (sai com código 1 se houver componente sem chão de mais de 0,01 m² no lote ou raio que atravesse o chão do lote)
import sys,collections,numpy as np
import geo
import open3d as o3d
from scipy import ndimage
from cena_glb import cena,monta
GLB=sys.argv[1];arg=sys.argv[2:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
PS=float(opc('--passo','0.05'));RES=float(opc('--res','0.5'));EXTRA=opc('--extra','');MAPA=opc('--mapa','')
LOTE=(-21.1,30.2,-45.1+geo.FRENTE_DV,14.);GRADE=(-30.,40.,-55.,58.)
_,CC,TT=cena(GLB)
def no_lote(u,v):return (u>LOTE[0])&(u<LOTE[1])&(v>LOTE[2])&(v<LOTE[3])
# 1) mapa
nr=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-12)[:,None]
sc=monta(TT[(np.abs(nr[:,2])>.9)&(TT[:,:,2].max(1)<2.)])
us=np.arange(GRADE[0],GRADE[1],PS)+PS/2;vs=np.arange(GRADE[2],GRADE[3],PS)+PS/2;gu,gv=np.meshgrid(us,vs)
R=np.zeros((gu.size,6),'f4');R[:,0]=gu.ravel();R[:,1]=gv.ravel();R[:,2]=2.2;R[:,5]=-1
fal=~np.isfinite(sc.cast_rays(o3d.core.Tensor(R))['t_hit'].numpy().reshape(gu.shape));del sc
lab,n=ndimage.label(fal,structure=np.ones((3,3)));borda=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
ruim=0;print(f'1) mapa do chão (passo {PS} m): {n} componentes sem chão, {len(borda)} tocando a borda da grade (fim do terreno)')
for k in range(1,n+1):
    if k in borda:continue
    yy,xx=np.where(lab==k);a=len(yy)*PS*PS;cu,cv=us[xx].mean(),vs[yy].mean();dentro=bool(no_lote(cu,cv))
    nota='' if len(yy)>1 else '  (uma célula: aresta?)'
    if dentro and a>.01:ruim+=1
    print(f'   {a:8.3f} m²  u {us[xx.min()]-PS/2:.2f}..{us[xx.max()]+PS/2:.2f}  v {vs[yy.min()]-PS/2:.2f}..{vs[yy.max()]+PS/2:.2f}  {"lote" if dentro else "fora do lote"}{nota}')
if MAPA:
    from PIL import Image
    im=np.full(fal.shape+(3,),235,np.uint8);im[fal]=(220,30,30);Image.fromarray(im[::-1]).save(MAPA)
# 2) escapes
sc=monta(TT)
nx=int(round(360/RES));az=-180+(np.arange(nx)+.5)*RES;el=-np.arange(1,89.9,RES);AZ,EL=np.meshgrid(az,el)
pts=[] if '--sem-esferas' in arg else [(f'esfera {e}',geo.pose(e)) for e in geo.esferas_com_pose()]
for s in [s for s in EXTRA.split(';') if s.strip()]:
    u,v,z=map(float,s.split(','));pts.append((f'extra ({u:g}; {v:g}; {z:g})',(u,v,geo.AX,z)))
G=collections.defaultdict(lambda:[0,set(),None]);tot=0;fora=0
for nome,(u,v,h,z) in pts:
    D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');o=np.array([u,v,z],'f4')
    f=~np.isfinite(sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o,(len(D),1)),D],1)))['t_hit'].numpy())
    if not f.any():continue
    q=o+D[f]*(-z/D[f][:,2])[:,None];m=no_lote(q[:,0],q[:,1]);fora+=int((~m).sum());q=q[m];tot+=len(q)
    for x in q:
        g=G[(round(float(x[0])),round(float(x[1])))];g[0]+=1;g[1].add(nome);g[2]=g[2] or (round(float(x[0]),2),round(float(x[1]),2))
print(f'2) escapes para baixo ({len(pts)} pontos de vista, {RES}°): {tot} raios atravessam o chão do lote, em {len(G)} células de 1 m; {fora} saem do lote (fim do terreno)')
ruim2=0
for k,(c,P_,ex) in sorted(G.items(),key=lambda kv:-len(kv[1][1])):
    iso=c<=2 and len(P_)==1;ruim2+=0 if iso else 1
    if len(G)<=40 or not iso:print(f'   {k}: {c} raios, {len(P_)} pontos de vista, ex {sorted(P_)[0]} cruza z = 0 em {ex}'+('  (isolado: aresta?)' if iso else ''))
sys.exit(1 if ruim or ruim2 else 0)
