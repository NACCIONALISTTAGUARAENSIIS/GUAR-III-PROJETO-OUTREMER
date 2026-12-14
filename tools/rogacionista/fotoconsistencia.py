# Fotoconsistência entre esferas (14/12/2026). As conferências por aresta (auditoria, sobreposição) medem onde as linhas caem; os
# testes de empate, fresta e chão medem a malha por dentro. Nenhum pergunta se a superfície que o modelo põe num ponto é a que as
# fotos veem ali. Aqui, para cada esfera, cada raio (grade de --res graus) que bate no modelo leva a cor da foto naquela direção
# (com a inclinação), e os pontos atingidos se juntam em células de --cel m na superfície (célula 3D + eixo da normal + lado de onde a câmera a vê
# + plano e cor da peça atingida: desde 14/12/2026, porque uma célula na borda de duas cores misturava as amostras das duas e tomava a cor do
# modelo da primeira; a faixa vermelha da passagem oeste, certa no lugar, dava 88 células de 'foto vermelha × modelo azul'). Duas medidas:
#  A) esferas que discordam: numa célula vista por duas esferas, cada uma com amostras SEGURAS (abaixo), a diferença de croma
#     (a*, b* do CIELAB) entre as medianas. Se o modelo estivesse certo ali, as duas fotos veriam a mesma tinta; discordância forte
#     = a superfície não está ali (peça fora do lugar ou que falta, outra coisa na frente) ou há algo móvel (pessoa, objeto solto).
#  B) modelo que discorda das fotos: célula em que as esferas concordam entre si e o croma do modelo (cor de vértice, sem as
#     superfícies com foto e os pisos texturizados) fica longe do delas = cor errada no modelo (ou objeto não modelado em frente).
# Amostra SEGURA: o registro das esferas erra 1 a 2°, e perto de uma aresta a cor da foto é a do vizinho. Só entram raios em que,
# numa janela de ±--jan graus, (1) o modelo é uniforme (o mesmo plano e a mesma cor em todos os raios) e (2) a foto é uniforme
# (desvio de a*, b* e L* pequeno). Também ficam de fora: raios rasantes (|cos| < 0,3), distância > --dmax m, el < −60° (tripé).
# Vidro e telas ficam fora da cena (no visualizador o vidro é transparente; a foto vê através dele).
# Saída: grupos (células vizinhas) de A e de B, maiores primeiro, com o centro (u, v, z), as esferas e as cores (sRGB/255).
# Uso: fotoconsistencia.py modelo.glb $O [--res 0.3] [--cel 0.3] [--jan 2.0] [--dmax 20] [--esferas 0,1,2] [--grupos 40]
#      [--salva celulas.npz]   (sem código de saída de falha: tudo o que aparece tem de ser olhado na foto)
import sys,json,collections,numpy as np
import geo
import open3d as o3d
from PIL import Image,ImageFilter
from scipy import ndimage
import cena_glb
arg=sys.argv[1:]
def opc(n,pad):return arg[arg.index(n)+1] if n in arg else pad
GLB,O=arg[0],arg[1];RES=float(opc('--res','0.3'));CEL=float(opc('--cel','0.3'));JAN=float(opc('--jan','2.0'));DMAX=float(opc('--dmax','20'))
NG=int(opc('--grupos','40'));ESF=[int(x) for x in opc('--esferas','').split(',') if x] or geo.esferas_com_pose()
K=json.load(open(f'{O}/rog/ordem_folha.json'))
_,CC,TT=cena_glb.cena(GLB);NOME=np.array(cena_glb.NOME);sc=cena_glb.monta(TT)
nr=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-12)[:,None]
# plano + cor de cada triângulo, para a uniformidade do modelo
off=(nr*TT[:,0]).sum(1);AXN=np.argmax(np.abs(nr),1);sg=np.where(nr[np.arange(len(nr)),AXN]<0,-1,1)  # normal orientada pelo eixo dominante
chave=np.stack([np.round(nr[:,0]*sg*30),np.round(nr[:,1]*sg*30),np.round(nr[:,2]*sg*30),np.round(off*sg*20),np.round(CC[:,0]*40),np.round(CC[:,1]*40),np.round(CC[:,2]*40)],1).astype(np.int64)
_,PID=np.unique(chave,axis=0,return_inverse=True);PID=PID.ravel()
TEXT=np.array([n=='fotos' or n.startswith('piso_') for n in NOME])  # cor de vértice não é a cor vista
def lab(rgb):
    c=np.asarray(rgb,float);c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)
    X=(c@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]]))/np.array([.9505,1.,1.089])
    f=np.where(X>.008856,np.cbrt(X),7.787*X+16/116);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
nx=int(round(360/RES));el_=np.arange(80,-60,-RES)-RES/2;az_=-180+(np.arange(nx)+.5)*RES;AZ,EL=np.meshgrid(az_,el_);ny=len(el_)
w=max(1,int(round(JAN/RES)));TAM=2*w+1
AC_K=[];AC_E=[];AC_L=[];AC_G=[]
for e in ESF:
    u,v,h,z=geo.pose(e);A,B=geo.inclinacao(e);D=geo.direcao(AZ.ravel(),EL.ravel(),h).astype('f4');o=np.array([u,v,z],'f4')
    r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.tile(o,(len(D),1)),D],1)));t=r['t_hit'].numpy();g=r['primitive_ids'].numpy().astype(np.int64)
    ok=np.isfinite(t);g[~ok]=-1
    pid=np.where(ok,PID[np.maximum(g,0)],-1).reshape(ny,nx)
    # modelo uniforme na janela (a costura em az ±180 entra pelo modo 'wrap')
    uni_m=(ndimage.minimum_filter(pid,TAM,mode='wrap')==ndimage.maximum_filter(pid,TAM,mode='wrap'))&(pid>=0)
    im=Image.open(f'{O}/rog/eqr/{K[e]}.jpg').convert('RGB');W,H=im.size
    im=im.filter(ImageFilter.BoxBlur(max(1,int(W/360*RES/2))));F=np.asarray(im)
    azp,elp=geo.nivel_para_foto(AZ.ravel(),EL.ravel(),A,B);x,y=geo.foto_px(azp,elp,W,H)
    x=np.clip(np.asarray(x).astype(int),0,W-1);y=np.clip(np.asarray(y).astype(int),0,H-1)
    L=lab(F[y,x]/255.).reshape(ny,nx,3)
    m1=ndimage.uniform_filter(L,(TAM,TAM,1),mode='wrap');m2=ndimage.uniform_filter(L*L,(TAM,TAM,1),mode='wrap');sd=np.sqrt(np.maximum(m2-m1*m1,0))
    uni_f=(sd[...,0]<6)&(np.hypot(sd[...,1],sd[...,2])<4)
    cs=np.abs((D*nr[np.maximum(g,0)]).sum(1)).reshape(ny,nx)
    seg=uni_m&uni_f&(cs>.3)&(t.reshape(ny,nx)<DMAX)
    k=np.where(seg.ravel())[0]
    p=o+D[k]*t[k][:,None]
    ax_=AXN[g[k]];lado=(D[k,:][np.arange(len(k)),ax_]<0).astype(np.int64)  # de que lado da face a câmera está (topo × fundo de laje fina)
    AC_K.append(np.concatenate([np.floor(p/CEL).astype(np.int64),(ax_*2+lado)[:,None],PID[g[k]][:,None]],1));AC_E.append(np.full(len(k),e,np.int16));AC_L.append(L.reshape(-1,3)[k].astype('f4'));AC_G.append(g[k])
    print(f'esfera {e}: {len(k)} amostras seguras de {ok.sum()} raios no modelo',flush=True)
# medidas por célula
KK=np.concatenate(AC_K);EE=np.concatenate(AC_E);LL=np.concatenate(AC_L);GG=np.concatenate(AC_G);del AC_K,AC_E,AC_L,AC_G
CU,CI=np.unique(KK,axis=0,return_inverse=True);CI=CI.ravel()
LMOD=lab(CC**(1/2.2))  # CC é linear (GLB); a foto é sRGB
o_=np.lexsort((EE,CI));CI,EE,LL,GG=CI[o_],EE[o_],LL[o_],GG[o_]
ini=np.r_[0,np.where((np.diff(CI)!=0)|(np.diff(EE)!=0))[0]+1,len(CI)]
por=collections.defaultdict(dict);cnt=collections.defaultdict(dict);gmod={}
for a0,a1 in zip(ini[:-1],ini[1:]):
    c=CI[a0];cnt[c][int(EE[a0])]=a1-a0
    if a1-a0>=4:por[c][int(EE[a0])]=np.median(LL[a0:a1],0)
    if c not in gmod:gmod[c]=GG[a0]
NC=len(CU);N2=sum(1 for c in por if len(por[c])>=2)
RA=[];RB=[]
for c,med in por.items():
    key=tuple(int(x) for x in CU[c]);es=sorted(med);M=np.array([med[e] for e in es])
    if len(es)>=2:
        dc=np.hypot(M[:,None,1]-M[None,:,1],M[:,None,2]-M[None,:,2]);i,j=np.unravel_index(dc.argmax(),dc.shape)
        if dc[i,j]>15:RA.append((key,dc[i,j],es[i],es[j],med[es[i]],med[es[j]]))
    gg=gmod[c]
    if not TEXT[gg] and (len(es)>=2 or cnt[c][es[0]]>=12):
        lm=LMOD[gg];fm=np.median(M,0);spread=np.max(np.hypot(M[:,1]-fm[1],M[:,2]-fm[2])) if len(es)>1 else 0
        d=np.hypot(lm[1]-fm[1],lm[2]-fm[2])
        if d>15 and spread<8:RB.append((key,d,es,fm,lm))
def lab2rgb(l):
    fy=(l[0]+16)/116;fx=fy+l[1]/500;fz=fy-l[2]/200;f=np.array([fx,fy,fz]);X=np.where(f**3>.008856,f**3,(f-16/116)/7.787)*np.array([.9505,1.,1.089])
    c=X@np.array([[3.2406,-.9689,.0557],[-1.5372,1.8758,-.2040],[-.4986,.0415,1.0570]]);c=np.clip(c,0,1);return np.where(c>.0031308,1.055*c**(1/2.4)-.055,12.92*c)
def grupos(R,nome,desc):
    S={r[0]:r for r in R};vis=set();G=[];IX=collections.defaultdict(list)
    for k_ in S:IX[k_[:4]].append(k_)
    for k0 in S:
        if k0 in vis:continue
        pilha=[k0];vis.add(k0);comp=[]
        while pilha:
            k=pilha.pop();comp.append(S[k])
            for d in [(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1)]:
                for q in IX.get((k[0]+d[0],k[1]+d[1],k[2]+d[2],k[3]),()):
                    if q not in vis:vis.add(q);pilha.append(q)
        G.append(comp)
    G.sort(key=lambda c:-len(c))
    print(f'\n== {nome}: {len(R)} células de {CEL} m em {len(G)} grupos ({desc})')
    for c in G[:NG]:
        P=np.array([(np.array(x[0][:3])+.5)*CEL for x in c]);ax='uvz'[c[0][0][3]//2]+'+-'[c[0][0][3]%2];x0=max(c,key=lambda x:x[1])
        if nome.startswith('A'):
            es=collections.Counter([x[2] for x in c]+[x[3] for x in c])
            print(f'  {len(c):4d} cél  face ⊥{ax}  u {P[:,0].min():.1f}..{P[:,0].max():.1f} v {P[:,1].min():.1f}..{P[:,1].max():.1f} z {P[:,2].min():.1f}..{P[:,2].max():.1f}  Δcroma máx {x0[1]:.0f}: esfera {x0[2]} vê {np.round(lab2rgb(x0[4]),2)}, esfera {x0[3]} vê {np.round(lab2rgb(x0[5]),2)}  esferas {dict(es.most_common(6))}')
        else:
            es=collections.Counter(e for x in c for e in x[2])
            print(f'  {len(c):4d} cél  face ⊥{ax}  u {P[:,0].min():.1f}..{P[:,0].max():.1f} v {P[:,1].min():.1f}..{P[:,1].max():.1f} z {P[:,2].min():.1f}..{P[:,2].max():.1f}  Δcroma máx {x0[1]:.0f}: fotos {np.round(lab2rgb(x0[3]),2)} × modelo {np.round(lab2rgb(x0[4]),2)}  esferas {dict(es.most_common(6))}')
print(f'\n{NC} células com amostra segura; {N2} vistas por 2 esferas ou mais (4 amostras cada)')
grupos(RA,'A) esferas que discordam','Δcroma > 15 entre as medianas de duas esferas')
grupos(RB,'B) modelo que discorda das fotos','Δcroma > 15, esferas concordando a menos de 8')
if '--salva' in arg:
    np.savez_compressed(opc('--salva',''),A=np.array([list(r[0])+[r[1],r[2],r[3]] for r in RA]),B=np.array([list(r[0])+[r[1]] for r in RB]))
