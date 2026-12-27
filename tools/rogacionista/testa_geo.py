# Testes de geo.py e guarda contra cópias locais da geometria nas ferramentas ativas.
# Uso (da raiz do repositório): python tools/rogacionista/testa_geo.py
import sys,os,re,math,glob,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
falhas=[]
def confere(cond,msg):
    print(('ok    ' if cond else 'FALHA ')+msg)
    if not cond:falhas.append(msg)
def dist_ang(az1,el1,az2,el2):  # distância angular em graus entre direções
    p,q=geo._vec(az1,el1),geo._vec(az2,el2);return np.degrees(np.arctan2(np.linalg.norm(np.cross(p,q),axis=-1),(p*q).sum(-1)))

INC=json.load(open(os.path.join(geo.DADOS,'inclinacao.json')))
AZ,EL=np.meshgrid(np.linspace(-180,179,181),np.linspace(-89.5,89.5,180))
# 1. inversa exata, para a inclinação de todas as esferas
pior=0.
for k in INC:
    A,B=geo.inclinacao(k);a,e=geo.foto_para_nivel(*geo.nivel_para_foto(AZ,EL,A,B),A,B);pior=max(pior,dist_ang(a,e,AZ,EL).max())
confere(pior<1e-6,f'ida e volta (nivel→foto→nivel) em todas as {len(INC)} esferas, el de −89,5 a 89,5: erro máx {pior:.2e}°')
# 2. a rotação exata reproduz a forma linear antiga (primeira ordem) longe dos polos
A,B=max(((abs(v['A'])+abs(v['B']),(v['A'],v['B'])) for v in INC.values()))[1]
m=np.abs(EL)<=60;az1,el1=geo.nivel_para_foto(AZ,EL,A,B);az2,el2=geo.nivel_para_foto_linear(AZ,EL,A,B)
d=dist_ang(az1,el1,az2,el2)
confere(d[m].max()<.15,f'exata × linear, |el| ≤ 60°, maior inclinação gravada (A {A}, B {B}): dif. máx {d[m].max():.4f}° (erro de 2ª ordem da forma linear antiga)')
m2=(np.abs(EL)>80)&(np.abs(EL)<89);print(f'      (informativo) perto dos polos, |el| 80–89°: dif. máx da forma linear cortada em ±80°: {d[m2].max():.2f}°')
a,e=geo.nivel_para_foto(AZ,EL,.01,-.01);a2,e2=geo.nivel_para_foto_linear(AZ,EL,.01,-.01)
dd=dist_ang(a,e,a2,e2)[np.abs(EL)<80].max();confere(dd<1e-3,f'exata × linear com inclinação de 0,01°: dif. máx {dd:.1e}° (um sinal ou eixo trocado daria cerca de 0,02°)')
# 3. sentido: rotação pura preserva ângulos entre direções
p,q=geo.nivel_para_foto(np.array([0.,90.]),np.array([10.,-20.]),A,B)
confere(abs(dist_ang(p[0],q[0],p[1],q[1])-dist_ang(0.,10.,90.,-20.))<1e-9,'a correção é uma rotação (preserva ângulos)')
confere(geo.nivel_para_foto(12.,30.,0.,0.)==(12.,30.),'sem inclinação, nada muda')
# 3b. A e B por vetor (usado nos ajustes, uma inclinação por observação) = o mesmo que chamar com escalares
az_,el_=np.array([10.,-120.,70.]),np.array([5.,-40.,80.]);Av,Bv=np.array([.5,-1.,2.]),np.array([-.3,.8,0.])
a,e=geo.nivel_para_foto(az_,el_,Av,Bv);ref=[geo.nivel_para_foto(az_[i],el_[i],Av[i],Bv[i]) for i in range(3)]
confere(max(dist_ang(a[i],e[i],*ref[i]) for i in range(3))<1e-9,'A, B como arrays (um por vetor) dão o mesmo que escalares')
a,e=geo.foto_para_nivel(*geo.nivel_para_foto(az_,el_,Av,Bv),Av,Bv);confere(dist_ang(a,e,az_,el_).max()<1e-9,'ida e volta com A, B como arrays')
# 4. esfera 46: valor manual no dado
confere(geo.inclinacao(46)==(-.75,.67) and INC['46'].get('manual'),'esfera 46 usa a inclinação fixada à mão, que está no dado (inclinacao.json)')
# 5. poses: regra única
es=geo.esferas_com_pose();confere(len(es)==60 and es==list(range(60)),f'todas as 60 esferas têm pose ({len(es)})')
PE=json.load(open(os.path.join(geo.DADOS,'poses_entrada.json')));AJ=json.load(open(os.path.join(geo.DADOS,'ajuste_patio.json')))['esferas']
ok=all(geo.pose_gerador(e)==geo.OESTE_POSE5 if e==5 and geo.OESTE_NOVO else geo.pose_gerador(e)==(tuple(map(float,geo.FRENTE_POSES[e])) if geo.FRENTE_NOVA and e in geo.FRENTE_POSES and (e!=4 or geo.VARANDA_NOVA) else geo.VARANDA_POSE4 if e==4 and geo.VARANDA_NOVA else tuple(map(float,PE[str(e)])) if str(e) in PE else tuple(map(float,AJ[str(e)]))+((5.206 if e in (43,44,45,46,47,48) else 1.80),)) for e in es)
confere(not geo.OESTE_NOVO or (geo.pose_gerador(5)==geo.OESTE_POSE5 and abs(geo.OESTE_POSE5[0]-PE['5'][0])<1e-9),'OESTE_NOVO: a 5 usa OESTE_POSE5, com o u de poses_entrada (só andou para o norte)')
confere('su_,sv_,h_,z_=geo.pose_gerador(e)' in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modelo_patio.py'),encoding='utf-8').read(),'modelo_patio lê as fotos da entrada com geo.pose_gerador, não com o arquivo de poses')
confere(geo.OESTE_NOVO in (0,1) and geo.OESTE_NOVO<=geo.FRENTE_NOVA,'OESTE_NOVO só com FRENTE_NOVA')
confere(ok,'pose_gerador(e) = poses_entrada (0 a 4 e 6: FRENTE_POSES, com FRENTE_NOVA; sem ela, a 4: VARANDA_POSE4), senão ajuste_patio com z 5,206 no mezanino e 1,80 no térreo')
# rua (25/12/2026): só vale com a frente nova; altura contínua, linear do meio-fio ao pé do canteiro e constante dali para o norte
confere(geo.RUA_NOVA in (0,1) and geo.RUA_NOVA<=geo.FRENTE_NOVA,'RUA_NOVA só com FRENTE_NOVA')
zr=[geo.z_rua(v) for v in np.linspace(geo.RUA_BORDA,geo.RUA_PE_S,50)]
confere(-.16<zr[0]<-.09 and np.ptp(np.diff(zr))<1e-9 and zr[-1]<zr[0] and geo.z_rua(-90.)==geo.z_rua(geo.RUA_PE_S),'z_rua: 9 a 16 cm abaixo do hall no meio-fio, linear até o canteiro, constante depois')
z_=np.array([0,.3,.9,1.75,3.37,5.12,7.28,12.5]);p_=np.stack([np.zeros(8),np.zeros(8),z_],1);m_=geo.z_modelo(p_)
confere(np.abs(geo.z_leitura(m_)-p_).max()<1e-9 and (np.diff(m_[:,2])>0).all() and abs(m_[4,2]-geo.FF)<1e-9 and abs(m_[3,2]-geo.Z_TERREO)<1e-9 and abs(m_[5,2]-geo.Z_MEZANINO)<1e-9 and geo.z_modelo((-16.,0,3.))[2]==3. and geo.z_modelo((0,30.,3.))[2]==3.,'z_modelo() e z_leitura(): inversas, crescentes, câmeras e piso a piso certos, nada fora do prédio principal')
# 6. direção ↔ ponto
MOV={e:round(geo.pose(e)[0]-geo.pose_gerador(e)[0],6) for e in es if geo.pose(e)[:3]!=geo.pose_gerador(e)[:3]}  # bloco oeste, 24/12/2026
confere(MOV==({5:geo.BLOCO_O_DU,17:geo.BLOCO_O_DU,49:geo.BLOCO_O_DU} if geo.BLOCO_O_DU else {}),f'pose(e): o deslocamento do bloco oeste move só as esferas 5, 17 e 49, por inteiro ({MOV})')
_p=np.random.default_rng(1).uniform((-40,-60,0),(40,60,9),(20000,3));_o=np.argsort(_p[:,0]);confere(np.array_equal(geo.bloco_O(_p,0.),_p) and (geo.bloco_O(_p)[_p[:,0]>-9]==_p[_p[:,0]>-9]).all(),'bloco_O: com 0 não muda nada; a leste de u -9 não muda nunca')
DZE={e:round(geo.pose(e)[3]-geo.pose_gerador(e)[3],6) for e in es if geo.pose(e)[3]!=geo.pose_gerador(e)[3]};confere(DZE==({e:-geo.NIVEL_SUL for e in geo.NIVEL_ESFERAS} if geo.NIVEL_SUL else {}),f'pose(e): só as esferas de NIVEL_ESFERAS descem, por inteiro ({len(DZE)})')  # corredor sul, 27/12/2026
_q=np.array([(-17,20,0.),(-16.4,15.9,0.),(-18.5,10.,0.),(-10,33,.14),(-7.32,33,.14),(-5,33,0.),(5,51,3.5),(-17,30,3.09),(-10,20,3.),(-17,30,3.)]);_e=np.array([-.165,-.165,0,-.165,-.14,0,-.165,0,-.165,-.065]);confere(np.abs(geo.nivel_ponto(_q,.165)-_e).max()<1e-3 and not geo.nivel_ponto(_p,0.).any(),'nivel_ponto: corredor, rebaixo, alcova e pátio descem 0,165; tablado, quadra e piso de cima não; a faixa de granito vence 2,5 cm; com 0 nada desce')
u,v,h,z=geo.pose(55);az0,el0=np.array([10.,-100.,170.]),np.array([-30.,5.,60.]);P=np.array([u,v,z])+4.*geo.direcao(az0,el0,h)
a,e=geo.az_el_de(P[:,0],P[:,1],P[:,2],u,v,h,z);confere(np.abs(a-az0).max()<1e-9 and np.abs(e-el0).max()<1e-9,'direcao() e az_el_de() são inversas')
E,N=geo.uv_para_en(3.,-2.);uu,vv=geo.en_para_uv(E,N);confere(abs(uu-3)<1e-12 and abs(vv+2)<1e-12,'(u,v) ↔ (leste,norte) ida e volta')
M=np.stack([geo.W3(np.eye(3)[i])-geo.W3(np.zeros(3)) for i in range(3)]);confere(abs(np.linalg.det(M)+1)<1e-9,'W3 é uma reflexão (det −1): o glTF recebe triângulos com o sentido invertido (anotado)')
# 7. guarda: nenhuma ferramenta ativa com cópia local da geometria
AQ=[f for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'*.py'))) if os.path.basename(f) not in ('geo.py','testa_geo.py')]
V_=r"[\w]+(?:\[[^\]]*\])?"
PADROES={'correção de inclinação copiada':r"(?:tan\((?:np|math)\.radians\([^;]*?\)\)|\bt)\s*\*\s*\(\s*"+V_+r"\s*\*\s*(?:np|math)\.cos\(\s*\w+\s*\)\s*\+\s*"+V_+r"\s*\*\s*(?:np|math)\.sin\(",  # tan(el)·(A cos az + B sin az); na árvore de 07/12 acha as mesmas 42 ferramentas que o padrão anterior, sem o falso positivo do cilindro de modelo_patio
 'inclinação da 46 fixada no código':r'\(-\.75,\s*\.67\)|-0\.75,\s*0\.67',
 'rumo do eixo copiado':r'\bAX\s*=\s*83\.1|radians\(83\.1\)'}
import io,tokenize
def literais(f,valores):
    "números do código (fora de comentários e textos) iguais a algum dos valores"
    return [t.string for t in tokenize.generate_tokens(io.StringIO(open(f,encoding='utf-8').read()).readline) if t.type==tokenize.NUMBER and t.string in valores]
tem=[os.path.basename(f) for f in AQ if literais(f,('83.1',))]
confere(not tem,'nenhum 83.1 solto no código das ferramentas ativas (o rumo do eixo vem de geo.AX)'+(f': {", ".join(tem)}' if tem else ''))
for nome,rx in PADROES.items():
    tem=[os.path.basename(f) for f in AQ if re.search(rx,open(f,encoding='utf-8').read())]
    confere(not tem,f'nenhuma ferramenta ativa com {nome}'+(f': {", ".join(tem)}' if tem else ''))
print(f'\n{len(falhas)} falha(s)');sys.exit(1 if falhas else 0)
